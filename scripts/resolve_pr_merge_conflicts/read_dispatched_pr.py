#!/usr/bin/env python3
import json
import sys


def main(payload_pr):
    """Print the dispatched PR as a one-item list, or fail if it isn't a PR number."""
    pr = json.loads(payload_pr)
    if type(pr) is not int or pr < 1:
        print(f"::error::client_payload.pr must be a PR number, got {payload_pr}")
        sys.exit(1)
    print(json.dumps([{"number": pr}]))


if __name__ == "__main__":
    main(sys.argv[1])
