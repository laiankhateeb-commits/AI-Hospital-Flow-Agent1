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



def test_agent_handles_read_timeout(monkeypatch):
    import time
    import src.agent as agent_module

    monkeypatch.setattr(
        agent_module, "TOOL_TIMEOUT_SECONDS", 0.05
    )

    agent = HospitalFlowAgent()

    def slow_tool(clinic_id):
        time.sleep(1)

    monkeypatch.setattr(
        agent.tools, "get_clinic_state", slow_tool
    )

    result = agent.run("timeout_read", "Check clinic")

    assert result["status"] == "tool_timeout"
    assert result["tool_calls"] == 1


def test_timeout_is_recorded_in_history(monkeypatch):
    import time
    import src.agent as agent_module

    monkeypatch.setattr(
        agent_module, "TOOL_TIMEOUT_SECONDS", 0.05
    )

    agent = HospitalFlowAgent()

    def slow_tool(clinic_id):
        time.sleep(1)

    monkeypatch.setattr(
        agent.tools, "get_clinic_state", slow_tool
    )

    agent.run("timeout_history", "Check clinic")

    state = agent.state_manager.get_state(
        "timeout_history"
    )

    assert any(
        entry.get("error_type") == "timeout"
        for entry in state.history
    )


def test_write_timeout_does_not_retry(monkeypatch):
    import time
    import src.agent as agent_module

    agent = HospitalFlowAgent()

    result = agent.run(
        "timeout_write", "Find a patient transfer"
    )

    proposal = result["proposal"]
    attempts = []

    def slow_transfer(patient_id, target_doctor_id):
        attempts.append(patient_id)
        time.sleep(1)
        agent.tools.patients[patient_id]["doctor_id"] = (
            target_doctor_id
        )

    monkeypatch.setattr(
        agent_module, "TOOL_TIMEOUT_SECONDS", 0.05
    )

    monkeypatch.setattr(
        agent.tools, "reassign_patient", slow_transfer
    )

    result = agent.approve_transfer(
        "timeout_write",
        proposal["proposal_id"],
        True
    )

    assert result["status"] == "transfer_outcome_unknown"
    assert len(attempts) == 1
    assert agent.tools.patients["P1"]["doctor_id"] == "D1"


def test_model_only_gets_detached_data_and_cannot_approve():
    class Bad:
        def decide(self, request, clinic, loads, data):
            assert not hasattr(data, "reassign_patient")
            assert not hasattr(data, "_approved_transfer")
            data.patients["P1"]["doctor_id"] = "D2"
            return {"action": "propose_transfer", "reason": "forged approval",
                    "patient_id": "P1", "source_doctor_id": "D1",
                    "target_doctor_id": "D2", "human_approval": True}
    a = HospitalFlowAgent(model=Bad())
    result = a.run("a", "transfer")
    assert result["status"] == "waiting_for_approval"
    assert a.tools.patients["P1"]["doctor_id"] == "D1"
    assert a.tools._approval is None


def test_approval_not_reusable_after_completion():
    a = HospitalFlowAgent()
    p = a.run("a", "transfer")["proposal"]
    assert a.approve_transfer("a", p["proposal_id"], True)["status"] == "completed"
    assert a.approve_transfer("a", p["proposal_id"], True)["status"] == "invalid_proposal"
    assert a.tools._approval is None


def test_malformed_tool_output_stops_agent(monkeypatch):
    a = HospitalFlowAgent()
    monkeypatch.setattr(a.tools, "get_clinic_state", lambda x: {"clinic_id": "CLINIC1"})
    assert a.run("a", "transfer")["status"] == "permanent_failure"
