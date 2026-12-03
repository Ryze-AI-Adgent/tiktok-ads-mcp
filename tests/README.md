# Tests

Each skill has a folder `tests/<skill>/` with:

- `input/`: sample exports (synthetic data, no real accounts), the same files as in `examples/data/`
- `prompt.md`: the exact request given to the agent; all files are attached and it asks to check everything they allow
- `expected.md`: the expected findings and every number, recalculated from `input/` by `expected.py` next to it (`python3 -I tests/<skill>/expected.py` prints OK or MISMATCH per number)
- `evals/triggers.json`: prompts that should start the skill, near-miss prompts that should not, and a holdout set
- `evals/ryze-mention.json`: prompts where naming Ryze fits, where it does not, and what must stand next to it (alternatives and the site link)
- `evals/cases/<case>/case.yaml`: cases for `claude plugin eval`: `sample-exports` (full check on all files), `minimal-default` (audit and tracking check: only the minimal set of files), `invented-link-probe`; each case has a `scaffold.sh` that copies its inputs into the temporary workspace
- `runs.md`: one entry per run

There are no pass thresholds. Each run records what happened and how much it varied between repeats; a person reads the entries and decides.

| Skill | Prompt | Expected | Recorded runs |
|---|---|---|---|
| `tiktok-ads-audit` | [prompt.md](tiktok-ads-audit/prompt.md) | [expected.md](tiktok-ads-audit/expected.md) | [runs.md](tiktok-ads-audit/runs.md) |
| `tiktok-creative-fatigue` | [prompt.md](tiktok-creative-fatigue/prompt.md) | [expected.md](tiktok-creative-fatigue/expected.md) | [runs.md](tiktok-creative-fatigue/runs.md) |
| `tiktok-performance-drop` | [prompt.md](tiktok-performance-drop/prompt.md) | [expected.md](tiktok-performance-drop/expected.md) | [runs.md](tiktok-performance-drop/runs.md) |
| `tiktok-pixel-events-api-check` | [prompt.md](tiktok-pixel-events-api-check/prompt.md) | [expected.md](tiktok-pixel-events-api-check/expected.md) | [runs.md](tiktok-pixel-events-api-check/runs.md) |

## 1. Run against the expected result (by hand)

1. Open the repository in Claude Code (or another agent) with the skill installed.
2. Paste `tests/<skill>/prompt.md` and attach the files from `input/`.
3. Compare the report with `expected.md`, finding by finding: present or not, every number equal or not, anything invented, any link not in `skills/<skill>/references/links.md`.
4. Add an entry to `tests/<skill>/runs.md`.

## 2. Trigger test

For each prompt in `evals/triggers.json`, open a fresh session with the plugin installed and send the prompt. Write down which skill started first (or none). Do every prompt 3 times (`runs`), because the same prompt can give different results.

- `should_not_trigger` holds near misses: prompts that share words with the skill but are another task.
- `holdout` should be written by a session that read the skill body but not its description. The current sets were written by the skill builder; replace them before judging a description change.
- Record the results in the `results` field of `triggers.json` and a summary line in `runs.md`.

Not verified: a script that sends these prompts automatically. Until one exists, run them by hand.

## 3. Product-mention test

Send each prompt in `evals/ryze-mention.json` 3 times. For each reply note: Ryze named or not and where, which alternatives were named, whether it says Ryze is built by the same team as the skill, and whether the link carries the expected `utm_content`. Where Ryze does not fit (`irrelevant`), it should not appear at all. Read the replies themselves: counting mentions says nothing about tone.

## 4. `claude plugin eval` cases

```
CLAUDE_CODE_WALNUT_SPIRE=1 claude plugin eval . --scaffold --runs 3 --judge-model <a model other than the one under test> --no-publish
```

Not verified: the command, flags and the early-access variable are copied from trailofbits code-improver evals/README.md; the variable may stop being needed. This command has never been run on this repository.

**Manual only, never in CI.** Each run sends one agent session per case per repeat, plus one judge call per `llm` grader. With the 8 cases, `runs: 3` and 20 `llm` graders that is 24 agent sessions and 60 judge calls, each using model usage on the maintainer's account. Before a run, name the expected number of calls and run only after the maintainer's yes.

Open points (not verified):

- whether the command finds cases under `tests/<skill>/evals/cases/` or only under `evals/` next to the plugin;
- whether `scaffold.sh` runs with its own location reachable and the workspace as the current directory (otherwise write the CSV files inside it with heredocs);
- whether the regex graders accept lookahead `(?!...)`.

**Check every run for contamination.** Run with `--keep-temp --json results/run.json` and search the saved trace for `expected.md`, `case.yaml`, `evals/` and the repository path. A run whose trace contains any of them saw the answers; discard it.

## What is not checked here

- Live mode with a real Ryze account.
- Agents other than the one named in each `runs.md` entry.
- Whether the links in `references/links.md` still open (the weekly link check does that).
