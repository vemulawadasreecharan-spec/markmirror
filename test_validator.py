"""
Unit Tests for Defensive Input Validation
"""

import unittest
from water_calculator.validator import validate_record_dict


class TestInputValidation(unittest.TestCase):
    def test_valid_record_dict(self):
        raw = {
            "date": "2026-11-23",
            "household_name": "Test Family",
            "household_size": "4",
            "shower_count": "4",
            "shower_duration_min": "8.5",
            "showerhead_type": "standard",
            "flush_count": "12",
            "toilet_type": "dual_flush",
            "faucet_runtime_min": "15.0",
            "faucet_aerator": "True",
            "dishwashing_method": "dishwasher",
            "dishwashing_cycles": "1.0",
            "laundry_loads_per_week": "3.5",
            "washing_machine_type": "front_load",
            "garden_irrigation_min": "10.0",
            "irrigation_type": "drip",
            "car_wash_count_weekly": "0.5",
            "cooking_drinking_liters": "15.0",
        }
        is_valid, errors, sanitized = validate_record_dict(raw)
        self.assertTrue(is_valid)
        self.assertEqual(len(errors), 0)
        self.assertEqual(sanitized["household_size"], 4)
        self.assertEqual(sanitized["shower_duration_min"], 8.5)
        self.assertTrue(sanitized["faucet_aerator"])

    def test_invalid_negative_and_out_of_bounds(self):
        raw = {
            "date": "2026-11-23",
            "household_name": "Invalid Family",
            "household_size": "-2",  # Invalid negative
            "shower_duration_min": "350.0", # Exceeds max
        }
        is_valid, errors, _ = validate_record_dict(raw)
        self.assertFalse(is_valid)
        self.assertTrue(any("household_size" in e for e in errors))
        self.assertTrue(any("shower_duration_min" in e for e in errors))

    def test_invalid_date_format(self):
        raw = {
            "date": "23/11/2026", # Non-ISO format
            "household_name": "Test Date",
            "household_size": "2",
        }
        is_valid, errors, _ = validate_record_dict(raw)
        self.assertFalse(is_valid)
        self.assertTrue(any("date" in e for e in errors))

    def test_invalid_choice_options(self):
        raw = {
            "date": "2026-11-23",
            "household_name": "Test Choices",
            "household_size": "2",
            "showerhead_type": "tornado_jet", # Not in choices
        }
        is_valid, errors, _ = validate_record_dict(raw)
        self.assertFalse(is_valid)
        self.assertTrue(any("showerhead_type" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
