import unittest

from shield import mask_phone_numbers


class TestPhoneSpacing(unittest.TestCase):

    def test_phone_with_two_spaces(self):
        self.assertEqual(
            mask_phone_numbers("Call 98 765 43210"),
            "Call [PHONE]"
        )

    def test_phone_with_country_code(self):
        self.assertEqual(
            mask_phone_numbers("Call +91 98 765 43210"),
            "Call [PHONE]"
        )

    def test_phone_with_hyphens(self):
        self.assertEqual(
            mask_phone_numbers("Call 98-765-43210"),
            "Call [PHONE]"
        )

    def test_existing_format(self):
        self.assertEqual(
            mask_phone_numbers("Call 98765 43210"),
            "Call [PHONE]"
        )


if __name__ == "__main__":
    unittest.main()