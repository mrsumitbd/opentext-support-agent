from typing import Any


def is_refused(answer_text: str) -> bool:
    normalized_answer = answer_text.casefold().replace("’", "'")
    return (
        "could not find" in normalized_answer
        or "couldn't find" in normalized_answer
    )


def citation_valid(
    question_type: str,
    refused: bool,
    cited_sources: list[dict[str, Any]],
    unretrieved_citations: list[str],
) -> bool:
    if unretrieved_citations:
        return False
    return not (
        question_type == "answerable" and not refused and not cited_sources
    )
