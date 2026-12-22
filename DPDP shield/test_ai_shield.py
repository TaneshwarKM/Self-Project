import unittest
from types import SimpleNamespace

from ai_shield import mask_with_ai
from shield import mask_personal_info


class FakeNLP:
    """
    A small stand-in for the AI model.

    It lets us test the masking code with predictable detections,
    without depending on what the real model happens to find.
    """

    def __init__(self, names):
        self.names = names

    def __call__(self, message):
        entities = []
        search_from = 0

        for name in self.names:
            start = message.find(name, search_from)

            if start == -1:
                raise ValueError(f"Test name not found: {name}")

            end = start + len(name)

            entities.append(
                SimpleNamespace(
                    text=name,
                    label_="PERSON",
                    start_char=start,
                    end_char=end,
                )
            )

            search_from = end

        return SimpleNamespace(ents=entities)


class TestAIShield(unittest.TestCase):

    def test_one_detected_name(self):
        message = "Priya Sharma sent a message."
        nlp = FakeNLP(["Priya Sharma"])

        masked, report, names = mask_with_ai(message, nlp)

        self.assertEqual(masked, "[NAME] sent a message.")
        self.assertEqual(names, ["Priya Sharma"])

    def test_two_detected_names(self):
        message = "Priya Sharma met Rahul Mehta."
        nlp = FakeNLP(["Priya Sharma", "Rahul Mehta"])

        masked, report, names = mask_with_ai(message, nlp)

        self.assertEqual(masked, "[NAME] met [NAME].")
        self.assertEqual(names, ["Priya Sharma", "Rahul Mehta"])

    def test_existing_email_and_phone_rules_still_work(self):
        message = "Email priya@example.com or call 98765 43210."
        nlp = FakeNLP([])

        masked, report, names = mask_with_ai(message, nlp)

        self.assertEqual(masked, "Email [EMAIL] or call [PHONE].")
        self.assertEqual(report["EMAIL"], 1)
        self.assertEqual(report["PHONE"], 1)

    def test_no_ai_detections_uses_existing_rules(self):
        message = "Contact test@example.com."
        nlp = FakeNLP([])

        masked, report, names = mask_with_ai(message, nlp)

        self.assertEqual(masked, mask_personal_info(message))
        self.assertEqual(names, [])

    def test_missed_name_remains_visible(self):
        # Simulate a model that fails to detect Rahul.
        message = "Rahul sent a message."
        nlp = FakeNLP([])

        masked, report, names = mask_with_ai(message, nlp)

        self.assertEqual(masked, "Rahul sent a message.")
        self.assertEqual(names, [])


if __name__ == "__main__":
    unittest.main()