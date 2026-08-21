# Supernova Outreach Tool — Phase 1 (generation core)

Generates a personalized 6-email cold outreach sequence per company, in Julia's voice, from a CSV of companies. This is phase 1 from the handoff doc: no scraper yet, `niche_category` and `brand_specific_observation` are entered by hand (or by whoever's doing research) per company. Phases 2-4 (batch export, scraping automation, Smartlead API) build on top of this once phase 1's prompts and QA checks are solid.

## What it does

1. Reads a CSV of companies (`sample_input/companies.csv` is a working example).
2. For each company, calls Claude once to invent a `concept_idea` and write all six emails, using a brief (structure + rules + facts), not a fill-in-the-blank template — see `src/prompts.py`.
3. Calls Claude a second time per company to check the drafts against the house style rules (`data/house_style_rules.md`) and flag violations.
4. Runs a plain-code (no AI) repetition check across the whole batch, to catch openers or phrasing that ended up too similar across companies — the mail-merge tell creeping back in.
5. Writes `output/generated_sequences.json` (full detail) and `output/review.csv` (one row per email, easy to scan before anything goes near Smartlead).

## Setup

```
pip install anthropic
export ANTHROPIC_API_KEY=sk-ant-...
```

## Run

```
python3 src/generate.py sample_input/companies.csv
```

Without `ANTHROPIC_API_KEY` set, this runs automatically in mock mode: it exercises the entire pipeline (prompt building, JSON parsing, style check, repetition check, CSV output) with placeholder text instead of real API calls, so you can confirm the wiring works before spending on API credits. Force mock mode explicitly with `--mock`.

## Editing your input list

Columns required in the companies CSV:

- `company_name`
- `contact_first_name`
- `contact_email`
- `niche_category` — must be one of the keys in `data/niche_proof_mapping.json`: `saas_tech`, `consumer_brand`, `health_wellness`, `creative_tools`, `freelance_editing`
- `brand_specific_observation` — one real, specific, checkable detail about the company. This is the field phase 3's scraper will eventually fill in; for now, write it by hand after a quick look at the company's site/Instagram.

## Before this touches Smartlead

- `data/work_links.json` currently has placeholder URLs. Replace every `REPLACE-ME` with a real link before generating anything you intend to send. Links should point to one specific, relevant piece of work, never your homepage — see the sequence foundation doc for why.
- `data/niche_proof_mapping.json` has `cleared_for_public_use: false` for Durable, since that needs Julia's sign-off before the name and exact figures go out publicly. `generate.py` automatically swaps in `anonymised_metric` instead of `proof_metric` whenever `cleared_for_public_use` is false, so this is enforced in code, not just documented. Flip it to `true` once Durable confirms.
- Every row in `output/review.csv` is marked `needs_review: true` on purpose. Phase 1 assumes a human reads every email before it goes anywhere. Don't skip that step yet.

## Files

```
data/
  house_style_rules.md       what "sounds like AI" means here, used in both the write and the check pass
  niche_proof_mapping.json   which past client/metric to cite, by niche
  work_links.json            which portfolio link to use, by niche (needs real URLs)
sample_input/
  companies.csv              example input, replace with a real list
src/
  prompts.py                 the actual briefs sent to the model, this is the copy spec turned into prompts
  generate.py                the pipeline: generate -> style check -> repetition check -> write output
  repetition_check.py        plain-code similarity check across the batch
output/
  generated_sequences.json   full output, all detail
  review.csv                 flat, one row per email, for a human pass before export
```

## What's next (not built yet)

- **Phase 2**: proper batch handling for larger CSVs, cleaner export shaped for Smartlead's import format.
- **Phase 3**: automate `niche_category` and `brand_specific_observation` from a real scraper/research step instead of manual entry, with a quick approve/edit UI.
- **Phase 4**: push straight to Smartlead via their API instead of CSV import, if that turns out to be worth building over just uploading the CSV by hand.

See `docs/Supernova_Outreach_Tool_Handoff.md` for the full reasoning behind these phases and the open questions worth answering before building further (send volume, Smartlead API vs CSV, scraping approach, budget/model choice, who reviews drafts and how). `docs/Supernova_Cold_Email_Sequence_Foundation.md` is the copy spec, source of truth for tone, structure, and what belongs in each email.

## Test-commit loop

Before committing any change to `src/`, run the pipeline in mock mode as a smoke test — it exercises prompt construction, JSON parsing, the style check, and the repetition check without spending API credits:

```
python3 src/generate.py sample_input/companies.csv --mock
```

If you have `ANTHROPIC_API_KEY` set and want to sanity-check real output before committing a prompt change, drop `--mock` and run it against the sample CSV, then read `output/review.csv`. `output/` is gitignored, so generated drafts never accidentally get committed.
