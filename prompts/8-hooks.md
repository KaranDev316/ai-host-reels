# 8 Hook Archetypes — Testable, One Per Reel

How to use this file: pick a niche, fill in one hook per archetype, and run
`scripts/plan_batch.py` to turn them into Magi-2 prompt skeletons with a cost
estimate. Each hook is designed to be **testable**: same host, same niche,
same length — only the hook changes, so the winner is the hook, not the
production.

Rules for every hook:
- The hook line is the first 1–2 seconds. If it doesn't stop the scroll, the rest doesn't matter.
- One claim per reel. One scene, 1–2 actions, 1 camera move (Magi-2 prompting guidance).
- 9:16, 1080p, sound on. Duration 4–30s (10s is the cheap default for testing).
- The CTA is spoken or on-screen, never both at once.

`[NICHE]` is a placeholder everywhere below. The worked example batch uses
**"AI tools for small business owners"** — that is an EXAMPLE only, chosen
as a worked example. Swap in your own niche
before running a real batch.

---

## Template (copy per hook)

| Field | Fill in |
|---|---|
| Archetype | _one of the 8 below_ |
| Hook line | _the exact first words on screen / spoken_ |
| Host line | _the 1–2 sentence payoff the host says_ |
| Visual | _what the host is doing / what's in frame_ |
| Actions (1–2) | _1. … 2. …_ |
| Camera move (1) | _slow push-in / static / dolly right / crane up / tilt up_ |
| Duration | _10s (default test length)_ |
| CTA | _one clear next step_ |
| Magi-2 prompt skeleton | _See the pattern under each hook; `plan_batch.py` builds it automatically_ |

Magi-2 prompt skeleton pattern (all hooks):

> Use Soul character [SOUL ID]. Vertical 9:16 video, 1080p, sound on.
> [Host description]. Scene: [visual]. Host says: "[host line]"
> Actions (in order): [action 1]; [action 2].
> Camera: [camera move]. On-screen hook text: "[hook line]"

---

## 1. Contrarian claim

**Why it works:** contradicts what the viewer believes, so they stay to see the proof.

- **Hook line:** "Stop [doing the obvious thing in your niche]. [The opposite] works better."
- **Host line:** One sentence that reframes the problem — the old way costs time/money, the new way is one system.
- **Visual:** Host at a desk, dismissing the "old way" with a hand wave, phone or screen showing the new way.
- **Actions:** 1. Host shakes head / waves hand dismissively. 2. Host taps phone or screen showing the alternative.
- **Camera move:** slow push-in.
- **Duration:** 10s.
- **CTA:** "Comment [KEYWORD] and I'll send the list."

**Worked example — AI tools for small business owners:**
> "Stop hiring a social media manager. This free AI workflow does the job."

## 2. Number / result

**Why it works:** a specific number is a proof claim — the viewer watches to audit it.

- **Hook line:** "I saved [X hours / $Y] with [N] [tools / steps]. Here's exactly which ones."
- **Host line:** Translate the number into something felt ("that's a whole extra workday") and name the cost.
- **Visual:** Host holds up fingers for the number, then points to a planner, dashboard, or receipt.
- **Actions:** 1. Host holds up N fingers. 2. Host points to planner/screen with the result.
- **Camera move:** slow push-in.
- **Duration:** 10s.
- **CTA:** "Follow for tool #2 tomorrow."

**Worked example:**
> "I saved 11 hours a week with 3 AI tools. Here's exactly which ones."

## 3. Mistake

**Why it works:** fear of doing it wrong is stronger than hope of doing it right.

- **Hook line:** "The #1 mistake [your audience] makes with [topic] — and it's costing you [customers / money / time]."
- **Host line:** Name the mistake in plain words, then the one fix.
- **Visual:** Host looks at a laptop/screen, winces, then turns to camera.
- **Actions:** 1. Host winces at the screen. 2. Host turns to camera, raises one finger.
- **Camera move:** static with slight tilt up.
- **Duration:** 10s.
- **CTA:** "Save this before you [do the thing]."

