
from pathlib import Path
from tempfile import TemporaryDirectory
from database import temporary_database_path
from agent import OpsLedgerAgent
from seed_data import seed_database


if __name__ == "__main__":

    with temporary_database_path() as db_path:

        seed_database(db_path)

        agent = OpsLedgerAgent(db_path)

        messages = [
            "I want a refund",
            "ORD-1001",
            "How much will I get?",
            "What about ORD-1002?",
            "What is the restocking fee for Enterprise customers?",
            "Refund ORD-1028",
            "What is the capital of Mars?",
            "How long does express delivery take?"
        ]

        for message in messages:

            print(f"\nUSER: {message}")
            print(f"\nAGENT: {agent.reply(message)}")
            print("-" * 60)
