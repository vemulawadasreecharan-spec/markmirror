"""
Foundational Data Structures for Water Usage Calculator
Defines record attributes, dataclasses, schema models, and serialization methods.
"""

from dataclasses import dataclass, field, asdict
from typing import Dict, Any, List, Optional
import datetime
import uuid


@dataclass
class ActivityBreakdown:
    shower: float = 0.0
    toilet: float = 0.0
    faucet: float = 0.0
    dishwashing: float = 0.0
    laundry: float = 0.0
    garden: float = 0.0
    car_wash: float = 0.0
    cooking_drinking: float = 0.0

    @property
    def total(self) -> float:
        return (
            self.shower
            + self.toilet
            + self.faucet
            + self.dishwashing
            + self.laundry
            + self.garden
            + self.car_wash
            + self.cooking_drinking
        )

    def to_dict(self) -> Dict[str, float]:
        return {
            "shower": round(self.shower, 2),
            "toilet": round(self.toilet, 2),
            "faucet": round(self.faucet, 2),
            "dishwashing": round(self.dishwashing, 2),
            "laundry": round(self.laundry, 2),
            "garden": round(self.garden, 2),
            "car_wash": round(self.car_wash, 2),
            "cooking_drinking": round(self.cooking_drinking, 2),
            "total": round(self.total, 2),
        }


@dataclass
class WaterRecord:
    record_id: str = ""
    date: str = ""
    household_name: str = ""
    household_size: int = 1
    postal_code: str = "00000"

    # User inputs for daily activities
    shower_count: int = 2
    shower_duration_min: float = 8.0
    showerhead_type: str = "standard"  # "low_flow", "standard", "high_pressure"

    flush_count: int = 8
    toilet_type: str = "standard"  # "ultra_low_flow", "dual_flush", "standard"

    faucet_runtime_min: float = 12.0
    faucet_aerator: bool = False

    dishwashing_method: str = "handwash"  # "dishwasher", "handwash"
    dishwashing_cycles: float = 1.0

    laundry_loads_per_week: float = 3.0
    washing_machine_type: str = "top_load"  # "high_efficiency", "front_load", "top_load"

    garden_irrigation_min: float = 0.0
    irrigation_type: str = "none"  # "none", "drip", "hose", "sprinkler"

    car_wash_count_weekly: float = 0.0
    cooking_drinking_liters: float = 12.0

    notes: str = ""

    # Computed fields
    daily_shower_liters: float = 0.0
    daily_toilet_liters: float = 0.0
    daily_faucet_liters: float = 0.0
    daily_dishwashing_liters: float = 0.0
    daily_laundry_liters: float = 0.0
    daily_garden_liters: float = 0.0
    daily_car_wash_liters: float = 0.0
    daily_cooking_drinking_liters: float = 0.0

    total_daily_liters: float = 0.0
    per_capita_daily_liters: float = 0.0
    monthly_estimated_liters: float = 0.0
    monthly_estimated_m3: float = 0.0
    annual_estimated_m3: float = 0.0

    efficiency_category: str = "Moderate"
    warning_flags: List[str] = field(default_factory=list)

    def __post_init__(self):
        # Auto-generate record_id if missing or empty
        if not self.record_id:
            today_str = datetime.date.today().strftime("%Y%m%d")
            short_id = uuid.uuid4().hex[:6].upper()
            self.record_id = f"WREC-{today_str}-{short_id}"
        if not self.date:
            self.date = datetime.date.today().isoformat()

    def get_breakdown(self) -> ActivityBreakdown:
        return ActivityBreakdown(
            shower=self.daily_shower_liters,
            toilet=self.daily_toilet_liters,
            faucet=self.daily_faucet_liters,
            dishwashing=self.daily_dishwashing_liters,
            laundry=self.daily_laundry_liters,
            garden=self.daily_garden_liters,
            car_wash=self.daily_car_wash_liters,
            cooking_drinking=self.daily_cooking_drinking_liters,
        )

    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data["warning_flags_str"] = "; ".join(self.warning_flags)
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "WaterRecord":
        # Extract fields compatible with dataclass
        field_names = {f for f in cls.__dataclass_fields__}
        filtered: Dict[str, Any] = {}
        for k, v in data.items():
            if k in field_names:
                filtered[k] = v

        # Parse warning_flags if serialized as string
        if "warning_flags" in filtered and isinstance(filtered["warning_flags"], str):
            filtered["warning_flags"] = [
                f.strip() for f in filtered["warning_flags"].split(";") if f.strip()
            ]
        elif "warning_flags_str" in data and not filtered.get("warning_flags"):
            filtered["warning_flags"] = [
                f.strip() for f in data["warning_flags_str"].split(";") if f.strip()
            ]

        # Convert numeric types safely
        int_fields = ["household_size", "shower_count", "flush_count"]
        float_fields = [
            "shower_duration_min",
            "faucet_runtime_min",
            "dishwashing_cycles",
            "laundry_loads_per_week",
            "garden_irrigation_min",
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
        ]

        for k in int_fields:
            if k in filtered and filtered[k] is not None:
                filtered[k] = int(filtered[k])

        for k in float_fields:
            if k in filtered and filtered[k] is not None:
                filtered[k] = float(filtered[k])

        if "faucet_aerator" in filtered:
            if isinstance(filtered["faucet_aerator"], str):
                filtered["faucet_aerator"] = filtered["faucet_aerator"].lower() in ("true", "1", "yes", "y")
            else:
                filtered["faucet_aerator"] = bool(filtered["faucet_aerator"])

        return cls(**filtered)
