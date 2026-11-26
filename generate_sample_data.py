"""
Sample Dataset Generator for Water Usage Calculator
Domain: Environment & Sustainability | DataSpark Challenge Project #44

Generates 35 to 50 realistic household water usage entries formatted in both
CSV and JSON, covering normal cases, boundary conditions (120 L & 200 L),
and edge cases (efficient studios, excessive irrigation, leak anomalies).
Also produces a legacy CSV file with intentional format errors to test bulk ingestion.
"""

import os
import json
import csv
import datetime
from typing import List
from water_calculator.models import WaterRecord
from water_calculator.calculations import calculate_record
from water_calculator.persistence import save_to_csv, save_to_json, DEFAULT_DATA_DIR


def generate_sample_records(count: int = 40) -> List[WaterRecord]:
    """
    Creates a curated list of realistic household records.
    """
    base_date = datetime.date(2026, 10, 15)
    records: List[WaterRecord] = []

    # Curated templates representing distinct household archetypes:
    templates = [
        # 1. Eco-Conscious Studio (Single occupant, ultra-efficient)
        {
            "name": "EcoStudio Apartment 101",
            "size": 1,
            "zip": "560001",
            "showers": 1,
            "shower_dur": 5.0,
            "showerhead": "low_flow",
            "flushes": 4,
            "toilet": "ultra_low_flow",
            "faucet_min": 6.0,
            "aerator": True,
            "dish_method": "dishwasher",
            "dish_cycles": 0.5,
            "laundry_loads": 1.0,
            "washer": "high_efficiency",
            "garden_min": 0.0,
            "irrigation": "none",
            "car_wash": 0.0,
            "cooking": 5.0,
            "notes": "Solar-assisted studio with water aerators",
        },
        # 2. Modern Sustainable Family (3 members, efficient fixtures)
        {
            "name": "Greenwood Residence",
            "size": 3,
            "zip": "560034",
            "showers": 3,
            "shower_dur": 7.0,
            "showerhead": "low_flow",
            "flushes": 12,
            "toilet": "dual_flush",
            "faucet_min": 15.0,
            "aerator": True,
            "dish_method": "dishwasher",
            "dish_cycles": 1.0,
            "laundry_loads": 3.0,
            "washer": "front_load",
            "garden_min": 10.0,
            "irrigation": "drip",
            "car_wash": 0.2,
            "cooking": 12.0,
            "notes": "Low-flow fixtures and drip garden",
        },
        # 3. Standard Urban Family (4 members, conventional fixtures)
        {
            "name": "Oakridge Villa #4",
            "size": 4,
            "zip": "560078",
            "showers": 4,
            "shower_dur": 9.0,
            "showerhead": "standard",
            "flushes": 18,
            "toilet": "standard",
            "faucet_min": 25.0,
            "aerator": False,
            "dish_method": "handwash",
            "dish_cycles": 2.0,
            "laundry_loads": 5.0,
            "washer": "top_load",
            "garden_min": 0.0,
            "irrigation": "none",
            "car_wash": 0.5,
            "cooking": 16.0,
            "notes": "Conventional residential plumbing",
        },
        # 4. Suburban High-Consumer Estate (Lawn sprinkler & hose car wash)
        {
            "name": "Meadowlands Manor",
            "size": 4,
            "zip": "560102",
            "showers": 5,
            "shower_dur": 14.0,
            "showerhead": "high_pressure",
            "flushes": 20,
            "toilet": "standard",
            "faucet_min": 35.0,
            "aerator": False,
            "dish_method": "handwash",
            "dish_cycles": 3.0,
            "laundry_loads": 7.0,
            "washer": "top_load",
            "garden_min": 25.0,
            "irrigation": "sprinkler",
            "car_wash": 2.0,
            "cooking": 20.0,
            "notes": "Extensive lawn sprinkler usage",
        },
        # 5. Boundary Case 1: Precisely at Sustainable Target (~120 L/capita)
        {
            "name": "Benchmark Point House A",
            "size": 2,
            "zip": "560025",
            "showers": 2,
            "shower_dur": 7.0,
            "showerhead": "low_flow",   # 2*7*6 = 84 L
            "flushes": 8,
            "toilet": "dual_flush",     # 8*5 = 40 L
            "faucet_min": 10.0,
            "aerator": True,            # 10*4.5 = 45 L
            "dish_method": "dishwasher",
            "dish_cycles": 1.0,         # 15 L
            "laundry_loads": 2.0,
            "washer": "front_load",     # 2*55/7 = 15.7 L
            "garden_min": 5.0,
            "irrigation": "drip",       # 5*4 = 20 L
            "car_wash": 0.0,
            "cooking": 16.0,            # 16 L -> Total ~ 235.7 L / 2 = 117.8 L/capita (<=120)
            "notes": "Calibrated for boundary compliance testing",
        },
        # 6. Boundary Case 2: Near Moderate/High Threshold (~200 L/capita)
        {
            "name": "Benchmark Point House B",
            "size": 3,
            "zip": "560099",
            "showers": 3,
            "shower_dur": 10.0,
            "showerhead": "standard",   # 3*10*9.5 = 285 L
            "flushes": 12,
            "toilet": "standard",       # 12*11 = 132 L
            "faucet_min": 15.0,
            "aerator": False,           # 15*7.5 = 112.5 L
            "dish_method": "handwash",
            "dish_cycles": 1.0,         # 28 L
            "laundry_loads": 3.0,
            "washer": "top_load",       # 3*125/7 = 53.6 L
            "garden_min": 0.0,
            "irrigation": "none",
            "car_wash": 0.0,
            "cooking": 12.0,            # Total ~ 623 L / 3 = 207.7 L/capita
            "notes": "Borderline alert threshold case",
        },
        # 7. Anomaly Case: High Faucet Running Leak
        {
            "name": "Sunset Terrace #12",
            "size": 2,
            "zip": "560066",
            "showers": 2,
            "shower_dur": 8.0,
            "showerhead": "standard",
            "flushes": 8,
            "toilet": "dual_flush",
            "faucet_min": 50.0,         # Unusually high faucet runtime
            "aerator": False,
            "dish_method": "handwash",
            "dish_cycles": 1.0,
            "laundry_loads": 2.0,
            "washer": "front_load",
            "garden_min": 0.0,
            "irrigation": "none",
            "car_wash": 0.0,
            "cooking": 10.0,
            "notes": "Suspected faucet valve leakage under investigation",
        },
        # 8. Large Joint Family (5 members, mixed fixtures)
        {
            "name": "Lotus Heritage Home",
            "size": 5,
            "zip": "560041",
            "showers": 5,
            "shower_dur": 8.0,
            "showerhead": "low_flow",
            "flushes": 22,
            "toilet": "dual_flush",
            "faucet_min": 30.0,
            "aerator": True,
            "dish_method": "dishwasher",
            "dish_cycles": 2.0,
            "laundry_loads": 6.0,
            "washer": "front_load",
            "garden_min": 15.0,
            "irrigation": "drip",
            "car_wash": 0.5,
            "cooking": 25.0,
            "notes": "Five-member household with rainwater buffer",
        },
    ]

    family_names = [
        "Sharma House", "Patel Residence", "Verma Villa", "Gupta Cottage",
        "Menon Flat", "Reddy Gardens", "Deshmukh Enclave", "Bose Haven",
        "Chopra Heights", "Mukherjee House", "Iyer Apartments", "Kapoor Home",
        "Nair Bungalow", "Singh Estate", "Joshi Quarters", "Rao Residency",
        "Roy Homestead", "Fernandes Villa", "Das Family", "Kulkarni Manor",
        "Banerjee Living", "Bhatia Court", "Saxena Suite", "Mehta Living",
        "Chatterjee Home", "Agarwal Park", "Pillai Residence", "Albuquerque Villa",
        "D'Souza Home", "Khan Manzil", "Malhotra Place", "Sengupta Flat"
    ]

    for i in range(count):
        tmpl = templates[i % len(templates)]
        rec_date = (base_date + datetime.timedelta(days=i)).isoformat()
        hname = f"{family_names[i % len(family_names)]} #{101 + i}" if i >= len(templates) else tmpl["name"]

        # Add slight natural variations to subsequent records
        dur_var = round(tmpl["shower_dur"] + ((i % 3) - 1) * 0.5, 1)
        dur_var = max(3.0, dur_var)
        faucet_var = round(tmpl["faucet_min"] + ((i % 4) - 1.5) * 1.0, 1)
        faucet_var = max(2.0, faucet_var)

        rec = WaterRecord(
            record_id=f"WREC-202611-{(i + 1):03d}",
            date=rec_date,
            household_name=hname,
            household_size=tmpl["size"],
            postal_code=tmpl["zip"],
            shower_count=tmpl["showers"],
            shower_duration_min=dur_var,
            showerhead_type=tmpl["showerhead"],
            flush_count=tmpl["flushes"],
            toilet_type=tmpl["toilet"],
            faucet_runtime_min=faucet_var,
            faucet_aerator=tmpl["aerator"],
            dishwashing_method=tmpl["dish_method"],
            dishwashing_cycles=tmpl["dish_cycles"],
            laundry_loads_per_week=tmpl["laundry_loads"],
            washing_machine_type=tmpl["washer"],
            garden_irrigation_min=tmpl["garden_min"],
            irrigation_type=tmpl["irrigation"],
            car_wash_count_weekly=tmpl["car_wash"],
            cooking_drinking_liters=tmpl["cooking"],
            notes=tmpl["notes"],
        )
        calculate_record(rec)
        records.append(rec)

    return records


