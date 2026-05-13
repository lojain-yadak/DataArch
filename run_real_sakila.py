"""
Run the Movie Rental Data Warehouse ETL using the real Sakila database.

This helper asks for the MySQL username/password safely, connects to the real
sakila schema, then saves the generated data warehouse CSV files.

Run:
    python run_real_sakila.py

Output:
    output_dw_real/
"""

from __future__ import annotations

import getpass
import sys
from pathlib import Path
from urllib.parse import quote_plus

try:
    from sqlalchemy import create_engine, text
except ModuleNotFoundError:
    print("Missing packages. Please run: pip install -r requirements.txt")
    sys.exit(1)

from etl_design_pseudocode import run_etl


def ask_value(label: str, default: str) -> str:
    value = input(f"{label} [{default}]: ").strip()
    return value if value else default


def build_mysql_url(user: str, password: str, host: str, port: str, database: str) -> str:
    safe_user = quote_plus(user)
    safe_password = quote_plus(password)
    return f"mysql+pymysql://{safe_user}:{safe_password}@{host}:{port}/{database}"


def test_connection(conn: str) -> bool:
    try:
        engine = create_engine(conn, future=True)
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return True
    except Exception as exc:
        print("Connection failed.")
        print(f"Original error: {exc}")
        return False


def main() -> None:
    print("Movie Rental DW - Real Sakila Runner")
    print("This will connect to your local MySQL Sakila database and create real CSV outputs.")
    print("Leave values empty to use the default values shown between brackets.\n")

    host = ask_value("MySQL host", "localhost")
    port = ask_value("MySQL port", "3306")
    user = ask_value("MySQL username", "root")
    password = getpass.getpass("MySQL password: ")
    source_db = ask_value("Source database/schema", "sakila")
    output_dir = Path(ask_value("Output folder", "output_dw_real"))

    source_conn = build_mysql_url(user, password, host, port, source_db)

    print("\nTesting connection to source database...")
    if not test_connection(source_conn):
        print("Please check username, password, host, port, and that the sakila schema exists.")
        sys.exit(1)

    print("Connection successful.")
    print("Running ETL using the real database...\n")
    run_etl(source_conn=source_conn, dw_conn=None, output_dir=output_dir)

    print("\nDone.")
    print(f"Real data warehouse CSV files are inside: {output_dir}")
    print("You can zip this folder and submit it with the report, or send it back here for checking.")


if __name__ == "__main__":
    main()
