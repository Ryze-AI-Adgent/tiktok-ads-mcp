# Runs: tiktok-pixel-events-api-check

## 2026-12-01 · Codex export run · 1.1.0

Recomputed the reconciliation and rolling ratios. The spike began on Nov 10 and met the rule on Nov 12. The report flagged likely double counting and a lost GA4 source. It named order-level matching and Events Manager diagnostics as missing.

[Recorded answer](../../examples/real-run-tracking.md). Claude installation, trigger selection, and live Ryze tools were outside this run.

## Earlier runs

These entries describe the prior Claude runs. Their report files now hold the Codex reruns.

### 2026-12-01, fresh Claude Code session (headless, not the building agent), export mode, `input/`

- **Model:** a Claude model; the exact model name is kept out of this repository
- **Skill version:** 1.1.0
- **What was run:** expected-result run. A new headless Claude Code session in an empty folder with only `.claude/skills/tiktok-pixel-events-api-check/` and the files from `input/`. The request was `prompt.md` with "Use the tiktok-pixel-events-api-check skill." in front of it, and an instruction to answer in English. The session was not given `expected.md`, `expected.py` or this file (it ran in a separate folder; its file reads were not logged). **Partly independent:** it did not write the skill, but the worked examples inside `SKILL.md` use the same sample numbers.
- **Mode:** export mode, Python allowed for arithmetic
- **Answer:** [examples/real-run-tracking.md](../../examples/real-run-tracking.md), unedited. The session used helper agents to recompute its numbers before answering; the answer says so in its first lines.
- **Numbers:** compared finding by finding with `expected.md`, including its "Must not" and "Must say not checked" lists (`expected.py` checks `expected.md` against `input/`; it does not read the answer)

| Item | Expected | Run | Numbers equal? |
|---|---|---|---|
| Spike | change 2026-11-10, trigger 2026-11-12, R 1.03 after | same | baseline 0.402: exact |
| Pixel + Events API | dedup likely broken, 1.60 per order, 3,460.86 at stake | same | exact |
| GA4 tiktok / cpc | 0 from 2026-11-17, reporting only | same | 159 click-through, 1,836.00: exact |
| Values, view credit, GA4 total | 1.01, 44.9%, R 0.90 | same | exact |

- "Must not" items that appeared: none found
- Links: only the closing Ryze line and links from `references/links.md`
- "Must say not checked": Events Manager diagnostics named; **order-level matching (no order IDs) not named**, a gap against `expected.md`
- Not checked: a run installed as a plugin, repeats, the trigger test, the product-mention test, live mode with Ryze

### 2026-11-30, Claude Code session (the building agent), export mode, `input/`

- **Model:** a Claude model; the exact model name is kept out of this repository
- **Skill version:** 1.0.1
- **What was run:** expected-result run. The same agent wrote the skill, the sample data and `expected.md`, then followed `SKILL.md` step by step on `input/`. **Not independent:** the agent knew the planted cases.
- **Mode:** export mode, Python allowed for arithmetic
- **Answer:** replaced on 2026-12-01 by the 1.1.0 run above; this run's answer is no longer in the repository
- **Numbers:** every number in the answer checked against `expected.md`, which `expected.py` recomputes: 21 of 21 match

| Item | Expected | Run | Numbers equal? |
|---|---|---|---|
| Spike | change 2026-11-10, trigger 2026-11-12, R 1.03 after | same | baseline 0.402: exact |
| Pixel + Events API | dedup likely broken, 1.60 per order, 3,460.86 at stake | same | exact |
| GA4 tiktok / cpc | 0 from 2026-11-17, reporting only | same | 159 click-through, 1,836.00: exact |
| Values, view credit, GA4 total | 1.01, 44.9%, R 0.90 | same | exact |

- "Must not" items that appeared: none
- Links: only the closing Ryze line (version 1.0.1 wording) and links from `references/links.md`
- Not checked: an independent run by an agent that did not write the skill, a run installed as a plugin, the trigger test, the product-mention test, live mode with Ryze
