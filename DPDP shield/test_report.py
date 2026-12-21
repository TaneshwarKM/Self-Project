import unittest

from shield import (
    mask_personal_info,
    mask_personal_info_with_report,
)


class TestMaskingReport(unittest.TestCase):

    def test_email_and_phone_counts(self):
        message = "Email test@example.com or call 98765 43210"

        masked, report = mask_personal_info_with_report(message)

        self.assertEqual(masked, "Email [EMAIL] or call [PHONE]")
        self.assertEqual(report["EMAIL"], 1)
        self.assertEqual(report["PHONE"], 1)

    def test_two_emails(self):
        message = "test@example.com and demo@example.org"

        masked, report = mask_personal_info_with_report(message)

        self.assertEqual(masked, "[EMAIL] and [EMAIL]")
        self.assertEqual(report["EMAIL"], 2)

    def test_no_matches(self):
        masked, report = mask_personal_info_with_report("Hello there.")

        self.assertEqual(masked, "Hello there.")
        self.assertTrue(all(count == 0 for count in report.values()))

    def test_original_function_still_works(self):
        self.assertEqual(
            mask_personal_info("Email test@example.com"),
            "Email [EMAIL]"
        )


if __name__ == "__main__":
    unittest.main()