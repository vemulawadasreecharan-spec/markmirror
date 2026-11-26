"""
Core Computational Engine for Household Water Usage Estimation
Domain: Environment & Sustainability | DataSpark Challenge Project #44

Implements verified hydrologic formulas, flow rates, fixture efficiencies,
per-capita metrics, threshold benchmarks, and anomaly detection.
"""

from typing import Dict, List, Tuple
from .models import WaterRecord, ActivityBreakdown


# Hydrologic flow rates and volume benchmarks (Liters)
SHOWER_FLOW_RATES: Dict[str, float] = {
    "low_flow": 6.0,        # WaterSense certified ~1.5 gpm
    "standard": 9.5,        # Standard showerhead ~2.5 gpm
    "high_pressure": 12.0,  # High flow / unthrottled
}

TOILET_FLUSH_VOLUMES: Dict[str, float] = {
    "ultra_low_flow": 4.0,  # Modern high-efficiency
    "dual_flush": 5.0,      # Dual flush average (half + full)
    "standard": 11.0,       # Older standard toilet
}

FAUCET_FLOW_RATES: Dict[str, float] = {
    "aerator": 4.5,         # Faucet with aerator
    "standard": 7.5,        # Standard un-aerated tap
}

DISHWASHING_VOLUMES: Dict[str, float] = {
    "dishwasher": 15.0,     # Modern EnergyStar dishwasher per cycle
    "handwash": 28.0,       # Average handwashing session under running tap
}

LAUNDRY_VOLUMES: Dict[str, float] = {
    "high_efficiency": 45.0, # High-efficiency front loader
    "front_load": 55.0,      # Modern front loader
    "top_load": 125.0,       # Conventional top loader
}

IRRIGATION_FLOW_RATES: Dict[str, float] = {
    "none": 0.0,            # No irrigation
    "drip": 4.0,            # Low-volume micro-drip
    "hose": 16.0,           # Garden hose ~4.2 gpm
    "sprinkler": 19.0,      # Lawn sprinkler system
}

CAR_WASH_VOLUME: float = 150.0  # Liters per car wash session


# Benchmark thresholds (Liters per capita per day)
WHO_MINIMUM_NEED: float = 50.0
THRESHOLD_EFFICIENT: float = 120.0
THRESHOLD_MODERATE: float = 200.0
THRESHOLD_HIGH: float = 300.0


def calculate_record(record: WaterRecord) -> WaterRecord:
    """
    Computes all water usage quantities, per capita metrics,
    tier classifications, and threshold warnings for a WaterRecord.
    """
    # 1. Shower computation
    shower_rate = SHOWER_FLOW_RATES.get(
        record.showerhead_type.lower(), SHOWER_FLOW_RATES["standard"]
    )
    record.daily_shower_liters = (
        record.shower_count * record.shower_duration_min * shower_rate
    )

    # 2. Toilet computation
    flush_volume = TOILET_FLUSH_VOLUMES.get(
        record.toilet_type.lower(), TOILET_FLUSH_VOLUMES["standard"]
    )
    record.daily_toilet_liters = record.flush_count * flush_volume

    # 3. Faucet computation
    faucet_rate = (
        FAUCET_FLOW_RATES["aerator"]
        if record.faucet_aerator
        else FAUCET_FLOW_RATES["standard"]
    )
    record.daily_faucet_liters = record.faucet_runtime_min * faucet_rate

    # 4. Dishwashing computation
    dish_volume = DISHWASHING_VOLUMES.get(
        record.dishwashing_method.lower(), DISHWASHING_VOLUMES["handwash"]
    )
    record.daily_dishwashing_liters = record.dishwashing_cycles * dish_volume

    # 5. Laundry computation (weekly loads converted to daily)
    laundry_volume = LAUNDRY_VOLUMES.get(
        record.washing_machine_type.lower(), LAUNDRY_VOLUMES["top_load"]
    )
    record.daily_laundry_liters = (
        record.laundry_loads_per_week * laundry_volume
    ) / 7.0

    # 6. Garden / Outdoor irrigation computation
    irrigation_rate = IRRIGATION_FLOW_RATES.get(
        record.irrigation_type.lower(), IRRIGATION_FLOW_RATES["none"]
    )
    record.daily_garden_liters = record.garden_irrigation_min * irrigation_rate

    # 7. Car wash computation (weekly washes converted to daily)
    record.daily_car_wash_liters = (
        record.car_wash_count_weekly * CAR_WASH_VOLUME
    ) / 7.0

    # 8. Cooking & drinking computation
    record.daily_cooking_drinking_liters = max(0.0, record.cooking_drinking_liters)

    # 9. Aggregate Totals
    record.total_daily_liters = (
        record.daily_shower_liters
        + record.daily_toilet_liters
        + record.daily_faucet_liters
        + record.daily_dishwashing_liters
        + record.daily_laundry_liters
        + record.daily_garden_liters
        + record.daily_car_wash_liters
        + record.daily_cooking_drinking_liters
    )

    # 10. Per Capita Metric
    size = max(1, record.household_size)
    record.per_capita_daily_liters = record.total_daily_liters / size

    # 11. Long term estimates
    # Average 30.416 days per month
    record.monthly_estimated_liters = record.total_daily_liters * 30.416
    record.monthly_estimated_m3 = record.monthly_estimated_liters / 1000.0
    record.annual_estimated_m3 = (record.total_daily_liters * 365.25) / 1000.0

    # 12. Efficiency Categorization
    pc = record.per_capita_daily_liters
    if pc <= THRESHOLD_EFFICIENT:
        record.efficiency_category = "Efficient"
    elif pc <= THRESHOLD_MODERATE:
        record.efficiency_category = "Moderate"
    elif pc <= THRESHOLD_HIGH:
        record.efficiency_category = "High"
    else:
        record.efficiency_category = "Critical Breach"

    # 13. Threshold Warnings & Anomaly Detection
    warnings: List[str] = []

    if record.total_daily_liters <= 0:
        warnings.append("ANOMALY: Zero daily water usage recorded.")

    if pc > THRESHOLD_HIGH:
        warnings.append(
            f"CRITICAL LIMIT BREACH: Extreme per-capita usage ({pc:.1f} L/capita/day > {THRESHOLD_HIGH} L benchmark)."
        )
    elif pc > THRESHOLD_MODERATE:
        warnings.append(
            f"THRESHOLD WARNING: High per-capita usage ({pc:.1f} L/capita/day > {THRESHOLD_MODERATE} L benchmark)."
        )

    if pc < WHO_MINIMUM_NEED and record.total_daily_liters > 0:
        warnings.append(
            f"ANOMALY: Consumption ({pc:.1f} L/capita/day) is below WHO essential hygiene minimum (50 L)."
        )

    if record.daily_garden_liters > 350.0:
        warnings.append(
            f"THRESHOLD WARNING: Outdoor irrigation ({record.daily_garden_liters:.1f} L/day) exceeds 350 L guideline."
        )

    if record.daily_faucet_liters > 150.0:
        warnings.append(
            f"ANOMALY: Faucet runtime ({record.faucet_runtime_min:.1f} min/day) exceeds standard household patterns."
        )

    record.warning_flags = warnings
    return record


