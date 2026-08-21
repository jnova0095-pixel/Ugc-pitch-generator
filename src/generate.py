"""
Phase 1 — generation core.

Given a CSV of companies with a manually-entered niche_category and
brand_specific_observation (no scraper yet — that's phase 3), generate all
six emails per company, run a style-check pass, run a batch repetition
check, and write results out for review.

Usage:
    export ANTHROPIC_API_KEY=sk-ant-...
    python3 src/generate.py sample_input/companies.csv

Without an API key set, runs in --mock mode automatically: exercises the
full pipeline (prompt construction, JSON parsing, style check, repetition
check, output writing) with placeholder text, so the wiring can be tested
without spending API credits.
"""

import csv
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from prompts import build_generation_prompt, build_style_check_prompt, load_niche_mapping, load_work_links
from repetition_check import check_batch

ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = ROOT / "output"
MODEL = os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-4-5")


def get_client():
    import anthropic
    return anthropic.Anthropic()


def call_claude(client, system_prompt: str, user_prompt: str) -> dict:
    resp = client.messages.create(
        model=MODEL,
        max_tokens=2000,
        system=system_prompt,
        messages=[{"role": "user", "content": user_prompt}],
    )
    text = resp.content[0].text
    # Model is asked for JSON only; strip accidental code fences defensively.
    text = text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    return json.loads(text)


def mock_generate(company: dict, niche: dict) -> dict:
    """Deterministic placeholder output for pipeline testing without an API key."""
    concept = f"[MOCK concept idea for {company['company_name']} based on: {company['observation'][:50]}...]"
    def email(n, has_link):
        link_note = " Includes concept_link/proof_link." if has_link else " No link."
        return {"subject": f"[mock subject {n}]", "body": f"[MOCK email_{n} body for {company['company_name']}.{link_note}]"}
    return {
        "concept_idea": concept,
        "email_1": email(1, False),
        "email_2": email(2, False),
        "email_3": email(3, True),
        "email_4": email(4, True),
        "email_5": email(5, True),
        "email_6": email(6, False),
    }


def mock_style_check() -> dict:
    return {f"email_{n}": {"passes": True, "violations": []} for n in range(1, 7)}


def generate_for_rows(rows: list[dict], mock: bool, client=None) -> tuple[list[dict], dict]:
    """Core pipeline: rows in, (results, repetition_warnings) out. No file I/O.

    Shared by the CLI (run(), below) and the web app (web/app.py), so both
    surfaces exercise the exact same generation, style-check, and
    repetition-check logic.
    """
    niche_mapping = load_niche_mapping()
    work_links = load_work_links()
    if not mock and client is None:
        client = get_client()

    results = []
    for row in rows:
        company = {
            "company_name": row["company_name"],
            "first_name": row["contact_first_name"],
            "observation": row["brand_specific_observation"],
        }
        niche_key = row["niche_category"]
        if niche_key not in niche_mapping:
            print(f"WARNING: unknown niche_category '{niche_key}' for {company['company_name']}, skipping")
            continue
        niche = niche_mapping[niche_key]
        links = work_links[niche_key]

        if mock:
            draft = mock_generate(company, niche)
            style_result = mock_style_check()
        else:
            safe_niche = dict(niche)
            if not niche.get("cleared_for_public_use", False):
                safe_niche["proof_metric"] = niche["anonymised_metric"]
            sys_p, user_p = build_generation_prompt(company, safe_niche, links)
            draft = call_claude(client, sys_p, user_p)

            sys_p2, user_p2 = build_style_check_prompt(draft)
            style_result = call_claude(client, sys_p2, user_p2)

        needs_review = any(not v.get("passes", True) for v in style_result.values())

        results.append({
            "company_name": company["company_name"],
            "contact_email": row.get("contact_email", ""),
            "niche_category": niche_key,
            "draft": draft,
            "style_check": style_result,
            "needs_review": needs_review or True,  # phase 1: always human-reviewed, see handoff doc
        })

    repetition_warnings = check_batch(results)
    return results, repetition_warnings


def run(companies_csv: Path, mock: bool):
    with companies_csv.open() as f:
        rows = list(csv.DictReader(f))

    results, repetition_warnings = generate_for_rows(rows, mock=mock)

    OUTPUT_DIR.mkdir(exist_ok=True)
    out_path = OUTPUT_DIR / "generated_sequences.json"
    out_path.write_text(json.dumps({
        "results": results,
        "repetition_warnings": repetition_warnings,
    }, indent=2))

    print(f"\nGenerated {len(results)} sequences -> {out_path}")
    if repetition_warnings:
        print("\nREPETITION WARNINGS (check before export):")
        for email_key, groups in repetition_warnings.items():
            for g in groups:
                print(f"  {email_key}: {', '.join(g)} have suspiciously similar openings")
    flagged = [r["company_name"] for r in results if any(not v.get("passes", True) for v in r["style_check"].values())]
    if flagged:
        print(f"\nSTYLE CHECK FLAGS: {', '.join(flagged)}")
    write_review_csv(results)


def write_review_csv(results: list[dict]):
    out_path = OUTPUT_DIR / "review.csv"
    with out_path.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["company_name", "contact_email", "email_num", "subject", "body", "style_passes"])
        for r in results:
            for n in range(1, 7):
                key = f"email_{n}"
                e = r["draft"].get(key, {})
                passes = r["style_check"].get(key, {}).get("passes", "")
                writer.writerow([r["company_name"], r["contact_email"], n, e.get("subject", ""), e.get("body", ""), passes])
    print(f"Review CSV -> {out_path}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 src/generate.py <companies.csv>")
        sys.exit(1)

    csv_path = Path(sys.argv[1])
    mock_mode = "--mock" in sys.argv or "ANTHROPIC_API_KEY" not in os.environ
    if mock_mode:
        print("No ANTHROPIC_API_KEY set (or --mock passed) — running in MOCK mode. Set the key to generate real drafts.\n")

    run(csv_path, mock=mock_mode)
