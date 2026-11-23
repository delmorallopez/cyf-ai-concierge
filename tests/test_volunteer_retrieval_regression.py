from faq_loader import retrieve_volunteer, reviewed_faq


def volunteer_matches(question):
    records = reviewed_faq("data/faq_volunteers.json")
    return [
        record["id"]
        for record in retrieve_volunteer(question, records)
    ]


def test_short_roles_question_retrieves_volunteer_opportunities():
    assert "CYF-V-004" in volunteer_matches("What roles can I do?")


def test_skills_question_retrieves_relevant_volunteer_guidance():
    matches = volunteer_matches("What skills do I need?")
    assert any(
        faq_id in matches
        for faq_id in ("CYF-V-002", "CYF-V-004", "CYF-V-009")
    )


def test_opportunities_question_prioritises_roles_faq():
    matches = volunteer_matches("What volunteer opportunities are available?")
    assert matches
    assert matches[0] == "CYF-V-004"


def test_three_month_commitment_retrieves_six_month_requirement():
    matches = volunteer_matches(
        "Can I volunteer for only 3 months instead of 6 months?"
    )
    assert matches
    assert matches[0] == "CYF-V-001"


def test_weekly_hours_prioritises_commitment_guidance():
    matches = volunteer_matches(
        "Can I volunteer for only 2 hours per week?"
    )
    assert matches
    assert matches[0] == "CYF-V-007"
