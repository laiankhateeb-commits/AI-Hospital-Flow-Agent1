from copy import deepcopy

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class ConversationState:
    conversation_id: str
    status: str = "started"
    tool_calls: int = 0
    history: list = field(default_factory=list)
    decision_log: list = field(default_factory=list)
    pending_proposal: Optional[dict] = None


class StateManager:
    def __init__(self):
        self.conversations = {}

    def get_state(self, conversation_id):
        if not isinstance(conversation_id, str) or not conversation_id.strip():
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

    def clear_proposal(self, conversation_id):
        state = self.get_state(conversation_id)
        state.pending_proposal = None

    def compact_context(self, conversation_id):
        state = self.get_state(conversation_id)

        return {
            "conversation_id": state.conversation_id,
            "status": state.status,
            "pending_proposal": deepcopy(state.pending_proposal),
            "recent_decisions": deepcopy(state.decision_log[-5:])
        }

    def full_context(self, conversation_id):
        state = self.get_state(conversation_id)

        return {
            "conversation_id": state.conversation_id,
            "status": state.status,
            "history": deepcopy(state.history),
            "decision_log": deepcopy(state.decision_log),
            "pending_proposal": deepcopy(state.pending_proposal)
        }
