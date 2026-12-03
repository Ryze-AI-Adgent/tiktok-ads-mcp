# Expected result

The sample has two complete 14-day periods. Both use the same event, currency, and attribution. The prompt confirms conversion maturity and export coverage.

| Metric | Oct 26–Nov 8 | Nov 9–22 |
|---|---:|---:|
| Spend (USD) | 5,000.00 | 6,000.00 |
| Purchases | 225 | 171 |
| Cost per purchase (USD) | 22.22 | 35.09 |

- CPA rises by 12.87 USD, or 57.9%.
- Group efficiency adds 6.88 USD. Spend mix adds 2.87 USD. New or stopped groups add 3.12 USD.
- Broad demo is the largest within-group driver. Its CPA goes from 20.00 to 25.00 after substituting CPM, then to 31.25 after substituting CTR. Conversion rate stays at 2.50%.
- Site visitors drops from 24% to 10% of account spend while CPA holds at 20.00.
- New audience test has 600.00 USD in spend and an explicit zero for purchases. Report its spend and leave its CPA undefined.
- Read the placement report or change history before assigning a cause to Broad demo.

Run `python -I tests/tiktok-performance-drop/expected.py` to verify the calculation.
