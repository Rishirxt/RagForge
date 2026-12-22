
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from backend.generation.providers.gemini import GeminiProvider


@pytest.fixture
def provider(monkeypatch):

    monkeypatch.setenv("GEMINI_API_KEY", "test-api-key")
    monkeypatch.delenv("GEMINI_MODEL", raising=False)

    fake_client = SimpleNamespace(
        aio=SimpleNamespace(
            models=SimpleNamespace(
                generate_content=AsyncMock(
                    return_value=SimpleNamespace(
                        text="This is a test response."
                    )
                )
            )
        )
    )

    monkeypatch.setattr(
        "backend.generation.providers.gemini.genai.Client",
        lambda api_key: fake_client,
    )

    return GeminiProvider(), fake_client


def test_provider_requires_api_key(monkeypatch):

    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    with pytest.raises(ValueError):
        GeminiProvider()


@pytest.mark.asyncio
async def test_gemini_generates_response(provider):

    gemini, fake_client = provider
    assert gemini.model == "gemini-2.5-flash"

    messages = [
        {
            "role": "system",
            "content": "Answer using the provided context.",
        },
        {
            "role": "user",
            "content": "What is RAG?",
        },
    ]

    response = await gemini.generate(messages)

    assert response == "This is a test response."

    fake_client.aio.models.generate_content.assert_awaited_once()


@pytest.mark.asyncio
async def test_gemini_rejects_empty_messages(provider):

    gemini, _ = provider

    with pytest.raises(ValueError):
        await gemini.generate([])


@pytest.mark.asyncio
async def test_gemini_rejects_unsupported_role(provider):

    gemini, _ = provider

    messages = [
        {
            "role": "developer",
            "content": "Some instruction",
        }
    ]

    with pytest.raises(ValueError):
        await gemini.generate(messages)
