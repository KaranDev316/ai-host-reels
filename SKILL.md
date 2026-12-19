---
name: ai-host-reels
description: Plan and run an 8-reel AI-host test batch with Higgsfield Magi-2 — one host (Soul character), 8 distinct hooks, cost shown before any generation, results logged so the winning hook can be doubled down on. Use when the user wants AI-host Instagram Reels, a hook test, or a Magi-2 batch in Claude.
---

# AI Host Reels

Generate a batch of AI-host Instagram Reels with Higgsfield Magi-2, test 8
different hooks, and double down on the winner. This skill plans and
prompts — it never posts to Instagram and never generates without showing
the cost first.

## When to use

- The user wants an AI-host (recurring-face) reel or a set of them.
- The user wants to test which hook works for a niche.
- The user says "generate 8 reels in parallel" or "AI host reels", or
  pastes a batch prompt such as "Generate 8 AI-host Reels in parallel,
  each with a different hook, use higgsfield".

## When NOT to use

- The user wants to post or schedule to Instagram automatically — that is
  a separate, manual step. This skill does not post.
- The user has no Higgsfield account or paid plan — stop and tell them
  that is the blocker (see "Prerequisites").

## Prerequisites (check first, before any generation)

1. Higgsfield connected to Claude (MCP) or Claude Code (CLI). See SETUP.md.
2. An active paid Higgsfield subscription. **Magi-2 is NOT free.**
   The free plan has 0 credits and cannot generate.
3. A Soul character created for the host, with its Soul ID. Same Soul ID
   for every reel in a batch so the host looks identical.
4. A niche picked. One niche per batch — do not mix niches in one test.

If any of these is missing, say so plainly and stop. Do not generate.

## Hard rules (never break these)

1. **Cost first, always.** Before any generation, show the batch cost
   (API $ and web credits) and get the user's explicit confirmation.
   Ask Claude: "What is my Higgsfield credit balance?" and show it too.
2. **Never claim free.** Magi-2 costs $0.08/sec via API, 2.5 credits/sec
   in the web app. If the user says "it's free", correct them with the
   verified rates.
3. **"8 in parallel" means queued, not simultaneous.** Higgsfield runs
   ONE credit-based Magi-2 job at a time by default (higher concurrency
   only on Enterprise). Claude orchestrates the 8 jobs in sequence — say
   that, don't promise 8 concurrent renders.
4. **Never post to Instagram automatically.** Generating the video is the
   end of this skill. Posting, captions, hashtags, and scheduling are
   manual steps the user does in the Instagram app.
5. **One scene, 1–2 actions, 1 camera move per clip.** That is the
   Magi-2 prompting guidance — a single clear action renders best.
6. **9:16, 1080p, sound on, 4–30s.** 10s is the default test length:
   cheapest way to learn which hook wins.

## Cost reference (verified 2026-12-02, Higgsfield official)

| Per clip | API ($0.08/sec) | Web app (2.5 credits/sec) | Web $ on Plus ($59/1,200 cr) |
|---|---|---|---|
| 10s | $0.80 | 25 credits | ~$1.23 |
| 15s | $1.20 | 37.5 credits | ~$1.84 |
| 30s | $2.40 | 75 credits | ~$3.69 |

Batch of 8:

| Batch | API | Web credits | Web $ on Plus |
|---|---|---|---|
| 8 × 10s | $6.40 | 200 | ~$9.83 |
| 8 × 15s | $9.60 | 300 | ~$14.75 |
| 8 × 30s | $19.20 | 600 | ~$29.50 |

## Workflow

### 1. Pick the niche and the host

- One niche per batch. Ask the user to confirm it.
- One host per account. Use the host's Soul ID for every reel in the
  batch. If the user has several Instagram accounts, each account gets
  its own host (own Soul character) — do not reuse one host across
  accounts, or the accounts look like the same person.

### 2. Write 8 distinct hooks

Use the 8 archetypes in `prompts/8-hooks.md` — one reel per archetype,
same niche, same host, same length, so the only variable is the hook:

1. Contrarian claim
2. Number / result
3. Mistake
4. Question
5. Story
6. Demo
7. Myth-bust
8. Prediction

For each reel fill in: hook line, host line, visual, 1–2 actions,
1 camera move, CTA. Keep the hook line to the first 1–2 seconds.

### 3. Cost estimate + confirm before spending

- Run the planner (`scripts/plan_batch.py --config <batch>.json`) or
  compute from the table above.
- Ask Claude for the Higgsfield credit balance.
- Show: cost per reel, batch total (API $ and web credits), remaining
  balance after the batch.
- **Do not generate until the user confirms.** No confirmation, no spend.

### 4. Queue the 8 Magi-2 generations

- Format: 9:16, 1080p, sound on, duration 4–30s (10s default).
- Prompt skeleton per reel:

  > Use Soul character [SOUL ID]. Vertical 9:16 video, 1080p, sound on.
  > [Host description]. Scene: [visual]. Host says: "[host line]"
  > Actions (in order): [action 1]; [action 2].
  > Camera: [camera move]. On-screen hook text: "[hook line]"

- Submit the 8 jobs in order (reel 1 → 8). They run one at a time on
  Higgsfield's side — that is normal, not a failure. Wait for each
  result; if one fails, note it and continue with the rest, do not
  silently re-run it (a re-run costs again).
- Save every finished clip with its reel number and hook archetype in
  the filename, e.g. `reel-03-mistake.mp4`.

### 5. Log results

- After the user posts each reel manually, log it in `tracking.csv`:
  `reel, hook, views, likes, comments, saves, follows, posted_date`.
- No auto-posting, no auto-tracking. Manual logging only.

### 6. Score hooks, double down on the winner

- Wait 48–72 hours after posting, then score each reel on **saves +
  follows per 1,000 views** first (intent), views second (reach),
  likes last (weakest signal).
- Next batch: 4 variations of the winning archetype + 4 new hooks.
  Same niche, same host, same length — keep the test clean.

## Example batch

`configs/example-batch.json` uses the example niche
"AI tools for small business owners" with host Ava. It is an example,
not the user's chosen niche — swap the niche and host before a real run.

```bash
python3 scripts/plan_batch.py --config configs/example-batch.json --check
python3 scripts/plan_batch.py --config configs/example-batch.json
```

## Files in this project

- `README.md` — pricing and platform constraints, setup, costs, next steps
- `SETUP.md` — MCP/CLI connect, Soul host creation, tracking
- `SKILL.md` — this file (drop into Claude as a skill)
- `prompts/8-hooks.md` — the 8 hook archetypes + worked examples
- `configs/example-batch.json` — example batch config
- `scripts/plan_batch.py` — dry-run planner (no network, no spend)