def generate_legacy_import_csv(filepath: str) -> None:
    """
    Creates a sample CSV file containing legacy data with varied column names,
    valid rows, and intentional formatting errors to verify bulk import error diagnostics.
    """
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    rows = [
        # Header with legacy naming
        [
            "Date", "Household Name", "Members", "Postal_Code",
            "Showers", "Shower_Duration", "Shower_Type",
            "Flushes", "Toilet_Type", "Tap_Minutes", "Aerator",
            "Dish_Method", "Dish_Cycles", "Laundry_Loads", "Washer_Type",
            "Garden_Minutes", "Irrigation_Type", "Car_Washes", "Cooking_Liters", "Notes"
        ],
        # Row 1: Valid normal entry
        [
            "2026-11-01", "Pinnacle Apartments #301", "2", "560001",
            "2", "7.5", "low_flow", "8", "dual_flush", "10.0", "TRUE",
            "dishwasher", "1.0", "2.0", "front_load", "0.0", "none", "0.0", "8.0", "Clean baseline entry"
        ],
        # Row 2: Valid suburban entry
        [
            "2026-11-02", "Silver Birch Estate", "4", "560045",
            "4", "9.0", "standard", "16", "standard", "20.0", "FALSE",
            "handwash", "2.0", "4.0", "top_load", "15.0", "hose", "1.0", "15.0", "Suburban lawn watering"
        ],
        # Row 3: Intentional error -> Negative shower duration (-5)
        [
            "2026-11-03", "Faulty Sensor Unit A", "3", "560020",
            "3", "-5.0", "standard", "12", "standard", "15.0", "FALSE",
            "handwash", "1.0", "3.0", "top_load", "0.0", "none", "0.0", "12.0", "Test negative duration"
        ],
        # Row 4: Intentional error -> Non-numeric members ("Four")
        [
            "2026-11-04", "Faulty Sensor Unit B", "Four", "560020",
            "4", "8.0", "standard", "14", "dual_flush", "12.0", "TRUE",
            "dishwasher", "1.0", "3.0", "front_load", "0.0", "none", "0.0", "12.0", "Test string members"
        ],
        # Row 5: Intentional error -> Invalid date format ("05/11/2026")
        [
            "05/11/2026", "Faulty Sensor Unit C", "2", "560020",
            "2", "8.0", "standard", "8", "standard", "10.0", "FALSE",
            "dishwasher", "1.0", "2.0", "front_load", "0.0", "none", "0.0", "8.0", "Test bad date"
        ],
        # Row 6: Valid entry
        [
            "2026-11-06", "Harmony Habitat #5B", "3", "560085",
            "3", "6.5", "low_flow", "12", "dual_flush", "14.0", "TRUE",
            "dishwasher", "1.0", "3.0", "high_efficiency", "5.0", "drip", "0.0", "12.0", "Efficient unit"
        ],
        # Row 7: Intentional error -> Unrealistic shower count (999)
        [
            "2026-11-07", "Faulty Sensor Unit D", "2", "560020",
            "999", "8.0", "standard", "8", "standard", "10.0", "FALSE",
            "handwash", "1.0", "2.0", "top_load", "0.0", "none", "0.0", "8.0", "Test extreme boundary"
        ],
        # Row 8: Valid entry
        [
            "2026-11-08", "Crestview Bungalow", "5", "560092",
            "5", "8.0", "standard", "20", "dual_flush", "22.0", "TRUE",
            "dishwasher", "2.0", "5.0", "front_load", "10.0", "drip", "0.5", "18.0", "Large family"
        ],
    ]

    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerows(rows)


def main():
    print("[Sample Data Generator] Creating realistic 40-record dataset...")
    records = generate_sample_records(40)

    # 1. Save to live storage files
    live_json = os.path.join(DEFAULT_DATA_DIR, "water_records.json")
    live_csv = os.path.join(DEFAULT_DATA_DIR, "water_records.csv")
    save_to_json(records, live_json)
    save_to_csv(records, live_csv)
    print(f"  ✔ Saved {len(records)} records to live storage: {live_json} and {live_csv}")

    # 2. Save dedicated sample data files
    sample_json = os.path.join(DEFAULT_DATA_DIR, "sample_water_records.json")
    sample_csv = os.path.join(DEFAULT_DATA_DIR, "sample_water_records.csv")
    save_to_json(records, sample_json)
    save_to_csv(records, sample_csv)
    print(f"  ✔ Saved sample fixtures: {sample_json} and {sample_csv}")

    # 3. Create legacy import test CSV
    legacy_csv = os.path.join(DEFAULT_DATA_DIR, "legacy_import_sample.csv")
    generate_legacy_import_csv(legacy_csv)
    print(f"  ✔ Created legacy import diagnostic CSV: {legacy_csv}")


if __name__ == "__main__":
    main()