**Worked example:**
> "The #1 mistake small businesses make with AI — and it's costing you customers."

## 4. Question

**Why it works:** a question the viewer has already asked themselves makes them wait for the answer.

- **Hook line:** "What if [desirable outcome that sounds impossible] — even [worst-case condition]?"
- **Host line:** "That's not a fantasy. That's a [cheap tool / simple setup] doing the [job] for you."
- **Visual:** Host glances at a clock or the "impossible" condition, then smiles as the result appears on a phone.
- **Actions:** 1. Host glances at clock/condition. 2. Host smiles as phone lights up with notifications.
- **Camera move:** slow dolly right.
- **Duration:** 10s.
- **CTA:** "Comment [KEYWORD] and I'll show you the setup."

**Worked example:**
> "What if your shop answered every customer in 10 seconds — even at 2am?"

## 5. Story

**Why it works:** a specific person with a specific problem is more believable than a claim.

- **Hook line:** "A [specific person in your niche] told me [topic] would never work for [them]. Then [they] tried this."
- **Host line:** Before → after in one sentence. Same person, same business, different result.
- **Visual:** Host leans in to tell the story, then a warm cutaway to the person's world (bakery counter, workshop, salon chair).
- **Actions:** 1. Host leans in and tells the story. 2. Host gestures toward the scene being described.
- **Camera move:** slow push-in.
- **Duration:** 10s.
- **CTA:** "Share this with a [person] who needs it."

**Worked example:**
> "A bakery owner told me AI would never work for her. Then she tried this."

## 6. Demo

**Why it works:** showing beats telling — the viewer watches to see if it really works.

- **Hook line:** "Watch me turn [one simple input] into [impressive output] in [N] seconds."
- **Host line:** "One [input] in, one [output] out. No [expensive thing], no [hard thing], no excuses left."
- **Visual:** Host holds the input up to camera; on screen it transforms into the output.
- **Actions:** 1. Host holds phone/product up to camera. 2. Host swipes and the photo becomes video on screen.
- **Camera move:** static.
- **Duration:** 10s.
- **CTA:** "Try it and tag me in your first video."

**Worked example:**
> "Watch me turn one photo into a full product video in 30 seconds."

## 7. Myth-bust

**Why it works:** it gives the viewer permission — "this is for people like me, too."

- **Hook line:** "Myth: [topic] is only for [exclusive group]. Wrong — here's the proof."
- **Host line:** Name three ordinary, non-"techy" examples who are already winning.
- **Visual:** Host crosses arms in an X, then counts off the three examples on fingers.
- **Actions:** 1. Host makes an X with both arms. 2. Host counts three examples on fingers.
- **Camera move:** slow push-in.
- **Duration:** 10s.
- **CTA:** "Comment your [business type / situation] and I'll name your [tool / next step]."

**Worked example:**
> "Myth: AI tools are only for tech companies. Wrong — here's the proof."

## 8. Prediction

**Why it works:** FOMO with a deadline — early adopters look smart, late ones look ordinary.

- **Hook line:** "In [12 months / next year], every [audience] will have [thing]. Here's how to be first."
- **Host line:** "The ones who start now look like geniuses in a year. The ones who wait look like everyone else."
- **Visual:** Host looks off to the horizon, then turns back to camera, confident.
- **Actions:** 1. Host looks off into the distance. 2. Host turns back to camera and nods confidently.
- **Camera move:** slow crane up.
- **Duration:** 10s.
- **CTA:** "Follow — I'm posting one [thing] a day this month."

**Worked example:**
> "In 12 months, every small business will have an AI host. Here's how to be first."

---

## Scoring the test

After posting (manually — posting is NOT automated), log each reel in
`tracking.csv` (see SETUP.md) and compare after 48–72 hours. Score on
**saves + follows per 1,000 views** first (intent signals), views second
(reach), likes last (weakest signal). The winning archetype gets the next
batch: 4 variations of the winner + 4 new hooks.
