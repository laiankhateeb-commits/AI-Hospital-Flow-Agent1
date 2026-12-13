
# Milestone 1 — AI Hospital Flow Agent

**Team:** Rawnaq Maghamsi and Laian Khateeb

## 1. Execution Decision and Outcome

The project simulates clinic workload balancing using synthetic data. The agent retrieves clinic state and estimates doctor workloads. The deterministic mock model proposes a patient transfer when it can reduce workload imbalance; otherwise, it recommends no action.

An optional live LLM interprets the manager's request and compact conversation context and returns a structured JSON proposal. The code independently validates the proposal, including patient and doctor identifiers, specialty compatibility and source doctor. The manager must explicitly approve the proposal ID in the same conversation before any transfer occurs. Appointment status, eligibility and target capacity are checked again before execution.

The model proposes actions from detached data snapshots, while the application validates and controls tool execution. All five tools have executable input/output contracts in `src/contracts.py`, enforced at runtime by a decorator. The write tools no longer take a human-approval boolean. The trusted application callback verifies and consumes the matching conversation/proposal approval and opens a short-lived internal approval scope bound to the specific patient and source/target doctors. It permits one transfer and one subsequent matching simulated notification; it is cleared on success or error. The CLI requests human confirmation unless the explicit automated simulation flag is used.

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

| Context | Characters | History messages | Decision records | Answer | Correct | Information lost |
|---|---:|---:|---:|---|---|---|
| Full | 621 | 2 | 6 | P1 | Yes | None |
| Compact | 410 | 0 | 5 | Not available | No | Initial candidate P1, original question, decision 1 |

A message here means one entry in the history list; decision records are counted separately (8 total entries versus 5). These are not API message counts or token counts. Both contexts retain conversation ID, status and pending proposal. The compact context removes the two history entries and the oldest decision; the question is still supplied as the same experiment prompt.



## 4. Verification and Limitations

The initial revision passed 38 automated tests. After adding three timeout tests, the updated project passed **41 automated tests in Google Colab on 30 November 2026**.

The Colab demonstration verified conversation isolation, context comparison, human approval, patient reassignment and recovery from a temporary tool failure. The successful scenario used eight tool calls; the temporary-failure scenario used nine, including one retry. All eight notebook code cells were executed successfully. Execution traces are stored in `docs/traces/`.

**Revision for instructor feedback — 13 December 2026:** The original suite was rerun locally (41 passed). After enforcing tool contracts, separating approval from tool arguments, and extending context comparison, the revised suite passed **52 automated tests locally** with Python 3.12 and pytest 8.3.5. The mock demo again completed with 8 and 9 tool calls. Revised traces were generated with explicit simulated approval. The revised Colab notebook has not yet been run in Colab; the team must review the revised submission.

Live API execution has not been verified because no API key was available. The five-second per-tool timeout is supported on Unix main-thread execution; the live HTTP request has a 30-second timeout. Timed-out writes are not automatically retried because their outcome may be uncertain.

The project uses synthetic data, simulated notifications, in-memory state and sequential execution. It does not provide real authentication or durable transactions and is not intended for clinical use.

## 5. Contributions and Responsibility

- **Rawnaq Maghamsi:** Collaborative project design, development, implementation, testing and documentation.
- **Laian Khateeb:** Collaborative project design, development, implementation, testing and documentation; additionally initiated Google Colab work and managed the GitHub repository.

Both team members participated in the project and reviewed the implementation.

## Project Links
- **GitHub Repository:** https://github.com/laiankhateeb-commits/AI-Hospital-Flow-Agent1
- **Google Colab Notebook:** https://colab.research.google.com/github/laiankhateeb-commits/AI-Hospital-Flow-Agent1/blob/main/notebooks/hospital_flow_demo1.ipynb
