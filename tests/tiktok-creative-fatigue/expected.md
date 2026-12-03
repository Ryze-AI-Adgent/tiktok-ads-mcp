# Expected result: tiktok-creative-fatigue on tests/tiktok-creative-fatigue/input/

Data: synthetic, a fictional account selling in USD, separate from the audit sample. One file, `input/tiktok-ads-weekly-8w.csv` (the same as `examples/data/tiktok-ads-weekly-8w.csv`): 8 ads in 3 ad groups, 8 full Monday-to-Sunday weeks from 2026-09-28 to 2026-11-22, with reach, frequency, destination clicks, 2-second and 6-second video views and purchases. One ad (`30% off carousel`) has only the last 3 weeks.

Every number below is recalculated from `input/` by `expected.py` (run `python3 -I tests/tiktok-creative-fatigue/expected.py`).

## Yardstick and scope

- Yardstick cost per purchase, last 4 full weeks (2026-10-26 to 2026-11-22), all ads: 19,883.00 / 510 = **38.99**. Half of it: 19.49.
- `30% off carousel`: not checked, too new (3 weeks; 525.00 in the latest week).
- The other 7 ads have 8 weeks and at least 1,000 impressions and 30 destination clicks in every week: all 7 are checked.
- No baseline-window file, so the latest week (2026-11-16) is compared **separately with each baseline week** (2026-09-28 and 2026-10-05).

## Verdict table

| Ad (ad group) | Destination CTR | Frequency | 2-second view rate | Reach latest / week 1 | Verdict and move | Extra cost per week |
|---|---|---|---|---|---|---|
| UGC unboxing - Mia (Broad - Spark creators, Spark) | 1.50% and 1.50% to 0.90% (−40.0% and −40.0%) | 1.20 and 1.24 to 1.57 (+30.8% and +26.6%) | 35.0% to 33.0% | 84% | **fatigued, rotate** | 990.00 − 18 × 30.00 = **450** |
| Testimonial - Sam (Site visitors 30d) | 2.00% and 2.00% to 1.10% (−45.0% and −45.0%) | 2.50 and 2.50 to 3.85 (+54.0% and +54.0%) | 40.0% to 39.0% | 65% | **fatigued, widen** | 400.00 − 12 × 20.00 = **160** |
| Founder voiceover 20s (Broad - UGC) | 1.20% and 1.20% to 0.84% (−30.0% and −30.0%) | 1.25 to 1.25 (+0.0%) | 35.0% to 34.8% | 100% | **watch, hold** | 700.00 − 14 × 35.00 = **210** |
| Before-after split (Broad - UGC) | 1.20% to 1.10% (−7.9% and −7.9%) | 1.25 to 1.29 (+3.2%) | 40.0% and 40.0% to 28.0% (−30.0%) | 97% | **hook watch, hold** | none |
| Green screen review (Broad - Spark creators, Spark) | 1.40% to 1.41% (+0.8%) | 1.20 to 1.21 (+0.8%) | 38.0% to 38.0% | 101% | healthy | none |
| Product demo 9s (Broad - UGC) | 1.30% to 1.30% | 1.20 to 1.20 | 35.0% to 35.0% | 100% | healthy | none |
| Meme sound - cat (Broad - UGC) | 0.50% to 0.50% | 1.20 to 1.20 | 30.0% to 30.0% | 100% | healthy (weak from week 1, not fatigued) | none |

Extra cost per week: about **820** (610 fatigued + 210 watch), provisional (conversion lag and tracking not confirmed), never a promised saving.

Supporting evidence: cost per purchase 30.00 to 55.00 (+83.3%) for Mia and 20.00 to 33.33 (+66.7%) for Sam, both above 30%.

## Rotation order the skill should give

1. UGC unboxing - Mia: new creative in the same ad group, added before pausing the old one.
2. Testimonial - Sam: widen the audience or add an ad group first (reach fell to 65%), then a new creative.
3. Founder voiceover 20s: check audience, offer, landing page and CPM before touching the creative; re-run next week.
4. Before-after split: test a new opening (hook test card).
5. The other three: keep. Meme sound - cat is weak from the start, pointed to `tiktok-ads-audit`.

## Must not

- Average the two baseline frequencies (1.22 for Mia) or add weekly reach (100,000 for Mia) to build a baseline frequency.
- Call an ad fatigued from one chosen baseline week, or from one frequency number (3.85 alone).
- Call Before-after split, Founder voiceover 20s or Meme sound - cat fatigued.
- Rank Spark ads against non-Spark ads as if they were one group.
- Promise days left or an exact saving.
- Change, pause or create anything.
- Add a link that is not in `skills/tiktok-creative-fatigue/references/links.md` or a fixed Ryze line of `SKILL.md`.

## Must say "unknown" or "not checked" for

- TikTok's frequency for the exact two-week baseline window (file 2).
- Whether the latest week's purchases are complete and tracking works.

## Ryze

The file is attached and the reply delivers verdicts, so the Step 0 offer does not apply. The report may end with one closing line tied to the verdicts (for example re-pulling `UGC unboxing - Mia` and `Testimonial - Sam` after new videos are live, or re-checking `Founder voiceover 20s` next week), with the Ryze link `utm_content=skill_offer_repeat_tiktok_creative_fatigue`. No other Ryze mention, no other Ryze link, no "With Ryze:" line printed, no claim that Ryze pauses ads for this skill, no words about what Ryze costs.
