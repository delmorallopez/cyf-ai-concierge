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


def test_technical_mentor_without_verified_language_requirements():
    evidence = [
        {
            "id": "CYF-V-004",
            "answer": (
                "Volunteers with 2–5 years of professional "
                "experience can support trainees as Pair "
                "Programmers or Code Reviewers."
            ),
        }
    ]

    reply = volunteer_support_reply(
        "I have professional experience as a Python developer, "
        "but I don't know JavaScript. Can I still volunteer "
        "as a technical mentor at CodeYourFuture?",
        evidence,
    )

    assert reply is not None
    assert "cannot confirm" in reply.lower()
    assert "language requirements" in reply.lower()


def test_verified_language_requirements_are_not_intercepted():
    evidence = [
        {
            "id": "TEST-TECHNICAL",
            "answer": (
                "Technical mentors for Intro to Programming "
                "must have JavaScript knowledge."
            ),
        }
    ]

    reply = volunteer_support_reply(
        "Do I need JavaScript to volunteer as a technical mentor "
        "for Intro to Programming?",
        evidence,
    )

    assert reply is None


def test_general_volunteer_role_question_is_not_intercepted():
    reply = volunteer_support_reply(
        "What volunteering roles are available?",
        [],
    )

    assert reply is None


def test_real_reviewed_faqs_do_not_invent_language_requirements():
    from faq_loader import reviewed_faq, retrieve_volunteer

    question = (
        "I have professional experience as a Python developer, "
        "but I don't know JavaScript. Can I still volunteer "
        "as a technical mentor at CodeYourFuture?"
    )

    records = reviewed_faq("data/faq_volunteers.json")
    evidence = retrieve_volunteer(question, records)

    reply = volunteer_support_reply(question, evidence)

    assert reply is not None
    assert "cannot confirm" in reply.lower()
    assert "language requirements" in reply.lower()


def test_unrelated_language_requirement_does_not_bypass_safeguard():
    evidence = [
        {
            "id": "TEST-UNRELATED",
            "answer": (
                "Technical mentors for a different course "
                "must have Python knowledge."
            ),
        }
    ]

    reply = volunteer_support_reply(
        "Do I need JavaScript to volunteer as a technical "
        "mentor for Intro to Programming?",
        evidence,
    )

    assert reply is not None
    assert "cannot confirm" in reply.lower()


def test_different_course_requirement_does_not_bypass_safeguard():
    evidence = [
        {
            "id": "TEST-DIFFERENT-COURSE",
            "answer": (
                "Technical mentors for the Software Development "
                "Course must have JavaScript knowledge."
            ),
        }
    ]

    reply = volunteer_support_reply(
        "Do I need JavaScript to volunteer as a technical "
        "mentor for Intro to Programming?",
        evidence,
    )

    assert reply is not None
    assert "cannot confirm" in reply.lower()


def test_multiple_courses_do_not_mix_language_requirements():
    evidence = [
        {
            "id": "TEST-MULTIPLE-COURSES",
            "answer": (
                "Technical mentors for the Software Development "
                "Course must have JavaScript knowledge. "
                "Technical mentors for Intro to Programming "
                "must have Python knowledge."
            ),
        }
    ]

    reply = volunteer_support_reply(
        "Do I need JavaScript to volunteer as a technical "
        "mentor for Intro to Programming?",
        evidence,
    )

    assert reply is not None
    assert "cannot confirm" in reply.lower()