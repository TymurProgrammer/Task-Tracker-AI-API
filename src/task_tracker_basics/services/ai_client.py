from functools import lru_cache

from google import genai
from google.genai import types
from google.genai.errors import APIError

import httpx

from task_tracker_basics.config import settings

class AIServiceError(Exception):
    pass


class GeminiClient:
    def __init__(self, api_key: str, model_name: str, timeout_seconds: float = 10):
        self.model_name = model_name
        self._client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(timeout=int(timeout_seconds * 1000)),
            ).aio

    async def summarize(self, text: str) -> str:
        if not text or not text.strip():
            return ""
        
        prompt = (
            "Зроби короткий та чіткий підсумок наступного завдання або його опису. "
            "Виділи основну суть у 1-3 реченнях українською мовою:\n\n"
            f"{text}"
        )

        try:
            response = await self._client.models.generate_content(
                model = self.model_name,
                contents=prompt,
                config=types.GenerateContentConfig(thinking_config=types.ThinkingConfig(thinking_level="low")),
            )
        except (APIError, httpx.TimeoutException) as e:
            raise AIServiceError(f"AI-provider raised exception {e.code}") from e
            
        if response.text:
            return response.text.strip()
        raise AIServiceError("Problems with response")

@lru_cache
def get_ai_client() -> GeminiClient:
    return GeminiClient(api_key=settings.gemini_api_key, model_name=settings.gemini_model)


