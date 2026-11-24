from volunteer_support import volunteer_support_reply


def test_missing_slack_invitation_without_verified_contact():
    evidence = [
        {
            "id": "CYF-V-003",
            "question": "I signed up to volunteer. What happens next?",
            "answer": (
                "During onboarding, volunteers receive Slack access "
                "and complete relevant training."
            ),
        }
    ]

    reply = volunteer_support_reply(
        "I've completed onboarding but haven't received my "
        "Slack invitation. Who should I contact?",
        evidence,
    )

    assert reply is not None
    assert "don't specify who to contact" in reply.lower()
    assert "volunteer coordinator" not in reply.lower()
    assert "need help?" not in reply.lower()


def test_normal_onboarding_question_is_not_intercepted():
    reply = volunteer_support_reply(
        "What happens after I sign up to volunteer?",
        [],
    )

    assert reply is None


def test_verified_slack_contact_is_not_intercepted():
    evidence = [
        {
            "id": "TEST-SLACK",
            "question": "Who handles missing Slack invitations?",
            "answer": (
                "For missing Slack invitations, contact "
                "the onboarding support desk."
            ),
        }
    ]

    reply = volunteer_support_reply(
        "Who should I contact about my missing Slack invitation?",
        evidence,
    )

    assert reply is None


def test_real_reviewed_faqs_do_not_invent_slack_support_contact():
    from faq_loader import reviewed_faq, retrieve_volunteer

    question = (
        "I've completed my volunteer onboarding, but I haven't "
        "received my Slack invitation. Who should I contact?"
    )

    records = reviewed_faq("data/faq_volunteers.json")
    evidence = retrieve_volunteer(question, records)

    reply = volunteer_support_reply(question, evidence)

    assert reply is not None
    assert "don't specify who to contact" in reply.lower()
    assert "volunteer coordinator" not in reply.lower()
    assert "need help?" not in reply.lower()
