# AI Host Reels — Magi-2 + Claude (from Instagram reel DgTQgFkSbLZ)

Build of the system in Daniel Mints' Instagram reel (Nov 28, 2026):
8 Instagram accounts, each with its own AI host, 1 reel a day each,
8 hooks tested in parallel, double down on the winner — generated
inside Claude via the Higgsfield MCP connector, using Sand.ai's Magi-2.

**Paper / dry-run only.** Nothing in this repo logs in, signs up,
spends money, or generates video. The planner (`scripts/plan_batch.py`)
makes no network calls and needs no API key.

## What the reel claims vs verified reality

| # | Reel claim | Verified reality | Source |
|---|---|---|---|
| 1 | Magi-2 is "completely free" | **False. Not free.** API $0.08/sec (10s = $0.80, 30s = $2.40). Web app 2.5 credits/sec (10s = 25 credits ≈ $1.23 on Plus $59/1,200 credits; 30s = 75 credits ≈ $3.69). Free plan has 0 credits and cannot generate. | [Higgsfield Magi-2 API reference](https://open.higgsfield.ai/models/sand/magi-2/text-to-video/api-reference), [Higgsfield: best ways to access Magi-2](https://higgsfield.ai/blog/best-ways-to-access-magi-2) |
| 2 | "Generate 8 videos simultaneously" | **False as stated.** Credit-based Magi-2 runs **one job at a time** by default; higher concurrency only on Enterprise. The web app runs 1–4 parallel depending on plan. What Claude does is **orchestrate/queue** the 8 jobs — they render sequentially. | [Higgsfield: best ways to access Magi-2](https://higgsfield.ai/blog/best-ways-to-access-magi-2) |
| 3 | Magi-2, 8 hosts, 1 reel/day each, test hooks, double down on winner | **True as a workflow.** Magi-2 launched Nov 24, 2026 on Higgsfield: 4–30s, 1080p, 25fps, 6 aspect ratios incl. 9:16, video + sound together, up to 10 images / 5 videos / 5 audio refs, or start + optional end frame. Soul characters are Higgsfield's recurring-face feature — one Soul ID per host keeps the face consistent. | [Higgsfield Magi-2 launch blog, Nov 25, 2026](https://higgsfield.ai/blog/best-ways-to-access-magi-2) |
| 4 | "3-day trial / 75% off" | **Unverified — creator's spoken claim only.** Personalised offer, no discount code or trial link in the reel, not confirmed on Higgsfield's pricing pages. Do not budget on it. (Higgsfield's own MCP guide does mention a 3-day trial offer for *eligible new users* in Claude — eligibility and terms are unconfirmed for any given account, so check your own account.) | [Higgsfield MCP guide](https://higgsfield.ai/blog/Generate-AI-Videos-From-Claude-with-Higgsfield-MCP) |
| 5 | Connect Higgsfield MCP to Claude, attach SKILL.md, prompt "Generate 8 AI-host Reels in parallel…" | **True.** MCP URL `https://mcp.higgsfield.ai/mcp`, Claude web/Desktop: Settings → Connectors → Add custom connector → sign in/authorise. No API key. Requires an active paid subscription; every generation deducts credits. Claude Code alternative: `npm i -g @higgsfield/cli; higgsfield auth login; npx skills add higgsfield-ai/skills`. Test: ask Claude "What is my Higgsfield credit balance?" | [Higgsfield help center — connect to an AI agent](https://higgsfield.ai/creator-hub/help-center/integrations/how-do-i-connect-higgsfield-to-ai-agent), [Higgsfield MCP guide](https://higgsfield.ai/blog/Generate-AI-Videos-From-Claude-with-Higgsfield-MCP) |
| 6 | Comment "HOST" for the setup pack | **Just the creator's DM trigger.** It is not a product, a code, or a requirement. This repo is the setup pack, built from the official docs instead. | — |

## Cost table — batch of 8 reels

Rates verified 2026-12-02 (Higgsfield official). Web $ uses the Plus plan
($59/mo, 1,200 credits → ~$0.04917/credit).

| Batch | API ($0.08/sec) | Web credits (2.5/sec) | Web $ on Plus |
|---|---|---|---|
| 8 × 10s | **$6.40** | **200** | ~$9.83 |
| 8 × 15s | **$9.60** | **300** | ~$14.75 |
| 8 × 30s | **$19.20** | **600** | ~$29.50 |

Per clip: 10s = $0.80 API / 25 credits; 15s = $1.20 / 37.5 credits;
30s = $2.40 / 75 credits. The web app costs ~54% more than the API
on the Plus plan. A re-run of a failed clip costs again — budget for it.

For the reel's full pitch (8 accounts × 1 reel/day), that is 8 reels a
day, every day: at 10s each, **$6.40/day API ($44.80/week) or 200
credits/day (1,400/week — more than the whole Plus monthly allowance
of 1,200)**. The "free" framing hides a real recurring bill.

## Setup (summary — full steps in SETUP.md)

1. **Higgsfield account + paid plan** — the only blocker. Free plan
   cannot generate.
2. Connect MCP in Claude: Settings → Connectors → Add custom
   connector → name `Higgsfield`, URL `https://mcp.higgsfield.ai/mcp`
   → sign in / authorise. Test: "What is my Higgsfield credit balance?"
3. Create a Soul host character per account, note the Soul ID.
4. Drop `SKILL.md` into Claude, pick a niche, fill in
   `configs/<batch>.json`, run the planner, confirm the cost, then
   generate with the reel's prompt:
   > Generate 8 AI-host Reels in parallel, each with a different hook, use higgsfield
5. Post manually in Instagram — auto-posting is NOT part of this build.
   Log results in `tracking.csv` and score after 48–72 hours
   (saves + follows per 1,000 views first).

## Files

| File | What it is |
|---|---|
| `README.md` | This file — claims vs reality, costs, next steps |
| `SETUP.md` | Step-by-step: MCP connect, CLI alternative, Soul host, tracking |
| `SKILL.md` | Claude skill (drop into Claude) replicating the reel's workflow |
| `prompts/8-hooks.md` | 8 hook archetypes + fill-in template + worked examples |
| `configs/example-batch.json` | Example batch config (example niche only) |
| `scripts/plan_batch.py` | Dry-run planner: briefs + cost estimate, no network, no spend |
| `out/batch-briefs.json`, `out/batch-briefs.md` | Planner output for the example batch (10s) |
| `out/15s/`, `out/30s/` | Planner output at 15s and 30s |

## Quick start (dry run, $0)

```bash
cd ai-host-reels
python3 scripts/plan_batch.py --config configs/example-batch.json --check
python3 scripts/plan_batch.py --config configs/example-batch.json
```

## Your next steps (account actions only — nothing here can do these)

1. **Higgsfield sign-in + paid plan** — create the account and pick a
   plan (or check whether your account is offered the 3-day trial).
   No generation can run without this.
2. **Pick the niche** — the example batch uses "AI tools for small
   business owners" as a placeholder. Swap in your real niche.
3. **Soul host photos** — reference photos for the host character
   (front-facing, good light); create the Soul character and note the
   Soul ID. One host per Instagram account.
4. Connect the MCP in Claude (SETUP.md step 1), paste the skill, run
   the planner, confirm the cost, generate.

## Sources

- Reel: https://www.instagram.com/reel/DgTQgFkSbLZ/ (Daniel Mints, Nov 28, 2026)
- Higgsfield Magi-2 launch / access guide (Nov 25, 2026): https://higgsfield.ai/blog/best-ways-to-access-magi-2
- Higgsfield Magi-2 API reference ($0.08/sec): https://open.higgsfield.ai/models/sand/magi-2/text-to-video/api-reference
- Higgsfield MCP connect guide: https://higgsfield.ai/blog/Generate-AI-Videos-From-Claude-with-Higgsfield-MCP
- Higgsfield help center — connect to an AI agent: https://higgsfield.ai/creator-hub/help-center/integrations/how-do-i-connect-higgsfield-to-ai-agent

*Prices checked 2026-12-02. Re-check Higgsfield's pricing page before
spending — rates and plan allowances change.*
