import unittest

from shield import mask_labeled_names, mask_personal_info


class TestNameMasking(unittest.TestCase):

    def test_my_name_is(self):
        self.assertEqual(
            mask_labeled_names("My name is Alex"),
            "My name is [NAME]"
        )

    def test_name_label(self):
        self.assertEqual(
            mask_labeled_names("Name: Alex"),
            "Name: [NAME]"
        )

    def test_name_with_punctuation(self):
        self.assertEqual(
            mask_labeled_names("My name is Alex."),
            "My name is [NAME]."
        )

    def test_name_and_email(self):
        self.assertEqual(
            mask_personal_info(
                "My name is Alex. Email: test@example.com"
            ),
            "My name is [NAME]. Email: [EMAIL]"
        )

    def test_full_name_is_not_supported_yet(self):
        self.assertEqual(
            mask_labeled_names("My name is Alex Smith"),
            "My name is Alex Smith"
        )


if __name__ == "__main__":
    unittest.main()