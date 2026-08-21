# Supernova Studio — Cold Email Sequence Foundation

A reusable 6-email template built around your own proven voice, with variable slots so it can later be fed by a scraper + generator tool (Instagram/socials scrape → filled sequence → Smartlead upload).

---

## 1. The link question — my actual take

Default to no link in email 1, for the bulk/Smartlead version of this sequence.

Your sample email worked with links in it, and that's real data. But it was sent personally, from an account with real sending history and a real relationship to the reader's inbox. What you're building here is different: outreach going out at volume through a cold-sending tool, to people who've never heard of you. A brand-new or high-volume sending domain gets watched much more closely by spam filters, and a link in the very first message from an unknown sender is one of the signals those filters weight hardest. Get this wrong and the cost isn't a lower reply rate, it's never reaching the inbox.

What actually made your sample work isn't the links, it's the vulnerability that came before them. "I've rewritten this first line like 12 times, so I'm just gonna say it" earns trust before any link shows up. That move works with zero links in the email. Save the first click for email 3, once the reader already has a reason to want it.

Worth A/B testing properly once you have real Smartlead volume, since your one live sample suggests links-in-1 might work fine for you specifically.

---

## 2. Fixing the two lines that read templated

You flagged "Here's what I keep thinking about for {{company_name}}" and "Hi {{first_name}}, still thinking about {{concept_idea}} for you" as cliche, and you're right to catch it. Here's what's actually happening: those two lines are literal sentences with one word swapped out. Run the same sentence through 100 companies and it reads exactly like what it is, a mail merge with your name at the bottom, no matter how good the tone was in email 1.

The fix isn't a better fixed sentence, since any fixed sentence eventually reads the same way at volume. The fix is dropping the "here's what I've been thinking" framing entirely and just saying the idea. Compare:

Templated: "Here's what I keep thinking about for {{company_name}}: {{concept_idea}}."

Direct: "{{concept_idea}}."

The second one is you the whole time, not you narrating that you're about to say something. Section 6 rebuilds emails 3 and 4 around this, with a small bank of opening variations instead of one fixed sentence, precisely so it doesn't calcify into a new cliche the moment it's reused 50 times.

---

## 3. Can this actually be customized per company? Thinking as the tool

Short answer: yes, but not the way the doc was doing it a version ago, and this is worth getting right before any code gets written.

There are two fundamentally different ways to build this, and they produce very different results.

**Mail merge:** one fixed sentence per email, with `{{placeholders}}` swapped in. This is what emails 3 and 4 were doing before this edit. It's cheap and predictable, and it's also exactly what produces the "Here's what I keep thinking about" problem. A fixed sentence with a blank in it is still a fixed sentence. At 10 companies nobody notices. At 200, if two prospects ever compare notes (they do, especially in tight-knit spaces like SaaS or agency-land), it reads as obviously automated, and that undercuts the entire "this is a real person who looked at your brand" premise the sequence is built on.

