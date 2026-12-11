# Delivery OS — decisions and starter tasks

Drafted 2026-12-11 after reviewing Bennettxai/FounderOS and talking through how Norr AI builds for clients.

## Decisions

1. **Do not adopt FounderOS as the core.** It is a local Next.js/SQLite dashboard for a creator-style solo business. It has no n8n, Twilio, SendGrid or Neon integration, and it does not run on Cloudflare. Borrow ideas only: per-agent run history, a project board agents read at session start, and "honest or absent" for unconfigured integrations.
2. **Claude Code stays the engine.** The manual feeling comes from missing structure around it (state, gates, handoffs), not from the tool.
3. **Neon is the system of record.** Extend `stories`/`tasks` (and `norrai_meetings`) rather than adding a second tracker.
4. **Unit of work = an engagement** (client + job type), with a status and a checklist generated from a per-job-type template.
5. **Shaping phase before build.** A fuzzy request starts in `shaping`: interview, options menu with cost/legal/quality notes, a small spike, then a one-page plan that Egan approves. Approval moves it to `ready`.
6. **Human gates stay** before anything client-facing goes live (real data, real email/SMS) and on first client contact. Everything else can be agent-driven.
7. **Learning is a retro loop.** After each engagement: anything that worked twice is promoted into a template or skill; anything that broke goes to `docs/lessons-learned.md` and becomes an audit check.
8. **Meetings are recorded and recapped.** Record in-person meetings (tell the client first), transcribe, run `/meeting-recap`, Egan reviews, then file to Neon and draft a client recap email. Do not auto-send. **Delete the audio as soon as Egan approves the recap** (decided 2026-12-11). Deleting from a phone's voice recorder usually moves it to a "Recently Deleted" folder that keeps it for weeks, so empty that too.
9. **Don't build the platform first.** Run the next three real jobs on templates and a checklist, then automate what repeated.

## Open questions

- Recorder: recommendation is the phone's built-in recorder app (iPhone Voice Memos or Android/Pixel Recorder) and, if it can transcribe on the device, use that transcript. Fathom is built for video calls and a third-party cloud transcriber puts client conversations on another vendor. Verify with one test recording (task in Neon). Fall back to a dedicated recorder only if the phone's audio quality or transcription is poor.
- Retention: audio is deleted as soon as the recap is approved (decided). Open: does the raw transcript go too? Recommendation: yes, keep only the approved recap in Neon.
- Where transcripts live (Drive vs Notion vs local), and who can read them.
- Schema: recommendation is to add nothing yet. Use `stories` as the engagement (it already has client_id, description, outcome, tags). Put the approved plan in `stories.description`/`outcome`, mark job type with a tag like `job:prospect-list`, and mark unshaped work with a `needs-shaping` tag on a backlog task. Revisit after about three engagements. Likely changes then: allow a `shaping` value in `stories_status_check`, and a `job_templates` table if template checklists should live as data rather than in docs.

## Starter tasks (in Neon)

Created 2026-12-11 as story "Delivery OS — pilot shaping + meeting-recap process" (client: norrai_internal, status active, high priority), with 9 tasks:

| Task | Category | Priority | Status |
|------|----------|----------|--------|
| Pick an in-person meeting recorder and test one recording end to end | ops | high | ready |
| Pilot /meeting-recap on the next real client meeting | testing | high | backlog |
| Use Goodhue & Le Sueur county owner data as the shaping-phase pilot | analysis | medium | ready |
| Draft job-type template: prospect-list | ops | medium | backlog |
| Add the general contractor as a client in Neon (Marissa Babcock added 2026-12-11; business name, vertical, tier still to fill in) | ops | medium | backlog |
| Draft job-type template: invoicing-workflow | ops | medium | backlog |
| Draft job-type template: client-crm | ops | medium | backlog |
| Decide schema change for engagements and a shaping status | analysis | low | backlog |
| Add a retro step to /session-end | dev | low | backlog |

## Findings from Neon

- The Goodhue & Le Sueur county owner data story already existed (5 tasks, 2 ready), so the shaping pilot reuses it rather than starting a new one.
- The Weichert farmstead and acreage prospect-list story is mostly done (Rice and Steele data, `scripts/prospect_list.py`, dedupe, labels). Use it as the source for the prospect-list template.
- Evan Knutson and Michelle Jasinski both appear as contacts on Weichert Faribault client rows. Unclear whether Michelle's list is a separate job from Evan's.
- Marissa Babcock was added to `clients` on 2026-12-11 (vertical `tbd`, tier `starter`, status `prospect`, placeholders to fill in). The general contractor has no row yet.
- `stories.status` allows only active | paused | done | cancelled, so there is no `shaping` state. Until the schema decision is made, put "needs shaping" in a task title.
