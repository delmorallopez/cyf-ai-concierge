"""Tests for conversation-context handling in the Streamlit app."""

import ast
import re
from pathlib import Path

APP_PATH = Path(__file__).resolve().parents[1] / "app.py"


def load_contextual_query():
    """Load only contextual_query without executing Streamlit."""
    source = APP_PATH.read_text(encoding="utf-8")
    tree = ast.parse(source)

    function = next(
        node
        for node in tree.body
        if isinstance(node, ast.FunctionDef)
        and node.name == "contextual_query"
    )

    module = ast.Module(body=[function], type_ignores=[])
    namespace = {"re": re}

    exec(compile(module, str(APP_PATH), "exec"), namespace)
    return namespace["contextual_query"]


contextual_query = load_contextual_query()


def test_trainee_followup_keeps_course():
    history = [
        {
            "role": "user",
            "content": "How long is the Software Development Course?",
        },
        {
            "role": "assistant",
            "content": "It lasts 12 weeks.",
        },
    ]

    result = contextual_query(
        "And is it free?",
        history,
        "trainee",
    )

    assert "Software Development Course" in result


def test_explicit_topic_change_does_not_inherit_course():
    history = [
        {
            "role": "user",
            "content": "How long is the Software Development Course?",
        }
    ]

    result = contextual_query(
        "Different question: how can I volunteer?",
        history,
        "trainee",
    )

    assert result == "Different question: how can I volunteer?"


def test_volunteer_followup_adds_role_context():
    history = [
        {
            "role": "user",
            "content": "Can I volunteer remotely?",
        }
    ]

    result = contextual_query(
        "What about the minimum commitment?",
        history,
        "volunteer",
    )

    assert "volunteering at CodeYourFuture" in result


def test_no_history_returns_original_question():
    result = contextual_query(
        "How can I volunteer?",
        [],
        "volunteer",
    )

    assert result == "How can I volunteer?"


def test_trainee_history_not_added_to_volunteer_query():
    history = [
        {
            "role": "user",
            "content": "How long is the Software Development Course?",
        }
    ]

    result = contextual_query(
        "What about the minimum commitment?",
        history,
        "volunteer",
    )

    assert "Software Development Course" not in result



def test_registration_link_followup():
    history = [
        {
            "role": "user",
            "content": "How do I register for Intro to Digital?",
        },
        {
            "role": "assistant",
            "content": "You can sign up for Intro to Digital online.",
        },
    ]

    result = contextual_query(
        "Share the link pls",
        history,
        "trainee",
    )

    assert "Intro to Digital" in result
    assert "registration" in result.lower()
    assert "link" in result.lower()


def test_curriculum_link_followup():
    history = [
        {
            "role": "user",
            "content": "Where can I find the Intro to Programming curriculum?",
        },
        {
            "role": "assistant",
            "content": "The ITP curriculum is available online.",
        },
    ]

    result = contextual_query(
        "The link?",
        history,
        "trainee",
    )

    assert "Intro to Programming" in result
    assert "curriculum" in result.lower()
    assert "link" in result.lower()


def test_start_now_followup():
    history = [
        {
            "role": "user",
            "content": "What is Intro to Digital?",
        },
        {
            "role": "assistant",
            "content": (
                "Intro to Digital is CYF's introductory course. "
                "You can start studying the open curriculum immediately."
            ),
        },
    ]

    result = contextual_query(
        "Can I start like now?",
        history,
        "trainee",
    )

    assert "Intro to Digital" in result
    assert "start" in result.lower()



def test_ambiguous_link_followup_needs_clarification():
    history = [
        {
            "role": "user",
            "content": "What's up with the courses?",
        },
        {
            "role": "assistant",
            "content": (
                "You can register for Intro to Digital "
                "and start studying the curriculum immediately."
            ),
        },
        {
            "role": "user",
            "content": "When can I start?",
        },
        {
            "role": "assistant",
            "content": "You can start studying immediately.",
        },
    ]

    result = contextual_query(
        "Share the link pls",
        history,
        "trainee",
    )

    assert result == "Share the link pls"


def test_answer_to_link_clarification():
    history = [
        {
            "role": "user",
            "content": "Share the link pls",
        },
        {
            "role": "assistant",
            "content": (
                "Do you mean the Intro to Digital registration link "
                "or the curriculum link where you can start studying?"
            ),
        },
    ]

    result = contextual_query(
        "The curriculum",
        history,
        "trainee",
    )

    assert result == "Where is the Intro to Digital curriculum link?"



