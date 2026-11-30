
# Milestone 1 — AI Hospital Flow Agent

**Team:** Rawnaq Maghamsi and Laian Khateeb

## 1. Execution Decision and Outcome

The project simulates clinic workload balancing using synthetic data. The agent retrieves clinic state and estimates doctor workloads. The deterministic mock model proposes a patient transfer when it can reduce workload imbalance; otherwise, it recommends no action.

An optional live LLM interprets the manager's request and compact conversation context and returns a structured JSON proposal. The code independently validates the proposal, including patient and doctor identifiers, specialty compatibility and source doctor. The manager must explicitly approve the proposal ID in the same conversation before any transfer occurs. Appointment status, eligibility and target capacity are checked again before execution.

The system simulates patient notifications and approval. The model proposes actions, but the application validates and controls tool execution.

## 2. State and Memory

Each conversation has a separate state containing:
- Conversation ID and status.
- Message history and decision log.
- Pending transfer proposal.
- Tool-attempt counter.

Separate conversation states prevent information from different manager requests from mixing, while clinic data remains shared because all conversations refer to the same clinic. Deep-copy snapshots protect stored state from accidental modification.

Full context includes the complete history and decision log. Compact context includes the pending proposal and the five most recent decisions, reducing context size while potentially losing older information.

The agent allows up to ten external tool attempts per lifecycle, retries temporary write failures once, and stops on completion, rejection, failure, no action or budget exhaustion. It waits for explicit approval before executing a proposed transfer.

## 3. Context Comparison

Question: Which patient was initially considered for transfer?

Expected answer: P1. This deterministic mock experiment compares retrieved context; it is not a live LLM benchmark.

| Context | Characters | Answer | Correct |
|---|---:|---|---|
| Full | 621 | P1 | Yes |
| Compact | 410 | Not available | No |

Compact context reduces the size by approximately 34%, but loses the initial candidate information.

## 4. Verification and Limitations

The initial revision passed 38 automated tests. After adding three timeout tests, the updated project passed **41 automated tests in Google Colab on 30 November 2026**.

The Colab demonstration verified conversation isolation, context comparison, human approval, patient reassignment and recovery from a temporary tool failure. The successful scenario used eight tool calls; the temporary-failure scenario used nine, including one retry. All eight notebook code cells were executed successfully. Execution traces are stored in `docs/traces/`.

Live API execution has not been verified because no API key was available. The five-second per-tool timeout is supported on Unix main-thread execution; the live HTTP request has a 30-second timeout. Timed-out writes are not automatically retried because their outcome may be uncertain.

The project uses synthetic data, simulated notifications, in-memory state and sequential execution. It does not provide real authentication or durable transactions and is not intended for clinical use.

## 5. Contributions and Responsibility

| Team member | Contributions |
|---|---|
| Rawnaq Maghamsi | Collaborative project design, development, implementation, testing and documentation. |
| Laian Khateeb | Collaborative project design, development, implementation, testing and documentation; additionally initiated Google Colab work and managed the GitHub repository. |

Both team members participated in the project and reviewed the implementation.

## Project Links

- **GitHub Repository:** https://github.com/laiankhateeb-commits/AI-Hospital-Flow-Agent1
- **Google Colab Notebook:** https://colab.research.google.com/github/laiankhateeb-
