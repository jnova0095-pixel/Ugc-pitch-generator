"""
Prompt construction for the generation and style-check passes.

This is the "brief, not mail-merge" layer described in the handoff doc:
each email is described to the model as a job + fixed beats + a bank of
opening variations, not a single fixed sentence with blanks. The model
writes fresh phrasing per company, constrained to facts we actually give it.
"""

import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_house_style_rules() -> str:
    return (DATA_DIR / "house_style_rules.md").read_text()


def load_niche_mapping() -> dict:
    return json.loads((DATA_DIR / "niche_proof_mapping.json").read_text())


def load_work_links() -> dict:
    return json.loads((DATA_DIR / "work_links.json").read_text())


VOICE_DNA = """
Julia's voice, pulled from her own proven cold email copy:

- Genuine, specific vulnerability, not performed vulnerability. A real admission
  that this is a cold email, said once, in a way that would feel mildly
  uncomfortable to actually write. Not a polished, risk-free "and yes, since
  we're being honest" version.
- A real aside, used once per email at most.
- Proof of specific attention, not flattery. Names something concrete and true
  about the company, never a generic compliment.
- Plain, direct sentences. No "not just X, it's Y." No dramatic fragments. No
  rhetorical questions answered a beat later.
- Low-pressure close. An invitation, not a demand.
""".strip()


EMAIL_BRIEFS = {
    "email_1": """
Email 1 — Intro. No link.
Job: earn a reply through honesty and specific attention, not proof.
Fixed beats: a real, mildly uncomfortable admission that this is a cold email
(not a copy of "I've rewritten this line" verbatim — an equivalent move in
Julia's spirit). One genuinely specific observation about the company, drawn
only from the provided brand_specific_observation. A soft close that asks
for nothing.
Do not include any link or URL in this email.
""".strip(),
    "email_2": """
Email 2 — Reminder. No link.
Job: a light bump, no new pitch. Short, low-key, explicitly no-pressure.
Do not include any link or URL in this email.
""".strip(),
    "email_3": """
Email 3 — Value + idea + link.
Job: first real pitch, backed by exactly one specific link.
Fixed beats: state the concept idea directly. Do not open with "here's what
I've been thinking" or any equivalent throat-clearing framing — say the idea
in the first sentence or two. Include exactly one link, using the provided
concept_link, described as "something close to what I mean" or an
equivalent phrase in Julia's voice, tied directly to the idea just described.
A low-pressure offer to go further.
""".strip(),
    "email_4": """
Email 4 — Reminder + value.
Job: re-surface the idea from email 3 with something new, for people who
didn't open or click. Must NOT restate or rephrase email 3's opening framing
("still thinking about X for you" and similar are explicitly banned). Add one
new angle or detail on the same concept idea. Reinforce the same link
(concept_link) used in email 3.
""".strip(),
    "email_5": """
Email 5 — Social proof.
Job: show what happens when someone says yes, using the provided proof_metric.
Fixed beats: state the proof_metric as one line, no wall of numbers. Tie it to
what Julia aims for with this niche. Include exactly one link, using the
provided proof_link, to the specific case.
""".strip(),
    "email_6": """
Email 6 — Break-up.
Job: close the loop, ask for nothing. Short. No link.
""".strip(),
}


def build_generation_prompt(company: dict, niche: dict, links: dict) -> tuple[str, str]:
    """Returns (system_prompt, user_prompt) for the single generation call
    that produces a concept idea plus all six emails for one company."""

    system_prompt = f"""
You are ghostwriting cold outreach email copy in Julia Nova's voice for
Supernova Studio (cinematic video for brands). You are not writing as an AI
assistant, you are writing AS Julia.

{VOICE_DNA}

House style rules (follow strictly):
{load_house_style_rules()}

Hard constraints:
- Use ONLY the facts provided below. Never invent a client name, metric, or
  detail about the company that was not given to you.
- {company['first_name']} is the contact's first name, {company['company_name']}
  is the company. Use them naturally, not in every single sentence.
- Output valid JSON only, matching the schema given in the user message.
""".strip()

    user_prompt = f"""
Company: {company['company_name']}
Contact first name: {company['first_name']}
Niche category: {niche['label']}
Brand-specific observation (real, provided by research, do not alter facts):
{company['observation']}

Proof point to use in email 5 (use this exact metric line, do not invent numbers):
{niche['proof_metric']}

Links to use:
- concept_link (email 3 and 4): {links['concept_link']}
- proof_link (email 5): {links['proof_link']}

First, invent ONE concrete video concept idea for this company, tied
specifically to the observation above. This is concept_idea and it must be
reused consistently across emails 3 and 4.

Then write all six emails per these briefs:

{EMAIL_BRIEFS['email_1']}

{EMAIL_BRIEFS['email_2']}

{EMAIL_BRIEFS['email_3']}

{EMAIL_BRIEFS['email_4']}

{EMAIL_BRIEFS['email_5']}

{EMAIL_BRIEFS['email_6']}

Return JSON with this exact shape:
{{
  "concept_idea": "...",
  "email_1": {{"subject": "...", "body": "..."}},
  "email_2": {{"subject": "...", "body": "..."}},
  "email_3": {{"subject": "...", "body": "..."}},
  "email_4": {{"subject": "...", "body": "..."}},
  "email_5": {{"subject": "...", "body": "..."}},
  "email_6": {{"subject": "...", "body": "..."}}
}}
""".strip()

    return system_prompt, user_prompt


def build_style_check_prompt(draft: dict) -> tuple[str, str]:
    """Returns (system_prompt, user_prompt) for the QA pass that re-checks
    generated output against the house style rules."""

    system_prompt = f"""
You are a strict editor checking cold email drafts against a house style
guide. You did not write these drafts. Be skeptical, not generous.

{load_house_style_rules()}
""".strip()

    user_prompt = f"""
Check each of these six emails against the house style rules above. For each
email, return whether it passes, and if not, exactly which rule it violates
and the offending phrase.

Drafts:
{json.dumps(draft, indent=2)}

Return JSON with this exact shape:
{{
  "email_1": {{"passes": true/false, "violations": ["..."]}},
  "email_2": {{"passes": true/false, "violations": ["..."]}},
  "email_3": {{"passes": true/false, "violations": ["..."]}},
  "email_4": {{"passes": true/false, "violations": ["..."]}},
  "email_5": {{"passes": true/false, "violations": ["..."]}},
  "email_6": {{"passes": true/false, "violations": ["..."]}}
}}
""".strip()

    return system_prompt, user_prompt
