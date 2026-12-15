# Milestone 2 — Progress report

**Team:** Rawnaq Maghamsi and Laian Khateeb
**Date:** 13 December 2026 | **Due:** 16 December 2026

## Completed against approved specification

- Synthetic clinic workload estimation, same-specialty transfer recommendations, capacity/source/appointment validation, human approval and simulated notification. All five previously approved tools retained.
- Converted sequential control flow to a LangGraph StateGraph with TypedDict, three list reducers, conditional edges, model–tool cycle, bounded attempts, clarification and approval interrupts, and InMemorySaver with separate thread IDs.
- Four required paths have automated tests and stream traces; 67 tests passed locally and in Colab (52 existing, 15 new; 1.88 s in Colab). All four mock paths and thread isolation also passed in Colab. Added an isolated-environment notebook revision to prevent conflicts with preinstalled Colab libraries; local runner verified, final Colab rerun pending.

| Approved tool | Implementation status |
|---|---|
| get_clinic_state | Implemented — synthetic in-memory data |
| estimate_load | Implemented — deterministic 20 min/patient |
| check_eligibility | Implemented — specialty/source rules |
| reassign_patient | Implemented — simulated write only after approval |
| notify_patient | Implemented — simulated notification, no external message |

## Feedback and changes

Milestone 1 feedback: runtime contracts, no boolean approval argument in write tools, context table with message/decision counts and lost information, and an AI appendix with explicit prompts. The four corrections were implemented; the historical prompts are labelled reconstructions pending team verification. New graph adds missing-information handling, checkpoint/interrupt orchestration and one retry for known pre-mutation read failures. No approved tool was removed. Graph workers do not use the original Unix SIGALRM deadline wrapper; all current tools are bounded in-memory and live HTTP retains a 30-second timeout.

## Updated success measure

In the synthetic default scenario, maximum estimated workload falls from 60 to 40 minutes (20-minute improvement) after approval. Target: 4/4 required paths reach their expected outcomes and zero unauthorized writes in the regression tests. Observed locally and in Colab: 4/4 paths, zero unauthorized writes in those tests. No clinical performance or safety claim is made.

## Remaining work for lessons 6–9

- Lesson 6: consider retrieval of synthetic clinic policies with verified sources; keep policy enforcement in code.
- Lesson 7: evaluate a single agent first; add multiple agents only if role separation demonstrably improves results.
- Evaluation: create a larger synthetic scenario set (including ambiguous requests, stale data, and malicious notes), compare mock/live outcomes, record metrics.
- Deployment: rerun the isolated Colab setup; then durable state, authenticated approval and idempotent integrations if justified. No real patient deployment in this course scope.

**Risks:** API cost/unavailability; unverified live-model decisions; ephemeral checkpoints and sequential simulation; old AI prompts not recoverable verbatim; course LangGraph version needs confirmation.

## Contribution table

## Contribution table

| Contributor | Contribution (team-reported) |
|---|---|
| Rawnaq Maghamsi | Collaborative project design, development, implementation, testing and documentation; provided instructor feedback, milestone requirements and course materials. |
| Laian Khateeb | Collaborative project design, development, implementation, testing and documentation; initiated and organized the Google Colab workflow, managed the GitHub repository, executed the final Colab verification, checked the four required graph execution paths, and verified thread isolation. |
| ChatGPT | Assisted with the Milestone 2 implementation, tests, generated traces and docs; see AI appendix. |

Rawnaq confirmed on 13 December 2026 that the Milestone 2 contribution allocation is the same as in Milestone 1. Both team members remain responsible for reviewing and understanding the submission and reproducing the Colab run.
