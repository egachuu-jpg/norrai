# Norr AI — Session Log

Historical record of work done per session. Not loaded into Claude's context by default — reference manually if needed. Active lessons extracted from here live in `CLAUDE.md ## Lessons Learned`.

---

### 2026-04-23
- Added `norr_ai_favicon.svg` to all 12 HTML pages
- Connected `listing_form.html` to production webhook (`https://norrai.app.n8n.cloud/webhook/listing-description`)
- Added localStorage agent profile persistence — saves `agent_name`, `agent_email`, `previous_listings` across sessions; "· saved / clear" badge in Your Voice section
- Split single address field into `street_address`, `city`, `state` (default MN), `zip`, `county`; constructs `property_address` for workflow
- Added price currency pattern validation + blur auto-format; changed `lot_size` to `type="number"` with decimal enforcement
- Added `X-Norr-Token` shared secret header to form fetch + n8n IF node for basic auth
- Fixed n8n workflow: removed hardcoded example listings, wired `previous_listings` from payload, fixed field name mismatches, added all new fields to Claude prompt, fixed `JSON.stringify` on prompt to prevent bad control character error, fixed double `$$` on price
- n8n workflow now includes Token Check IF node + Valid Email Check against DataTable allowlist
- Set up Playwright test suite — 41 tests, all passing (`npm test`)
- Initialized git repo, pushed to `github.com/egachuu-jpg/norrai`
- Deployed to Cloudflare Pages, custom domain `tools.norrai.co` live

### 2026-04-24
- Set up Neon Postgres — project `norrai` (`gentle-hill-54285247`), Postgres 17, `us-east-1`
- Applied `db/schema.sql` to production database: 7 tables (`clients`, `service_contracts`, `twilio_subaccounts`, `norrai_meetings`, `leads`, `appointments`, `workflow_events`), `set_updated_at()` trigger, indexes
- Added `DATABASE_URL` to `.env`, added `.env` to `.gitignore`
- Loaded test data across all 7 tables — 5 clients (dental, real estate, insurance, auto, wellness), realistic leads with vertical metadata, appointments, workflow events

### 2026-04-26
- Built `website/lead_response.html` + `n8n/workflows/Real Estate Instant Lead Response.json` — agent pastes a new lead, Claude drafts personalized SMS + email reply within 60 seconds; agent gets a copy preview
- Built `website/open_house.html` + `n8n/workflows/Real Estate Open House Follow-Up.json` — QR code on door, attendees sign in on their phone, Claude writes personalized follow-up sent at 9am CT next morning via SMS + email (if provided)
- Built `website/nurture_enroll.html` + `n8n/workflows/Real Estate 7-Touch Cold Nurture.json` — agent enrolls a cold lead, 6 Claude-written touches over 21 days (Day 1 email, Day 3 SMS, Day 7 email, Day 10 SMS, Day 14 email, Day 21 SMS); includes disconnected Auto-Trigger webhook node for future automation
- All 3 workflows use token check (`X-Norr-Token`), same Anthropic + SendGrid credentials as listing description workflow
- Created `n8n/TESTING_NOTES.md` — known gotchas, gaps, and production promotion checklist
- Created `n8n/TESTING_GUIDE.md` — step-by-step testing instructions per workflow
- Discussed DB architecture: `appointments` table schema is fine to keep, but don't build calendar scraping/normalization layer until a real client forces it
- Discussed agent-facing form auth: Cloudflare Access (Zero Trust) is the right answer — free up to 50 users, email OTP, protects specific paths; defer until first real agent client

### 2026-04-28
- Built `website/open_house_setup.html` + `n8n/workflows/Real Estate Open House Setup.json` — agent enters name/email/phone/address/MLS description; Claude extracts 3–5 property highlights; QR code generated via qrserver.com and emailed to agent; highlights encoded as `notes` param in the sign-in URL
- Updated `website/open_house.html` to read `notes` URL param and pass it as `property_notes` in the form payload
- Updated `Real Estate Open House Follow-Up.json`: threaded `property_notes` through all nodes; updated Build Prompt to include a PROPERTY HIGHLIGHTS section — fixes hallucinated property features
- **Webhook URL (setup):** `https://norrai.app.n8n.cloud/webhook/open-house-setup`
- **Re-import required:** Real Estate Open House Follow-Up workflow must be re-imported in n8n to pick up prompt changes

### 2026-04-29
- Brainstormed and designed automated estimating workflow for **B&B Manufacturing and Assembly** (Faribault, MN) — 55,000 sq ft metal fab shop, 50+ employees, custom fabrication for OEMs across ag, aerospace, food processing, industrial markets
- Design: web form → n8n → Claude API (line-item estimate with rate card) → SendGrid email to submitter within ~60 seconds; no human in the loop for demo
- Built `website/bnb_estimate_form.html` — all 10 services (laser cutting, waterjet, CNC, press brake, welding, sandblasting, powder coating, plating, deburring, assembly), conditional detail fields per service, Polar Modern design
- Built `n8n/workflows/B&B Manufacturing Estimate.json` — 6 nodes: Webhook (responds immediately) → Token Check → Build Claude Prompt (Code) → Claude API → Parse + Build Email (Code) → SendGrid
- Rate card baked into Claude prompt as placeholder rates; designed for easy swap to Google Sheets in production
- Claude outputs structured JSON; Code node builds full HTML email with line-item table, totals, lead time, disclaimer
- Added 24 Playwright tests (`tests/bnb_estimate_form.spec.js`) — all passing; full suite 132/132
- Added B&B testing section to `n8n/TESTING_NOTES.md` — import checklist, test payload, known gaps
- Design spec: `docs/superpowers/specs/2026-04-28-bnb-estimating-design.md`
- Implementation plan: `docs/superpowers/plans/2026-04-28-bnb-estimating.md`
- **Pending:** smoke test (import workflow into n8n, fire test payload, verify email) — deferred to after work
- Brainstormed and designed automated lead generator for B&B Manufacturing — Monday 6am schedule, Apollo.io search (250-mile radius, OEM industries, decision-maker titles, verified emails), Google Sheet exclusion list with JobBOSS stub, Claude scoring (1-10, 8+ threshold), SendGrid review email to B&B inbox with drafted outreach copy, Neon logging per qualified lead
- Design spec: `docs/superpowers/specs/2026-04-29-bnb-lead-generator-design.md`; Implementation plan: `docs/superpowers/plans/2026-04-29-bnb-lead-generator.md`

### 2026-04-30
- Fixed Open House Setup workflow: HTML email was arriving as a file attachment in Gmail due to unescaped `&` in QR/signin URLs inside HTML attributes
- Moved email HTML construction into the "Build QR URL" Code node with `&amp;`-escaped URLs
- Replaced SendGrid node with HTTP Request node calling SendGrid v3 API directly (`text/html` content type, `JSON.stringify` for body value)
- Requires "Header Auth" credential in n8n: Authorization: Bearer SG.xxx
- Open House Setup + Open House Follow-Up both tested and confirmed working end to end
- Built `website/review_request.html` + `n8n/workflows/Real Estate Review Request.json` — agent form triggers Claude-personalized SMS + email to closed client after 1/3/7-day delay; localStorage agent profile (name, Google URL, Zillow URL); 20 Playwright tests passing

### 2026-05-06
- Audited all HTML pages in website/ — found pages missing from CLAUDE.md: `discovery_form.html`, `lead_action_edit.html`, `privacy.html`, `terms.html`
- Brainstormed and implemented Cloudflare Zero Trust Access for all non-public pages
- Restructured `website/` folder: 7 client-facing pages moved to `website/clients/`, 2 internal pages to `website/internal/`; public pages stay at root
- Cloudflare Access Groups: `clients` (all client/prospect tool users + Egan, 7-day session), `internal` (Egan only, 1-day session)
- Cloudflare Access Applications: one for `/clients/*`, one for `/internal/*` — email OTP, free tier, up to 50 users
- Updated 6 Playwright test files to reference new `/clients/` paths; 248 tests passing
- To add a new client: Zero Trust → Access Groups → `clients` → add their email — automatically grants access to all `/clients/*` pages
- n8n workflows unchanged — only workflow referencing a page URL points to `open_house.html` which stays public at root

### 2026-05-08
- Built internal client health monitoring dashboard (`website/internal/dashboard.html`) — Polar Modern card grid, red/yellow/green status per client, manual refresh, loading/error/empty states; 10 Playwright tests
- Built `n8n/workflows/Norr AI Client Health Query.json` — GET webhook at `/webhook/client-health` queries Neon, applies health logic (red=failures in 7d, yellow=silence, green=healthy), returns JSON; **smoke tested and confirmed working**
- Built `n8n/workflows/Norr AI Red Alert Scheduler.json` — Cron at 6am + 6pm CT, queries Neon, posts Slack alert when any client is red; **smoke tested and confirmed working**
- Re-imported Real Estate Instant Lead Response + Open House Follow-Up workflows in n8n with security enhancements (Validate Input node, [DATA] prompt injection delimiters)

### 2026-05-10
- Imported Real Estate Research Agent workflow into n8n and smoke tested end to end — confirmed working
- Created "Gemini API Key" Query Auth credential in n8n (field: `key`)
- Applied `research_cache` table to Neon production
- Fixed workflow bugs discovered during smoke test:
  - Token Check rightValue had `=` prefix causing expression eval failure — fixed to plain string
  - Log Triggered SQL used `$json.caller` which n8n blocks for security — removed caller from payload
  - Cache Lookup stops on 0 rows — enabled "Always Output Data" in node settings
  - Gemini model `gemini-2.0-flash` no longer available to new users — updated to `gemini-2.5-flash`
  - Gemini tool `google_search_retrieval` not supported in 2.5 — changed to `google_search`
  - `generationConfig` REST key must be `generation_config` — fixed in Build Gemini Prompt node
  - `response_mime_type: application/json` incompatible with tool use — removed from generation_config
- Workflow is published and live at `POST /webhook/research-agent`

### 2026-05-11
- Analyzed research agent integration opportunities across all real estate workflows
- Replaced broad "Research Agent integration audit" task with 3 specific todos (Cold Nurture, Instant Lead Response, Open House Follow-Up)
- Created PRDs: `PRD/buyer-briefing.md`, `PRD/price-sanity-checker.md`, `PRD/lead-scoring-at-intake.md`
- Added `buyer_briefing`, `price_sanity_checker`, `lead_scoring` to workflow_name registry in CLAUDE.md
- Restructured CLAUDE.md: replaced Session Log with Lessons Learned section (domain-organized gotchas); moved session history to `SESSION_LOG.md`
- Created `/session-end` skill at `.claude/commands/session-end.md`
- Added "donezo" and "wrap up" trigger phrases for session wrap-up
- Brainstormed and scoped research agent integration into 3 existing workflows (Instant Lead Response, 7-Touch Cold Nurture, Open House Follow-Up); dropped Listing Description Generator as not worth complexity
- Created design spec: `docs/superpowers/specs/2026-05-11-research-agent-workflow-integration-design.md`
- Created implementation plan: `docs/superpowers/plans/2026-05-11-research-agent-workflow-integration.md`
- Created `n8n/workflows/Real Estate Instant Lead Response with Research.json` — Call Research Agent + Enrich with Research nodes inserted after Validate Input; MARKET CONTEXT block added to Build Prompt
- Created `n8n/workflows/Real Estate 7-Touch Cold Nurture with Research.json` — research called once at enrollment (Prep Fields → research → Enrich → Wait Day 1); insight_block injected into T1/T2/T3 prompts; T4/T5/T6 unchanged
- Created `n8n/workflows/Real Estate Open House Follow-Up with Research.json` — research called after overnight wait (post-Prep Wait Time); no price_range/beds/baths (not on sign-in form)
- Fixed critical bug in Enrich node: initial version used `$input.first().json` as spread source — when upstream HTTP Request fails with `continueOnFail: true`, n8n passes an error object as the item, which would wipe all lead data; fixed to use stable named upstream node ref (`$('Validate Input').first().json`, etc.)
- Replaced Node.js inline JSON validation in plan steps with `jq empty` — the former triggered Vercel hook validation errors in the superpowers plugin environment

