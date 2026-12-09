from typing import Literal

from pydantic import BaseModel, ConfigDict, ValidationError


FALLBACK_MESSAGE = (
    "This information is not available "
    "in the uploaded document."
)


class GroundedResponse(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        strict=True
    )

    status: Literal[
        "ANSWER",
        "NOT_FOUND",
        "CLARIFICATION",
        "OFF_TOPIC"
    ]

    answer: str

    sources: list[int]


class GroundingValidator:

    def fallback_response(self) -> dict:

        return {
            "status": "NOT_FOUND",
            "answer": FALLBACK_MESSAGE,
            "sources": []
        }

    def validate(
        self,
        raw_response: str,
        retrieved_chunks: list[dict]
    ) -> dict:

        # Step 1: Parse and validate JSON
        try:

            response = GroundedResponse.model_validate_json(
                raw_response
            )

        except ValidationError:

            return self.fallback_response()

        answer = response.answer.strip()

        if not answer:
            return self.fallback_response()

        # Step 2: Get available page numbers
        available_pages = {
            chunk["page"]
            for chunk in retrieved_chunks
        }

        # Step 3: Handle missing information
        if response.status == "NOT_FOUND":

            return self.fallback_response()

        # Step 4: Handle non-factual responses
        if response.status in [
            "CLARIFICATION",
            "OFF_TOPIC"
        ]:

            if response.sources:
                return self.fallback_response()

            return {
                "status": response.status,
                "answer": answer,
                "sources": []
            }

        # Step 5: Validate factual answers
        if not response.sources:

            return self.fallback_response()

        # Step 6: Validate cited pages
        cited_pages = set(response.sources)

        if not cited_pages.issubset(
            available_pages
        ):

            return self.fallback_response()

        # Step 7: Return validated response
        return {
            "status": "ANSWER",
            "answer": answer,
            "sources": sorted(cited_pages)
        }


grounding_validator = GroundingValidator()