import asyncio
import logging
import random

from collections.abc import Awaitable, Callable
from typing import TypeVar

from groq import (
    APIConnectionError,
    APITimeoutError,
    APIStatusError
)

from app.config import settings

logger = logging.getLogger(__name__)

T = TypeVar("T")

class ReliabilityService:

    def __init__(self):

        self.max_attempts = settings.LLM_MAX_ATTEMPTS

        self.semaphore = asyncio.Semaphore(
            settings.LLM_MAX_CONCURRENT_REQUESTS
        )

    def is_retryable(self, error: Exception) -> bool:

        if isinstance(
            error,
            (APIConnectionError, APITimeoutError)
        ):
            return True

        if isinstance(error, APIStatusError):

            return error.status_code in {
                408,
                429,
                500,
                502,
                503,
                504
            }

        return False

    def calculate_delay(
        self,
        attempt: int,
        error: Exception
    ) -> float:

        delay = (2 ** (attempt - 1)) + random.uniform(
            0,
            0.5
        )

        response = getattr(error, "response", None)

        if response is not None:

            retry_after = response.headers.get(
                "retry-after"
            )

            if retry_after:

                try:

                    delay = max(
                        delay,
                        float(retry_after)
                    )

                except ValueError:

                    pass

        return delay

    async def execute(
        self,
        operation: Callable[[], Awaitable[T]]
    ) -> T:

        async with asyncio.timeout(
            settings.LLM_TOTAL_TIMEOUT_SECONDS
        ):

            async with self.semaphore:

                for attempt in range(
                    1,
                    self.max_attempts + 1
                ):

                    try:

                        return await operation()

                    except Exception as error:

                        if (
                            not self.is_retryable(error)
                            or attempt == self.max_attempts
                        ):

                            raise

                        delay = self.calculate_delay(
                            attempt,
                            error
                        )

                        logger.warning(
                            "LLM attempt %s failed. "
                            "Retrying in %.2f seconds.",
                            attempt,
                            delay
                        )

                        await asyncio.sleep(delay)

        raise RuntimeError(
            "LLM operation did not complete."
        )

reliability_service = ReliabilityService()