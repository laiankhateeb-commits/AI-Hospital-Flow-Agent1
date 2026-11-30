# Milestone 1 — AI Hospital Flow Agent

**Team:** Rawnaq Maghamsi and Lian Khatib

## Decision and outcome
Synthetic clinic workload balancing. The manager requests a plan; the agent retrieves clinic state and estimates loads. The deterministic mock proposes a transfer that reduces the busiest doctor's load or no action. The optional live LLM interprets manager constraints and compact conversation context and proposes JSON. Code independently validates identifiers, specialty and source; the manager must approve the pending proposal ID in the same conversation before a write. Appointment state, eligibility and capacity are checked before transfer. Notification and demo approval are simulated.

## State and memory
Each conversation has an ID, status, history, decision log, pending proposal and tool-attempt counter. Separate histories prevent mixing requests while clinic state is shared. Full context retains history; compact context retains five recent decisions and the pending proposal. Snapshots prevent accidental mutation. At most ten external tool attempts per lifecycle; writes retry once on temporary failure. Stop on no action, rejection, invalid input, failure, budget exhaustion or completion; suspend while awaiting approval.

## Context comparison
Question: Which patient was initially considered for transfer? Expected P1. Deterministic mock retrieval experiment, not a live LLM benchmark.

| Context | Characters | Answer | Correct |
|---|---:|---|---|
| Full | 621 | P1 | Yes |
| Compact | 410 | Not available | No |

Compact context saves approximately 34% of characters but loses the initial candidate fact.

## Verification and limitations
The pre-timeout revision passed all 38 automated tests locally and in Google Colab. On 30 November 2026, all eight notebook code cells executed successfully, with 38 tests passing in 0.22 seconds.

The Colab demonstration verified conversation isolation, context comparison, simulated human approval, patient reassignment and recovery from a temporary tool failure through retry. Execution traces are available in `docs/traces`. Notebook outputs were saved to GitHub.

Live API execution remains unverified because no API key is available. The agent now enforces a five-second per-tool timeout on Unix main-thread execution (including Colab subprocesses). Timeout stops the run; uncertain writes are not retried and require reconciliation. On 30 November 2026, the team confirmed 41 passing tests in Google Colab, including the three new timeout tests. The live HTTP socket timeout is 30 seconds.

Synthetic data, simulated notifications, in-memory state and sequential execution only. No real authentication or durable transactions. Not for clinical use.

## Contributions

| Member | Contribution |
|---|---|
| Rawnaq Maghamsi | Agent design, testing, documentation |
| Lian Khatib | Code implementation, testing, Colab, GitHub |
