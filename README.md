# Agent Workflows

Reusable workflows to run agents in GitHub Actions. 

## handle-review

Tag `@claude` on PR comments, review summaries, or inline review comments to run the [`handle-pr-review`](https://github.com/tyler-mcdonald/skills/tree/main/handle-pr-review) agent skill. 

### How to use this workflow

Set the `CLAUDE_CODE_OAUTH_TOKEN` in your repository
```bash
gh secret set CLAUDE_CODE_OAUTH_TOKEN --repo <owner>/<repo>
```

Add this to the calling repo at `.github/workflows/handle-review.yml`
```yaml
name: Handle review

on:
  issue_comment:
    types: [created]
  pull_request_review:
    types: [submitted]
  pull_request_review_comment:
    types: [created]

jobs:
  handle-review:
    permissions:
      contents: write
      pull-requests: write
      issues: write
      id-token: write
    uses: tyler-mcdonald/agent-workflows/.github/workflows/handle-review.yml@main
    secrets:
      CLAUDE_CODE_OAUTH_TOKEN: ${{ secrets.CLAUDE_CODE_OAUTH_TOKEN }}
```

### Optional settings

Pass inputs under `with:` and secrets under `secrets:`.

| Name | Kind | Default | Description |
| --- | --- | --- | --- |
| `model` | input | `claude-opus-5-5` | Model the agent runs on |
| `agent_instructions_repo` | input | none | Repo (`owner/name`) to load user-level agent instructions from, like a global `CLAUDE.md` |
| `agent_instructions_path` | input | `claude/CLAUDE.md` | Path of the instructions file in `agent_instructions_repo` |
| `AGENT_INSTRUCTIONS_REPO_TOKEN` | secret | `github.token` | Token with read access to `agent_instructions_repo`, if it's private |

## resolve-pr-merge-conflicts

After the `main` branch changes, this workflow will check for any PRs with merge conflicts and run the [`sync-branch`](https://github.com/tyler-mcdonald/skills/tree/main/sync-branch) skill. It doesn't run on draft PRs.

### How to use this workflow

Set the `CLAUDE_CODE_OAUTH_TOKEN` in your repository
```bash
gh secret set CLAUDE_CODE_OAUTH_TOKEN --repo <owner>/<repo>
```

Add this to the calling repo at `.github/workflows/resolve-pr-merge-conflicts.yml`
```yaml
name: Resolve PR merge conflicts

on:
  push:
    branches: [main]
  pull_request:
    types: [ready_for_review]
  repository_dispatch:
    types: [resolve-pr-merge-conflicts]

jobs:
  resolve-pr-merge-conflicts:
    permissions:
      contents: write
      pull-requests: write
      id-token: write
    uses: tyler-mcdonald/agent-workflows/.github/workflows/resolve-pr-merge-conflicts.yml@main
    secrets:
      CLAUDE_CODE_OAUTH_TOKEN: ${{ secrets.CLAUDE_CODE_OAUTH_TOKEN }}
```

The Claude Code action rejects `push` events, so the agent can't run on one. Instead, a push to `main` only finds the conflicting PRs and sends a `resolve-pr-merge-conflicts` dispatch event for each one. The `repository_dispatch` trigger runs the sync for each of those PRs.

To sync one PR by hand, send the dispatch event with its number:

```bash
gh api repos/<owner>/<repo>/dispatches \
  -f event_type=resolve-pr-merge-conflicts \
  -F "client_payload[pr]=<pr-number>"
```

### Optional settings

Same as [`handle-review`](#optional-settings), but `model` defaults to `claude-sonnet-5-5`.
