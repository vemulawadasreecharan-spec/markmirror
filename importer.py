"""
Bulk Dataset Importer Module
Domain: Environment & Sustainability | DataSpark Challenge Project #44

Implements robust ingestion of legacy CSV datasets with automatic header
aliasing, row-by-row defensive validation, and detailed diagnostic error logs.
"""

import os
import csv
from dataclasses import dataclass, field
from typing import List, Dict, Any, Tuple
from .models import WaterRecord
from .calculations import calculate_record
from .validator import validate_record_dict


# Column name aliases to handle varied legacy CSV schemas
HEADER_ALIASES: Dict[str, str] = {
    "date": "date",
    "timestamp": "date",
    "day": "date",
    "household": "household_name",
    "household_name": "household_name",
    "name": "household_name",
    "family": "household_name",
    "household_size": "household_size",
    "members": "household_size",
    "residents": "household_size",
    "people": "household_size",
    "postal_code": "postal_code",
    "zip": "postal_code",
    "zipcode": "postal_code",
    "shower_count": "shower_count",
    "showers": "shower_count",
    "shower_duration_min": "shower_duration_min",
    "shower_duration": "shower_duration_min",
    "showerhead_type": "showerhead_type",
    "shower_type": "showerhead_type",
    "flush_count": "flush_count",
    "flushes": "flush_count",
    "toilet_type": "toilet_type",
    "faucet_runtime_min": "faucet_runtime_min",
    "faucet_minutes": "faucet_runtime_min",
    "tap_minutes": "faucet_runtime_min",
    "faucet_aerator": "faucet_aerator",
    "aerator": "faucet_aerator",
    "dishwashing_method": "dishwashing_method",
    "dish_method": "dishwashing_method",
    "dishwashing_cycles": "dishwashing_cycles",
    "dish_cycles": "dishwashing_cycles",
    "laundry_loads_per_week": "laundry_loads_per_week",
    "laundry_loads": "laundry_loads_per_week",
    "washing_machine_type": "washing_machine_type",
    "washer_type": "washing_machine_type",
    "garden_irrigation_min": "garden_irrigation_min",
    "irrigation_minutes": "garden_irrigation_min",
    "garden_minutes": "garden_irrigation_min",
    "irrigation_type": "irrigation_type",
    "car_wash_count_weekly": "car_wash_count_weekly",
    "car_washes": "car_wash_count_weekly",
    "cooking_drinking_liters": "cooking_drinking_liters",
    "drinking_liters": "cooking_drinking_liters",
    "notes": "notes",
    "comments": "notes",
}


@dataclass
class ImportReport:
    total_rows_read: int = 0
    successful_count: int = 0
    rejected_count: int = 0
    records: List[WaterRecord] = field(default_factory=list)
    error_logs: List[str] = field(default_factory=list)

    def summary(self) -> str:
        lines = [
            f"Bulk Import Execution Summary:",
            f"  Total Rows Examined : {self.total_rows_read}",
            f"  Successfully Ingested: {self.successful_count}",
            f"  Rejected Due to Error: {self.rejected_count}",
        ]
        if self.error_logs:
            lines.append("  Detailed Row Diagnostic Logs:")
            for err in self.error_logs[:15]:  # Show first 15 errors
                lines.append(f"    - {err}")
            if len(self.error_logs) > 15:
                lines.append(f"    ... and {len(self.error_logs) - 15} more error(s).")
        return "\n".join(lines)


def import_csv_dataset(filepath: str) -> ImportReport:
    """
    Ingests a CSV dataset, normalizing headers and validating each row.
    Returns ImportReport with sanitized records and error diagnostics.
    """
    report = ImportReport()

    if not os.path.exists(filepath):
        report.error_logs.append(f"File not found: '{filepath}'.")
        return report

    try:
        with open(filepath, "r", newline="", encoding="utf-8-sig") as f:
            reader = csv.reader(f)
            header_row = next(reader, None)
            if not header_row:
                report.error_logs.append("CSV file is empty.")
                return report

            # Map raw header names to canonical schema keys
            column_map: Dict[int, str] = {}
            for col_idx, col_name in enumerate(header_row):
                norm = col_name.strip().lower().replace(" ", "_")
                if norm in HEADER_ALIASES:
                    column_map[col_idx] = HEADER_ALIASES[norm]

            # Ensure minimal required fields are mapped
            mapped_fields = set(column_map.values())
            if "household_name" not in mapped_fields or "household_size" not in mapped_fields:
                report.error_logs.append(
                    "CSV missing required columns: 'household_name' and 'household_size'."
                )
                return report

            # Process rows
            for line_no, row in enumerate(reader, start=2):
                if not row or all(not cell.strip() for cell in row):
                    continue  # Skip blank lines

                report.total_rows_read += 1
                row_dict: Dict[str, Any] = {}
                for col_idx, canonical_key in column_map.items():
                    if col_idx < len(row):
                        row_dict[canonical_key] = row[col_idx].strip()

                is_valid, errors, sanitized = validate_record_dict(row_dict)
                if not is_valid:
                    report.rejected_count += 1
                    report.error_logs.append(f"Row {line_no}: {'; '.join(errors)}")
                    continue

                try:
                    record = WaterRecord.from_dict(sanitized)
                    calculate_record(record)
                    report.records.append(record)
                    report.successful_count += 1
                except Exception as ex:
                    report.rejected_count += 1
                    report.error_logs.append(f"Row {line_no} instantiation error: {ex}")

    except Exception as e:
        report.error_logs.append(f"Fatal error reading CSV '{filepath}': {e}")

    return report
