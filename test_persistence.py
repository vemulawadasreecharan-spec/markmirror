"""
Unit Tests for Local Persistence & Corruption Recovery
"""

import unittest
import os
import tempfile
import json
from water_calculator.models import WaterRecord
from water_calculator.calculations import calculate_record
from water_calculator.persistence import (
    save_to_json,
    load_from_json,
    save_to_csv,
    load_from_csv,
    persist_all,
    load_all,
)


class TestPersistence(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.json_path = os.path.join(self.temp_dir.name, "test_records.json")
        self.csv_path = os.path.join(self.temp_dir.name, "test_records.csv")

        self.records = [
            WaterRecord(
                record_id="REC-001",
                date="2026-11-20",
                household_name="Alpha House",
                household_size=3,
                shower_count=3,
                shower_duration_min=8.0,
            ),
            WaterRecord(
                record_id="REC-002",
                date="2026-11-21",
                household_name="Beta House",
                household_size=2,
                shower_count=2,
                shower_duration_min=6.0,
            ),
        ]
        for r in self.records:
            calculate_record(r)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_json_save_and_load(self):
        save_to_json(self.records, self.json_path)
        self.assertTrue(os.path.exists(self.json_path))

        loaded, logs = load_from_json(self.json_path)
        self.assertEqual(len(loaded), 2)
        self.assertEqual(loaded[0].household_name, "Alpha House")
        self.assertAlmostEqual(loaded[0].total_daily_liters, self.records[0].total_daily_liters)

    def test_csv_save_and_load(self):
        save_to_csv(self.records, self.csv_path)
        self.assertTrue(os.path.exists(self.csv_path))

        loaded, logs = load_from_csv(self.csv_path)
        self.assertEqual(len(loaded), 2)
        self.assertEqual(loaded[1].household_name, "Beta House")
        self.assertAlmostEqual(loaded[1].total_daily_liters, self.records[1].total_daily_liters)

    def test_missing_file_recovery(self):
        non_existent_json = os.path.join(self.temp_dir.name, "does_not_exist.json")
        loaded, logs = load_from_json(non_existent_json)
        self.assertEqual(len(loaded), 0)
        # Verify file is auto-created as empty template
        self.assertTrue(os.path.exists(non_existent_json))

    def test_corrupted_json_recovery(self):
        # Write corrupted invalid JSON
        with open(self.json_path, "w", encoding="utf-8") as f:
            f.write("{ invalid json formatting !!!")

        loaded, logs = load_from_json(self.json_path)
        self.assertEqual(len(loaded), 0)
        # Should create a backup .bak file and clean template
        self.assertTrue(any(".corrupted_" in fname for fname in os.listdir(self.temp_dir.name)))
        self.assertTrue(any("Corrupted JSON detected" in log for log in logs))

    def test_persist_and_load_all(self):
        persist_all(self.records, self.json_path, self.csv_path)
        self.assertTrue(os.path.exists(self.json_path))
        self.assertTrue(os.path.exists(self.csv_path))

        loaded, logs = load_all(self.json_path, self.csv_path)
        self.assertEqual(len(loaded), 2)


if __name__ == "__main__":
    unittest.main()
