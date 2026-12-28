import io
import sqlite3
import tempfile
import unittest
from contextlib import closing
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

import daily_wallet


class TestDailyWallet(unittest.TestCase):
    def setUp(self):
        # Create a temporary database for each test.
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.test_db = Path(self.temp_dir.name) / "test_wallet.db"

        db_patch = patch("daily_wallet.DB_PATH", self.test_db)
        db_patch.start()
        self.addCleanup(db_patch.stop)

        # Keep the test output readable.
        output_patch = patch("sys.stdout", new_callable=io.StringIO)
        output_patch.start()
        self.addCleanup(output_patch.stop)

        # Use a fixed date so the tests do not depend on today's date.
        self.today = datetime(
            2026, 1, 10, 10, 0, tzinfo=timezone.utc
        )
        clock_patch = patch("daily_wallet.local_now", return_value=self.today)
        self.clock = clock_patch.start()
        self.addCleanup(clock_patch.stop)

        daily_wallet.setup_database()

    def statuses(self):
        with closing(sqlite3.connect(self.test_db)) as conn:
            rows = conn.execute(
                "SELECT status FROM transactions ORDER BY id"
            ).fetchall()

        return [row[0] for row in rows]

    def test_auto_approval_at_threshold(self):
        with patch(
            "builtins.input",
            side_effect=AssertionError("Unexpected approval prompt")
        ):
            daily_wallet.request_purchase("Book", 50000)

        self.assertEqual(daily_wallet.get_current_spent(), 50000)
        self.assertEqual(self.statuses(), ["SIMULATED_APPROVED"])

    def test_approval_above_threshold(self):
        with patch("builtins.input", return_value="yes"):
            daily_wallet.request_purchase("Headphones", 70000)

        self.assertEqual(daily_wallet.get_current_spent(), 70000)
        self.assertEqual(self.statuses(), ["SIMULATED_APPROVED"])

    def test_decline_does_not_increase_spending(self):
        with patch("builtins.input", return_value="no"):
            daily_wallet.request_purchase("Headphones", 70000)

        self.assertEqual(daily_wallet.get_current_spent(), 0)
        self.assertEqual(self.statuses(), ["DECLINED"])

    def test_daily_limit_blocks(self):
        daily_wallet.request_purchase("First", 40000)
        daily_wallet.request_purchase("Second", 40000)
        daily_wallet.request_purchase("Third", 30000)

        self.assertEqual(daily_wallet.get_current_spent(), 80000)
        self.assertEqual(self.statuses()[-1], "BLOCKED")

    def test_exact_daily_limit_allowed(self):
        daily_wallet.request_purchase("Notebook", 30000)

        with patch("builtins.input", return_value="yes"):
            daily_wallet.request_purchase("Headphones", 70000)

        self.assertEqual(daily_wallet.get_current_spent(), 100000)
        self.assertEqual(self.statuses()[-1], "SIMULATED_APPROVED")

    def test_database_remembers_spending(self):
        daily_wallet.request_purchase("Notebook", 30000)

        # Open the existing database again.
        daily_wallet.setup_database()

        self.assertEqual(daily_wallet.get_current_spent(), 30000)
        self.assertEqual(self.statuses(), ["SIMULATED_APPROVED"])

    def test_new_date_has_fresh_limit(self):
        daily_wallet.request_purchase("Notebook", 30000)

        # Move the test clock forward one day.
        self.clock.return_value = self.today + timedelta(days=1)

        self.assertEqual(daily_wallet.get_current_spent(), 0)

        daily_wallet.request_purchase("Book", 40000)

        self.assertEqual(daily_wallet.get_current_spent(), 40000)
        self.assertEqual(len(self.statuses()), 2)

    def test_limit_rechecked_after_approval(self):
        def approve_after_another_purchase(prompt):
            # Simulate another purchase occurring while approval is pending.
            daily_wallet.request_purchase("Other item", 50000)
            return "yes"

        with patch(
            "builtins.input",
            side_effect=approve_after_another_purchase
        ):
            daily_wallet.request_purchase("Headphones", 70000)

        self.assertEqual(daily_wallet.get_current_spent(), 50000)
        self.assertEqual(
            self.statuses(),
            ["SIMULATED_APPROVED", "BLOCKED"]
        )

    def test_invalid_amounts_not_recorded(self):
        for amount in (0, -100, "300", True):
            daily_wallet.request_purchase("Invalid", amount)

        self.assertEqual(daily_wallet.get_current_spent(), 0)
        self.assertEqual(self.statuses(), [])


if __name__ == "__main__":
    unittest.main()