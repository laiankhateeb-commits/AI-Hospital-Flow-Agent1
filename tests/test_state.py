from src.state import StateManager


def test_create_conversation_state():
    manager = StateManager()

    state = manager.get_state("conversation_1")

    assert state.conversation_id == "conversation_1"
    assert state.status == "started"


def test_conversations_are_isolated():
    manager = StateManager()

    state1 = manager.get_state("conversation_1")
    state2 = manager.get_state("conversation_2")

    manager.add_history("conversation_1", {"message": "Hello"})

    assert len(state1.history) == 1
    assert len(state2.history) == 0


def test_add_decision():
    manager = StateManager()

    manager.add_decision(
        "conversation_1",
        {"action": "propose_transfer"}
    )

    state = manager.get_state("conversation_1")

    assert len(state.decision_log) == 1


def test_set_proposal():
    manager = StateManager()

    proposal = {
        "patient_id": "P1",
        "target_doctor_id": "D2"
    }

    manager.set_proposal("conversation_1", proposal)

    state = manager.get_state("conversation_1")

    assert state.status == "waiting_for_approval"
    assert state.pending_proposal == proposal


def test_compact_context():
    manager = StateManager()

    for number in range(7):
        manager.add_decision(
            "conversation_1",
            {"decision_number": number}
        )

    context = manager.compact_context("conversation_1")

    assert len(context["recent_decisions"]) == 5


def test_full_context():
    manager = StateManager()

    manager.add_history(
        "conversation_1",
        {"message": "Check clinic status"}
    )

    context = manager.full_context("conversation_1")

    assert len(context["history"]) == 1


def test_empty_conversation_id():
    manager = StateManager()

    try:
        manager.get_state("")
        assert False
    except ValueError:
        assert True


def test_context_is_snapshot():
    manager = StateManager()
    manager.add_history('a', {'value': 'original'})
    manager.full_context('a')['history'][0]['value'] = 'changed'
    assert manager.full_context('a')['history'][0]['value'] == 'original'


def test_comparison_counts_and_loss(capsys):
    from src.context_comparison import run_comparison
    run_comparison()
    out = capsys.readouterr().out
    assert "| Full | 621 | 2 | 6 | P1 | True | None |" in out
    assert "| Compact | 410 | 0 | 5 | Not available in this context | False |" in out
    assert "decision 1" in out
