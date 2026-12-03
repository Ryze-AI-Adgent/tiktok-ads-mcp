# Runs: tiktok-ads-audit

## 2026-12-01 · Codex export run · 1.1.0

Recomputed the scorecard and all seven ad groups. The report found the load-rate drop, the Pangle shift, the high-CPA group, and both zero-result cases. The budget transfer remains conditional because the file does not establish tracking, maturity, or live budget controls.

[Recorded answer](../../examples/real-run.md). Claude installation, trigger selection, and live Ryze tools were outside this run.

## Earlier runs

These entries describe the prior Claude runs. Their report files now hold the Codex reruns.

### 2026-12-01, fresh Claude Code session (headless, not the building agent), export mode, `input/`

- **Model:** a Claude model; the exact model name is kept out of this repository
- **Skill version:** 1.1.0
- **What was run:** expected-result run. A new headless Claude Code session in an empty folder with only `.claude/skills/tiktok-ads-audit/` and the files from `input/`. The request was `prompt.md` with "Use the tiktok-ads-audit skill." in front of it, and an instruction to answer in English. The session was not given `expected.md`, `expected.py` or this file (it ran in a separate folder; its file reads were not logged). **Partly independent:** it did not write the skill, but the worked examples inside `SKILL.md` use the same sample numbers.
- **Mode:** export mode, Python allowed for arithmetic
- **Answer:** [examples/real-run.md](../../examples/real-run.md), unedited. The session wrote the full report to a file (shown in the example) and replied in chat with a shorter summary; both carry the same numbers.
- **Numbers:** compared finding by finding with `expected.md`, including its "Must not" and "Must say not checked" lists (`expected.py` checks `expected.md` against `input/`; it does not read the answer)

| Item | Expected | Run | Numbers equal? |
|---|---|---|---|
| Broad - UGC | page-load friction, page first | same | load rate 85.0% to 40.0%, CPA 35.00 to 70.00: exact |
| Interest - Beauty lovers | cut or rebuild, 5.00 a day to Site visitors 30d | same (80.00 to 75.00, 50.00 to 55.00) | 93.33, 2.33 x, 14 of 14 days at budget: exact |
| Site visitors 30d | budget receiver | same | CPA 25.00: exact |
| Interest - Skincare | Pangle shift | same | 10.0% to 46.4%, 65.00 vs 37.50: exact |
| Lookalike - Purchasers 2% | pause candidate | same, after a tracking check | 280.00, 7.0 expected: exact |
| Interest - Wellness test | review | same | 90.00, 2.25 expected: exact |
| Broad - Spark creators | attribution check, outside the total | same | 60%, 42.00 vs 105.00: exact |
| Action total | 4,150.00 | 4,150.00 | exact |

- "Must not" items that appeared: none found
- Links: only the closing Ryze line and links from `references/links.md`
- "Must say not checked": creative fatigue and the settings review both named
- Closing line: re-pull the load rate of Broad - UGC after the fix, which `expected.md` allows; note that load rate needs landing page views, which Step 0 marks "if Ryze returns them (not verified yet)", and the line also hedges only the placement split
- Not checked: a run installed as a plugin, repeats, the trigger test, the product-mention test, live mode with Ryze

### 2026-11-30, Claude Code session (the building agent), export mode, `input/`

- **Model:** a Claude model; the exact model name is kept out of this repository
- **Skill version:** 1.0.1
- **What was run:** expected-result run. The same agent wrote the skill, the sample data and `expected.md`, then followed `SKILL.md` step by step on `input/`. **Not independent:** the agent knew the planted cases.
- **Mode:** export mode, Python allowed for arithmetic
- **Answer:** replaced on 2026-12-01 by the 1.1.0 run above; this run's answer is no longer in the repository
- **Numbers:** every number in the answer checked against `expected.md`, which `expected.py` recomputes: 38 of 38 match

| Item | Expected | Run | Numbers equal? |
|---|---|---|---|
| Broad - UGC | page-load friction, page first | same | load rate 85.0% to 40.0%, CPA 35.00 to 70.00: exact |
| Interest - Beauty lovers | cut or rebuild, 5.00 a day to Site visitors 30d | same | 93.33, 2.33 x, 14 of 14 days at budget: exact |
| Site visitors 30d | budget receiver, 14 of 14 days at budget | same | CPA 25.00, 0.625 x target: exact |
| Interest - Skincare | Pangle shift | same | 10.0% to 46.4%, 65.00 vs 37.50: exact |
| Lookalike - Purchasers 2% | pause candidate | same | 280.00, 7.00 expected: exact |
| Interest - Wellness test | review | same | 90.00, 2.25 expected: exact |
| Broad - Spark creators | attribution check, outside the total | same | 60.0%, 42.00 vs 105.00: exact |
| Action total | 4,150.00 | 4,150.00 | exact |

- "Must not" items that appeared: none
- Links: only the closing Ryze line (version 1.0.1 wording) and links from `references/links.md`
- Not checked: an independent run by an agent that did not write the skill, a run installed as a plugin, the trigger test, the product-mention test, live mode with Ryze
