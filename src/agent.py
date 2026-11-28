
from src.tools import ClinicTools, TemporaryToolError
from src.state import StateManager


MAX_TOOL_CALLS = 8
MAX_WRITE_RETRIES = 1


class MockDecisionModel:
    """
    Deterministic decision simulation.
    This is not a real LLM.
    """

    def decide(self, manager_request, clinic_state, load_results, tools):
        if not isinstance(manager_request, str) or not manager_request.strip():
            raise ValueError("Manager request cannot be empty")

        busiest = max(
            load_results,
            key=lambda item: item["estimated_load_minutes"]
        )

        source_doctor_id = busiest["doctor_id"]

        source_doctor = next(
            doctor for doctor in clinic_state["doctors"]
            if doctor["doctor_id"] == source_doctor_id
        )

        patient_ids = source_doctor["waiting_patients"]

        if not patient_ids:
            return {
                "action": "no_action",
                "reason": "No waiting patients"
            }

        patient_id = patient_ids[0]
        patient = tools.patients[patient_id]

        required_specialty = tools.eligibility.get(
            patient["visit_type"]
        )

        alternatives = []

        for doctor_id, doctor in tools.doctors.items():
            if doctor_id == source_doctor_id:
                continue

            if doctor["specialty"] != required_specialty:
                continue

            waiting_count = sum(
                1 for p in tools.patients.values()
                if p["doctor_id"] == doctor_id
            )

            if waiting_count < doctor["capacity"]:
                alternatives.append({
                    "doctor_id": doctor_id,
                    "waiting_count": waiting_count
                })

        if not alternatives:
            return {
                "action": "no_action",
                "reason": "No eligible doctor has available capacity"
            }

        target = min(
            alternatives,
            key=lambda item: item["waiting_count"]
        )

        return {
            "action": "propose_transfer",
            "patient_id": patient_id,
            "source_doctor_id": source_doctor_id,
            "target_doctor_id": target["doctor_id"],
            "reason": (
                "The selected doctor has the highest estimated workload, "
                "and the target doctor has the same specialty and available capacity."
            )
        }


class HospitalFlowAgent:
    def __init__(self, tools=None, state_manager=None, model=None):
        self.tools = tools or ClinicTools()
        self.state_manager = state_manager or StateManager()
        self.model = model or MockDecisionModel()

    def _record_tool(self, conversation_id, tool_name, result):
        self.state_manager.add_history(
            conversation_id,
            {"tool": tool_name, "result": result}
        )

    def _call_read_tool(self, conversation_id, tool_name, function, *args):
        result = function(*args)
        self._record_tool(conversation_id, tool_name, result)
        return result

    def _call_write_tool(
        self, conversation_id, tool_name, function, *args
    ):
        attempts = 0

        while True:
            try:
                result = function(*args)
                self._record_tool(conversation_id, tool_name, result)
                return result

            except TemporaryToolError:
                if attempts >= MAX_WRITE_RETRIES:
                    raise
                attempts += 1

    def run(self, conversation_id, manager_request, human_approval=False):
        tool_calls = 0
        state = self.state_manager.get_state(conversation_id)

        self.state_manager.add_history(
            conversation_id,
            {"manager_request": manager_request}
        )

        if not isinstance(manager_request, str) or not manager_request.strip():
            state.status = "invalid_request"
            return {
                "status": "invalid_request",
                "error": "Manager request cannot be empty",
                "tool_calls": tool_calls
            }

        try:
            if tool_calls >= MAX_TOOL_CALLS:
                return {"status": "tool_limit_reached", "tool_calls": tool_calls}

            clinic_state = self._call_read_tool(
                conversation_id,
                "get_clinic_state",
                self.tools.get_clinic_state,
                "CLINIC1"
            )
            tool_calls += 1

            load_results = []

            for doctor in clinic_state["doctors"]:
                if tool_calls >= MAX_TOOL_CALLS:
                    state.status = "tool_limit_reached"
                    return {
                        "status": "tool_limit_reached",
                        "tool_calls": tool_calls
                    }

                load = self._call_read_tool(
                    conversation_id,
                    "estimate_load",
                    self.tools.estimate_load,
                    doctor["doctor_id"]
                )

                load_results.append(load)
                tool_calls += 1

            decision = self.model.decide(
                manager_request,
                clinic_state,
                load_results,
                self.tools
            )

            self.state_manager.add_decision(
                conversation_id,
                decision
            )

            if decision["action"] == "no_action":
                state.status = "completed"
                return {
                    "status": "no_action",
                    "decision": decision,
                    "tool_calls": tool_calls
                }

            if tool_calls >= MAX_TOOL_CALLS:
                state.status = "tool_limit_reached"
                return {
                    "status": "tool_limit_reached",
                    "tool_calls": tool_calls
                }

            eligibility = self._call_read_tool(
                conversation_id,
                "check_eligibility",
                self.tools.check_eligibility,
                decision["patient_id"],
                decision["target_doctor_id"]
            )
            tool_calls += 1

            if not eligibility["eligible"]:
                state.status = "rejected"
                return {
                    "status": "rejected",
                    "reason": eligibility["reason"],
                    "tool_calls": tool_calls
                }

            proposal = {
                "patient_id": decision["patient_id"],
                "source_doctor_id": decision["source_doctor_id"],
                "target_doctor_id": decision["target_doctor_id"],
                "reason": decision["reason"]
            }

            self.state_manager.set_proposal(
                conversation_id,
                proposal
            )

            if human_approval is not True:
                state.status = "waiting_for_approval"
                return {
                    "status": "waiting_for_approval",
                    "proposal": proposal,
                    "tool_calls": tool_calls
                }

            if tool_calls >= MAX_TOOL_CALLS:
                state.status = "tool_limit_reached"
                return {
                    "status": "tool_limit_reached",
                    "tool_calls": tool_calls
                }

            transfer = self._call_write_tool(
                conversation_id,
                "reassign_patient",
                self.tools.reassign_patient,
                decision["patient_id"],
                decision["target_doctor_id"],
                True
            )
            tool_calls += 1

            if not transfer["success"]:
                state.status = "transfer_failed"
                return {
                    "status": "transfer_failed",
                    "result": transfer,
                    "tool_calls": tool_calls
                }

            if tool_calls >= MAX_TOOL_CALLS:
                state.status = "transfer_completed_notification_pending"
                return {
                    "status": "transfer_completed_notification_pending",
                    "transfer": transfer,
                    "tool_calls": tool_calls
                }

            try:
                notification = self._call_write_tool(
                    conversation_id,
                    "notify_patient",
                    self.tools.notify_patient,
                    decision["patient_id"],
                    "Your appointment has been reassigned.",
                    True
                )
                tool_calls += 1

            except TemporaryToolError as error:
                state.status = "transfer_completed_notification_failed"
                return {
                    "status": "transfer_completed_notification_failed",
                    "transfer": transfer,
                    "error": str(error),
                    "tool_calls": tool_calls
                }

            state.status = "completed"
            state.pending_proposal = None

            return {
                "status": "completed",
                "transfer": transfer,
                "notification": notification,
                "tool_calls": tool_calls
            }

        except TemporaryToolError as error:
            state.status = "temporary_failure"
            return {
                "status": "temporary_failure",
                "error": str(error),
                "tool_calls": tool_calls
            }

