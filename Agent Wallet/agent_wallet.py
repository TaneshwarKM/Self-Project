import json
import sys
import uuid
from datetime import datetime
from pathlib import Path


# The history file will be created beside agent_wallet.py.
HISTORY_FILE = Path(__file__).resolve().parent / "simulation_history.jsonl"


class AgentWallet:
    def __init__(self):
        # Amounts are stored in paise: 100 paise = ₹1.
        self.auto_approval_limit = 50000   # ₹500
        self.session_limit = 100000       # ₹1,000
        self.session_spent = 0

        # A separate ID helps identify transactions from this run.
        self.session_id = uuid.uuid4().hex

        # This list contains transactions from the current run.
        self.transactions = []

    def format_amount(self, amount_paise):
        rupees = amount_paise // 100
        paise = amount_paise % 100
        return f"₹{rupees}.{paise:02d}"

    def record_transaction(self, item, amount_paise, status, reason):
        transaction = {
            "session_id": self.session_id,
            "timestamp": datetime.now().astimezone().isoformat(
                timespec="seconds"
            ),
            "item": item,
            "amount_paise": amount_paise,
            "status": status,
            "reason": reason,
        }

        # Add one JSON record per line without replacing previous records.
        with HISTORY_FILE.open("a", encoding="utf-8") as history_file:
            history_file.write(
                json.dumps(transaction, ensure_ascii=False) + "\n"
            )

        self.transactions.append(transaction)

    def request_purchase(self, item, amount_paise):
        print("\n------------------------------")
        print(f"Item: {item}")

        if type(amount_paise) is not int or amount_paise <= 0:
            print("BLOCKED: The amount must be a positive number of paise.")
            return

        print(f"Price: {self.format_amount(amount_paise)}")
        print(
            f"Already spent this session: "
            f"{self.format_amount(self.session_spent)}"
        )

        # The session limit is a hard limit, even with approval.
        if self.session_spent + amount_paise > self.session_limit:
            reason = "Exceeds the session spending limit."
            self.record_transaction(item, amount_paise, "BLOCKED", reason)
            print(f"BLOCKED: {reason}")
            return

        if amount_paise > self.auto_approval_limit:
            print("HUMAN APPROVAL REQUIRED.")
            decision = input("Approve this simulated purchase? (yes/no): ")

            if decision.strip().lower() != "yes":
                reason = "Human approval was not given."
                self.record_transaction(item, amount_paise, "DECLINED", reason)
                print(f"DECLINED: {reason}")
                return

            reason = "Approved by the user."
        else:
            reason = "Within the automatic approval limit."

        # Record the simulation before updating the session total.
        self.record_transaction(item, amount_paise, "APPROVED", reason)
        self.session_spent += amount_paise

        print("APPROVED: Simulated purchase recorded.")
        print(
            f"Remaining session budget: "
            f"{self.format_amount(self.session_limit - self.session_spent)}"
        )

    def show_history(self):
        print("\n=== Current Session History ===")

        if not self.transactions:
            print("No transactions recorded.")
            return

        for number, transaction in enumerate(self.transactions, start=1):
            amount = self.format_amount(transaction["amount_paise"])

            print(f"\n{number}. {transaction['item']} — {amount}")
            print(f"   Status: {transaction['status']}")
            print(f"   Reason: {transaction['reason']}")

        print(
            f"\nTotal spent this session: "
            f"{self.format_amount(self.session_spent)}"
        )
        print(f"History file: {HISTORY_FILE}")


def main():
    print("=== Agent Wallet: Simulation ===")
    print("No real payments will be made.")
    print("Automatic approval limit: ₹500 per purchase")
    print("Session spending limit: ₹1,000")

    wallet = AgentWallet()

    wallet.request_purchase("Notebook", 30000)       # ₹300
    wallet.request_purchase("Headphones", 70000)     # ₹700
    wallet.request_purchase("Monitor", 120000)       # ₹1,200

    wallet.show_history()

    print("\n=== Simulation finished ===")


if __name__ == "__main__":
    try:
        main()
    except OSError as error:
        print(f"\nCould not write the history file: {error}")
        print("Simulation stopped. Check the file permissions and try again.")
        sys.exit(1)