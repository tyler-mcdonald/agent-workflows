import importlib.util
import io
import json
import unittest
from contextlib import redirect_stdout
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "read_dispatched_pr", Path(__file__).with_name("read_dispatched_pr.py")
)
rdp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rdp)


class ReadDispatchedPrTest(unittest.TestCase):
    def run_main(self, payload_pr):
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            rdp.main(payload_pr)
        return stdout.getvalue()

    def test_prints_pr_number_as_one_item_list(self):
        self.assertEqual(json.loads(self.run_main("47")), [{"number": 47}])

    def test_rejects_values_that_are_not_pr_numbers(self):
        for payload_pr in ["null", '"47"', "0", "-1", "1.5", "true", "[47]"]:
            with self.subTest(payload_pr=payload_pr):
                with self.assertRaises(SystemExit) as exit:
                    self.run_main(payload_pr)
                self.assertEqual(exit.exception.code, 1)


if __name__ == "__main__":
    unittest.main()
