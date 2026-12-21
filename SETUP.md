# Setup: AI Host Reels (Higgsfield Magi-2 + Claude)

Paper/dry-run only in this repo. Nothing here logs in, signs up, or
generates. The steps below are manual setup steps; a Higgsfield
account with a paid plan is required before any generation.

## 0. What you need

- A Claude account (claude.ai / Claude Desktop, or Claude Code).
- A Higgsfield account with an **active paid subscription**.
  The free plan has 0 credits and cannot generate Magi-2.
- No API key is needed for the MCP route, it uses sign-in / OAuth.

## 1. Connect Higgsfield to Claude (MCP route: web / Desktop)

1. Open claude.ai or Claude Desktop → **Settings → Connectors**.
2. Click **Add custom connector**.
3. Name it `Higgsfield`, paste the MCP server URL:
   `https://mcp.higgsfield.ai/mcp`
4. Click **Connect**. A Higgsfield authorisation window opens.
5. Sign in to your Higgsfield account and authorise. (If you're already
   signed in on higgsfield.ai, this step is automatic.)
6. In a chat, open the **+** menu → **Connectors** and make sure
   Higgsfield is on.

Test it, ask Claude:

> What is my Higgsfield credit balance?

Claude should answer with your balance. If it can't, the connector
isn't on in that chat, or the Higgsfield sign-in didn't complete.

Notes:
- Every generation through a connected agent deducts credits, whatever
  your plan. "Unlimited" / free generations apply only to manual use
  on higgsfield.ai, not through MCP.
- All generations land in your Assets at higgsfield.ai, tagged with the
  MCP source.

## 2. Alternative: Claude Code (CLI route)

If you use Claude Code, there is no Connectors menu, use the CLI:

```bash
npm i -g @higgsfield/cli
higgsfield auth login
npx skills add higgsfield-ai/skills
```

Then run `/mcp` in Claude Code to confirm Higgsfield is listed.
(You can also add the MCP server directly with
`claude mcp add --transport http higgsfield https://mcp.higgsfield.ai/mcp`,
but treat that as a fallback; Higgsfield documents the CLI route.)

## 3. Create the Soul host character (one per account)

Soul characters are Higgsfield's recurring-face / AI-host feature, the
same face across every reel, which is what makes an "AI host" work.

1. In Higgsfield, create a Soul character for your host: upload
   reference photos of the host (front-facing, good light, varied
   expressions, the more consistent the references, the more consistent
   the face).
2. Give it a name (e.g. "Ava") and note down its **Soul ID**.
3. Use that Soul ID in every prompt in the batch, that is what keeps
   the host looking like the same person from reel to reel.
4. **One host per Instagram account.** If you run 8 accounts, create
   8 Soul characters, do not reuse one host across accounts.

Put the Soul ID in your batch config (`configs/<batch>.json`,
field `host.soul_id`) and re-run the planner so the prompts include it.

## 4. Run the skill

1. Copy `SKILL.md` into Claude as a skill (or paste it into the chat
   as the working instructions).
2. Copy `prompts/8-hooks.md` and your batch config into the chat, or
   point Claude at this project folder.
3. Use a batch prompt like this (once the skill + connector are
   in place):

   > Generate 8 AI-host Reels in parallel, each with a different hook, use higgsfield

   **What that prompt actually does:** Claude writes 8 briefs (one per
   hook archetype), shows the cost, waits for your confirmation, then
   queues the 8 Magi-2 jobs. They run **one at a time** on Higgsfield's
   side, "in parallel" here means Claude orchestrating the batch,
   not 8 simultaneous renders.

## 5. Generate (cost first)

1. Claude shows the batch cost (see README.md cost table) and your
   credit balance.
2. Confirm explicitly. No confirmation = no generation.
3. Clips arrive in the chat and in your Higgsfield Assets. Save each
   as `reel-0N-<archetype>.mp4` so you can match it to its hook later.
4. If a job fails, note it, do not silently re-run it (a re-run costs
   again).

## 6. Post manually (no auto-posting)

Instagram auto-posting is **not** part of this build. Post each reel
yourself in the Instagram app (or your usual scheduler), one per day
per account, and add the caption + hashtags there.

## 7. Track which hook won

Copy [tracking-template.csv](tracking-template.csv) to `tracking.csv` or
import it into a spreadsheet. Keep the template empty: only your local
`tracking.csv` is ignored by Git. Use one row per reel:

- `reel`: the reel number from the batch brief.
- `hook`: the opening hook's name, such as `mistake`.
- `views`, `likes`, `comments`, `saves`: the counts for that reel.
- `follows`: new followers attributed to the reel, not the account total.
- `posted_date`: the date it went live, in `YYYY-MM-DD` format.

Example with the template header:

```csv
reel,hook,views,likes,comments,saves,follows,posted_date
3,mistake,12400,860,41,312,58,2026-12-05
```

Rules:
- Log manually after posting, nothing here reads Instagram for you.
- Wait **48-72 hours** after posting before scoring (early numbers lie).
- Calculate `1,000 × (saves + follows) / views`. The example scores
  `1,000 × (312 + 58) / 12,400 ≈ 29.84`. Leave reels with zero views
  unscored until they have views.
- Rank by score, highest first. Break ties by more views, then more likes.
  Comments are for context, not part of the score. Next batch: 4
  variations of the winner + 4 new hooks. Same niche, same host,
  same length.

## Troubleshooting

| Problem | Likely cause / fix |
|---|---|
| Claude says it can't see Higgsfield | Connector not turned on for the conversation (Connectors → Higgsfield on) |
| "No credits" / generation refused | Free plan (0 credits) or balance spent, check balance, upgrade plan |
| Host face changes between reels | Soul ID missing from the prompt, or different Soul per reel, use one Soul ID for the whole batch |
| Jobs seem to run one at a time | Normal. Credit-based Magi-2 runs one job at a time by default; higher concurrency is Enterprise only |
| Trial / discount offers | Promotional terms vary, see README.md. Check your own Higgsfield account for what you're actually offered |
