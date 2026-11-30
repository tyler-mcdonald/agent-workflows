#!/usr/bin/env python3
import json
import subprocess
import sys
import time

RETRIES = 3
RETRY_DELAY_SECONDS = 15


def list_open_prs(repo):
    """Open PRs as dicts with number, isDraft, isCrossRepository and mergeable."""
    cmd = [
        "gh", "pr", "list",
        "--repo", repo,
        "--state", "open",
        "--limit", "50",
        "--json", "number,isDraft,isCrossRepository,mergeable",
    ]
    result = subprocess.run(cmd, check=True, capture_output=True, text=True)
    return json.loads(result.stdout)


def ready_same_repo_prs(repo):
    return [
        pr for pr in list_open_prs(repo)
        if not pr["isDraft"] and not pr["isCrossRepository"]
    ]


def is_unknown(pr):
    return pr["mergeable"] == "UNKNOWN"


def fetch_prs_with_known_mergeability(repo):
    """PRs with GitHub's mergeability settled, retrying while any is still unknown."""
    prs = ready_same_repo_prs(repo)
    for _ in range(RETRIES):
        if not any(is_unknown(pr) for pr in prs):
            break
        time.sleep(RETRY_DELAY_SECONDS)
        prs = ready_same_repo_prs(repo)
    return prs


def conflicting_prs(prs):
    unknown = [pr["number"] for pr in prs if is_unknown(pr)]
    if unknown:
        print(f"Mergeability still unknown, skipping PRs: {unknown}", file=sys.stderr)
    return [{"number": pr["number"]} for pr in prs if pr["mergeable"] == "CONFLICTING"]


if __name__ == "__main__":
    repo = sys.argv[1]
    json.dump(conflicting_prs(fetch_prs_with_known_mergeability(repo)), sys.stdout)
    print()
