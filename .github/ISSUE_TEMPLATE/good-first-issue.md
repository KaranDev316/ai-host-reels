---
name: Good first issue
about: A small, scoped first contribution
labels: good first issue
---

## What to do

<!-- One small change, with acceptance criteria. -->

## Reproduce / verify

<!-- The exact command to run and the output that shows it works.
     Remember: the planner stays offline with no API key and no
     spend, example configs keep `soul_id: null`, and any pricing
     claim needs an official source and the date it was checked. -->

```bash
python3 scripts/plan_batch.py --config configs/example-batch.json --check
python3 -m unittest discover -s tests -v
```
