# TikTok Ads audit: setup checklist

Use this list only in the settings review, or when the user asks "what else should I check". Mark each item **applies**, **does not apply** or **unknown**, with the evidence you saw (a column, a screenshot, the user's words). Never score it, never call an item a failure because a feature is not used, and never state that a feature is available in the user's market: TikTok changes availability often.

The list of items is adapted from the TikTok control catalog of the `ads-tiktok` skill in AgriciDaniel/claude-ads (MIT, see NOTICE). The wording and the "applies / unknown" rule are ours.

## Measurement

| Item | What to look at | Evidence that settles it |
|---|---|---|
| TikTok Pixel on the site | Events Manager shows the pixel with recent page views and the result event | Events Manager screenshot |
| Events API next to the Pixel | Server events listed for the result event | Events Manager screenshot; for counts against real orders use `tiktok-pixel-events-api-check` |
| Deduplication | Pixel and Events API send the same event name and the same `event_id` | Test Events screenshot of one test purchase, or the developer's word with the field name |
| Click ID kept on the landing page | the destination URL still carries `ttclid` after redirects | the URL after clicking an ad preview |
| UTM tags on ad URLs | `utm_source` and `utm_medium` on every ad, so GA4 can credit TikTok | ad settings, or the GA4 source / medium export |
| Attribution windows | click, engaged-view and view windows per ad group, and whether reports use the same windows | ad group settings |

## Structure and bidding

| Item | What to look at |
|---|---|
| Campaign structure | how many ad groups share one budget and goal; very small ad groups split the learning |
| Smart+ campaigns | whether Smart+ is used; if its report has no ad group rows, say which checks ran at campaign level |
| Optimization event | ad groups bid on the event the business pays for, not on clicks or add-to-cart |
| Bid strategy | cost cap or maximum delivery, and whether a cap stops delivery |
| Budget | daily budget against the target CPA (rule of thumb: a daily budget below a few times the CPA gets few results per day) |
| Learning status | ad groups still learning, or stuck, after recent edits |
| Placements | TikTok only or automatic placements (Pangle and other apps); compare them with the delivery mix screen |
| Dayparting | whether ads run only at set hours, and why |
| Search Ads | whether search placement is on, and its own results |

## Creative

| Item | What to look at |
|---|---|
| Vertical video | 9:16 video for in-feed placements |
| Native look | content that looks like TikTok posts rather than TV ads |
| Hook | what the first 2 to 3 seconds show; use the 2-second view rate from `tiktok-creative-fatigue` as an early sign |
| Spark Ads | whether organic posts are boosted as Spark Ads; compare Spark and non-Spark ads only within their own group |
| Creative volume | how many new ads each ad group gets per month, against how fast they wear out |
| Sound | sound on, music licensed for ads |
| Safe zone | text and buttons stay clear of the TikTok interface |
| Call to action | a CTA button that matches the landing page |
| Captions | captions that name the product and the offer |

## Shop

| Item | What to look at |
|---|---|
| TikTok Shop | whether the store sells through TikTok Shop |
| Video Shopping Ads and GMV Max | whether Shop campaigns use them; judge them on their own reports |

The audit thresholds live in `SKILL.md`, Step 5. Nothing in this list adds a threshold.
