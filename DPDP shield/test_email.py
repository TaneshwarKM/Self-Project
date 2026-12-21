import unittest

from shield import mask_emails, mask_personal_info


class TestEmailMasking(unittest.TestCase):

    def test_email_address(self):
        message = "Email test@example.com"
        self.assertEqual(mask_emails(message), "Email [EMAIL]")

    def test_no_email(self):
        message = "Hello there"
        self.assertEqual(mask_emails(message), message)

    def test_email_and_phone(self):
        message = "Email test@example.com or call 9876543210"
        expected = "Email [EMAIL] or call [PHONE]"

        self.assertEqual(mask_personal_info(message), expected)

    def test_phone_digits_inside_email(self):
        message = "Email user9876543210@example.com"
        self.assertEqual(mask_personal_info(message), "Email [EMAIL]")


if __name__ == "__main__":
    unittest.main()