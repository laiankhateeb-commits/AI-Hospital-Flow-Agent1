# AI Usage Appendix — AI Hospital Flow Agent
**Team:** Rawnaq Maghamsi and Lian Khatib

## Tools, dates and purpose
ChatGPT GPT-6 (team-reported, 28 November 2026): architecture, Python tools, state, tests, notebook and documentation. ChatGPT GPT-6.2 (30 November 2026): project review, corrections, testing and documentation.

## Instructions and incorporated work
Design synthetic clinic tools, workload estimates, same-specialty transfers, explicit proposal-specific approval, isolated conversations, controlled retries, tests, traces and Colab. AI-assisted revisions include validation of model output, stale proposal checks, optional live JSON adapter, counted retries, context snapshots, compact context supplied to the live adapter, prevention of non-improving mock transfers and permanent-error handling.

## Verification
Original 31 tests and revised 36 tests passed in the assistant environment. The team reproduced 36 passing tests in Colab after changing `pytest -v` to `python -m pytest -v` to fix a `src` import error. The team also ran the mock demonstration, retry, context comparison and isolation examples and saved notebook outputs to GitHub. The latest assistant revision passed 38 tests locally and reproduced both mock traces and the 621/410-character context comparison. The latest revision has not yet been rerun by the team in Colab. Live API execution and a fresh runtime remain unverified.

## Contributions and responsibility
Rawnaq Maghamsi: agent design, testing and documentation. Lian Khatib: code implementation, testing, Colab and GitHub. Both students must review and understand all submitted work. AI output may contain errors. Synthetic data and simulated notifications only; no real clinical use. Verify the original model/date before submission.
