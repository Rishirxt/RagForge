
import pytest

from backend.generation.prompt_manager import PromptManager


def test_prompt_manager_builds_messages():
    manager = PromptManager()

    context = {
        "context_text": "[S1]\nEmployees must use secure passwords.",
        "sources": [],
    }

    messages = manager.build_messages(
        "What is the password policy?",
        context,
    )

    assert len(messages) == 2
    assert messages[0]["role"] == "system"
    assert messages[1]["role"] == "user"


def test_prompt_contains_question_and_context():
    manager = PromptManager()

    context = {
        "context_text": "[S1]\nPasswords must be changed regularly.",
        "sources": [],
    }

    messages = manager.build_messages(
        "When should passwords be changed?",
        context,
    )

    assert "When should passwords be changed?" in messages[1]["content"]
    assert "Passwords must be changed regularly." in messages[1]["content"]


def test_prompt_includes_no_context_message():
    manager = PromptManager()

    messages = manager.build_messages(
        "What is the policy?",
        {"context_text": ""},
    )

    assert "No relevant context" in messages[1]["content"]


def test_prompt_rejects_empty_question():
    manager = PromptManager()

    with pytest.raises(ValueError):
        manager.build_messages("   ", {"context_text": "Some context"})


def test_prompt_rejects_invalid_context():
    manager = PromptManager()

    with pytest.raises(TypeError):
        manager.build_messages("What is this?", "invalid context")


def test_system_prompt_requires_citations():
    manager = PromptManager()

    assert "cite" in manager.SYSTEM_PROMPT.lower()
    assert "invent facts" in manager.SYSTEM_PROMPT.lower()
