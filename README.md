# AI Hospital Flow Agent

**Team:** Rawnaq Maghamsi and Laian Khateeb

**Milestone 2:** LangGraph orchestration. See [design and four paths](docs/milestone2.md), [progress report](docs/progress_report.md), and [AI usage appendix](docs/ai_usage.md). Milestone 1’s sequential implementation remains available for comparison.

## Project Overview

AI Hospital Flow Agent is an educational simulation that helps a clinic manager monitor doctor workloads and suggest patient transfers between doctors of the same specialty.

The system uses synthetic data only.

## Main Features

- View the current clinic status.
- Estimate doctor workloads.
- Check patient transfer eligibility.
- Suggest possible patient transfers.
- Require explicit human approval before transferring a patient.
- Simulate patient notifications.
- Maintain separate state for each conversation.
- Handle temporary tool failures using a retry mechanism.
- Compare full conversation history with compact context.

## Tools

1. `get_clinic_state`
2. `estimate_load`
3. `check_eligibility`
4. `reassign_patient`
5. `notify_patient`

## Safety Rules

- No real patient data is used.
- No patient transfer occurs without a matching application-controlled approval. Write tools do not accept a boolean approval argument.
- All five tools enforce executable input/output contracts in `src/contracts.py`.
- Patient eligibility must be checked before a transfer.
- Transfers are allowed only between doctors of the same specialty.
- Notifications are simulated and are not sent to real patients.

## Technologies

- Python 3.10+ on Unix/Linux (main-thread execution for tool timeouts)
- Pytest
- LangGraph (pinned release 1.0.10, course version to confirm)
- Google Colab
- GitHub

## Installation

Clone the repository:

```bash
git clone https://github.com/laiankhateeb-commits/AI-Hospital-Flow-Agent1.git
cd AI-Hospital-Flow-Agent1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Google Colab Notebook

Open the project notebook in Google Colab:

[Open in Colab](https://colab.research.google.com/github/laiankhateeb-commits/AI-Hospital-Flow-Agent1/blob/main/notebooks/hospital_flow_demo1.ipynb)

## Team Contributions

**Laian Khateeb:** Contributed to project design, development, implementation, and testing. Initiated and organized the Google Colab workflow, managed the GitHub repository, executed the final notebook verification, and verified the four graph execution paths and conversation thread isolation.

**Rawnaq Maghamsi:** Collaborated on project design, development, implementation, testing, and documentation, and contributed instructor feedback and course requirements.

Both team members collaborated throughout the project and are responsible for understanding and reviewing the final implementation.

## Run Tests

```bash
python -m pytest -v
```

## Milestone 2 — Run the graph

```bash
python -m src.graph_demo
```

This command uses the offline deterministic mock, explicitly simulated human approval, and prints actual graph stream updates and checkpoint results for four paths (success, clarification, temporary failure, budget exhaustion), plus two separate threads. JSON evidence is regenerated in `docs/graph_traces/`. The 67-test suite includes the original 52 tests and 15 graph tests.

The graph is compiled with an in-memory checkpointer and uses real `interrupt` / `Command(resume=...)` for missing information and approval. For the diagram and orchestration details, see [Milestone 2](docs/milestone2.md). Review [Tool Contracts](docs/tool_contracts.md) for the unchanged runtime schemas.

Optional live graph (requires an API key via environment or Colab Secrets; prompts for synthetic approval unless simulation is explicitly selected):
```bash
python -m src.graph_demo --live
```

On 13 December 2026, the team ran the notebook in Google Colab (Python 3.13.18): 67/67 tests passed in 1.88 seconds. On 15 December 2026, the final isolated notebook was executed successfully. The dependency setup, graph demo, and four mock execution paths completed without errors: success (8 steps), missing information (8 steps), temporary failure (9 steps), and budget exhaustion (stopped_budget after 2 steps). Thread isolation was confirmed as true. No API key was configured, so the optional live model was skipped. The final isolated runner also passed all 67 tests locally on Python 3.12 and 3.13, with pip check reporting no broken requirements. See [Colab verification](docs/colab_verification.md). Live API execution and the course-specific LangGraph version remain unverified.

## Milestone 1 — Run the Demo

```bash
python -m src.demo
```

The CLI prompts for approval for each proposal. For automated tests and reproducible traces, run `python -m src.demo --simulate-approval` (explicitly simulated human decisions).

## Run Context Comparison

```bash
python -m src.context_comparison
```

## Project Structure

```text
AI-Hospital-Flow-Agent1/
├── README.md
├── requirements.txt
├── pytest.ini
├── src/
│   ├── __init__.py
│   ├── agent.py
│   ├── contracts.py
│   ├── graph_model.py
│   ├── hospital_graph.py
│   ├── graph_demo.py
│   ├── context_comparison.py
│   ├── demo.py
│   ├── state.py
│   └── tools.py
├── tests/
│   ├── test_agent.py
│   ├── test_hospital_graph.py
│   ├── test_state.py
│   └── test_tools.py
├── docs/
│   ├── ai_usage.md
│   ├── milestone1.md
│   ├── milestone2.md
│   ├── progress_report.md
│   ├── colab_verification.md
│   ├── graph_traces/     # five generated JSON evidence files
│   ├── tool_contracts.md
│   └── traces/
│       ├── successful_run.json
│       └── temporary_failure_run.json
└── notebooks/
    └── hospital_flow_demo1.ipynb
```

## Limitations

- Default mode uses a deterministic mock; optional live mode uses an OpenAI JSON decision adapter.
- The mock does not interpret natural language; live mode requires an API key and has not been verified.
- Clinic and patient data are synthetic.
- Notifications are simulated and are not sent to real patients.
- The project is an educational prototype and is not intended for real clinical decisions or hospital operations.

## Optional Live Mode

Set `OPENAI_API_KEY` in the environment or Colab Secrets. Optionally set `OPENAI_MODEL` (default: `gpt-4o-mini`). Never commit API keys.

The interactive demo asks the manager to approve the exact proposal; application callers must use the trusted callback with its conversation and proposal IDs. The model receives detached data, not tool objects. For automated demos only, the explicit simulation flag substitutes for the human input. No real user authentication is implemented.

The current implementation allows a maximum of ten external tool attempts per lifecycle, including retries. Each agent tool attempt has a five-second timeout on supported Unix main-thread execution. Timed-out writes are not automatically retried because their outcome may be unknown. A timeout does not roll back completed side effects.
