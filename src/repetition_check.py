"""
Batch-level repetition check. Plain text similarity, no AI needed.

Catches the mail-merge tell creeping back into a generation-based system:
if too many companies in one run share a near-identical opening line or
concept phrasing, that's a sign the model fell back on a template even
though it was asked not to.
"""

from difflib import SequenceMatcher


def _similarity(a: str, b: str) -> float:
    return SequenceMatcher(None, a.strip().lower(), b.strip().lower()).ratio()


def _opening_sentence(body: str) -> str:
    for sep in [". ", "! ", "? ", "\n"]:
        if sep in body:
            return body.split(sep)[0]
    return body[:80]


def check_batch(results: list[dict], similarity_threshold: float = 0.75, max_matches: int = 2) -> dict:
    """
    results: list of {"company_name": ..., "draft": {...email json...}}
    Returns a dict of warnings, keyed by email slot, each a list of company
    groups whose opening lines are suspiciously similar.
    """
    warnings = {}

    for email_key in ["email_1", "email_2", "email_3", "email_4", "email_5", "email_6"]:
        openings = []
        for r in results:
            draft = r.get("draft") or {}
            body = (draft.get(email_key) or {}).get("body", "")
            if body:
                openings.append((r["company_name"], _opening_sentence(body)))

        matched_groups = []
        used = set()
        for i in range(len(openings)):
            if openings[i][0] in used:
                continue
            group = [openings[i][0]]
            for j in range(i + 1, len(openings)):
                if openings[j][0] in used:
                    continue
                if _similarity(openings[i][1], openings[j][1]) >= similarity_threshold:
                    group.append(openings[j][0])
                    used.add(openings[j][0])
            if len(group) >= max_matches:
                matched_groups.append(group)
                used.add(openings[i][0])

        if matched_groups:
            warnings[email_key] = matched_groups

    return warnings
