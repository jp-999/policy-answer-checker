import unittest
from pathlib import Path

from checker import Verdict, check


EXAMPLES = Path(__file__).with_name("examples")


class CheckerTests(unittest.TestCase):
    def test_examples(self):
        reference = (EXAMPLES / "policy.txt").read_text(encoding="utf-8")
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
                answer = (EXAMPLES / f"{name}.txt").read_text(encoding="utf-8")
                self.assertEqual(check(reference, answer), expected)

    def test_matching_keeps_conditions_and_decimal_amounts(self):
        reference = (
            "- Refunds are available only for unopened items.\n"
            "- The handling fee is\n"
            "  $2.50.\n"
        )
        answer = (
            "1. Refunds are available.\n"
            "2. The handling fee is $2.50\n"
            "3. The handling fee is $25.00.\n"
        )
        self.assertEqual(
            check(reference, answer),
            [
                Verdict("Refunds are available.", "unsupported", None),
                Verdict(
                    "The handling fee is $2.50",
                    "supported",
                    "The handling fee is\n  $2.50.",
                ),
                Verdict("The handling fee is $25.00.", "unsupported", None),
            ],
        )


if __name__ == "__main__":
    unittest.main()
