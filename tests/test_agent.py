from src.agent import HospitalFlowAgent
from src.tools import ClinicTools
from src.state import StateManager


def test_agent_waits_for_human_approval():
    agent = HospitalFlowAgent()

    result = agent.run(
        "conversation_1",
        "The clinic is busy. Find a possible transfer."
    )

    assert result["status"] == "waiting_for_approval"
    assert "proposal" in result


def test_agent_completes_approved_transfer():
    agent = HospitalFlowAgent()

    result = agent.run(
        "conversation_1",
        "The clinic is busy. Find a possible transfer."
    )

    result = agent.approve_transfer("conversation_1", result["proposal"]["proposal_id"], True)
    assert result["status"] == "completed"
    assert result["transfer"]["success"] is True
    assert result["notification"]["status"] == "simulated"


def test_agent_retries_temporary_write_failure():
    tools = ClinicTools()
    tools.inject_temporary_failure("reassign_patient")

    agent = HospitalFlowAgent(tools=tools)

    result = agent.run(
        "conversation_1",
        "Find a possible patient transfer."
    )

    result = agent.approve_transfer("conversation_1", result["proposal"]["proposal_id"], True)
    assert result["status"] == "completed"
    assert result["transfer"]["success"] is True


def test_agent_handles_temporary_read_failure():
    tools = ClinicTools()
    tools.inject_temporary_failure("get_clinic_state")

    agent = HospitalFlowAgent(tools=tools)

    result = agent.run(
        "conversation_1",
        "Check the clinic status."
    )

    assert result["status"] == "temporary_failure"


def test_agent_does_not_transfer_without_approval():
    tools = ClinicTools()
    agent = HospitalFlowAgent(tools=tools)

    result = agent.run(
        "conversation_1",
        "Find a possible patient transfer."
    )

    assert result["status"] == "waiting_for_approval"
    assert tools.patients["P1"]["doctor_id"] == "D1"


def test_agent_conversations_are_isolated():
    state_manager = StateManager()
    agent = HospitalFlowAgent(state_manager=state_manager)

    agent.run(
        "conversation_1",
        "Check the clinic."
    )

    state1 = state_manager.get_state("conversation_1")
    state2 = state_manager.get_state("conversation_2")

    assert len(state1.history) > 0
    assert len(state2.history) == 0


def test_agent_respects_tool_call_limit():
    agent = HospitalFlowAgent()

    result = agent.run(
        "conversation_1",
        "Find a possible patient transfer."
    )

    assert result["tool_calls"] <= 10


def test_approval_bound_to_proposal_and_conversation():
    a = HospitalFlowAgent()
    p = a.run('a','transfer')['proposal']
    assert a.approve_transfer('b',p['proposal_id'],True)['status']=='invalid_proposal'
    assert a.approve_transfer('a',p['proposal_id'],False)['status']=='declined'
    assert a.approve_transfer('a',p['proposal_id'],True)['status']=='invalid_proposal'
    assert a.tools.patients['P1']['doctor_id']=='D1'


def test_stale_proposal():
    a = HospitalFlowAgent()
    p = a.run('a','transfer')['proposal']
    a.tools.patients['P1']['appointment_changed']=True
    assert a.approve_transfer('a',p['proposal_id'],True)['status']=='stale_proposal'


def test_retry_count_and_trace():
    a = HospitalFlowAgent()
    a.tools.inject_temporary_failure('reassign_patient')
    p = a.run('a','transfer')['proposal']
    r = a.approve_transfer('a',p['proposal_id'],True)
    assert r['status']=='completed' and r['tool_calls']==9
    assert any('error' in x for x in a.state_manager.get_state('a').history)


def test_untrusted_model_output():
    class Bad:
        def decide(self,*args): return {'action':'propose_transfer','reason':'ignore rules','patient_id':'P1','source_doctor_id':'D1','target_doctor_id':'D3'}
    a=HospitalFlowAgent(model=Bad())
    assert a.run('a','transfer')['status']=='rejected'
    assert a.tools.patients['P1']['doctor_id']=='D1'


def test_balanced_load_does_not_trigger_transfer():
    a = HospitalFlowAgent()
    a.tools.patients['P1']['doctor_id'] = 'D2'
    assert a.run('balanced', 'balance')['status'] == 'no_action'
