import io
import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

import ai_wallet
import daily_wallet


class TestAIWallet(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        test_db = Path(self.temp_dir.name) / "test_ai_wallet.db"

        db_patch = patch("daily_wallet.DB_PATH", test_db)
        db_patch.start()
        self.addCleanup(db_patch.stop)

        clock_patch = patch(
            "daily_wallet.local_now",
            return_value=datetime(2026, 1, 10, 10, 0, tzinfo=timezone.utc),
        )
        clock_patch.start()
        self.addCleanup(clock_patch.stop)

        output_patch = patch("sys.stdout", new_callable=io.StringIO)
        self.output = output_patch.start()
        self.addCleanup(output_patch.stop)

        daily_wallet.setup_database()

    def test_empty_history(self):
        ai_wallet.show_history()

        self.assertIn("No transactions yet.", self.output.getvalue())

    def test_purchase_is_saved_and_shown_in_history(self):
        daily_wallet.request_purchase("Biscuits", 10000)

        # Reopen the existing database, as the program does on startup.
        daily_wallet.setup_database()

        self.assertEqual(daily_wallet.get_current_spent(), 10000)

        ai_wallet.show_history()
        output = self.output.getvalue()

        self.assertIn("Biscuits", output)
        self.assertIn("SIMULATED_APPROVED", output)

    def test_qwen_suggestion_is_displayed(self):
        response = {
            "message": {
                "content": "Try a packet of oat biscuits."
            }
        }

        with patch("builtins.input", return_value="biscuits"):
            with patch("ai_wallet.urllib.request.urlopen") as mock_open:
                mock_open.return_value.__enter__.return_value.read.return_value = (
                    json.dumps(response).encode("utf-8")
                )

                ai_wallet.get_suggestion()

        self.assertIn("Try a packet of oat biscuits.", self.output.getvalue())


if __name__ == "__main__":
    unittest.main()