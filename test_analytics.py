"""
Unit Tests for Executive Analytics & Record Query Filtering
"""

import unittest
from water_calculator.models import WaterRecord
from water_calculator.calculations import calculate_record
from water_calculator.analytics import compute_analytics, filter_records


class TestAnalyticsAndFiltering(unittest.TestCase):
    def setUp(self):
        self.records = [
            WaterRecord(
                record_id="REC-A",
                date="2026-11-10",
                household_name="Eco Haven",
                household_size=2,
                shower_count=2,
                shower_duration_min=5.0,
                showerhead_type="low_flow",
                flush_count=8,
                toilet_type="ultra_low_flow",
                cooking_drinking_liters=10.0,
            ),
            WaterRecord(
                record_id="REC-B",
                date="2026-11-15",
                household_name="Suburban Greens",
                household_size=4,
                shower_count=4,
                shower_duration_min=12.0,
                showerhead_type="high_pressure",
                flush_count=20,
                toilet_type="standard",
                garden_irrigation_min=30.0,
                irrigation_type="sprinkler",
                cooking_drinking_liters=20.0,
            ),
            WaterRecord(
                record_id="REC-C",
                date="2026-11-20",
                household_name="Urban Loft",
                household_size=1,
                shower_count=1,
                shower_duration_min=8.0,
                showerhead_type="standard",
                flush_count=5,
                toilet_type="dual_flush",
                cooking_drinking_liters=6.0,
            ),
        ]
        for r in self.records:
            calculate_record(r)

    def test_analytics_metrics_computation(self):
        metrics = compute_analytics(self.records)
        self.assertEqual(metrics.total_records, 3)
        self.assertEqual(metrics.unique_households, 3)
        self.assertEqual(metrics.total_population, 7)
        self.assertGreater(metrics.total_daily_liters, 0)
        self.assertGreater(metrics.mean_per_capita_daily_liters, 0)
        self.assertEqual(len(metrics.top_consumers), 3)

    def test_filter_by_keyword(self):
        res = filter_records(self.records, keyword="Haven")
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0].household_name, "Eco Haven")

    def test_filter_by_category(self):
        res = filter_records(self.records, category="Critical Breach")
        self.assertTrue(len(res) >= 1)
        self.assertEqual(res[0].household_name, "Suburban Greens")

    def test_filter_by_date_range(self):
        res = filter_records(self.records, from_date="2026-11-12", to_date="2026-11-18")
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0].record_id, "REC-B")


if __name__ == "__main__":
    unittest.main()
