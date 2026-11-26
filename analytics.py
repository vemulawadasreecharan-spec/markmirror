"""
Executive Summary & Analytics Module
Domain: Environment & Sustainability | DataSpark Challenge Project #44

Computes comprehensive cohort metrics, averages, per-capita indicators,
efficiency status breakdown, historical trends, and conservation savings.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
import statistics
import datetime
from .models import WaterRecord, ActivityBreakdown
from .calculations import calculate_savings_potential


@dataclass
class ExecutiveMetrics:
    total_records: int = 0
    unique_households: int = 0
    total_population: int = 0
    total_daily_liters: float = 0.0
    total_daily_m3: float = 0.0
    total_monthly_m3: float = 0.0
    total_annual_m3: float = 0.0

    # Household-level statistics
    mean_household_daily_liters: float = 0.0
    median_household_daily_liters: float = 0.0
    std_household_daily_liters: float = 0.0

    # Per-capita statistics
    mean_per_capita_daily_liters: float = 0.0
    median_per_capita_daily_liters: float = 0.0
    min_per_capita_daily_liters: float = 0.0
    max_per_capita_daily_liters: float = 0.0

    # Activity breakdown (aggregate Liters and percentage)
    activity_volumes: Dict[str, float] = field(default_factory=dict)
    activity_percentages: Dict[str, float] = field(default_factory=dict)

    # Efficiency categories
    tier_counts: Dict[str, int] = field(default_factory=dict)
    tier_percentages: Dict[str, float] = field(default_factory=dict)

    # Compliance & warnings
    total_warnings: int = 0
    critical_breaches: int = 0
    sustainable_compliance_rate: float = 0.0  # % meeting <= 120 L/capita

    # Highlights
    top_consumers: List[Dict[str, Any]] = field(default_factory=list)
    most_efficient: List[Dict[str, Any]] = field(default_factory=list)

    # Conservation Potential
    aggregate_daily_savings_liters: float = 0.0
    aggregate_annual_savings_m3: float = 0.0


def compute_analytics(records: List[WaterRecord]) -> ExecutiveMetrics:
    """
    Computes complete statistical and sustainability aggregation across records.
    """
    metrics = ExecutiveMetrics()
    if not records:
        return metrics

    metrics.total_records = len(records)
    households = {r.household_name.strip() for r in records if r.household_name}
    metrics.unique_households = len(households)
    metrics.total_population = sum(r.household_size for r in records)

    # Daily volumes
    household_vols = [r.total_daily_liters for r in records]
    per_capita_vols = [r.per_capita_daily_liters for r in records]

    metrics.total_daily_liters = sum(household_vols)
    metrics.total_daily_m3 = metrics.total_daily_liters / 1000.0
    metrics.total_monthly_m3 = metrics.total_daily_m3 * 30.416
    metrics.total_annual_m3 = metrics.total_daily_m3 * 365.25

    metrics.mean_household_daily_liters = round(statistics.mean(household_vols), 2)
    metrics.median_household_daily_liters = round(statistics.median(household_vols), 2)
    metrics.std_household_daily_liters = (
        round(statistics.stdev(household_vols), 2) if len(household_vols) > 1 else 0.0
    )

    metrics.mean_per_capita_daily_liters = round(statistics.mean(per_capita_vols), 2)
    metrics.median_per_capita_daily_liters = round(statistics.median(per_capita_vols), 2)
    metrics.min_per_capita_daily_liters = round(min(per_capita_vols), 2)
    metrics.max_per_capita_daily_liters = round(max(per_capita_vols), 2)

    # Activity breakdown
    act_vols: Dict[str, float] = {
        "shower": sum(r.daily_shower_liters for r in records),
        "toilet": sum(r.daily_toilet_liters for r in records),
        "faucet": sum(r.daily_faucet_liters for r in records),
        "dishwashing": sum(r.daily_dishwashing_liters for r in records),
        "laundry": sum(r.daily_laundry_liters for r in records),
        "garden": sum(r.daily_garden_liters for r in records),
        "car_wash": sum(r.daily_car_wash_liters for r in records),
        "cooking_drinking": sum(r.daily_cooking_drinking_liters for r in records),
    }
    grand_act_total = sum(act_vols.values()) or 1.0

    metrics.activity_volumes = {k: round(v, 2) for k, v in act_vols.items()}
    metrics.activity_percentages = {
        k: round((v / grand_act_total) * 100.0, 1) for k, v in act_vols.items()
    }

    # Tier counts
    tiers = {"Efficient": 0, "Moderate": 0, "High": 0, "Critical Breach": 0}
    warning_cnt = 0
    critical_cnt = 0

    for r in records:
        cat = r.efficiency_category if r.efficiency_category in tiers else "Moderate"
        tiers[cat] += 1
        if r.warning_flags:
            warning_cnt += len(r.warning_flags)
        if r.efficiency_category == "Critical Breach":
            critical_cnt += 1

    metrics.tier_counts = tiers
    metrics.tier_percentages = {
        k: round((v / len(records)) * 100.0, 1) for k, v in tiers.items()
    }
    metrics.total_warnings = warning_cnt
    metrics.critical_breaches = critical_cnt
    metrics.sustainable_compliance_rate = metrics.tier_percentages.get("Efficient", 0.0)

    # Top consumers & most efficient (sorted by per capita)
    sorted_by_pc = sorted(records, key=lambda x: x.per_capita_daily_liters, reverse=True)
    metrics.top_consumers = [
        {
            "record_id": r.record_id,
            "household_name": r.household_name,
            "household_size": r.household_size,
            "total_daily_liters": round(r.total_daily_liters, 1),
            "per_capita_daily_liters": round(r.per_capita_daily_liters, 1),
            "efficiency_category": r.efficiency_category,
            "date": r.date,
        }
        for r in sorted_by_pc[:5]
    ]

    sorted_asc = sorted(records, key=lambda x: x.per_capita_daily_liters)
    metrics.most_efficient = [
        {
            "record_id": r.record_id,
            "household_name": r.household_name,
            "household_size": r.household_size,
            "total_daily_liters": round(r.total_daily_liters, 1),
            "per_capita_daily_liters": round(r.per_capita_daily_liters, 1),
            "efficiency_category": r.efficiency_category,
            "date": r.date,
        }
        for r in sorted_asc[:5]
    ]

    # Aggregate conservation savings
    total_savings_daily = 0.0
    for r in records:
        pot = calculate_savings_potential(r)
        total_savings_daily += pot.get("total_daily_savings", 0.0)

    metrics.aggregate_daily_savings_liters = round(total_savings_daily, 1)
    metrics.aggregate_annual_savings_m3 = round(
        (total_savings_daily * 365.25) / 1000.0, 2
    )

    return metrics


def filter_records(
    records: List[WaterRecord],
    keyword: Optional[str] = None,
    category: Optional[str] = None,
    min_per_capita: Optional[float] = None,
    max_per_capita: Optional[float] = None,
    from_date: Optional[str] = None,
    to_date: Optional[str] = None,
    has_warnings: Optional[bool] = None,
) -> List[WaterRecord]:
    """
    Defensively filters records across multiple search criteria.
    """
    filtered = records

    if keyword:
        kw = keyword.strip().lower()
        filtered = [
            r
            for r in filtered
            if kw in r.household_name.lower()
            or kw in r.record_id.lower()
            or kw in r.postal_code.lower()
            or kw in r.notes.lower()
        ]

    if category and category.lower() != "all":
        cat_lower = category.strip().lower()
        filtered = [
            r for r in filtered if r.efficiency_category.lower() == cat_lower
        ]

    if min_per_capita is not None:
        filtered = [r for r in filtered if r.per_capita_daily_liters >= min_per_capita]

    if max_per_capita is not None:
        filtered = [r for r in filtered if r.per_capita_daily_liters <= max_per_capita]

    if from_date:
        filtered = [r for r in filtered if r.date >= from_date]

    if to_date:
        filtered = [r for r in filtered if r.date <= to_date]

    if has_warnings is True:
        filtered = [r for r in filtered if len(r.warning_flags) > 0]
    elif has_warnings is False:
        filtered = [r for r in filtered if len(r.warning_flags) == 0]

    return filtered