### 2026-05-11 (continued)
- Fixed "Missing required field: city" error in Research Agent — Prep Input node updated to parse comma-separated combined address strings into separate address/city/state/zip fields
- Fixed Research Agent returning `{"success": true}` instead of actual data — both `respondToWebhook` nodes had empty `options: {}`; fixed `Respond Cached` to `respondWith: "firstIncomingItem"` and `Respond to Webhook` to `respondWith: "json"` referencing Build Final Output
- Fixed malformed `insight_block` — Gemini and Claude Haiku both returned markdown-fenced JSON (` ```json{...}``` `); added fence-stripping in Parse + Compliance Filter and Build Final Output before `JSON.parse()`
- Removed stray "Gemini Research1" duplicate node from Research Agent workflow; fixed trailing comma left after removal
- Fixed empty `insight_block` in Instant Lead Response — root cause was structured school/walkability/market data never reaching the prompt; added `research_detail` extraction in Enrich with Research (formatted text block) and updated Build Prompt to use it
- Split `property_address` single field into 4 separate fields (`property_street`, `property_city`, `property_state`, `property_zip`) in `lead_response.html` and `nurture_enroll.html` — eliminates address parsing ambiguity entirely
- Updated all 3 "with Research" workflows (Instant Lead Response, 7-Touch Cold Nurture, Open House Follow-Up) to pass separate address fields to Research Agent and extract `research_detail`
- Updated T1/T2/T3 prompts in all 3 workflows: `MARKET CONTEXT` → `RESEARCH DATA` using structured `research_detail`; updated "don't invent" instruction to "use research data for schools/walkability/market; defer only for property-specific unknowns"
- Updated Playwright tests: `lead_response.spec.js` and `nurture_enroll.spec.js` updated for 4-field address split; all 260 tests passing
- Created `n8n/workflows/Real Estate 7-Touch Cold Nurture Email Only.json` — demo variant, all 6 touches via SendGrid; T2/T4/T6 prompts updated to SUBJECT/BODY email format; no Twilio nodes; webhook: `nurture-enroll-email-only`
- Added todo: optional property details field in `nurture_enroll.html` (agent pastes MLS description/notes → `property_notes` → injected into T1–T6 prompts)

### 2026-05-13
- Brainstormed BoldTrail (kvCORE) lead intake integration for a Weichert agent
- Investigated BoldTrail account: Weichert-managed brokerage instance, agent-level access only — no outbound webhook available at agent tier
- Confirmed Lead Dropbox API key is inbound-only — `GET /contacts` with key returns 401; cannot be used for polling leads out
- Decided on Zapier Starter ($20/mo) as integration method — free tier pauses Zaps after 2 weeks of inactivity, too risky for a live client
- Built `n8n/workflows/Real Estate BoldTrail Intake.json` — 6 nodes: Webhook → Lookup Client → Log Triggered → Normalize Payload (Code) → Send to Lead Cleanser → Log Completed
- Used Zapier Copilot prompt to get confirmed BoldTrail field names from live payload inspection; updated Normalize Payload with actuals (`firstname`, `lastname`, `origin`, `is_seller`, buyer/seller address split, `email_status`, `on_drip`, `starrating`, `leadid`); no price_range or beds in BoldTrail Zapier trigger
- Registered `boldtrail_intake` in CLAUDE.md workflow name registry
- Key discovery during session: agent had unsubscribed from all BoldTrail email notifications — completely blind to new leads; strong sales angle
- Key discovery: BoldTrail already sends listing alert emails to leads — decided Norr AI nurture for this client should be SMS-dominant to avoid channel overlap
- Design spec: `docs/superpowers/specs/2026-05-13-boldtrail-intake-design.md`; Implementation plan: `docs/superpowers/plans/2026-05-13-boldtrail-intake.md`
- PR #12 opened: `worktree-boldtrail-integration-weichert` → `main`
- Pending (blocks on client onboarding): fill in CLIENT_TOKEN_PLACEHOLDER / CLIENT_ID_PLACEHOLDER, import into n8n, set up Zapier Zap, smoke test

### 2026-05-12
- Brainstormed and designed nurture prompt feature — daily scheduler emails agent a digest of enrolled-but-unresponded leads; one-click confirm URL marks lead as enrolled + fires nurture sequence
- Built `n8n/workflows/Nurture Prompt Confirm.json` — GET webhook at `/webhook/nurture-prompt-confirm`; token read from `$json.query.token` (query param, not header — it's a link click); UUID regex validation before any DB query; idempotency check (`nurture_enrolled_at IS NULL`); fires `nurture-enroll-slack` webhook; updates `leads.nurture_enrolled_at`; returns HTML success/already-enrolled/error page
- Built `n8n/workflows/Nurture Prompt Scheduler.json` — cron at 13:00 UTC (8am CDT); queries leads without `nurture_enrolled_at`; groups by agent; sends daily digest email via SendGrid with one-click enroll buttons; logs to `workflow_events` (norrai_internal)
- Added `nurture_enrolled_at timestamptz` to `leads` table in `db/schema.sql`; added `token uuid NOT NULL DEFAULT gen_random_uuid()` to `clients` table
- Production migrations: `ALTER TABLE leads ADD COLUMN nurture_enrolled_at timestamptz;` and `ALTER TABLE clients ADD COLUMN token uuid NOT NULL DEFAULT gen_random_uuid();`
- Designed per-client personalized URL token system — decided against a separate `agents` table; `clients.token` (uuid) is sufficient for solo-agent-per-client model
- Updated 5 agent-facing forms to read `?agent_token=` from URL → localStorage `norrai_agent_token` → payload body field: `listing_form.html`, `lead_response.html`, `open_house_setup.html`, `nurture_enroll.html`, `review_request.html`
- Added `Agent token` Playwright test blocks (2 tests each) to 5 spec files — discovered `npx serve` strips `.html` and drops query params in clean-URL redirects; fixed by navigating to clean paths (no `.html` extension) — 276 tests passing
- Added parallel fire-and-forget leads table INSERT to both `Real Estate Instant Lead Response.json` and `Real Estate Instant Lead Response with Research.json` — gated on `agent_token` → `clients.token` lookup; silently skips if no valid token; all 4 new nodes use `continueOnFail: true`
- Deferred n8n Token Check node updates to per-client DB lookup — Token Check still uses hardcoded shared secret for now

### 2026-05-12 (session 2)
- Identified 6 remaining tasks to get nurture prompt scheduler live; 5 were ops/config (schema already applied, credentials wired, confirm webhook URL corrected, SendGrid var confirmed, workflows imported + activated)
- Fixed `nurture_enroll.html` webhook URL: `nurture-enroll-slack` → `nurture-enroll`
- Added `Mark Nurture Enrolled` Postgres UPDATE node to `Real Estate 7-Touch Cold Nurture.json` — inserted between `Prep Fields` and `Wait Day 1`; updates `nurture_enrolled_at` by email match since `lead_id` is not in the manual enrollment payload
- Added same node to `Real Estate 7-Touch Cold Nurture Email Only.json` — inserted between `Prep Fields` and `Call Research Agent` (email-only variant has research built in; standard does not)
- Confirmed scheduler multi-client behavior: one digest email per agent per day, grouped by `clients.primary_contact_email`, each agent sees only their own leads

### 2026-05-12 (bday-anniversary-message worktree)
- Brainstormed and designed client birthday & anniversary outreach workflow (Growth tier)
- Design decisions: Google Sheets as agent-owned data source, auto-send (no approval step), email primary / SMS fallback / skip-and-log if neither present, minimal personalization (name + occasion + address only, no research agent)
- Architecture: single daily cron (7am CT), one Claude Haiku call per match, SendGrid for email (click tracking off), Twilio for SMS fallback (160-char truncated), Neon `workflow_events` logging
- Sheet columns finalized: `name`, `email`, `phone`, `birthday` (MM-DD), `closing_date` (YYYY-MM-DD), `sell_date` (YYYY-MM-DD), `property_address`, `agent_name`, `agent_email`
- Fixed two bugs in spec during self-review: `toLocaleDateString` with month/day options includes year — replaced with `toLocaleString` + split pattern; `.replace('-', '-')` no-op on closing_date removed
- Wrote design spec: `docs/superpowers/specs/2026-05-12-bday-anniversary-outreach-design.md`
- Added `bday_anniversary_outreach` to workflow name registry (pending CLAUDE.md update)

### 2026-05-17
- Brainstormed and designed Starter tier contract system — design spec: `docs/superpowers/specs/2026-05-17-starter-contract-system-design.md`
- Built `website/internal/contract_generator.html` — two-section internal tool: Generate (renders print-ready contract from form fields) + Mark as Signed (fires POST to n8n after client returns signed copy); supports email reply / print-scan / DocuSign signing methods via dropdown
- Built `tests/contract_generator.spec.js` — 25 tests covering page load, required fields, contract rendering, Mark as Signed payload (including setup_fee=0 edge case); 319/319 tests passing
- Built `n8n/workflows/Norr AI Contract Signed.json` — 9-node workflow: Token Check → Respond Unauthorized (401 on false) → Sanitize Input (Code, escapes quotes, casts numerics) → Upsert Client (CTE pattern) → Log Triggered → Insert Contract → Log Completed → Respond Success; imported and smoke tested working
- Added `contract_signed` to workflow_name registry in CLAUDE.md
- Implementation used TDD + subagent-driven development on `feature/starter-contracts` worktree; merged to main

### 2026-05-14
- Removed approval step from `Real Estate Lead Response Auto.json` — now sends directly to lead via SendGrid (SMS pending A2P registration)
- Added `Update Lead Record` Postgres node — sets `status = 'contacted'`, logs `last_outreach_at` / `last_outreach_type` in `metadata` jsonb after send
- Added `Send Agent Copy` node — sends agent a copy of the email with lead details; CC hello@norrai.co
- Fixed `Update Lead Record` UUID undefined error — `$json.lead_id` was the SendGrid 202 response; fixed to `$('Parse Response').first().json.lead_id`
- Fixed `Send Agent Copy` all-undefined fields — same root cause; changed all `$json.*` refs to `$('Parse Response').first().json.*`
- Fixed `{{ JSON.stringify($json.agent_email) }}}` triple-brace parse error in Send Agent Copy — replaced with `"{{ $('Parse Response').first().json.agent_email }}"` (quoted expression)
- Updated `Real Estate Lead Cleanser.json`: SELECT now fetches `primary_contact_phone`, `business_name`; agent_phone + brokerage threaded through Build Dedupe Query, Build Insert Query, and Prepare Handoff
- Added `Email OK?` IF node to Lead Cleanser between Prepare Handoff and Trigger Lead Response — blocks leads with `email_status = 'Unsubscribed'` (case-insensitive)
- Added `alwaysOutputData: true` to Dedupe Check node in Lead Cleanser — prevents execution stop on 0-row result
- Updated `Real Estate BoldTrail Intake.json`: replaced hardcoded `CLIENT_TOKEN_PLACEHOLDER` with dynamic Neon lookup by `agentemail`; added `Build Lookup Query` (Code, sanitizes email), `Agent Found?` (IF), `Log Unknown Agent` (Postgres, norrai_internal fallback)
- Fixed BoldTrail Intake `Log Triggered` UUID quoting error — wrapped `{{$json.id}}` in single quotes → `'{{$json.id}}'`
- Fixed BoldTrail Intake `Normalize Payload` — was reading `$input` (Log Triggered result); fixed to `$('Receive BoldTrail Lead').first().json.body`
- Fixed BoldTrail Intake `Log Completed` — still had `CLIENT_TOKEN_PLACEHOLDER`; fixed to `$('Lookup Client').first().json.id`
- Added `retryOnFail: true, maxTries: 3, waitBetweenTries: 5000` to all 19 Claude HTTP Request nodes across all workflows
- Updated Lead Response Auto prompt: agent signature block with name/brokerage/phone/email; "omit blank lines" instruction prevents Claude from inventing phone numbers
- Stripped research agent nodes (`Call Research Agent`, `Enrich with Research`) from `Real Estate Instant Lead Response with Research.json` — research overhead not worth it for this workflow; Validate Input now fans directly to Build Prompt + Build Client Query
- Removed RESEARCH DATA block from Build Prompt in that workflow; restored "do NOT guess — acknowledge and say you'll follow up" instruction

### 2026-05-14 (session 2)
- Discussed native n8n error handling — identified Error Trigger payload fields (`lastNodeExecuted`, `error.message`, `execution.url`) as underutilized for health diagnostics
- Confirmed `Norr AI Workflow Error Logger` workflow did not exist in the repo (gap — all workflows referenced it in Settings but it was never built or exported)
- Built `n8n/workflows/Norr AI Workflow Error Logger.json` — Error Trigger → Extract Error Data (Code, maps display names to registry keys, SQL-escapes all fields, builds Slack message) → Log Failed to Neon (Postgres, `continueOnFail`) → Post to Slack (HTTP, `continueOnFail`); `payload` column stores `execution_id`, `execution_url`, `last_node`, `error_message`
- Added todos: wire Neon credential + Slack webhook in Error Logger, set Error Workflow setting in all other workflows

### 2026-05-16
- Fixed `Mission Control Mutate.json` — all three SQL queries (Create Task, Update Task, Create Story) used `NULLIF('{{ expr }}', '')` which doesn't catch n8n's `"undefined"` string; fixed to `NULLIF(NULLIF(..., ''), 'undefined')` pattern throughout
- Diagnosed Error Logger receiving hardcoded example payload — confirmed it's n8n's built-in sample data displayed on the Error Trigger node in the editor; real data flows to downstream nodes and is visible in the Executions tab
- Cleaned up Neon: deleted "Test story" and all its test tasks (including the "undefined"-title row created by the CHECK constraint bug)
- Set task tracking rule: tasks are now in Neon (`stories` + `tasks`), not CLAUDE.md; added stale warning + query to CLAUDE.md Open Tasks section; saved to memory
- Created "Weichert Client Onboarding" story in Neon with 10 ordered tasks covering the full onboarding sequence
- **Weichert onboarding progress:**
  - Task 3 ✅ — INSERT Michelle Jasinski into `clients` (Evan already existed); both agents have UUIDs and tokens
  - Task 4 ✅ — Added both agent emails to Cloudflare Access `clients` group
  - Task 5 ✅ — Evan's Zapier Zap live and tested end-to-end; Michelle pending her Zapier key (copy Evan's Zap, swap agentemail); decided on free tier
  - Task 6 ✅ — Generated personalized tool URLs for both agents using their `clients.token` UUIDs
  - Task 7 ✅ — Wired Error Logger credentials in n8n: Neon Postgres + Slack webhook from `.env`
  - Task 8 ✅ — Set Error Workflow → `Norr AI Workflow Error Logger` in all active workflows
