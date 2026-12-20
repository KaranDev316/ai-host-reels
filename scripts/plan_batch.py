#!/usr/bin/env python3
"""plan_batch.py, paper / dry-run planner for AI-host Reels batches (Magi-2 via Higgsfield).

What it does:
  * Reads a batch config JSON (niche + host + 8 hook briefs).
  * Generates the 8 reel briefs with Magi-2 prompt skeletons.
  * Prints a cost estimate (API $ and web credits) for the batch.
  * Writes out/batch-briefs.json and out/batch-briefs.md.

What it NEVER does:
  * No network calls, no API keys, no Higgsfield login, no generation.
  * Dry-run is the default (and only) mode, this script plans, it does not spend.

Usage:
  python3 scripts/plan_batch.py --config configs/example-batch.json
  python3 scripts/plan_batch.py --config configs/example-batch.json --duration 15
  python3 scripts/plan_batch.py --config configs/example-batch.json --check
  python3 scripts/plan_batch.py --config configs/example-batch.json --out out/my-batch
"""

import argparse
import json
import sys
from pathlib import Path

# --- Verified Magi-2 rates (Higgsfield, checked 2026-12-02) -----------------
API_RATE_USD_PER_SEC = 0.08          # Higgsfield / Sand.ai API, 1080p, sound included
WEB_CREDITS_PER_SEC = 2.5            # Higgsfield web app
PLUS_CREDIT_USD = 59.0 / 1200        # Plus plan: $59/mo for 1,200 credits
MIN_DURATION_S = 4
MAX_DURATION_S = 30
REQUIRED_ASPECT = "9:16"
# Speech-rate assumption for the host-line warning: 150 words per
# minute is a normal speaking pace, so 2.5 words per second. A line
# above that pace is flagged as a warning, not an error, because a
# fast delivery can be a deliberate choice.
MAX_WORDS_PER_SECOND = 2.5

HOOK_ARCHETYPES = [
    "contrarian claim",
    "number / result",
    "mistake",
    "question",
    "story",
    "demo",
    "myth-bust",
    "prediction",
]


def cost_estimate(n_reels: int, seconds: int) -> dict:
    """Cost for a batch of n_reels clips, each `seconds` long."""
    total_seconds = n_reels * seconds
    web_credits = total_seconds * WEB_CREDITS_PER_SEC
    return {
        "reels": n_reels,
        "seconds_per_reel": seconds,
        "total_seconds": total_seconds,
        "api_usd": round(total_seconds * API_RATE_USD_PER_SEC, 2),
        "web_credits": web_credits,
        "web_usd_plus_plan": round(web_credits * PLUS_CREDIT_USD, 2),
    }


def build_magi2_prompt(host: dict, hook: dict, defaults: dict) -> str:
    """Magi-2 prompt skeleton. One host, one scene, 1-2 actions, 1 camera move.

    Higgsfield prompting guidance: keep it to one scene, one or two actions
    and one camera move per clip, Magi-2 handles a single clear action best.
    """
    host_desc = host.get("description", "AI host")
    soul = host.get("soul_id")
    soul_line = f"Use Soul character {soul}. " if soul else ""
    actions = "; ".join(hook["actions"])
    return (
        f"{soul_line}Vertical 9:16 video, 1080p, sound on. {host_desc}. "
        f"Scene: {hook['visual']}. "
        f"Host says: \"{hook['host_line']}\" "
        f"Actions (in order): {actions}. "
        f"Camera: {hook.get('camera_move', defaults.get('camera_move', 'slow push-in'))}. "
        f"On-screen hook text: \"{hook['hook_line']}\""
    )


def build_briefs(config: dict, duration_override: int | None) -> list[dict]:
    host = config["host"]
    defaults = config.get("defaults", {})
    briefs = []
    for hook in config["hooks"]:
        seconds = duration_override or hook.get("duration_seconds") or defaults.get("duration_seconds", 10)
        briefs.append({
            "reel": hook["reel"],
            "archetype": hook["archetype"],
            "hook_line": hook["hook_line"],
            "host_line": hook["host_line"],
            "visual": hook["visual"],
            "actions": hook["actions"],
            "camera_move": hook.get("camera_move", defaults.get("camera_move")),
            "cta": hook["cta"],
            "duration_seconds": seconds,
            "aspect_ratio": hook.get("aspect_ratio", defaults.get("aspect_ratio", REQUIRED_ASPECT)),
            "model": defaults.get("model", "Magi-2"),
            "resolution": defaults.get("resolution", "1080p"),
            "sound": defaults.get("sound", True),
            "magi2_prompt": build_magi2_prompt(host, hook, defaults),
        })
    return briefs


