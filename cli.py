"""
Interactive Terminal Interface Module
Domain: Environment & Sustainability | DataSpark Challenge Project #44

Menu-driven command prompt facilitating seamless user interactions, guided
workflow steps, defensive validation loops, fixed-width tabular formatting,
pagination breaks, and ANSI color branding.
"""

import sys
import os
import datetime
from typing import List, Optional
from .models import WaterRecord
from .calculations import calculate_record, calculate_savings_potential
from .validator import (
    TerminalColors,
    colored,
    prompt_string,
    prompt_int,
    prompt_float,
    prompt_choice,
    prompt_bool,
    prompt_date,
)
from .persistence import (
    load_all,
    persist_all,
    DEFAULT_JSON_PATH,
    DEFAULT_CSV_PATH,
)
from .analytics import compute_analytics, filter_records
from .visualizer import generate_all_plots, render_terminal_bar_chart
from .exporter import export_all, export_markdown_report, export_audit_log, export_standard_csv
from .importer import import_csv_dataset


def clear_terminal() -> None:
    """Clears terminal screen cross-platform."""
    os.system("cls" if os.name == "nt" else "clear")


def print_banner() -> None:
    """Displays branded welcome screen and challenge context."""
    banner = f"""
{colored('================================================================================', TerminalColors.CYAN)}
{colored('  ██╗    ██╗ █████╗ ████████╗███████╗██████╗ ███╗   ███╗██╗██████╗ ██████╗  ██████╗ ██████╗ ', TerminalColors.CYAN)}
{colored('  ██║    ██║██╔══██╗╚══██╔══╝██╔════╝██╔══██╗████╗ ████║██║██╔══██╗██╔══██╗██╔═══██╗██╔══██╗', TerminalColors.BLUE)}
{colored('  ██║ █╗ ██║███████║   ██║   █████╗  ██████╔╝██╔████╔██║██║██████╔╝██████╔╝██║   ██║██████╔╝', TerminalColors.BLUE)}
{colored('  ██║███╗██║██╔══██║   ██║   ██╔══╝  ██╔══██╗██║╚██╔╝██║██║██╔══██╗██╔══██╗██║   ██║██╔══██╗', TerminalColors.CYAN)}
{colored('  ╚███╔███╔╝██║  ██║   ██║   ███████╗██║  ██║██║ ╚═╝ ██║██║██║  ██║██║  ██║╚██████╔╝██║  ██║', TerminalColors.CYAN)}
{colored('   ╚══╝╚══╝ ╚═╝  ╚═╝   ╚═╝   ╚══════╝╚═╝  ╚═╝╚═╝     ╚═╝╚═╝╚═╝  ╚═╝╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═╝', TerminalColors.BLUE)}
{colored('                      DataSpark Challenge — Project #44', TerminalColors.BOLD)}
{colored('                 Domain: Environment & Sustainability Engineering', TerminalColors.GREEN)}
{colored('================================================================================', TerminalColors.CYAN)}
"""
    print(banner)


def format_category_badge(cat: str) -> str:
    """Returns ANSI color-coded tier badge."""
    if cat == "Efficient":
        return colored("● Efficient", TerminalColors.GREEN)
    elif cat == "Moderate":
        return colored("● Moderate", TerminalColors.YELLOW)
    elif cat == "High":
        return colored("▲ High Usage", TerminalColors.RED)
    elif cat == "Critical Breach":
        return colored("✖ CRITICAL BREACH", TerminalColors.RED + TerminalColors.BOLD)
    return cat


