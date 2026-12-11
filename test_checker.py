import json
import subprocess
import sys
import unittest
from dataclasses import asdict
from pathlib import Path

from checker import Verdict, check


PROJECT = Path(__file__).resolve().parent
EXAMPLES = PROJECT / "examples"


class CheckerTests(unittest.TestCase):
    def test_examples_through_cli(self):
        return_window = "Customers can return unopened items within 30 days of delivery."
        refund_method = "Refunds go back to the original payment method."
        cases = {
            "supported": [Verdict(return_window, "supported", return_window)],
            "unsupported": [
                Verdict(
                    "Customers can return opened items within 30 days of delivery.",
                    "unsupported",
                    None,
                )
            ],
            "mixed": [
                Verdict(refund_method, "supported", refund_method),
                Verdict("Return shipping is free.", "unsupported", None),
            ],
        }
        for name, expected in cases.items():
            with self.subTest(example=name):
                result = subprocess.run(
                    [
                        sys.executable,
                        str(PROJECT / "checker.py"),
                        str(EXAMPLES / "policy.txt"),
                        str(EXAMPLES / f"{name}.txt"),
                    ],
                    capture_output=True,
                    check=True,
                    encoding="utf-8",
                )
                self.assertEqual(
                    json.loads(result.stdout), [asdict(row) for row in expected]
                )

    def test_matching_keeps_conditions_and_decimal_amounts(self):
        refund_rule = "Refunds are available in the U.S. only for unopened items."
        reference = (
            f"- {refund_rule}\n"
            "- The handling fee is\n"
            "  $2.50.\n"
        )
        answer = (
            "1. Refunds are available in the U.S.\n"
            "2. The handling fee is $2.50\n"
            "3. The handling fee is $25.00.\n"
            f"4. {refund_rule}\n"
        )
        self.assertEqual(
            check(reference, answer),
            [
                Verdict("Refunds are available in the U.S.", "unsupported", None),
                Verdict(
                    "The handling fee is $2.50",
                    "supported",
                    "The handling fee is\n  $2.50.",
                ),
                Verdict("The handling fee is $25.00.", "unsupported", None),
                Verdict(refund_rule, "supported", refund_rule),
            ],
        )


if __name__ == "__main__":
    unittest.main()
