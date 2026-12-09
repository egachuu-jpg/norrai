# Marissa Babcock — Client Notes

**Status:** Prospect (discovery meeting held 2026-12-09). No scope or pricing agreed yet.

## Client Profile

- **Brokerage:** Weichert (same as Evan and Michelle) — but she runs her business differently, so don't assume their workflows transfer 1:1
- **Current stack:**
  - HubSpot — lead/CRM data (she finds it disconnected and overwhelming)
  - Luxury Presence — hosts and backends marissababcock.com (expensive); also holds lead data
  - KV Core (BoldTrail) — brokerage CRM, same as Evan and Michelle
  - Claude — using it recently, inconsistent results
- **Domain:** marissababcock.com — she owns it; only the hosting is with Luxury Presence
- **Former setup:** had a transaction coordinator (TC); no longer does

---

## Interests (rough priority)

### 1. Custom CRM — biggest build (Pro-tier scale)
Lead data is scattered across HubSpot, the Luxury Presence backend, and KV Core. She feels disconnected and overwhelmed in HubSpot and wants one system built for how she works.

- **Blocked on her:** she is still thinking through what she actually wants in a CRM. Don't scope until she answers that.
- Questions to bring to the next meeting:
  - What do you do in the first 5 minutes of your day in HubSpot? What do you ignore?
  - Which fields/stages/views do you actually use vs. the ones that just exist?
  - What must flow in from KV Core / website forms, and what must flow out (email, SMS, review requests)?
  - Mobile-first? (Likely, for an agent in the field.)
  - What would "done" look like — what does she stop doing?
- Likely build: Neon-backed (reuse `contacts` / `contact_transactions` / `leads` shapes), custom front end behind Cloudflare Access, ingestion from Luxury Presence/HubSpot exports. See `docs/handoffs/2026-11-22-contact-ingestion.md`.
- Pricing: Pro tier (custom build fee $3,000–6,000 + $2,000–2,500/mo). Needs scoping first.

### 2. Website — migrate off Luxury Presence
She pays a lot to Luxury Presence and wants to know how moving would work. She is asking LP whether she can get her data and the site files, and how it would work for Norr AI to host and build on it.

- **Open question (hers to answer):** what LP will actually hand over. Expect data exports (leads/contacts) but possibly *not* the site code/templates — many platforms like this keep the front-end proprietary. Rebuilding from scratch may be the realistic path.
- Domain: she owns marissababcock.com, so DNS cutover to a Cloudflare Worker is straightforward once the new site is ready. Don't cancel LP until the new site is live, and until lead data is exported.
- Checkpoints before cancelling LP: lead/contact export, IDX/MLS search replacement (LP likely provides it — this is the hard part for a real estate site), forms/lead routing, SEO redirects, blog/content export.
- Hosting model: one Cloudflare Worker per client under `client-sites/<slug>/` (see 507-air).
- Also feeds the CRM: website forms should write straight into her system.

### 3. Transaction coordinator (build, not teach)
She used to hand documents to a TC who then emailed to coordinate inspections, sent legal docs to the title company, and updated the CRM. She has no TC now and it's eating her time. **Decision: Norr AI builds it** rather than teaching her to build it in Claude.

- Workflow sketch: she drops transaction documents in → Claude extracts key dates/parties → drafts coordination emails (inspection, title, lender, etc.) for her approval → logs transaction milestones to the CRM → deadline reminders.
- Keep a human approve-before-send step at first (legal/contract docs, real money).
- Needs: sample transaction doc set, her current email templates, list of who gets what at each stage, and her state's contract forms (MN).
- Natural to build on top of the CRM (transaction records live there).

### 4. Social media content engine (Claude-based)
She has a backlog of post ideas and gets overwhelmed starting. Wants one place to organize them, plus help generating content, structure, and format.

- **Approach:** build it as a Claude setup she interacts with in her own Claude account (project with instructions + brand voice + content bank), not a separate app.
- Pieces: idea backlog/organizer, voice and format guide, post templates by type (listing, market update, local spotlight, client story), a weekly "pick and draft" routine.
- Overlaps with Claude consulting (#5) — likely delivered together.

### 5. Claude consulting
She's been using Claude but gets inconsistent results and re-explains the same context every session, which feels overwhelming.

- Likely fixes to teach/set up: a Claude Project with persistent instructions and context about her business, voice, and standard processes; reusable prompts/skills for recurring tasks; how to give it examples; when to start a new chat.
- Offer: consulting session(s) plus a ready-made project setup. General Claude consulting beyond the above as needed.

---

## Next Steps

- [ ] Wait on Marissa: (a) what LP will give her (data + site files), (b) what she wants in a CRM
- [ ] Send a short follow-up recapping the five areas and proposing a sequence
- [ ] Suggested sequencing (quick wins first): Claude consulting + content engine → transaction coordinator → website migration → CRM (scope after her answers)
- [ ] Draft proposal once CRM requirements and LP answers are in; price as separate engagements, not one bundle
- [ ] Decide whether the CRM is built to be reusable for other agents (Evan, Michelle) or stays bespoke

## Notes / Risks

- Scope is large: CRM + site + TC is several Pro-tier builds. Sequence and price separately.
- Replacing HubSpot/LP means owning her lead data — plan for exports and a parallel-run period (per the Tier 1 → Tier 2 "expand, don't rebuild" framing).
- She's already overwhelmed — keep what we deliver simple, and avoid adding another tool to juggle.
- Lead with her outcomes (time back, nothing falling through the cracks, lower monthly spend), not the tech.
