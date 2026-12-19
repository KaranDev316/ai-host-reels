#!/usr/bin/env python3
"""cost_estimate.py — per-clip and batch cost math for a planned batch.

Reads the same config JSON as scripts/plan_batch.py and prices every
clip from its own duration (per-hook `duration_seconds`, falling back
to `defaults.duration_seconds`), so mixed-length batches are priced
correctly instead of assuming every clip is the same length.

Like the planner, this script makes no network calls, needs no API
key, and spends nothing. It only does arithmetic on dated rate
assumptions (see below) — re-check current pricing before spending.

Usage:
  python3 scripts/cost_estimate.py --config configs/example-batch.json
  python3 scripts/cost_estimate.py --config configs/fitness-coach-15s.json \
      --batches-per-week 7 --rerun-buffer 0.25
  python3 scripts/cost_estimate.py --config configs/example-batch.json --duration 15
"""

import argparse
import json
import sys
from pathlib import Path

# --- Dated rate assumptions -------------------------------------------------
# Higgsfield / Sand.ai Magi-2 rates, first verified 2026-12-02 and
# re-checked 2026-12-19 against Higgsfield's published Magi-2 pricing
# (API $0.08/sec; web app 2.5 credits/sec; Plus plan $59 for 1,200
# credits). Prices and plan allowances change — treat these as
# assumptions to re-verify, not as a quote.
API_RATE_USD_PER_SEC = 0.08
WEB_CREDITS_PER_SEC = 2.5
PLUS_CREDIT_USD = 59.0 / 1200
RATES_CHECKED = "2026-12-19"
MIN_DURATION_S = 4
MAX_DURATION_S = 30


def clip_cost(seconds: float) -> dict:
    """Cost of one clip of `seconds` seconds on each billing track."""
    web_credits = seconds * WEB_CREDITS_PER_SEC
    return {
        "seconds": seconds,
        "api_usd": seconds * API_RATE_USD_PER_SEC,
        "web_credits": web_credits,
        "web_usd_plus_plan": web_credits * PLUS_CREDIT_USD,
    }


def config_durations(config: dict, duration_override: int | None = None) -> list[tuple[int, float]]:
    """(reel number, seconds) for every hook in a batch config."""
    defaults = config.get("defaults", {})
    durations = []
    for hook in config["hooks"]:
        seconds = (
            duration_override
            or hook.get("duration_seconds")
            or defaults.get("duration_seconds", 10)
        )
        durations.append((hook["reel"], seconds))
    return durations


def estimate(config: dict, duration_override: int | None = None,
             batches_per_week: float = 1.0, rerun_buffer: float = 0.0) -> dict:
    """Full estimate: per-clip rows, batch total, buffered and weekly totals.

    `rerun_buffer` is a fraction (0.25 = budget 25% extra) for clips
    that need a re-generation; a re-run is billed again, so planning
    without a buffer understates the real bill.
    """
    rows = []
    for reel, seconds in config_durations(config, duration_override):
        if not MIN_DURATION_S <= seconds <= MAX_DURATION_S:
            raise ValueError(
                f"Reel {reel}: duration {seconds}s outside Magi-2 range "
                f"{MIN_DURATION_S}-{MAX_DURATION_S}s."
            )
        rows.append({"reel": reel, **clip_cost(seconds)})

    def totals(scale: float) -> dict:
        return {
            "seconds": sum(r["seconds"] for r in rows) * scale,
            "api_usd": sum(r["api_usd"] for r in rows) * scale,
            "web_credits": sum(r["web_credits"] for r in rows) * scale,
            "web_usd_plus_plan": sum(r["web_usd_plus_plan"] for r in rows) * scale,
        }

    return {
        "clips": rows,
        "batch": totals(1.0),
        "batch_with_rerun_buffer": totals(1.0 + rerun_buffer),
        "weekly_with_rerun_buffer": totals((1.0 + rerun_buffer) * batches_per_week),
        "batches_per_week": batches_per_week,
        "rerun_buffer": rerun_buffer,
    }


def _fmt(t: dict) -> str:
    return (f"{t['seconds']:.0f}s | API ${t['api_usd']:.2f} | "
            f"web {t['web_credits']:.1f} credits "
            f"(~${t['web_usd_plus_plan']:.2f} on Plus)")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Per-clip and batch cost estimate for a planned batch (dry run).")
    parser.add_argument("--config", required=True, help="Path to batch config JSON.")
    parser.add_argument("--duration", type=int, default=None,
                        help="Override every clip's duration in seconds (4-30).")
    parser.add_argument("--batches-per-week", type=float, default=1.0,
                        help="Batches generated per week (default: 1).")
    parser.add_argument("--rerun-buffer", type=float, default=0.0,
                        help="Extra fraction to budget for re-runs, e.g. 0.25 (default: 0).")
    args = parser.parse_args()

    if args.duration is not None and not MIN_DURATION_S <= args.duration <= MAX_DURATION_S:
        print(f"ERROR: --duration must be {MIN_DURATION_S}-{MAX_DURATION_S}s "
              f"(Magi-2 range).", file=sys.stderr)
        return 2
    if args.batches_per_week <= 0 or args.rerun_buffer < 0:
        print("ERROR: --batches-per-week must be > 0 and --rerun-buffer >= 0.",
              file=sys.stderr)
        return 2

    config = json.loads(Path(args.config).read_text())
    try:
        result = estimate(config, args.duration,
                          args.batches_per_week, args.rerun_buffer)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    print(f"Cost estimate — {config.get('batch_name', 'batch')} "
          f"({config.get('niche', 'no niche set')})")
    print(f"Rates checked {RATES_CHECKED}: API ${API_RATE_USD_PER_SEC:.2f}/sec; "
          f"web {WEB_CREDITS_PER_SEC} credits/sec; "
          f"Plus $59 / 1,200 credits (~${PLUS_CREDIT_USD:.5f}/credit).")
    print("Dry run — nothing generated, nothing spent.")
    print()
    print("Per clip:")
    for row in result["clips"]:
        print(f"  Reel {row['reel']}: {_fmt(row)}")
    print()
    print(f"Batch ({len(result['clips'])} clips): {_fmt(result['batch'])}")
    if args.rerun_buffer:
        print(f"Batch + {args.rerun_buffer:.0%} re-run buffer: "
              f"{_fmt(result['batch_with_rerun_buffer'])}")
    if args.batches_per_week != 1.0 or args.rerun_buffer:
        print(f"Weekly ({args.batches_per_week:g} batch(es)/week, "
              f"buffer included): {_fmt(result['weekly_with_rerun_buffer'])}")
    print()
    print("Re-check Higgsfield's pricing page before spending — "
          "rates and plan allowances change.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