def display_table_paginated(records: List[WaterRecord], page_size: int = 8) -> None:
    """
    Renders clean, fixed-width tabular display with pagination breaks.
    """
    if not records:
        print(f"\n{colored('ℹ No records available to display.', TerminalColors.YELLOW)}")
        input(f"\nPress {colored('Enter', TerminalColors.CYAN)} to return to main menu...")
        return

    total_records = len(records)
    total_pages = (total_records + page_size - 1) // page_size
    current_page = 0

    header = (
        f"{'#':<3} | {'REC ID':<20} | {'DATE':<10} | {'HOUSEHOLD NAME':<22} | "
        f"{'RES':<3} | {'DAILY (L)':<9} | {'L/CAPITA':<8} | {'STATUS':<20}"
    )
    divider = "-" * 110

    while True:
        clear_terminal()
        print_banner()
        print(
            f"{colored('STORED WATER USAGE RECORDS', TerminalColors.BOLD)} — "
            f"Page {current_page + 1} of {total_pages} (Total Records: {total_records})"
        )
        print(divider)
        print(colored(header, TerminalColors.CYAN))
        print(divider)

        start_idx = current_page * page_size
        end_idx = min(start_idx + page_size, total_records)

        for i in range(start_idx, end_idx):
            r = records[i]
            badge = format_category_badge(r.efficiency_category)
            print(
                f"{i + 1:<3} | {r.record_id:<20} | {r.date:<10} | {r.household_name[:22]:<22} | "
                f"{r.household_size:<3} | {r.total_daily_liters:>9.1f} | {r.per_capita_daily_liters:>8.1f} | {badge}"
            )
            if r.warning_flags:
                for w in r.warning_flags:
                    print(f"    {colored('↳ ' + w, TerminalColors.YELLOW)}")

        print(divider)
        controls = []
        if current_page > 0:
            controls.append("[P] Previous Page")
        if current_page < total_pages - 1:
            controls.append("[N] Next Page")
        controls.append("[V] View Record Detail")
        controls.append("[Q] Return to Main Menu")

        print(f"Options: {colored(' | '.join(controls), TerminalColors.CYAN)}")
        choice = input(f"{colored('Enter command', TerminalColors.BOLD)}: ").strip().lower()

        if choice == "n" and current_page < total_pages - 1:
            current_page += 1
        elif choice == "p" and current_page > 0:
            current_page -= 1
        elif choice == "v":
            rec_num = prompt_int(
                "Enter record row number to inspect",
                min_val=1,
                max_val=total_records,
            )
            inspect_record_detail(records[rec_num - 1])
        elif choice in ("q", ""):
            break


def inspect_record_detail(rec: WaterRecord) -> None:
    """Shows full breakdown and conservation tips for a single record."""
    clear_terminal()
    print_banner()
    print(f"{colored('DETAILED RECORD AUDIT VIEW', TerminalColors.BOLD)}: {rec.record_id}")
    print("=" * 80)
    print(f"Date Recorded      : {rec.date}")
    print(f"Household Name     : {rec.household_name}")
    print(f"Household Size     : {rec.household_size} person(s)")
    print(f"Postal Code        : {rec.postal_code}")
    print("-" * 80)
    print(colored("DAILY ACTIVITY INPUTS & USAGE VOLUMES:", TerminalColors.CYAN))
    print(f"  • Showers         : {rec.shower_count} / day @ {rec.shower_duration_min} min ({rec.showerhead_type}) -> {rec.daily_shower_liters:,.1f} L")
    print(f"  • Toilet Flushes  : {rec.flush_count} / day ({rec.toilet_type}) -> {rec.daily_toilet_liters:,.1f} L")
    print(f"  • Faucets / Sinks : {rec.faucet_runtime_min} min (aerator={rec.faucet_aerator}) -> {rec.daily_faucet_liters:,.1f} L")
    print(f"  • Dishwashing     : {rec.dishwashing_cycles} / day ({rec.dishwashing_method}) -> {rec.daily_dishwashing_liters:,.1f} L")
    print(f"  • Laundry Loads   : {rec.laundry_loads_per_week} / week ({rec.washing_machine_type}) -> {rec.daily_laundry_liters:,.1f} L/day")
    print(f"  • Irrigation      : {rec.garden_irrigation_min} min/day ({rec.irrigation_type}) -> {rec.daily_garden_liters:,.1f} L")
    print(f"  • Car Washing     : {rec.car_wash_count_weekly} / week -> {rec.daily_car_wash_liters:,.1f} L/day")
    print(f"  • Cooking/Drinking: {rec.daily_cooking_drinking_liters:,.1f} L/day")
    print("-" * 80)
    print(colored("AGGREGATE SUSTAINABILITY METRICS:", TerminalColors.GREEN))
    print(f"  • Total Daily Usage      : {colored(f'{rec.total_daily_liters:,.1f} Liters', TerminalColors.BOLD)}")
    print(f"  • Per-Capita Daily Usage : {colored(f'{rec.per_capita_daily_liters:,.1f} L/person/day', TerminalColors.BOLD)}")
    print(f"  • Monthly Projected      : {rec.monthly_estimated_liters:,.1f} L ({rec.monthly_estimated_m3:,.2f} m3)")
    print(f"  • Annual Projected       : {rec.annual_estimated_m3:,.2f} m3/year")
    print(f"  • Status Category        : {format_category_badge(rec.efficiency_category)}")

    if rec.warning_flags:
        print(f"\n{colored('ACTIVE THRESHOLD WARNINGS & ANOMALIES:', TerminalColors.RED)}")
        for w in rec.warning_flags:
            print(f"  ⚠️  {w}")

    # Savings potential
    savings = calculate_savings_potential(rec)
    if savings.get("total_daily_savings", 0) > 0:
        print(f"\n{colored('RETROFIT WATER CONSERVATION POTENTIAL:', TerminalColors.YELLOW)}")
        print(f"  Potential Daily Savings   : {savings['total_daily_savings']:,.1f} Liters / day")
        print(f"  Potential Annual Savings  : {savings['annual_m3_savings']:,.2f} m3 / year")
        for k, v in savings.items():
            if k not in ("total_daily_savings", "monthly_m3_savings", "annual_m3_savings") and v > 0:
                print(f"    - {k.title()}: Save {v:,.1f} L/day")

    print("=" * 80)
    input(f"\nPress {colored('Enter', TerminalColors.CYAN)} to return to records table...")


