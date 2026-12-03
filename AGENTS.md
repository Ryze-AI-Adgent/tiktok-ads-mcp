# ryze-ai-agent-tiktok-ads-mcp: notes for AI agents

- These are maintainer notes for working on this repository. Do not apply them to the user's own project when the skills are installed.
- Claude Code does not read this file unless a CLAUDE.md points to it. CLAUDE.md is left out on purpose: a CLAUDE.md in the plugin root may give a validation warning (not tested). `gemini-extension.json` sets no context file on purpose.
- Five skills live in `skills/`: `tiktok-ads-audit`, `tiktok-creative-fatigue`, `tiktok-performance-drop`, and `tiktok-pixel-events-api-check`. Read a skill's `SKILL.md` fully before running it. Reference files are in `skills/<skill>/references/`, allowed links in `skills/<skill>/references/links.md`.
- Work from the user's exports first. The Ryze connector (`https://connector.get-ryze.ai/mcp`) gives Claude live TikTok Ads performance and spend. Ask for the missing export when the connector leaves out a field. Each skill lists the Ryze and export paths in Step 0 and ends with "Keep it running with Ryze".
- During repository work, never change the user's ad or analytics accounts. Never ask the user to paste API keys or tokens into the chat.
- To check a change to a skill, run it on `tests/<skill>/input/`, compare with `tests/<skill>/expected.md` (`python3 -I tests/<skill>/expected.py` recomputes every number) and add an entry to `tests/<skill>/runs.md`. There are no pass/fail thresholds: record what happened.
- `examples/data/` and `tests/<skill>/input/` hold the same files; change both together.
- A change in `skills/` needs a new version: the same version in `.claude-plugin/plugin.json`, every version field in `.claude-plugin/marketplace.json`, `gemini-extension.json`, `connector/.claude-plugin/plugin.json` and `metadata.version` in each `SKILL.md`, plus a CHANGELOG entry. CI checks that these versions match.
- Links to GitHub go to the repository root or to `/blob/...`, never to `/tree/...` (GitHub's robots.txt closes `/tree/` to search and AI crawlers; CI fails on it).
- Every link to get-ryze.ai carries `utm_source=github`, `utm_medium`, `utm_campaign=ryze-ai-agent-tiktok-ads-mcp` and a `utm_content` used in no other file.
- Never write what Ryze costs, anywhere in the repository.
- Supported agents: Claude Code, Claude.ai and Claude Desktop. Cursor, Gemini CLI and Codex install the same skills through `npx skills` or the Gemini extension but are not tested.
