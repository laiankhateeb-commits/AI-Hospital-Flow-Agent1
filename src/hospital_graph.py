"""Milestone 2: conditional LangGraph orchestration of the five clinic tools."""
from copy import deepcopy
from functools import wraps
import operator
from types import SimpleNamespace
from typing import Annotated, TypedDict
from uuid import uuid4

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import StateGraph, START, END
from langgraph.types import Command, interrupt

from src.contracts import validate_result
from src.graph_model import MockGraphModel, successful_results
from src.tools import ClinicTools, TemporaryToolError, NOTIFICATION_MESSAGE

MAX_STEPS = 10
MAX_RETRIES = 1
RECURSION_LIMIT = 80
READ_TOOLS = {"get_clinic_state", "estimate_load", "check_eligibility"}


class GraphState(TypedDict):
    conversation_id: str
    request: str
    clinic_id: str
    max_steps: int
    step: int
    status: str
    event: str
    next_tool: dict
    proposal: dict
    approval_receipt: dict
    response: str
    transfer: dict
    notification: dict
    observations: Annotated[list[dict], operator.add]
    messages: Annotated[list[dict], operator.add]
    trace: Annotated[list[dict], operator.add]


def new_state(thread_id, request, clinic_id, max_steps):
    return dict(conversation_id=thread_id, request=request, clinic_id=clinic_id,
                max_steps=max_steps, step=0, status="running", event="",
                next_tool={}, proposal={}, approval_receipt={}, response="",
                transfer={}, notification={}, observations=[],
                messages=[{"role": "manager", "request": request, "clinic_id": clinic_id}], trace=[])


def traced(name):
    """Lesson 5: return only NEW trace entries to the reducer."""
    def decorate(fn):
        @wraps(fn)
        def node(state):
            update = fn(state)
            entry = {"node": name, "event": update.get("event", state["event"]),
                     "status": update.get("status", state["status"]),
                     "step_before": state["step"],
                     "step_after": update.get("step", state["step"])}
            return {**update, "trace": [entry]}
        return node
    return decorate


def outcome(status, response):
    return {"status": status, "event": "finish", "response": response}


def attempt(tools, name, args, step):
    """Only allowlisted internal calls, with contracts even on substituted tools."""
    record = {"step": step, "tool": name, "args": list(args)}
    if name not in READ_TOOLS | {"reassign_patient", "notify_patient"}:
        raise ValueError("Unknown tool")
    try:
        result = getattr(tools, name)(*args)
        validate_result(name, result)
        return {**record, "outcome": "ok", "result": result}
    except TemporaryToolError as exc:
        return {**record, "outcome": "temporary_failure", "error": str(exc)}
    except (ValueError, TypeError, PermissionError, RuntimeError) as exc:
        return {**record, "outcome": "permanent_failure", "error": type(exc).__name__}