def guided_new_entry_workflow() -> Optional[WaterRecord]:
    """
    Step-by-step guided data entry workflow with real-time defensive validation.
    """
    clear_terminal()
    print_banner()
    print(colored("GUIDED STEP-BY-STEP WATER USAGE DATA ENTRY", TerminalColors.BOLD))
    print("Please answer the following prompts. Input validation will sanitize every entry.\n")

    # Step 1: Basic Info
    print(colored("--- Step 1: Household Profile ---", TerminalColors.CYAN))
    today_iso = datetime.date.today().isoformat()
    date_val = prompt_date("Date of measurement", default_today=True)
    household_name = prompt_string(
        "Household identifier / Family name",
        min_len=2,
        max_len=50,
        default="Greenwood Family",
    )
    household_size = prompt_int(
        "Household size (number of permanent residents)",
        min_val=1,
        max_val=30,
        default=3,
    )
    postal_code = prompt_string(
        "Postal / Zip Code", min_len=1, max_len=12, default="560001"
    )

    # Step 2: Showers
    print(colored("\n--- Step 2: Shower Activity ---", TerminalColors.CYAN))
    shower_count = prompt_int(
        "Total showers taken per day across the household",
        min_val=0,
        max_val=50,
        default=household_size,
    )
    shower_duration = prompt_float(
        "Average duration per shower in minutes",
        min_val=1.0,
        max_val=90.0,
        default=8.0,
    )
    showerhead_type = prompt_choice(
        "Select Showerhead Type",
        choices=["low_flow", "standard", "high_pressure"],
        choice_labels={
            "low_flow": "Low-Flow / Aerated (6.0 L/min)",
            "standard": "Standard Modern (9.5 L/min)",
            "high_pressure": "High Pressure / Unthrottled (12.0 L/min)",
        },
        default="standard",
    )

    # Step 3: Toilet
    print(colored("\n--- Step 3: Toilet Flushes ---", TerminalColors.CYAN))
    flush_count = prompt_int(
        "Total toilet flushes per day across the household",
        min_val=0,
        max_val=100,
        default=household_size * 4,
    )
    toilet_type = prompt_choice(
        "Select Toilet Fixture Type",
        choices=["ultra_low_flow", "dual_flush", "standard"],
        choice_labels={
            "ultra_low_flow": "Ultra-Low Flow (4.0 L/flush)",
            "dual_flush": "Modern Dual-Flush (5.0 L/flush)",
            "standard": "Conventional Older Toilet (11.0 L/flush)",
        },
        default="standard",
    )

    # Step 4: Faucets & Sinks
    print(colored("\n--- Step 4: Faucets & Taps ---", TerminalColors.CYAN))
    faucet_runtime = prompt_float(
        "Cumulative faucet running time (handwashing, brushing, prep) in minutes",
        min_val=0.0,
        max_val=300.0,
        default=12.0,
    )
    faucet_aerator = prompt_bool("Are water-saving faucet aerators installed?", default=False)

    # Step 5: Dishwashing
    print(colored("\n--- Step 5: Kitchen Dishwashing ---", TerminalColors.CYAN))
    dish_method = prompt_choice(
        "Primary Dishwashing Method",
        choices=["dishwasher", "handwash"],
        choice_labels={
            "dishwasher": "Dishwasher Appliance (15.0 L/cycle)",
            "handwash": "Manual Sink Handwashing (28.0 L/session)",
        },
        default="handwash",
    )
    dish_cycles = prompt_float(
        "Number of cycles or dishwashing sessions per day",
        min_val=0.0,
        max_val=10.0,
        default=1.5,
    )

    # Step 6: Laundry
    print(colored("\n--- Step 6: Laundry Operations ---", TerminalColors.CYAN))
    laundry_loads = prompt_float(
        "Number of washing machine loads per week",
        min_val=0.0,
        max_val=40.0,
        default=3.0,
    )
    washer_type = prompt_choice(
        "Washing Machine Type",
        choices=["high_efficiency", "front_load", "top_load"],
        choice_labels={
            "high_efficiency": "High-Efficiency Front Loader (45 L/load)",
            "front_load": "Standard Front Loader (55 L/load)",
            "top_load": "Conventional Top Loader (125 L/load)",
        },
        default="top_load",
    )

    # Step 7: Outdoor & Special
    print(colored("\n--- Step 7: Outdoor Irrigation & Vehicles ---", TerminalColors.CYAN))
    garden_min = prompt_float(
        "Daily garden/lawn watering duration in minutes",
        min_val=0.0,
        max_val=360.0,
        default=0.0,
    )
    irrigation_type = "none"
    if garden_min > 0:
        irrigation_type = prompt_choice(
            "Irrigation System Type",
            choices=["drip", "hose", "sprinkler"],
            choice_labels={
                "drip": "Micro-Drip System (4.0 L/min)",
                "hose": "Handheld Garden Hose (16.0 L/min)",
                "sprinkler": "Lawn Sprinkler (19.0 L/min)",
            },
            default="hose",
        )

    car_washes = prompt_float(
        "Average weekly vehicle washes at home",
        min_val=0.0,
        max_val=10.0,
        default=0.0,
    )
    cooking_liters = prompt_float(
        "Daily water volume for direct cooking & drinking (Liters)",
        min_val=1.0,
        max_val=100.0,
        default=float(household_size * 4),
    )
    notes = prompt_string("Optional record notes / tags", allow_blank=True, max_len=100)

    # Construct and calculate
    record = WaterRecord(
        record_id="",
        date=date_val,
        household_name=household_name,
        household_size=household_size,
        postal_code=postal_code,
        shower_count=shower_count,
        shower_duration_min=shower_duration,
        showerhead_type=showerhead_type,
        flush_count=flush_count,
        toilet_type=toilet_type,
        faucet_runtime_min=faucet_runtime,
        faucet_aerator=faucet_aerator,
        dishwashing_method=dish_method,
        dishwashing_cycles=dish_cycles,
        laundry_loads_per_week=laundry_loads,
        washing_machine_type=washer_type,
        garden_irrigation_min=garden_min,
        irrigation_type=irrigation_type,
        car_wash_count_weekly=car_washes,
        cooking_drinking_liters=cooking_liters,
        notes=notes,
    )

    calculate_record(record)

    # Show live summary
    print(f"\n{colored('================ COMPUTED ESTIMATE RESULTS ================', TerminalColors.GREEN)}")
    print(f"Record Assigned ID     : {record.record_id}")
    print(f"Total Daily Consumption: {colored(f'{record.total_daily_liters:,.1f} Liters/day', TerminalColors.BOLD)}")
    print(f"Per-Capita Daily Usage : {colored(f'{record.per_capita_daily_liters:,.1f} L/person/day', TerminalColors.BOLD)}")
    print(f"Sustainability Status  : {format_category_badge(record.efficiency_category)}")
    print(f"Monthly Projected      : {record.monthly_estimated_m3:,.2f} m3 ({record.monthly_estimated_liters:,.1f} L)")

    if record.warning_flags:
        print(f"\n{colored('Warnings Detected:', TerminalColors.RED)}")
        for w in record.warning_flags:
            print(f"  ⚠️  {w}")

    confirm = prompt_bool("\nCommit and persist this record to database?", default=True)
    if confirm:
        return record
    else:
        print(colored("Record discarded upon user request.", TerminalColors.YELLOW))
        return None