**Generation from a brief:** instead of one sentence with a blank, each email becomes a set of instructions (what needs to happen in this email, what tone, what's banned, 3-5 real examples of the move done well) that an actual generation step, an LLM call, writes fresh each time. This is closer to how you'd brief a ghostwriter than how you'd configure a mail merge. It's more work to build and needs a review step, but it's the only version that doesn't degrade the moment you scale past a handful of sends.

Given what you're actually trying to do, personalized-feeling outreach at real volume, the brief approach is the only one that gets you what you want. The templates in section 6 below are written as briefs, not fill-in-the-blank sentences: fixed structure and purpose, a bank of opening variations to pull from or generate variations off of, and the two or three fields that genuinely need fresh writing per company.

Two things worth building into the tool from day one, not bolted on later:

A style-check pass after generation, not just at prompt-writing time. Feed section 4's house rules into the generation prompt itself, then run a second pass, a check, on the output, since LLMs left to fill in "a concept idea" tend to drift toward the exact bland corporate phrasing this whole doc is trying to avoid. The checklist becomes a QA gate, not just a writing guide.

A repetition check across the batch. Before anything goes to Smartlead, worth a simple pass that flags if the same opening sentence structure, or the same concept phrasing, shows up across too many companies in one run. That's the mail-merge tell creeping back in even inside a generation-based system, and it's cheap to catch with a plain similarity check, no AI needed for that part.

---

## 4. House style rules for every draft

Adapted from an AI-slop diagnostic checklist, filtered to what applies to short cold email copy. Use this as a checklist for drafts, yours or generated, not a formula to write from scratch.

Cut on sight: em dashes, "here's the thing" / "here's what I keep thinking" style openers, "not X, it's Y" constructions, rhetorical questions you answer yourself, bold-first bullet lists, teacher-voice phrasing ("think of it as"), business jargon, vague claims with no name attached, "despite the challenges" hedge-then-pivot formulas.

Keep, because they're your natural voice, not AI tells: contractions, real adverbs used the way a person actually talks ("honestly," "genuinely"), one parenthetical aside per email at most, sentence fragments only when they land like actual speech.

Quick check before sending any draft: does at least one sentence admit something a template wouldn't admit? Is every claim about a client or result something you can actually name and stand behind? Does this open with the point, or with you narrating that you're about to make a point?

---

## 5. Personalization variable glossary

| Variable | What it is | Source |
|---|---|---|
| `{{first_name}}` | Contact's first name | Company site / LinkedIn / email list |
| `{{company_name}}` | Company or brand name | Your uploaded list |
| `{{niche_category}}` | SaaS/tech, consumer brand, health/wellness, creative tools, or freelance-adjacent | Scraper classifies from site/socials |
| `{{brand_specific_observation}}` | One real, specific thing about their trajectory, content, or recent move | Site + Instagram scrape, human-reviewed |
| `{{concept_idea}}` | A short, concrete video concept pitched to them specifically, tied to the observation | Generated, human-reviewed before send |
| `{{proof_client}}` | Which client example to reference, chosen by niche match | Mapped from niche_category, see table below |
| `{{proof_metric}}` | The one metric line to use with that proof | Fixed per proof_client, see table below |
| `{{work_link}}` | The single relevant portfolio link tied to the idea or proof, never the homepage | Chosen per proof_client / concept |

---

## 6. Niche → proof mapping

| niche_category | proof_client | proof_metric line | Notes |
|---|---|---|---|
| SaaS / tech | Durable (or Koalendar) | "A recent SaaS client saw 4.51% CTR and 7 signups at $39 CPA from two videos, client-reported" | Confirm Durable is cleared to name publicly; default to anonymised "a SaaS client" unless confirmed |
| Consumer brand (via agency) | Coca-Cola "The Club" / Diet Coke / Maggi | "Worked with Coca-Cola and Maggi through agency partners on campaign video" | Creditable as worked-with; don't imply the footage is shareable until cleared |
| Health / wellness / lifestyle app | Lifesum, Headway/Skillsta, Bioma | "Repeat UGC work for wellness apps like Headway, including follow-on orders" | Repeat-client angle is the strongest proof here |
| Creative / consumer tech tools | Airbrush, Bazaart, Canva, PolarPro | "Repeat clients like Bazaart and Airbrush, plus a Canva Creator Program collaboration" | Good fit for product-led / app companies |
| Freelance-platform / editing-heavy | Fiverr | "Ongoing UGC and long-form editing work, including custom motion graphics for an AI-tools YouTube series" | Use when the prospect cares more about editing craft than concept |

Guardrails: never invent a metric, name, or client. Anonymise unless confirmed cleared. Durable's numbers are client-reported and need sign-off before public naming. Coca-Cola/Diet Coke footage has usage restrictions.

---

## 7. The sequence, as briefs

### Email 1 — Intro (no link)

**Job:** earn a reply through honesty and specific attention, not proof.

**Fixed beats:** a real, mildly uncomfortable admission that this is a cold email (your own "I've rewritten this line" move, or an equivalent, not a copy of that exact sentence every time). One genuinely specific observation about the company. A soft close that asks for nothing.

**Opening variations** (rotate or generate fresh in this spirit, don't lock onto one):
- "I've rewritten this first line a few times, so I'll just say it: [direct value statement]."
- "Cold emails are awkward, so I'll skip the warm-up: [direct value statement]."
- "Normally I'd ease into this, but [direct value statement]."

**Observation line:** `{{brand_specific_observation}}` — must be a real, checkable detail (a specific post, a content shift, a launch), never a generic compliment.

**Link:** none.

---

### Email 2 — Reminder

**Job:** a light bump, no new pitch.

**Fixed beats:** short, low-key, explicitly no-pressure.

**Template:** "Hi {{first_name}}, following up in case this got buried. No pressure either way. Julia"

**Link:** none.

---

### Email 3 — Value + idea + link

**Job:** first real pitch, backed by one specific link.

**Fixed beats:** state the concept idea directly, no "here's what I've been thinking" framing. One link tied to that specific idea. A low-pressure offer to go further.

**Opening variations:**
- "{{concept_idea}}."
- "{{brand_specific_observation}}? Turned it into an actual idea: {{concept_idea}}."
- "Quick one for {{company_name}}: {{concept_idea}}."

**Link line:** "Something close to what I mean: {{work_link}}" — link to one specific, relevant piece of work, never the homepage.

**Close:** "Happy to sketch this out further if it's useful."

**Link:** one, tied directly to `{{concept_idea}}`.

---

### Email 4 — Reminder + value

**Job:** re-surface the idea with something new, for people who didn't open or click. Not a repeat of email 3's framing.

**Fixed beats:** one new angle or detail on the same idea, not a restatement. Reinforce the same link.

**Opening variations:**
- "One more thing on {{concept_idea, short version}}:"
- "Meant to add to this: [new angle]."
- "I know cold-email reminders are annoying, so I'll keep this short: [new angle]."

**Link:** same link from email 3.

---

### Email 5 — Social proof

**Job:** show what happens when someone says yes, using the niche-matched proof point.

**Fixed beats:** one metric line, no wall of numbers. Tie it to what you aim for with this niche. One link to the specific case.

**Template:** "{{proof_metric}}. That's the kind of result I aim for with {{niche_category}} brands. Here's the case: {{work_link_proof}}"

**Link:** one, to the specific proof (case study, result, or testimonial specific to proof_client).

---

### Email 6 — Break-up

**Job:** close the loop, ask for nothing.

**Template:** "Hi {{first_name}}, I'll stop reaching out for now. If the timing's ever right for {{company_name}}, I'd love to help. All the best either way. Julia"

**Link:** none.

---

## 8. Worked example (SaaS prospect)

**Company:** "Fictional Co" | **niche_category:** SaaS/tech → proof_client: Durable

Email 1: "Hi Sam, I've rewritten this first line a few times, so I'll just say it: I make cinematic video for SaaS brands, and I think there's something genuinely good I could make for Fictional Co. I've been watching your onboarding reels shift from feature walkthroughs toward actual user stories, that's exactly where I'd want to help. Didn't want to send anything more than that yet. Julia"

Email 3: "Your next onboarding reel could open on the user's actual problem for two seconds before the product shows up at all. Something close to what I mean: [link to a relevant explainer reel]. Happy to sketch this out further if it's useful."

Email 5: "A recent SaaS client saw 4.51% CTR and 7 signups at $39 CPA from two videos, client-reported. That's the kind of result I aim for with SaaS brands. Here's the case: [link, once Durable is cleared, otherwise anonymised]."

---

## 9. Notes for when we build the tool

- Build this as a generation system, not mail merge (see section 3). Each email is a brief, structure plus a few instructed fields, fed to an LLM per company, not a fixed sentence with blanks.
- The scraper's real job is producing `{{brand_specific_observation}}` and `{{concept_idea}}` well. Proof, metric, and link are a lookup once `{{niche_category}}` is classified, and can be fully rule-based, no AI needed there.
- Bake the house style rules (section 4) into the generation prompt, then run them again as a check pass on the output. LLMs drift toward bland phrasing even when told not to.
- Add a batch-level repetition check before anything goes to Smartlead, to catch the mail-merge tell creeping back in across companies (same opening structure, same concept phrasing repeated too often).
- Keep a human review step on `{{brand_specific_observation}}` and `{{concept_idea}}` before send, at least at first. Those are the two fields most likely to feel wrong if generated blind from a scrape.
- Output format for Smartlead: probably a CSV or direct API push with one column per variable, so mapping into Smartlead's merge fields is mechanical once the schema is fixed.
- Keep the permission/guardrail logic (Durable sign-off, Coca-Cola restrictions) as a rule in the tool, e.g. proof_client defaults to anonymised unless a "cleared" flag is set per client.
- Worth A/B testing the email-1 link question once you have real Smartlead volume.
