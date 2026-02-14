import os

import csv

from datetime import datetime

from statistics import mean

from collections import defaultdict

import tkinter as tk

from tkinter import filedialog, messagebox

import webbrowser

 

 

# -------------------------------

# SLA targets in hours

# -------------------------------

SLA_TARGETS_HOURS = {

    "Priority 1": 4,

    "Priority 2": 36,

    "Priority 3": 48,

    "Priority 4": 21 * 24  # 21 days

}

 

# -------------------------------

# Data Loader

# -------------------------------

def load_tickets(path):

    tickets = []

    with open(path, newline="", encoding="utf-8-sig") as f:

        reader = csv.DictReader(f)

        for row in reader:

            def parse_date(value):

                if not value:

                    return None

                try:

                    return datetime.strptime(value, "%m/%d/%Y %I:%M %p")

                except ValueError:

                    return None

 

            tickets.append({

                "TicketNumber": row.get("Ticket Number"),

                "Title": row.get("Title"),

                "CreateDate": parse_date(row.get("Created")),

                "ResolvedDate": parse_date(row.get("Complete Date")),

                "Priority": row.get("Priority"),

                "Status": row.get("Status"),

                "Resources": row.get("Resources"),

                "HoursWorked": float(row.get("Total Hours Worked") or 0),

                "FirstResponse": parse_date(row.get("First Response Time")),

                "FirstResponseDue": parse_date(row.get("First Response Due"))

            })

    return tickets

 

# -------------------------------

# KPI Calculation

# -------------------------------

