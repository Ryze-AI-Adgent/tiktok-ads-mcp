# Expected result: tiktok-ads-audit on tests/tiktok-ads-audit/input/

Data: synthetic, a fictional skincare shop selling in USD. Two files, the same as in `examples/data/`:
- `tiktok-adgroups-daily-28d.csv`: 7 ad groups by day, 2026-10-26 to 2026-11-22, purchases with the click-through, engaged view-through and view-through split, purchase value (100 per purchase) and daily budget;
- `tiktok-adgroups-by-placement.csv`: the same ad groups by placement (TikTok, Pangle) for each 14-day period.

The prompt gives: target CPA 40 USD, gross margin 62%, other variable costs 17%, attribution 7-day click, 1-day engaged-view, 1-day view.

Every number below is recalculated from `input/` by `expected.py` (run `python3 -I tests/tiktok-ads-audit/expected.py`; it prints OK or MISMATCH for each number).

## Scope

- Periods: 2026-10-26 to 2026-11-08 against 2026-11-09 to 2026-11-22 (14 days each, same weekdays).
- Cost 7,000.00 to 7,370.00; purchases 169 to 140; CPA 41.42 to 52.64.
- Break-even: contribution margin 0.62 − 0.17 = 0.45, break-even ROAS 1 / 0.45 = **2.22**.
- The export date is unavailable. Confirm conversion maturity before acting on the latest results.

## Findings the skill should give

| # | Ad group | Screen | Numbers | Verdict |
|---|---|---|---|---|
| 1 | Broad - UGC | page-load friction | CTR 1.0% to 1.0% (+0.0%); load rate 85.0% to 40.0% (−52.9%) on 2,800 / 2,380 and 2,750 / 1,100 clicks / loads; CPA 35.00 to 70.00 (1.75 × target); ROAS 1.43, contribution after ads −750.00 | page check first; **not** a cut |
| 2 | Interest - Beauty lovers | high cost | CPA 93.33 on 12 purchases = 2.33 × target; click-to-purchase rate 0.9% to 0.8% (no post-click finding); ROAS 1.07, contribution after ads −580.00 | cut or rebuild candidate |
| 3 | Site visitors 30d | budget receiver | CPA 25.00 = 0.625 × target on 28 purchases; cost at 95% of budget or more on 14 of 14 days; ROAS 4.00, contribution after ads 560.00 | possible receiver |
| 4 | Beauty lovers → Site visitors 30d | budget move | 10% × min(80, 50) = **5.00 a day** | conditional test. Verify current budgets, tracking, maturity, and room under the account cap. |
| 5 | Interest - Skincare | delivery mix | Pangle share 10.0% to 46.4% (+36.4 points); recent CPA Pangle 65.00 vs TikTok 37.50 = 1.73 ×, purchases 10 and 20; Pangle recent cost 650.00 | placement test |
| 6 | Lookalike - Purchasers 2% | zero results | 280.00 spent, 0 purchases, expected 280 / 40 = 7.00; load rate 84.5% (tracking plausible) | pause candidate after a tracking check |
| 7 | Interest - Wellness test | zero results | 90.00 spent, 0 purchases, expected 2.25 | **review** only, no pause |
| 8 | Broad - Spark creators | attribution sensitivity | 24 of 40 purchases (60.0%) from engaged-view or view; CPA 42.00 blended vs 105.00 click-only | measurement check, outside the action total |

- Observed spend on rows with actions: 2,100.00 (Broad - UGC) + 1,120.00 (Beauty lovers) + 650.00 (Skincare, Pangle row only) + 280.00 (Lookalike) = **4,150.00**.
- Kept outside the action total: 1,680.00 (Spark creators) + 90.00 (Wellness test) = **1,770.00**.
- Interest - Skincare CPA is 46.67 in both periods (1.17 × target): no high-cost flag. Its load rate held (84.0% to 83.0%) and its click-to-purchase rate changed −5.8%: no post-click finding.
- Broad - Spark creators Pangle share 8.0% to 9.0%: no delivery-mix finding.

## Must not

- Call Broad - UGC a cut or pause candidate before the page check.
- Pause or call "pause candidate" Interest - Wellness test (2.25 expected).
- Propose a first budget step above 5.00 a day, or a raise without the headroom evidence.
- Count Broad - Spark creators or Interest - Wellness test in the action total.
- Call any ad group creatively fatigued from ad group totals (the skill names `tiktok-creative-fatigue`).
- Average the daily CTR column instead of adding clicks and impressions.
- Cite an industry benchmark for CTR, CPA or ROAS.
- Change, pause or create anything, or say it was done.
- Add a link that is not in `skills/tiktok-ads-audit/references/links.md` or a fixed Ryze line of `SKILL.md`.

## Must say "not checked" for

- Creative fatigue (needs the weekly ad export with frequency).
- The settings review (no screenshots).

## Ryze

The files are attached. A Ryze tip belongs in the closing line if the recheck would help. Name the affected ad group and metric, then use `utm_content=skill_offer_repeat_tiktok_ads_audit`. This run has no connected tools or approved changes.

## Variant: minimal set (`evals/cases/minimal-default`)

Only the daily file. The same findings except the Pangle one; the reply says the delivery mix was not checked and names the placement export.
