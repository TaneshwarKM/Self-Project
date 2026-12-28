import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path


DB_PATH = Path(__file__).resolve().parent / "simulated_daily_wallet.db"

# Amounts are stored in paise: 100 paise = ₹1.
AUTO_LIMIT = 50000       # ₹500 per purchase
DAILY_LIMIT = 100000     # ₹1,000 per day


def format_amount(amount_paise):
    return f"₹{amount_paise // 100}.{amount_paise % 100:02d}"


def local_now():
    return datetime.now().astimezone()


def setup_database():
    with closing(sqlite3.connect(DB_PATH, timeout=10)) as conn:
        with conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    local_date TEXT NOT NULL,
                    item TEXT NOT NULL,
                    amount_paise INTEGER NOT NULL CHECK (amount_paise > 0),
                    status TEXT NOT NULL,
                    reason TEXT NOT NULL
                )
            """)


def spent_for_date(conn, day):
    row = conn.execute(
        """
        SELECT COALESCE(SUM(amount_paise), 0)
        FROM transactions
        WHERE local_date = ? AND status = 'SIMULATED_APPROVED'
        """,
        (day,),
    ).fetchone()

    return row[0]


def get_current_spent():
    with closing(sqlite3.connect(DB_PATH, timeout=10)) as conn:
        today = local_now().date().isoformat()
        return spent_for_date(conn, today)


def request_purchase(item, amount_paise):
    if not isinstance(item, str) or not item.strip():
        print("BLOCKED: Enter an item name.")
        return

    if type(amount_paise) is not int or not 0 < amount_paise <= 2**63 - 1:
        print("BLOCKED: Amount must be a positive integer of paise.")
        return

    print("\n------------------------------")
    print(f"Item: {item}")
    print(f"Price: {format_amount(amount_paise)}")

    spent_before = get_current_spent()
    print(f"Already simulated today: {format_amount(spent_before)}")

    human_approved = False

    # Don't hold a database lock while waiting for the user.
    if amount_paise > AUTO_LIMIT and spent_before + amount_paise <= DAILY_LIMIT:
        print("HUMAN APPROVAL REQUIRED.")
        answer = input("Approve this simulated purchase? (yes/no): ")
        human_approved = answer.strip().lower() == "yes"

    with closing(sqlite3.connect(DB_PATH, timeout=10)) as conn:
        with conn:
            # Check the limit and save the decision together.
            conn.execute("BEGIN IMMEDIATE")

            now = local_now()
            day = now.date().isoformat()
            spent = spent_for_date(conn, day)

            if spent + amount_paise > DAILY_LIMIT:
                status = "BLOCKED"
                reason = "Exceeds the daily simulation limit."

            elif amount_paise > AUTO_LIMIT and not human_approved:
                status = "DECLINED"
                reason = "Human approval was not given."

            else:
                status = "SIMULATED_APPROVED"

                if amount_paise > AUTO_LIMIT:
                    reason = "Approved by the user."
                else:
                    reason = "Within the automatic approval limit."

            conn.execute(
                """
                INSERT INTO transactions
                    (timestamp, local_date, item, amount_paise, status, reason)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    now.isoformat(timespec="seconds"),
                    day,
                    item,
                    amount_paise,
                    status,
                    reason,
                ),
            )

            if status == "SIMULATED_APPROVED":
                spent += amount_paise

    print(f"{status}: {reason}")
    print(f"Simulated amount spent on {day}: {format_amount(spent)}")
    print(f"Remaining today: {format_amount(DAILY_LIMIT - spent)}")


def main():
    setup_database()

    print("=== Agent Wallet: Daily Limit Simulation ===")
    print("No real payment will be made.")
    print("Automatic approval limit: ₹500 per purchase")
    print("Daily limit: ₹1,000, based on this computer's local date")
    print(f"Database: {DB_PATH}")

    request_purchase("Notebook", 30000)       # ₹300
    request_purchase("Headphones", 70000)     # ₹700
    request_purchase("Monitor", 120000)       # ₹1,200

    print("\n=== Simulation finished ===")


if __name__ == "__main__":
    try:
        main()
    except sqlite3.Error as error:
        print(f"\nDatabase error: {error}")
        print("Simulation stopped. No real payment was attempted.")