def calculate_kpis(tickets):

    overall_hours = []

    overall_sla_met = 0

    overall_sla_applicable = 0

 

    overall_first_response_met = 0

    overall_first_response_total = 0

 

    mttr_missed_tickets = []

    fr_missed_tickets = []

 

    by_priority = defaultdict(lambda: {"count":0,"hours":[], "sla_met":0,"sla_applicable":0,"first_response_met":0,"first_response_total":0})

    by_resource = defaultdict(lambda: {"count":0,"hours":[], "sla_met":0,"sla_applicable":0,"first_response_met":0,"first_response_total":0,"tickets":[]})

 

    for t in tickets:

        created = t.get("CreateDate")

        resolved = t.get("ResolvedDate")

        priority_raw = t.get("Priority")

        resources = t.get("Resources", "")

        first_response = t.get("FirstResponse")

        first_response_due = t.get("FirstResponseDue")

 

        mttr_missed_ticket = False

        fr_missed_ticket = False

 

        # -------------------------------

        # Priority processing

        # -------------------------------

        priority = None

        if priority_raw:

            priority = priority_raw.split("-")[0].strip()

            bucket = by_priority[priority]

            bucket["count"] += 1

 

            if created and resolved:

                hours = (resolved - created).total_seconds() / 3600

                bucket["hours"].append(hours)

 

                sla_target = SLA_TARGETS_HOURS.get(priority)

                if sla_target:

                    bucket["sla_applicable"] += 1

                    overall_sla_applicable += 1

                    if hours <= sla_target:

                        bucket["sla_met"] += 1

                        overall_sla_met += 1

                    else:

                        mttr_missed_ticket = True

                    overall_hours.append(hours)

 

            if first_response and first_response_due:

                fr_met = first_response <= first_response_due

                bucket["first_response_total"] += 1

                overall_first_response_total += 1

                if fr_met:

                    bucket["first_response_met"] += 1

                    overall_first_response_met += 1

                else:

                    fr_missed_ticket = True

 

        # -------------------------------

        # Resource processing (primary only)

        # -------------------------------

        assigned = [r.strip() for r in resources.split("|")]

        primary = next((r for r in assigned if "(primary)" in r), None)

        if primary:

            bucket_r = by_resource[primary]

            bucket_r["count"] += 1

            ticket_entry = {

                "TicketNumber": t.get("TicketNumber"),

                "Title": t.get("Title"),

                "Priority": priority_raw,

                "ResolvedDate": resolved.strftime("%m/%d/%Y %I:%M %p") if resolved else "",

                "MTTRMissed": mttr_missed_ticket,

                "FRMissed": fr_missed_ticket

            }

            bucket_r["tickets"].append(ticket_entry)

 

            if created and resolved:

                hours = (resolved - created).total_seconds() / 3600

                bucket_r["hours"].append(hours)

                sla_target = SLA_TARGETS_HOURS.get(priority) if priority_raw else None

                if sla_target:

                    bucket_r["sla_applicable"] += 1

                    if hours <= sla_target:

                        bucket_r["sla_met"] += 1

            if first_response and first_response_due:

                fr_met = first_response <= first_response_due

                bucket_r["first_response_total"] += 1

                if fr_met:

                    bucket_r["first_response_met"] += 1

 

        # -------------------------------

        # Track missed tickets

        # -------------------------------

        if mttr_missed_ticket:

            mttr_missed_tickets.append({

                "TicketNumber": t.get("TicketNumber"),

                "Title": t.get("Title"),

                "Priority": priority_raw,

                "PrimaryResource": primary or "",

                "MTTRHours": round((resolved - created).total_seconds()/3600,1) if created and resolved else ""

            })

        if fr_missed_ticket:

            fr_missed_tickets.append({

                "TicketNumber": t.get("TicketNumber"),

                "Title": t.get("Title"),

                "Priority": priority_raw,

                "PrimaryResource": primary or "",

                "FirstResponse": first_response.strftime("%m/%d/%Y %I:%M %p") if first_response else "",

                "FirstResponseDue": first_response_due.strftime("%m/%d/%Y %I:%M %p") if first_response_due else ""

            })

 

    # -------------------------------

    # Overall metrics

    # -------------------------------

    overall_mttr = round(mean(overall_hours),1) if overall_hours else 0

    overall_sla = round((overall_sla_met / overall_sla_applicable) * 100,1) if overall_sla_applicable else 0

    overall_first_response = round((overall_first_response_met / overall_first_response_total)*100,1) if overall_first_response_total else 0

 

    # Priority stats

    priority_stats = {}

    for p,b in by_priority.items():

        mttr = round(mean(b["hours"]),1) if b["hours"] else 0

        sla = round((b["sla_met"]/b["sla_applicable"])*100,1) if b["sla_applicable"] else 0

        fr_sla = round((b["first_response_met"]/b["first_response_total"])*100,1) if b["first_response_total"] else 0

        mttr_missed_p = (b["sla_applicable"] - b["sla_met"]) if b["sla_applicable"] else 0

        fr_missed_p = (b["first_response_total"] - b["first_response_met"]) if b["first_response_total"] else 0

        priority_stats[p] = {"count":b["count"],"mttr":mttr,"sla":sla,"first_response_sla":fr_sla,"mttr_missed":mttr_missed_p,"fr_missed":fr_missed_p}

 

    # Resource stats

    resource_stats = {}

    for r,b in by_resource.items():

        mttr = round(mean(b["hours"]),1) if b["hours"] else 0

        sla = round((b["sla_met"]/b["sla_applicable"])*100,1) if b["sla_applicable"] else 0

        fr_sla = round((b["first_response_met"]/b["first_response_total"])*100,1) if b["first_response_total"] else 0

        mttr_missed_r = (b["sla_applicable"] - b["sla_met"]) if b["sla_applicable"] else 0

        fr_missed_r = (b["first_response_total"] - b["first_response_met"]) if b["first_response_total"] else 0

        resource_stats[r] = {"count":b["count"],"mttr":mttr,"sla":sla,"first_response_sla":fr_sla,"mttr_missed":mttr_missed_r,"fr_missed":fr_missed_r,"tickets":b["tickets"]}

 

    return {

        "overall":{"mttr":overall_mttr,"sla":overall_sla,"first_response_sla":overall_first_response,"mttr_missed":len(mttr_missed_tickets),"fr_missed":len(fr_missed_tickets)},

        "by_priority":priority_stats,

        "by_resource":resource_stats,

        "mttr_missed_tickets": mttr_missed_tickets,

        "fr_missed_tickets": fr_missed_tickets

    }

 

