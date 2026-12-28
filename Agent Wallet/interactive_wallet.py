import re
import sqlite3
import tempfile
from pathlib import Path

import daily_wallet


def read_price():
    while True:
        price = input("Enter the price in rupees (e.g. 299.50): ").strip()

        if not re.fullmatch(r"[0-9]{1,7}(\.[0-9]{1,2})?", price):
            print("Please enter a valid price, such as 299 or 299.50.")
            continue

        parts = price.split(".")
        rupees = int(parts[0])
        paise = int(parts[1].ljust(2, "0")) if len(parts) == 2 else 0
        amount = rupees * 100 + paise

        if amount <= 0:
            print("The price must be greater than zero.")
            continue

        return amount


def main():
    # This database exists only while the program is running.
    with tempfile.TemporaryDirectory() as temp_dir:
        daily_wallet.DB_PATH = Path(temp_dir) / "interactive_wallet.db"
        daily_wallet.setup_database()

        print("\n=== Agent Wallet: Interactive Simulation ===")
        print("No real purchases or payments will be made.")
        print("This session starts with a fresh ₹1,000 daily limit.")
        print("Its history will be deleted when you exit.")

        while True:
            print("\n1. Request a purchase")
            print("2. Check remaining limit")
            print("3. Exit")

            choice = input("Choose an option (1–3): ").strip()

            if choice == "1":
                item = input("Enter the item name: ").strip()

                if not item:
                    print("Please enter an item name.")
                    continue

                amount = read_price()
                daily_wallet.request_purchase(item, amount)

            elif choice == "2":
                spent = daily_wallet.get_current_spent()
                remaining = daily_wallet.DAILY_LIMIT - spent

                print(f"Simulated spending: {daily_wallet.format_amount(spent)}")
                print(f"Remaining today: {daily_wallet.format_amount(remaining)}")

            elif choice == "3":
                print("Goodbye! No real payments were made.")
                break

            else:
                print("Please choose 1, 2, or 3.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nSimulation stopped. No real payment was made.")
    except sqlite3.Error as error:
        print(f"\nDatabase error: {error}")
        print("Simulation stopped. No real payment was attempted.")