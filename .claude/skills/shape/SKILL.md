---
name: shape
description: Turn a fuzzy client request into an approved one-page plan and build tasks. Interview, options menu, small spike, plan, then tasks. Use when a request can't yet be fully described or the technical approach is unclear.
disable-model-invocation: true
---

# Shape

Input: a one-line goal and the client (or an existing story title). Ask for either if missing. No build tasks exist until the plan is approved.

## Steps

1. **Gather context first** (Neon MCP, project `gentle-hill-54285247`, one statement per `run_sql` call):
   - Find the story and its tasks (`stories`, `tasks`) and the client (`clients`). If no story exists, propose creating one and wait for a yes.
   - Look for related finished stories and existing scripts or workflows in the repo that could be reused. Say what you found.

2. **Interview Egan.** Ask only the questions that would change the approach, a few at a time. Typical ones: who or what is the target, what fields or outputs, how will the client use it, what does good look like (volume, freshness, accuracy), any constraints (budget, compliance, client's tools). Stop when more answers wouldn't change the approach.

3. **Research and present an options menu.** For each option: what it is, cost, legal/terms-of-use/compliance notes, expected quality, rough effort, and what could go wrong. Give a recommendation and why. Anything touching personal contact data needs a compliance check (calling, texting, mailing, scraping terms) stated explicitly.

4. **Spike before committing.** Propose a small test of the favored option (for example pull 20 records, or run one workflow on sample data). Run it if it can be done safely, and show Egan the result. Do not touch real client data or send anything real.

5. **Write the one-page plan:** approach, inputs and outputs, volume, how it will be validated, checkpoints needing human review, risks, definition of done, and a rough task list.

6. **Stop and get Egan's approval.** Only after approval:
   - Save the plan in `stories.description` and the definition of done in `stories.outcome`.
   - Add tags: `job:<type>` (for example `job:prospect-list`) and remove `needs-shaping` if present.
   - Create tasks from the plan (`tasks.category` must be research|analysis|dev|testing|ops; `status` backlog|ready|in_progress|agent_working|review|done). Put a human-review task before anything client-facing goes live.
   - Confirm column names and CHECK constraints if unsure; `stories.status` allows only active|paused|done|cancelled.

7. **Report** what was saved and what is waiting on Egan.

## Notes
- Don't invent facts about the client or their data. Mark assumptions as assumptions.
- If the spike shows the favored option is bad, say so and go back to the options menu instead of pushing on.
- After the engagement, the retro step should promote anything that worked twice into a job-type template or skill.
