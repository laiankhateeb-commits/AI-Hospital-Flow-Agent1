# Milestone 1 — AI Hospital Flow Agent

**Team Members:** Rawnaq Maghamsi and Lian Khatib

## 1. Project Goal

The AI Hospital Flow Agent is an educational simulation designed to assist clinic managers in identifying workload imbalances and improving patient flow by proposing patient transfers between doctors of the same specialty.

The system uses synthetic data only and requires explicit human approval before executing patient transfers.

## 2. Decision and Outcome

The agent receives a request from the clinic manager, retrieves the current clinic state, estimates doctor workloads, and uses a decision adapter to propose a patient transfer or recommend no action.

The system supports two decision modes:

- **Mock Mode:** A deterministic decision model that selects a suitable transfer candidate without requiring an external API.
- **Live LLM Mode:** An optional language model integration designed to interpret manager requests and constraints and generate structured JSON decisions.

The code independently validates patient identifiers, eligibility, specialty compatibility, and available capacity.

The manager must approve the specific pending proposal ID within the same conversation before execution. Eligibility and appointment state are rechecked before the transfer. Patient notifications are simulated.

The demonstration simulates manager approval and does not provide a real user interface.

## 3. Agent Execution Flow

1. Receive the clinic manager's request.
2. Retrieve the current clinic state.
3. Estimate doctor workloads.
4. Generate a transfer proposal or a no-action decision.
5. Validate patient eligibility.
6. Present the proposed transfer.
7. Wait for explicit human approval.
8. Recheck eligibility and appointment state.
9. Execute the approved transfer.
10. Simulate patient notification.

## 4. State and Memory

Each conversation maintains an independent state containing:

- Conversation ID and current status.
- Conversation history and decision log.
- Pending transfer proposal.
- Tool-attempt counter.

This structure prevents conversation histories from being mixed while allowing access to the shared simulated clinic state.

Full context retains the complete conversation history. Compact context retains the five most recent decisions and the pending proposal.

Execution is limited to ten external tool attempts across planning and approval. Temporary write failures are handled using one retry.

Execution stops upon completion, rejection, invalid input, failure, budget exhaustion, or a no-action decision. Waiting for human approval suspends execution.

## 5. Safety and Permissions

- Only synthetic patient data is used.
- Patient eligibility and available capacity are validated.
- Transfers are restricted to doctors of the same specialty.
- Explicit human approval is required before execution.
- Eligibility and appointment state are rechecked before reassignment.
- Temporary failures are handled through a controlled retry mechanism.
- Patient notifications are simulated.
- Tool execution is limited to prevent uncontrolled operations.

## 6. Context Comparison

**Question:** Which patient was initially considered for transfer?

**Expected answer:** P1.

The deterministic mock experiment was executed locally and reproduced in Google Colab.

| Context | Characters | Answer | Correct |
|---|---:|---|---|
| Full Context | 621 | P1 | Yes |
| Compact Context | 410 | Not available | No |

Compact context reduces the number of characters by approximately 34%, but loses information about the initial transfer candidate.

This demonstrates the trade-off between context size and information retention.

This experiment is a mock retrieval experiment, not a live LLM benchmark.

## 7. Verification and Testing

The project was tested locally and in Google Colab.

| Component | Result |
|---|---|
| Repository download | Passed |
| Dependency installation | Passed |
| Automated tests | 36/36 passed |
| Context comparison | Passed |
| Patient transfer demonstration | Passed |
| Temporary failure and retry | Passed |
| Simulated patient notification | Passed |
| Conversation state isolation | Passed |

The automated tests were executed using:

`python -m pytest -v`

Google Colab reported:

`36 passed in 0.06s`

**Test success rate: 100% of the existing automated tests.**

Execution traces for successful execution and temporary failure are available in `docs/traces`.

The updated Google Colab notebook and its execution outputs were saved to GitHub.

## 8. Limitations

- The default decision model is a deterministic mock.
- Live LLM integration has not yet been verified.
- A complete uninterrupted execution in a fresh Colab runtime remains to be verified.
- All clinic and patient data are synthetic.
- Patient notifications are simulated.
- Conversation state is stored in memory.
- Execution is sequential.
- Real authentication and durable transactions are not implemented.

The system is an educational prototype and is not suitable for real clinical operations or medical decision-making.

## 9. Team Contributions

| Team Member | Contribution |
|---|---|
| Rawnaq Maghamsi | Agent design and architecture, testing, validation, and project documentation. |
| Lian Khatib | Python code implementation, testing, Google Colab integration and execution, and GitHub repository management. |

Both team members contributed to testing and share responsibility for the final project and the accuracy of the submitted documentation.
