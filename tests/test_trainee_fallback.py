"""Regression tests for topic-aware trainee fallback responses."""

import pytest

from app_policy import get_no_match_reply


APPLICATION_URL = "https://codeyourfuture.io/become-a-student/"


@pytest.mark.parametrize(
    "question",
    [
        "What brand are the laptops that CodeYourFuture provides to trainees?",
        "What brand are the laptops?",
        "Which laptop manufacturers does CYF use?",
    ],
)
def test_laptop_brand_fallback(question):
    reply = get_no_match_reply("trainee", question).lower()

    assert "can't confirm" in reply
    assert "brand" in reply
    assert "cyf team" in reply
    assert APPLICATION_URL not in reply


@pytest.mark.parametrize(
    "question",
    [
        "Can I borrow two laptops?",
        "Can I extend my laptop loan?",
        "What happens if I do not return my laptop?",
        "Can CYF replace my laptop charger?",
    ],
)
def test_laptop_support_fallback(question):
    reply = get_no_match_reply("trainee", question).lower()

    assert "can't confirm" in reply
    assert "laptop" in reply
    assert "cyf team" in reply
    assert APPLICATION_URL not in reply


@pytest.mark.parametrize(
    "question",
    [
        "What happens if I miss my Saturday class?",
        "Can I take a break from my course?",
        "Where can I get help with my coursework?",
        "Is Intro to Programming difficult?",
    ],
)
def test_general_trainee_support_fallback(question):
    reply = get_no_match_reply("trainee", question).lower()

    assert "can't confirm" in reply
    assert "cyf team" in reply
    assert APPLICATION_URL not in reply


@pytest.mark.parametrize(
    "question",
    [
        "How can I apply to CodeYourFuture?",
        "How do I register for a course?",
        "How can I become a student?",
        "What are the eligibility requirements?",
    ],
)
def test_application_fallback_preserves_link(question):
    reply = get_no_match_reply("trainee", question).lower()

    assert "can't confirm" in reply
    assert APPLICATION_URL in reply


def test_full_time_employment_not_course_capacity():
    reply = get_no_match_reply(
        "trainee",
        "Can I study while working full-time?",
    ).lower()

    assert "can't confirm" in reply
    assert "capacity" not in reply
    assert "intake availability" not in reply
    assert APPLICATION_URL not in reply


def test_course_capacity_fallback_preserved():
    reply = get_no_match_reply(
        "trainee",
        "Is the next Intro to Programming cohort full?",
    ).lower()

    assert "can't confirm" in reply
    assert "capacity" in reply
    assert APPLICATION_URL in reply


def test_volunteer_fallback_remains_role_specific():
    reply = get_no_match_reply(
        "volunteer",
        "What brand are the laptops?",
    ).lower()

    assert "volunteer team" in reply
    assert APPLICATION_URL not in reply


def test_default_trainee_fallback_preserved():
    reply = get_no_match_reply("trainee").lower()

    assert "can't confirm" in reply
    assert APPLICATION_URL in reply