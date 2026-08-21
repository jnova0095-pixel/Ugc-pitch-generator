# Supernova Outreach Tool — Build Handoff

For whoever (or whatever session) builds this: full context on what's being built and why, so nothing has to be re-derived from scratch.

---

## 1. What this is

A tool for Julia Nova (Supernova Studio, cinematic video for brands) that takes a list of companies, researches each one, and produces a personalized 6-email cold outreach sequence per company, ready to push into Smartlead for sending.

**End-to-end flow:**

1. Julia uploads a list of companies (name + website + Instagram handle, at minimum).
2. The tool researches each company: classifies its niche, pulls one real specific detail from its site/Instagram, and generates a concrete video concept idea for that company.
3. The tool fills a 6-email sequence per company using that research plus a fixed proof-point lookup (which past client/metric to cite, based on niche).
4. Julia reviews the two fields most likely to need a human eye (the specific observation, the concept idea) before anything sends.
5. Approved sequences export to Smartlead (CSV or API) as a new campaign.

The full copy spec, the actual 6 emails, the voice rules, the variable schema, and the niche-to-proof mapping, already exists and is done. It's in `Supernova_Cold_Email_Sequence_Foundation.md` (attached alongside this handoff, or ask Julia for it if it's not in this conversation). Read that file before writing any generation prompts. It is the source of truth for tone, structure, and what belongs in each email.

---

## 2. The one architectural decision that matters most

Do not build this as mail merge (one fixed sentence per email with `{{blanks}}` filled in). That was tried and it produces cliche, templated-sounding copy that degrades further with volume. Build it as generation-from-a-brief: each email is a structure plus a small set of instructed fields, and an LLM call writes the actual sentences fresh per company, guided by the house style rules and a bank of example openings (all in the foundation doc, section 4 and section 7). This is closer to briefing a ghostwriter than configuring a template engine.

Two QA layers this needs from day one, not bolted on later:

- **A style-check pass on generated output**, not just in the generation prompt. LLMs drift toward bland phrasing even when instructed not to. Feed the house style rules back in as a second pass that flags violations (em dashes, "here's the thing" openers, "not X it's Y," vague unnamed claims, etc.) before a draft is considered done.
- **A batch-level repetition check** before export. Flag if too many companies in one run share the same opening sentence structure or concept phrasing. This is the mail-merge tell sneaking back into a generation-based system, and it's a plain text-similarity check, no AI needed.

---

## 3. Data schema

### Input (per company, from Julia's uploaded list)

| Field | Required | Notes |
|---|---|---|
| `company_name` | yes | |
| `website_url` | yes | primary research source |
| `instagram_handle` | preferred | primary personalization source; if missing, fall back to website + LinkedIn |
| `contact_first_name` | yes | for the send |
| `contact_email` | yes | for Smartlead |

### Derived/generated (per company, what the pipeline produces)

This is the full variable set from the foundation doc, section 5:

| Variable | What it is | How it's produced |
|---|---|---|
| `niche_category` | SaaS/tech, consumer brand, health/wellness, creative tools, or freelance-adjacent | Rule-based/classifier from site copy + IG bio keywords, human-overridable |
| `brand_specific_observation` | One real, specific, checkable detail about the company (a recent post, a content shift, a launch) | Scraped from Instagram/site, generated into a sentence, flagged for human review |
| `concept_idea` | A concrete video concept pitched specifically to them | Generated from the observation, flagged for human review |
| `proof_client` | Which of Julia's past clients to reference | Rule-based lookup from `niche_category`, see foundation doc section 6 |
| `proof_metric` | The one metric line for that proof | Fixed per `proof_client`, from the same table |
| `work_link` | One specific portfolio piece, never the homepage | Chosen per `concept_idea`/`proof_client`, likely a curated lookup table Julia maintains, not scraped fresh each time |

### Output

Six email bodies + subject lines per company, plus a status field (`needs_review` / `approved` / `exported`), in a shape that maps cleanly to Smartlead's CSV import or API fields.

---

## 4. The scraping piece — flag this early

Instagram in particular is not straightforward to scrape reliably: rate limits, login walls, and terms-of-service constraints mean a naive scraper will break often and can get IPs/accounts blocked. Worth deciding early, with Julia, which approach to take before building around an assumption:

- A paid scraping API/service built for this (several exist for Instagram/social data specifically) — most reliable, has a cost per lookup.
- Public web data only (what's visible without login: bio, recent post captions/thumbnails via public endpoints) — cheaper, less rich, may be enough for `brand_specific_observation`.
- A hybrid: automate what's easy (website copy, public bio), and let a human quickly glance at the company's Instagram for the one real detail, feeding that in manually for the first batch while volume is low.

Given the volume Julia's actually planning to send at, starting with the hybrid approach for v1 is probably the pragmatic move: get the sequence generation and export pipeline solid first, automate the scraping step once it's clear how much volume actually needs it.

---

## 5. Suggested build phases

**Phase 1 — Generation core.** Given a manually-entered `brand_specific_observation` and `niche_category` per company (no scraper yet), generate all 6 emails via the brief-based prompts, run the style-check pass, and output readable drafts. Proves out the prompt design and QA layers, which are the highest-risk part to get right, without also solving scraping at the same time.

**Phase 2 — Batch + export.** Take a CSV of companies, run phase 1 across all of them, add the repetition check, export to a Smartlead-ready format.

**Phase 3 — Research automation.** Add the scraper/research step (per section 4) to auto-populate `brand_specific_observation` and `niche_category` instead of manual entry, with a review UI so Julia can quickly approve/edit before generation runs.

**Phase 4 — Smartlead API integration**, if a CSV import isn't sufficient (e.g. Julia wants one-click push instead of manual upload).

---

## 6. Guardrails to encode as rules, not just documentation

- `proof_client` names/metrics default to anonymised phrasing unless a `cleared_for_public_use` flag is explicitly set per client in the proof-point table. Durable's figures are client-reported and need Julia's sign-off before public naming; Coca-Cola/Diet Coke footage has usage restrictions and shouldn't be implied as shareable.
- Never let the generation step invent a metric, client name, or result that isn't in the proof-point table. The LLM should be constrained to select from the table, not free-generate proof content.
- Email 1 and 2 get no links, by design (see foundation doc section 1). Don't let a generation prompt drift toward adding one.

---

## 7. Open questions for Julia before/during build

- What's the realistic volume per week/month this needs to handle? Changes the scraping approach and whether a repetition check is even necessary at first.
- Does Smartlead's API support programmatic campaign creation, or is CSV import the intended path? Worth checking Smartlead's docs directly.
- Who reviews generated drafts before send, and what does that review interface need to look like (a spreadsheet is fine for v1; a proper UI can come later)?
- Is there a budget/preference for which LLM does the generation step, and does Julia want to see/approve prompt drafts before they're locked in?
- Does Julia have (or want to build) a curated `work_link` lookup table herself, since that's judgment-heavy and probably shouldn't be scraped/guessed automatically?

---

## 8. Reference

The full copy spec (all 6 email briefs, voice rules, house style checklist, niche-to-proof mapping, worked example) is in `Supernova_Cold_Email_Sequence_Foundation.md`. Treat it as the source of truth for anything about tone, structure, or content, this handoff is about the system that generates and delivers that content, not a restatement of it.
