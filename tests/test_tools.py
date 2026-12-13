import pytest

from src.tools import ClinicTools, TemporaryToolError, NOTIFICATION_MESSAGE


def approval(tools, patient='P1', source='D1', target='D2'):
    # Simulated trusted application callback, not a model tool.
    return tools._approved_transfer('conversation', 'proposal', patient, source, target)


# get_clinic_state tests

def test_get_clinic_state_valid():
    tools = ClinicTools()

    result = tools.get_clinic_state("CLINIC1")

    assert result["clinic_id"] == "CLINIC1"
    assert len(result["doctors"]) == 3


def test_get_clinic_state_invalid_clinic():
    tools = ClinicTools()

    with pytest.raises(ValueError):
        tools.get_clinic_state("UNKNOWN")


def test_get_clinic_state_temporary_failure():
    tools = ClinicTools()
    tools.inject_temporary_failure("get_clinic_state")

    with pytest.raises(TemporaryToolError):
        tools.get_clinic_state("CLINIC1")


# estimate_load tests

def test_estimate_load_valid():
    tools = ClinicTools()

    result = tools.estimate_load("D1")

    assert result["doctor_id"] == "D1"
    assert result["estimated_load_minutes"] == 60


def test_estimate_load_invalid_doctor():
    tools = ClinicTools()

    with pytest.raises(ValueError):
        tools.estimate_load("D99")


def test_estimate_load_temporary_failure():
    tools = ClinicTools()
    tools.inject_temporary_failure("estimate_load")

    with pytest.raises(TemporaryToolError):
        tools.estimate_load("D1")


# check_eligibility tests

def test_check_eligibility_valid():
    tools = ClinicTools()

    result = tools.check_eligibility("P1", "D2")

    assert result["eligible"] is True


def test_check_eligibility_invalid_patient():
    tools = ClinicTools()

    with pytest.raises(ValueError):
        tools.check_eligibility("P99", "D2")


def test_check_eligibility_temporary_failure():
    tools = ClinicTools()
    tools.inject_temporary_failure("check_eligibility")

    with pytest.raises(TemporaryToolError):
        tools.check_eligibility("P1", "D2")


# reassign_patient tests

def test_reassign_patient_valid():
    tools = ClinicTools()

    with approval(tools):
        result = tools.reassign_patient("P1", "D2")

    assert result["success"] is True
    assert tools.patients["P1"]["doctor_id"] == "D2"


def test_reassign_patient_without_approval():
    tools = ClinicTools()

    with pytest.raises(PermissionError):
        tools.reassign_patient("P1", "D2")


def test_reassign_patient_temporary_failure():
    tools = ClinicTools()
    tools.inject_temporary_failure("reassign_patient")

    with approval(tools), pytest.raises(TemporaryToolError):
        tools.reassign_patient("P1", "D2")


def test_reassign_patient_wrong_specialty():
    tools = ClinicTools()

    with approval(tools, target="D3"):
        result = tools.reassign_patient("P1", "D3")

    assert result["success"] is False
    assert result["reason"] == "Patient is not eligible"


# notify_patient tests

def test_notify_patient_valid():
    tools = ClinicTools()

    with approval(tools):
        tools.reassign_patient("P1", "D2")
        result = tools.notify_patient("P1", NOTIFICATION_MESSAGE)

    assert result["success"] is True
    assert result["status"] == "simulated"


def test_notify_patient_without_approval():
    tools = ClinicTools()

    with pytest.raises(PermissionError):
        tools.notify_patient("P1", NOTIFICATION_MESSAGE)


def test_notify_patient_temporary_failure():
    tools = ClinicTools()
    tools.inject_temporary_failure("notify_patient")

    with approval(tools):
        tools.reassign_patient("P1", "D2")
        with pytest.raises(TemporaryToolError):
            tools.notify_patient("P1", NOTIFICATION_MESSAGE)


def test_notify_patient_empty_message():
    tools = ClinicTools()

    with pytest.raises(ValueError):
        tools.notify_patient("P1", "")


def test_reassign_invalid_patient():
    tools = ClinicTools()
    with approval(tools, patient="P99"), pytest.raises(ValueError):
        tools.reassign_patient("P99", "D2")


def test_forged_boolean_is_not_a_tool_argument():
    tools = ClinicTools()
    with pytest.raises(TypeError):
        tools.reassign_patient("P1", "D2", human_approval=True)
    with pytest.raises(TypeError):
        tools.notify_patient("P1", NOTIFICATION_MESSAGE, human_approval=True)
    assert tools.patients["P1"]["doctor_id"] == "D1"


def test_approval_cannot_be_reused_or_changed():
    tools = ClinicTools()
    with approval(tools):
        with pytest.raises(PermissionError):
            tools.reassign_patient("P2", "D2")
        with pytest.raises(PermissionError):
            tools.reassign_patient("P1", "D3")
        assert tools.reassign_patient("P1", "D2")["success"]
        with pytest.raises(PermissionError):
            tools.reassign_patient("P1", "D2")
        assert tools.notify_patient("P1", NOTIFICATION_MESSAGE)["success"]
        with pytest.raises(PermissionError):
            tools.notify_patient("P1", NOTIFICATION_MESSAGE)
    with pytest.raises(PermissionError):
        tools.notify_patient("P1", NOTIFICATION_MESSAGE)


def test_notification_requires_transfer_and_correct_patient_and_message():
    tools = ClinicTools()
    with approval(tools):
        with pytest.raises(PermissionError):
            tools.notify_patient("P1", NOTIFICATION_MESSAGE)
        tools.reassign_patient("P1", "D2")
        with pytest.raises(PermissionError):
            tools.notify_patient("P2", NOTIFICATION_MESSAGE)
        with pytest.raises(PermissionError):
            tools.notify_patient("P1", "Different message")


def test_approval_is_cleared_after_exception():
    tools = ClinicTools()
    with pytest.raises(RuntimeError):
        with approval(tools):
            raise RuntimeError("simulated error")
    with pytest.raises(PermissionError):
        tools.reassign_patient("P1", "D2")


def test_all_tool_contracts_reject_bad_input_types():
    tools = ClinicTools()
    calls = [
        (tools.get_clinic_state, (1,)),
        (tools.estimate_load, (None,)),
        (tools.check_eligibility, ("P1", [])),
        (tools.reassign_patient, (False, "D2")),
        (tools.notify_patient, ("P1", 5)),
    ]
    for function, args in calls:
        with pytest.raises(ValueError):
            function(*args)


def test_output_contract_rejects_malformed_nested_data(monkeypatch):
    tools = ClinicTools()
    monkeypatch.setitem(tools.doctors["D1"], "capacity", "eight")
    with pytest.raises(ValueError):
        tools.get_clinic_state("CLINIC1")


def test_approval_rechecks_source_inside_write_tool():
    tools = ClinicTools()
    with approval(tools):
        tools.patients["P1"]["doctor_id"] = "D3"
        assert tools.reassign_patient("P1", "D2")["success"] is False
        assert tools.patients["P1"]["doctor_id"] == "D3"
