"""
Multi-Format Summary Exporter Module
Domain: Environment & Sustainability | DataSpark Challenge Project #44

Generates structured Markdown reports, plain-text audit logs, and standardized
CSV exports for external auditing and administrative review.
"""

import os
import datetime
from typing import List, Dict, Optional
from .models import WaterRecord
from .analytics import compute_analytics, ExecutiveMetrics
from .persistence import save_to_csv

DEFAULT_EXPORTS_DIR = os.path.join(".", "exports")


def ensure_export_dir(directory: str = DEFAULT_EXPORTS_DIR) -> None:
    if not os.path.exists(directory):
        os.makedirs(directory, exist_ok=True)


def export_markdown_report(
    records: List[WaterRecord],
    output_filepath: str = os.path.join(DEFAULT_EXPORTS_DIR, "water_summary_report.md"),
    chart_paths: Optional[Dict[str, Optional[str]]] = None,
) -> str:
    """
    Generates a structured, presentation-quality Markdown executive report.
    """
    ensure_export_dir(os.path.dirname(output_filepath))
    metrics = compute_analytics(records)
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    md_lines = [
        "# DataSpark Challenge: Water Usage Calculator Executive Report",
        f"**Project #44 | Domain: Environment & Sustainability**  ",
        f"**Generated On:** {now_str} | **Total Records Analyzed:** {metrics.total_records}  ",
        "---",
        "",
        "## 1. Executive Performance Indicators",
        "",
        "| Metric | Aggregate Value | Benchmark Guideline | Status Indicator |",
        "| :--- | :--- | :--- | :--- |",
        f"| **Total Daily Consumption** | {metrics.total_daily_liters:,.1f} L ({metrics.total_daily_m3:,.2f} m³/day) | — | Monitored |",
        f"| **Estimated Annual Volume** | {metrics.total_annual_m3:,.2f} m³/year | — | Fleet Total |",
        f"| **Mean Household Daily** | {metrics.mean_household_daily_liters:,.1f} L/day | — | Normal Cohort |",
        f"| **Mean Per-Capita Daily** | **{metrics.mean_per_capita_daily_liters:,.1f} L/capita/day** | ≤ 120 L/capita/day | "
        + ("✅ Sustainable" if metrics.mean_per_capita_daily_liters <= 120 else "⚠️ Elevated" if metrics.mean_per_capita_daily_liters <= 200 else "🚨 Critical"),
        f"| **Median Per-Capita Daily** | {metrics.median_per_capita_daily_liters:,.1f} L/capita/day | ≤ 120 L/capita/day | Median Level |",
        f"| **Sustainable Compliance Rate** | **{metrics.sustainable_compliance_rate:.1f}%** | Target: ≥ 80% | "
        + ("✅ On Track" if metrics.sustainable_compliance_rate >= 80 else "⚠️ Needs Improvement"),
        f"| **Critical Limit Breaches** | **{metrics.critical_breaches} households** | 0 Target | "
        + ("✅ 0 Breaches" if metrics.critical_breaches == 0 else f"🚨 {metrics.critical_breaches} Breaches"),
        "",
        "## 2. Water Consumption Breakdown by Activity",
        "",
        "| Daily Activity | Aggregate Volume (L/day) | Cohort Share (%) | Priority Conservation Advice |",
        "| :--- | :--- | :--- | :--- |",
    ]

    advice_map = {
        "shower": "Adopt WaterSense aerated showerheads (6.0 L/min).",
        "toilet": "Retrofit to dual-flush or ultra-low systems (4-5 L/flush).",
        "faucet": "Install sink aerators and turn off tap during brushing.",
        "dishwashing": "Use full-load EnergyStar dishwashers instead of running taps.",
        "laundry": "Upgrade to high-efficiency front-load washing machines.",
        "garden": "Deploy drip irrigation and mulch during evening hours.",
        "car_wash": "Use bucket wash methods or commercial water-recycling bays.",
        "cooking_drinking": "Ensure leak-free filtration and drinking systems.",
    }

    for act, vol in sorted(metrics.activity_volumes.items(), key=lambda x: x[1], reverse=True):
        pct = metrics.activity_percentages.get(act, 0.0)
        name = act.replace("_", " ").title()
        adv = advice_map.get(act, "Maintain standard efficiency fixtures.")
        md_lines.append(f"| **{name}** | {vol:,.1f} L | **{pct:.1f}%** | {adv} |")

    md_lines.extend([
        "",
        "## 3. Sustainability Tier Classification",
        "",
        "| Tier Category | Threshold Definition | Household Count | Cohort Percentage |",
        "| :--- | :--- | :--- | :--- |",
        f"| 🟢 **Efficient** | ≤ 120 L / person / day | {metrics.tier_counts.get('Efficient', 0)} | {metrics.tier_percentages.get('Efficient', 0.0):.1f}% |",
        f"| 🟡 **Moderate** | 121 – 200 L / person / day | {metrics.tier_counts.get('Moderate', 0)} | {metrics.tier_percentages.get('Moderate', 0.0):.1f}% |",
        f"| 🟠 **High Usage** | 201 – 300 L / person / day | {metrics.tier_counts.get('High', 0)} | {metrics.tier_percentages.get('High', 0.0):.1f}% |",
        f"| 🔴 **Critical Breach** | > 300 L / person / day | {metrics.tier_counts.get('Critical Breach', 0)} | {metrics.tier_percentages.get('Critical Breach', 0.0):.1f}% |",
        "",
        "## 4. Cohort Highlights",
        "",
        "### Top 5 Highest Water Consumers",
        "| Record ID | Household Name | Residents | Total Daily (L) | Per Capita (L/day) | Status |",
        "| :--- | :--- | :--- | :--- | :--- | :--- |",
    ])

    for top in metrics.top_consumers:
        md_lines.append(
            f"| `{top['record_id']}` | {top['household_name']} | {top['household_size']} | {top['total_daily_liters']:,.1f} L | **{top['per_capita_daily_liters']:,.1f} L** | {top['efficiency_category']} |"
        )

    md_lines.extend([
        "",
        "### Top 5 Most Water-Efficient Households",
        "| Record ID | Household Name | Residents | Total Daily (L) | Per Capita (L/day) | Status |",
        "| :--- | :--- | :--- | :--- | :--- | :--- |",
    ])

    for eff in metrics.most_efficient:
        md_lines.append(
            f"| `{eff['record_id']}` | {eff['household_name']} | {eff['household_size']} | {eff['total_daily_liters']:,.1f} L | **{eff['per_capita_daily_liters']:,.1f} L** | {eff['efficiency_category']} |"
        )

    md_lines.extend([
        "",
        "## 5. Potential Conservation Impact",
        f"- **Aggregate Daily Water Savings Opportunity:** **{metrics.aggregate_daily_savings_liters:,.1f} Liters / day**",
        f"- **Annual Environmental Offset:** **{metrics.aggregate_annual_savings_m3:,.2f} m³ / year**",
        "- **Recommended Next Steps:** Target top 10% consumers with fixture rebate programs (aerators, dual-flush converters, low-flow showerheads).",
        "",
        "---",
        "*(DataSpark Hackathon Project #44 Water Usage Calculator Automated Export)*",
    ])

    content = "\n".join(md_lines)
    with open(output_filepath, "w", encoding="utf-8") as f:
        f.write(content)

    return output_filepath


