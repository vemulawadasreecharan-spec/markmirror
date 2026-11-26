"""
Unit Tests for Water Calculations & Benchmarks
"""

import unittest
from water_calculator.models import WaterRecord
from water_calculator.calculations import (
    calculate_record,
    calculate_savings_potential,
    liters_to_gallons,
    gallons_to_liters,
    SHOWER_FLOW_RATES,
    TOILET_FLUSH_VOLUMES,
    FAUCET_FLOW_RATES,
)


class TestWaterCalculations(unittest.TestCase):
    def test_shower_calculation(self):
        # 2 showers * 10 min * 9.5 L/min = 190 L
        rec = WaterRecord(
            record_id="T01",
            date="2026-11-23",
            household_name="Test Shower",
            household_size=2,
            shower_count=2,
            shower_duration_min=10.0,
            showerhead_type="standard",
            flush_count=0,
            faucet_runtime_min=0,
            dishwashing_cycles=0,
            laundry_loads_per_week=0,
            garden_irrigation_min=0,
            cooking_drinking_liters=0,
        )
        calculate_record(rec)
        self.assertAlmostEqual(rec.daily_shower_liters, 190.0)
        self.assertAlmostEqual(rec.total_daily_liters, 190.0)
        self.assertAlmostEqual(rec.per_capita_daily_liters, 95.0)

    def test_toilet_calculation(self):
        # 10 flushes * 5.0 L (dual_flush) = 50 L
        rec = WaterRecord(
            record_id="T02",
            date="2026-11-23",
            household_name="Test Toilet",
            household_size=1,
            shower_count=0,
            flush_count=10,
            toilet_type="dual_flush",
            faucet_runtime_min=0,
            dishwashing_cycles=0,
            laundry_loads_per_week=0,
            garden_irrigation_min=0,
            cooking_drinking_liters=0,
        )
        calculate_record(rec)
        self.assertAlmostEqual(rec.daily_toilet_liters, 50.0)

    def test_faucet_aerator_difference(self):
        # 10 min with aerator = 45 L vs 75 L without
        rec_aerated = WaterRecord(
            record_id="T03A",
            date="2026-11-23",
            household_name="Faucet Aerator",
            household_size=1,
            shower_count=0,
            flush_count=0,
            faucet_runtime_min=10.0,
            faucet_aerator=True,
            dishwashing_cycles=0,
            laundry_loads_per_week=0,
            cooking_drinking_liters=0,
        )
        rec_standard = WaterRecord(
            record_id="T03B",
            date="2026-11-23",
            household_name="Faucet Standard",
            household_size=1,
            shower_count=0,
            flush_count=0,
            faucet_runtime_min=10.0,
            faucet_aerator=False,
            dishwashing_cycles=0,
            laundry_loads_per_week=0,
            cooking_drinking_liters=0,
        )
        calculate_record(rec_aerated)
        calculate_record(rec_standard)
        self.assertAlmostEqual(rec_aerated.daily_faucet_liters, 45.0)
        self.assertAlmostEqual(rec_standard.daily_faucet_liters, 75.0)

    def test_laundry_conversion(self):
        # 7 loads per week of top_load (125 L/load) = 875 L / 7 = 125 L/day
        rec = WaterRecord(
            record_id="T04",
            date="2026-11-23",
            household_name="Test Laundry",
            household_size=2,
            shower_count=0,
            flush_count=0,
            faucet_runtime_min=0,
            dishwashing_cycles=0,
            laundry_loads_per_week=7.0,
            washing_machine_type="top_load",
            cooking_drinking_liters=0,
        )
        calculate_record(rec)
        self.assertAlmostEqual(rec.daily_laundry_liters, 125.0)

    def test_tier_classification_and_warnings(self):
        # Efficient tier (<= 120 L/capita)
        rec_eff = WaterRecord(
            record_id="T05",
            date="2026-11-23",
            household_name="Efficient House",
            household_size=1,
            shower_count=1,
            shower_duration_min=5.0,
            showerhead_type="low_flow",  # 30 L
            flush_count=4,
            toilet_type="ultra_low_flow", # 16 L
            faucet_runtime_min=5.0,
            faucet_aerator=True,         # 22.5 L
            dishwashing_cycles=0,
            laundry_loads_per_week=0,
            garden_irrigation_min=0,
            cooking_drinking_liters=10.0, # Total = 78.5 L
        )
        calculate_record(rec_eff)
        self.assertEqual(rec_eff.efficiency_category, "Efficient")

        # Critical Breach (> 300 L/capita)
        rec_breach = WaterRecord(
            record_id="T06",
            date="2026-11-23",
            household_name="High Consumer",
            household_size=1,
            shower_count=2,
            shower_duration_min=15.0,
            showerhead_type="high_pressure", # 360 L
            flush_count=10,
            toilet_type="standard",          # 110 L
            faucet_runtime_min=20.0,
            faucet_aerator=False,            # 150 L -> Total > 600 L
            dishwashing_cycles=0,
            laundry_loads_per_week=0,
            garden_irrigation_min=0,
            cooking_drinking_liters=10.0,
        )
        calculate_record(rec_breach)
        self.assertEqual(rec_breach.efficiency_category, "Critical Breach")
        self.assertTrue(any("CRITICAL LIMIT BREACH" in w for w in rec_breach.warning_flags))

    def test_savings_potential(self):
        rec = WaterRecord(
            record_id="T07",
            date="2026-11-23",
            household_name="Upgrade Candidate",
            household_size=2,
            shower_count=2,
            shower_duration_min=10.0,
            showerhead_type="standard",     # Standard (9.5) vs low-flow (6.0) -> diff 3.5 * 20 = 70 L
            flush_count=10,
            toilet_type="standard",         # Standard (11.0) vs dual-flush (5.0) -> diff 6.0 * 10 = 60 L
            faucet_runtime_min=10.0,
            faucet_aerator=False,           # Standard (7.5) vs aerator (4.5) -> diff 3.0 * 10 = 30 L
            dishwashing_cycles=0,
            laundry_loads_per_week=7.0,
            washing_machine_type="top_load",# Top (125) vs HE (45) -> diff 80 * 7 / 7 = 80 L
            garden_irrigation_min=0,
            cooking_drinking_liters=10.0,
        )
        savings = calculate_savings_potential(rec)
        self.assertAlmostEqual(savings["shower"], 70.0)
        self.assertAlmostEqual(savings["toilet"], 60.0)
        self.assertAlmostEqual(savings["faucet"], 30.0)
        self.assertAlmostEqual(savings["laundry"], 80.0)
        self.assertAlmostEqual(savings["total_daily_savings"], 240.0)

    def test_unit_conversions(self):
        self.assertAlmostEqual(liters_to_gallons(100.0), 26.42, places=1)
        self.assertAlmostEqual(gallons_to_liters(26.4172), 100.0, places=1)


if __name__ == "__main__":
    unittest.main()
