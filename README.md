 # Autotask Support Dashboard

A lightweight internal reporting tool built in plain Python to generate an interactive HTML dashboard from an Autotask ticket export CSV.

This project was created to solve an internal reporting problem — turning raw data from an Autotask widget export into a clean, visual performance dashboard for small-team SLA tracking.

No external libraries. No installations. Just Python.

## Purpose

I wanted to solve an internal problem.

Our team needed a simple way to track SLA performance and MTTR using data exported from an Autotask widget.

Instead of relying on manual spreadsheet analysis or external BI tools, this script:

Takes a CSV export directly from Autotask

Calculates performance metrics

Generates a visual HTML dashboard

Opens automatically in the browser

It functions as a small internal tracking tool for support teams.

## Features

✅ Overall MTTR (Mean Time to Resolution)

✅ Overall SLA compliance %

✅ First Response SLA %

✅ Performance breakdown by Priority

✅ Performance breakdown by Primary Resource

✅ Lists of MTTR missed tickets

✅ Lists of First Response missed tickets

✅ Color-coded performance indicators

✅ Expandable resource sections

✅ Zero external dependencies (standard Python only)

📂 Expected CSV Format

# The CSV must include these exact column headers:

**Ticket Number**

**Title**

**Created**

**Complete Date**

**Priority**

**Status**

**Resources**

**Total Hours Worked**

**First Response Time**

**First Response Due**

**Required Date Format**

All date fields must follow:

**MM/DD/YYYY HH:MM AM/PM**


Example:

01/02/2026 08:15 AM

## SLA Targets Used
Priority	SLA Target
Priority 1	4 hours
Priority 2	36 hours
Priority 3	48 hours
Priority 4	21 days

First Response SLA is calculated as:

First Response Time <= First Response Due

## How to Run
### Requirements

Python 3.8+

No additional packages required

**Run the Application**

A small file-picker window will open.

 Select Your CSV File

Choose your Autotask ticket export.

 View the Dashboard

The tool will:

Create output/report.html

Automatically open it in your default browser

 Output Overview

The generated dashboard includes:

🔹 Overall Performance

MTTR

SLA %

First Response SLA %

🔹 Performance by Priority

Color-coded SLA percentages per priority level.

🔹 Tickets by Resource

Expandable sections showing:

Ticket number

Title

Priority

Resolved date

MTTR miss indicator

First response miss indicator

🔹 Missed Ticket Tables

Dedicated tables listing:

All MTTR missed tickets

All First Response missed tickets

 ## Project Structure
project/
│
├── main.pyw
├── README.md
└── output/
    └── report.html (generated)

 Design Approach

Built entirely with Python standard library

No frameworks

No database

No web server

Simple HTML rendering

Designed for small internal use

The goal was to keep it:

Portable

Easy to run

Easy to share

Easy to maintain

# Why This Exists

This tool was built to solve a real internal reporting need using only core Python — transforming an Autotask widget CSV into a usable SLA dashboard without introducing new infrastructure or dependencies.

It demonstrates practical automation, data processing, and lightweight reporting for small operational teams.