def validate_briefs(briefs: list[dict], config: dict) -> list[str]:
    """Check every brief against the hard limits. Returns a list of problems."""
    errors = []
    if len(briefs) != 8:
        errors.append(f"Expected 8 reels, got {len(briefs)}.")
    archetypes = [b["archetype"] for b in briefs]
    if len(set(archetypes)) != len(archetypes):
        errors.append("Hook archetypes must be distinct, duplicates found.")
    for missing in [a for a in HOOK_ARCHETYPES if a not in archetypes]:
        errors.append(f"Missing hook archetype: {missing}.")
    for b in briefs:
        n = b["reel"]
        if not MIN_DURATION_S <= b["duration_seconds"] <= MAX_DURATION_S:
            errors.append(f"Reel {n}: duration {b['duration_seconds']}s outside Magi-2 range {MIN_DURATION_S}-{MAX_DURATION_S}s.")
        if b["aspect_ratio"] != REQUIRED_ASPECT:
            errors.append(f"Reel {n}: aspect {b['aspect_ratio']}, reels must be {REQUIRED_ASPECT}.")
        if not 1 <= len(b["actions"]) <= 2:
            errors.append(f"Reel {n}: {len(b['actions'])} actions, use 1-2 actions per clip.")
        if not b.get("camera_move"):
            errors.append(f"Reel {n}: no camera move specified, use exactly 1.")
        if not b["hook_line"].strip():
            errors.append(f"Reel {n}: hook line is empty.")
        if not b["host_line"].strip():
            errors.append(f"Reel {n}: host line is empty.")
    if not config.get("host", {}).get("name"):
        errors.append("No host name in config.")
    if not config.get("niche"):
        errors.append("No niche in config.")
    return errors


def speech_warnings(briefs: list[dict]) -> list[str]:
    """Flag host lines that are likely too long to speak in the clip.

    Uses MAX_WORDS_PER_SECOND (150 words per minute). These are
    warnings, not validation errors: the plan can still be valid if
    a fast delivery is intended, but the overrun should be a choice,
    not a surprise after paying for generation.
    """
    warnings = []
    for b in briefs:
        words = len(b["host_line"].split())
        seconds = b["duration_seconds"]
        if seconds > 0 and words > MAX_WORDS_PER_SECOND * seconds:
            needed = words / MAX_WORDS_PER_SECOND
            warnings.append(
                f"Reel {b['reel']}: host line is {words} words for a "
                f"{seconds}s clip, about {needed:.1f}s at "
                f"{MAX_WORDS_PER_SECOND} words/sec. Shorten the line "
                f"or lengthen the clip.")
    return warnings


