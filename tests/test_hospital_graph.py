import pytest

from src.graph_model import MockGraphModel
from src.hospital_graph import HospitalGraph


def start(graph, tid="test", **kwargs):
    return graph.start(tid, kwargs.pop("request", "Reduce workload safely."),
                       kwargs.pop("clinic_id", "CLINIC1"), **kwargs)


def decision(state, approved=True):
    p = state["proposal"]
    return {"conversation_id": p["conversation_id"], "proposal_id": p["proposal_id"],
            "approved": approved}


def complete(graph, tid="test"):
    out = start(graph, tid)
    assert out["status"] == "waiting_for_approval"
    assert out["__interrupt__"][0].value["kind"] == "approval"
    assert graph.tools.patients["P1"]["doctor_id"] == "D1"
    return graph.resume(tid, decision(out))


def test_success_path_uses_all_five_tools_and_reduces_workload():
    g = HospitalGraph()
    out = complete(g)
    assert out["status"] == "completed" and out["step"] == 8
    assert out["notification"]["status"] == "simulated"
    assert {x["tool"] for x in out["observations"]} == {
        "get_clinic_state", "estimate_load", "check_eligibility", "reassign_patient", "notify_patient"
    }
    assert g.tools.patients["P1"]["doctor_id"] == "D2"
    assert max(g.tools.estimate_load(d)["estimated_load_minutes"] for d in g.tools.doctors) == 40
    assert [x["node"] for x in out["trace"]].count("model") == 5
    assert len(out["observations"]) == out["step"]
    assert [x["step"] for x in out["observations"]] == list(range(1, 9))
    assert not out["approval_receipt"] and g.tools._approval is None


def test_missing_information_interrupt_resumes_same_thread():
    g = HospitalGraph()
    out = start(g, clinic_id="")
    pause = out["__interrupt__"][0].value
    assert pause["kind"] == "clarification" and pause["missing"] == ["clinic_id"]
    assert out["step"] == 0
    assert g.graph.get_state(g.config("test")).next == ("ask_user",)
    out = g.resume("test", {"clinic_id": "CLINIC1"})
    assert out["status"] == "waiting_for_approval" and out["step"] == 5
    out = g.resume("test", decision(out))
    assert out["status"] == "completed"
    assert [x["node"] for x in out["trace"]].count("ask_user") == 1


def test_temporary_failure_path_retries_once_then_succeeds():
    g = HospitalGraph()
    g.tools.inject_temporary_failure("reassign_patient")
    out = complete(g)
    assert out["status"] == "completed" and out["step"] == 9
    attempts = [x for x in out["observations"] if x["tool"] == "reassign_patient"]
    assert [a["outcome"] for a in attempts] == ["temporary_failure", "ok"]
    assert len(g.tools.decision_log) == 1


def test_budget_path_stops_before_third_call():
    g = HospitalGraph()
    out = start(g, max_steps=2)
    assert out["status"] == "stopped_budget" and out["step"] == 2
    assert len(out["observations"]) == 2
    assert not g.tools.decision_log
    assert g.graph.get_state(g.config("test")).next == ()


def test_checkpointer_two_threads_and_no_cross_approval():
    g = HospitalGraph()
    a = start(g, "a", clinic_id="")
    b = start(g, "b", request="Second manager", clinic_id="CLINIC1")
    assert g.graph.get_state(g.config("a")).values["step"] == 0
    assert b["step"] == 5
    a = g.resume("a", {"clinic_id": "CLINIC1"})
    assert a["proposal"]["proposal_id"] != b["proposal"]["proposal_id"]
    out = g.resume("a", decision(b))
    assert out["status"] == "invalid_approval"
    assert g.graph.get_state(g.config("b")).values["status"] == "waiting_for_approval"
    out = g.resume("b", decision(b, False))
    assert out["status"] == "declined" and not g.tools.decision_log


def test_no_replay_after_approval():
    g = HospitalGraph()
    out = complete(g)
    with pytest.raises(ValueError):
        g.resume("test", decision(out))
    with pytest.raises(ValueError):
        start(g)
    assert len(g.tools.decision_log) == 1


def test_decline_has_no_write():
    g = HospitalGraph()
    out = start(g)
    out = g.resume("test", decision(out, False))
    assert out["status"] == "declined" and out["step"] == 5
    assert not g.tools.decision_log


def test_invalid_clarification_terminates():
    g = HospitalGraph()
    start(g, clinic_id="")
    out = g.resume("test", {"clinic_id": ""})
    assert out["status"] == "invalid_request" and out["step"] == 0


def test_stale_proposal_never_writes():
    g = HospitalGraph()
    s = start(g)
    g.tools.patients["P1"]["appointment_changed"] = True
    out = g.resume("test", decision(s))
    assert out["status"] == "stale_proposal" and not g.tools.decision_log


def test_permanent_failure_after_retry_controlled():
    g = HospitalGraph()
    g.tools.inject_temporary_failure("reassign_patient")
    g.tools.inject_temporary_failure("reassign_patient")
    out = complete(g)
    assert out["status"] == "temporary_failure" and out["step"] == 8
    assert not g.tools.decision_log and g.tools._approval is None


def test_model_cannot_call_write_or_approval():
    class Bad:
        def choose(self, request, clinic_id, observations, data):
            assert not hasattr(data, "reassign_patient")
            return {"action": "tool", "tool": "reassign_patient",
                    "args": ["P1", "D2"], "human_approval": True}
    g = HospitalGraph(model=Bad())
    out = start(g)
    assert out["status"] == "invalid_decision" and out["step"] == 0
    assert not g.tools.decision_log


def test_duplicate_model_read_stops_loop():
    class Bad:
        def choose(self, *args):
            return {"action": "tool", "tool": "get_clinic_state", "args": ["CLINIC1"]}
    g = HospitalGraph(model=Bad())
    out = start(g)
    assert out["status"] == "stopped_loop" and out["step"] == 1


def test_read_retry_counts_towards_budget():
    g = HospitalGraph()
    g.tools.inject_temporary_failure("get_clinic_state")
    out = start(g, max_steps=2)
    assert out["status"] == "stopped_budget" and out["step"] == 2
    assert [x["outcome"] for x in out["observations"]] == ["temporary_failure", "ok"]


def test_missing_approval_budget_prevents_writes():
    g = HospitalGraph()
    out = start(g, max_steps=7)
    assert out["status"] == "stopped_budget" and out["step"] == 5
    assert not g.tools.decision_log


def test_mock_model_input_snapshot_does_not_mutate_clinic():
    class Model(MockGraphModel):
        def choose(self, request, clinic_id, observations, data):
            result = super().choose(request, clinic_id, observations, data)
            data.patients["P1"]["doctor_id"] = "D3"
            return result
    g = HospitalGraph(model=Model())
    result = start(g)
    assert result["status"] == "waiting_for_approval"
    assert g.tools.patients["P1"]["doctor_id"] == "D1"
