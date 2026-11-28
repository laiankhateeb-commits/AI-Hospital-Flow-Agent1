
# AI Hospital Flow Agent

## Project Overview
AI Hospital Flow Agent is an educational simulation that helps a clinic manager monitor doctor workload and suggest patient transfers between doctors of the same specialty.

The system uses synthetic data only.

## Main Features
- View clinic status.
- Estimate doctor workload.
- Check patient eligibility.
- Suggest patient transfers.
- Require human approval before transferring.
- Simulate patient notifications.
- Maintain separate state for each conversation.

## Tools
1. get_clinic_state
2. estimate_load
3. check_eligibility
4. reassign_patient
5. notify_patient

## Safety Rules
- No real patient data is used.
- No transfer without human approval.
- No transfer without an eligibility check.
- Notifications are simulated only.
- Patients are transferred only between doctors of the same specialty.

## Technologies
- Python
- Pytest
- Google Colab
- GitHub

## Installation
```bash
pip install -r requirements.txt
```

## Run Tests
```bash
python -m pytest -q
```

## Project Structure
```text
AI-Hospital-Flow-Agent/
├── README.md
├── requirements.txt
├── pytest.ini
├── src/
├── tests/
├── docs/
└── notebooks/
```

## Important Note
This project is a university educational simulation and is not intended for real clinical use.
