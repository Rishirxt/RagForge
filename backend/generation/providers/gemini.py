
import asyncio
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai.errors import APIError

from backend.generation.providers.base import BaseLLMProvider


load_dotenv()


class GeminiProvider(BaseLLMProvider):

    def __init__(
        self,
        model: str | None = None,
        temperature: float = 0.2,
        max_output_tokens: int = 1024,
        max_retries: int = 3,
    ):
        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError("GEMINI_API_KEY not found.")

        self.model = model or os.getenv(
            "GEMINI_MODEL",
            "gemini-2.5-flash",
        )

        self.temperature = temperature
        self.max_output_tokens = max_output_tokens
        self.max_retries = max_retries

        self.client = genai.Client(api_key=api_key)

    async def generate(
        self,
        messages: list[dict[str, str]],
    ) -> str:

        if not messages:
            raise ValueError("Messages cannot be empty.")

        system_instruction = None
        contents = []

        for message in messages:
            role = message.get("role")
            content = message.get("content", "")

            if not content.strip():
                continue

            if role == "system":
                system_instruction = content

            elif role in ("user", "assistant"):
                contents.append({
                    "role": "user" if role == "user" else "model",
                    "parts": [{"text": content}],
                })

            else:
                raise ValueError(f"Unsupported message role: {role}")

        if not contents:
            raise ValueError("No usable user messages provided.")

        config = types.GenerateContentConfig(
            system_instruction=system_instruction,
            temperature=self.temperature,
            max_output_tokens=self.max_output_tokens,
        )

        for attempt in range(self.max_retries):

            try:
                response = await self.client.aio.models.generate_content(
                    model=self.model,
                    contents=contents,
                    config=config,
                )

                if not response.text:
                    raise RuntimeError(
                        "Gemini returned an empty response."
                    )

                return response.text.strip()

            except APIError as error:
                status_code = getattr(error, "code", None)

                # Retry temporary server failures only.
                if (
                    status_code not in (500, 502, 503, 504)
                    or attempt == self.max_retries - 1
                ):
                    raise

                await asyncio.sleep(2 ** attempt)

        raise RuntimeError("Gemini generation failed.")
