import json
import urllib.request
from contextlib import closing
import sqlite3
import tempfile
import urllib.error
import urllib.request
from pathlib import Path

import daily_wallet
from interactive_wallet import read_price


MODEL = "qwen2.5:3b"
OLLAMA_URL = "http://127.0.0.1:11434/api/chat"


def get_suggestion():
    need = input("\nWhat kind of item are you looking for? ").strip()

    if not need:
        print("Please describe what you need.")
        return

    payload = {
        "model": MODEL,
        "stream": False,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are a shopping idea assistant. Suggest one suitable "
                    "item in one or two sentences. Do not claim to know its "
                    "current price or availability. You cannot buy anything."
                ),
            },
            {"role": "user", "content": need},
        ],
    }

    request = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    print("\nAsking Qwen... This may take a moment.")

    try:
        with urllib.request.urlopen(request, timeout=180) as response:
            result = json.loads(response.read().decode("utf-8"))

        suggestion = result["message"]["content"]
        print("\nQwen's suggestion:")
        print(suggestion)
        print("\nThis is an idea, not a verified price or product listing.")
        answer = input(
            "\nWould you like to make a simulated request? (yes/no): "
        ).strip().lower()

        if answer != "yes":
            print("No purchase requested.")
            return

        item = input("Enter the item name: ").strip()

        if not item:
            print("No item entered. Request cancelled.")
            return

        amount = read_price()

        print(f"\nItem: {item}")
        print(f"Price: {daily_wallet.format_amount(amount)}")

        confirm = input(
            "Send this simulated request to the wallet? (yes/no): "
        ).strip().lower()

        if confirm == "yes":
            daily_wallet.request_purchase(item, amount)
        else:
            print("Request cancelled.")

    except (urllib.error.URLError, TimeoutError, OSError) as error:
        print(f"Could not reach Ollama: {error}")
        print("Make sure Ollama is running, then try again.")

    except (KeyError, TypeError, json.JSONDecodeError) as error:
        print(f"Could not read Ollama's response: {error}")

def show_history():
    with closing(sqlite3.connect(daily_wallet.DB_PATH)) as conn:
        rows = conn.execute(
            """
            SELECT item, amount_paise, status, reason
            FROM transactions
            ORDER BY id
            """
        ).fetchall()

    print("\n=== Simulated Transaction History ===")

    if not rows:
        print("No transactions yet.")
        return

    for item, amount, status, reason in rows:
        print(f"\nItem: {item}")
        print(f"Price: {daily_wallet.format_amount(amount)}")
        print(f"Status: {status}")
        print(f"Reason: {reason}")

def main():
    with tempfile.TemporaryDirectory() as temp_dir:
        daily_wallet.DB_PATH = Path(__file__).resolve().parent / "ai_wallet_history.db"
        daily_wallet.setup_database()

        print("\n=== Agent Wallet: AI Simulation ===")
        print("No real purchases or payments will be made.")
        print("The daily simulated limit is ₹1,000.")
        print("History and daily spending are saved between runs.")

        while True:
            print("\n1. Ask Qwen for an item suggestion")
            print("2. Request a simulated purchase")
            print("3. Check remaining limit")
            print("4. View transaction history")
            print("5. Exit")

            choice = input("Choose an option (1–5): ").strip()

            if choice == "1":
                get_suggestion()

            elif choice == "2":
                item = input("Enter the item name: ").strip()

                if not item:
                    print("Please enter an item name.")
                    continue

                amount = read_price()
                daily_wallet.request_purchase(item, amount)

            elif choice == "3":
                spent = daily_wallet.get_current_spent()
                remaining = daily_wallet.DAILY_LIMIT - spent

                print(f"Simulated spending: {daily_wallet.format_amount(spent)}")
                print(f"Remaining today: {daily_wallet.format_amount(remaining)}")

            elif choice == "4":
                show_history()

            elif choice == "5":
                print("Goodbye! No real payments were made.")
                break

            else:
                print("Please choose 1, 2, 3, 4, or 5.")

if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nSimulation stopped. No real payment was made.")
    except sqlite3.Error as error:
        print(f"\nDatabase error: {error}")
        print("Simulation stopped. No real payment was attempted.")