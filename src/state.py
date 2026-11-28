from dataclasses import dataclass, field


@dataclass
class ConversationState:
    conversation_id: str
    status: str = "started"
    history: list = field(default_factory=list)
    decision_log: list = field(default_factory=list)
    pending_proposal: dict | None = None


class StateManager:
    def __init__(self):
        self.conversations = {}

    def get_state(self, conversation_id):
        if not conversation_id:
            raise ValueError("Conversation ID is required")

        if conversation_id not in self.conversations:
            self.conversations[conversation_id] = ConversationState(
                conversation_id=conversation_id
            )

        return self.conversations[conversation_id]

    def add_history(self, conversation_id, message):
        state = self.get_state(conversation_id)
        state.history.append(message)

    def add_decision(self, conversation_id, decision):
        state = self.get_state(conversation_id)
        state.decision_log.append(decision)

    def set_proposal(self, conversation_id, proposal):
        state = self.get_state(conversation_id)
        state.pending_proposal = proposal
        state.status = "waiting_for_approval"

    def compact_context(self, conversation_id):
        state = self.get_state(conversation_id)

        return {
            "conversation_id": state.conversation_id,
            "status": state.status,
            "pending_proposal": state.pending_proposal,
            "recent_decisions": state.decision_log[-5:]
        }

    def full_context(self, conversation_id):
        state = self.get_state(conversation_id)

        return {
            "conversation_id": state.conversation_id,
            "status": state.status,
            "history": state.history,
            "decision_log": state.decision_log,
            "pending_proposal": state.pending_proposal
        }
