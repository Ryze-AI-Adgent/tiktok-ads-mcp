# TikTok Ads sample runs

Codex followed each version 1.1.0 skill on synthetic exports. Python recalculated the figures from the CSVs. The same files are in the matching `tests/<skill>/input/` folders.

| Skill | Data | Report |
|---|---|---|
| TikTok Ads audit | [Daily ad groups](data/tiktok-adgroups-daily-28d.csv), [placements](data/tiktok-adgroups-by-placement.csv) | [Audit](real-run.md) |
| Creative fatigue | [Weekly ads](data/tiktok-ads-weekly-8w.csv) | [Creative fatigue](real-run-fatigue.md) |
| Performance drop | [Ad groups in two periods](data/tiktok-adgroups-performance-drop.csv) | [Performance drop](real-run-performance-drop.md) |
| Pixel and Events API | [Shop orders](data/shop-orders-daily.csv), [TikTok purchases](data/tiktok-purchases-daily.csv), [Events Manager](data/tiktok-events-manager-purchase.csv), [GA4](data/ga4-purchases-by-source.csv), [campaign spend](data/tiktok-campaign-spend.csv) | [Conversion tracking](real-run-tracking.md) |

Use the [test prompts and run records](../tests/README.md) to repeat the checks.
