
# AI Hospital Flow Agent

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
- No patient transfer occurs without human approval.
- Patient eligibility must be checked before a transfer.
- Transfers are allowed only between doctors of the same specialty.
- Notifications are simulated and are not sent to real patients.

## Technologies

- Python 3.10+ on Unix/Linux (main-thread execution for tool timeouts)
- Pytest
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

## Run Tests

```bash
python -m pytest -v
```

## Run the Demo

```bash
python -m src.demo
```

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
│   ├── context_comparison.py
│   ├── demo.py
│   ├── state.py
│   └── tools.py
├── tests/
│   ├── test_agent.py
│   ├── test_state.py
│   └── test_tools.py
├── docs/
│   ├── ai_usage.md
│   └── milestone1.md
├── notebooks/
│   └── hospital_flow_demo1.ipynb
└── docs/traces/
    ├── successful_run.json
    └── temporary_failure_run.json
```

## Limitations

- Default mode uses a deterministic mock; optional live mode uses an OpenAI JSON decision adapter.
- The mock does not interpret natural language; live mode requires an API key and has not been verified.
- The clinic and patient data is synthetic.
- Notifications are simulated and are not sent to real patients.
- The project is an educational prototype and is not intended for real clinical decisions or hospital operations.


## Optional live mode
Set `OPENAI_API_KEY` in the environment or Colab Secrets; optionally set `OPENAI_MODEL` (default `gpt-4o-mini`). Never commit keys. The demo simulates manager approval after a proposal; application callers must explicitly approve the proposal ID. Maximum 10 external tool attempts per proposal lifecycle, including retries. Each agent tool attempt has a five-second timeout. Timed-out writes are not automatically retried because their outcome may be unknown. The timeout does not roll back completed side effects.
