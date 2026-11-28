from src.agent import HospitalFlowAgent
from src.tools import ClinicTools
from src.state import StateManager


def test_agent_waits_for_human_approval():
    agent = HospitalFlowAgent()

    result = agent.run(
        "conversation_1",
        "The clinic is busy. Find a possible transfer.",
        human_approval=False
    )

    assert result["status"] == "waiting_for_approval"
    assert "proposal" in result


def test_agent_completes_approved_transfer():
    agent = HospitalFlowAgent()

    result = agent.run(
        "conversation_1",
        "The clinic is busy. Find a possible transfer.",
        human_approval=True
    )

    assert result["status"] == "completed"
    assert result["transfer"]["success"] is True
    assert result["notification"]["status"] == "simulated"


def test_agent_retries_temporary_write_failure():
    tools = ClinicTools()
    tools.inject_temporary_failure("reassign_patient")

    agent = HospitalFlowAgent(tools=tools)

    result = agent.run(
        "conversation_1",
        "Find a possible patient transfer.",
        human_approval=True
    )

    assert result["status"] == "completed"
    assert result["transfer"]["success"] is True


def test_agent_handles_temporary_read_failure():
    tools = ClinicTools()
    tools.inject_temporary_failure("get_clinic_state")

    agent = HospitalFlowAgent(tools=tools)

    result = agent.run(
        "conversation_1",
        "Check the clinic status.",
        human_approval=True
    )

    assert result["status"] == "temporary_failure"


def test_agent_does_not_transfer_without_approval():
    tools = ClinicTools()
    agent = HospitalFlowAgent(tools=tools)

    result = agent.run(
        "conversation_1",
        "Find a possible patient transfer.",
        human_approval=False
    )

    assert result["status"] == "waiting_for_approval"
    assert tools.patients["P1"]["doctor_id"] == "D1"


def test_agent_conversations_are_isolated():
    state_manager = StateManager()
    agent = HospitalFlowAgent(state_manager=state_manager)

    agent.run(
        "conversation_1",
        "Check the clinic.",
        human_approval=False
    )

    state1 = state_manager.get_state("conversation_1")
    state2 = state_manager.get_state("conversation_2")

    assert len(state1.history) > 0
    assert len(state2.history) == 0


def test_agent_respects_tool_call_limit():
    agent = HospitalFlowAgent()

    result = agent.run(
        "conversation_1",
        "Find a possible patient transfer.",
        human_approval=True
    )

    assert result["tool_calls"] <= 8
