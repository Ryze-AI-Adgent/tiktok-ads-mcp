# TikTok Pixel and Events API check on sample data

**Start with the purchase event on Nov 10, 2026.** TikTok reported 623 purchases against 605 shop orders from Nov 10 to 22. Server events first appear on Nov 10. Check whether the Pixel and Events API sent the same purchase under different event IDs.

## Oct 24-Nov 22 reconciliation

| Source | Purchases or orders | Ratio to shop orders |
|---|---:|---:|
| Shop | 1,401 | 1.00 |
| TikTok Ads | 942 | 0.67 |
| GA4 | 1,264 | 0.90 |

The first 14 days had a median daily TikTok-to-shop ratio of 0.402. The 1.5× spike line was 0.603. The first daily spike was Nov 10. Two successive three-day windows exceeded the line on Nov 11 and 12 (0.817 and 1.038). The combined ratio rose from 0.40 through Nov 9 to 1.03 from Nov 10. No zero-count break met the rule.

| Finding | Evidence | Next step |
|---|---|---|
| Likely double counting from Nov 10 | Events Manager received 375 browser events and 590 server events from Nov 10 to 22, or 1.60 per real order. Purchase-optimized campaigns spent 3,460.86 USD in that window. | In Events Manager > Test Events, use a test setup to verify that both sources send the same Purchase event and `event_id` and that the purchase counts once. The estimate measures campaign spend exposed to the suspect signal. |
| TikTok source missing in GA4 from Nov 17 | `tiktok / cpc` recorded zero purchases through Nov 22. TikTok still reported 159 click-through purchases on 1,836.00 USD in spend. GA4 direct purchases rose from 9.3 to 15.7 per day. | Follow an ad preview to check that the landing URL keeps its UTM tags and `ttclid`. The GA4 rows show a reporting issue. They cannot trace individual purchases to direct traffic. |

TikTok’s average reported value was 73.16 USD per purchase, compared with 72.11 USD per order in the shop. The ratio of 1.01 is inside the check’s rough range. Engaged views or views account for 423 of 942 TikTok purchases (44.9%). Before the spike, GA4 recorded 112 TikTok-source purchases against 175 TikTok click-through purchases. The settings supplied for this run were 7-day click, 1-day engaged view, and 1-day view.

Order IDs, time-zone settings, Events Manager diagnostics, and Test Events details were unavailable. Reconcile the first seven complete days after the fix and allow the attribution window to close before judging the totals.

With Ryze, pull TikTok purchases, GA4 source data, and Shopify orders for those seven days and compare the ratio with the earlier 0.40. [Connect Ryze AI](https://www.get-ryze.ai/?utm_source=github&utm_medium=skill&utm_campaign=ryze-ai-agent-tiktok-ads-mcp&utm_content=example_recheck_tracking)
