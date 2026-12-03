# TikTok Ads MCP and Claude Skills 1.1.0

- Four skills cover account audits, creative fatigue, rising CPA, and TikTok Pixel and Events API tracking.
- Run the checks on exports or pull fresh data through Ryze. Schedule recurring checks where the connector is available.
- The audit and fatigue checks support specific account changes when the matching tool is available and the user confirms the exact change.
- See the sample reports in `examples/` and the [changelog](CHANGELOG.md).

## Upgrade

- **Claude Code.** Run `/plugin marketplace update tiktok-ads-skills`, then update the plugin in `/plugin`.
- **Claude.ai or Claude Desktop.** Upload the new skill ZIPs under **Customize → Skills**.
- **Terminal.** Run `npx skills update` for installations made with the skills CLI, or `gemini extensions update tiktok-ads-skills` for the Gemini extension.