class HospitalGraph:
    """Sequential, in-memory educational workflow; one shared synthetic clinic."""

    def __init__(self, tools=None, model=None):
        self.tools = tools or ClinicTools()
        self.model = model or MockGraphModel()
        self.checkpointer = InMemorySaver()
        self.graph = self._build().compile(checkpointer=self.checkpointer)

    @staticmethod
    def config(thread_id):
        return {"configurable": {"thread_id": thread_id}, "recursion_limit": RECURSION_LIMIT}

    def start_input(self, thread_id, request="", clinic_id="", max_steps=MAX_STEPS):
        if not isinstance(thread_id, str) or not thread_id.strip():
            raise ValueError("A thread_id is required")
        if type(max_steps) is not int or not 1 <= max_steps <= MAX_STEPS:
            raise ValueError("max_steps must be between 1 and 10")
        if self.graph.get_state(self.config(thread_id)).values:
            raise ValueError("Use a fresh thread_id for a new run")
        return new_state(thread_id, request, clinic_id, max_steps)

    def start(self, thread_id, request="", clinic_id="", max_steps=MAX_STEPS):
        return self.graph.invoke(self.start_input(thread_id, request, clinic_id, max_steps),
                                 self.config(thread_id))

    def resume(self, thread_id, reply):
        snapshot = self.graph.get_state(self.config(thread_id))
        if not snapshot.values or not any(task.interrupts for task in snapshot.tasks):
            raise ValueError("No paused run for this thread")
        return self.graph.invoke(Command(resume=reply), self.config(thread_id))

    def _build(self):
        tools, model = self.tools, self.model

        @traced("classify")
        def classify(s):
            missing = [k for k in ("request", "clinic_id")
                       if not isinstance(s[k], str) or not s[k].strip()]
            if missing:
                return {"status": "waiting_for_clarification", "event": "clarify",
                        "messages": [{"role": "assistant", "missing": missing}]}
            if s["clinic_id"] != "CLINIC1":
                return outcome("invalid_request", "Unknown clinic ID.")
            return {"event": "model", "status": "running"}

        @traced("ask_user")
        def ask_user(s):
            # No side effects before interrupt: the node restarts on resume.
            missing = [k for k in ("request", "clinic_id")
                       if not isinstance(s[k], str) or not s[k].strip()]
            reply = interrupt({"kind": "clarification", "missing": missing,
                               "question": "Supply the missing request or clinic ID."})
            if (not isinstance(reply, dict) or any(
                    not isinstance(reply.get(k), str) or not reply[k].strip()
                    for k in missing)):
                return outcome("invalid_request", "Required clarification was not supplied.")
            return {**{k: reply[k] for k in missing}, "event": "classify",
                    "status": "running", "messages": [{"role": "manager", "clarification": reply}]}

        @traced("model")
        def model_node(s):
            obs = s["observations"]
            clinics = successful_results(obs, "get_clinic_state")
            loads = successful_results(obs, "estimate_load")
            # Model sees observations and detached copies only. No write/approval capability.
            data = SimpleNamespace(patients=deepcopy(tools.patients),
                                   doctors=deepcopy(tools.doctors),
                                   eligibility=deepcopy(tools.eligibility))
            try:
                choice = model.choose(s["request"], s["clinic_id"], deepcopy(obs), data)
            except Exception as exc:
                return outcome("model_failure", type(exc).__name__)
            if not isinstance(choice, dict):
                return outcome("invalid_decision", "Expected a structured model decision.")
            message = {"role": "model", "decision": choice}
            action = choice.get("action")
            if action == "tool":
                name, args = choice.get("tool"), choice.get("args")
                valid = (
                    isinstance(name, str) and isinstance(args, list)
                    and len(args) == 1 and isinstance(args[0], str)
                    and ((name == "get_clinic_state" and not clinics and args == [s["clinic_id"]])
                         or (name == "estimate_load" and bool(clinics)
                             and args[0] in {d["doctor_id"] for d in clinics[-1]["doctors"]}
                             and args[0] not in {l["doctor_id"] for l in loads}))
                )
                if not valid:
                    duplicate = (name == "get_clinic_state" and bool(clinics)
                                 or name == "estimate_load" and isinstance(args, list)
                                 and len(args) == 1 and args[0] in [l["doctor_id"] for l in loads])
                    return {**outcome("stopped_loop" if duplicate else "invalid_decision", "Rejected unapproved or duplicate read."),
                            "messages": [message]}
                return {"event": "read", "next_tool": {"name": name, "args": args},
                        "messages": [message]}
            if action not in ("no_action", "propose_transfer") or not isinstance(choice.get("reason"), str):
                return {**outcome("invalid_decision", "Invalid model response."), "messages": [message]}
            if not clinics or {d["doctor_id"] for d in clinics[-1]["doctors"]} != {l["doctor_id"] for l in loads}:
                return {**outcome("invalid_decision", "Required observations are missing."), "messages": [message]}
            if action == "no_action":
                return {**outcome("no_action", choice["reason"]), "messages": [message]}
            patient, source, target = (choice.get(k) for k in
                                        ("patient_id", "source_doctor_id", "target_doctor_id"))
            if (not all(isinstance(v, str) for v in (patient, source, target))
                    or patient not in tools.patients or source not in tools.doctors
                    or target not in tools.doctors or source == target
                    or tools.patients[patient]["doctor_id"] != source):
                return {**outcome("invalid_decision", "Invalid patient or doctor proposal."), "messages": [message]}
            proposal = {"proposal_id": uuid4().hex, "conversation_id": s["conversation_id"],
                        "patient_id": patient, "source_doctor_id": source,
                        "target_doctor_id": target, "reason": choice["reason"]}
            return {"event": "eligibility", "proposal": proposal, "messages": [message]}

        def read(s, name, args, success_event):
            """Each attempt consumes budget; at most one retry for pre-mutation failures."""
            step = s["step"]
            records = []
            for _ in range(1 + MAX_RETRIES):
                if step >= s["max_steps"]:
                    return {**outcome("stopped_budget", "Tool-step budget exhausted."),
                            "step": step, "observations": records,
                            "messages": [{"role": "tool", **r} for r in records]}
                step += 1
                record = attempt(tools, name, args, step)
                records.append(record)
                if record["outcome"] != "temporary_failure":
                    break
            update = {"step": step, "observations": records,
                      "messages": [{"role": "tool", **r} for r in records]}
            if records[-1]["outcome"] != "ok":
                return {**update, **outcome(records[-1]["outcome"], "Read tool failed.")}
            if name == "check_eligibility" and not records[-1]["result"]["eligible"]:
                return {**update, **outcome("rejected", "Medical eligibility check failed.")}
            return {**update, "event": success_event}

        @traced("read_tool")
        def read_tool(s):
            call = s["next_tool"]
            return read(s, call["name"], call["args"], "model")

        @traced("eligibility")
        def eligibility(s):
            p = s["proposal"]
            return read(s, "check_eligibility", [p["patient_id"], p["target_doctor_id"]], "approval")

        @traced("prepare_approval")
        def prepare_approval(s):
            # Do not request approval if there is no budget for recheck + transfer + notice.
            if s["max_steps"] - s["step"] < 3:
                return outcome("stopped_budget", "Insufficient budget to execute the approved workflow.")
            return {"status": "waiting_for_approval", "event": "await"}

        @traced("await_approval")
        def await_approval(s):
            p = s["proposal"]
            reply = interrupt({"kind": "approval", "proposal": deepcopy(p),
                               "question": "Approve this exact proposal?"})
            if (not isinstance(reply, dict)
                    or reply.get("proposal_id") != p["proposal_id"]
                    or reply.get("conversation_id") != s["conversation_id"]
                    or type(reply.get("approved")) is not bool):
                return outcome("invalid_approval", "Approval did not match the proposal and conversation.")
            if not reply["approved"]:
                return outcome("declined", "Manager declined the transfer.")
            return {"status": "running", "event": "recheck",
                    "approval_receipt": {"proposal_id": p["proposal_id"],
                                         "conversation_id": s["conversation_id"],
                                         "patient_id": p["patient_id"],
                                         "source_doctor_id": p["source_doctor_id"],
                                         "target_doctor_id": p["target_doctor_id"]},
                    "messages": [{"role": "human_approval", "proposal_id": p["proposal_id"]}]}

        @traced("recheck")
        def recheck(s):
            p = s["proposal"]
            patient = tools.patients[p["patient_id"]]
            if patient["doctor_id"] != p["source_doctor_id"] or patient["appointment_changed"]:
                return outcome("stale_proposal", "Appointment changed; no transfer performed.")
            return read(s, "check_eligibility", [p["patient_id"], p["target_doctor_id"]], "write")

        @traced("execute_approved")
        def execute_approved(s):
            # One scoped transaction-like simulation; no interrupt inside writes.
            # Approval is created only by the trusted interrupt handler.
            p, receipt = s["proposal"], s["approval_receipt"]
            expected = {k: p[k] for k in ("proposal_id", "conversation_id", "patient_id",
                                         "source_doctor_id", "target_doctor_id")}
            if receipt != expected or p["conversation_id"] != s["conversation_id"]:
                return outcome("invalid_approval", "No matching trusted approval.")
            step, records, transfer, notification = s["step"], [], {}, {}

            def write(name, args):
                nonlocal step
                for _ in range(1 + MAX_RETRIES):
                    if step >= s["max_steps"]:
                        return "stopped_budget", {}
                    step += 1
                    record = attempt(tools, name, args, step)
                    records.append(record)
                    if record["outcome"] != "temporary_failure":
                        return record["outcome"], record.get("result", {})
                return "temporary_failure", {}

            with tools._approved_transfer(p["conversation_id"], p["proposal_id"], p["patient_id"],
                                          p["source_doctor_id"], p["target_doctor_id"]):
                status, transfer = write("reassign_patient", [p["patient_id"], p["target_doctor_id"]])
                if status == "ok":
                    if transfer["success"]:
                        notification_status, notification = write(
                            "notify_patient", [p["patient_id"], NOTIFICATION_MESSAGE])
                        status = "completed" if notification_status == "ok" else "transfer_completed_notification_pending"
                    else:
                        status = "transfer_failed"
            return {**outcome(status, "Approved workflow ended: " + status),
                    "step": step, "observations": records,
                    "messages": [{"role": "tool", **r} for r in records],
                    "transfer": transfer, "notification": notification, "approval_receipt": {}}

        @traced("respond")
        def respond(s):
            return {"event": "end", "approval_receipt": {}, "next_tool": {}}

        graph = StateGraph(GraphState)
        nodes = {"classify": classify, "ask_user": ask_user, "model": model_node,
                 "read_tool": read_tool, "eligibility": eligibility,
                 "prepare_approval": prepare_approval, "await_approval": await_approval,
                 "recheck": recheck, "execute_approved": execute_approved, "respond": respond}
        for name, node in nodes.items():
            graph.add_node(name, node)
        graph.add_edge(START, "classify")
        route = lambda s: s["event"]
        graph.add_conditional_edges("classify", route, {"clarify": "ask_user", "model": "model", "finish": "respond"})
        graph.add_conditional_edges("ask_user", route, {"classify": "classify", "finish": "respond"})
        graph.add_conditional_edges("model", route, {"read": "read_tool", "eligibility": "eligibility", "finish": "respond"})
        graph.add_conditional_edges("read_tool", route, {"model": "model", "finish": "respond"})
        graph.add_conditional_edges("eligibility", route, {"approval": "prepare_approval", "finish": "respond"})
        graph.add_conditional_edges("prepare_approval", route, {"await": "await_approval", "finish": "respond"})
        graph.add_conditional_edges("await_approval", route, {"recheck": "recheck", "finish": "respond"})
        graph.add_conditional_edges("recheck", route, {"write": "execute_approved", "finish": "respond"})
        graph.add_edge("execute_approved", "respond")
        graph.add_edge("respond", END)
        return graph