def test_registration_answer_to_link_clarification():
    history = [
        {
            "role": "user",
            "content": "Share the link pls",
        },
        {
            "role": "assistant",
            "content": (
                "Do you mean the Intro to Digital registration link "
                "or the curriculum link where you can start studying?"
            ),
        },
    ]

    result = contextual_query(
        "Registration",
        history,
        "trainee",
    )

    assert result == "What is the registration link for Intro to Digital?"



def test_start_now_uses_previous_assistant_course_context():
    history = [
        {
            "role": "user",
            "content": "What's up with the courses?",
        },
        {
            "role": "assistant",
            "content": (
                "CodeYourFuture courses start with Intro to Digital, "
                "then Intro to Programming, followed by Checkpoint "
                "and the Software Development Course. "
                "You can sign up for Intro to Digital and begin "
                "studying the open curriculum immediately."
            ),
        },
    ]

    result = contextual_query(
        "Can I start like now?",
        history,
        "trainee",
    )

    assert result == "Can I start Intro to Digital now?"



def test_registration_followup_after_small_talk():
    history = [
        {
            "role": "user",
            "content": "What's up with the courses?",
        },
        {
            "role": "assistant",
            "content": (
                "You can start with Intro to Digital "
                "and study its curriculum online."
            ),
        },
        {
            "role": "user",
            "content": "ok",
        },
        {
            "role": "assistant",
            "content": "Great! Let me know if you have questions.",
        },
        {
            "role": "user",
            "content": "I have no experience, is it a problem?",
        },
        {
            "role": "assistant",
            "content": (
                "Intro to Digital is designed for beginners."
            ),
        },
        {
            "role": "user",
            "content": "cool",
        },
        {
            "role": "assistant",
            "content": "Great! Let me know if you have questions.",
        },
    ]

    result = contextual_query(
        "Ok, how do I register?",
        history,
        "trainee",
    )

    assert result == "How do I register for Intro to Digital?"


def test_unrelated_short_question_does_not_inherit_course():
    history = [
        {
            "role": "user",
            "content": "Is there a capacity limit for Intro to Digital?",
        },
        {
            "role": "assistant",
            "content": "I can't confirm the current course capacity.",
        },
    ]

    question = "What is the weather in London?"

    result = contextual_query(
        question,
        history,
        "trainee",
    )

    assert result == question


def test_unrelated_question_with_followup_keywords():
    history = [
        {
            "role": "user",
            "content": "What is Intro to Digital?",
        },
        {
            "role": "assistant",
            "content": "Intro to Digital is a beginner course.",
        },
    ]

    question = "How much does a train ticket cost?"

    result = contextual_query(
        question,
        history,
        "trainee",
    )

    assert result == question


def test_laptop_duration_followup():
    history = [
        {
            "role": "user",
            "content": (
                "I have been accepted onto Intro to Programming. "
                "Can I request a laptop?"
            ),
        }
    ]

    result = contextual_query(
        "How long can I keep it?",
        history,
        "trainee",
    )

    assert "laptop" in result.lower()


def test_laptop_return_followup():
    history = [
        {
            "role": "user",
            "content": "Can I request a CYF laptop?",
        },
        {
            "role": "user",
            "content": "How long can I keep it?",
        },
    ]

    result = contextual_query(
        "How do I return it?",
        history,
        "trainee",
    )

    assert "laptop" in result.lower()
    assert "return" in result.lower()


def test_missing_charger_keeps_laptop_return_context():
    history = [
        {
            "role": "user",
            "content": "Can I request a CYF laptop?",
        },
        {
            "role": "user",
            "content": "How long can I keep it?",
        },
        {
            "role": "user",
            "content": "How do I return it?",
        },
    ]

    result = contextual_query(
        "What happens if I have lost the charger?",
        history,
        "trainee",
    )

    assert "laptop" in result.lower()
    assert "return" in result.lower()
    assert "charger" in result.lower()


def test_explicit_topic_change_does_not_inherit_laptop():
    history = [
        {
            "role": "user",
            "content": "How do I return my CYF laptop?",
        }
    ]

    question = "Different question: how do I apply?"

    result = contextual_query(
        question,
        history,
        "trainee",
    )

    assert result == question


def test_unrelated_question_does_not_inherit_laptop():
    history = [
        {
            "role": "user",
            "content": "Can I request a CYF laptop?",
        },
        {
            "role": "user",
            "content": "What is the attendance policy?",
        },
    ]

    question = "What happens if I miss a class?"

    result = contextual_query(
        question,
        history,
        "trainee",
    )

    assert result == question


def test_laptop_context_is_trainee_specific():
    history = [
        {
            "role": "user",
            "content": "Can I request a CYF laptop?",
        }
    ]

    result = contextual_query(
        "How long can I keep it?",
        history,
        "volunteer",
    )

    assert "laptop" not in result.lower()