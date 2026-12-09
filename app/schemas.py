from typing import Literal

from pydantic import (
    BaseModel,
    Field,
    field_validator
)


class UploadResponse(BaseModel):

    message: str
    bot_id: str
    document_id: str
    conversation_id: str
    filename: str
    total_pages: int
    total_chunks: int
    total_embeddings: int


class BotResponse(BaseModel):

    bot_id: str
    name: str


class ChatRequest(BaseModel):

    conversation_id: str = Field(
        min_length=1
    )

    message: str = Field(
        min_length=1,
        max_length=1000
    )

    @field_validator("message", "conversation_id")
    @classmethod
    def validate_non_empty(cls, value: str):

        value = value.strip()

        if not value:
            raise ValueError(
                "Value cannot be empty."
            )

        return value


class ChatResponse(BaseModel):

    conversation_id: str

    status: Literal[
        "ANSWER",
        "NOT_FOUND",
        "CLARIFICATION",
        "OFF_TOPIC"
    ]

    answer: str

    sources: list[int]

    model: str | None = None


class ResetRequest(BaseModel):

    conversation_id: str = Field(
        min_length=1
    )

    @field_validator("conversation_id")
    @classmethod
    def validate_conversation_id(cls, value: str):

        value = value.strip()

        if not value:
            raise ValueError(
                "Conversation ID cannot be empty."
            )

        return value


class ResetResponse(BaseModel):

    message: str

    conversation_id: str