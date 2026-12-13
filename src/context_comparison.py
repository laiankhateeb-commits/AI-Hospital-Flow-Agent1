
import json
from src.state import StateManager


def answer_question(context):
    """A deterministic mock answer based on the available context."""
    for message in context.get("history", []):
        if (
            isinstance(message, dict)
            and message.get("fact") == "initial_transfer_candidate"
        ):
            return message["value"]

    return "Not available in this context"


def run_comparison():
    manager = StateManager()
    conversation_id = "context_comparison_demo"

    # An earlier fact stored in the conversation history
    manager.add_history(
        conversation_id,
        {
            "fact": "initial_transfer_candidate",
            "value": "P1"
        }
    )

    manager.add_history(
        conversation_id,
        {
            "role": "manager",
            "content": "Which patient was initially considered for transfer?"
        }
    )

    # Add six later decisions.
    # Compact context keeps only the five most recent decisions.
    for number in range(1, 7):
        manager.add_decision(
            conversation_id,
            {
                "decision_number": number,
                "description": f"Later decision {number}"
            }
        )

    question = "Which patient was initially considered for transfer?"
    expected_answer = "P1"

    full_context = manager.full_context(conversation_id)
    compact_context = manager.compact_context(conversation_id)

    full_answer = answer_question(full_context)
    compact_answer = answer_question(compact_context)

    full_size = len(json.dumps(full_context, ensure_ascii=False))
    compact_size = len(json.dumps(compact_context, ensure_ascii=False))

    full_messages = len(full_context["history"])
    compact_messages = len(compact_context.get("history", []))
    full_decisions = len(full_context["decision_log"])
    compact_decisions = len(compact_context["recent_decisions"])

    print("QUESTION:", question)
    print("\nFULL CONTEXT")
    print("Size:", full_size, "characters")
    print("Answer:", full_answer)
    print("Correct:", full_answer == expected_answer)

    print("\nCOMPACT CONTEXT")
    print("Size:", compact_size, "characters")
    print("Answer:", compact_answer)
    print("Correct:", compact_answer == expected_answer)

    print("\nCOMPARISON")
    print("| Context | Characters | History messages | Decision records | Answer | Correct? | Information lost |")
    print("|---|---:|---:|---:|---|---|---|")
    print(f"| Full | {full_size} | {full_messages} | {full_decisions} | {full_answer} | {full_answer == expected_answer} | None |")
    print(f"| Compact | {compact_size} | {compact_messages} | {compact_decisions} | {compact_answer} | {compact_answer == expected_answer} | Initial candidate P1, original question, decision 1 |")

    print("\nInformation lost in compact context:")
    print("The initial transfer candidate (P1) was stored in the full history.")
    print("It was not included in the compact context.")


if __name__ == "__main__":
    run_comparison()
