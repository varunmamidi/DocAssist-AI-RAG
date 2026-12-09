from groq import AsyncGroq

from app.config import settings
from app.reliability import reliability_service

class LLMService:

    def __init__(self):

        self.client = AsyncGroq(
            api_key=settings.GROQ_API_KEY,
            timeout=settings.LLM_TIMEOUT_SECONDS,
            max_retries=0
        )

        self.model = settings.GROQ_MODEL

    async def generate_response(
        self,
        messages: list[dict]
    ) -> dict:

        async def make_request():

            return await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.1,
                max_completion_tokens=1024
            )

        response = await reliability_service.execute(
            make_request
        )

        if not response.choices:

            raise RuntimeError(
                "No response received from the LLM."
            )

        content = response.choices[0].message.content

        if not content or not content.strip():

            raise RuntimeError(
                "LLM returned an empty response."
            )

        usage = response.usage

        return {
            "answer": content.strip(),
            "model": response.model,
            "usage": {
                "prompt_tokens": (
                    usage.prompt_tokens if usage else 0
                ),
                "completion_tokens": (
                    usage.completion_tokens if usage else 0
                ),
                "total_tokens": (
                    usage.total_tokens if usage else 0
                )
            }
        }

llm_service = LLMService()