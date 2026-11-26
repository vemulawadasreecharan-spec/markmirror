"""
Local Data Persistence Module
Domain: Environment & Sustainability | DataSpark Challenge Project #44

Handles automated reading and writing of structured records to JSON/CSV files,
ensuring application state survives restarts. Encapsulates robust recovery
routines for missing, unformatted, or corrupted storage files.
"""

import os
import json
import csv
import shutil
import datetime
from typing import List, Tuple, Optional
from .models import WaterRecord
from .calculations import calculate_record
from .validator import validate_record_dict

DEFAULT_DATA_DIR = os.path.join(".", "data")
DEFAULT_JSON_PATH = os.path.join(DEFAULT_DATA_DIR, "water_records.json")
DEFAULT_CSV_PATH = os.path.join(DEFAULT_DATA_DIR, "water_records.csv")


def ensure_directory(path: str) -> None:
    """Ensures that the directory for a given path exists."""
    dir_name = os.path.dirname(path)
    if dir_name and not os.path.exists(dir_name):
        os.makedirs(dir_name, exist_ok=True)


def save_to_json(records: List[WaterRecord], filepath: str = DEFAULT_JSON_PATH) -> bool:
    """
    Serializes WaterRecord list to formatted JSON file with atomic write.
    """
    ensure_directory(filepath)
    temp_path = f"{filepath}.tmp"
    data = [rec.to_dict() for rec in records]
    try:
        with open(temp_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        # Atomic replace
        if os.path.exists(filepath):
            os.replace(temp_path, filepath)
        else:
            os.rename(temp_path, filepath)
        return True
    except Exception as e:
        if os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                pass
        raise IOError(f"Failed to save records to JSON: {e}")


def load_from_json(filepath: str = DEFAULT_JSON_PATH) -> Tuple[List[WaterRecord], List[str]]:
    """
    Deserializes records from JSON. Detects FileNotFoundError and JSONDecodeError,
    automatically archiving corrupted files and creating clean templates.
    """
    logs: List[str] = []
    if not os.path.exists(filepath):
        logs.append(f"Storage file '{filepath}' not found. Initializing empty dataset.")
        save_to_json([], filepath)
        return [], logs

    try:
        with open(filepath, "r", encoding="utf-8") as f:
            raw_data = json.load(f)

        if not isinstance(raw_data, list):
            raise ValueError(f"Root JSON element must be a list, got {type(raw_data).__name__}.")

        records: List[WaterRecord] = []
        for idx, item in enumerate(raw_data):
            if not isinstance(item, dict):
                logs.append(f"Skipped item #{idx}: not a valid JSON object.")
                continue
            is_valid, errs, sanitized = validate_record_dict(item)
            rec = WaterRecord.from_dict({**item, **sanitized})
            calculate_record(rec)
            records.append(rec)

        logs.append(f"Successfully loaded {len(records)} records from JSON '{filepath}'.")
        return records, logs

    except (json.JSONDecodeError, ValueError) as err:
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = f"{filepath}.corrupted_{timestamp}.bak"
        try:
            shutil.copy2(filepath, backup_path)
            logs.append(f"Corrupted JSON detected ({err}). Archived backup to '{backup_path}'.")
        except OSError:
            pass
        # Re-initialize clean file
        save_to_json([], filepath)
        logs.append("Initialized clean storage template after recovery.")
        return [], logs


def save_to_csv(records: List[WaterRecord], filepath: str = DEFAULT_CSV_PATH) -> bool:
    """
    Serializes WaterRecord list to standardized CSV file.
    """
    ensure_directory(filepath)
    temp_path = f"{filepath}.tmp"

    # Define standard field order
    fieldnames = [
        "record_id",
        "date",
        "household_name",
        "household_size",
        "postal_code",
        "shower_count",
        "shower_duration_min",
        "showerhead_type",
        "flush_count",
        "toilet_type",
        "faucet_runtime_min",
        "faucet_aerator",
        "dishwashing_method",
        "dishwashing_cycles",
        "laundry_loads_per_week",
        "washing_machine_type",
        "garden_irrigation_min",
        "irrigation_type",
        "car_wash_count_weekly",
        "cooking_drinking_liters",
        "daily_shower_liters",
        "daily_toilet_liters",
        "daily_faucet_liters",
        "daily_dishwashing_liters",
        "daily_laundry_liters",
        "daily_garden_liters",
        "daily_car_wash_liters",
        "daily_cooking_drinking_liters",
        "total_daily_liters",
        "per_capita_daily_liters",
        "monthly_estimated_liters",
        "monthly_estimated_m3",
        "annual_estimated_m3",
        "efficiency_category",
        "warning_flags_str",
        "notes",
    ]

    try:
        with open(temp_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for rec in records:
                row = rec.to_dict()
                filtered_row = {k: row.get(k, "") for k in fieldnames}
                writer.writerow(filtered_row)

        if os.path.exists(filepath):
            os.replace(temp_path, filepath)
        else:
            os.rename(temp_path, filepath)
        return True
    except Exception as e:
        if os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                pass
        raise IOError(f"Failed to save records to CSV: {e}")


def load_from_csv(filepath: str = DEFAULT_CSV_PATH) -> Tuple[List[WaterRecord], List[str]]:
    """
    Deserializes records from CSV file with header detection and row-level validation.
    """
    logs: List[str] = []
    if not os.path.exists(filepath):
        logs.append(f"CSV file '{filepath}' not found.")
        return [], logs

    records: List[WaterRecord] = []
    try:
        with open(filepath, "r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            if not reader.fieldnames:
                logs.append("CSV file is empty or missing headers.")
                return [], logs

            for row_idx, row in enumerate(reader, start=2):
                is_valid, errs, sanitized = validate_record_dict(row)
                if not is_valid:
                    logs.append(f"Row {row_idx} validation warning: {'; '.join(errs)}")
                rec = WaterRecord.from_dict({**row, **sanitized})
                calculate_record(rec)
                records.append(rec)

        logs.append(f"Successfully loaded {len(records)} records from CSV '{filepath}'.")
        return records, logs
    except Exception as err:
        logs.append(f"Failed to read CSV '{filepath}': {err}")
        return [], logs


def persist_all(
    records: List[WaterRecord],
    json_path: str = DEFAULT_JSON_PATH,
    csv_path: str = DEFAULT_CSV_PATH,
) -> bool:
    """
    Synchronizes records across both JSON and CSV persistence stores.
    """
    success_json = save_to_json(records, json_path)
    success_csv = save_to_csv(records, csv_path)
    return success_json and success_csv


def load_all(
    json_path: str = DEFAULT_JSON_PATH,
    csv_path: str = DEFAULT_CSV_PATH,
) -> Tuple[List[WaterRecord], List[str]]:
    """
    Primary data loader: attempts to load from JSON first; falls back to CSV if needed.
    """
    records, logs = load_from_json(json_path)
    if not records and os.path.exists(csv_path):
        csv_records, csv_logs = load_from_csv(csv_path)
        logs.extend(csv_logs)
        if csv_records:
            records = csv_records
            logs.append("Restored state from CSV fallback.")
            save_to_json(records, json_path)
    return records, logs
