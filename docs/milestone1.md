
# Milestone 1 — AI Hospital Flow Agent

**Team:** Rawnaq Maghamsi and Laian Khateeb

## Decision and outcome

Synthetic clinic workload balancing. The manager requests a plan; the agent retrieves clinic state and estimates loads. The deterministic mock proposes a transfer that reduces the busiest doctor's load or no action.

The optional live LLM interprets manager constraints and compact conversation context and proposes JSON. Code independently validates identifiers, specialty and source. The manager must approve the pending proposal ID in the same conversation before a write.

Appointment state, eligibility and capacity are checked before transfer. Notification and demo approval are simulated.

## State and memory

Each conversation has an ID, status, history, decision log, pending proposal and tool-attempt counter. Separate histories prevent mixing requests while clinic state is shared.

Full context retains history; compact context retains five recent decisions and the pending proposal. Snapshots prevent accidental mutation.

At most ten external tool attempts per lifecycle; writes retry once on temporary failure. The agent stops on no action, rejection, invalid input, failure, budget exhaustion or completion, and suspends while awaiting approval.

## Context comparison

Question: Which patient was initially considered for transfer? Expected answer: P1.

This is a deterministic mock retrieval experiment, not a live LLM benchmark.

| Context | Characters | Answer | Correct |
|---|---:|---|---|
| Full | 621 | P1 | Yes |
| Compact | 410 | Not available | No |

Compact context saves approximately 34% of characters but loses the initial candidate fact.

## Verification and limitations

The initial revision passed 38 automated tests locally and in Google Colab. After adding three timeout tests, the updated revision passed 41 automated tests in Google Colab on 30 November 2026.

The Colab demonstration verified conversation isolation, context comparison, simulated human approval, patient reassignment and recovery from a temporary tool failure through retry.

The successful demonstration completed using eight tool calls. The temporary failure scenario completed using nine tool calls, including one retry.

All eight notebook code cells were executed successfully. Execution traces are available in `docs/traces/`. Notebook outputs were saved to GitHub.

Live API execution remains unverified because no API key is available. The agent enforces a five-second per-tool timeout on Unix main-thread execution, including Colab subprocesses. Timeout stops the run; uncertain writes are not retried and require reconciliation. The live HTTP socket timeout is 30 seconds.

The project uses synthetic data, simulated notifications, in-memory state and sequential execution only. It has no real authentication or durable transactions and is not intended for clinical use.

## Contributions and Responsibility

- **Rawnaq Maghamsi:** Collaborative project design, development, implementation, testing and documentation.
- **Laian Khateeb:** Collaborative project design, development, implementation, testing and documentation; additionally initiated the Google Colab work and managed the GitHub repository.

Both team members participated in the project and reviewed the implementation.

## Project Links

- **GitHub Repository:** [AI-Hospital-Flow-Agent1](https://github.com/laiankhateeb-commits/AI-Hospital-Flow-Agent1/tree/main)
- **Google Colab Notebook:** [Open Notebook](https://colab.research.google.com/drive/17aY-KQ5iJieLyWmMKpWZgQpabm06JCVC#scrollTo=12Kik6WQtLIY)
