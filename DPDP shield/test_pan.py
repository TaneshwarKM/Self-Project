import unittest

from shield import mask_pan_numbers, mask_personal_info


class TestPanMasking(unittest.TestCase):

    def test_pan_format(self):
        message = "PAN: ABCDE1234F"
        self.assertEqual(mask_pan_numbers(message), "PAN: [PAN]")

    def test_lowercase_pan_format(self):
        message = "PAN: abcde1234f"
        self.assertEqual(mask_pan_numbers(message), "PAN: [PAN]")

    def test_longer_alphanumeric_string(self):
        message = "Reference: XABCDE1234FZ"
        self.assertEqual(mask_pan_numbers(message), message)

    def test_pan_like_text_inside_email(self):
        message = "Email abcde1234f@example.com"
        self.assertEqual(mask_personal_info(message), "Email [EMAIL]")

    def test_all_three_types(self):
        message = "test@example.com, 9876543210, ABCDE1234F"
        expected = "[EMAIL], [PHONE], [PAN]"

        self.assertEqual(mask_personal_info(message), expected)


if __name__ == "__main__":
    unittest.main()