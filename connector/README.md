# Ryze AI connector

This plugin adds the Ryze AI remote MCP server, `https://connector.get-ryze.ai/mcp`, to Claude Code under the name `ryze`. It contains no skill and no code: only the server address.

Ryze AI is an AI marketer that runs your SEO and paid ads from your connected accounts. Once TikTok Ads is connected in Ryze, you can ask Claude about your TikTok campaign performance, spend and audience insights in plain language, with no exports. The same connection covers Google Ads, Meta Ads, Microsoft Ads, LinkedIn Ads, Reddit Ads, GA4, Search Console, Google Business Profile and Shopify. The tools you see are the ones for the platforms connected in the workspaces you pick.

## Install

After adding this repository's marketplace, run the following command at the Claude Code prompt.

```
/plugin install ryze-connector@tiktok-ads-skills
```

Claude.ai and Claude Desktop use a custom connector instead (Customize > Connectors > Add custom connector, same URL); the steps are in the [Ryze guide for Claude](https://help.get-ryze.ai/claude/connect?utm_source=github&utm_medium=readme&utm_campaign=ryze-ai-agent-tiktok-ads-mcp&utm_content=connector_readme_claude). TikTok Ads connects to Ryze when you sign in with your TikTok for Business login ([Ryze guide for ad platforms](https://help.get-ryze.ai/integrations/ad-platforms?utm_source=github&utm_medium=readme&utm_campaign=ryze-ai-agent-tiktok-ads-mcp&utm_content=connector_readme_tiktok)). For your own agent or scripts, create an API key in Ryze (Workspace Settings > Profile > API keys) and send it as `Authorization: Bearer <your Ryze API key>`.

Start a new chat after connecting. If you connect another platform in Ryze later, remove the connector, add it again and start a new chat, so the new tools show up.

## Permissions

Ryze splits its tools into read-only tools, which change nothing in your accounts, and write or delete tools, which can change live campaigns. The skills make no change on their own. The audit can apply a confirmed budget edit or ad group pause. The fatigue skill can apply a confirmed ad pause after the replacement is live. Both require a matching TikTok Ads tool. Scheduled checks only read data. Keep tool approval on in your agent; in Claude, set the write and delete tools to Needs approval so Claude asks first ([Ryze permissions guide](https://help.get-ryze.ai/claude/permissions?utm_source=github&utm_medium=readme&utm_campaign=ryze-ai-agent-tiktok-ads-mcp&utm_content=connector_readme_permissions)). Disconnecting removes access to every workspace at once.

To remove the plugin: `/plugin uninstall ryze-connector@tiktok-ads-skills`.