# -------------------------------

# Report

# -------------------------------

def generate_summary(kpis):

    lines = []

    if kpis["overall"]["mttr"] > 24:

        lines.append("Average ticket resolution time exceeds 24 hours.")

    if kpis["overall"]["sla"] < 90:

        lines.append("Overall SLA compliance is below 90%.")

    if kpis["overall"]["first_response_sla"] < 90:

        lines.append("Overall First Response SLA is below 90%.")

    if not lines:

        lines.append("Ticket performance is operating within normal thresholds.")

    return " ".join(lines)

 

def render_report(kpis, summary):

    def colorize(val):

        if val >= 90: return "green"

        elif val >= 70: return "orange"

        else: return "red"

 

    # Overall Tiles

    overall_tiles = f"""

    <div class="kpis">

        <div class="tile">

            <h2>{kpis['overall']['mttr']}h</h2>

            <p>Overall MTTR</p>

            <small>MTTR Missed: {kpis['overall']['mttr_missed']}</small>

        </div>

        <div class="tile">

            <h2 style="color:{colorize(kpis['overall']['sla'])}">{kpis['overall']['sla']}%</h2>

            <p>Overall SLA Compliance</p>

        </div>

        <div class="tile">

            <h2 style="color:{colorize(kpis['overall']['first_response_sla'])}">{kpis['overall']['first_response_sla']}%</h2>

            <p>Overall First Response SLA</p>

            <small>Missed: {kpis['overall']['fr_missed']}</small>

        </div>

    </div>

    """

 

    # Priority Tiles

    priority_tiles = ""

    for p, stats in sorted(kpis["by_priority"].items()):

        priority_tiles += f"""

        <div class="tile">

            <h2 style="color:{colorize(stats['sla'])}">{stats['sla']}%</h2>

            <p>{p} SLA</p>

            <small>MTTR: {stats['mttr']}h • MTTR Missed: {stats['mttr_missed']} • 1st Response: {stats['first_response_sla']}% • Missed: {stats['fr_missed']} • Tickets: {stats['count']}</small>

        </div>

        """

 

    # Resource Section (Accordion) with Color-coded Cards

    resource_section = ""

    for r, stats in sorted(kpis["by_resource"].items()):

        card_color = colorize(stats["sla"])

        ticket_rows = ""

        for t in stats["tickets"]:

            mttr_badge = f"<span style='color:red;font-weight:bold'>MTTR</span>" if t["MTTRMissed"] else ""

            fr_badge = f"<span style='color:red;font-weight:bold'>FR</span>" if t["FRMissed"] else ""

            ticket_rows += f"""

            <tr>

                <td>{t['TicketNumber']}</td>

                <td>{t['Title']}</td>

                <td>{t['Priority']}</td>

                <td>{t['ResolvedDate']}</td>

                <td>{mttr_badge}</td>

                <td>{fr_badge}</td>

            </tr>

            """

 

        resource_section += f"""

        <details>

            <summary style="color:{card_color}; font-weight:bold;">{r} - SLA {stats['sla']}%</summary>

            <table class="resource-table">

                <thead>

                    <tr>

                        <th>Ticket #</th>

                        <th>Title</th>

                        <th>Priority</th>

                        <th>Resolved Date</th>

                        <th>MTTR Miss</th>

                        <th>FR Miss</th>

                    </tr>

                </thead>

                <tbody>

                    {ticket_rows}

                </tbody>

            </table>

        </details>

        """

 

    # Main tables for missed tickets

    mttr_rows = ""

    for t in kpis["mttr_missed_tickets"]:

        mttr_rows += f"""

        <tr style="background:#fee">

            <td>{t['TicketNumber']}</td>

            <td>{t['Title']}</td>

            <td>{t['Priority']}</td>

            <td>{t['PrimaryResource']}</td>

            <td>{t['MTTRHours']}</td>

        </tr>

        """

 

    fr_rows = ""

    for t in kpis["fr_missed_tickets"]:

        fr_rows += f"""

        <tr style="background:#fee">

            <td>{t['TicketNumber']}</td>

            <td>{t['Title']}</td>

            <td>{t['Priority']}</td>

            <td>{t['PrimaryResource']}</td>

            <td>{t['FirstResponse']}</td>

            <td>{t['FirstResponseDue']}</td>

        </tr>

        """

 

    html = f"""

<!DOCTYPE html>

<html>

<head>

    <title>Autotask Ticket Dashboard</title>

    <style>

        body {{ font-family: system-ui, sans-serif; margin:40px; background:#ffffff; }}

        h1 {{ margin-bottom:5px; }}

        .kpis {{ display:flex; gap:20px; margin-top:20px; flex-wrap:wrap; }}

        .tile {{ background:#f3f4f6; padding:20px; border-radius:10px; min-width:220px; }}

        .tile h2 {{ margin:0; font-size:2em; }}

        small {{ display:block; margin-top:5px; color:#555; font-size:0.9em; }}

        table {{ border-collapse: collapse; width: 100%; margin-top:10px; }}

        th, td {{ border:1px solid #ccc; padding:6px; text-align:left; }}

        th {{ background:#eee; cursor:pointer; }}

        tr:nth-child(even) {{ background:#f9f9f9; }}

        details {{ margin-bottom:15px; }}

        summary {{ font-weight:bold; font-size:1.1em; cursor:pointer; }}

    </style>

</head>

<body>

 

<h1>Autotask Support Dashboard</h1>

<p><em>{summary}</em></p>

 

<h2>Overall Performance</h2>

{overall_tiles}

 

<h2>Performance by Priority</h2>

<div class="kpis">{priority_tiles}</div>

 

<h2>Tickets by Resource</h2>

{resource_section}

 

<h2>MTTR Missed Tickets</h2>

<table>

    <tr>

        <th>Ticket #</th>

        <th>Title</th>

        <th>Priority</th>

        <th>Primary Resource</th>

        <th>MTTR (h)</th>

    </tr>

    {mttr_rows}

</table>

 

<h2>First Response Missed Tickets</h2>

<table>

    <tr>

        <th>Ticket #</th>

        <th>Title</th>

        <th>Priority</th>

        <th>Primary Resource</th>

        <th>First Response</th>

        <th>First Response Due</th>

    </tr>

    {fr_rows}

</table>

 

</body>

</html>

"""

    return html

 