def show_analytics_summary(records: List[WaterRecord], interactive: bool = True) -> None:
    """Displays comprehensive analytics metrics and ANSI terminal charts."""
    clear_terminal()
    print_banner()
    if not records:
        print(colored("No records found in storage. Analytics cannot be calculated.", TerminalColors.YELLOW))
        if interactive:
            input("\nPress Enter to return...")
        return

    metrics = compute_analytics(records)

    print(colored("EXECUTIVE SUMMARY & SUSTAINABILITY ANALYTICS", TerminalColors.BOLD))
    print("=" * 80)
    print(f"Total Records Evaluated : {metrics.total_records} entries across {metrics.unique_households} distinct households")
    print(f"Total Monitored Population: {metrics.total_population} individuals")
    print("-" * 80)
    print(colored("AGGREGATE WATER DISCHARGE METRICS:", TerminalColors.CYAN))
    print(f"  • Grand Total Daily Use : {metrics.total_daily_liters:,.1f} L/day ({metrics.total_daily_m3:,.2f} m3/day)")
    print(f"  • Projected Monthly Use : {metrics.total_monthly_m3:,.2f} m3/month")
    print(f"  • Projected Annual Use  : {metrics.total_annual_m3:,.2f} m3/year")
    print(f"  • Mean Household Daily  : {metrics.mean_household_daily_liters:,.1f} L/day (± {metrics.std_household_daily_liters:.1f} L)")
    print(f"  • Median Household Daily: {metrics.median_household_daily_liters:,.1f} L/day")
    print("-" * 80)
    print(colored("PER-CAPITA BENCHMARKS & CONSERVATION COMPLIANCE:", TerminalColors.GREEN))
    print(f"  • Mean Per-Capita Daily : {metrics.mean_per_capita_daily_liters:,.1f} L/person/day")
    print(f"  • Median Per-Capita     : {metrics.median_per_capita_daily_liters:,.1f} L/person/day")
    print(f"  • Range                 : {metrics.min_per_capita_daily_liters:,.1f} L (min) to {metrics.max_per_capita_daily_liters:,.1f} L (max)")
    print(f"  • Sustainable Compliance: {colored(f'{metrics.sustainable_compliance_rate:.1f}%', TerminalColors.BOLD)} (Target <= 120 L/day)")
    print(f"  • Critical Limit Breaches: {colored(str(metrics.critical_breaches), TerminalColors.RED if metrics.critical_breaches > 0 else TerminalColors.GREEN)} households")
    print(f"  • Total Warning Flags   : {metrics.total_warnings}")

    print("-" * 80)
    print(colored("SUSTAINABILITY TIERS DISTRIBUTION:", TerminalColors.YELLOW))
    for cat, count in metrics.tier_counts.items():
        pct = metrics.tier_percentages.get(cat, 0.0)
        badge = format_category_badge(cat)
        print(f"  {badge:<25} : {count:>3} households ({pct:>5.1f}%)")

    # In-terminal visual chart for activity breakdown
    print(render_terminal_bar_chart("ACTIVITY CONSUMPTION BREAKDOWN (Liters/Day)", metrics.activity_volumes, unit="L"))

    # Conservation Impact
    print("\n" + "=" * 80)
    print(colored("POTENTIAL COHORT CONSERVATION SAVINGS:", TerminalColors.GREEN))
    print(f"  • Daily Water Savings Opportunity : {colored(f'{metrics.aggregate_daily_savings_liters:,.1f} Liters / day', TerminalColors.BOLD)}")
    print(f"  • Annual Environmental Offset     : {colored(f'{metrics.aggregate_annual_savings_m3:,.2f} m3 / year', TerminalColors.BOLD)}")
    print("=" * 80)
    if interactive:
        input(f"\nPress {colored('Enter', TerminalColors.CYAN)} to return to main menu...")