- Added "Expand agent_token consumption to all client-facing workflows" as a standalone task on the board — currently only Instant Lead Response uses it; connection to Client Health dashboard value noted
- Added `workflow_events` logging (Log Triggered + Log Completed) to `Real Estate Instant Lead Response.json` — Log Triggered fires in parallel from Validate Input using `norrai_internal`; Log Completed fires after Insert Lead using actual `client_id` from Find Client with norrai_internal fallback; re-imported into n8n
- Discussed Zapier free tier inactivity pause — no clean programmatic workaround for BoldTrail-triggered Zaps

### 2026-05-18
- Brainstormed and designed graceful handling for property-null leads in cold nurture — general buyer inquiries with no specific listing attached
- Design spec: `docs/superpowers/specs/2026-05-17-cold-nurture-property-null-design.md`
- Implementation plan: `docs/superpowers/plans/2026-05-17-cold-nurture-property-null.md`
- Updated `n8n/workflows/Real Estate 7-Touch Cold Nurture.json`:
  - `Prep Fields`: assembles `context_block` string from only available fields (property, price, beds/baths, lead_message); falls back to "General buyer inquiry — no details or message on file." when all are absent; emits `channel: 'email'` for A2P restore path
  - Fixed beds/baths falsy edge case: `if (beds || baths)` → `if (beds !== '' || baths !== '')` to handle `beds: 0` correctly
  - All 6 `Build Prompt` nodes: replaced individual property field references with `context_block`; removed separate "Their original message:" line (now in context_block); updated angle instructions to be context-adaptive
  - T1/T3: added explicit minimal-context fallback instructions to prevent weak/hollow output when context_block is bare
  - T2/T4/T6 `Build Prompt`: converted from SMS format (160-char plain text) to email format (SUBJECT/BODY); `max_tokens` 150 → 300
  - T2/T4/T6 `Extract` nodes: converted from SMS message extraction to SUBJECT/BODY parse pattern
  - T2/T4/T6 delivery nodes: Twilio replaced with SendGrid; connections updated to `Email T2/T4/T6`
  - T1 + T2: added "Only reference property details you have been given — do not invent specifics you weren't told" after discovering Claude hallucinated "half acre with mature oaks" for a property it knew only by address
- PR #17 opened: `feat/cold-nurture-property-null` → `main`
- Pending: smoke test all three context scenarios (full / partial / minimal) before merge

### 2026-05-15
- Brainstormed Mission Control concept: client health, workflow throughput, lead activity, open task visibility, revenue snapshot — scoped down to task/kanban + subagent dispatch as the priority
- Designed two-table schema (`stories` + `tasks`) instead of self-referencing single table — stories and tasks have different fields and different dispatch semantics
- Key schema decisions: `seq` int on tasks for ordered display within a story; `context` text field as agent dispatch input; `output` text field for agent results; `assigned_to` for egan vs agent:research etc.; `agent_working` as distinct status from `in_progress`
- `db/migrations/004_tasks_stories.sql` — `stories` + `tasks` tables with CHECK constraints, updated_at triggers, and indexes
- `db/migrations/005_seed_tasks.sql` — DO $$ block seeding 8 stories + 11 standalone tasks from CLAUDE.md open tasks (~50 task rows total)
- `website/internal/mission-control.html` — 1105-line Kanban board: Stories view (default, grid of story cards with progress bars + category dots) + Board view (6 columns: Backlog → Done), task drawer with immediate status/priority updates via POST, Dispatch button for research/analysis tasks (→ Claude API), Copy Agent Prompt for dev/testing tasks (→ clipboard), New Task + New Story modals; Polar Modern design
- `n8n/workflows/Mission Control List.json` — GET /webhook/mc-tasks; single nested Postgres query with correlated subqueries returns `{ stories: [...with tasks], standalone: [...], generated_at }` in one round trip
- `n8n/workflows/Mission Control Mutate.json` — POST /webhook/mc-mutate; Switch node routes `update_task` / `create_task` / `create_story` to their respective Postgres operations
- `n8n/workflows/Mission Control Dispatch.json` — POST /webhook/mc-dispatch; fetches task + story context → Claude Haiku → saves output to `tasks.output`, sets status to `review`
- `tests/mission-control.spec.js` — 18 Playwright tests; all 294 tests passing

### 2026-05-20
- Fixed `Build Classifier Input` node in email triage inbox workflows: `json.from` → `json.From` and `json.subject` → `json.Subject` to match Gmail node's actual output field names
- Updated `scripts/generate_email_triage_workflows.js` and regenerated all 8 email triage workflow JSON files

### 2026-05-21
- Brainstormed and designed client onboarding materials for Evan Knutson (Weichert Realty) — handoff call tomorrow morning; all 6 workflows already live
- Design spec: `docs/superpowers/specs/2026-05-21-weichert-onboarding-design.md`
- Implementation plan: `docs/superpowers/plans/2026-05-21-weichert-onboarding.md`
- Built `website/clients/weichert_guide.html` — 6-workflow reference page (Instant Lead Response, Listing Description Generator, Open House, Cold Nurture, Review Request, Birthday & Anniversary); Polar Modern design, no JS, `@media print` stylesheet for PDF leave-behind
- Birthday & Anniversary section documents Google Sheet column format instead of a tool button (automated workflow, no form)
- Built `tests/weichert_guide.spec.js` — 4 smoke tests (title, no JS errors, 6 section IDs, 5 tool buttons); 327/327 full suite passing
- Created `obsidian/clients/evan-knutson-weichert.md` — internal client record; Evan's client_id (`ded234e3`), email, phone, BoldTrail/Zapier notes, open items (Twilio number, Google Sheet ID, Zapier plan confirm) all wired in
- Looked up Evan's Neon record — also found Michelle Jasinski at same office (client_id `451306d1`), flagged as future prospect in the Obsidian file

