import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import agent_wallet


class TestAgentWallet(unittest.TestCase):
    def setUp(self):
        # Use a temporary file instead of your real simulation history.
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.history_file = Path(self.temp_dir.name) / "test_history.jsonl"

        history_patch = patch(
            "agent_wallet.HISTORY_FILE",
            self.history_file
        )
        history_patch.start()
        self.addCleanup(history_patch.stop)

        # Keep the test output readable.
        output_patch = patch("sys.stdout", new_callable=io.StringIO)
        output_patch.start()
        self.addCleanup(output_patch.stop)

        self.wallet = agent_wallet.AgentWallet()

    def read_saved_history(self):
        with self.history_file.open("r", encoding="utf-8") as file:
            return [json.loads(line) for line in file]

    def test_automatic_approval_at_500_rupees(self):
        with patch("builtins.input", side_effect=AssertionError(
            "Human approval should not be requested."
        )):
            self.wallet.request_purchase("Book", 50000)

        self.assertEqual(self.wallet.session_spent, 50000)
        self.assertEqual(self.wallet.transactions[0]["status"], "APPROVED")

    def test_human_approval_above_500_rupees(self):
        with patch("builtins.input", return_value="yes"):
            self.wallet.request_purchase("Headphones", 70000)

        self.assertEqual(self.wallet.session_spent, 70000)
        self.assertEqual(self.wallet.transactions[0]["status"], "APPROVED")
        self.assertEqual(
            self.wallet.transactions[0]["reason"],
            "Approved by the user."
        )

    def test_human_declines_purchase(self):
        with patch("builtins.input", return_value="no"):
            self.wallet.request_purchase("Headphones", 70000)

        self.assertEqual(self.wallet.session_spent, 0)
        self.assertEqual(self.wallet.transactions[0]["status"], "DECLINED")

    def test_hard_limit_blocks_purchase(self):
        self.wallet.request_purchase("Item A", 40000)
        self.wallet.request_purchase("Item B", 40000)

        # ₹300 is below the automatic threshold, but would exceed
        # the ₹1,000 session limit after the first two purchases.
        self.wallet.request_purchase("Item C", 30000)

        self.assertEqual(self.wallet.session_spent, 80000)
        self.assertEqual(self.wallet.transactions[2]["status"], "BLOCKED")

    def test_purchase_exactly_at_session_limit(self):
        self.wallet.request_purchase("Notebook", 30000)

        with patch("builtins.input", return_value="yes"):
            self.wallet.request_purchase("Headphones", 70000)

        self.assertEqual(self.wallet.session_spent, 100000)
        self.assertEqual(self.wallet.transactions[1]["status"], "APPROVED")

    def test_invalid_amounts_are_not_recorded(self):
        self.wallet.request_purchase("Zero", 0)
        self.wallet.request_purchase("Negative", -100)
        self.wallet.request_purchase("Text amount", "300")

        self.assertEqual(self.wallet.session_spent, 0)
        self.assertEqual(self.wallet.transactions, [])
        self.assertFalse(self.history_file.exists())

    def test_history_is_saved_across_wallet_instances(self):
        self.wallet.request_purchase("First item", 10000)

        second_wallet = agent_wallet.AgentWallet()
        second_wallet.request_purchase("Second item", 20000)

        saved = self.read_saved_history()

        self.assertEqual(len(saved), 2)
        self.assertEqual(saved[0]["item"], "First item")
        self.assertEqual(saved[1]["item"], "Second item")

        # This confirms the current limitation: spending resets
        # for a new wallet instance, even though history is saved.
        self.assertEqual(second_wallet.session_spent, 20000)


if __name__ == "__main__":
    unittest.main()