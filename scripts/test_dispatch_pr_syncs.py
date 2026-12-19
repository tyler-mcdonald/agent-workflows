import importlib.util
import io
import subprocess
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

spec = importlib.util.spec_from_file_location(
    "dispatch_pr_syncs", Path(__file__).with_name("dispatch_pr_syncs.py")
)
dps = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dps)


def dispatched_prs(run):
    return [call.args[0][-1] for call in run.call_args_list]


class DispatchPrSyncsTest(unittest.TestCase):
    def run_main(self, prs_json, side_effect=None):
        stdout = io.StringIO()
        with (
            mock.patch.object(dps.subprocess, "run", side_effect=side_effect) as run,
            redirect_stdout(stdout),
        ):
            dps.main("owner/repo", prs_json)
        return run, stdout.getvalue()

    def test_dispatches_a_sync_per_pr(self):
        run, _ = self.run_main('[{"number": 1}, {"number": 2}]')
        self.assertEqual(dispatched_prs(run), ["client_payload[pr]=1", "client_payload[pr]=2"])
        self.assertIn("repos/owner/repo/dispatches", run.call_args.args[0])
        self.assertIn(f"event_type={dps.EVENT_TYPE}", run.call_args.args[0])

    def test_keeps_dispatching_after_a_failure_then_exits_1(self):
        failure = subprocess.CalledProcessError(1, "gh")
        stdout = io.StringIO()
        with (
            mock.patch.object(dps.subprocess, "run", side_effect=[failure, None]) as run,
            redirect_stdout(stdout),
            self.assertRaises(SystemExit) as exit,
        ):
            dps.main("owner/repo", '[{"number": 1}, {"number": 2}]')
        self.assertEqual(exit.exception.code, 1)
        self.assertEqual(dispatched_prs(run), ["client_payload[pr]=1", "client_payload[pr]=2"])
        self.assertIn("::error::Failed to dispatch sync for PR #1", stdout.getvalue())


if __name__ == "__main__":
    unittest.main()
