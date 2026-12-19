import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

spec = importlib.util.spec_from_file_location(
    "find_conflicting_prs", Path(__file__).with_name("find_conflicting_prs.py")
)
fcp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fcp)


def pr(number, mergeable="CONFLICTING", draft=False, fork=False):
    return {"number": number, "isDraft": draft, "isCrossRepository": fork, "mergeable": mergeable}


def gh_result(prs):
    return subprocess.CompletedProcess([], 0, stdout=json.dumps(prs))


class FindConflictingPrsTest(unittest.TestCase):
    def run_main(self, *responses):
        stdout, stderr = io.StringIO(), io.StringIO()
        with (
            mock.patch.object(fcp.subprocess, "run", side_effect=[gh_result(r) for r in responses]) as run,
            mock.patch.object(fcp.time, "sleep") as sleep,
            redirect_stdout(stdout),
            redirect_stderr(stderr),
        ):
            fcp.main("owner/repo")
        return json.loads(stdout.getvalue()), stderr.getvalue(), run, sleep

    def test_prints_only_conflicting_ready_same_repo_prs(self):
        prs, _, run, sleep = self.run_main([
            pr(1),
            pr(2, mergeable="MERGEABLE"),
            pr(3, draft=True),
            pr(4, fork=True),
        ])
        self.assertEqual(prs, [{"number": 1}])
        self.assertEqual(run.call_count, 1)
        sleep.assert_not_called()

    def test_ignores_unknown_drafts_and_forks_when_deciding_to_retry(self):
        _, _, run, _ = self.run_main([pr(1, "UNKNOWN", draft=True), pr(2, "UNKNOWN", fork=True)])
        self.assertEqual(run.call_count, 1)

    def test_refetches_until_mergeability_is_known(self):
        prs, stderr, run, sleep = self.run_main([pr(1, "UNKNOWN")], [pr(1)])
        self.assertEqual(prs, [{"number": 1}])
        self.assertEqual(run.call_count, 2)
        sleep.assert_called_once_with(fcp.RETRY_DELAY_SECONDS)
        self.assertEqual(stderr, "")

    def test_leaves_out_and_logs_prs_still_unknown_after_retries(self):
        responses = [[pr(1, "UNKNOWN"), pr(2)]] * (fcp.RETRIES + 1)
        prs, stderr, run, sleep = self.run_main(*responses)
        self.assertEqual(prs, [{"number": 2}])
        self.assertEqual(run.call_count, fcp.RETRIES + 1)
        self.assertEqual(sleep.call_count, fcp.RETRIES)
        self.assertIn("[1]", stderr)

    def test_lets_gh_errors_reach_stderr_and_propagate(self):
        script = Path(fcp.__file__)
        code = (
            "import importlib.util,sys;"
            f"s=importlib.util.spec_from_file_location('f',{str(script)!r});"
            "m=importlib.util.module_from_spec(s);s.loader.exec_module(m);"
            "m.list_open_prs('owner/repo')"
        )
        with tempfile.TemporaryDirectory() as bin_dir:
            gh = Path(bin_dir, "gh")
            gh.write_text("#!/bin/sh\necho gh-boom >&2\nexit 3\n")
            gh.chmod(0o755)
            result = subprocess.run(
                [sys.executable, "-c", code],
                env={"PATH": f"{bin_dir}:/usr/bin:/bin"},
                capture_output=True,
                text=True,
            )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("gh-boom", result.stderr)


if __name__ == "__main__":
    unittest.main()
