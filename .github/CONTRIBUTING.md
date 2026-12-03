# Contributing

Thank you for helping make these checks more accurate.

## Contributions that help most

1. **Wrong result.** Use the [Wrong result form](https://github.com/Ryze-AI-Adgent/ryze-ai-agent-tiktok-ads-mcp/issues/new?template=wrong-result.yml). Include the agent, model, skill version, prompt, and relevant files. Remove names, emails, and account IDs before attaching an export.
2. **A platform changed its menus or column names.** Open an issue with the ["Platform changed" form](https://github.com/Ryze-AI-Adgent/ryze-ai-agent-tiktok-ads-mcp/issues/new?template=platform-changed.yml) and the new path or a screenshot.
3. **A new check.** Open an issue first and describe the rule and its source (a platform's documentation link, or say it is a rule of thumb).

## What belongs here

A skill in this repository gives its main result from the user's own exports and an AI agent. Ryze AI is named only where it is relevant to the check, next to the export path.

## Pull requests

- Keep each pull request to one change.
- If you change a threshold or a rule, include its source and update `tests/` so the expected result still matches.
- Show how to reproduce example numbers from the sample data and prompt.
- Use the skill's allowed links in reports. Give checked-in examples their own UTM labels.
- A change in `skills/` needs a new version (the same version in `.claude-plugin/plugin.json`, every version field in `.claude-plugin/marketplace.json`, `gemini-extension.json` and `connector/.claude-plugin/plugin.json`) and a line in `CHANGELOG.md`. CI checks that these versions match.
- Links to GitHub point to the repository root or to `/blob/...`, never to `/tree/...`.
- AI-assisted pull requests are welcome if you have run the skill on the sample data yourself and checked the result.

## Releasing (maintainers)

1. Update the version in all manifests and skill metadata. Add a changelog entry.
2. Zip each skill folder as `<skill>.zip`. Include `<skill>/SKILL.md` and its references. Use the same files as the Claude Code plugin.
3. Create the GitHub release from the CHANGELOG entry and attach `<skill>.zip`.

## Running the tests

See [tests/README.md](../tests/README.md). In short: run a skill on `tests/<skill>/input/`, compare with `tests/<skill>/expected.md`, and record the run in `tests/<skill>/runs.md`. The repository checks run locally with `python .github/scripts/validate_repo.py .`.

## Code of conduct

This project follows the [Contributor Covenant](CODE_OF_CONDUCT.md). Issues are answered by the Ryze AI team.

Built and maintained by [Ryze AI](https://www.get-ryze.ai/?utm_source=github&utm_medium=readme&utm_campaign=ryze-ai-agent-tiktok-ads-mcp&utm_content=readme_contributing).
