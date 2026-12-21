import unittest

from shield import mask_phone_numbers


class TestPhoneMasking(unittest.TestCase):

    def test_number_without_spaces(self):
        message = "Call 9876543210"
        self.assertEqual(mask_phone_numbers(message), "Call [PHONE]")

    def test_number_with_space(self):
        message = "Call 98765 43210"
        self.assertEqual(mask_phone_numbers(message), "Call [PHONE]")

    def test_number_with_country_code(self):
        message = "Call +91-9876543210"
        self.assertEqual(mask_phone_numbers(message), "Call [PHONE]")

    def test_two_numbers(self):
        message = "Call 9876543210 or 98765 43210"
        self.assertEqual(mask_phone_numbers(message), "Call [PHONE] or [PHONE]")

    def test_message_without_number(self):
        message = "Hello, how are you?"
        self.assertEqual(mask_phone_numbers(message), message)

    def test_longer_digit_sequence(self):
        message = "Reference: 198765432101"
        self.assertEqual(mask_phone_numbers(message), message)


if __name__ == "__main__":
    unittest.main()