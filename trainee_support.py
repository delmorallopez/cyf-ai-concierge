"""Evidence-based safeguards for CYF trainee support."""

import re


def trainee_support_reply(question: str, evidence: list) -> str | None:
    """Handle specific trainee questions using retrieved FAQ evidence."""

    normalized = " ".join(
        re.sub(r"[^\w\s]", " ", question.lower()).split()
    )

    laptop_intent = re.search(
        r"\b(?:laptop|laptops)\b",
        normalized,
    )

    return_intent = re.search(
        r"\b(?:return|returning|returned|returns)\b",
        normalized,
    )

    accessory_intent = re.search(
        r"\b(?:charger|accessory|accessories)\b",
        normalized,
    )

    missing_intent = re.search(
        r"\b(?:lost|missing|without|misplaced)\b",
        normalized,
    )

    if not (
        laptop_intent
        and return_intent
        and accessory_intent
        and missing_intent
    ):
        return None

    return_faq = next(
        (
            record
            for record in evidence
            if record.get("id") == "CYF-T5-008"
        ),
        None,
    )

    if return_faq is None:
        return None

    answer = " ".join(
        return_faq.get("answer", "").lower().split()
    )

    required_statement = (
        "you must package the laptop along with "
        "all accessories, including the charger."
    )

    if required_statement not in answer:
        return None

    # Allow normal AI generation if evidence explicitly
    # discusses missing or lost equipment.
    for record in evidence:
        text = record.get("answer", "").lower()

        if re.search(
            r"\b(?:lost|missing|without|misplaced)\b",
            text,
        ):
            return None

    return (
        "CYF's laptop return instructions require you to "
        "return all accessories, including the charger. "
        "However, the available FAQ evidence does not specify "
        "the procedure for missing accessories. "
        "Please contact CYF directly for further guidance."
    )