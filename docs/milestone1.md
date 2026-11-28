# Milestone 1 - AI Hospital Flow Agent

## 1. Project Goal

The project simulates a clinic assistant that helps a clinic manager identify workload imbalance and consider transferring a patient between doctors of the same specialty.

The system uses synthetic data only and is designed for educational purposes.

## 2. Agent Execution Flow

1. Receive a request from the clinic manager.
2. Retrieve the current clinic state.
3. Estimate the workload of each doctor.
4. Use the decision component to identify a possible patient transfer.
5. Check whether the patient is eligible for the target doctor.
6. Present the transfer proposal.
7. Require explicit human approval.
8. Execute the approved transfer.
9. Simulate a patient notification.

## 3. Decision and Outcome

The decision component receives the manager's request, clinic state, and workload estimates.

The current implementation uses a deterministic mock decision model. It does not interpret the manager's request using a real language model.

Instead, it checks that the request is not empty, identifies the doctor with the highest estimated workload, selects a patient, and searches for another doctor who has the same specialty and available capacity.

The result is a proposed patient transfer that must pass the eligibility check and receive human approval before execution.

This implementation demonstrates the agent workflow and decision interface, but it is not a real LLM-based system.

## 4. State and Memory

Each conversation has an independent state containing:

- Conversation ID.
- Current status.
- Conversation history.
- Decision log.
- Pending transfer proposal.

The system provides two context formats:

**Full context:** Returns the complete conversation history.

**Compact context:** Returns a limited context containing the five most recent decisions.

Separate conversation IDs maintain independent states and prevent conversation data from being mixed.

## 5. Safety and Permissions

- Only synthetic patient data is used.
- Patient eligibility is checked before reassignment.
- Transfers are allowed only between doctors of the same specialty.
- Explicit human approval is required before a transfer.
- Notifications require approval and are simulated only.
- Temporary failures in write operations are handled with one retry.
- The system is not intended for real clinical decisions.

## 6. Testing

Automated tests are implemented using Pytest.

The tests cover:

- Valid tool inputs.
- Invalid tool inputs.
- Temporary tool failures.
- Human approval requirements.
- Patient eligibility and specialty restrictions.
- Conversation state isolation.
- Agent execution and retry behavior.
- Tool call limits.

Run all tests using:

```bash
python -m pytest -q
```

## 7. Limitations

- The decision component is a deterministic mock model, not a real LLM.
- Clinic and patient data are synthetic.
- Notifications are simulated and are not sent to real patients.
- The project is an educational prototype and is not suitable for real clinical operations.

## 8. Team Contributions

| Team Member | Contribution |
|---|---|
| Student 1 | To be completed |
| Student 2 | To be completed |
