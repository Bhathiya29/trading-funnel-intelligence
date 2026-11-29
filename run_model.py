import sqlite3
from pathlib import Path

import pandas as pd

DB_PATH = Path("trading_funnel.db")
SQL_PATH = Path("analytics.sql")


def main():
    if not DB_PATH.exists():
        raise FileNotFoundError(
            "Database not found. Run generate_data.py first."
        )

    query = SQL_PATH.read_text(encoding="utf-8")

    with sqlite3.connect(DB_PATH) as conn:
        results = pd.read_sql_query(query, conn)

    print("\nTRADING FUNNEL ANALYTICS")
    print("=" * 55)
    print(results.to_string(index=False))

    # Basic analytical integrity checks.
    clients = results["clients"].tolist()

    assert clients[0] == 10_000, "Visitor count is incorrect"
    assert clients == sorted(clients, reverse=True), (
        "Funnel counts should decrease at each stage"
    )

    assert results["stage"].tolist() == [
        "Visitors",
        "Registrations",
        "Verified",
        "Funded",
    ]

    print("\nAll basic analytical checks passed.")


if __name__ == "__main__":
    main()