# -------------------------------

# Main

# -------------------------------

# -------------------------------

# Main (File Picker Version - No Installs)

# -------------------------------

def process_file(file_path):

    tickets = load_tickets(file_path)

    if not tickets:

        messagebox.showerror("Error", "No tickets loaded!")

        return

 

    kpis = calculate_kpis(tickets)

    summary = generate_summary(kpis)

 

    os.makedirs("output", exist_ok=True)

    output_path = os.path.join("output", "report.html")

 

    with open(output_path, "w", encoding="utf-8") as f:

        f.write(render_report(kpis, summary))

 

    webbrowser.open(f"file://{os.path.abspath(output_path)}")

    messagebox.showinfo("Success", "Report generated successfully!")

 

 

def main():

    root = tk.Tk()

    root.title("Autotask Report Generator")

    root.geometry("400x200")

    root.resizable(False, False)

 

    label = tk.Label(

        root,

        text="Select Ticket Velocity Month .csv to generate the dashboard",

        wraplength=350,

        font=("Arial", 11)

    )

    label.pack(pady=30)

 

    def select_file():

        file_path = filedialog.askopenfilename(

            title="Select CSV File",

            filetypes=[("CSV Files", "*.csv")]

        )

        if file_path:

            process_file(file_path)

 

    button = tk.Button(

        root,

        text="Select CSV File",

        command=select_file,

        width=20,

        height=2

    )

    button.pack()

 

    root.mainloop()

 

if __name__ == "__main__":

    main()