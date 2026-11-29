import re
import os
import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st

from validate import run_checks

DB_PATH = Path("trading_funnel.db")

st.set_page_config(
    page_title="Trading Funnel Intelligence",
    page_icon="📊",
    layout="wide",
)


@st.cache_data
def load_data():
    with sqlite3.connect(DB_PATH) as conn:
        funnel = pd.read_sql_query(
            Path("analytics.sql").read_text(encoding="utf-8"),
            conn,
        )

        channels = pd.read_sql_query(
            """
            SELECT
                channel,
                COUNT(DISTINCT visitor_id) AS visitors,
                COUNT(DISTINCT CASE
                    WHEN event_name = 'registration'
                    THEN client_id END
                ) AS registrations,
                COUNT(DISTINCT CASE
                    WHEN event_name = 'verification'
                    THEN client_id END
                ) AS verified,
                COUNT(DISTINCT CASE
                    WHEN event_name = 'funding'
                    THEN client_id END
                ) AS funded
            FROM raw_events
            GROUP BY channel
            ORDER BY visitors DESC
            """,
            conn,
        )

    return funnel, channels


def generate_commentary(funnel, channels):
    """
    This is where we use a LLM for intelligence.
    Otherwise, we produce a transparent, deterministic fallback.
    """

    registrations = int(
        funnel.loc[funnel["stage"] == "Registrations", "clients"].iloc[0]
    )
    verified = int(
        funnel.loc[funnel["stage"] == "Verified", "clients"].iloc[0]
    )
    funded = int(
        funnel.loc[funnel["stage"] == "Funded", "clients"].iloc[0]
    )
    visitors = int(
        funnel.loc[funnel["stage"] == "Visitors", "clients"].iloc[0]
    )

    registration_rate = registrations / visitors * 100
    verification_rate = verified / registrations * 100
    funding_rate = funded / verified * 100

    facts = {
        "visitors": visitors,
        "registrations": registrations,
        "verified": verified,
        "funded": funded,
        "registration_rate": round(registration_rate, 2),
        "verification_rate": round(verification_rate, 2),
        "funding_rate": round(funding_rate, 2),
    }

    api_key = os.getenv("OPENAI_API_KEY")

    if api_key:
        try:
            from openai import OpenAI

            client = OpenAI(api_key=api_key)

            response = client.responses.create(
                model="gpt-4o-mini",
                # PROMPT DESIGN 
                instructions=(
                    "You are an analytics engineer. "
                    "Explain the verified trading funnel metrics "
                    "to a business stakeholder. "
                    "Use only the supplied numbers. "
                    "Do not claim causation. "
                    "Give one recommended investigation."
                ),
                input=str(facts),
            )

            return response.output_text, "LLM-generated"

        except Exception as exc:
            return (
                f"AI commentary unavailable: {exc}",
                "Fallback required",
            )

    biggest_drop = min(
        [
            ("Registration", registration_rate),
            ("Verification", verification_rate),
            ("Funding", funding_rate),
        ],
        key=lambda item: item[1],
    )

    return (
        f"Of {visitors:,} visitors, {registrations:,} registered "
        f"({registration_rate:.2f}%). "
        f"{verified:,} verified and {funded:,} funded. "
        f"The lowest stage conversion is {biggest_drop[0]} "
        f"at {biggest_drop[1]:.2f}%. "
        "Investigate this stage by acquisition channel before "
        "changing marketing spend.",
        "Rule-based fallback",
    )


st.title("Trading Funnel Intelligence")
st.caption(
    "Synthetic trading funnel data | "
    "Analytics engineering demo"
)

if not DB_PATH.exists():
    st.error("Database not found. Run generate_data.py first.")
    st.stop()

funnel, channels = load_data()

visitors = int(funnel.iloc[0]["clients"])
registrations = int(funnel.iloc[1]["clients"])
verified = int(funnel.iloc[2]["clients"])
funded = int(funnel.iloc[3]["clients"])

registration_rate = registrations / visitors * 100
verification_rate = verified / registrations * 100
funding_rate = funded / verified * 100
overall_rate = funded / visitors * 100

# Key business metrics
col1, col2, col3, col4 = st.columns(4)

col1.metric("Visitors", f"{visitors:,}")
col2.metric("Registrations", f"{registrations:,}")
col3.metric("Funded clients", f"{funded:,}")
col4.metric("Visitor → funded", f"{overall_rate:.2f}%")

st.divider()

left, right = st.columns([1, 1])

with left:
    st.subheader("Conversion funnel")

    funnel_chart = funnel.set_index("stage")[["clients"]]
    st.bar_chart(funnel_chart)

with right:
    st.subheader("Conversion by channel")

    channels["visitor_to_funded_pct"] = (
        channels["funded"] / channels["visitors"] * 100
    ).round(2)

    st.dataframe(
        channels[
            [
                "channel",
                "visitors",
                "registrations",
                "verified",
                "funded",
                "visitor_to_funded_pct",
            ]
        ],
        hide_index=True,
        use_container_width=True,
    )

st.divider()

st.subheader("AI business commentary")

if st.button("Generate insight"):
    commentary, source = generate_commentary(funnel, channels)

    st.info(commentary)
    st.caption(f"Source: {source}")

st.divider()

st.subheader("Data quality")

checks = run_checks()

for name, count in checks.items():
    if count == 0:
        st.success(f"{name}: PASS")
    else:
        st.error(f"{name}: FAIL — {count}")

st.caption(
    "All metrics are calculated from synthetic event data. "
    "No real client or trading data is used."
)