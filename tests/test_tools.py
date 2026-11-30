import pytest

from src.tools import ClinicTools, TemporaryToolError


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

    result = tools.reassign_patient("P1", "D2", True)

    assert result["success"] is True
    assert tools.patients["P1"]["doctor_id"] == "D2"


def test_reassign_patient_without_approval():
    tools = ClinicTools()

    with pytest.raises(PermissionError):
        tools.reassign_patient("P1", "D2", False)


def test_reassign_patient_temporary_failure():
    tools = ClinicTools()
    tools.inject_temporary_failure("reassign_patient")

    with pytest.raises(TemporaryToolError):
        tools.reassign_patient("P1", "D2", True)


def test_reassign_patient_wrong_specialty():
    tools = ClinicTools()

    result = tools.reassign_patient("P1", "D3", True)

    assert result["success"] is False
    assert result["reason"] == "Patient is not eligible"


# notify_patient tests

def test_notify_patient_valid():
    tools = ClinicTools()

    result = tools.notify_patient(
        "P1",
        "Your appointment has been reassigned.",
        True
    )

    assert result["success"] is True
    assert result["status"] == "simulated"


def test_notify_patient_without_approval():
    tools = ClinicTools()

    with pytest.raises(PermissionError):
        tools.notify_patient("P1", "Appointment update", False)


def test_notify_patient_temporary_failure():
    tools = ClinicTools()
    tools.inject_temporary_failure("notify_patient")

    with pytest.raises(TemporaryToolError):
        tools.notify_patient("P1", "Appointment update", True)


def test_notify_patient_empty_message():
    tools = ClinicTools()

    with pytest.raises(ValueError):
        tools.notify_patient("P1", "", True)


def test_reassign_invalid_patient():
    with pytest.raises(ValueError):
        ClinicTools().reassign_patient('P99','D2',True)
