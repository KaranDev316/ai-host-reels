# Contributing

Thanks for looking. This repo is a **dry-run planner**: it plans AI-host
reel batches and estimates their cost. It does not generate video.

## Ground rules

- **Keep the planner free and offline.** `scripts/plan_batch.py` must
  make no network calls, need no API key, log in nowhere, and spend
  nothing. Generation happens later, manually, through a paid
  Higgsfield plan — see SETUP.md.
- **Keep the pricing disclosure honest.** Magi-2 generation is not
  free: API $0.08/sec and web 2.5 credits/sec, verified 2026-12-02
  (sources in README.md). If you update rates, cite the official
  Higgsfield page you checked and the date. Never describe generation
  as free, and never promise parallel rendering the plan does not offer.
- **No secrets or account identifiers.** Never commit API keys, tokens,
  a `.env` file, or a real Soul ID. The example config keeps
  `soul_id: null` on purpose.
- **Example content stays an example.** Configs and hooks in this repo
  are placeholders. Do not commit a real account's batch, tracking
  data, or generated media.

## Getting set up

```bash
python3 scripts/plan_batch.py --config configs/example-batch.json --check
python3 scripts/plan_batch.py --config configs/example-batch.json
```

The check must pass (8 reels, durations 4–30s, aspect 9:16, 1–2 actions
each, 1 camera move each) before and after your change. There is no
test suite; the planner's `--check` mode is the verification step.
Generated briefs under `out/` are examples — regenerate them with the
planner rather than editing them by hand.

## Good first issues

Issues labelled `good first issue` are small and scoped, for example a
new hook archetype with a worked example, or a cost-table update with a
cited source and date.

## Pull requests

One change per PR, with the `--check` output in the description. If
your change touches pricing or capability claims, link the official
source you verified them against.
