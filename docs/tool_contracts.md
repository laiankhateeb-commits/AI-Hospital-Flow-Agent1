# Tool Contracts

All tools operate on synthetic data stored in memory. The executable contracts in `src/contracts.py` define input and output schemas for all five public tools. The `@enforce_contract` decorator checks the method signature against its schema, binds and validates arguments, and validates the result. The agent also validates returned results before consuming them. Strings must be nonempty, counts nonnegative integers, and booleans actual booleans. Unknown identifiers raise `ValueError`; missing or extra arguments raise `TypeError`. Injected temporary failures raise `TemporaryToolError` before mutation.

| Tool | Inputs | Output / Constraints |
|---|---|---|
| `get_clinic_state` | `clinic_id: str` (`CLINIC1`) | Clinic ID and doctor list, including IDs, names, specialties, queues, counts and capacity. |
| `estimate_load` | `doctor_id: str` | Doctor ID, waiting count, and estimated workload in minutes (20 minutes per patient). |
| `check_eligibility` | `patient_id: str`, `target_doctor_id: str` | Patient and target IDs, eligibility boolean and reason. Requires same specialty and different doctors. |
| `reassign_patient` | `patient_id: str`, `target_doctor_id: str` | Success plus patient and old/new doctor IDs, or failure plus reason. Rechecks source, appointment, eligibility and capacity. Requires a matching active approval. |
| `notify_patient` | `patient_id: str`, `message: str` | Success, patient ID, message and simulated notification status. Requires a matching completed approved transfer and the workflow's fixed message. |

## Approval boundary

Read tools require no approval. Write tools do **not** accept a `human_approval` parameter. Calling them without a matching active approval raises `PermissionError`. The model receives detached data snapshots, not the executable tools or approval callback; a model-generated JSON field cannot create an approval.

The trusted application calls `approve_transfer(conversation_id, proposal_id, approved)` after obtaining the human decision (interactive CLI, or explicitly simulated in automated demos/tests). The callback verifies the pending proposal belongs to that conversation and consumes it. Only then does application code open a short-lived internal approval scope bound to the conversation, proposal, patient, original doctor and target doctor. It authorizes one transfer and one subsequent matching notification, with retries permitted only for a temporary failure before mutation. The scope is cleared even on errors. Denial, invalid proposal, changed appointment, and failed transfer do not authorize notification.

This boundary assumes trusted sequential Python application code; it does not authenticate real users, isolate adversarial Python code or provide durable transactions.

## Execution policy

The five public tools are synchronous, bounded in-memory simulations; internal checks do not count as additional external calls. A lifecycle permits ten external tool attempts with one retry on temporary write failure. The agent applies a five-second per-tool timeout on Unix main-thread execution. The optional live HTTP request uses a 30-second timeout. Timed-out writes are not retried automatically because their outcome may be uncertain.
