import pytest

from volunteer_registration import is_volunteer_registration_question


@pytest.mark.parametrize("question", [
    "How do I sign up to volunteer?",
    "Is volunteer registration open?",
    "Where can I apply to volunteer?",
    "Can I join CYF as a volunteer?",
    "I want to volunteer. Where do I start?",
    "Where exactly do I sign up to volunteer? Can you give me the link?",
])
def test_recognises_volunteer_registration_questions(question):
    assert is_volunteer_registration_question(question)


@pytest.mark.parametrize("question", [
    "What skills do I need to volunteer?",
    "How many hours per week do I need to volunteer?",
    "Can I volunteer remotely?",
    "What volunteer roles are available?",
    "How do I apply for the trainee programme?",
])
def test_does_not_intercept_unrelated_questions(question):
    assert not is_volunteer_registration_question(question)
