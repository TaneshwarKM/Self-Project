import unittest

from shield import mask_personal_info, mask_upi_ids


class TestUPIMasking(unittest.TestCase):

    def test_upi_like_id(self):
        self.assertEqual(
            mask_upi_ids("Pay user@bank"),
            "Pay [UPI]"
        )

    def test_upi_with_number(self):
        self.assertEqual(
            mask_upi_ids("Pay 9876543210@bank"),
            "Pay [UPI]"
        )

    def test_sentence_without_upi(self):
        self.assertEqual(
            mask_upi_ids("Hello, how are you?"),
            "Hello, how are you?"
        )

    def test_upi_and_phone(self):
        self.assertEqual(
            mask_personal_info("Pay user@bank or call 98765 43210"),
            "Pay [UPI] or call [PHONE]"
        )

    def test_email_still_masked_as_email(self):
        self.assertEqual(
            mask_personal_info("Email test@example.com"),
            "Email [EMAIL]"
        )


if __name__ == "__main__":
    unittest.main()