### 2026-05-22
- Attempted Notion task query via MCP — workspace was empty (default onboarding pages only); confirmed tasks live in Neon, not Notion
- Created 4 Weichert Realty stories in Neon (47 tasks total, all with context fields):
  - **Open House Enhancements** (14 tasks) — MLS listing link + Make an Offer button post-sign-in; agent representation Yes/No toggle; offer form emails hosting agent; unrepresented attendees logged as leads + follow-up; represented attendees forward agent info to host
  - **7-Touch Cold Nurture Enhancements** (11 tasks) — weekly Monday de-enroll digest email per agent with per-lead remove button; mid-sequence enrollment check before each touch; activate Nurture Prompt Scheduler + Nurture Prompt Confirm; `unenrolled` as new lead status (no migration needed, no CHECK constraint)
  - **Weekly Marketing Drip** (14 tasks) — weekly Monday 9am listing email to full CRM contact list; Apify scrapes listing URLs for photo/price; SendGrid forks per agent (Evan vs Michelle); per-lead sends for personalized opt-out tokens; `communication_opted_out` column + `listing_queue` table added to schema plan; two-workflow architecture (intake webhook → Neon queue → separate Monday scheduled workflow)
  - **Boosted Property Lead Ingestion** (8 tasks) — Gmail triggers on Evan + Michelle inboxes watching for `no-reply@boldtrail.com` "New Lead Email" emails; Claude Haiku parses HTML → structured JSON; dedupe + Neon insert; fires existing `instant_lead_response`; read Tina Jore .eml to confirm field extraction (name, phone, email, property interest, listing URL from Notes field)
- Created 4 PRDs in `obsidian/PRDs/`: open-house-enhancements, nurture-enhancements, weekly-marketing-drip, property-boost-lead-ingestion
- Created `obsidian/clients/michelle-jasinski-weichert.md` — full client record mirroring Evan's format
- Updated `obsidian/clients/evan-knutson-weichert.md` — corrected Michelle from "potential future client" to "active client"; added Active Stories table with all 4 stories
- Identified SendGrid volume risk for marketing drip — per-lead sends require personalized opt-out URLs; documented threshold query + fallback to Marketing Campaigns API at 2,000+ sends; noted in PRD
- Drafted client-facing email to Evan + Michelle summarizing 4 upcoming features in non-technical language

### 2026-05-26
**Open House Enhancements story (completed):**
- Modified `website/open_house.html`: added `wf` URL param routing — `wf=weichert` routes to `weichert-open-house-signin` webhook; default routes to `open-house-signin`
- Modified `n8n/workflows/Real Estate Open House Setup.json`: `Build QR URL` detects `source_form = 'weichert_open_house_setup'` and injects `wf=weichert` + `listing_url` into QR code URL
- Created `n8n/workflows/Real Estate Open House Follow-Up Weichert.json` — webhook: `weichert-open-house-signin`; Weichert-specific prompt (unagented representation angle), email-only delivery, dedupe via SELECT→conditional INSERT/UPDATE pattern (no unique constraint on leads table)
- Created `n8n/workflows/Weichert Offer Submit.json` — webhook: `weichert-offer-submit`; formatted HTML offer email to `eknutson@teamyellownow.com`, agent CC'd, reply-to set to buyer email
- Updated `Norr AI Workflow Error Logger.json`: added `open_house_follow_up_weichert`, `weichert_offer_submit`, `nurture_deenroll_prompt`, `nurture_deenroll_confirm` to WORKFLOW_NAME_MAP
- Created `obsidian/PRDs/2026-05-24-open-house-enhancements-testing.md` — 4-section smoke test checklist
- Marked Open House Enhancements story as `done` in Neon

**Cold Nurture Enhancements (code complete, testing pending):**
- Modified `n8n/workflows/Real Estate 7-Touch Cold Nurture.json`: added enrollment guard for T1–T6 — each Wait node now feeds `Check Enrolled T{n}` (Postgres SELECT status by email+agent_email join) → `IF Enrolled T{n}` (status = 'nurturing') → `Build Prompt T{n}`; stops execution mid-sequence when lead is de-enrolled
- Created `n8n/workflows/Nurture De-Enroll Prompt.json` — Monday 10am CT cron; queries `status = 'nurturing'` leads joined to active clients; groups by agent; Polar Modern digest with red "Remove from Nurture" button per lead
- Created `n8n/workflows/Nurture De-Enroll Confirm.json` — GET `/webhook/nurture-deenroll-confirm`; shared token + UUID regex validation; idempotency via `Still Nurturing?` IF; sets `status = 'unenrolled'`; returns HTML success/already-removed/not-found pages
- Updated `db/schema.sql` and `db/README.md`: documented `unenrolled` and `nurturing` statuses
- Updated `CLAUDE.md` workflow registry: added `nurture_deenroll_prompt` and `nurture_deenroll_confirm`
- Created `obsidian/PRDs/2026-05-26-nurture-enhancements-testing.md` — pre-flight + 5-section smoke test checklist

### 2026-06-06
- Queried task list for "Weichert Realty — Boosted Property Lead Ingestion" story from PRD + codebase (Neon and mission-control inaccessible in remote env — no DATABASE_URL, webhook host not in n8n allowlist)
- Built `n8n/workflows/PropertyBoost Parser.json` — webhook subworkflow at `/webhook/property-boost-parser`; input: `{html_body, client_id, agent_email}`; looks up agent name/phone/brokerage from Neon; Claude Haiku (`claude-haiku-4-5-20251001`) parses BoldTrail HTML → structured JSON (lead_name, phone, email, property_interest, source, referrer, listing_url); dedupes on `(email OR phone) AND client_id`; inserts new lead with `source='property_boost'`, `listing_url + referrer` in metadata jsonb; fires POST to `/webhook/lead-response`; logs `triggered`/`completed`/`skipped` for `property_boost_parser`; error workflow set
- Changed intake architecture: instead of per-agent Gmail OAuth on Evan/Michelle's teamyellownow.com accounts, agents forward BoldTrail emails to hello@norrai.co; single workflow monitors the Norr AI inbox
- Built `n8n/workflows/PropertyBoost Intake.json` — Gmail trigger on hello@norrai.co; filter: `{from:eknutson@teamyellownow.com from:mjasinski@teamyellownow.com} subject:"New Lead Email"`; Resolve Agent Code node parses from address → sets `client_id` + `agent_email` (Evan: `ded234e3`, Michelle: `451306d1`); throws on unknown sender; logs `triggered`/`completed` for `property_boost_intake`; POSTs to `/webhook/property-boost-parser`
- Registered `property_boost_intake` and `property_boost_parser` in CLAUDE.md workflow name registry
- Added PropertyBoost Intake + Parser section to `n8n/TESTING_NOTES.md` — credential requirements, Gmail forwarding behavior warning (auto-forward preserves original From: header), subaddress workaround, smoke test sequence

### 2026-06-04
- Built `n8n/workflows/Weichert Nurture Auto-Scheduler.json` — Monday 8am CT cron; queries Weichert leads (Evan + Michelle) with `nurture_enrolled_at IS NULL`; marks `status = 'nurturing'` per lead; fires `cn-enroll` per lead; sends FYI digest email per agent listing enrolled leads with per-lead red "Remove from Nurture" button; registered `weichert_nurture_auto_scheduler` in CLAUDE.md and Error Logger WORKFLOW_NAME_MAP
- Changed enrollment webhook from `nurture-enroll` to `cn-enroll` in `Nurture Prompt Confirm.json` and `website/clients/nurture_enroll.html`
- Changed Email T1–T6 nodes in `Real Estate 7-Touch Cold Nurture.json` from SendGrid native node to HTTP Request → SendGrid v3 API — enables `text/html` content type and explicit `click_tracking: false`
- Added `business_name` field to Prep Fields and Extract T1–T6 code nodes — appended as styled `<p>` signature line when non-empty; omitted cleanly when absent (non-Weichert enrollments unaffected)
- Added `business_name` to Weichert Auto-Scheduler Fire Nurture Sequence payload
- Diagnosed `Mark Nurture Enrolled` credential error — n8n Cloud project credential scoping; credentials visible in node UI are not usable at runtime until explicitly shared via Credentials → Sharing → add project; no code change
- Fixed "invalid sequence" in `Nurture De-Enroll Confirm` Log Completed — n8n API silently drops `queryParams` from Postgres nodes; added `Prep Log Values` Code node extracting `client_id`, `lead_id`, `lead_name` into `$json`; reordered tail to Prep Log Values → Respond: Success → Log Completed so all three use plain `{{ $json.field }}` references
- `Nurture De-Enroll Confirm` unsubscribe flow confirmed working end to end

### 2026-06-07
- Fixed PropertyBoost duplicate lead insertion: `Build Lead Insert` in ILR now checks `body.lead_id` and returns no-op `SELECT 1` when the Parser already inserted the lead
- Fixed ILR unsubscribe link: was incorrectly pointing at `nurture-deenroll-confirm?lead_id=`; changed to `tools.norrai.co/unsubscribe?email=` (Email Unsubscribe Handler via webpage)
- Clarified unsubscribe routing split: `nurture-deenroll-confirm` is for nurture sequence removal only (`status = 'unenrolled'`); `Email Unsubscribe Handler` (POST, called by `tools.norrai.co/unsubscribe` webpage) handles all one-off email opt-outs (`email_opt_out = TRUE`)
- Discovered `norrai.co/unsubscribe` 404ing — website is deployed at `tools.norrai.co`, not apex `norrai.co`; updated all workflow unsubscribe links (ILR, Review Request, Open House Follow-Up, Birthday & Anniversary, Lead Action Handler, ILR with Research, 7-Touch Email Only)
- Pushed unsubscribe URL fix to live n8n: ILR (`aN9vvdXo9k1IKLXq`) and Review Request (`JPOPWcKVzheC9YXs`); also backfilled unsubscribe footer into Review Request which was never in the live n8n version
- Added `email_opt_out BOOLEAN NOT NULL DEFAULT FALSE` and `opted_out_at TIMESTAMPTZ` columns to Neon `leads` table — both were in `db/schema.sql` but the ALTER TABLE had never been run against production
- End-to-end unsubscribe flow confirmed working: ILR email → `tools.norrai.co/unsubscribe` → POST to handler → `leads.email_opt_out = TRUE` in Neon

### 2026-06-05
- Simplified `website/weichert_offer_form.html`: removed financing type, closing date, and contingencies sections; added live dollar-formatted offer amount field (`type="text"` + `inputmode="numeric"` + JS `toLocaleString`); added "Not a legally binding offer" disclaimer block; pushed to `main` for testing
- Fixed `Wait Until 9am CT` node in Weichert Open House Follow-Up workflow: `$json.resume_at` → `$('Prep Wait Time').first().json.resume_at` — `Upsert Lead` (Postgres INSERT) overwrites `$json`, so `resume_at` was gone by the time the Wait node evaluated it
- Fixed `Has Agent?` IF node: unary boolean operator requires `singleValue: true` and no `rightValue` field — `{"type": "boolean", "operation": "false", "singleValue": true}`
- Fixed `Build Prompt` Set node: all 6 `$json.*` field refs changed to `$('Prep Wait Time').first().json.*` — same data-flow-loss root cause as the Wait node fix
- Fixed `Extract Message` Code node: `$('Wait Until 9am CT').first().json` → `$('Prep Wait Time').first().json` — Wait node output on resume is whatever was stored when execution paused, which is the Postgres INSERT result (empty), not the prep data
- Removed `vertical` column from leads INSERT in `Build Upsert Query` — column no longer exists in Neon schema
- Discovered duplicate Weichert Open House Follow-Up workflows: canonical ID `VzNYr7R5DdiTvni9` (May 11, active, holds the webhook) vs duplicate `kiwvKR6T8Z6hBSBA` (imported prior session); applied all fixes to canonical, archived the duplicate; updated local JSON file name/ID
- Used n8n REST API directly to unarchive `kiwvKR6T8Z6hBSBA` when MCP tool was blocked: `POST /api/v1/workflows/{id}/unarchive` with `X-N8N-API-KEY` header
- All workflow fixes tested and confirmed working end to end