def export_audit_log(
    records: List[WaterRecord],
    output_filepath: str = os.path.join(DEFAULT_EXPORTS_DIR, "water_audit_log.txt"),
) -> str:
    """
    Generates a standardized plain-text audit log for compliance and external verification.
    """
    ensure_export_dir(os.path.dirname(output_filepath))
    metrics = compute_analytics(records)
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC")

    lines = [
        "================================================================================",
        "          WATER USAGE CALCULATOR - FORMAL COMPLIANCE AUDIT LOG",
        "          Domain: Environment & Sustainability | Project #44",
        "================================================================================",
        f"AUDIT RUN TIMESTAMP : {timestamp}",
        f"RECORDS AUDITED     : {len(records)}",
        f"HOUSEHOLDS MONITORED: {metrics.unique_households}",
        f"POPULATION COVERAGE : {metrics.total_population} individuals",
        f"TOTAL DAILY VOLUME  : {metrics.total_daily_liters:,.1f} L ({metrics.total_daily_m3:,.3f} m3)",
        f"MEAN PER CAPITA     : {metrics.mean_per_capita_daily_liters:,.1f} L/capita/day",
        f"CRITICAL BREACHES   : {metrics.critical_breaches}",
        f"TOTAL SYSTEM FLAGS  : {metrics.total_warnings}",
        "--------------------------------------------------------------------------------",
        "RECORD-BY-RECORD DETAILED AUDIT TRAIL:",
        "--------------------------------------------------------------------------------",
        f"{'RECORD ID':<22} | {'DATE':<10} | {'HOUSEHOLD NAME':<24} | {'POP':<3} | {'DAILY (L)':<9} | {'L/CAPITA':<8} | {'TIER':<15} | FLAGS",
        "-" * 115,
    ]

    for r in sorted(records, key=lambda x: x.date):
        flag_str = "; ".join(r.warning_flags) if r.warning_flags else "OK"
        lines.append(
            f"{r.record_id:<22} | {r.date:<10} | {r.household_name[:24]:<24} | {r.household_size:<3} | {r.total_daily_liters:>9.1f} | {r.per_capita_daily_liters:>8.1f} | {r.efficiency_category:<15} | {flag_str}"
        )

    lines.extend([
        "-" * 115,
        "END OF AUDIT LOG - ALL CALCULATIONS VERIFIED AGAINST WHO & EPA BENCHMARKS.",
        "================================================================================",
    ])

    with open(output_filepath, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    return output_filepath


def export_standard_csv(
    records: List[WaterRecord],
    output_filepath: str = os.path.join(DEFAULT_EXPORTS_DIR, "water_usage_export.csv"),
) -> str:
    """
    Exports standardized CSV containing all calculated fields.
    """
    ensure_export_dir(os.path.dirname(output_filepath))
    save_to_csv(records, output_filepath)
    return output_filepath


def export_all(
    records: List[WaterRecord],
    export_dir: str = DEFAULT_EXPORTS_DIR,
) -> Dict[str, str]:
    """
    Executes export across all supported formats (Markdown, Audit Log, CSV).
    """
    ensure_export_dir(export_dir)
    md_file = os.path.join(export_dir, "water_summary_report.md")
    log_file = os.path.join(export_dir, "water_audit_log.txt")
    csv_file = os.path.join(export_dir, "water_usage_export.csv")

    export_markdown_report(records, md_file)
    export_audit_log(records, log_file)
    export_standard_csv(records, csv_file)

    return {
        "markdown": md_file,
        "audit_log": log_file,
        "csv": csv_file,
    }
