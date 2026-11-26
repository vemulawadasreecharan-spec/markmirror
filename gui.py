"""
Lightweight Graphical User Interface (GUI) Module
Domain: Environment & Sustainability | DataSpark Challenge Project #44

Provides an optional desktop graphical interface using Python's standard Tkinter
and TTK library. Includes form calculation preview, interactive record tables,
embedded Matplotlib analytics visualizations, and report export dialogs.
"""

import os
import datetime
from typing import List, Optional

from .models import WaterRecord
from .calculations import calculate_record, calculate_savings_potential
from .persistence import load_all, persist_all, DEFAULT_JSON_PATH, DEFAULT_CSV_PATH
from .analytics import compute_analytics, filter_records
from .exporter import export_all, export_markdown_report, export_audit_log, export_standard_csv
from .visualizer import generate_all_plots
from .importer import import_csv_dataset


def launch_gui(records: Optional[List[WaterRecord]] = None) -> None:
    """
    Initializes and launches the Tkinter desktop GUI window.
    """
    try:
        import tkinter as tk
        from tkinter import ttk, messagebox, filedialog
    except ImportError as e:
        print(f"[GUI Error] Tkinter is not installed on this system: {e}")
        return

    # Check for display server (especially on Linux/headless)
    if os.name != "nt" and not os.environ.get("DISPLAY"):
        print("[GUI Notice] No graphical DISPLAY detected. Please run the CLI interface.")
        return

    if records is None:
        records, _ = load_all()

    root = tk.Tk()
    root.title("Water Usage Calculator — DataSpark Challenge #44")
    root.geometry("1024x720")
    root.minsize(800, 600)

    # Styling
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except Exception:
        pass

    # Header Banner
    header_frame = tk.Frame(root, bg="#0284c7", height=60)
    header_frame.pack(side=tk.TOP, fill=tk.X)

    title_lbl = tk.Label(
        header_frame,
        text="💧 Water Usage Calculator & Sustainability Monitor",
        font=("Helvetica", 16, "bold"),
        fg="white",
        bg="#0284c7",
        padx=15,
        pady=10,
    )
    title_lbl.pack(side=tk.LEFT)

    subtitle_lbl = tk.Label(
        header_frame,
        text="DataSpark Project #44 | Domain: Environment & Sustainability",
        font=("Helvetica", 10),
        fg="#e0f2fe",
        bg="#0284c7",
        padx=15,
    )
    subtitle_lbl.pack(side=tk.RIGHT)

    # Notebook Tabs
    notebook = ttk.Notebook(root)
    notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    tab_entry = ttk.Frame(notebook)
    tab_records = ttk.Frame(notebook)
    tab_analytics = ttk.Frame(notebook)
    tab_export = ttk.Frame(notebook)

    notebook.add(tab_entry, text=" 📝 New Water Entry ")
    notebook.add(tab_records, text=" 📋 Records Explorer ")
    notebook.add(tab_analytics, text=" 📊 Executive Analytics & Charts ")
    notebook.add(tab_export, text=" 📤 Reports & Bulk Import ")

    # =========================================================================
    # TAB 1: NEW ENTRY FORM
    # =========================================================================
    entry_canvas = tk.Canvas(tab_entry)
    entry_scrollbar = ttk.Scrollbar(tab_entry, orient="vertical", command=entry_canvas.yview)
    entry_frame = ttk.Frame(entry_canvas)

    entry_frame.bind(
        "<Configure>", lambda e: entry_canvas.configure(scrollregion=entry_canvas.bbox("all"))
    )
    entry_canvas.create_window((0, 0), window=entry_frame, anchor="nw")
    entry_canvas.configure(yscrollcommand=entry_scrollbar.set)

    entry_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    entry_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    # Form Fields
    row_idx = 0
    ttk.Label(entry_frame, text="Household & Activity Inputs", font=("Helvetica", 12, "bold")).grid(
        row=row_idx, column=0, columnspan=2, sticky="w", pady=(10, 10), padx=10
    )
    row_idx += 1

    # Date
    ttk.Label(entry_frame, text="Date (YYYY-MM-DD):").grid(row=row_idx, column=0, sticky="w", padx=10, pady=4)
    ent_date = ttk.Entry(entry_frame, width=25)
    ent_date.insert(0, datetime.date.today().isoformat())
    ent_date.grid(row=row_idx, column=1, sticky="w", padx=10, pady=4)
    row_idx += 1

    # Household Name
    ttk.Label(entry_frame, text="Household Name:").grid(row=row_idx, column=0, sticky="w", padx=10, pady=4)
    ent_name = ttk.Entry(entry_frame, width=30)
    ent_name.insert(0, "Meadow View Residence")
    ent_name.grid(row=row_idx, column=1, sticky="w", padx=10, pady=4)
    row_idx += 1

    # Household Size
    ttk.Label(entry_frame, text="Household Members:").grid(row=row_idx, column=0, sticky="w", padx=10, pady=4)
    ent_size = ttk.Spinbox(entry_frame, from_=1, to=25, width=10)
    ent_size.set(3)
    ent_size.grid(row=row_idx, column=1, sticky="w", padx=10, pady=4)
    row_idx += 1

    # Postal Code
    ttk.Label(entry_frame, text="Postal Code:").grid(row=row_idx, column=0, sticky="w", padx=10, pady=4)
    ent_zip = ttk.Entry(entry_frame, width=15)
    ent_zip.insert(0, "560001")
    ent_zip.grid(row=row_idx, column=1, sticky="w", padx=10, pady=4)
    row_idx += 1

    # Showers
    ttk.Label(entry_frame, text="Showers Per Day:").grid(row=row_idx, column=0, sticky="w", padx=10, pady=4)
    ent_showers = ttk.Spinbox(entry_frame, from_=0, to=30, width=10)
    ent_showers.set(3)
    ent_showers.grid(row=row_idx, column=1, sticky="w", padx=10, pady=4)
    row_idx += 1

    ttk.Label(entry_frame, text="Avg Shower Duration (min):").grid(row=row_idx, column=0, sticky="w", padx=10, pady=4)
    ent_shower_dur = ttk.Spinbox(entry_frame, from_=1.0, to=60.0, increment=0.5, width=10)
    ent_shower_dur.set(8.0)
    ent_shower_dur.grid(row=row_idx, column=1, sticky="w", padx=10, pady=4)
    row_idx += 1

    ttk.Label(entry_frame, text="Showerhead Type:").grid(row=row_idx, column=0, sticky="w", padx=10, pady=4)
    cmb_shower = ttk.Combobox(entry_frame, values=["low_flow", "standard", "high_pressure"], state="readonly", width=18)
    cmb_shower.set("standard")
    cmb_shower.grid(row=row_idx, column=1, sticky="w", padx=10, pady=4)
    row_idx += 1

    # Toilets
    ttk.Label(entry_frame, text="Flushes Per Day:").grid(row=row_idx, column=0, sticky="w", padx=10, pady=4)
    ent_flushes = ttk.Spinbox(entry_frame, from_=0, to=80, width=10)
    ent_flushes.set(12)
    ent_flushes.grid(row=row_idx, column=1, sticky="w", padx=10, pady=4)
    row_idx += 1

    ttk.Label(entry_frame, text="Toilet Type:").grid(row=row_idx, column=0, sticky="w", padx=10, pady=4)
    cmb_toilet = ttk.Combobox(entry_frame, values=["ultra_low_flow", "dual_flush", "standard"], state="readonly", width=18)
    cmb_toilet.set("standard")
    cmb_toilet.grid(row=row_idx, column=1, sticky="w", padx=10, pady=4)
    row_idx += 1

    # Faucets
    ttk.Label(entry_frame, text="Faucet Runtime (min/day):").grid(row=row_idx, column=0, sticky="w", padx=10, pady=4)
    ent_faucet = ttk.Spinbox(entry_frame, from_=0.0, to=180.0, increment=1.0, width=10)
    ent_faucet.set(15.0)
    ent_faucet.grid(row=row_idx, column=1, sticky="w", padx=10, pady=4)
    row_idx += 1

    var_aerator = tk.BooleanVar(value=False)
    chk_aerator = ttk.Checkbutton(entry_frame, text="Water-saving tap aerators installed", variable=var_aerator)
    chk_aerator.grid(row=row_idx, column=1, sticky="w", padx=10, pady=4)
    row_idx += 1

    # Dishwashing
    ttk.Label(entry_frame, text="Dishwashing Method:").grid(row=row_idx, column=0, sticky="w", padx=10, pady=4)
    cmb_dish = ttk.Combobox(entry_frame, values=["dishwasher", "handwash"], state="readonly", width=18)
    cmb_dish.set("handwash")
    cmb_dish.grid(row=row_idx, column=1, sticky="w", padx=10, pady=4)
    row_idx += 1

    ttk.Label(entry_frame, text="Dishwashing Cycles/Day:").grid(row=row_idx, column=0, sticky="w", padx=10, pady=4)
    ent_dish_cyc = ttk.Spinbox(entry_frame, from_=0.0, to=10.0, increment=0.5, width=10)
    ent_dish_cyc.set(1.5)
    ent_dish_cyc.grid(row=row_idx, column=1, sticky="w", padx=10, pady=4)
    row_idx += 1

    # Laundry
    ttk.Label(entry_frame, text="Laundry Loads/Week:").grid(row=row_idx, column=0, sticky="w", padx=10, pady=4)
    ent_laundry = ttk.Spinbox(entry_frame, from_=0.0, to=30.0, increment=0.5, width=10)
    ent_laundry.set(3.0)
    ent_laundry.grid(row=row_idx, column=1, sticky="w", padx=10, pady=4)
    row_idx += 1

    ttk.Label(entry_frame, text="Washing Machine Type:").grid(row=row_idx, column=0, sticky="w", padx=10, pady=4)
    cmb_washer = ttk.Combobox(entry_frame, values=["high_efficiency", "front_load", "top_load"], state="readonly", width=18)
    cmb_washer.set("top_load")
    cmb_washer.grid(row=row_idx, column=1, sticky="w", padx=10, pady=4)
    row_idx += 1

    # Garden & Cars
    ttk.Label(entry_frame, text="Garden Irrigation (min/day):").grid(row=row_idx, column=0, sticky="w", padx=10, pady=4)
    ent_garden = ttk.Spinbox(entry_frame, from_=0.0, to=180.0, increment=5.0, width=10)
    ent_garden.set(0.0)
    ent_garden.grid(row=row_idx, column=1, sticky="w", padx=10, pady=4)
    row_idx += 1

    ttk.Label(entry_frame, text="Irrigation Type:").grid(row=row_idx, column=0, sticky="w", padx=10, pady=4)
    cmb_irrig = ttk.Combobox(entry_frame, values=["none", "drip", "hose", "sprinkler"], state="readonly", width=18)
    cmb_irrig.set("none")
    cmb_irrig.grid(row=row_idx, column=1, sticky="w", padx=10, pady=4)
    row_idx += 1

    ttk.Label(entry_frame, text="Weekly Vehicle Washes:").grid(row=row_idx, column=0, sticky="w", padx=10, pady=4)
    ent_car = ttk.Spinbox(entry_frame, from_=0.0, to=10.0, increment=0.5, width=10)
    ent_car.set(0.0)
    ent_car.grid(row=row_idx, column=1, sticky="w", padx=10, pady=4)
    row_idx += 1

    ttk.Label(entry_frame, text="Cooking/Drinking (L/day):").grid(row=row_idx, column=0, sticky="w", padx=10, pady=4)
    ent_cook = ttk.Spinbox(entry_frame, from_=1.0, to=100.0, increment=1.0, width=10)
    ent_cook.set(12.0)
    ent_cook.grid(row=row_idx, column=1, sticky="w", padx=10, pady=4)
    row_idx += 1

    # Live Preview Box
    preview_box = tk.LabelFrame(entry_frame, text="Live Computation Preview", padx=15, pady=10)
    preview_box.grid(row=row_idx, column=0, columnspan=2, sticky="ew", padx=10, pady=15)
    row_idx += 1

    lbl_preview_daily = ttk.Label(preview_box, text="Total Daily Usage: —", font=("Helvetica", 11, "bold"))
    lbl_preview_daily.pack(anchor="w")
    lbl_preview_pc = ttk.Label(preview_box, text="Per-Capita Daily: —", font=("Helvetica", 10))
    lbl_preview_pc.pack(anchor="w")
    lbl_preview_tier = ttk.Label(preview_box, text="Efficiency Status: —", font=("Helvetica", 10))
    lbl_preview_tier.pack(anchor="w")
    lbl_preview_warn = ttk.Label(preview_box, text="Warnings: None", font=("Helvetica", 9), foreground="#b91c1c")
    lbl_preview_warn.pack(anchor="w")

    def build_record_from_form() -> Optional[WaterRecord]:
        try:
            h_date = ent_date.get().strip()
            h_name = ent_name.get().strip()
            if not h_name:
                messagebox.showerror("Validation Error", "Household name cannot be empty.")
                return None
            h_size = int(ent_size.get())
            h_zip = ent_zip.get().strip()
            s_count = int(ent_showers.get())
            s_dur = float(ent_shower_dur.get())
            s_type = cmb_shower.get()
            f_count = int(ent_flushes.get())
            t_type = cmb_toilet.get()
            f_min = float(ent_faucet.get())
            aerator = var_aerator.get()
            d_method = cmb_dish.get()
            d_cyc = float(ent_dish_cyc.get())
            l_loads = float(ent_laundry.get())
            w_type = cmb_washer.get()
            g_min = float(ent_garden.get())
            g_type = cmb_irrig.get()
            c_wash = float(ent_car.get())
            c_liters = float(ent_cook.get())

            rec = WaterRecord(
                record_id="",
                date=h_date,
                household_name=h_name,
                household_size=h_size,
                postal_code=h_zip,
                shower_count=s_count,
                shower_duration_min=s_dur,
                showerhead_type=s_type,
                flush_count=f_count,
                toilet_type=t_type,
                faucet_runtime_min=f_min,
                faucet_aerator=aerator,
                dishwashing_method=d_method,
                dishwashing_cycles=d_cyc,
                laundry_loads_per_week=l_loads,
                washing_machine_type=w_type,
                garden_irrigation_min=g_min,
                irrigation_type=g_type,
                car_wash_count_weekly=c_wash,
                cooking_drinking_liters=c_liters,
            )
            calculate_record(rec)
            return rec
        except ValueError as ex:
            messagebox.showerror("Input Format Error", f"Please check all numeric fields: {ex}")
            return None

    def on_preview():
        rec = build_record_from_form()
        if rec:
            lbl_preview_daily.config(text=f"Total Daily Usage: {rec.total_daily_liters:,.1f} Liters/day ({rec.monthly_estimated_m3:,.2f} m3/mo)")
            lbl_preview_pc.config(text=f"Per-Capita Daily: {rec.per_capita_daily_liters:,.1f} L / person / day")
            lbl_preview_tier.config(text=f"Efficiency Status: {rec.efficiency_category}")
            if rec.warning_flags:
                lbl_preview_warn.config(text=f"Warnings: {'; '.join(rec.warning_flags)}")
            else:
                lbl_preview_warn.config(text="Warnings: None (Compliant)")

    def on_save():
        rec = build_record_from_form()
        if rec:
            records.append(rec)
            persist_all(records)
            refresh_table()
            refresh_analytics()
            messagebox.showinfo(
                "Success",
                f"Record '{rec.record_id}' successfully saved and persisted to database!\nDaily: {rec.total_daily_liters:.1f} L ({rec.efficiency_category})",
            )

    btn_frame = ttk.Frame(entry_frame)
    btn_frame.grid(row=row_idx, column=0, columnspan=2, pady=(0, 25))
    ttk.Button(btn_frame, text="⚡ Calculate Preview", command=on_preview).pack(side=tk.LEFT, padx=5)
    ttk.Button(btn_frame, text="💾 Save to Database", command=on_save).pack(side=tk.LEFT, padx=5)

    # =========================================================================
    # TAB 2: RECORDS EXPLORER
    # =========================================================================
    top_search_frame = ttk.Frame(tab_records)
    top_search_frame.pack(side=tk.TOP, fill=tk.X, padx=10, pady=8)

    ttk.Label(top_search_frame, text="Search Keyword:").pack(side=tk.LEFT, padx=(0, 5))
    ent_search = ttk.Entry(top_search_frame, width=20)
    ent_search.pack(side=tk.LEFT, padx=(0, 10))

    ttk.Label(top_search_frame, text="Tier:").pack(side=tk.LEFT, padx=(0, 5))
    cmb_filter_tier = ttk.Combobox(
        top_search_frame, values=["ALL", "Efficient", "Moderate", "High", "Critical Breach"], state="readonly", width=14
    )
    cmb_filter_tier.set("ALL")
    cmb_filter_tier.pack(side=tk.LEFT, padx=(0, 10))

    columns = ("id", "date", "name", "size", "daily_l", "per_capita", "status", "flags")
    tree = ttk.Treeview(tab_records, columns=columns, show="headings", selectmode="browse")

    tree.heading("id", text="Record ID")
    tree.heading("date", text="Date")
    tree.heading("name", text="Household Name")
    tree.heading("size", text="Residents")
    tree.heading("daily_l", text="Daily (L)")
    tree.heading("per_capita", text="L/Capita/Day")
    tree.heading("status", text="Status")
    tree.heading("flags", text="Warnings / Flags")

    tree.column("id", width=140)
    tree.column("date", width=90)
    tree.column("name", width=180)
    tree.column("size", width=70, anchor="center")
    tree.column("daily_l", width=90, anchor="e")
    tree.column("per_capita", width=100, anchor="e")
    tree.column("status", width=110, anchor="center")
    tree.column("flags", width=220)

    tree_scroll = ttk.Scrollbar(tab_records, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=tree_scroll.set)
    tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10, 0), pady=10)
    tree_scroll.pack(side=tk.RIGHT, fill=tk.Y, padx=(0, 10), pady=10)

    def refresh_table(dataset=None):
        for item in tree.get_children():
            tree.delete(item)
        target = dataset if dataset is not None else records
        for r in target:
            flag_str = "; ".join(r.warning_flags) if r.warning_flags else ""
            tree.insert(
                "",
                tk.END,
                values=(
                    r.record_id,
                    r.date,
                    r.household_name,
                    r.household_size,
                    f"{r.total_daily_liters:,.1f}",
                    f"{r.per_capita_daily_liters:,.1f}",
                    r.efficiency_category,
                    flag_str,
                ),
            )

    def on_filter():
        kw = ent_search.get().strip()
        tier = cmb_filter_tier.get()
        filtered = filter_records(
            records,
            keyword=kw if kw else None,
            category=tier if tier != "ALL" else None,
        )
        refresh_table(filtered)

    ttk.Button(top_search_frame, text="Filter", command=on_filter).pack(side=tk.LEFT, padx=5)
    ttk.Button(top_search_frame, text="Reset", command=lambda: refresh_table()).pack(side=tk.LEFT, padx=5)

    # =========================================================================
    # TAB 3: EXECUTIVE ANALYTICS
    # =========================================================================
    analytics_panel = ttk.Frame(tab_analytics)
    analytics_panel.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)

    stats_card_frame = ttk.LabelFrame(analytics_panel, text="Cohort Performance Indicators", padding=10)
    stats_card_frame.pack(fill=tk.X, pady=(0, 10))

    lbl_ana_count = ttk.Label(stats_card_frame, text="Total Records: 0", font=("Helvetica", 11, "bold"))
    lbl_ana_count.grid(row=0, column=0, sticky="w", padx=15, pady=5)

    lbl_ana_volume = ttk.Label(stats_card_frame, text="Daily Volume: 0 L", font=("Helvetica", 11, "bold"))
    lbl_ana_volume.grid(row=0, column=1, sticky="w", padx=15, pady=5)

    lbl_ana_pc = ttk.Label(stats_card_frame, text="Mean Per Capita: 0 L/day", font=("Helvetica", 11, "bold"))
    lbl_ana_pc.grid(row=1, column=0, sticky="w", padx=15, pady=5)

    lbl_ana_comp = ttk.Label(stats_card_frame, text="Sustainable Compliance: 0%", font=("Helvetica", 11, "bold"))
    lbl_ana_comp.grid(row=1, column=1, sticky="w", padx=15, pady=5)

    lbl_ana_breach = ttk.Label(stats_card_frame, text="Critical Breaches: 0", font=("Helvetica", 11, "bold"), foreground="#dc2626")
    lbl_ana_breach.grid(row=2, column=0, sticky="w", padx=15, pady=5)

    lbl_ana_savings = ttk.Label(stats_card_frame, text="Daily Savings Opportunity: 0 L", font=("Helvetica", 11, "bold"), foreground="#16a34a")
    lbl_ana_savings.grid(row=2, column=1, sticky="w", padx=15, pady=5)

    # Embedded Matplotlib Chart Canvas (if matplotlib is available)
    chart_container = ttk.Frame(analytics_panel)
    chart_container.pack(fill=tk.BOTH, expand=True)

    def refresh_analytics():
        m = compute_analytics(records)
        lbl_ana_count.config(text=f"Total Records: {m.total_records} ({m.unique_households} households)")
        lbl_ana_volume.config(text=f"Daily Volume: {m.total_daily_liters:,.1f} L ({m.total_daily_m3:,.2f} m3/day)")
        lbl_ana_pc.config(text=f"Mean Per Capita: {m.mean_per_capita_daily_liters:,.1f} L/capita/day")
        lbl_ana_comp.config(text=f"Sustainable Compliance: {m.sustainable_compliance_rate:.1f}%")
        lbl_ana_breach.config(text=f"Critical Breaches: {m.critical_breaches} households")
        lbl_ana_savings.config(text=f"Daily Savings Opportunity: {m.aggregate_daily_savings_liters:,.1f} L/day")

        # Try embedding Matplotlib figure
        try:
            import matplotlib
            matplotlib.use("TkAgg")
            from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
            from matplotlib.figure import Figure

            for widget in chart_container.winfo_children():
                widget.destroy()

            fig = Figure(figsize=(7, 3.6), dpi=100)
            ax1 = fig.add_subplot(121)
            ax2 = fig.add_subplot(122)

            # Left: Donut Chart
            acts = [k.replace("_", " ").title() for k, v in m.activity_volumes.items() if v > 0]
            vols = [v for k, v in m.activity_volumes.items() if v > 0]
            if vols:
                ax1.pie(vols, labels=acts, autopct="%1.0f%%", startangle=140, textprops={"fontsize": 8})
                ax1.set_title("Water by Activity", fontsize=10, fontweight="bold")

            # Right: Tier Distribution Bar
            t_names = list(m.tier_counts.keys())
            t_vals = list(m.tier_counts.values())
            colors = ["#16a34a", "#eab308", "#f97316", "#dc2626"]
            ax2.bar(t_names, t_vals, color=colors)
            ax2.set_title("Household Tiers", fontsize=10, fontweight="bold")
            ax2.tick_params(axis="x", rotation=30, labelsize=8)

            fig.tight_layout()
            canvas = FigureCanvasTkAgg(fig, master=chart_container)
            canvas.draw()
            canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        except Exception as err:
            lbl_err = ttk.Label(chart_container, text=f"Embedded visualization note: {err}")
            lbl_err.pack(pady=20)

    # =========================================================================
    # TAB 4: EXPORT & BULK IMPORT
    # =========================================================================
    export_box = ttk.LabelFrame(tab_export, text="Multi-Format Export Utilities", padding=15)
    export_box.pack(fill=tk.X, padx=15, pady=10)

    def do_export_md():
        path = export_markdown_report(records)
        messagebox.showinfo("Export Complete", f"Generated Markdown Report at:\n{path}")

    def do_export_audit():
        path = export_audit_log(records)
        messagebox.showinfo("Export Complete", f"Generated Plain-Text Audit Log at:\n{path}")

    def do_export_csv():
        path = export_standard_csv(records)
        messagebox.showinfo("Export Complete", f"Exported Standardized CSV at:\n{path}")

    def do_generate_plots():
        plots = generate_all_plots(records)
        lines = [f"{k.title()}: {v}" for k, v in plots.items() if v]
        messagebox.showinfo("Plots Generated", "Successfully generated high-res plots:\n" + "\n".join(lines))

    ttk.Button(export_box, text="📄 Export Markdown Executive Report", command=do_export_md).pack(anchor="w", pady=4)
    ttk.Button(export_box, text="📋 Export Plain-Text Audit Trail", command=do_export_audit).pack(anchor="w", pady=4)
    ttk.Button(export_box, text="📊 Export Standardized CSV", command=do_export_csv).pack(anchor="w", pady=4)
    ttk.Button(export_box, text="📈 Generate All Matplotlib PNG Plots", command=do_generate_plots).pack(anchor="w", pady=4)

    import_box = ttk.LabelFrame(tab_export, text="Bulk Legacy Dataset Import", padding=15)
    import_box.pack(fill=tk.X, padx=15, pady=10)

    def do_bulk_import():
        file_selected = filedialog.askopenfilename(
            title="Select CSV Dataset to Ingest",
            filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")],
        )
        if file_selected:
            report = import_csv_dataset(file_selected)
            if report.successful_count > 0:
                records.extend(report.records)
                persist_all(records)
                refresh_table()
                refresh_analytics()
                messagebox.showinfo(
                    "Import Results",
                    f"Processed {report.total_rows_read} rows.\n"
                    f"Successfully ingested: {report.successful_count} records.\n"
                    f"Rejected with errors: {report.rejected_count} rows.",
                )
            else:
                messagebox.showwarning(
                    "Import Notice",
                    f"No records could be imported.\nErrors:\n" + "\n".join(report.error_logs[:10]),
                )

    ttk.Button(import_box, text="📥 Browse & Import CSV Dataset...", command=do_bulk_import).pack(anchor="w", pady=4)

    # Initial population
    refresh_table()
    refresh_analytics()

    root.mainloop()


if __name__ == "__main__":
    launch_gui()