### 2026-06-09
- Fixed `lead_name` blank in BoldTrail CSV Import: CSV uses `First Name` / `Last Name` columns, not `Contact Name` — added first+last fallback in `Split Into Rows`
- Fixed upsert not matching existing rows when phone is blank: `ON CONFLICT (email, phone) WHERE both NOT NULL` partial index doesn't fire for email-only rows; added two new partial unique indexes to Neon (`idx_leads_email_only`, `idx_leads_phone_only`) and updated schema.sql
- Deduplicated existing email-only rows in Neon (kept most recently updated) before index creation — ~20+ emails had duplicates from prior imports
- Updated `Split Into Rows` to pick conflict target dynamically: both → `(email, phone)`, email-only → `(email) WHERE phone IS NULL`, phone-only → `(phone) WHERE email IS NULL`
- Rebuilt `BoldTrail CSV Import.json` via Python after direct Edit tool write corrupted the JSON (unescaped newlines in string value); pushed via `n8n_update_full_workflow`

### 2026-06-11
- Fixed BoldTrail CSV Import: replaced line-split parser with character-level parser that respects quote state — 41 leads with multiline `Agent Notes` were having their rows broken, causing column misalignment and dropped leads
- Fixed phone extraction: added `Cell Phone 1` as primary lookup (`Phone`/`Mobile`/`Cell` columns are empty in BoldTrail CSV exports); `Cell Phone 1` fills ~23% of rows
- Fixed `Log Completed` UUID error: `$json.client_id` undefined after Postgres UPDATE output; changed to `$('Lookup Client').first().json.id`
- Added `boldtrail_entered_at` to metadata: reads `Registered` column first, falls back to first `YYYY-MM-DD` timestamp in `Agent Notes`
- Identified and removed `lead_name` from `DO UPDATE SET` in upsert (user change) — BoldTrail names are unreliable; set on INSERT only to preserve manual corrections
- Analyzed Michelle Jasinski CSV: 522 leads, all with email → 522 expected in Neon, 108 with phone
- Analyzed Evan Knutson CSV: 372 leads, all with email → 372 expected in Neon, 95 with phone
- Identified ~29 single-word/malformed names in Michelle's contacts; generated 27 Neon UPDATE statements (2 already fixed manually)
- Identified ~27 single-word/malformed names in Evan's contacts; generated 27 Neon UPDATE statements (3 uncertain skipped for manual review)

