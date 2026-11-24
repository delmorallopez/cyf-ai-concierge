
"""Evidence-aware safeguards for volunteer support questions."""

import re


def technical_role_reply(question: str, evidence: list) -> str | None:
    """Handle unsupported technical volunteering requirements."""

    q = question.lower()

    language_pattern = (
        r"\b(javascript|python|typescript|java|"
        r"programming languages?|coding languages?)\b"
    )

    language_intent = bool(re.search(language_pattern, q))

    technical_role_intent = bool(re.search(
        r"\b(technical mentor|technical mentoring|"
        r"pair programmer|code reviewer|class facilitator|"
        r"technical volunteer)\b",
        q,
    ))

    if not (language_intent and technical_role_intent):
        return None

    course_names = (
        "basic online skills",
        "intro to digital",
        "intro to programming",
        "checkpoint",
        "software development course",
    )

    requested_courses = {
        course for course in course_names if course in q
    }

    requested_languages = set(re.findall(language_pattern, q))

    for record in evidence:
        answer = record.get("answer", "").lower()

        sentences = re.split(r"[.!?\n]+", answer)

        for sentence in sentences:
            explicit_requirement = re.search(
                r"\b(must have|must know|required|requires?|"
                r"need to know)\b[^.!?]{0,100}"
                + language_pattern,
                sentence,
            )

            if not explicit_requirement:
                continue

            evidence_languages = set(re.findall(
                language_pattern,
                explicit_requirement.group(0),
            ))

            evidence_courses = {
                course for course in course_names
                if course in sentence
            }

            if (
                requested_languages <= evidence_languages
                and requested_courses <= evidence_courses
            ):
                return None

    return (
        "Your technical experience could be relevant to "
        "volunteering opportunities at CodeYourFuture. "
        "However, the available CYF FAQs do not specify "
        "the programming language requirements for this role, "
        "so I cannot confirm your eligibility."
    )

def volunteer_support_reply(question: str, evidence: list) -> str | None:
    """Handle volunteer support questions safely."""

    technical_reply = technical_role_reply(question, evidence)

    if technical_reply is not None:
        return technical_reply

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
