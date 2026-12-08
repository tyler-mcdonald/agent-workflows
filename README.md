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

## sync-conflicting-prs

When `main` moves, runs the [`sync-branch`](https://github.com/tyler-mcdonald/skills/tree/main/sync-branch) agent skill on every PR that now has merge conflicts with it. If a conflict needs a human decision or the sync fails, it comments on the PR with why.

It only syncs PRs that target `main`, are ready for review, and come from the same repo. Drafts, forks, and PRs stacked on another branch are skipped until they meet those conditions.

### How to use this workflow

Set the `CLAUDE_CODE_OAUTH_TOKEN` in your repository
```bash
gh secret set CLAUDE_CODE_OAUTH_TOKEN --repo <owner>/<repo>
```

Add this to the calling repo at `.github/workflows/sync-conflicting-prs.yml`
```yaml
name: Sync conflicting PRs

on:
  push:
    branches: [main]
  pull_request:
    types: [ready_for_review]

jobs:
  sync-conflicting-prs:
    permissions:
      contents: write
      pull-requests: write
      id-token: write
    uses: tyler-mcdonald/agent-workflows/.github/workflows/sync-conflicting-prs.yml@main
    secrets:
      CLAUDE_CODE_OAUTH_TOKEN: ${{ secrets.CLAUDE_CODE_OAUTH_TOKEN }}
```

### Optional settings

Takes the same [optional settings](#optional-settings) as `handle-review`, except `model` defaults to `claude-sonnet-5-5`.
