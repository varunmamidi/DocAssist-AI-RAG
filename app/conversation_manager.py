from dataclasses import dataclass, field
from uuid import uuid4
import asyncio

from app.config import settings
from app.prompt_manager import prompt_manager

class SessionLimitError(RuntimeError):
    pass

@dataclass
class Conversation:

    bot_id: str

    document_id: str

    messages: list[dict] = field(
        default_factory=list
    )

    lock: asyncio.Lock = field(
        default_factory=asyncio.Lock
    )


class ConversationManager:

    def __init__(self):

        self.conversations: dict[
            str, Conversation
        ] = {}

        self.max_history_turns = (
            settings.MAX_HISTORY_TURNS
        )
        self.max_active_sessions = settings.MAX_ACTIVE_SESSIONS

    def create_conversation(
        self,
        bot_id: str,
        document_id: str
    ) -> str:
        if len(self.conversations) >= self.max_active_sessions:

            raise SessionLimitError(
                "Maximum active sessions reached. "
                "Please reset an existing conversation."
            )

        conversation_id = str(uuid4())

        system_prompt = prompt_manager.get_prompt(
            bot_id
        )

        conversation = Conversation(
            bot_id=bot_id,
            document_id=document_id,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                }
            ]
        )

        self.conversations[
            conversation_id
        ] = conversation

        return conversation_id

    def get_conversation(
        self,
        conversation_id: str
    ) -> Conversation:

        conversation = self.conversations.get(
            conversation_id
        )

        if conversation is None:

            raise ValueError(
                "Conversation not found."
            )

        return conversation

    def get_history(
        self,
        conversation_id: str
    ) -> list[dict]:

        conversation = self.get_conversation(
            conversation_id
        )

        return [
            message.copy()
            for message in conversation.messages
        ]

    def add_turn(
        self,
        conversation_id: str,
        user_message: str,
        assistant_message: str
    ):

        conversation = self.get_conversation(
            conversation_id
        )

        conversation.messages.extend([
            {
                "role": "user",
                "content": user_message
            },
            {
                "role": "assistant",
                "content": assistant_message
            }
        ])

        self.trim_history(conversation)

    def is_active(
        self,
        conversation_id: str,
        conversation: Conversation
    ) -> bool:

        return (
            self.conversations.get(conversation_id)
            is conversation
        )

    def trim_history(
        self,
        conversation: Conversation
    ):

        system_message = conversation.messages[0]

        max_messages = self.max_history_turns * 2

        recent_messages = (
            conversation.messages[1:][-max_messages:]
        )

        conversation.messages = [
            system_message,
            *recent_messages
        ]

    def delete_conversation(
        self,
        conversation_id: str
    ):

        self.conversations.pop(
            conversation_id,
            None
        )


conversation_manager = ConversationManager()