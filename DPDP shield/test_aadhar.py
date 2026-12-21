import unittest

from shield import mask_aadhaar_numbers, mask_personal_info


class TestAadhaarMasking(unittest.TestCase):

    def test_number_with_spaces(self):
        message = "Aadhaar: 2345 6789 0123"
        self.assertEqual(mask_aadhaar_numbers(message), "Aadhaar: [AADHAAR]")

    def test_number_with_hyphens(self):
        message = "Aadhaar: 2345-6789-0123"
        self.assertEqual(mask_aadhaar_numbers(message), "Aadhaar: [AADHAAR]")

    def test_number_without_spaces(self):
        message = "Aadhaar: 234567890123"
        self.assertEqual(mask_aadhaar_numbers(message), "Aadhaar: [AADHAAR]")

    def test_longer_digit_sequence(self):
        message = "Reference: 123456789012345"
        self.assertEqual(mask_aadhaar_numbers(message), message)

    def test_multiple_types(self):
        message = "PAN ABCDE1234F, Aadhaar 2345 6789 0123, phone 9876543210"
        expected = "PAN [PAN], Aadhaar [AADHAAR], phone [PHONE]"

        self.assertEqual(mask_personal_info(message), expected)


if __name__ == "__main__":
    unittest.main()