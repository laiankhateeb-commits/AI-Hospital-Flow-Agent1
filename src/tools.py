from contextlib import contextmanager
from dataclasses import dataclass
from src.contracts import enforce_contract


NOTIFICATION_MESSAGE = "Your appointment has been reassigned."


@dataclass
class _Approval:
    conversation_id: str
    proposal_id: str
    patient_id: str
    source_doctor_id: str
    target_doctor_id: str
    transferred: bool = False
    notified: bool = False


class TemporaryToolError(Exception):
    """Raised when a tool has a temporary failure."""
    pass


class ClinicTools:
    def __init__(self):
        self.doctors = {
            "D1": {
                "name": "Dr. Lina",
                "specialty": "Family Medicine",
                "capacity": 8
            },
            "D2": {
                "name": "Dr. Omar",
                "specialty": "Family Medicine",
                "capacity": 8
            },
            "D3": {
                "name": "Dr. Sara",
                "specialty": "Pediatrics",
                "capacity": 8
            }
        }

        self.patients = {
            "P1": {
                "name": "Patient 1",
                "visit_type": "general",
                "doctor_id": "D1",
                "appointment_changed": False
            },
            "P2": {
                "name": "Patient 2",
                "visit_type": "general",
                "doctor_id": "D1",
                "appointment_changed": False
            },
            "P3": {
                "name": "Patient 3",
                "visit_type": "general",
                "doctor_id": "D1",
                "appointment_changed": False
            },
            "P4": {
                "name": "Patient 4",
                "visit_type": "general",
                "doctor_id": "D2",
                "appointment_changed": False
            },
            "P5": {
                "name": "Patient 5",
                "visit_type": "children",
                "doctor_id": "D3",
                "appointment_changed": False
            },
            "P6": {
                "name": "Patient 6",
                "visit_type": "children",
                "doctor_id": "D3",
                "appointment_changed": False
            }
        }

        self.eligibility = {
            "general": "Family Medicine",
            "children": "Pediatrics"
        }

        self.temporary_failures = {}

        self.decision_log = []
        self._approval = None

    @contextmanager
    def _approved_transfer(self, conversation_id, proposal_id,
                           patient_id, source_doctor_id, target_doctor_id):
        """Trusted application boundary; never exposed to the model."""
        if self._approval is not None:
            raise PermissionError("An approval is already active")
        if not all(isinstance(v, str) and v.strip() for v in (
            conversation_id, proposal_id, patient_id, source_doctor_id, target_doctor_id
        )):
            raise ValueError("Approval must identify the conversation and proposal")
        self._approval = _Approval(conversation_id, proposal_id, patient_id,
                                   source_doctor_id, target_doctor_id)
        try:
            yield
        finally:
            self._approval = None

    def _require_transfer_approval(self, patient_id, target_doctor_id):
        approval = self._approval
        if (approval is None or approval.transferred
                or approval.patient_id != patient_id
                or approval.target_doctor_id != target_doctor_id):
            raise PermissionError("Matching unused human approval is required")
        return approval

    def _require_notification_approval(self, patient_id, message):
        approval = self._approval
        if (approval is None or not approval.transferred or approval.notified
                or approval.patient_id != patient_id or message != NOTIFICATION_MESSAGE):
            raise PermissionError("Matching completed approved transfer is required")
        return approval

    def inject_temporary_failure(self, tool_name):
        """Configure one temporary failure for testing."""
        self.temporary_failures[tool_name] = (
            self.temporary_failures.get(tool_name, 0) + 1
        )

    def _before_tool(self, tool_name):
        remaining = self.temporary_failures.get(tool_name, 0)

        if remaining > 0:
            self.temporary_failures[tool_name] = remaining - 1
            raise TemporaryToolError(
                f"Temporary failure in {tool_name}"
            )

    @enforce_contract
    def get_clinic_state(self, clinic_id):
        self._before_tool("get_clinic_state")

        if clinic_id != "CLINIC1":
            raise ValueError("Unknown clinic ID")

        doctors_state = []

        for doctor_id, doctor in self.doctors.items():
            waiting = [
                patient_id
                for patient_id, patient in self.patients.items()
                if patient["doctor_id"] == doctor_id
            ]

            doctors_state.append({
                "doctor_id": doctor_id,
                "name": doctor["name"],
                "specialty": doctor["specialty"],
                "waiting_patients": waiting,
                "waiting_count": len(waiting),
                "capacity": doctor["capacity"]
            })

        return {
            "clinic_id": clinic_id,
            "doctors": doctors_state
        }

    @enforce_contract
    def estimate_load(self, doctor_id):
        self._before_tool("estimate_load")

        if not isinstance(doctor_id, str) or doctor_id not in self.doctors:
            raise ValueError("Unknown doctor ID")

        waiting_count = sum(
            1
            for patient in self.patients.values()
            if patient["doctor_id"] == doctor_id
        )

        estimated_minutes = waiting_count * 20

        return {
            "doctor_id": doctor_id,
            "waiting_count": waiting_count,
            "estimated_load_minutes": estimated_minutes
        }

    @enforce_contract
    def check_eligibility(self, patient_id, target_doctor_id):
        self._before_tool("check_eligibility")
        return self._eligibility(patient_id, target_doctor_id)

    def _eligibility(self, patient_id, target_doctor_id):

        if not isinstance(patient_id, str) or patient_id not in self.patients:
            raise ValueError("Unknown patient ID")

        if not isinstance(target_doctor_id, str) or target_doctor_id not in self.doctors:
            raise ValueError("Unknown doctor ID")

        patient = self.patients[patient_id]
        required_specialty = self.eligibility.get(
            patient["visit_type"]
        )

        target_specialty = self.doctors[target_doctor_id]["specialty"]

        eligible = (required_specialty == target_specialty == self.doctors[patient["doctor_id"]]["specialty"] and patient["doctor_id"] != target_doctor_id)

        return {
            "patient_id": patient_id,
            "target_doctor_id": target_doctor_id,
            "eligible": eligible,
            "reason": (
                "Specialty matches"
                if eligible
                else "Specialty does not match"
            )
        }

    @enforce_contract
    def reassign_patient(
        self,
        patient_id,
        target_doctor_id
    ):
        approval = self._require_transfer_approval(patient_id, target_doctor_id)
        self._before_tool("reassign_patient")

        if not isinstance(patient_id, str) or patient_id not in self.patients:
            raise ValueError("Unknown patient ID")

        if not isinstance(target_doctor_id, str) or target_doctor_id not in self.doctors:
            raise ValueError("Unknown doctor ID")

        patient = self.patients[patient_id]

        if (patient["appointment_changed"]
                or patient["doctor_id"] != approval.source_doctor_id):
            return {
                "success": False,
                "reason": "Appointment has changed"
            }

        eligibility_result = self._eligibility(
            patient_id,
            target_doctor_id
        )

        if not eligibility_result["eligible"]:
            return {
                "success": False,
                "reason": "Patient is not eligible"
            }

        current_count = sum(
            1
            for p in self.patients.values()
            if p["doctor_id"] == target_doctor_id
        )

        if current_count >= self.doctors[target_doctor_id]["capacity"]:
            return {
                "success": False,
                "reason": "Target doctor is full"
            }

        old_doctor_id = patient["doctor_id"]
        patient["doctor_id"] = target_doctor_id

        result = {
            "success": True,
            "patient_id": patient_id,
            "old_doctor_id": old_doctor_id,
            "new_doctor_id": target_doctor_id
        }

        approval.transferred = True
        self.decision_log.append(result.copy())

        return result

    @enforce_contract
    def notify_patient(self, patient_id, message):
        approval = self._require_notification_approval(patient_id, message)
        self._before_tool("notify_patient")

        if not isinstance(patient_id, str) or patient_id not in self.patients:
            raise ValueError("Unknown patient ID")

        if not isinstance(message, str) or not message.strip():
            raise ValueError("Message cannot be empty")

        approval.notified = True
        return {
            "success": True,
            "patient_id": patient_id,
            "message": message,
            "status": "simulated"
        }
