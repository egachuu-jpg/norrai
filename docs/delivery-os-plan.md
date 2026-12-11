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
8. **Meetings are recorded and recapped.** Record in-person meetings (tell the client first), transcribe, run `/meeting-recap`, Egan reviews, then file to Neon and draft a client recap email. Do not auto-send.
9. **Don't build the platform first.** Run the next three real jobs on templates and a checklist, then automate what repeated.

## Open questions

- Which recorder for in-person meetings? Fathom is built for video calls; test it before relying on it. Alternatives: a dedicated recorder (e.g. Plaud) or a phone recording app.
- Recording retention rule (suggest: delete audio once the recap is approved).
- Where transcripts live (Drive vs Notion vs local), and who can read them.
- Do `stories`/`tasks` need new columns (engagement type, `shaping` status, plan text), or a new `engagements` table? Decide when the first real job is run.

## Starter tasks (not yet in Neon)

Run in Neon once reviewed. `tasks.status` allowed values: backlog | ready | in_progress | agent_working | review | done. Confirm the real column names with `\d tasks` first; they are not in `db/schema.sql`.

| Task | Notes |
|------|-------|
| Pilot /meeting-recap on the next real client meeting | Draft skill is at `.claude/skills/meeting-recap/SKILL.md` |
| Shape "Goodhue + Le Sueur prospect data for Evan" | First test of the shaping phase; start with the interview |
| Pick an in-person recorder and test one recording end to end | Fathom vs Plaud vs phone app |
| Draft job-type template: prospect-list | Steps, gates, definition of done |
| Draft job-type template: invoicing-workflow | For the general contractor |
| Draft job-type template: client-crm | For Marissa |
| Decide schema change for engagements/shaping | After the first pilot |
| Add retro step to /session-end | Promote repeat wins to templates/skills |