def render_markdown(config: dict, briefs: list[dict], costs: dict) -> str:
    lines = [
        f"# Batch briefs, {config.get('batch_name', 'ai-host-reels')}",
        "",
        f"**Niche:** {config['niche']}  ",
        f"**Host:** {config['host']['name']} (Soul ID: {config['host'].get('soul_id') or 'not set yet, see SETUP.md step 3'})  ",
        f"**Model:** Magi-2, 1080p, 9:16, sound on  ",
        "",
        "## Cost estimate (dry run, nothing generated, nothing spent)",
        "",
        f"- {costs['reels']} reels x {costs['seconds_per_reel']}s = {costs['total_seconds']}s total",
        f"- API: **${costs['api_usd']:.2f}** (${API_RATE_USD_PER_SEC}/sec)",
        f"- Web app: **{costs['web_credits']:.0f} credits** (~${costs['web_usd_plus_plan']:.2f} on the Plus plan, $59 / 1,200 credits)",
        "",
        "## The 8 reels",
        "",
    ]
    for b in briefs:
        lines += [
            f"### Reel {b['reel']}, {b['archetype']} ({b['duration_seconds']}s)",
            "",
            f"- **Hook:** {b['hook_line']}",
            f"- **Host line:** {b['host_line']}",
            f"- **Visual:** {b['visual']}",
            f"- **Actions:** {'; '.join(b['actions'])}",
            f"- **Camera:** {b['camera_move']}",
            f"- **CTA:** {b['cta']}",
            "",
            f"**Magi-2 prompt:**",
            "",
            f"> {b['magi2_prompt']}",
            "",
        ]
    lines += [
        "---",
        "",
        "_Generated by scripts/plan_batch.py (dry run). Posting is a separate manual step, "
        "nothing here posts to Instagram._",
    ]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Dry-run planner for an 8-reel AI-host batch (Magi-2).")
    parser.add_argument("--config", required=True, help="Path to batch config JSON.")
    parser.add_argument("--out", default="out", help="Output directory (default: out).")
    parser.add_argument("--duration", type=int, default=None,
                        help="Override per-reel duration in seconds (4-30).")
    parser.add_argument("--dry-run", action="store_true", default=True,
                        help="Dry run: plan only, never generate or spend (default).")
    parser.add_argument("--check", action="store_true",
                        help="Validate the briefs (duration, aspect, actions) and exit.")
    args = parser.parse_args()

    if args.duration is not None and not MIN_DURATION_S <= args.duration <= MAX_DURATION_S:
        print(f"ERROR: --duration must be {MIN_DURATION_S}-{MAX_DURATION_S}s (Magi-2 range).", file=sys.stderr)
        return 2

    config = json.loads(Path(args.config).read_text())
    briefs = build_briefs(config, args.duration)
    errors = validate_briefs(briefs, config)
    warnings = speech_warnings(briefs)

    if args.check:
        if errors:
            print("CHECK FAILED:")
            for e in errors:
                print(f"  - {e}")
            return 1
        print(f"CHECK PASSED: {len(briefs)} reels, all durations {MIN_DURATION_S}-{MAX_DURATION_S}s, "
              f"aspect {REQUIRED_ASPECT}, 1-2 actions each, 1 camera move each.")
        for w in warnings:
            print(f"  WARNING: {w}")
        return 0

    if errors:
        print("WARNING, problems found (run with --check for details):", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
    for w in warnings:
        print(f"WARNING: {w}", file=sys.stderr)

    seconds = args.duration or briefs[0]["duration_seconds"]
    costs = cost_estimate(len(briefs), seconds)

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "batch-briefs.json").write_text(json.dumps(
        {"batch": config.get("batch_name"), "niche": config["niche"],
         "host": config["host"], "cost_estimate": costs, "briefs": briefs},
        indent=2))
    (out_dir / "batch-briefs.md").write_text(render_markdown(config, briefs, costs))

    print(f"DRY RUN, nothing generated, nothing spent (niche: {config['niche']})")
    print(f"Host: {config['host']['name']} | Model: Magi-2 1080p 9:16, sound on")
    print()
    for b in briefs:
        print(f"  Reel {b['reel']} [{b['archetype']}] ({b['duration_seconds']}s): {b['hook_line']}")
    print()
    print(f"Cost for {costs['reels']} x {costs['seconds_per_reel']}s = {costs['total_seconds']}s:")
    print(f"  API:      ${costs['api_usd']:.2f}  (${API_RATE_USD_PER_SEC}/sec)")
    print(f"  Web app:  {costs['web_credits']:.0f} credits (~${costs['web_usd_plus_plan']:.2f} on Plus)")
    print()
    print("For other lengths (same 8-reel batch):")
    for s in (10, 15, 30):
        c = cost_estimate(len(briefs), s)
        print(f"  8 x {s:>2}s: API ${c['api_usd']:>6.2f} | web {c['web_credits']:>5.0f} credits (~${c['web_usd_plus_plan']:.2f} on Plus)")
    print()
    print(f"Wrote {out_dir / 'batch-briefs.json'}")
    print(f"Wrote {out_dir / 'batch-briefs.md'}")
    print("Next: connect Higgsfield to Claude (SETUP.md), then ask Claude for the cost "
          "and confirm before any generation.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
