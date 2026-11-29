
import sqlite3
import unittest

import pandas as pd

from validate import run_checks


class TradingFunnelTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        with sqlite3.connect("trading_funnel.db") as conn:
            cls.funnel = pd.read_sql_query(
                open("analytics.sql", encoding="utf-8").read(),
                conn,
            )

    def test_visitor_count(self):
        self.assertEqual(
            int(self.funnel.iloc[0]["clients"]),
            10000,
        )

    def test_funnel_stages(self):
        self.assertEqual(
            self.funnel["stage"].tolist(),
            ["Visitors", "Registrations", "Verified", "Funded"],
        )

    def test_funnel_counts_decrease(self):
        counts = self.funnel["clients"].tolist()
        self.assertEqual(counts, sorted(counts, reverse=True))

    def test_conversion_rates_are_valid(self):
        rates = self.funnel["conversion_from_visitor_pct"]
        self.assertTrue(rates.between(0, 100).all())

    def test_data_quality(self):
        results = run_checks()
        self.assertTrue(
            all(count == 0 for count in results.values()),
            results,
        )


if __name__ == "__main__":
    unittest.main()
