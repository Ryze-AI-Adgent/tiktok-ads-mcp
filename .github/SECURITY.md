# Security

## What this repository contains

This repository holds skills (written instructions for an AI agent), reference files, sample data and configuration files. It contains no server code and no telemetry; nothing in it runs on your machine when you use the skill. The only code is the maintainers' checks in `.github/` and `tests/`. The Claude Code plugin and the Gemini CLI extension in this repository contain only the skill, no server. The Ryze connector is hosted by Ryze AI at `https://connector.get-ryze.ai/mcp`.

## How access works

- Export mode: your files go to your AI agent and its model provider, under their terms. Nothing is sent to Ryze.
- Through the Ryze connector: you sign in to Ryze and pick the workspaces the agent may see. Platform data passes through Ryze's server; see the [Ryze privacy policy](https://www.get-ryze.ai/privacy?utm_source=github&utm_medium=readme&utm_campaign=ryze-ai-agent-tiktok-ads-mcp&utm_content=readme_security_privacy).
- **No change on its own.** The audit permits a confirmed budget edit or ad group pause. The fatigue check permits a confirmed ad pause after a replacement is live. Both require a matching tool. Scheduled checks only read data. Set Ryze write and delete tools to **Needs approval** in Claude.

## Supported versions

Only the latest release is supported.

## Reporting a vulnerability

Please do not open a public issue for security problems. Use GitHub's **Report a vulnerability** button on the Security tab of this repository, or contact Ryze AI through [help.get-ryze.ai](https://help.get-ryze.ai/?utm_source=github&utm_medium=readme&utm_campaign=ryze-ai-agent-tiktok-ads-mcp&utm_content=readme_security_help). Describe the issue, the steps to reproduce it, the affected agent and its version, and the skill version.