def search_query_workflow(records: List[WaterRecord]) -> None:
    """Interactive search & query workflow allowing multi-criterion filtering."""
    clear_terminal()
    print_banner()
    print(colored("RECORD QUERY & SEARCH FILTER", TerminalColors.BOLD))
    print("Filter stored records by keywords, category, per-capita limits, or anomalies.\n")

    kw = prompt_string("Search keyword (household name, ID, notes) [Leave blank to skip]", allow_blank=True)
    cat = prompt_choice(
        "Filter by Efficiency Category",
        choices=["ALL", "Efficient", "Moderate", "High", "Critical Breach"],
        default="ALL",
    )
    warnings_only = prompt_bool("Display only records with warning flags / anomalies?", default=False)

    filtered = filter_records(
        records,
        keyword=kw if kw else None,
        category=cat if cat != "ALL" else None,
        has_warnings=True if warnings_only else None,
    )

    print(f"\nFound {len(filtered)} matching record(s).")
    input(f"Press {colored('Enter', TerminalColors.CYAN)} to view results in table...")
    display_table_paginated(filtered)


def run_bulk_import_workflow(records: List[WaterRecord]) -> List[WaterRecord]:
    """Guides user through bulk CSV import with validation report."""
    clear_terminal()
    print_banner()
    print(colored("BULK CSV DATASET INGESTION", TerminalColors.BOLD))
    print("Ingests legacy or external CSV water usage records with format validation.\n")

    default_legacy_path = os.path.join(".", "data", "legacy_import_sample.csv")
    filepath = prompt_string(
        "Enter CSV file path to import",
        min_len=3,
        default=default_legacy_path if os.path.exists(default_legacy_path) else "",
    )

    if not os.path.exists(filepath):
        print(f"\n{colored('✖ Error:', TerminalColors.RED)} File '{filepath}' does not exist.")
        input("\nPress Enter to return...")
        return records

    report = import_csv_dataset(filepath)
    print("\n" + "=" * 70)
    print(colored(report.summary(), TerminalColors.CYAN))
    print("=" * 70)

    if report.successful_count > 0:
        action = prompt_choice(
            "Select import action",
            choices=["append", "replace", "cancel"],
            choice_labels={
                "append": f"Append {report.successful_count} records to existing {len(records)} records",
                "replace": f"Replace all existing records with {report.successful_count} imported records",
                "cancel": "Cancel import and make no changes",
            },
            default="append",
        )

        if action == "append":
            records.extend(report.records)
            persist_all(records)
            print(f"\n{colored('✔ Success:', TerminalColors.GREEN)} Appended {report.successful_count} records. New total: {len(records)}.")
        elif action == "replace":
            records = report.records
            persist_all(records)
            print(f"\n{colored('✔ Success:', TerminalColors.GREEN)} Replaced dataset with {report.successful_count} records.")
        else:
            print(colored("Import cancelled. No changes made.", TerminalColors.YELLOW))

    input(f"\nPress {colored('Enter', TerminalColors.CYAN)} to return...")
    return records


