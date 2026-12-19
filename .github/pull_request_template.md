## What this changes

<!-- One change per PR. What and why, in a sentence or two. -->

## Verification

<!-- Paste the output of the checks you ran. At minimum: -->

```bash
python3 scripts/plan_batch.py --config configs/example-batch.json --check
python3 -m unittest discover -s tests -v
```

## Checklist

- [ ] The planner and cost calculator stay offline: no network calls,
      no API key, no login, no spend.
- [ ] No secrets or real account identifiers (API keys, tokens, real
      Soul IDs) are included.
- [ ] Example configs use placeholder niches/hosts only
      (`soul_id: null`).
- [ ] Any pricing or capability claim cites the official source
      checked and the date, and never describes generation as free.
- [ ] Generated briefs under `out/` were regenerated with the
      planner, not edited by hand (if touched at all).
