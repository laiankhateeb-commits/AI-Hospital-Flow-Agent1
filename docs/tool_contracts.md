# Tool contracts
All tools operate on synthetic data. Unknown identifiers raise ValueError; injected temporary failures raise TemporaryToolError before writes. Read tools require no approval; write tools require literal True from the trusted caller, never from model output.

| Tool | Inputs | Output / constraints |
|---|---|---|
| get_clinic_state | clinic_id: str, CLINIC1 | clinic ID and doctor list with queues/capacity |
| estimate_load | doctor_id: str | doctor ID, waiting count, estimated minutes (20 per patient) |
| check_eligibility | patient_id, target_doctor_id: str | eligible boolean and reason; matching specialty, different doctor |
| reassign_patient | patient_id, target_doctor_id: str; human_approval: bool | success and old/new doctor IDs or rejection reason; checks appointment change, eligibility and capacity; PermissionError without approval |
| notify_patient | patient_id, nonempty message: str; human_approval: bool | success, patient ID, message and simulated status; PermissionError without approval |

Agent validates proposal identity and source before calling write tools. Internal eligibility checks inside a tool are not separate external tool calls. Temporary failures are simulated before mutation; no guarantee of exactly-once delivery in real systems.
