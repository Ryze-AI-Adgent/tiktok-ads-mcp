<!-- ryze-readme-header-v7 -->

<p align="center">
  <a href="https://www.get-ryze.ai/?utm_source=github&amp;utm_medium=readme&amp;utm_campaign=ryze-ai-agent-tiktok-ads-mcp&amp;utm_content=readme_logo">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="assets/ryze-wordmark-dark.png">
      <img alt="Ryze AI" src="assets/ryze-wordmark-light.png" width="270">
    </picture>
  </a>
</p>

<h1 align="center">Ryze AI - TikTok Ads MCP and Claude Skills</h1>

<p align="center">Compare TikTok Pixel and Events API purchase receipts with shop orders for the same dates. Five Claude skills cover event tracking, spend audits, creative fatigue, performance drops, and Spark Ads authorizations.</p>

<p align="center"><a href="#workflow-preview">Workflow preview</a> · <a href="#try-the-csv-example">Try the CSV example</a> · <a href="#related-ryze-repositories">Related repositories</a> · <a href="#license">License</a></p>

<p align="center">
  <a href="https://www.get-ryze.ai/?utm_source=github&amp;utm_medium=readme&amp;utm_campaign=ryze-ai-agent-tiktok-ads-mcp&amp;utm_content=readme_badge"><img alt="Ryze AI" src="https://img.shields.io/badge/Ryze_AI-FF6B35"></a>
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-16a34a"></a>
  <a href="https://agentskills.io/"><img alt="Agent Skills" src="https://img.shields.io/badge/Agent_Skills-SKILL.md-6b7280"></a>
</p>

## Workflow preview

<p align="center"><img src="assets/features/skill-and-ryze.gif" width="1280" height="640" alt="Ryze AI - TikTok Ads MCP and Claude Skills workflow comparison"></p>

