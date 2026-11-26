# Water Usage Calculator (DataSpark Challenge Project #44)
**Domain:** Environment & Sustainability | **Hackathon Mentor Guide**

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Tests Passing](https://img.shields.io/badge/tests-22%20passed-brightgreen.svg)](run_tests.py)
[![Persistence](https://img.shields.io/badge/persistence-JSON%20%26%20CSV-teal.svg)](data/)
[![GUI Available](https://img.shields.io/badge/GUI-Tkinter%209.0-orange.svg)](water_calculator/gui.py)

---

## 1. Problem Context & Objective
In academic and everyday environments, stakeholders frequently experience friction when attempting to estimate household water use from simple daily activity inputs manually or with fragmented tools. Without an integrated, automated utility, records are susceptible to calculation errors, misplaced entries, and delayed status insights. Existing software solutions are often enterprise-grade, requiring steep learning curves, expensive licenses, or intrusive network setups unsuited for rapid local workflows.

**Water Usage Calculator** resolves this challenge by delivering a focused, accessible Python application engineered to streamline data handling, validate entries, and present actionable summaries.

---

## 2. Architecture & Tech Stack

```
markmirror_website/
├── water_calculator/               # Modular application core package
│   ├── __init__.py                 # Package initializer
│   ├── models.py                   # Dataclasses & schema models (WaterRecord, ActivityBreakdown)
│   ├── calculations.py             # Computational logic engine, flow rates & benchmarks
│   ├── validator.py                # Defensive input validation, regex sanitization, range checks
│   ├── persistence.py              # Dual JSON/CSV serialization & corruption auto-recovery
│   ├── analytics.py                # Executive summary metrics, per-capita indicators & search
│   ├── visualizer.py               # Matplotlib plotting (4 chart types) & ANSI terminal charts
│   ├── exporter.py                 # Markdown, Plain-Text Audit Log, and CSV exporters
│   ├── importer.py                 # Bulk CSV dataset ingestion with diagnostic error logs
│   ├── cli.py                      # Interactive menu-driven terminal interface with pagination
│   └── gui.py                      # Lightweight Tkinter GUI (Stretch feature)
├── data/
│   ├── sample_water_records.csv    # 40 realistic records (normal, boundary, edge cases)
│   ├── sample_water_records.json   # 40 realistic records in JSON format
│   ├── water_records.json          # Live persistence JSON database
│   ├── water_records.csv           # Live persistence CSV database
│   └── legacy_import_sample.csv    # Sample dataset testing bulk CSV ingestion diagnostics
├── exports/
│   ├── water_summary_report.md     # Auto-generated Markdown executive report
│   ├── water_audit_log.txt         # Formal compliance plain-text audit trail
│   ├── water_usage_export.csv      # Standardized CSV data export
│   └── plots/                      # High-resolution Matplotlib visualizations
│       ├── water_usage_breakdown.png   # Donut chart of water use by activity
│       ├── daily_trend_chart.png       # Chronological trend chart with benchmark lines
│       ├── per_capita_distribution.png # Cohort consumption histogram
│       └── household_comparison.png    # Top consumers vs efficient comparison bar chart
├── tests/                          # Automated unit and integration test suite
│   ├── __init__.py
│   ├── test_calculations.py        # Computational formulas, fixtures & conversion tests
│   ├── test_validator.py           # Defensive boundary checks & invalid input rejection
│   ├── test_persistence.py         # JSON/CSV persistence & corrupted file auto-recovery
│   ├── test_analytics.py           # Metrics aggregation & multi-criterion search filtering
│   ├── test_importer.py            # Bulk CSV import with row-by-row error logging
│   └── test_exporter.py            # Verification of Markdown, audit log, and CSV exports
├── main.py                         # Application CLI & GUI launcher
├── run_tests.py                    # Test suite runner
├── generate_sample_data.py         # Realistic sample dataset generation script
└── requirements.txt                # Dependencies (matplotlib, numpy)
```

---

## 3. Core Features (Must-Have)

1. **Interactive Terminal Interface:**
   - Menu-driven command prompt with clear numbered options and ANSI color formatting.
   - Branded welcome banner with DataSpark challenge metadata.
   - Clean tabular browser with pagination breaks, column alignments, and record inspection.

2. **Defensive Input Validation:**
   - Real-time sanitization and boundary checks (`prompt_int`, `prompt_float`, `prompt_choice`, `prompt_string`, `prompt_date`, `prompt_bool`).
   - Loop-until-valid routines that never crash on non-numeric, blank, negative, or out-of-range inputs.

3. **Core Business Logic Engine:**
   - Verified hydrologic formulas across all core daily activities:
     - **Showers:** Low-flow (6.0 L/min), standard (9.5 L/min), high-pressure (12.0 L/min)
     - **Toilets:** Ultra-low (4.0 L/flush), dual-flush (5.0 L/flush), standard (11.0 L/flush)
     - **Faucets:** Aerator equipped (4.5 L/min) vs un-aerated (7.5 L/min)
     - **Dishwashing:** EnergyStar dishwasher (15.0 L/cycle) vs handwashing (28.0 L/session)
     - **Laundry:** Front-load / High-efficiency (45–55 L/load) vs top-loader (125 L/load)
     - **Irrigation:** Micro-drip (4.0 L/min) vs hose (16.0 L/min) vs sprinkler (19.0 L/min)
     - **Vehicle washing:** Bucket wash vs unthrottled hose
     - **Cooking & drinking:** Baseline potable supply
   - Household totals, daily per capita, projected monthly ($m^3$), and annual consumption.

4. **Local Data Persistence:**
   - Dual persistence in structured JSON (`data/water_records.json`) and CSV (`data/water_records.csv`).
   - **Corrupted/Missing File Auto-Recovery:** Detects `FileNotFoundError` and `JSONDecodeError`, archives corrupted files to timestamped `.bak` files, and re-initializes valid templates automatically.

5. **Record Query & Search:**
   - Search by keyword (household name, record ID, notes).
   - Filter by sustainability tier (Efficient, Moderate, High, Critical Breach).
   - Filter by date range and threshold anomalies.

6. **Executive Summary Generation:**
   - Cohort totals, mean, median, standard deviation, and per-capita indicators.
   - Activity distribution percentages and sustainability compliance rate.
   - Retrofit potential: calculates exact daily Liters and annual $m^3$ savings if fixtures are upgraded.

7. **Visual Data Plotting:**
   - Publication-quality Matplotlib charts saved to `exports/plots/`:
     - `water_usage_breakdown.png` (Donut chart with activity percentages)
     - `daily_trend_chart.png` (Time series with WHO and Sustainable benchmark lines)
     - `per_capita_distribution.png` (Histogram with tier partitions)
     - `household_comparison.png` (Top consumers vs water-efficient homes)
   - In-terminal ANSI/Unicode horizontal bar charts for quick console review.
   - Defensive fallback catching `ImportError` gracefully if graphical libraries are omitted.

---

## 4. Stretch Features (Good-to-Have)

- **Multi-Format Summary Export:**
  - `exports/water_summary_report.md`: Markdown report formatted with KPI tables, activity breakdowns, and actionable tips.
  - `exports/water_audit_log.txt`: Standardized sequential plain-text audit trail with timestamps and flag status.
  - `exports/water_usage_export.csv`: RFC 4180 compliant CSV export for spreadsheet software.

- **Threshold Warning Indicators:**
  - Automated flags:
    - 🚨 `CRITICAL LIMIT BREACH` (Daily per-capita > 300 L benchmark)
    - ⚠️ `THRESHOLD WARNING` (Elevated usage > 200 L/capita/day)
    - ⚠️ `OUTDOOR IRRIGATION WARNING` (Garden usage > 350 L/day)
    - 🔍 `ANOMALY DETECTION` (Faucet runtime > 150 min/day or usage < 50 L WHO minimum)

- **Interactive TUI / GUI Enhancement:**
  - Lightweight desktop GUI built with standard `tkinter` and `ttk`.
  - Live calculation preview, search bar, sortable Treeview table, and **embedded Matplotlib canvas**!

- **Bulk Dataset Ingestion:**
  - Ingests legacy CSV files with header aliasing (e.g. `members` -> `household_size`).
  - Row-by-row validation with line numbers, rejection diagnostics, and an execution summary report.

---

## 5. How to Run

### Requirements
- Python 3.10+ (tested on Python 3.14)
- `pip install -r requirements.txt` (installs `matplotlib` and `numpy`)

### Commands

1. **Launch Interactive Terminal Interface:**
   ```bash
   python main.py
   ```

2. **Launch Desktop Graphical Interface (GUI - Stretch):**
   ```bash
   python main.py --gui
   ```

3. **Display Executive Summary Analytics in Terminal:**
   ```bash
   python main.py --analytics
   ```

4. **Generate All Visual Plots and Multi-Format Exports:**
   ```bash
   python main.py --export
   ```

5. **Seed 40 Curated Realistic Sample Records:**
   ```bash
   python main.py --seed
   ```

6. **Run Full Automated Test Suite (22 Tests):**
   ```bash
   python run_tests.py
   # or
   python main.py --test
   ```

---

## 6. What a Good Demo Looks Like (Hackathon Presentation Script)

1. **Branded Launch:**
   Run `python main.py`. Point out the clean welcome banner, system status indicator, and clear menu options (0–9).
2. **Defensive Input Validation in Action:**
   Choose Option `1` (Record New Entry). Intentionally enter invalid data:
   - Type `"abc"` or negative numbers for shower count or duration to demonstrate real-time correction loops.
   - Enter a valid household and observe the live computation preview before committing to storage.
3. **Database Inspection & Pagination:**
   Choose Option `2` (View Stored Records). Show the paginated table with ANSI color-coded tier badges (● Efficient, ● Moderate, ▲ High, ✖ CRITICAL BREACH).
4. **Cohort Analytics & Visual Bar Charts:**
   Choose Option `4` (Executive Summary). Showcase aggregate volumes, compliance rate, and the in-terminal Unicode bar charts.
5. **Persistence Across Restarts:**
   Exit the program (`0`), then immediately run `python main.py --analytics` to prove that state survives program restarts via local JSON & CSV.
6. **Multi-Format Exports & Visual Plots:**
   Run `python main.py --export`. Open `exports/water_summary_report.md` and display the generated PNG charts in `exports/plots/`.
7. **Bulk Ingestion Diagnostics:**
   Choose Option `7` (Bulk Import) in the CLI and specify `data/legacy_import_sample.csv` to showcase the row-by-row error logs catching invalid dates, strings, and negative values.
8. **Optional GUI Demo:**
   Run `python main.py --gui` to demonstrate the Tkinter desktop dashboard with embedded Matplotlib visualizations.
