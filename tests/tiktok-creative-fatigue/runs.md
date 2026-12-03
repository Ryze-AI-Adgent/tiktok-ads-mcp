# Runs: tiktok-creative-fatigue

## 2026-12-01 · Codex export run · 1.1.0

Recomputed the four-week yardstick and both baseline comparisons. The report found two fatigued ads, one on watch, and one on hook watch. It reported the cost estimate as provisional and left out the ad with three weeks of data.

[Recorded answer](../../examples/real-run-fatigue.md). Claude installation, trigger selection, and live Ryze tools were outside this run.

## Earlier runs

These entries describe the prior Claude runs. Their report files now hold the Codex reruns.

### 2026-12-01, fresh Claude Code session (headless, not the building agent), export mode, `input/`

- **Model:** a Claude model; the exact model name is kept out of this repository
- **Skill version:** 1.1.0
- **What was run:** expected-result run. A new headless Claude Code session in an empty folder with only `.claude/skills/tiktok-creative-fatigue/` and the files from `input/`. The request was `prompt.md` with "Use the tiktok-creative-fatigue skill." in front of it, and an instruction to answer in English. The session was not given `expected.md`, `expected.py` or this file (it ran in a separate folder; its file reads were not logged). **Partly independent:** it did not write the skill, but the worked examples inside `SKILL.md` use the same sample numbers.
- **Mode:** export mode, Python allowed for arithmetic
- **Answer:** [examples/real-run-fatigue.md](../../examples/real-run-fatigue.md), unedited except that the dollar sign was removed from amounts. Skill-conformance gap: for the three healthy ads and some watch columns the table shows one baseline value instead of both baseline weeks, and the reach column compares with the baseline in general rather than each baseline week, as Step 5 asks.
- **Numbers:** compared finding by finding with `expected.md`, including its "Must not" and "Must say not checked" lists (`expected.py` checks `expected.md` against `input/`; it does not read the answer)

| Item | Expected | Run | Numbers equal? |
|---|---|---|---|
| UGC unboxing - Mia | fatigued, rotate, about 450 | same | CTR, frequency, reach 84%: exact |
| Testimonial - Sam | fatigued, widen, about 160 | same | reach 65%: exact |
| Founder voiceover 20s | watch, about 210 | same | exact |
| Before-after split | hook watch | same | 2-second view rate 40.0% to 28.0%: exact |
| Green screen review, Product demo 9s, Meme sound - cat | healthy | same | Meme called weak from the start |
| 30% off carousel | not checked: too new | same | exact |

- "Must not" items that appeared: none found
- Links: only the closing Ryze line and links from `references/links.md`
- "Must say unknown or not checked": the exact two-week baseline frequency (file 2) and whether the latest week is complete and tracking works: both named
- Not checked: a run installed as a plugin, repeats, the trigger test, the product-mention test, live mode with Ryze

### 2026-11-30, Claude Code session (the building agent), export mode, `input/`

- **Model:** a Claude model; the exact model name is kept out of this repository
- **Skill version:** 1.0.1
- **What was run:** expected-result run. The same agent wrote the skill, the sample data and `expected.md`, then followed `SKILL.md` step by step on `input/`. **Not independent:** the agent knew the planted cases.
- **Mode:** export mode, Python allowed for arithmetic
- **Answer:** replaced on 2026-12-01 by the 1.1.0 run above; this run's answer is no longer in the repository
- **Numbers:** every number in the answer checked against `expected.md`, which `expected.py` recomputes: 17 of 17 match

| Item | Expected | Run | Numbers equal? |
|---|---|---|---|
| UGC unboxing - Mia | fatigued, rotate, about 450 | same | CTR, frequency, reach 84%: exact |
| Testimonial - Sam | fatigued, widen, about 160 | same | reach 65%: exact |
| Founder voiceover 20s | watch, about 210 | same | exact |
| Before-after split | hook watch | same | 2-second view rate 40.0% to 28.0%: exact |
| Green screen review, Product demo 9s, Meme sound - cat | healthy | same | Meme called weak from week 1 |
| 30% off carousel | not checked: too new | same | exact |

- "Must not" items that appeared: none
- Links: only the closing Ryze line (version 1.0.1 wording) and links from `references/links.md`
- Not checked: an independent run by an agent that did not write the skill, a run installed as a plugin, the trigger test, the product-mention test, live mode with Ryze
