# AI Usage Appendix — AI Hospital Flow Agent

**Team:** Rawnaq Maghamsi and Laian Khateeb

## Tools, Dates and Purpose

- **ChatGPT GPT-6 (28 November 2026):** Used for project architecture, Python tools, state management, tests, notebook development and documentation.
- **ChatGPT GPT-6 (30 November 2026):** Used for project review, code corrections, testing, debugging and documentation.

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

The notebook and project documentation are available in the GitHub repository.

## Limitations

Live API execution remains unverified because no API key was available during testing.

The project uses synthetic data and simulated notifications only. Tool timeouts are implemented with a five-second timeout for tool execution on Unix main-thread environments. Uncertain write operations are not automatically retried after a timeout.

The system is an educational simulation and is not intended for real clinical use.

## Contributions and Responsibility

- **Rawnaq Maghamsi:** Collaborative project design, development, implementation, testing and documentation.
- **Laian Khateeb:** Collaborative project design, development, implementation, testing and documentation; additionally initiated the Google Colab work and managed the GitHub repository.

Both team members participated in reviewing and validating the project. Both retain responsibility for understanding and checking the submitted work.

AI-generated content was reviewed and tested by the team before being incorporated into the project.
