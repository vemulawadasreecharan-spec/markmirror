"""
Water Usage Calculator - Application Entry Point
Domain: Environment & Sustainability | DataSpark Challenge Project #44

Main dispatcher supporting interactive terminal UI, lightweight Tkinter GUI,
automated dataset seeding, batch analytics, report generation, and self-testing.
"""

import sys
import argparse
import os

from water_calculator.cli import run_interactive_cli, show_analytics_summary, run_visual_export_workflow
from water_calculator.persistence import load_all, persist_all
from water_calculator.gui import launch_gui
from generate_sample_data import generate_sample_records, generate_legacy_import_csv


def main():
    parser = argparse.ArgumentParser(
        description="Water Usage Calculator - DataSpark Challenge Project #44 (Environment & Sustainability)"
    )
    parser.add_argument(
        "--gui",
        action="store_true",
        help="Launch the lightweight Tkinter Graphical User Interface (Stretch Feature)",
    )
    parser.add_argument(
        "--seed",
        action="store_true",
        help="Seed storage with 40 curated realistic records (normal, boundary, edge cases)",
    )
    parser.add_argument(
        "--analytics",
        action="store_true",
        help="Calculate and display cohort executive analytics summary in terminal",
    )
    parser.add_argument(
        "--export",
        action="store_true",
        help="Generate all visual Matplotlib plots, Markdown report, Audit log, and CSV exports",
    )
    parser.add_argument(
        "--test",
        action="store_true",
        help="Execute the full automated unit and integration test suite",
    )

    args = parser.parse_args()

    # Route based on flags
    if args.gui:
        print("[Launcher] Starting Water Usage Calculator Desktop GUI...")
        records, _ = load_all()
        launch_gui(records)
        return

    if args.seed:
        print("[Launcher] Seeding realistic sample dataset (40 records)...")
        records = generate_sample_records(40)
        persist_all(records)
        print(f"[Launcher] Successfully seeded and persisted {len(records)} records.")
        return

    if args.analytics:
        records, _ = load_all()
        show_analytics_summary(records, interactive=False)
        return

    if args.export:
        records, _ = load_all()
        run_visual_export_workflow(records, interactive=False)
        return

    if args.test:
        import unittest
        print("[Launcher] Running automated test suite...")
        suite = unittest.defaultTestLoader.discover("tests", pattern="test_*.py")
        runner = unittest.TextTestRunner(verbosity=2)
        result = runner.run(suite)
        sys.exit(0 if result.wasSuccessful() else 1)

    # Default to interactive terminal UI
    try:
        run_interactive_cli()
    except (KeyboardInterrupt, EOFError):
        print("\n[Application Terminated] Goodbye!")
        sys.exit(0)


if __name__ == "__main__":
    main()
