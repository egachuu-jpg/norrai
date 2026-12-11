---
name: meeting-recap
description: Turn a client meeting transcript or rough notes into a structured recap (decisions, requests, ideas, commitments, open questions), then, after review, file it to Neon and draft the client recap email. Use after any client meeting.
disable-model-invocation: true
---

# Meeting Recap

Input: a transcript or rough notes, plus the client name. Ask for either if missing.

## Steps

1. **Read the transcript.** Note it may contain transcription errors in names, numbers and dates; flag anything uncertain instead of guessing.

2. **Produce the recap** in exactly this structure:
   - **Decisions made**: settled in the meeting.
   - **Feature requests**: each with the client's own words quoted. Keep requests separate from commitments.
   - **Ideas**: interesting, not committed to.
   - **Open questions**: things not answered in the room.
   - **Commitments (Norr AI)**: what Egan promised, with any dates mentioned.
   - **Client-side actions**: what the client owes (access, data, decisions).
   - **Risks / red flags**: scope creep, unclear ownership, vague success criteria.

3. **Stop and show Egan the recap.** Do not file or send anything until he corrects and approves it.

4. **After approval, file it** (Neon MCP; one statement per `run_sql` call):
   - Insert a row in `norrai_meetings` (look up `client_id` in `clients` first; set `meeting_type`, `outcome`, put the approved recap in `notes`).
   - Create a task per commitment and per client-side action, and a story or task per feature request. A request that is vague or technically unclear starts as `backlog` with "needs shaping" in the title.
   - Append ideas to `docs/ideas.md` under the client's name.
   - Confirm the `tasks`/`stories` column names and CHECK constraints before inserting.

5. **Draft the client recap email** as a Gmail draft (never send): what we heard, what Norr AI committed to, what we need from them. Plain language, no mention of n8n, Claude or "automation" (see Sales Principles in CLAUDE.md).

6. **Remind Egan to delete the audio** (and empty the phone's Recently Deleted folder) now that the recap is approved. Do not keep the raw transcript beyond the approved recap unless he says otherwise.

7. **Report** what was filed and what is waiting on Egan.

## Notes
- Transcripts contain client business details. Do not paste them into shared places, and don't quote them in commit messages.
- If unsure whether something was a commitment or a wish, list it as an open question.