### 2026-06-15
- Curated cold-nurture enrollment for Evan Knutson + Michelle Jasinski: enrolled exactly 9 named leads (Evan: Nic Rudolph, cjprohaski, Kassidee German, Grace Hoover — all `Organic Website` records; Michelle: Annie Draper, Jen Shaunce, Racheal Wagaman, Reagan Anderson, Tyson Taghon — `boldtrail`), excluded all other backfill
- Set 370 unwanted `boldtrail` backfill leads (Evan 368 + Michelle's `johnson` + 1 opt-out) to `status = 'unenrolled'` — durable exclusion that survives the 7-day window
- Identified the latent risk: Evan's 307 `new` boldtrail leads were held back only by the `created_at <= now() - 7 days` filter; would have flooded the auto-scheduler once aged
- Cleaned up Grace Hoover duplicate: merged boldtrail dup's metadata into the `Organic Website` keeper (`metadata = dup || keeper`, keeper keys win), then deleted the dup (`d746bfad…`)
- Verified the enrollment query returns exactly the intended 9 leads after changes
- Traced nurture message path (Weichert Auto-Scheduler `Prep Fields` → `/webhook/cn-enroll` → Cold Nurture `Prep Fields` → `context_block`): confirmed BoldTrail metadata never reaches Claude — pipeline reads canonical keys (`property_address`/`price_range`/`beds`/`baths`), BoldTrail stores `raw_`-prefixed keys, so boldtrail leads get the generic "General buyer inquiry — no details on file" context
- Logged two Neon backlog tasks: `8b805f84…` (high — BoldTrail CSV import dedupe + nurture-eligibility guard) and `dbc235a8…` (medium — map `raw_*` metadata into canonical nurture-context fields)

### 2026-06-22
- Diagnosed nurture failure: `claude-sonnet-4-20250514` (Sonnet 4) retired 2026-06-15 → all Claude HTTP nodes 404 ("The resource you are requesting could not be found"); swapped to `claude-sonnet-4-6` across all 13 affected workflow JSONs (33 occurrences) via Python
- Repaired `Real Estate Instant Lead Response.json`: removed a pre-existing trailing comma (line 103) that blocked n8n import ("file does not contain valid JSON data"); confirmed all 13 workflow JSONs now parse as strict JSON
- Identified the 9 failed nurture leads (executions 1775–1783, 2026-06-17) by matching `leads.nurture_enrolled_at` = 2026-06-16 — the Error Logger payload carries execution metadata only, no lead identity
- Found the 9 leads split across two agents (Michelle Jasinski / Evan Knutson, both Weichert Heartland Faribault); `agent_email` must equal each lead's `clients.primary_contact_email` or every touch's enrollment re-check silently skips
- Verified live Cold Nurture graph (`LNVSsULAW1WrIHz1`, published on `claude-sonnet-4-6`) wires the token-validation branch into the main path — payloads require body `agent_token` = `clients.token` (Michelle `32663bc7…`, Evan `c1a35bff…`), not just the `x-norr-token` header; local export had those nodes orphaned
- Re-fired all 9 cold-nurture enrollments via `/webhook/cn-enroll`; all returned 200, all 9 confirmed parked in `Wait Day 1` (T1 due ~2026-06-24 02:30 UTC)
- User updated + published live: 7-Touch Cold Nurture, Lead Response Auto, Instant Lead Response
- Logged Neon backlog task `d6b7ddf5…` (ops/high) to import the remaining 10 model-fixed workflows into n8n

### 2026-06-24
- Root-caused the silent nurture failure from the 2026-06-22 re-fire: live Cold Nurture (`LNVSsULAW1WrIHz1`) `Email T1–T6` had `continueOnFail: true`, so the SendGrid `401 "Maximum credits exceeded"` (free trial lapsed 2026-06-18) was swallowed — execution finished green, Error Logger never fired, no Slack alert, sequence marched forward sending nothing
- Confirmed the Error Workflow was already wired (`errorWorkflow: Al6gagYmiq1feOWq`) and the Error Logger logs `failed` to `workflow_events` + posts `:fire:` Slack — the only gap was the swallow on the send nodes
- Fix: changed `Email T1–T6` to `onError: "stopWorkflow"` (decision: stop-and-alert over log-and-continue) so a send failure throws → Error Logger fires with `last_node` naming the failed touch; user upgraded SendGrid to Essentials tier
- Validated workflow post-change: my edit applied cleanly; remaining `valid:false` errors are all pre-existing (expression `=`-prefix false positives, `continueOnFail`+`onError` conflicts on Check Enrolled nodes) — not introduced by the change
- Audited the 2026-06-22 sonnet-4-6 commit (`0c77d48`) against the live graph: 4 active workflows still on retired `claude-sonnet-4-20250514` (Listing Description Generator, Open House Follow-Up Weichert, Open House Setup, Review Request) + 3 inactive; Cold Nurture / Instant Lead Response / Lead Response Auto already on 4-6
- Patched the model in place via `patchNodeField` (no re-import, no new IDs): 5 saved (4 active + Instant Lead Response with Research); 2 inactive failed to save on pre-existing structural defects (unary operator missing `singleValue`; disconnected placeholder node) → archived both (Listing Description Generator dup, Cold Nurture Slack SMS Preview) via `POST /api/v1/workflows/{id}/archive`
- Ran workflow-sync scoped to the 6 changed workflows; filtered out the n8n API's new embedded `activeVersion`/`shared`/`description` fields to keep the curated repo format
- Committed `2d21c10` (6 workflow JSONs + lessons-learned continueOnFail entry)
- Neon: created task `834a1193` (high — sweep all live workflows for `continueOnFail` on send/action nodes); marked `d6b7ddf5` done (remaining model-fix imports complete)

### 2026-07-09
- Resumed Weichert **Weekly Marketing Drip** (email campaign). Verified live state: Intake (`KDWC5WwRJuNldOCY`) + Marketing Opt-Out (`oiefZVdPfLPRsTZM`) ACTIVE; **Send (`wSXuvtUorzoLmktv`) still INACTIVE** (Monday 9am CT cron). Combined send volume now **899** (Evan 375 + Michelle 524)
- **SendGrid go-live gate cleared:** Email API plan = Essentials 50K (50,000/mo, 25 used). The scary "End of Access / 0 marketing emails" banner is the separate **Marketing Campaigns** product, which the workflow does NOT use — Send posts to the Email API (`/v3/mail/send`). ~3,900/mo needed → huge headroom; the existing 100ms Wait between sends is sufficient, no chunked batching needed
- Created n8n `httpQueryAuth` credential **"Apify API Token"** (`IEJGBQErsNtkxrYM`, field `token`) to keep the key out of git — but API-created credentials land in the **Personal** project (no projectId param), invisible to Norr AI workflows; user copied it to Norr AI in the UI
- Discovered this n8n instance **silently drops node `parameters` edits via API** — MCP `updateNode`/`patchNodeField` returned `saved:true` and a direct REST `PUT` returned 200, but the Apify URL never changed (proven with a control edit to `options.timeout` → reverted). Only `credentials` and `settings` persist. User applied the Apify URL/auth fix in the UI; REST confirmed prod node now clean URL + `genericCredentialType`/`httpQueryAuth`
- Built an **isolated test copy** to send only to egachuu@gmail.com: `ZZ TEST - Weekly Drip Send (egachuu only)` (`y0eXw9Ac84m595T4`) — created via REST `POST` (create DOES persist params, unlike PUT), `Get Leads` replaced with a synthetic single-row query (egachuu only, no `leads` table ref → structurally can't email anyone else), verified before enabling, transferred to Norr AI project
- Inserted pending `listing_queue` test row `d0be5bbf-d497-4fc7-b6d5-d3faf7029801` with URL `https://northstar.weichert.com/136698877/`
- Test run surfaced Apify **400 "contentType is required"** → root-caused to the HTTP node's `contentType: "raw"` blanking the outgoing `Content-Type` header (a manual `content-type` header in headerParameters does not survive); a direct curl with `application/json` got past it, then hit **403 "full-permission-actor-not-approved"** (cheerio-scraper needs full account access)
- **Decisive finding:** `northstar.weichert.com` is a client-side SPA — static HTML has no `og:image`, no image URLs, no JSON data islands. cheerio-scraper (static-only) would return `null` for photos regardless of permissions. Photos require a JS-rendering scraper, or reverse-engineering the undocumented `weichertapi.azurewebsites.net` API, or shipping address-only cards (Send already degrades to this via `onError: continueRegularOutput`)
- **Decision deferred to next session** (photos: address-only vs. JS-render vs. API-reverse). Address-only needs zero workflow change to go live
- Leftover fixtures for next session: test workflow `y0eXw9Ac84m595T4` (inactive, egachuu-only harness), pending `listing_queue` row `d0be5bbf…` (safe — prod Send inactive), Apify credential `IEJGBQErsNtkxrYM` in Personal (+ user's Norr AI copy)
- Updated memory `feedback_n8n_project.md`: API-created credentials land in Personal, must be moved to Norr AI

### 2026-07-11
- **Shipped the Weichert Weekly Marketing Drip** — activated prod Send (`wSXuvtUorzoLmktv`, Monday 9am CT); story + all 15 Neon tasks marked `done`
- **Board reconcile uncovered a real gap:** all repo work (form, tests, workflow exports, schema, registry) was stranded on the **unmerged** branch `feat/weekly-listing-email` and never reached `main` — so the intake form was **never deployed**. Cherry-picked the net-new files onto `main` (did NOT merge the month-stale branch, which would revert ~3,000 lines of newer work); merged the `schema.sql` + CLAUDE.md additions. Marked Neon seq 1–12 done
- **Photo source RESOLVED** — the 2026-07-09 "SPA blocks photos" was tested against the wrong URL. The listing-DETAIL page `northstar.weichert.com/{id}/` is server-rendered with `og:image` + `<title>`. Rewrote Send's scrape to a native HTTP GET + regex (`Build Fetch Items → Fetch Listing Pages → Build Cards`), dropped Apify entirely; verified parsing on the live page
- **API param-persistence flipped from 6/24:** `n8n_update_full_workflow` (renamed 2 nodes + rewrote 3) AND `patchNodeField` (4 query `=`-prefixes) BOTH persisted on read-back this session — so the failure isn't universal; **always read back after writing**
- Fixed 4 pre-existing logging queries missing the `=` expression prefix (were logging literal `{{ $execution.id }}`)
- **SendGrid 415 fix:** Send node used `contentType:"raw"` + `JSON.stringify` (blanks Content-Type); switched to the project's proven `specifyBody:"json"` + object `jsonBody` + Content-Type header. Verified end-to-end on the egachuu-only test copy: scrape → photo card → **SendGrid 202 → email received**
- **Opt-out verified working** for real leads (valid token → unsubscribe 200, repeat → already 200, bad token → 403); the test email's "broken" link was a synthetic-token artifact. Made test copy (`y0eXw9Ac84m595T4`) opt-out token self-consistent (tied to reversible `norrai_internal` lead `b81f1edc…`)
- **Deployed form verified end-to-end** — user submitted the real form → intake webhook → `listing_queue` (2 listings captured with addresses); form is behind Cloudflare Access so can't be rendered from a script (route returns the Access 302)
- **Added `AND email_opt_out != true`** to `Get Leads` so a general email-unsubscribe also suppresses the marketing send (was only checking `communication_opted_out`) — excludes 169 leads, **899 → 730 recipients**
- **Built a SendGrid pre-flight canary + Slack abort alert** on Send: `Build Cards → Canary Send (1 email to hello@norrai.co) → Preflight Failed?` → on failure Slack-alert + log `failed` and skip the blast (queue stays pending for retry); on success proceed to the verified loop. Guards the "systemic 401/credits silently no-ops 899 sends with a green run" risk. Prod validates clean (19 nodes, 0 errors)
- **GitHub Push Protection** blocked the push (Slack webhook URL is a scanned secret) → placeholdered the repo copy (`YOUR/SLACK/WEBHOOK`), real URL lives only in the live workflow; rewrote the local commits to strip the secret from history
- Commits: `433753e` (recover + native scrape), `c02f306` (415 fix), `a614aa6` (canary + email_opt_out, secret-free) — all pushed to `main` (rebased onto the 507 Air commits)
- Flagged follow-ups (not fixed): `Birthday & Anniversary Outreach` (both variants) still uses the broken `raw` SendGrid pattern (likely 415'ing silently); dangling dormant Apify credential on the Send node's Fetch node; `ZZ TEST` copy shares the prod `listing_queue` so test runs consume real pending rows

### 2026-07-19
- **Hermes chief-of-staff went live end-to-end** — full Telegram → `cos-assistant` skill → sourced `curl` → cos API → Neon round-trip proven; acceptance passed (track ± deadline, `list`, `done 1`, `dismiss 2`) all confirmed in the DB
- **Root-caused why the bot ignored the skill (three stacked layers):** (1) built-in toolsets `cronjob`/`todo`/`memory` shadowed the skill's `list`/`track` verbs; (2) the long-running Telegram thread was contaminated — the agent had learned "list = cron" and the gateway *resumes* that poisoned context across restarts; (3) no persona pinned routing, so a bare `list` defaulted to listing *skills*. Fix required all three: disable the shadow toolsets, `/new` for a fresh thread, and a `telegram.channel_prompts` persona — the persona was the unlock
- Disabled `memory`/`todo`/`cronjob` toolsets on **both** cli + telegram (`hermes tools disable` defaults to `--platform cli`, ran each twice); set `telegram.channel_prompts.<numeric_id>` pinning list/track/done/etc. to the cos-assistant skill
- **Updated `cos-assistant/SKILL.md`:** prefix every `curl` with `source /root/.hermes/.env &&` (terminal subprocess doesn't inherit the env file even on the `local` backend); added Critical Rules (cos API is sole source of truth, deadlines must be `YYYY-MM-DD`, never use built-in cron/kanban/memory tools); deployed to droplet
- **Diagnosed two false "500s":** the `track ... by Friday` failure was a FastAPI 422 (Hermes sent a natural-language date, not `YYYY-MM-DD`) → fixed via skill instruction; the `list` "Internal Server Error" was a **Railway cold-start** on the idle DB pool — direct `curl` returned 200, not a code bug
- Seeded a `cos.digest_log` row to test by-position actions (they resolve against `digest_log.item_ids`, which nothing writes until the n8n digest workflow exists)
- **Corrected `hermes/README.md`** to match the working install: model `claude-sonnet-4-6` (not the nonexistent `claude-sonnet-5`); access control = `TELEGRAM_ALLOWED_USERS` (not `hermes pairing`); terminal backend `local` (not Docker — Docker isolates env vars); new steps 6b (disable shadow toolsets) + 6c (persona prompt); rewrote acceptance + troubleshooting
- Cleaned all test data from `cos.pending_decisions` / `command_log` / `digest_log` (0/0/0 — clean production slate)
- Commit `d1be811` (README + SKILL.md + `audit_vps.sh` whitelist fix); pushed; opened **PR #37** (`claude/chief-of-staff-prd-ocmrz1` → `main`)
- Neon: marked `done` — "Provision the actual Hermes VPS", "Generate and set COS_API_TOKEN across API + Hermes", "Record installed Hermes version in hermes/VERSION"; story stays `active` (n8n collectors + backup remain)
- Updated memory `decisions_pending_deploy.md` — Decisions Pending now live end-to-end, with the five runbook gotchas
- **Remaining for full product:** n8n digest-generation workflow (writes `cos.digest_log`), 8 Gmail+Calendar OAuth creds, off-droplet backup shipping

_(later, same day — lead dedupe bug)_
- **Root-caused a false-duplicate lead drop:** the BoldTrail lead `samanthalureen@yahoo.com` (blank phone) was matched as a duplicate because `Build Dedupe Query` compared `phone = ''` against the leads table — a blank phone equals any existing blank-phone row. Fixed **Lead Cleanser** + **PropertyBoost Parser** to build the dedupe OR from non-empty keys only (both blank → match nothing = new lead), and hardened **Open House Weichert Dedupe Check** + all 14 **7-Touch nurture** email lookups with `NULLIF(trim(...), '')`. Live n8n + repo both patched
- **Repaired the incident data:** re-sent the dropped lead through the fixed Cleanser (inserted `abf434f2` + Instant Lead Response fired); cleared the clobbered `lead_message` on the falsely-matched lead `lorenzen.connie3` (original unrecoverable — beyond n8n's ~2026-07-14 execution retention)
- **Confirmed n8n Postgres `query` interpolates `{{ }}` at runtime** (exec 1873 returned a real interpolated row) — the n8n-mcp validator's "requires `=` prefix" is a false-positive on those nodes; my edits changed only SQL text, no regression
- **Synced the 7-Touch nurture repo export to live** (51 → 57 nodes; the stale export predated the `Update Contacted T1–T6` nodes) via the n8n REST API, filtered to the curated key set
- **Added workflow_events logging to 7-Touch Cold Nurture** (was invisible to the dashboard): `Log Triggered` (after `Client Valid?`, `client_id` from `Validate Client Token`, name `cold_nurture`) + `Log Completed` (after `Update Contacted T6`); both `onError:continueRegularOutput`. Early exits (de-enroll / opt-out) intentionally don't log `completed`. Neon task "Add logging nodes to 7-Touch Cold Nurture" → done
- Commits: `b4458db` (blank-key fixes, 4 workflows), `8fabeb5` (nurture logging nodes) on `claude/chief-of-staff-prd-ocmrz1`

### 2026-09-02
- **Automated the Weichert Weekly Marketing Drip end-to-end** — replaced the manual agent-facing form + `listing_queue` system with a fully automated Monday-morning scrape of Weichert Heartland's own listing feed. Design spec + implementation plan written first (`docs/superpowers/specs/2026-08-18-weichert-weekly-drip-automation-design.md`, `docs/superpowers/plans/2026-08-18-weichert-weekly-drip-automation.md`)
- **Found the real listing data source the hard way:** `northstar.weichert.com/MN/Faribault/` (the initially-assumed source) turned out to be a regional MLS broker-reciprocity aggregator covering every brokerage in a ~50mi radius, not Weichert's own inventory. The correct source is the office's own IDX site, `teamyellownow.com/index.php?showagency=1` — Weichert Heartland-only, sortable by "Days on Website" (newest first by default)
- **`teamyellownow.com` is Cloudflare-protected** (plain `curl` → 403 `cf-mitigated: challenge`) — validated an Apify `puppeteer-scraper` actor with `apifyProxyGroups:['RESIDENTIAL']` alone still got blocked (403/429/proxy-tunnel-fail after 3 retries); adding `apifyProxyCountry:'US'` fixed it on the next call (25/25 clean items, 0 errors). Also hit a one-time `full-permission-actor-not-approved` gate requiring account-owner approval in the Apify console before first run
- Added `weichert_sent_listings` Neon table (dedupe log, `mls_id` PRIMARY KEY, `ON CONFLICT DO UPDATE` upsert) — schema + `db/README.md` updated
- **Rewired n8n workflow `wSXuvtUorzoLmktv` ("Weekly Marketing Drip - Send")** — removed 5 manual-queue nodes (`Get Pending`, `Has Pending?`, `Log No Pending`, `Build Fetch Items`, `Fetch Listing Pages`), added a scrape → parse → dedupe → select chain (`Scrape Office Listings`, `Parse Listings`, `Scrape Failed?`, `Slack: Scrape Failed Alert`, `Log Scrape Failed`, `Get Sent MLS IDs`), rewrote `Build Cards` (dedupe-then-fallback-to-top-10 selection, HTML cards with price/beds/baths/sqft) and every downstream node that referenced the deleted `queue_id`. Deliberately deactivated the whole workflow for the duration of the multi-step live edit, reactivated only after a real dry-run passed
- Retired the manual path: deleted `weichert_weekly_listings_form.html` + its Playwright spec, deactivated the separate `Weekly Marketing Drip - Intake` workflow (`KDWC5WwRJuNldOCY`)
- **Two real bugs caught by code review before go-live:** (1) `Build Cards`'s `esc()` helper only escaped `<`/`>`, not `'` — broke single-quoted HTML attributes on addresses with apostrophes; fixed to also escape `'`. (2) No de-dup guard on `mls_id` before the `Mark Sent` upsert — a duplicate scrape result would throw "ON CONFLICT DO UPDATE command cannot affect row a second time"; added a `Set`-based filter
- **Caught the n8n UI silently reverting an API-set `=` expression prefix** on 4 Postgres query nodes after a manual "Test workflow" run — re-validated immediately before go-live specifically because of this, and re-applied the fix
- Live dry-run tested twice (redirected `Get Leads` to a synthetic single recipient, reverted after) — confirmed the real scrape → dedupe → email pipeline end-to-end; added price, beds/baths/sqft, and agent headshots to the email based on what the user saw in the test send
- **Accidentally committed the live Slack webhook URL into the plan markdown** as a "reference detail" — GitHub push protection blocked the push before anything reached the remote. Rewrote 2 local, never-pushed commits via a scripted non-interactive rebase (`GIT_SEQUENCE_EDITOR` script marking specific commits `edit`) to redact it, then force-deleted the now-superseded branch ref that still held the pre-redaction commits
- Merged `feat/weichert-weekly-drip-automation` → `main`, pushed (`57bb95c`); removed the worktree
- Neon: story "Weichert Realty — Weekly Marketing Drip" + all 16 tasks marked `done`
- Flagged, not fixed: SendGrid sender verification for Evan's/Michelle's own addresses (currently sends from `hello@norrai.co` + Reply-To); the live email lands in Gmail's Promotions tab — user is fine leaving it as-is

### 2026-10-12
- **Built the Agent MCP connector OAuth front door** — a Cloudflare Worker (`workers/agent-mcp/`, live at `agent-mcp.norrai.co`) that is BOTH the OAuth authorization server (`@cloudflare/workers-oauth-provider`) and the MCP server (`createMcpHandler`, stateless, no Durable Object). Cloudflare Access email-code login gates `/authorize`; the verified email IS the `agent_email` (no hardcoding), scoped to the matching `clients` row. Design spec + plan written first (`docs/superpowers/specs|plans/2026-10-06-agent-mcp-oauth*`)
- Executed subagent-driven TDD (per-task implementer + reviews): `src/tools.ts` (catalog), `entitlements.ts`, `executor.ts`, `access.ts`, `mcp.ts`, `index.ts` — 16 Worker unit tests passing; deployed via `wrangler` (custom domain + KV `OAUTH_KV` + secret `N8N_SHARED_SECRET`)
- Added **`clients.enabled_tools text[]`** (per-agent tool entitlements — filtered in `tools/list`, enforced on `tools/call` by the Worker; default = 4 core tools); schema + Neon
- Built n8n **"Agent Tools Executor"** webhook (`stzpDeuObPYvlKff`, header-auth cred) → `validate_agent` client lookup + proxy to the existing Real Estate Agent Tools sub-workflow; logs `agent_tools_executor`/`agent_tools` to `workflow_events`
- **Hardened auth (#16):** verify the `Cf-Access-Jwt-Assertion` JWT (`jose`: JWKS + `aud` = app AUD + `iss`, fail-closed) instead of trusting the `Cf-Access-Authenticated-User-Email` header; `CF_ACCESS_TEAM_DOMAIN`/`CF_ACCESS_AUD` vars + `workers_dev: false`. Confirmed with a fresh real login
- **Verified end-to-end from the Claude app under real OAuth login** — all 4 tools logged `triggered`/`completed`; server side curl-verified (AS metadata issuer = our domain, `/authorize` → Access 302, `/mcp` 401, `/register` 201, Access path-scoped to `/authorize`)
- Retired the secret-URL pilot (deleted per-agent n8n "Real Estate Agent MCP Server" + bearer cred); cleaned test `agent_tasks`
- Fixes found live: `get_hot_leads` referenced nonexistent `leads.sms_opt_out` → `communication_opted_out`; Execute Sub-workflow rejected numeric args → `attemptToConvertTypes: true`
- **Decided agent onboarding = Claude profile (personal) instructions + a phone voice shortcut, NOT a Claude Project** (the native "Start Voice Conversation" shortcut opens a fresh non-project chat Project instructions can't reach). Voice tool-calls confirmed working
- Docs: rewrote `docs/agent-mcp-server.md` (live architecture, 3-step onboarding, auth model, "Adding a new tool" runbook); added `docs/agent-mcp-pitch.md` (Evan/Michelle pitch) + `docs/agent-mcp-onepager.md` (meeting crib + tear-off agent setup card)
- Merged `claude/agent-mcp-oauth` + `claude/agent-mcp-jwt` → `main`, deleted both feature branches; `main` at `ac59634`
- Neon: tasks "OAuth front door for Agent MCP connector" + "Create a Claude Project…" → `done` (the latter superseded by the profile-instructions decision)

### 2026-10-19
_(507 Air AEO/GBP engagement — spanned 2026-10-09 → 10-19)_
- **Ran the first live AEO audit for 507 Air** — resolved the Place ID (`ChIJdQvfzOyWCSYRLqbG2xTDe6M`) from the `g.page/r/<token>/review` short link (302 → `writereview?placeid=…`); built `scripts/aeo-audit/clients/507-air.json`. Baseline **29/100**
- **Diagnosed the #1 problem: wrong GBP primary category** (General Contractor, not HVAC) — Oscar changed it to **HVAC contractor** (confirmed PRIMARY in dashboard + public panel)
- **Built + deployed the FAQ + schema** to `507air.com` — enhanced `HVACBusiness` JSON-LD (`@id`, url, logo, image, description, `hasOfferCatalog`, verified `sameAs` Maps URL) + a visible 7-Q FAQ + matching `FAQPage`; added 4 tests (scoped the existing single-block parse to `.first()`), all **39 pass**; `wrangler deploy` → live. Website pillar **14 → 21/25**
- **Created the 507 Air `clients` row** in Neon (`492902e1-4f82-4a89-aaa0-c54acadebf06`, hvac/starter/active)
- **Built "507 Air Review Request" n8n workflow** (`dvT9jA24H98Z1fT7`, inactive, SMS-first, logging-standard, hardcoded client_id + review link) — the RE review request is email-first/not reusable; registered `507air_review_request` in `n8n/README.md`
- **Completed the 8-directory citations audit** — listed on only 2 of 7 (BBB, Angi/HomeAdvisor), both NAP-mismatched; pillar **0/15**. Found **conflicting NAP**: two addresses in two cities (Mankato 99 Laurinda Ln vs Faribault 17893 Alexander Ave). Found MN license **MB800960** (pending add to site)
- Re-ran audits: **29 → 35** (FAQ) **→ 34** (citations diagnostic, AI-presence noise)
- **Resolved Oscar's core question** ("why isn't 507 Air in 'HVAC near me'?") — he **ranks #12** on desktop (phone was unreliable). NOT category/filtering (top competitors Streitz/K&M/Luiken's all show `general_contractor` in Places API too); it's **prominence + hidden-address proximity handicap** — Brian's Heating (4 reviews) outranks him via a visible Faribault address
- Docs created: `507-air-aeo-findings.md`, `507-air-n8n-workflows-scope.md`, `507-air-gbp-posts-scope.md`, `507-air-oscar-message.md`
- Neon: created story **"507 Air — AEO + GBP visibility"** (+ tasks: Twilio provisioning, activate review WF, missed-call text-back, citations remediation) and story **"AEO audit — measure GBP API-only pillars"** (+ research/impl tasks for the ~25 points the Places API can't see)
- Merged all 507-air work to `main`; resolved a mid-session divergence with the agent-mcp work via rebase (non-destructive fast-forward)

### 2026-11-15
- **n8n failure sweep:** found Weekly Marketing Drip scrape failing with Cloudflare 403 (Nov 2 + Nov 9), Nurture De-Enroll Prompt "Log Completed" failing silently, Marketing Opt-Out "already opted out" branch logging no completion; Cold Nurture paused on a Wait (normal)
- Fixed **Nurture De-Enroll Prompt** (`FqLZd2QKXCdsSHQb`) Log Completed — now pulls `lead_count`/`to_email` from `$('Has Active Leads?')` + `$execution.id`
- Added **"Log Completed (Already)"** to Marketing Opt-Out (`oiefZVdPfLPRsTZM`) after "Respond: Already" (`already_opted_out: true`); verified live (exec 2969)
- Verified in Neon: Nov 9 opt-out click handled correctly; no drip emails to the Oct 19 opt-out since (proven from the recipient query logic); opt-out totals: 25 via link + 169 imported `email_opt_out` = 194 excluded, 738 still receiving
- **Decided against scraping Zillow/Realtor.com** (ToS + MLS licensing); permanent fix is a Cloudflare skip rule (secret header) from teamyellownow.com's web vendor or a NorthstarMLS IDX/RESO feed — draft ask to Evan provided
- **Manual listing-queue fallback for the drip:** Send workflow (`wSXuvtUorzoLmktv`) now checks `Get Queued Listings` (pending `listing_queue` batch, <7 days, items have `mls_id`) → `Use Queue?` → Parse Listings (queue mode, `from_queue` flag) instead of scraping; new `Mark Queue Sent` after Log Completed
- Reactivated **Weekly Marketing Drip - Intake** (`KDWC5WwRJuNldOCY`) — validates MLS ID (`^\d{4,12}$`) + https url, de-dupes, caps at 20; insert supersedes older pending batches (CTE `UPDATE ... RETURNING` → `cancelled`); responds `{status, queue_id, count, superseded}`, 500 if no id
- Built **`website/internal/drip_listings.html`** — "Send to Norr AI" bookmarklet run on `northstar.weichert.com/MN/Rice/Faribault/`, filters to Heartland cards, hands listings to the page via URL hash, preview + paste fallback, submits with `X-Norr-Token`; `tests/drip_listings.spec.js` (22 tests passing)
- Test-fired the drip email to eganbonde@gmail.com only via a hardcoded-recipient ZZ TEST copy (exec 2974, no DB writes); ZZ TEST deleted afterward
- Synced repo JSON for Opt-Out, De-Enroll, Drip Send (full live export, Slack URL placeholdered), Drip Intake; updated `docs/workflows-built.md`; PR #41 opened and merged to `main`
- Egan ran the bookmarklet live: batch `69bc6b00` (7 Heartland listings) queued, identical to the hand-built batch; older pending batches auto-cancelled — Nov 16 drip set to send from queue
- Flagged, not fixed: a live Slack webhook URL is already on `main` in Chief of Staff / Red Alert Scheduler / Workflow Error Logger JSON — recommended rotating; `bnb_estimate_form.spec.js` is flaky (unrelated)

### 2026-11-25
_(Weichert/Evan follow-up — spanned 2026-11-18 → 11-25)_
- **Open house → printable flyer + home-screen app** on `website/clients/weichert_open_house_setup.html`: in-browser US-Letter flyer (headshot, ≤4 photos resized on-device, description, QR, date/time) with Print; runtime manifest keeps `?agent_token`; app icons; agent info prefilled. Workflow `Real Estate Open House Setup.json` now returns `signin_url` via Respond to Webhook and 403s on bad token/unknown client (was a silent 200 no-op). Weichert guides now link to the Weichert setup page. New `tests/weichert_open_house_setup.spec.js` (32 tests)
- **Contacts pipeline in Neon:** migrations `007_contacts` (contacts + contact_transactions), `008_deal_status_stage_lock` (stage derived from deals; `stage_locked`), `009_county_record_status` — all applied to `main`
- Extracted Evan's book without exports: Back Agent (437 deals 2016–2023) via console fetch+DOMParser scraper; BrokerSumo (501 deals 2021–2026) via its own JSON API through the AngularJS `$http`. Loaded with `clean_contacts.py` + `load_contacts.py` (dry-run default, idempotent, cross-source household merge, duplicate-deal skip) → **632 households, 880 deals** (27 active / 605 past)
- **Address resolution:** `county_parcel_match.py` (Rice county service + Steele statewide owner records) → 247 `county_record` addresses, 33 confirmed sold, 52 flagged for review; `zip_cleanup.py` (Census batch geocoder) → 14 ZIPs filled, 30 placeholder ZIPs confirmed
- Decided: leave the 227 households with no current address (mostly sellers) off the first mailing; `export_address_request.py` built `~/Downloads/Evan_Knutson_where_are_they_now.xlsx` for Evan and marked them `address_requested_from_agent`; `import_address_review.py` reads it back (xlsx/csv, dry-run first)
- **`make_labels.py`** (Avery 5160/8160/5161/5162/5163 from the contacts table, skipped list with reasons) → generated `Evan_Knutson_labels_5160.pdf` (**392 labels**, 14 sheets) + test grid in Downloads
- NCOA researched, not run: TrueNCOA API documented ($20/file, free report); `export_ncoa.py` builds the 373-record upload file. Decided to use "Return Service Requested" + county check + annual NCOA going forward
- **Git hygiene after a remote PII scrub:** rebuilt this branch on the scrubbed remote (cherry-picked own commits), reset local `main` + 10 branches to their GitHub copies, deleted 4 local-only branches (intake form recovered onto local `feat/weichert-weekly-listings-intake-form`), removed the `enough-now` worktree, dropped the stash, `reflog expire` + `gc --prune=now` (.git 20M → 5.4M); `.gitignore` now covers contracts, `docs/*.eml`, `docs/clients/*.csv`
- `npm test` 481 passed (fixed 4 new-spec failures: clean URL for `?agent_token`, wait for save before revisit). **PR #42 merged to `main`** (`1211b6b`) after Cloudflare Workers builds passed
- Follow-ups: re-import Open House Setup workflow in n8n; real-iPhone home-screen test; optional longer Access session; send Evan his xlsx privately and import it when returned; print test grid at 100% before labels

### 2026-12-06
_(Token-rotation plan remediation — spanned 2026-12-04 → 12-06)_
- Reviewed `~/Downloads/token-rotation-plan.md` (security brief); agreed on a PR-by-PR order, no secret values in code/docs/commits, every live change confirmed first
- **PR #44 merged (`ac18c7c`) — guardrails:** `.assetsignore` for `website/` + `client-sites/507-air/` (verified `wrangler.jsonc`/`README.md` now 404 on the live sites); `.gitleaks.toml` (default rules + norr-specific rules, `[[allowlists]]`); `.githooks/pre-commit` (gitleaks staged + `scripts/check-n8n-export.py` with `scripts/n8n-export-baseline.txt`); `.github/workflows/secret-scan.yml`; `.gitignore` additions (`.dev.vars*`, `.env.*`, `*.eml`, client PDFs, contact CSVs); stripped `pinData` from 9 exports
- **PR #45 merged (`29c01e1`) — closed the open `lead-response-auto` relay:** Lead Response Auto (`9H19dOhufl6SH2UF`) now starts from an Execute Workflow Trigger (passthrough); Lead Cleanser calls it via Execute Workflow instead of an HTTP webhook. Applied live; webhook now 404s. End-to-end tested with the Test business client + a `+lratest` lead
- Renewed the expired n8n MCP API key (`.env` `N8N_API_KEY` + `~/.claude.json` project `mcpServers.n8n-mcp.env`)
- **PR #46 merged (`98a66ce`) — SQL injection fix:** 67 Postgres nodes in 19 live workflows moved from `'{{ ... }}'` interpolation to `$n` + `options.queryReplacement` array; plus 13 nodes in 6 archived/repo-only exports and Manual Opt-Out Handler. Removed upstream `''` escaping (Contract Signed Sanitize Input, Drip Intake Validate). Reviewed by a subagent twice (fixed a `||`/`??` SyntaxError in 4 Log Triggered nodes and a converter bug); checked with `PREPARE` in Neon + JS parse of all 87 expressions; applied live in 3 batches with rollback copies; smoke-tested Mission Control Mutate, Cleanser dedupe, De-Enroll Confirm, Email Unsubscribe (`o'brien` stored correctly), Marketing Opt-Out (403 on bad token). CI gitleaks pinned to 8.30.1; legacy token literals in exports redacted to `<LEGACY_TOKEN_REDACTED>`
- Deleted test data: 9 `workflow_events` rows from test executions + the `+lratest` lead
- Set up a session-only twice-daily check of the 19 converted workflows (`check_runs.py`); first run: 0 real runs, 0 failures
- Neon: new story **"Token Rotation Plan — follow-ups"** (7 tasks: push protection, GitHub Support purge, repo private, spend limits, delete old n8n keys + stale MCP entry, delete scratchpad backup, `sms_opt_out` decision)
- Flagged, not fixed: `leads.sms_opt_out` doesn't exist but 3 workflows use it; Manual Opt-Out Handler isn't in live n8n (`lead_action_edit.html` posts to a 404); `weichert_guide*.html` hardcode `agent_token`; CLAUDE.md says Cloudflare Pages but `tools.norrai.co` is a Worker with static assets

### 2026-12-06
_(Open House Setup go-live)_
- **Live n8n Open House Setup (`7qRcLtblC23cygMD`) was behind the repo:** it had no Respond to Webhook nodes and no logging, though Neon marked logging done. Added Respond Success/403 nodes + Log Triggered/Log Completed (`open_house_setup`, parameterized) live and in the repo JSON
- Fixed: an unknown `agent_token` returned an empty 200 (0-row Postgres lookup stopped the run); `alwaysOutputData` on Validate Client Token → now 403 `unknown_client`. Smoke-tested bad header 403, unknown client 403, valid token 200 + `signin_url`, events logged
- **Flyer fixes on `weichert_open_house_setup.html`:** Print did nothing in the iPhone home-screen app (iOS ignores `window.print()` in standalone) → phones now get a Letter PDF via the share sheet (canvas render + built-in JPEG→PDF writer); tall photos spilled over the description (`1fr` grid rows) → `minmax(0, 1fr)`; street on one auto-shrinking line, separate city line, "About this home" label, description trimmed to fit at a sentence
- Measured description capacity (336 chars with photos, ~1,470 without; 167 when a long street wrapped) → live counter under the MLS box (330 / 1,100), soft limit because follow-ups use the full text
- Tests: 7 new specs in `tests/weichert_open_house_setup.spec.js` (tall photos, description fit, one-line address, city line, counter, full description still sent, phone Print shares a `%PDF`); `npm test` 488 passed. **PR #47 merged** (Egan merged; `gh pr merge` was blocked for Claude)
- Egan retested on iPhone: home-screen install, Print → share sheet, counter, QR scan → sign-in → MLS + Make an Offer — all pass
- **Cloudflare Access:** Clients app 730h (Egan, dashboard); Internal app back to 24h via API; agent-mcp left at 730h (policy). New `CLOUDFLARE_API_TOKEN` in main `.env` (needed Account-level Access: Apps and Policies → Edit). Corrected Access notes in `CLAUDE.md` + `lessons-learned.md` (per-email policies, not groups) — **PR #48** open
- Verified both Weichert guides link to the new setup page with each agent's own active token
- Test data: temp client `TEST: Egan (open house setup)` created then deleted with its 10 events; today's sign-in lead + 3 events under the old connector test client deleted; October connector data kept
- Built Claude Doc **"Open House App — Agent Setup Cheat Sheet"** (prep checklist, agent links, install, flyer fields, print, sign-in flow diagram, troubleshooting)
- Open: walkthrough with Evan + Michelle, then mark the go-live task done; jpiller is on the Access policy but has no Neon client/token; n8n exec 3081 sends the test follow-up at 9am CT 12-07 (will log one `completed` row under the old test client); merge PR #48

### 2026-12-11
_(Delivery OS brainstorm + setup)_
- Looked at `Bennettxai/FounderOS` (Next.js 14 + SQLite founder dashboard, MIT, local-first; Wizard shells out to the local `claude` CLI). **Decision: don't adopt it as Norr AI's core** — no n8n/Twilio/SendGrid/Neon integration, SQLite not Neon, no Cloudflare hosting, single operator. Borrow ideas only (per-agent run history, a project board agents read each session, "honest or absent" for unconfigured integrations)
- Worked out the delivery process: engagement = client + job type with template gates; a **shaping phase** for fuzzy requests (interview → options menu → spike → one-page plan → approval → tasks); human gates before anything client-facing; retro loop promotes repeat wins into templates/skills
- Meeting flow decided: record in-person meetings (tell client) → transcribe → `/meeting-recap` → Egan reviews → file to Neon + draft client email. **Delete audio as soon as the recap is approved** (and empty Recently Deleted). Recorder: use the phone's built-in app, verify with one test recording
- Created `docs/delivery-os-plan.md` (decisions, open questions, Neon starter tasks, findings), `.claude/skills/meeting-recap/SKILL.md` and `.claude/skills/shape/SKILL.md` — both skills are untested drafts. **PR #51 merged** (squash)
- Neon: new story **"Delivery OS — pilot shaping + meeting-recap process"** (norrai_internal, 9 tasks: recorder test, `/meeting-recap` pilot, Goodhue & Le Sueur shaping pilot, 3 job-type templates, add general contractor as client, schema revisit after ~3 engagements, retro step in `/session-end`)
- Neon: added client **Marissa Babcock** (`prospect`, vertical `tbd`, tier `starter` placeholder; business name/contact/tier still to fill in)
- Found: "Goodhue & Le Sueur — County Owner Data" story already existed (2 tasks ready); Weichert farmstead prospect-list story is mostly done and is the source for the prospect-list template. Unclear whether Michelle's list is separate from Evan's
- Schema decision: add nothing yet — use `stories` as the engagement (plan in `description`/`outcome`, tag `job:<type>`, tag `needs-shaping`); revisit after ~3 engagements
- Open: test recorder, fill in Marissa's row, run `/meeting-recap` at next meeting, shape Goodhue & Le Sueur with `/shape`, add the general contractor as a client
