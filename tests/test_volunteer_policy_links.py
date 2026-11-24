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


def test_volunteer_policy_distinguishes_training_from_prerequisites():
    policy = get_system_policy("volunteer").lower()
    policy = " ".join(policy.split())

    assert "mandatory prerequisites" in policy
    assert "do not infer that training must be completed" in policy
    assert "unless the faq evidence explicitly states this" in policy


def test_training_prerequisite_policy_is_volunteer_specific():
    policy = get_system_policy("trainee").lower()
    policy = " ".join(policy.split())

    assert "do not infer that training must be completed" not in policy

def test_volunteer_policy_does_not_assume_years_of_experience():
    policy = get_system_policy("volunteer").lower()
    policy = " ".join(policy.split())

    assert "do not assume years of professional experience" in policy


def test_volunteer_policy_requires_evidence_for_technical_roles():
    policy = get_system_policy("volunteer").lower()
    policy = " ".join(policy.split())

    assert "do not invent programming language requirements" in policy
    assert "do not assume one programming language can substitute for another" in policy
    assert "do not confirm eligibility for specific technical roles" in policy


def test_technical_role_policy_is_volunteer_specific():
    policy = get_system_policy("trainee").lower()
    policy = " ".join(policy.split())

    assert "do not confirm eligibility for specific technical roles" not in policy