| Capability | Without [Ryze](https://www.get-ryze.ai/) | With [Ryze](https://www.get-ryze.ai/) |
| --- | :---: | :---: |
| Review TikTok spend and performance from available evidence | ✅ | ✅ |
| Compare pixel and Events API purchase receipts with shop orders | ✅ | ✅ |
| Pull authorized TikTok Ads performance for selected dates in chat | ❌ | ✅ |
| Bring authorized GA4 or Shopify evidence into the same check without a file upload | ❌ | ✅ |

These skills review TikTok Ads and conversion evidence from exports without Ryze. [Connect Ryze](https://help.get-ryze.ai/claude/connect) to save time pulling performance data from a connected TikTok Ads account.

## Install the Claude skills

**Claude Code from a local checkout or extracted ZIP.** Open Claude Code in the package root and run these commands. The marketplace and plugin names match the release manifests.

```text
/plugin marketplace add .
/plugin install tiktok-ads@tiktok-ads-skills
```

Open a new chat and try the matching skill with the [sample files and example prompts](examples/README.md). If you have access to the GitHub repository, add it with `/plugin marketplace add Ryze-AI-Adgent/ryze-ai-agent-tiktok-ads-mcp` and install the same plugin ID. [Claude Code marketplace guide](https://code.claude.com/docs/en/plugins/create-marketplace)

**Claude.ai or Claude Desktop.** If your client supports Skills and code execution, upload one skill ZIP under Customize → Skills. Each ZIP contains the skill folder, its SKILL.md, and any references. Find the example CSVs in the source ZIP.

## Try the CSV example

From the extracted source directory, run the command below with Python 3.8 or later. It uses synthetic CSVs and the Python standard library.

```sh
python examples/quickstart.py examples/data/tiktok-events-manager-purchase.csv examples/data/shop-orders-daily.csv --split 2026-11-10
```

Expected excerpt

```text
2026-11-10 to 2026-11-22 | 13 matched days | 375 browser | 590 server | 605 orders | 1.60 receipts/order
```

Use the same event source, time zone, Purchase definition, and set of shops throughout. The example counts missing or partial days as incomplete and leaves them out of the comparison. If raw receipts per order rise, check which source and dates account for the increase. Confirm event IDs in Test Events and compare attributed conversions separately. [Platform documentation](https://ads.tiktok.com/resources/help/article/test-tiktok-pixel-events-video-walkthrough?lang=en)

## Skills

| Skill | Ask Claude | What you get |
|---|---|---|
| [TikTok Ads audit](skills/tiktok-ads-audit/SKILL.md) | “Audit my TikTok ads.” | Ad groups and placements to check first, ranked by spend |
| [Creative fatigue](skills/tiktok-creative-fatigue/SKILL.md) | “Which ads should I replace?” | Ads to rotate, audiences to widen, and ads to watch |
| [Performance drop](skills/tiktok-performance-drop/SKILL.md) | “Why did my cost per purchase rise?” | The ad groups and changes in CPM, clicks, conversion rate, and spend mix that explain the rise |
| [Pixel and Events API check](skills/tiktok-pixel-events-api-check/SKILL.md) | “Why does TikTok show more purchases than Shopify?” | Likely double counting, tracking breaks, and missing TikTok traffic in GA4 |
| [TikTok Spark Ads authorization review](skills/tiktok-spark-ads-authorization/SKILL.md) | "Which Spark posts need permission renewal before this flight?" | Post-by-post status and authorization gaps |

## Connect live data through [Ryze](https://www.get-ryze.ai/)

This repository includes Claude skills and configuration for an MCP endpoint hosted separately by [Ryze](https://www.get-ryze.ai/). Connect the ad account under Workspace Settings → Integrations in [Ryze](https://www.get-ryze.ai/) and complete platform OAuth. In Claude Code, install `ryze-connector@tiktok-ads-skills` from the same marketplace, then complete [Ryze](https://www.get-ryze.ai/) OAuth in `/mcp`. In Claude.ai or Claude Desktop, add the hosted endpoint as a custom connector where your account supports it. [Ryze setup](https://www.get-ryze.ai/tiktok-ads-mcp?utm_source=github&utm_medium=readme&utm_campaign=ryze-ai-agent-tiktok-ads-mcp&utm_content=readme_platform_setup) · [Plan terms](https://www.get-ryze.ai/pricing?utm_source=github&utm_medium=readme&utm_campaign=ryze-ai-agent-tiktok-ads-mcp&utm_content=readme_plan_terms)

The connected workspace and its permissions determine which tools and fields you can use. Provide exports or redacted screenshots for any missing inputs. The local example tests CSV analysis. Test sign-in and live reads separately in a connected workspace. The audit and creative fatigue skills cover specific edits that require explicit approval. Set write and delete tools to Needs approval. The tracking and authorization reviews only read data. [Connector configuration](connector/README.md)

## Contributing

If you report an incorrect result, include a synthetic or redacted example. See [CONTRIBUTING.md](.github/CONTRIBUTING.md).

## Related [Ryze](https://www.get-ryze.ai/) repositories

- [Ryze AI - Conversion Tracking Claude Skills for Google Ads, Meta Ads, and GA4](https://github.com/Ryze-AI-Adgent/ryze-ai-agent-conversion-tracking-skills): Claude skills to audit conversion counts, reconcile order IDs and gate checkout tracking changes from exports.
- [Ryze AI - Google Ads Claude Skills for Audits, Search Terms, Smart Bidding, Performance Max, and Budget Pacing](https://github.com/Ryze-AI-Adgent/ryze-ai-agent-google-ads-skills): Google Ads Claude skills by [Ryze AI](https://www.get-ryze.ai/) for account audits, search terms, Smart Bidding, and Performance Max.
- [Ryze AI - Paid Media Reporting Starter for Google, Meta, and LinkedIn Ads](https://github.com/Ryze-AI-Adgent/ryze-ai-agent-paid-media-reporting-starter): Paid media reporting starter by [Ryze AI](https://www.get-ryze.ai/) for weekly Google Ads, Meta Ads, and LinkedIn Ads reports from CSV.

## License

[MIT](LICENSE)

See [NOTICE](NOTICE) for credits.

---

<p align="center"><a href="https://www.get-ryze.ai/">Ryze AI</a> · <a href="https://help.get-ryze.ai/">Help Center</a></p>
