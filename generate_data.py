import random
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd


# Reproducible synthetic data for teh demo.
random.seed(42)

DB_PATH = Path("trading_funnel.db")
TOTAL_VISITORS = 10_000

CHANNELS = {
    "Google Ads": 0.40,
    "Organic Search": 0.35,
    "Affiliate": 0.25,
}

START_DATE = datetime(2026, 10, 1)

def generate_data():
    events = []
    client_counter = 0

    for visitor_id in range(1, TOTAL_VISITORS + 1):
        channel = random.choices(
            list(CHANNELS.keys()),
            weights=list(CHANNELS.values()),
        )[0]

        # Each visitor has a unique anonymous ID.
        visitor = f"visitor_{visitor_id:05d}"

        visit_time = START_DATE + timedelta(
            days=random.randint(0, 29),
            minutes=random.randint(0, 1439),
        )

        events.append({
            "event_id": len(events) + 1,
            "visitor_id": visitor,
            "client_id": None,
            "event_name": "visit",
            "event_ts": visit_time.isoformat(),
            "channel": channel,
        })

        # 12% of visitors register
        if random.random() <0.12:
            client_counter +=1
            client_id = f"client_{client_counter:05d}"

            registration_time = visit_time + timedelta(
                hours=random.randint(1, 48)
            )

            events.append({
                "event_id": len(events) + 1,
                "visitor_id": visitor,
                "client_id": client_id,
                "event_name": "registration",
                "event_ts": registration_time.isoformat(),
                "channel": channel,
            })

            # 60% of registrants verify
            if random.random() < 0.60:
                verification_time = registration_time + timedelta(
                    hours=random.randint(1, 72)
                )

                events.append({
                    "event_id": len(events) + 1,
                    "visitor_id": visitor,
                    "client_id": client_id,
                    "event_name": "verification",
                    "event_ts": verification_time.isoformat(),
                    "channel": channel,
                })

                # 40% of verified clients fund their account.
                if random.random() < 0.40:
                    funding_time = verification_time + timedelta(
                        hours=random.randint(1, 96)
                    )

                    events.append({
                        "event_id": len(events) + 1,
                        "visitor_id": visitor,
                        "client_id": client_id,
                        "event_name": "funding",
                        "event_ts": funding_time.isoformat(),
                        "channel": channel,
                    })

    return pd.DataFrame(events)

def main():
    df = generate_data()

    with sqlite3.connect(DB_PATH) as conn:
        df.to_sql(
            "raw_events",
            conn,
            if_exists="replace",
            index=False,
            )


    # Verification - TEST 1 
    print(f"Database created: {DB_PATH}")
    print(f"Total events: {len(df):,}")
    print(f"Unique visitors: {df['visitor_id'].nunique():,}")
    print("\nEvents by type:")
    print(df["event_name"].value_counts())


if __name__ == "__main__":
    main()