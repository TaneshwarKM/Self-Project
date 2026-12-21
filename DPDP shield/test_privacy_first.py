import unittest

from shield import mask_personal_info


class TestPrivacyFirst(unittest.TestCase):

    def test_labeled_aadhaar_like_number(self):
        self.assertEqual(
            mask_personal_info("Aadhaar: 2345 6789 0123"),
            "Aadhaar: [AADHAAR]"
        )

    def test_unlabeled_twelve_digit_number(self):
        self.assertEqual(
            mask_personal_info("Number: 234567890123"),
            "Number: [AADHAAR]"
        )

    def test_order_reference_is_also_masked(self):
        self.assertEqual(
            mask_personal_info("Order reference: 234567890123"),
            "Order reference: [AADHAAR]"
        )

    def test_longer_unbroken_number(self):
        self.assertEqual(
            mask_personal_info("Reference: 2345678901234"),
            "Reference: 2345678901234"
        )


if __name__ == "__main__":
    unittest.main()