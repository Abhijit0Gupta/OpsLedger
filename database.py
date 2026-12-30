
import os
import hashlib

from pathlib import Path
from contextlib import contextmanager

import psycopg

from psycopg import sql
from psycopg.rows import dict_row
from dotenv import load_dotenv


load_dotenv()

DB_PATH = Path(__file__).parent / "data" / "opsledger.db"


def schema_for(db_path=DB_PATH):

    if Path(db_path).resolve() == DB_PATH.resolve():
        return "opsledger"

    identifier = hashlib.sha256(
        str(Path(db_path).resolve()).encode()
    ).hexdigest()[:24]

    return f"opsledger_demo_{identifier}"


@contextmanager
def get_db(db_path=DB_PATH, initialize=False):

    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise ValueError("DATABASE_URL is not configured.")

    schema = schema_for(db_path)

    with psycopg.connect(
        database_url,
        connect_timeout=10,
        row_factory=dict_row
    ) as conn:

        if initialize:

            conn.execute(
                sql.SQL("CREATE SCHEMA IF NOT EXISTS {}")
                .format(sql.Identifier(schema))
            )

        conn.execute(
            sql.SQL("SET LOCAL search_path TO {}, pg_catalog")
            .format(sql.Identifier(schema))
        )

        yield conn


def init_db(db_path=DB_PATH):

    with get_db(db_path, initialize=True) as conn:

        conn.execute("""
        CREATE TABLE IF NOT EXISTS accounts (
            account_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            tier TEXT NOT NULL CHECK (
                tier IN ('standard', 'premium', 'enterprise')
            ),
            region TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS orders (
            order_id TEXT PRIMARY KEY,
            account_id TEXT NOT NULL,
            product TEXT NOT NULL,
            amount_paise BIGINT NOT NULL
                CHECK (amount_paise > 0),
            order_date TEXT NOT NULL,
            delivery_date TEXT,
            status TEXT NOT NULL,
            defective INTEGER NOT NULL DEFAULT 0,
            fraud_flag INTEGER NOT NULL DEFAULT 0,
            return_condition_ok INTEGER NOT NULL DEFAULT 1,
            customer_notes TEXT DEFAULT '',
            FOREIGN KEY (account_id)
                REFERENCES accounts(account_id)
        );

        CREATE TABLE IF NOT EXISTS shipments (
            shipment_id TEXT PRIMARY KEY,
            order_id TEXT NOT NULL UNIQUE,
            status TEXT NOT NULL,
            FOREIGN KEY (order_id)
                REFERENCES orders(order_id)
        );

        CREATE TABLE IF NOT EXISTS refunds (
            refund_id TEXT PRIMARY KEY,
            order_id TEXT NOT NULL UNIQUE,
            amount_paise BIGINT NOT NULL
                CHECK (amount_paise > 0),
            idempotency_key TEXT NOT NULL UNIQUE,
            created_at TEXT NOT NULL,
            FOREIGN KEY (order_id)
                REFERENCES orders(order_id)
        );

        CREATE TABLE IF NOT EXISTS audit_logs (
            log_id BIGINT GENERATED ALWAYS AS IDENTITY
                PRIMARY KEY,
            order_id TEXT,
            event TEXT NOT NULL,
            details TEXT,
            created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
        );
        """)


def drop_demo_schema(db_path):

    schema = schema_for(db_path)

    if not schema.startswith("opsledger_demo_"):
        raise ValueError("Cannot delete the main database schema.")

    with psycopg.connect(
        os.environ["DATABASE_URL"],
        connect_timeout=10
    ) as conn:

        conn.execute(
            sql.SQL("DROP SCHEMA IF EXISTS {} CASCADE")
            .format(sql.Identifier(schema))
        )


if __name__ == "__main__":

    init_db()

    print("PostgreSQL database initialized successfully.")
    print("Database schema:", schema_for())


from tempfile import TemporaryDirectory


@contextmanager
def temporary_database_path():

    with TemporaryDirectory() as folder:

        db_path = Path(folder) / "test.db"

        try:
            yield db_path
        finally:
            drop_demo_schema(db_path)