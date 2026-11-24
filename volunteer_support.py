"""Evidence-aware safeguards for volunteer support questions."""

import re


def volunteer_support_reply(question: str, evidence: list) -> str | None:
    """Handle missing Slack invitation contact questions safely."""

    q = question.lower()

    slack_issue = (
        "slack" in q
        and bool(re.search(
            r"\b(missing|haven't|hasn't|not received|didn't receive|"
            r"can't access|cannot access)\b",
            q,
        ))
    )

    contact_request = bool(re.search(
        r"\b(who|contact|help|support|reach out)\b",
        q,
    ))

    if not (slack_issue and contact_request):
        return None

    for record in evidence:
        answer = record.get("answer", "").lower()

        explicit_slack_contact = re.search(
            r"(?:for|about|regarding)\s+"
            r"(?:a\s+)?(?:missing\s+)?slack\s+"
            r"(?:invitation|invite|access|issues?)"
            r"[^.!?]{0,100}"
            r"\b(?:contact|email|reach out to)\b"
            r"|\b(?:contact|email|reach out to)\b"
            r"[^.!?]{0,100}"
            r"\bslack\s+(?:invitation|invite|access|issues?)\b",
            answer,
        )

        if explicit_slack_contact:
            return None

    return (
        "Slack access is part of the volunteer onboarding process. "
        "However, the available CYF FAQs don't specify who to contact "
        "if your invitation hasn't arrived. "
        "I can't confirm the correct support contact or procedure."
    )
