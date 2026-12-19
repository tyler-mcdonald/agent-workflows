#!/usr/bin/env python3
import json
import subprocess
import sys

EVENT_TYPE = "resolve-pr-merge-conflicts"


def dispatch_sync(repo, number):
    subprocess.run(
        [
            "gh", "api", f"repos/{repo}/dispatches",
            "-f", f"event_type={EVENT_TYPE}",
            "-F", f"client_payload[pr]={number}",
        ],
        check=True,
    )


def main(repo, prs_json):
    """Dispatch a sync per PR, keep going past failures, and exit 1 if any failed."""
    failed = False
    for pr in json.loads(prs_json):
        number = pr["number"]
        print(f"Dispatching sync for PR #{number}")
        try:
            dispatch_sync(repo, number)
        except subprocess.CalledProcessError:
            print(f"::error::Failed to dispatch sync for PR #{number}")
            failed = True
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
