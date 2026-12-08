
from unittest.mock import patch, MagicMock

from chat_engine import generate_ai_reply


def test_ai_prompt_preserves_faq_uncertainty():
    evidence = [
        {
            "id": "CYF-T1-006",
            "tier": "T1",
            "question": "What level of English is required?",
            "answer": (
                "Intro to Programming requires B2 English. "
                "CYF still needs to confirm the precise "
                "requirement for each stage."
            ),
            "source_urls": [],
        }
    ]

    mock_response = MagicMock()
    mock_response.choices[0].message.content = "Test response"

    with patch("chat_engine.OpenAI") as mock_openai:
        mock_openai.return_value.chat.completions.create.return_value = (
            mock_response
        )

        generate_ai_reply(
            search_query="What English level do I need?",
            user_role="trainee",
            evidence=evidence,
            history=[],
        )

        call_kwargs = (
            mock_openai.return_value
            .chat.completions.create.call_args.kwargs
        )

    system_message = call_kwargs["messages"][0]["content"]

    assert "Preserve important qualifications" in system_message
    assert "do not present it as definitively confirmed" in system_message
    assert "CYF still needs to confirm" in system_message


def test_ai_prompt_requires_supported_partial_answers():
    evidence = [
        {
            "id": "CYF-T5-008",
            "tier": 5,
            "question": "How do I return my CYF laptop?",
            "answer": (
                "You must package the laptop along with "
                "all accessories, including the charger."
            ),
            "source_urls": [],
        }
    ]

    mock_response = MagicMock()
    mock_response.choices[0].message.content = "Test response"

    with patch("chat_engine.OpenAI") as mock_openai:
        mock_openai.return_value.chat.completions.create.return_value = (
            mock_response
        )

        generate_ai_reply(
            search_query=(
                "What happens if I have lost the charger "
                "and need to return my CYF laptop?"
            ),
            user_role="trainee",
            evidence=evidence,
            history=[],
        )

        call_kwargs = (
            mock_openai.return_value
            .chat.completions.create.call_args.kwargs
        )

    system_message = call_kwargs["messages"][0]["content"]
    policy = " ".join(system_message.lower().split())

    assert "do not omit relevant supported information" in policy
    assert "answer the supported part before acknowledging uncertainty" in policy
    assert "including the charger" in policy


def test_empty_ai_response_uses_laptop_brand_fallback():
    mock_response = MagicMock()
    mock_response.choices[0].message.content = ""

    with patch("chat_engine.OpenAI") as mock_openai:
        mock_openai.return_value.chat.completions.create.return_value = (
            mock_response
        )

        reply = generate_ai_reply(
            search_query="What brand are the CYF laptops?",
            user_role="trainee",
            evidence=[],
            history=[],
        )

    reply = reply.lower()

    assert "can't confirm" in reply
    assert "brand" in reply
    assert "cyf team" in reply
    assert "become-a-student" not in reply


def test_none_ai_response_uses_trainee_support_fallback():
    mock_response = MagicMock()
    mock_response.choices[0].message.content = None

    with patch("chat_engine.OpenAI") as mock_openai:
        mock_openai.return_value.chat.completions.create.return_value = (
            mock_response
        )

        reply = generate_ai_reply(
            search_query="What happens if I miss my Saturday class?",
            user_role="trainee",
            evidence=[],
            history=[],
        )

    reply = reply.lower()

    assert "can't confirm" in reply
    assert "cyf team" in reply
    assert "become-a-student" not in reply


def test_empty_ai_response_preserves_volunteer_fallback():
    mock_response = MagicMock()
    mock_response.choices[0].message.content = ""

    with patch("chat_engine.OpenAI") as mock_openai:
        mock_openai.return_value.chat.completions.create.return_value = (
            mock_response
        )

        reply = generate_ai_reply(
            search_query="What brand are the laptops?",
            user_role="volunteer",
            evidence=[],
            history=[],
        )

    reply = reply.lower()

    assert "can't confirm" in reply
    assert "volunteer team" in reply
    assert "become-a-student" not in reply