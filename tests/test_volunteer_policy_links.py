from app_policy import get_system_policy, get_no_match_reply

TRAINEE_URL = "https://codeyourfuture.io/become-a-student/"


def test_volunteer_policy_does_not_include_trainee_application_url():
    policy = get_system_policy("volunteer")
    assert TRAINEE_URL not in policy


def test_trainee_policy_keeps_application_url():
    policy = get_system_policy("trainee")
    assert TRAINEE_URL in policy


def test_volunteer_no_match_does_not_link_to_trainee_application():
    reply = get_no_match_reply(
        "volunteer",
        "Where exactly do I sign up to volunteer? Can you give me the link?",
    )
    assert TRAINEE_URL not in reply


def test_volunteer_policy_distinguishes_slack_from_portal_support():
    policy = get_system_policy("volunteer").lower()

    assert "slack invitation" in policy
    assert "portal" in policy
    assert "do not suggest" in policy
