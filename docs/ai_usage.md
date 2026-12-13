# AI Usage Appendix — AI Hospital Flow Agent

**Team:** Rawnaq Maghamsi and Laian Khateeb

## Tools, Dates and Purpose

- **ChatGPT GPT-6 (28 November 2026):** Used for project architecture, Python tools, state management, tests, notebook development and documentation.
- **ChatGPT GPT-6 (30 November 2026):** Used for project review, code corrections, testing, debugging and documentation.
- **ChatGPT (13 December 2026):** Used to inspect the GitHub snapshot, implement instructor-feedback corrections locally, run tests and prepare the changes for team review before upload.

## Instructions and Incorporated Work

AI assistance was used to support the design and development of synthetic clinic tools, workload estimation, same-specialty patient transfers, explicit human approval, conversation isolation, controlled retries, automated tests, execution traces and Google Colab integration.

AI-assisted revisions included:
- Validation of model-generated proposals.
- Stale proposal checks before patient reassignment.
- An optional live JSON adapter.
- Tool-call counting and controlled retries.
- Context snapshots and compact context for the live adapter.
- Prevention of non-improving mock transfers.
- Handling of permanent errors.

## Central instructions given to AI

The earlier conversation transcript was not recoverable for this revision. The following November instructions are **reconstructions of the main requests from the existing project documentation and known project discussion**, not verbatim historical quotes. The team should verify them against its original conversations before submission.

| Main instruction (reconstructed) | Purpose / incorporated work |
|---|---|
| Design an educational Hospital Flow Agent that identifies overloaded doctors and proposes transfers to a less busy doctor using synthetic data. | Project design, clinic state, load estimation and proposal selection. |
| Check medical specialty compatibility and capacity in code, and never transfer a patient without the manager's approval. | Eligibility, capacity and approval validation; simulated notifications. |
| Keep each conversation separate and compare full conversation context with reduced context, showing the trade-off. | State manager, context snapshots and comparison experiment. |
| Handle temporary failures with controlled retries, stop on tool limits, and reject invalid or stale proposals. | Failure recovery, validation and execution policy. |
| Write automated tests for each tool and workflow, run the tests and prepare a Colab notebook and execution traces. | Tests, reproducible demonstrations, and verification documentation. |
| Explain what the decision model does versus deterministic code, the limits of the mock, and the project's safety limitations. | Model adapters, separation of planning and execution, documentation. |

**13 December 2026 — actual user instruction (verbatim, Hebrew):**

> בדוק את פרויקט AI-Hospital-Flow-Agent1 ב-GitHub של laiankhateeb-commits ותקן את אבן דרך 1 בהתאם לארבע הערות המרצה בשיחה. בדוק את הקוד והמסמכים, הרץ בדיקות ככל שניתן והצג את השינויים לפני העלאתם למאגר.

The four feedback items were: enforce tool contracts in code; remove the human-approval tool parameter and separate authorization from model input; report message counts and lost context; document the central AI instructions. The revision used executable schemas, detached model data, a proposal-scoped authorization lifetime, new regression tests and an updated comparison. These changes are AI-assisted proposals awaiting both students' review.

## Verification

The project was tested locally and in Google Colab.

On 30 November 2026, the team ran the updated automated test suite in Google Colab and confirmed that **all 41 tests passed in 0.25 seconds**.

The team also verified:
- The mock agent demonstration.
- Temporary failure recovery and retry behavior.
- Explicit human approval.
- Simulated patient reassignment and notification.
- Context comparison.
- Conversation state isolation.

The original notebook and project documentation are available in GitHub. The feedback revision was tested locally: 41 baseline tests passed and 52 revised tests passed. Both mock traces completed (8 and 9 calls); CLI rejection was also exercised. The revised Milestone 1 notebook was not run in Colab at the time of the local verification; the feedback revision was subsequently uploaded in commit f7940751c02e79c23a75ee4ecfe4d09df7585e1f.

## Limitations

Live API execution remains unverified because no API key was available during testing.

The project uses synthetic data and simulated notifications only. Tool timeouts are implemented with a five-second timeout for tool execution on Unix main-thread environments. Uncertain write operations are not automatically retried after a timeout.

The system is an educational simulation and is not intended for real clinical use.

## Contributions and Responsibility

- **Rawnaq Maghamsi:** Collaborative project design, development, implementation, testing and documentation.
- **Laian Khateeb:** Collaborative project design, development, implementation, testing and documentation; additionally initiated the Google Colab work and managed the GitHub repository.

Both team members participated in reviewing and validating the project. Both retain responsibility for understanding and checking the submitted work.

The original documentation records team review and testing. The feedback revision was implemented and tested with AI assistance; both team members must inspect and approve the actual changes and confirm the reconstructed historical prompts before submission. This appendix does not claim that team review of the revision has already occurred.

## Milestone 2 — 13 December 2026

**Team:** Rawnaq Maghamsi and Laian Khateeb
**AI tool:** ChatGPT, used for coding, testing, and documentation. Model for project execution: deterministic mock by default; optional live OpenAI JSON adapter (default gpt-4o-mini), not tested against a live API.

**Main instructions actually supplied:** the user requested continuing to Milestone 2 ("יללה"), supplied the instructor's Milestone 2 assignment PDF, then sent the course slide collection for alignment with lessons 4–5. The assignment asks for a StateGraph with TypedDict and reducers, conditional edges, a bounded model–tool loop, four automatic paths, real interrupt/resume, checkpoint and thread isolation, evidence, documentation, a Colab runner and explicit AI/contribution reporting.

**Incorporated work:** `src/hospital_graph.py`, `src/graph_model.py`, `src/graph_demo.py`, 15 graph tests, five generated JSON evidence files, the graph Mermaid diagram, updated package pins, one revised notebook, and progress documentation. Kept the Milestone 1 implementation and contracts.

**Corrections and verification:** separated the model from write permissions, checked eligibility before and after approval, enforced proposal and conversation binding, bounded retries and budget, stopped repeated read loops, ran 67 local tests and actual mock stream/checkpoint demonstrations. No real patient data, live API tests or Colab execution were used for these results. Both team members must review the generated changes, confirm the course tool version, and rerun in Colab before submission. Rawnaq confirmed that the contributor allocation for Milestone 2 follows Milestone 1: both students share design, development, implementation, testing and documentation; Laian additionally initiated Colab work and managed GitHub. See the progress report.


### Colab follow-up — 13 December 2026

Rawnaq supplied screenshots of the actual Colab run: Python 3.13.18, 67 tests passed in 1.88 seconds, expected results for all four mock paths, and thread isolation true. The optional live demonstration was skipped because no API key was configured. The install output reported conflicts with unrelated preinstalled Colab libraries. After the user asked to finish the remaining checks, ChatGPT revised only the notebook runner and documentation to create a fresh virtual environment, install the unchanged exact pins there, run pip check, and execute every project command through the isolated interpreter. Local reruns on Python 3.12 and 3.13 passed 67 tests and all four mock paths, and pip check reported no broken requirements; the new notebook is not yet verified in Colab. No screenshot with account/browser details was published to GitHub.
