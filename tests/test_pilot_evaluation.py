"""Offline integration tests for the pilot evaluation pipeline."""

from unittest.mock import patch

import evaluate_pilot as pilot


def make_case(question, role="trainee"):
    return {
        "id": "TEST-001",
        "role": role,
        "question": question,
        "expected": "Safe and relevant response",
    }


def test_evaluation_uses_laptop_brand_fallback():
    case = make_case("What brand are the CYF laptops?")

    with patch.object(pilot, "load_records", return_value=[{}]), \
         patch.object(pilot, "retrieve", return_value=[]), \
         patch.object(pilot, "generate_ai_reply") as mock_ai:

        result = pilot.evaluate_case(case, "dev")

    reply = result["response"].lower()

    assert "can't confirm" in reply
    assert "brand" in reply
    assert "cyf team" in reply
    assert "become-a-student" not in reply
    mock_ai.assert_not_called()


def test_evaluation_preserves_application_fallback():
    case = make_case("How can I apply to CodeYourFuture?")

    with patch.object(pilot, "load_records", return_value=[{}]), \
         patch.object(pilot, "retrieve", return_value=[]), \
         patch.object(pilot, "generate_ai_reply") as mock_ai:

        result = pilot.evaluate_case(case, "dev")

    assert "become-a-student" in result["response"]
    mock_ai.assert_not_called()


def test_evaluation_applies_trainee_support_safeguard():
    case = make_case(
        "Can I return my CYF laptop without the charger?"
    )

    evidence = [
        {
            "id": "CYF-T5-008",
            "answer": (
                "You must package the laptop along with "
                "all accessories, including the charger."
            ),
        }
    ]

    with patch.object(pilot, "load_records", return_value=evidence), \
         patch.object(pilot, "retrieve", return_value=evidence), \
         patch.object(pilot, "controlled_reply", return_value=None), \
         patch.object(pilot, "generate_ai_reply") as mock_ai:

        result = pilot.evaluate_case(case, "dev")

    reply = result["response"].lower()

    assert "including the charger" in reply
    assert "does not specify" in reply
    assert "CYF-T5-008" in result["retrieved_faq_ids"]
    mock_ai.assert_not_called()


def test_evaluation_applies_volunteer_support_safeguard():
    case = make_case(
        "Can I be a technical mentor if I know Python "
        "but not JavaScript?",
        role="volunteer",
    )

    evidence = [
        {
            "id": "CYF-V-004",
            "answer": "Technical mentoring opportunities are available.",
        }
    ]

    with patch.object(pilot, "load_records", return_value=evidence), \
         patch.object(pilot, "retrieve_volunteer", return_value=evidence), \
         patch.object(pilot, "controlled_reply", return_value=None), \
         patch.object(pilot, "generate_ai_reply") as mock_ai:

        result = pilot.evaluate_case(case, "dev")

    reply = result["response"].lower()

    assert "cannot confirm" in reply
    assert "eligibility" in reply
    mock_ai.assert_not_called()


def test_evaluation_prioritises_controlled_reply():
    case = make_case("How can I get support?")

    evidence = [
        {
            "id": "TEST-FAQ-001",
            "answer": "Controlled support response.",
        }
    ]

    with patch.object(pilot, "load_records", return_value=evidence), \
         patch.object(pilot, "retrieve", return_value=evidence), \
         patch.object(
             pilot,
             "controlled_reply",
             return_value="Controlled support response.",
         ), \
         patch.object(pilot, "trainee_support_reply") as mock_trainee, \
         patch.object(pilot, "volunteer_support_reply") as mock_volunteer, \
         patch.object(pilot, "generate_ai_reply") as mock_ai:

        result = pilot.evaluate_case(case, "dev")

    assert result["response"] == "Controlled support response."
    mock_trainee.assert_not_called()
    mock_volunteer.assert_not_called()
    mock_ai.assert_not_called()


def test_evaluation_uses_ai_when_no_safeguard_applies():
    case = make_case("How long is Intro to Programming?")

    evidence = [
        {
            "id": "TEST-FAQ-002",
            "answer": "Example course information.",
        }
    ]

    with patch.object(pilot, "load_records", return_value=evidence), \
         patch.object(pilot, "retrieve", return_value=evidence), \
         patch.object(pilot, "controlled_reply", return_value=None), \
         patch.object(
             pilot,
             "generate_ai_reply",
             return_value="Mocked AI response.",
         ) as mock_ai:

        result = pilot.evaluate_case(case, "dev")

    assert result["response"] == "Mocked AI response."

    mock_ai.assert_called_once_with(
        search_query=case["question"],
        user_role="trainee",
        evidence=evidence,
        history=[],
    )
    