"""
Unit Tests for Multi-Format Exporters
"""

import unittest
import os
import tempfile
from water_calculator.models import WaterRecord
from water_calculator.calculations import calculate_record
from water_calculator.exporter import (
    export_markdown_report,
    export_audit_log,
    export_standard_csv,
    export_all,
)


class TestExporters(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.records = [
            WaterRecord(
                record_id="REC-EXP-1",
                date="2026-11-20",
                household_name="Export House",
                household_size=3,
                shower_count=3,
                shower_duration_min=8.0,
            ),
        ]
        calculate_record(self.records[0])

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_export_all_formats(self):
        result = export_all(self.records, export_dir=self.temp_dir.name)
        self.assertTrue(os.path.exists(result["markdown"]))
        self.assertTrue(os.path.exists(result["audit_log"]))
        self.assertTrue(os.path.exists(result["csv"]))

        # Verify markdown content
        with open(result["markdown"], "r", encoding="utf-8") as f:
            md_text = f.read()
        self.assertIn("Water Usage Calculator Executive Report", md_text)
        self.assertIn("Export House", md_text)

        # Verify audit log content
        with open(result["audit_log"], "r", encoding="utf-8") as f:
            audit_text = f.read()
        self.assertIn("FORMAL COMPLIANCE AUDIT LOG", audit_text)
        self.assertIn("REC-EXP-1", audit_text)


if __name__ == "__main__":
    unittest.main()
