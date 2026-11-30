# AI Usage Appendix — AI Hospital Flow Agent

**Team:** Rawnaq Maghamsi and Laian khateeb

## Tools, dates and purpose
ChatGPT GPT-6 (team-reported, 28 November 2026): architecture, Python tools, state, tests, notebook and documentation.

ChatGPT GPT-6.2 (30 November 2026): project review, corrections, testing, debugging and documentation.

## Instructions and incorporated work
Design synthetic clinic tools, workload estimates, same-specialty transfers, explicit proposal-specific approval, isolated conversations, controlled retries, tests, traces and Colab.

AI-assisted revisions include validation of model output, stale proposal checks, optional live JSON adapter, counted retries, context snapshots, compact context supplied to the live adapter, prevention of non-improving mock transfers and permanent-error handling.

## Verification
The original 31 tests and revised 36 tests passed in the assistant environment.

The team reproduced 36 passing tests in Colab after changing `pytest -v` to `python -m pytest -v` to resolve a `src` import error.

The pre-timeout revision passed all 38 automated tests locally and in Google Colab on 30 November 2026. All eight notebook code cells executed successfully, with 38 tests passing in 0.22 seconds.

The team verified the mock demonstration, temporary failure recovery, simulated approval, patient reassignment, context comparison and conversation isolation. The notebook and execution outputs were saved to the project repository on GitHub.

## Limitations
Live API execution remains unverified because no API key is available. AI added a five-second Unix main-thread tool timeout, timeout history, and conservative handling of uncertain writes. AI corrected misplaced timeout tests and a syntax error directly in GitHub. On 30 November 2026, the team confirmed that all 41 tests passed in Google Colab, including the three new timeout tests.

The project uses synthetic data and simulated notifications only. It is not intended for real clinical use.

## Contributions and responsibility
- **Rawnaq Maghamsi:** Agent design, testing and documentation.
- **Laian khateeb:** Code implementation, testing, Colab and GitHub.

Both students retain responsibility for reviewing, understanding and validating all submitted work. AI-generated output may contain errors. The original reported model and date should be confirmed before submission.
