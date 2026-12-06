-- db/migrations/011_seed_open_house_setup_followup_task.sql
-- Mission Control: one task for the remaining Open House Setup (flyer + home-screen app) work.
-- Attaches to the existing story "Weichert Realty - Open House Enhancements" if it exists;
-- otherwise it is created. Idempotent (skips if a task with this title already exists).
-- Apply with: psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f db/migrations/011_seed_open_house_setup_followup_task.sql

DO $$
DECLARE
  evan uuid := (SELECT id FROM clients WHERE id = 'ded234e3-1c78-45c3-8924-6036e1fcaf60');
  sid  uuid := (SELECT id FROM stories WHERE title = 'Weichert Realty - Open House Enhancements' ORDER BY created_at LIMIT 1);
BEGIN
  IF sid IS NULL THEN
    INSERT INTO stories (title, description, outcome, priority, client_id, tags)
    VALUES ('Weichert Realty - Open House Enhancements',
            'Open house setup improvements for Evan Knutson and Michelle Jasinski (Weichert).',
            'Open house flyer + home-screen app live and in use by both agents',
            'medium', evan, ARRAY['weichert','open-house'])
    RETURNING id INTO sid;
  END IF;

  IF NOT EXISTS (SELECT 1 FROM tasks WHERE title = 'Open House Setup: go live (n8n re-import, iPhone test, Access session)') THEN
    INSERT INTO tasks (story_id, title, description, context, output, category, priority, status, seq, client_id, tags)
    VALUES (
      sid,
      'Open House Setup: go live (n8n re-import, iPhone test, Access session)',
      $desc$The flyer + home-screen app is merged to main (PR #42) but is not live end to end. Checklist:
1. Re-import n8n/workflows/Real Estate Open House Setup.json into n8n and activate it (adds Respond to Webhook: returns signin_url; 403 on bad token / unknown client).
2. Smoke test the live webhook: valid agent_token -> 200 with signin_url and the QR email arrives; bad token -> 403 (page shows an error, no silent success).
3. Real-iPhone test: open tools.norrai.co/clients/weichert_open_house_setup.html?agent_token=<token> in Safari, Add to Home Screen, launch from the icon, confirm the token survives (submit works), photos upload, flyer prints / saves to PDF at Letter size, and the QR scans to open_house.html.
4. Lengthen the Cloudflare Access session for /clients/* (or a dedicated Access app for this page) so Evan is not asked to log in weekly; confirm the installed app does not lose its login.
5. Print a real flyer on Evan's printer with his headshot and 3-4 real photos; check the description trim and margins.
6. Add the standard workflow_events logging (Lookup Client, Log Triggered, Log Completed) to the Open House Setup workflow, per CLAUDE.md; it has none today.
7. Walk Evan through it (and Michelle) and confirm both Weichert guides link to the new page.$desc$,
      'Known risks: iOS home-screen apps can start with empty localStorage, so the runtime manifest puts ?agent_token in start_url (unverified on a real phone); until the workflow is re-imported the page falls back to the old "QR emailed" message with no flyer. Both Weichert guides now link to weichert_open_house_setup.html, which also turns on the "make an offer" option on the sign-in page. Lessons: docs/lessons-learned.md (responseNode needs a Respond on every branch; PWA manifest as a Blob).',
      'Evan uses the home-screen icon to create a flyer on his phone; workflow live and logged; Access session length decided and set',
      'ops', 'high', 'ready', 1, evan, ARRAY['weichert','open-house','go-live']);
  END IF;
END $$;
