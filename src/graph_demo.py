"""Stream the required four mock paths and checkpoint isolation evidence."""
import argparse
import json
import os
from pathlib import Path

from langgraph.types import Command
from src.graph_model import LiveGraphModel
from src.hospital_graph import HospitalGraph


def snapshot(g, tid):
    checkpoint = g.graph.get_state(g.config(tid))
    return {
        "thread_id": tid,
        "status": checkpoint.values.get("status"),
        "step": checkpoint.values.get("step"),
        "next_nodes": list(checkpoint.next),
        "checkpoint_id": checkpoint.config["configurable"].get("checkpoint_id"),
    }


def stream(g, tid, input_value, timeline):
    for update in g.graph.stream(input_value, g.config(tid), stream_mode="updates"):
        for node, change in update.items():
            if node == "__interrupt__":
                entry = {"node": node, "interrupts": [i.value for i in change]}
            else:
                entry = {"node": node, "update": change}
            timeline.append(entry)
            print(json.dumps(entry, ensure_ascii=False))
    return g.graph.get_state(g.config(tid)).values


def approval(state, approved):
    p = state["proposal"]
    return {"conversation_id": p["conversation_id"], "proposal_id": p["proposal_id"],
            "approved": approved}


def run_path(name, model=None, interactive=False):
    g = HospitalGraph(model=model)
    tid = name
    timeline, checkpoints = [], []
    if name == "temporary_failure":
        g.tools.inject_temporary_failure("reassign_patient")
    request = "Reduce the busiest doctor's workload if safe."
    init = g.start_input(tid, request, "" if name == "missing_information" else "CLINIC1",
                         2 if name == "budget_exhaustion" else 10)
    state = stream(g, tid, init, timeline)
    checkpoints.append(snapshot(g, tid))
    if state["status"] == "waiting_for_clarification":
        state = stream(g, tid, Command(resume={"clinic_id": "CLINIC1"}), timeline)
        checkpoints.append(snapshot(g, tid))
    if state["status"] == "waiting_for_approval":
        # Mock mode: explicitly simulated human approval for reproducibility.
        # Live mode: actual console decision unless operator explicitly opts in to simulation.
        approved = input("Approve this exact synthetic transfer? [y/N] ").strip().lower() == "y" if interactive else True
        state = stream(g, tid, Command(resume=approval(state, approved)), timeline)
        checkpoints.append(snapshot(g, tid))
    report = {"scenario": name, "model_mode": getattr(g.model, "mode", "unknown"),
              "approval_mode": "interactive_cli" if interactive else "simulated",
              "checkpoints": checkpoints, "stream_updates": timeline,
              "final_state": state, "final_assignments": {k:v["doctor_id"] for k,v in g.tools.patients.items()}}
    print("FINAL", name, state["status"], "steps", state["step"])
    return report


def isolation():
    g = HospitalGraph()
    a, b = "thread-a", "thread-b"
    timeline_a, timeline_b = [], []
    s_a = stream(g, a, g.start_input(a, "Balance A", ""), timeline_a)
    a_before = snapshot(g, a)
    s_b = stream(g, b, g.start_input(b, "Balance B", "CLINIC1"), timeline_b)
    a_after_b = snapshot(g, a)
    b_before = snapshot(g, b)
    s_a = stream(g, a, Command(resume={"clinic_id": "CLINIC1"}), timeline_a)
    a_resumed = snapshot(g, a)
    b_after_a = snapshot(g, b)
    assert a_before == a_after_b and b_before == b_after_a
    s_a = stream(g, a, Command(resume=approval(s_a, False)), timeline_a)
    s_b = stream(g, b, Command(resume=approval(s_b, False)), timeline_b)
    report = {"a_before_b": a_before, "a_after_b": a_after_b,
              "b_before_a_resume": b_before, "b_after_a_resume": b_after_a,
              "a_resumed": a_resumed, "a_final": s_a, "b_final": s_b,
              "a_stream": timeline_a, "b_stream": timeline_b, "isolated": True}
    print("ISOLATION VERIFIED:", a, b)
    return report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true", help="Use optional API model")
    parser.add_argument("--simulate-approval", action="store_true",
                        help="Explicit synthetic approval in live noninteractive demo")
    parser.add_argument("--output", default="docs/graph_traces")
    args = parser.parse_args()
    if args.live:
        key = os.getenv("OPENAI_API_KEY")
        if not key:
            parser.error("Set OPENAI_API_KEY via environment/Colab Secrets")
        model = LiveGraphModel(key, os.getenv("OPENAI_MODEL", "gpt-4o-mini"))
        # Do not overwrite required offline evidence with variable live outputs.
        run_path("live_success", model, interactive=not args.simulate_approval)
        return
    destination = Path(args.output)
    destination.mkdir(parents=True, exist_ok=True)
    expected = {"success": ("completed", 8), "missing_information": ("completed", 8),
                "temporary_failure": ("completed", 9), "budget_exhaustion": ("stopped_budget", 2)}
    for name, (status, steps) in expected.items():
        report = run_path(name)
        state = report["final_state"]
        assert (state["status"], state["step"]) == (status, steps)
        (destination / (name + ".json")).write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    (destination / "thread_isolation.json").write_text(json.dumps(isolation(), indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
