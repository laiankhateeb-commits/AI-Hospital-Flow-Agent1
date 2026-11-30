# Milestone 1 — AI Hospital Flow Agent
Team: [Student 1], [Student 2]

## Decision and outcome
Synthetic clinic assistant. The manager requests workload balancing. The agent retrieves clinic state and estimates loads, then the decision adapter proposes a transfer or no action. Default mock selects a candidate deterministically; optional live LLM interprets manager constraints and proposes a JSON decision. Code validates identifiers and eligibility independently. The manager must approve the specific pending proposal ID in the same conversation before any write. Eligibility and appointment state are rechecked; transfer enforces capacity. Notification is simulated. The demo simulates the manager's approval; it is not a real user interface.

## State and memory
Each conversation has its own ID, status, history, decision log, pending proposal and tool-attempt counter. This separates conversation history while the simulated clinic state is shared. Full context retains history; compact context retains five recent decisions and pending proposal. The counter bounds execution to ten external tool attempts across planning and approval. Writes retry once on temporary failure. Stop on no action, rejection, invalid input, failure, budget exhaustion, or completion; waiting for approval suspends execution.

## Context comparison
Question: Which patient was initially considered for transfer? Expected P1. Deterministic mock experiment executed locally.

| Context | Characters | Answer | Correct |
|---|---:|---|---|
| Full | 621 | P1 | Yes |
| Compact | 410 | Not available | No |

Compact context saves 34% of characters but loses the early candidate fact. This is a mock retrieval experiment, not a live LLM benchmark.

## Verification and limitations
36 automated tests passed locally. Mock success and temporary write failure traces are in `docs/traces`. Live API and clean Colab execution remain unverified. Synthetic data, simulated notifications, in-memory state and sequential execution only; not for clinical use. No real authentication or durable transaction system.

## Contributions
| Member | Actual contribution |
|---|---|
| [Student 1] | [Complete] |
| [Student 2] | [Complete] |
