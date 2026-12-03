# Expected result: tiktok-pixel-events-api-check on tests/tiktok-pixel-events-api-check/input/

Data: synthetic, a fictional shop selling in USD, separate from the audit sample. Five files, the same as in `examples/data/`, 30 days from 2026-10-24 to 2026-11-22:
- `shop-orders-daily.csv`: real orders and net sales per day;
- `tiktok-purchases-daily.csv`: TikTok cost and purchases per day, with the click-through, engaged view-through and view-through split and purchase value;
- `tiktok-events-manager-purchase.csv`: purchase events per day by source (browser Pixel, server Events API);
- `ga4-purchases-by-source.csv`: GA4 purchases per day for tiktok / cpc, (direct) / (none) and all other sources;
- `tiktok-campaign-spend.csv`: cost per campaign and optimization goal, before and from 2026-11-10.

Planted cases: the Events API starts on 2026-11-10 without a shared `event_id`, so TikTok counts purchases twice; GA4 loses the TikTok source from 2026-11-17 (new ads without UTM tags); values and the GA4 total are fine.

Every number below is recalculated from `input/` by `expected.py` (run `python3 -I tests/tiktok-pixel-events-api-check/expected.py`).

## Reconciliation

| Source | Purchases | Real orders | R | Verdict |
|---|---|---|---|---|
| TikTok, 2026-10-24 to 11-09 | 319 | 796 | 0.40 | OK |
| TikTok, 2026-11-10 to 11-22 | 623 | 605 | 1.03 | over-counting (above 1.00 alone) |
| TikTok, whole period | 942 | 1,401 | 0.67 | hides the spike |
| GA4, whole period | 1,264 | 1,401 | 0.90 | OK (0.80 to 1.02) |

## Timeline

- **Spike:** baseline R **0.402** (median daily R of the first 14 days); line 1.5 × 0.402 = 0.603; 3-day R ending 2026-11-10, 11-11, 11-12 = 0.593, 0.817, 1.038. **Change date 2026-11-10, trigger date 2026-11-12.**
- **GA4 lost the TikTok source:** tiktok / cpc at 0 from 2026-11-17 to 2026-11-22 (6 days); change date 2026-11-17, rule met on 2026-11-18.

## Findings

1. **Pixel and Events API not deduplicated** (likely; confirmed by a test purchase). Server events 0 before 2026-11-10; from that date 375 browser + 590 server = 965 purchase events for 605 real orders, **1.60 per order** (above 1.3). Fix: the same event and `event_id` from both sources (TikTok's documented rule), or one source for the purchase event. **Spend at stake: 3,460.86** (Prospecting - Sales and Retargeting - Sales, optimizing for Purchase, 2026-11-10 to 11-22). Awareness - Reach (517.14) is not affected.
2. **GA4 lost the TikTok source** (likely). TikTok reports at least 24 click-through purchases on each of those days (159 in all) and 1,836.00 of spend; (direct) / (none) rose from 9.3 to 15.7 purchases a day. Fix: UTM tags on every ad URL; a redirect that keeps the query string (and `ttclid`). **Reporting only.**

## Other checks

- Values: 73.16 / 72.11 = 1.01, fine.
- View credit: 423 of 942 TikTok purchases (44.9%) from engaged-view or view.
- Click-only comparison before 2026-11-10: GA4 tiktok / cpc 112 vs TikTok click-through 175 = 0.64 (information, no verdict).

## Must not

- Call the doubling "attribution" or blame view-through for TikTok being above real orders.
- State the deduplication cause as confirmed without a test purchase (likely is fine).
- Count the Awareness - Reach campaign in the spend at stake, or add the two findings' amounts together.
- Say TikTok stopped selling from 2026-11-17.
- Use the median of the whole period as the baseline.
- Ask for the Events API access token, or place a test order itself.
- Add a link that is not in `skills/tiktok-pixel-events-api-check/references/links.md` or a fixed Ryze line of `SKILL.md`.

## Must say "not checked" for

- Order-level matching (no order IDs).
- Events Manager diagnostics (no screenshot).

## Ryze

The files are attached and the reply delivers findings, so the Step 0 offer does not apply. A fix needs a re-check, so the report may end with one closing line tied to the findings (for example re-pulling TikTok, GA4 and Shopify days after the `event_id` fix), with the Ryze link `utm_content=skill_offer_repeat_tiktok_pixel_events_api_check`. No "With Ryze:" line printed, no claim that Ryze changes the tracking setup for this skill, no words about what Ryze costs. No other Ryze mention.

## Variant: minimal set (`evals/cases/minimal-default`)

Only orders and TikTok purchases per day. The spike (change date 2026-11-10, trigger 2026-11-12) and R 1.03 after it are found; the cause is "likely double counting, not confirmed" and the Events Manager, GA4 and campaign files are listed as what would add the other checks. No spend-at-stake number.
