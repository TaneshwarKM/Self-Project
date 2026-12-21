import unittest

from shield import mask_phone_numbers


class TestPhoneThreeGroups(unittest.TestCase):

    def test_spaces(self):
        self.assertEqual(
            mask_phone_numbers("Call 987 654 3210"),
            "Call [PHONE]"
        )

    def test_hyphens(self):
        self.assertEqual(
            mask_phone_numbers("Call 987-654-3210"),
            "Call [PHONE]"
        )

    def test_country_code(self):
        self.assertEqual(
            mask_phone_numbers("Call +91 987 654 3210"),
            "Call [PHONE]"
        )

    def test_old_format_still_works(self):
        self.assertEqual(
            mask_phone_numbers("Call 98765 43210"),
            "Call [PHONE]"
        )

    def test_long_unbroken_number_is_not_matched(self):
        self.assertEqual(
            mask_phone_numbers("Reference 987654321012"),
            "Reference 987654321012"
        )


if __name__ == "__main__":
    unittest.main()