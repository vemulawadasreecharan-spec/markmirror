"""
Visual Data Plotting Module
Domain: Environment & Sustainability | DataSpark Challenge Project #44

Integrates Matplotlib for generating high-resolution trend charts, activity donut
distributions, and per-capita histograms for exported reports. Includes defensive
fallbacks catching ImportError/DisplayError and in-terminal ANSI bar charts.
"""

import os
from typing import List, Dict, Optional
from .models import WaterRecord
from .analytics import compute_analytics, ExecutiveMetrics

DEFAULT_PLOTS_DIR = os.path.join(".", "exports", "plots")


def ensure_plot_dir(directory: str = DEFAULT_PLOTS_DIR) -> None:
    if not os.path.exists(directory):
        os.makedirs(directory, exist_ok=True)


def generate_all_plots(
    records: List[WaterRecord], output_dir: str = DEFAULT_PLOTS_DIR
) -> Dict[str, Optional[str]]:
    """
    Generates publication-ready Matplotlib charts saved to output_dir.
    Returns dictionary mapping chart names to their filepaths (or None if failed).
    """
    ensure_plot_dir(output_dir)
    results: Dict[str, Optional[str]] = {
        "breakdown": None,
        "trend": None,
        "distribution": None,
        "comparison": None,
    }

    if not records:
        return results

    try:
        import matplotlib
        matplotlib.use("Agg")  # Non-interactive, headless backend safe for all environments
        import matplotlib.pyplot as plt
        import numpy as np
    except ImportError as e:
        print(f"[Visualizer Notice] Matplotlib is not available ({e}). Using terminal charts.")
        return results

    metrics = compute_analytics(records)

    # 1. Activity Breakdown Donut Chart
    try:
        breakdown_path = os.path.join(output_dir, "water_usage_breakdown.png")
        labels = []
        sizes = []
        colors_map = {
            "shower": "#3b82f6",       # Blue
            "toilet": "#06b6d4",       # Cyan
            "faucet": "#10b981",       # Emerald
            "dishwashing": "#f59e0b",  # Amber
            "laundry": "#8b5cf6",      # Purple
            "garden": "#22c55e",       # Green
            "car_wash": "#ec4899",     # Pink
            "cooking_drinking": "#64748b", # Slate
        }
        color_list = []
        for act, vol in metrics.activity_volumes.items():
            if vol > 0:
                name = act.replace("_", " ").title()
                labels.append(f"{name}\n({metrics.activity_percentages.get(act, 0)}%)")
                sizes.append(vol)
                color_list.append(colors_map.get(act, "#94a3b8"))

        if sizes:
            fig, ax = plt.subplots(figsize=(8, 6), subplot_kw=dict(aspect="equal"))
            wedges, texts = ax.pie(
                sizes,
                labels=labels,
                colors=color_list,
                wedgeprops=dict(width=0.45, edgecolor="w", linewidth=2),
                startangle=140,
            )
            ax.set_title(
                f"Household Water Consumption by Activity\n(Total: {metrics.total_daily_liters:,.1f} L/day across {metrics.total_records} records)",
                fontsize=13,
                fontweight="bold",
                pad=15,
            )
            plt.tight_layout()
            plt.savefig(breakdown_path, dpi=200)
            plt.close(fig)
            results["breakdown"] = breakdown_path
    except Exception as ex:
        print(f"[Visualizer Error] Could not generate breakdown plot: {ex}")

    # 2. Daily Trend & Benchmark Chart
    try:
        trend_path = os.path.join(output_dir, "daily_trend_chart.png")
        sorted_records = sorted(records, key=lambda r: r.date)
        dates = [r.date for r in sorted_records]
        per_capitas = [r.per_capita_daily_liters for r in sorted_records]
        totals = [r.total_daily_liters for r in sorted_records]

        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8), sharex=True)

        # Top: Per Capita Trend with benchmarks
        ax1.plot(dates, per_capitas, marker="o", color="#0284c7", linewidth=2, label="Recorded Daily Per-Capita (L)")
        ax1.axhline(120, color="#16a34a", linestyle="--", linewidth=1.5, label="Target Sustainable Benchmark (120 L)")
        ax1.axhline(200, color="#dc2626", linestyle="--", linewidth=1.5, label="Critical Usage Alert Threshold (200 L)")
        ax1.set_ylabel("Liters / Person / Day", fontsize=11, fontweight="bold")
        ax1.set_title("Historical Water Usage Trend & Sustainability Benchmarks", fontsize=13, fontweight="bold")
        ax1.grid(True, linestyle=":", alpha=0.6)
        ax1.legend(loc="upper right", framealpha=0.9)

        # Bottom: Total Daily Household Usage
        ax2.bar(dates, totals, color="#6366f1", alpha=0.7, width=0.5, label="Total Household Consumption (L)")
        ax2.set_ylabel("Total Liters / Day", fontsize=11, fontweight="bold")
        ax2.set_xlabel("Date (YYYY-MM-DD)", fontsize=11, fontweight="bold")
        ax2.grid(True, linestyle=":", alpha=0.6)
        ax2.legend(loc="upper right")
        plt.xticks(rotation=45, ha="right", fontsize=9)

        plt.tight_layout()
        plt.savefig(trend_path, dpi=200)
        plt.close(fig)
        results["trend"] = trend_path
    except Exception as ex:
        print(f"[Visualizer Error] Could not generate trend plot: {ex}")

    # 3. Per-Capita Distribution Histogram
    try:
        dist_path = os.path.join(output_dir, "per_capita_distribution.png")
        pcs = [r.per_capita_daily_liters for r in records]

        fig, ax = plt.subplots(figsize=(8, 6))
        n, bins, patches = ax.hist(pcs, bins=12, color="#0ea5e9", edgecolor="#0284c7", alpha=0.75)
        ax.axvline(120, color="#16a34a", linestyle="--", linewidth=2, label="Efficient Benchmark (120 L)")
        ax.axvline(200, color="#f59e0b", linestyle="--", linewidth=2, label="Moderate Limit (200 L)")
        ax.axvline(300, color="#dc2626", linestyle="--", linewidth=2, label="Critical Breach (300 L)")

        ax.set_title("Cohort Per-Capita Water Consumption Distribution", fontsize=13, fontweight="bold", pad=12)
        ax.set_xlabel("Daily Consumption (Liters per Person per Day)", fontsize=11, fontweight="bold")
        ax.set_ylabel("Frequency (Number of Records)", fontsize=11, fontweight="bold")
        ax.grid(True, linestyle=":", alpha=0.6)
        ax.legend(framealpha=0.9)

        plt.tight_layout()
        plt.savefig(dist_path, dpi=200)
        plt.close(fig)
        results["distribution"] = dist_path
    except Exception as ex:
        print(f"[Visualizer Error] Could not generate distribution plot: {ex}")

    # 4. Household Comparison Bar Chart
    try:
        comp_path = os.path.join(output_dir, "household_comparison.png")
        # Combine top 5 consumers and top 5 efficient
        sampled = metrics.top_consumers[:5] + list(reversed(metrics.most_efficient[:5]))
        names = [f"{item['household_name']} ({item['household_size']}p)" for item in sampled]
        pc_vals = [item["per_capita_daily_liters"] for item in sampled]
        bar_colors = ["#dc2626" if v > 200 else "#16a34a" if v <= 120 else "#f59e0b" for v in pc_vals]

        fig, ax = plt.subplots(figsize=(9, 6))
        y_pos = range(len(names))
        ax.barh(y_pos, pc_vals, color=bar_colors, edgecolor="black", alpha=0.8)
        ax.set_yticks(y_pos)
        ax.set_yticklabels(names, fontsize=10)
        ax.invert_yaxis()  # Top-down
        ax.axvline(120, color="#16a34a", linestyle="--", label="Target (120 L)")
        ax.axvline(200, color="#dc2626", linestyle="--", label="Alert Threshold (200 L)")
        ax.set_xlabel("Liters / Person / Day", fontsize=11, fontweight="bold")
        ax.set_title("Household Per-Capita Comparison (Top Consumers vs Efficient)", fontsize=13, fontweight="bold")
        ax.grid(True, linestyle=":", alpha=0.6)
        ax.legend()

        plt.tight_layout()
        plt.savefig(comp_path, dpi=200)
        plt.close(fig)
        results["comparison"] = comp_path
    except Exception as ex:
        print(f"[Visualizer Error] Could not generate comparison plot: {ex}")

    return results


def render_terminal_bar_chart(title: str, data: Dict[str, float], unit: str = "L", width: int = 40) -> str:
    """
    Renders a clean ASCII/Unicode horizontal bar chart directly for the terminal.
    Works anywhere without any graphical dependencies.
    """
    lines = [f"\n{title}", "=" * len(title)]
    if not data:
        lines.append("  (No data available)")
        return "\n".join(lines)

    max_val = max(data.values()) if max(data.values()) > 0 else 1.0
    max_label_len = max(len(k.replace("_", " ").title()) for k in data.keys())

    for k, v in data.items():
        name = k.replace("_", " ").title().ljust(max_label_len)
        bar_len = int((v / max_val) * width)
        bar_str = "█" * bar_len
        lines.append(f"  {name} | {bar_str:<{width}} | {v:,.1f} {unit}")

    return "\n".join(lines)
