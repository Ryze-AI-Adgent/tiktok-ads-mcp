## What changes for the user

One or two sentences: what the check now finds or reports differently.


## Checklist

- [ ] One change per pull request
- [ ] New or changed thresholds have a source (documentation link) or are labelled "rule of thumb"
- [ ] I ran the skill on `tests/` and `expected.md` still matches (or I updated it and explain why); the run is recorded in `tests/<skill>/runs.md` with agent, version and model
- [ ] If `skills/` changed: new version (the same version in `.claude-plugin/plugin.json`, every version field in `.claude-plugin/marketplace.json`, `gemini-extension.json` and `connector/.claude-plugin/plugin.json`) and a line in `CHANGELOG.md`
- [ ] Links in the skill are in `skills/<skill>/references/links.md`; links to GitHub point to the root or `/blob/`, not `/tree/`
- [ ] Every new link to get-ryze.ai has `utm_source`, `utm_medium`, `utm_campaign` and a `utm_content` not used in any other file
- [ ] No personal data in sample files
