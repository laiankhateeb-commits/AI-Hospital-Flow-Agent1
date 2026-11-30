# Tool Contracts

All tools operate on synthetic data stored in memory. Unknown identifiers raise `ValueError`. Injected temporary failures raise `TemporaryToolError` before write operations. Read tools require no approval. Write tools require `human_approval=True` from the trusted caller; model output alone cannot authorize a write.

| Tool | Inputs | Output / Constraints |
|---|---|---|
| `get_clinic_state` | `clinic_id: str` (`CLINIC1`) | Returns the clinic ID and doctor list, including queues and capacity. |
| `estimate_load` | `doctor_id: str` | Returns the doctor ID, waiting count and estimated workload in minutes (20 minutes per patient). |
| `check_eligibility` | `patient_id: str`, `target_doctor_id: str` | Returns an eligibility result and reason. Requires matching specialties and a different target doctor. |
| `reassign_patient` | `patient_id: str`, `target_doctor_id: str`, `human_approval: bool` | Returns success and old/new doctor IDs, or a rejection reason. Checks appointment status, eligibility and target capacity. Requires explicit approval. |
| `notify_patient` | `patient_id: str`, `message: str`, `human_approval: bool` | Returns success, patient ID, message and simulated notification status. Requires explicit approval. |

The agent validates proposal identity and source before calling write tools. Internal eligibility checks inside a tool are not counted as separate external tool calls. Temporary failures are simulated before mutation. The simulation does not guarantee exactly-once execution in real systems.

## Execution Policy

The five clinic tools are synchronous, bounded in-memory simulations and perform no external I/O.

The agent applies a five-second per-tool timeout on Unix main-thread execution. The optional live HTTP request uses a 30-second socket