def run_visual_export_workflow(records: List[WaterRecord], interactive: bool = True) -> None:
    """Generates visual charts (Matplotlib) and reports."""
    clear_terminal()
    print_banner()
    print(colored("GENERATE VISUAL PLOTS & MULTI-FORMAT EXPORTS", TerminalColors.BOLD))
    print("Generating Matplotlib trend plots, distribution histograms, and reports...\n")

    if not records:
        print(colored("No records available to export.", TerminalColors.YELLOW))
        if interactive:
            input("\nPress Enter to return...")
        return

    plots = generate_all_plots(records)
    print(colored("Matplotlib Visual Charts Generation:", TerminalColors.CYAN))
    for name, path in plots.items():
        if path:
            print(f"  ✔ Generated {name.title()} Chart: {path}")
        else:
            print(f"  ⚠ {name.title()} Chart: Matplotlib not available or bypassed.")

    exported = export_all(records)
    print(f"\n{colored('Multi-Format Reports Export:', TerminalColors.GREEN)}")
    print(f"  ✔ Markdown Report    : {exported['markdown']}")
    print(f"  ✔ Plain-Text Audit   : {exported['audit_log']}")
    print(f"  ✔ Standardized CSV   : {exported['csv']}")

    print(f"\n{colored('All visual charts and reports successfully updated in ./exports/', TerminalColors.BOLD)}")
    if interactive:
        input(f"\nPress {colored('Enter', TerminalColors.CYAN)} to return...")


