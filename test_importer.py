"""
Unit Tests for Bulk Dataset Importer
"""

import unittest
import os
from water_calculator.importer import import_csv_dataset
from generate_sample_data import generate_legacy_import_csv


class TestBulkImporter(unittest.TestCase):
    def setUp(self):
        self.test_csv_path = os.path.join(".", "data", "test_legacy_import.csv")
        generate_legacy_import_csv(self.test_csv_path)

    def tearDown(self):
        if os.path.exists(self.test_csv_path):
            try:
                os.remove(self.test_csv_path)
            except OSError:
                pass

    def test_bulk_csv_import_with_diagnostics(self):
        report = import_csv_dataset(self.test_csv_path)
        # Expected: 8 rows examined, 4 valid rows, 4 rejected rows with specific error logs
        self.assertEqual(report.total_rows_read, 8)
        self.assertEqual(report.successful_count, 4)
        self.assertEqual(report.rejected_count, 4)
        self.assertEqual(len(report.records), 4)

        # Check diagnostics
        self.assertTrue(any("Row 4:" in e for e in report.error_logs)) # Negative shower
        self.assertTrue(any("Row 5:" in e for e in report.error_logs)) # String members
        self.assertTrue(any("Row 6:" in e for e in report.error_logs)) # Bad date
        self.assertTrue(any("Row 8:" in e for e in report.error_logs)) # 999 showers


if __name__ == "__main__":
    unittest.main()