def calculate_savings_potential(record: WaterRecord) -> Dict[str, float]:
    """
    Computes potential daily water savings (in Liters) if the household
    adopts conservation fixtures:
    - Low-flow showerheads (6.0 L/min)
    - Dual-flush / Ultra-low toilets (5.0 L/flush)
    - Faucet aerators (4.5 L/min)
    - Efficient front-load washing machine (45.0 L/load)
    """
    savings: Dict[str, float] = {}

    # Shower savings
    current_shower_rate = SHOWER_FLOW_RATES.get(
        record.showerhead_type.lower(), SHOWER_FLOW_RATES["standard"]
    )
    if current_shower_rate > SHOWER_FLOW_RATES["low_flow"]:
        diff = current_shower_rate - SHOWER_FLOW_RATES["low_flow"]
        savings["shower"] = record.shower_count * record.shower_duration_min * diff
    else:
        savings["shower"] = 0.0

    # Toilet savings
    current_flush_vol = TOILET_FLUSH_VOLUMES.get(
        record.toilet_type.lower(), TOILET_FLUSH_VOLUMES["standard"]
    )
    if current_flush_vol > TOILET_FLUSH_VOLUMES["dual_flush"]:
        diff = current_flush_vol - TOILET_FLUSH_VOLUMES["dual_flush"]
        savings["toilet"] = record.flush_count * diff
    else:
        savings["toilet"] = 0.0

    # Faucet savings
    if not record.faucet_aerator:
        diff = FAUCET_FLOW_RATES["standard"] - FAUCET_FLOW_RATES["aerator"]
        savings["faucet"] = record.faucet_runtime_min * diff
    else:
        savings["faucet"] = 0.0

    # Laundry savings
    current_laundry_vol = LAUNDRY_VOLUMES.get(
        record.washing_machine_type.lower(), LAUNDRY_VOLUMES["top_load"]
    )
    if current_laundry_vol > LAUNDRY_VOLUMES["high_efficiency"]:
        diff = current_laundry_vol - LAUNDRY_VOLUMES["high_efficiency"]
        savings["laundry"] = (record.laundry_loads_per_week * diff) / 7.0
    else:
        savings["laundry"] = 0.0

    savings["total_daily_savings"] = sum(savings.values())
    savings["monthly_m3_savings"] = (savings["total_daily_savings"] * 30.416) / 1000.0
    savings["annual_m3_savings"] = (savings["total_daily_savings"] * 365.25) / 1000.0

    return {k: round(v, 2) for k, v in savings.items()}


def liters_to_gallons(liters: float) -> float:
    """Converts liters to US gallons."""
    return round(liters * 0.264172, 2)


def gallons_to_liters(gallons: float) -> float:
    """Converts US gallons to liters."""
    return round(gallons / 0.264172, 2)
