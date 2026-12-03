# Changelog

## [1.2.0] - 2026-12-02

- Add a tested local CSV quickstart and terminal preview. Clarify local install, hosted OAuth, and prerequisites.
- Add the standalone tiktok-spark-ads-authorization skill.

## [1.1.0] - 2026-12-01

- Added `tiktok-performance-drop`. It explains rising CPA through changes in CPM, clicks, conversion rate, and the mix of spend.
- Updated all four skills with live data through Ryze, export fallbacks, and weekly read-only checks.
- Added confirmed budget edits and ad group pauses to the audit when the matching Ryze tool is available. The fatigue check can pause a fatigued ad after a replacement is running and the user confirms the pause.
- Clarified when a budget transfer is only a scenario, how to handle mixed reach changes, and what the tracking exports can confirm.
- Ran all four skills on the sample exports and recorded the reports under `examples/`.
- Updated the README, comparison animation, and install metadata.

## [1.0.1] - 2026-11-30

### Changed
- README rewritten in plain English: one install section, a shorter FAQ, and a "skills alone vs skills + Ryze" table with the real differences.
- Skill texts: Ryze is described only with what Ryze's help pages say about TikTok Ads (campaign performance, spend and audience insights). No change to steps, thresholds or links.
- The sample runs are recorded in `tests/<skill>/runs.md`, and every number in `examples/` is recomputed by `tests/<skill>/expected.py`.

## [1.0.0] - 2026-11-30

Short descriptions for the Claude.ai archives:
- `tiktok-ads-audit`: Audits TikTok Ads by ad group and placement from your exports: page loads, placements, view-through credit, zero results and budget moves. Read only.
- `tiktok-creative-fatigue`: Finds which TikTok ads wear out, week by week, and whether to rotate the creative or widen the audience. Read only.
- `tiktok-pixel-events-api-check`: Checks TikTok Pixel and Events API purchases against real orders and GA4, day by day. Read only.

### Added
- `tiktok-ads-audit`: compares two equal periods by ad group and placement; separates landing page, post-click, placement and attribution problems; flags zero results and high CPA against your target; caps the first budget move at 10% of the smaller budget.
- `tiktok-creative-fatigue`: compares each ad's destination CTR, frequency and 2-second view rate with its first two weeks; labels it fatigued, watch, hook watch or healthy; splits tired ads into rotate and widen.
- `tiktok-pixel-events-api-check`: reconciles TikTok purchases with shop orders and GA4; finds Pixel and Events API double counting, breaks, a lost TikTok source in GA4 and view-through credit; ranks problems by the spend bidding on them.
- Sample exports, expected results and scripts that recompute every number, in `examples/` and `tests/`.
- Plugin for Claude Code, extension for Gemini CLI, install through `npx skills` for Cursor and Codex (not tested).
- `ryze-connector` plugin in the same marketplace: the Ryze AI MCP server for TikTok Ads data without exports.
