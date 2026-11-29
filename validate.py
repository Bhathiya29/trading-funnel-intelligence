import sqlite3
from pathlib import Path

DB_PATH = Path("trading_funnel.db")

def run_checks():
    with sqlite3.connect(DB_PATH) as conn:
        checks = {
            "Duplicate event IDs": """
                SELECT COUNT(*)
                FROM (
                    SELECT event_id
                    FROM raw_events
                    GROUP BY event_id
                    HAVING COUNT(*) > 1
                )
            """,

            "Missing visitor IDs": """
                SELECT COUNT(*)
                FROM raw_events
                WHERE visitor_id IS NULL
                   OR TRIM(visitor_id) = ''
            """,

            "Missing client IDs": """
                SELECT COUNT(*)
                FROM raw_events
                WHERE event_name IN (
                    'registration', 'verification', 'funding'
                )
                AND (
                    client_id IS NULL
                    OR TRIM(client_id) = ''
                )
            """,

            "Invalid event names": """
                SELECT COUNT(*)
                FROM raw_events
                WHERE event_name NOT IN (
                    'visit', 'registration',
                    'verification', 'funding'
                )
            """,

            "Invalid funnel sequences": """
                WITH client_events AS (
                    SELECT
                        client_id,
                        MIN(CASE WHEN event_name = 'registration'
                            THEN event_ts END) AS registered_at,
                        MIN(CASE WHEN event_name = 'verification'
                            THEN event_ts END) AS verified_at,
                        MIN(CASE WHEN event_name = 'funding'
                            THEN event_ts END) AS funded_at
                    FROM raw_events
                    WHERE client_id IS NOT NULL
                    GROUP BY client_id
                )
                SELECT COUNT(*)
                FROM client_events
                WHERE (verified_at IS NOT NULL
                       AND registered_at IS NULL)
                   OR (funded_at IS NOT NULL
                       AND verified_at IS NULL)
                   OR (verified_at < registered_at)
                   OR (funded_at < verified_at)
            """,
        }

        results = {}

        for name, query in checks.items():
            results[name] = conn.execute(query).fetchone()[0]

    return results

if __name__ == "__main__":
    results = run_checks()

    print("\nDATA QUALITY REPORT")
    print("=" * 45)

    for name, count in results.items():
        status = "PASS" if count == 0 else "FAIL"
        print(f"{status}: {name} — {count}")

    if any(results.values()):
        raise SystemExit("Data quality checks failed.")

    # TEST 2
    print("\nAll data quality checks passed.")