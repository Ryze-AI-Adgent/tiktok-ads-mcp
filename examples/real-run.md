# TikTok Ads audit on sample data

Cost per purchase rose from **41.42 to 52.64 USD** against a target of 40.00. Start with **Broad - UGC**. Its landing page view rate fell from 85.0% to 40.0% while its destination click-through rate held at 1.00%.

## Scorecard

| Metric | Oct 26-Nov 8, 2026 | Nov 9-22, 2026 |
|---|---:|---:|
| Spend (USD) | 7,000.00 | 7,370.00 |
| Impressions | 860,000 | 892,500 |
| Destination clicks | 9,300 | 9,625 |
| Landing page views | 7,880 | 6,904 |
| Purchases | 169 | 140 |
| Cost per purchase (USD) | 41.42 | 52.64 |

Purchase attribution supplied with the sample was 7-day click, 1-day engaged view, and 1-day view. Click-through rate equals destination clicks divided by impressions. Load rate equals landing page views divided by destination clicks. Cost per purchase equals spend divided by purchases.

## What to check first

| Ad group | Evidence | Recent spend (USD) | Next step |
|---|---|---:|---|
| Broad - UGC | 2,380 of 2,800 clicks recorded a load before, compared with 1,100 of 2,750 after. Click purchases per recorded load held near 2%. | 2,100.00 | Open the destination URL in TikTok’s in-app browser and verify that the load event fires. Recheck the load rate after the fix. |
| Interest - Beauty lovers | 12 purchases at 93.33 each, 2.33 times target. Site visitors 30d had 28 at 25.00 and reached at least 95% of its budget on all 14 days. | 1,120.00 | Verify comparable goals, tracking, maturity, and room under the spend cap. If they hold, test a transfer of up to 5.00 a day, 10% of the smaller reported budget. Compare CPA after conversions mature. |
| Interest - Skincare, Pangle | Pangle’s spend share rose from 10.0% to 46.4%. CPA was 65.00 on 10 purchases, compared with 37.50 on 20 TikTok purchases. | 650.00 | Check the click and view split by placement. If the gap holds, test a TikTok-only comparison. |
| Lookalike - Purchasers 2% | 280.00 spent, 262 landing page views, and zero recorded purchases against 7 expected at target. | 280.00 | Check the Purchase event, learning status, and conversion lag before deciding whether to pause. |

These rows account for **4,150.00 USD in observed spend**. That is the amount covered by the proposed checks, including the conditional pause review.

- **Broad - Spark creators.** View or engaged-view credit accounts for 24 of 40 purchases. Blended CPA is 42.00 and click-only CPA is 105.00. Verify against store orders before making a budget decision. The 1,680.00 in spend sits outside the action total.
- **Interest - Wellness test.** 90.00 in spend with zero results means 2.25 expected purchases at target. Review the group and wait for more data.
- **Margin.** The supplied 62% gross margin less 17% variable costs gives a 45% contribution margin. If the reported purchase value is net revenue, break-even ROAS is 2.22 and break-even CPA is 45.00 at the reported order value.

Settings screenshots, change history, weekly ad frequency, placement-level attribution, and order data were unavailable. The export date and conversion maturity were also unknown.

With Ryze, pull the next seven complete days for Broad - UGC and recheck its load rate when that field is available. [Connect Ryze AI](https://www.get-ryze.ai/?utm_source=github&utm_medium=skill&utm_campaign=ryze-ai-agent-tiktok-ads-mcp&utm_content=example_recheck_audit)
