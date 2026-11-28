# Milestone 1 - AI Hospital Flow Agent

## 1. Project Goal

The project simulates a clinic assistant that helps a clinic manager identify workload imbalance and consider transferring a patient between doctors.

The system uses synthetic data only.

## 2. Agent Execution Flow

1. Receive a request from the clinic manager.
2. Retrieve the current clinic state.
3. Estimate the workload of each doctor.
4. Use the decision component to identify a possible transfer.
5. Check whether the patient is eligible for the target doctor.
6. Present the proposal to the manager.
7. Wait for explicit human approval.
8. Execute the transfer and simulate a patient notification.

## 3. Decision and Outcome

The decision component receives the manager's request, clinic state, and workload estimates.

It selects a doctor with the highest estimated workload and looks for another doctor who:
- Has the same specialty.
- Has available capacity.

It then proposes a patient transfer.

The current implementation uses a deterministic mock decision model. It demonstrates the decision interface and workflow, but it is not a real LLM.

## 4. State and Memory

Each conversation has a separate state containing:

- Conversation ID.
- Current status.
- Conversation history.
- Decision log.
- Pending transfer proposal.

The system provides two context formats:

**Full context:** includes all history and decisions.

**Compact context:** includes the current status, pending proposal, and the five most recent decisions.

Separate conversation IDs create separate states.

## 5. Safety and Permissions

- Only synthetic patient data is used.
- Eligibility is checked before a transfer.
- A patient can only be transferred to a doctor with a matching specialty.
- Human approval is required before a transfer.
- Human approval is also required before a notification.
- Patient notifications are simulated.
- Temporary failures are handled with one retry for write operations.

## 6. Testing

Tests are implemented using Pytest.

The tests cover:
- Valid tool inputs.
- Invalid tool inputs.
- Temporary tool failures.
- Human approval requirements.
- Conversation state isolation.
- Agent execution and retry behavior.

Run all tests:

```bash
python -m pytest -q