def seed_sample_dataset_workflow(records: List[WaterRecord]) -> List[WaterRecord]:
    """Seeds 35-50 realistic records into storage."""
    from ..generate_sample_data import generate_sample_records  # will be imported
    clear_terminal()
    print_banner()
    print(colored("SEED REALISTIC TEST DATASET (35–50 Records)", TerminalColors.BOLD))
    print("This utility generates realistic household records representing varied test cases:")
    print("  • Normal residential households (families of 2–5)")
    print("  • Eco-conscious single-person apartments (Efficient tier)")
    print("  • Suburban properties with lawn irrigation (High/Critical tiers)")
    print("  • Boundary cases (precisely at 120 L and 200 L benchmarks)")
    print("  • Edge cases (zero irrigation, high faucet runtime)\n")

    confirm = prompt_bool("Do you want to seed the realistic sample dataset now?", default=True)
    if not confirm:
        return records

    try:
        from generate_sample_data import generate_sample_records
        sample_records = generate_sample_records(count=40)
    except ImportError:
        # Fallback if imported from package
        from .sample_data_generator import generate_sample_records
        sample_records = generate_sample_records(count=40)

    action = prompt_choice(
        "Choose seeding strategy",
        choices=["replace", "append"],
        choice_labels={
            "replace": "Replace existing storage with 40 realistic sample records",
            "append": "Append sample records to current storage",
        },
        default="replace",
    )

    if action == "replace":
        records = sample_records
    else:
        records.extend(sample_records)

    persist_all(records)
    print(f"\n{colored('✔ Success:', TerminalColors.GREEN)} Database now contains {len(records)} verified records.")
    input(f"\nPress {colored('Enter', TerminalColors.CYAN)} to return...")
    return records


def run_interactive_cli() -> None:
    """Primary navigation dispatch loop connecting user actions to backend handlers."""
    # 1. Initialize storage and load records
    records, load_logs = load_all()

    while True:
        clear_terminal()
        print_banner()
        rec_count = len(records)
        print(
            f"  System Status: {colored('ONLINE', TerminalColors.GREEN)} | "
            f"Stored Records: {colored(str(rec_count), TerminalColors.BOLD)} | "
            f"Persistence: JSON & CSV"
        )
        print("=" * 80)
        print(f"  [{colored('1', TerminalColors.CYAN)}] Record New Water Usage Entry (Guided Input + Validation)")
        print(f"  [{colored('2', TerminalColors.CYAN)}] View Stored Records (Paginated Table Browser)")
        print(f"  [{colored('3', TerminalColors.CYAN)}] Search & Query Records (Keywords, Categories, Warnings)")
        print(f"  [{colored('4', TerminalColors.CYAN)}] Executive Summary & Sustainability Analytics")
        print(f"  [{colored('5', TerminalColors.CYAN)}] Generate Visual Charts & Trend Plots (Matplotlib)")
        print(f"  [{colored('6', TerminalColors.CYAN)}] Multi-Format Summary Export (Markdown, Audit Log, CSV)")
        print(f"  [{colored('7', TerminalColors.CYAN)}] Bulk Dataset Import (Ingest CSV with Error Logs)")
        print(f"  [{colored('8', TerminalColors.CYAN)}] Seed Realistic Test Dataset (40 Curated Records)")
        print(f"  [{colored('9', TerminalColors.CYAN)}] Launch Graphical User Interface (Tkinter GUI - Stretch)")
        print(f"  [{colored('0', TerminalColors.CYAN)}] Exit Application")
        print("=" * 80)

        choice = input(f"{colored('Select an option (0–9)', TerminalColors.BOLD)}: ").strip()

        if choice == "1":
            new_rec = guided_new_entry_workflow()
            if new_rec:
                records.append(new_rec)
                persist_all(records)
                print(f"\n{colored('✔ Record committed and persisted successfully.', TerminalColors.GREEN)}")
                input("Press Enter to continue...")
        elif choice == "2":
            display_table_paginated(records)
        elif choice == "3":
            search_query_workflow(records)
        elif choice == "4":
            show_analytics_summary(records)
        elif choice == "5":
            run_visual_export_workflow(records)
        elif choice == "6":
            run_visual_export_workflow(records)
        elif choice == "7":
            records = run_bulk_import_workflow(records)
        elif choice == "8":
            records = seed_sample_dataset_workflow(records)
        elif choice == "9":
            try:
                from .gui import launch_gui
                print(f"\n{colored('Launching Tkinter GUI...', TerminalColors.GREEN)}")
                launch_gui(records)
            except Exception as e:
                print(f"\n{colored('✖ Could not launch GUI:', TerminalColors.RED)} {e}")
                input("\nPress Enter to continue...")
        elif choice in ("0", "exit", "quit", "q"):
            print(f"\n{colored('Thank you for using Water Usage Calculator. Goodbye!', TerminalColors.GREEN)}")
            sys.exit(0)
        else:
            print(f"  {colored('✖ Error:', TerminalColors.RED)} Invalid option '{choice}'. Enter 0 to 9.")
            input("Press Enter to try again...")
