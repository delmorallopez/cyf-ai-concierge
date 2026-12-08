from trainee_support import trainee_support_reply


RETURN_EVIDENCE = [
    {
        "id": "CYF-T5-008",
        "question": "How do I return my CYF laptop?",
        "answer": (
            "You must package the laptop along with "
            "all accessories, including the charger."
        ),
        "source_urls": [],
    }
]


def test_missing_charger_return_preserves_requirement():
    reply = trainee_support_reply(
        "What happens if I have lost the charger "
        "and need to return my CYF laptop?",
        RETURN_EVIDENCE,
    )

    assert reply is not None
    assert "including the charger" in reply.lower()
    assert "does not specify" in reply.lower()
    assert "contact" in reply.lower()


def test_missing_charger_contextual_query():
    reply = trainee_support_reply(
        "What happens if I have lost the charger? "
        "Context: returning my CYF laptop.",
        RETURN_EVIDENCE,
    )

    assert reply is not None
    assert "including the charger" in reply.lower()
    assert "does not specify" in reply.lower()


def test_missing_accessories_return():
    reply = trainee_support_reply(
        "Can I return my CYF laptop without all accessories?",
        RETURN_EVIDENCE,
    )

    assert reply is not None
    assert "all accessories" in reply.lower()


def test_missing_charger_without_evidence():
    reply = trainee_support_reply(
        "Can I return my CYF laptop without the charger?",
        [],
    )

    assert reply is None


def test_missing_charger_without_documented_requirement():
    evidence = [
        {
            "id": "CYF-T5-008",
            "answer": "Please return your laptop using Royal Mail.",
        }
    ]

    reply = trainee_support_reply(
        "Can I return my CYF laptop without the charger?",
        evidence,
    )

    assert reply is None


def test_normal_laptop_return_not_intercepted():
    reply = trainee_support_reply(
        "How do I return my CYF laptop?",
        RETURN_EVIDENCE,
    )

    assert reply is None


def test_broken_laptop_not_intercepted():
    reply = trainee_support_reply(
        "My CYF laptop has stopped working.",
        RETURN_EVIDENCE,
    )

    assert reply is None


def test_missing_charger_with_explicit_policy():
    evidence = [
        {
            "id": "CYF-T5-008",
            "answer": (
                "You must package the laptop along with "
                "all accessories, including the charger. "
                "If the charger is lost, contact the equipment team."
            ),
        }
    ]

    reply = trainee_support_reply(
        "Can I return my CYF laptop without the charger?",
        evidence,
    )

    assert reply is None


def test_missing_charger_without_return_intent():
    reply = trainee_support_reply(
        "I have lost my CYF laptop charger.",
        RETURN_EVIDENCE,
    )

    assert reply is None


def test_missing_charger_without_laptop_context():
    reply = trainee_support_reply(
        "What happens if I have lost the charger?",
        RETURN_EVIDENCE,
    )

    assert reply is None


def test_missing_charger_with_unrelated_evidence():
    evidence = [
        {
            "id": "CYF-T3-016",
            "answer": "Contact your community Slack channel.",
        }
    ]

    reply = trainee_support_reply(
        "Can I return my CYF laptop without the charger?",
        evidence,
    )

    assert reply is None