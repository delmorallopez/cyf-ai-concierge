from app_policy import get_system_policy


def test_trainee_policy_does_not_invent_laptop_quantities():
    policy = " ".join(
        get_system_policy("trainee").lower().split()
    )

    assert "do not invent maximum laptop loan quantities" in policy
    assert "do not infer a one-laptop-per-trainee restriction" in policy


def test_trainee_policy_preserves_laptop_loan_uncertainty():
    policy = " ".join(
        get_system_policy("trainee").lower().split()
    )

    assert "do not invent laptop loan extensions" in policy
    assert "do not invent penalties for missing or unreturned equipment" in policy


def test_laptop_policy_is_trainee_specific():
    policy = " ".join(
        get_system_policy("volunteer").lower().split()
    )

    assert "do not invent maximum laptop loan quantities" not in policy