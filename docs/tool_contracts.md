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

## Execution policy
The five clinic tools are synchronous, bounded in-memory simulations, with no external I/O. No hard per-tool wall-clock timeout is enforced; the live HTTP request has a 30-second socket timeout. Read failures stop planning; write failures retry once before stopping. The agent counts external calls (maximum ten), not internal validation helpers. Permanent input and permission errors are not retried.

## Explicit output fields
- get_clinic_state: clinic_id (string), doctors (array of objects: doctor_id/name/specialty strings, waiting_patients array of strings, waiting_count/capacity integers).
- estimate_load: doctor_id (string), waiting_count and estimated_load_minutes (integers).
- check_eligibility: patient_id, target_doctor_id, reason (strings), eligible (boolean).
- reassign_patient: success (boolean); on success patient_id, old_doctor_id, new_doctor_id (strings); otherwise reason (string).
- notify_patient: success (boolean), patient_id, message, status (strings).
