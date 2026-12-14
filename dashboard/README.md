# Interactive Streamlit Web Dashboard

Web-based interactive analytics portal for the **Student Performance and Attendance Dashboard**, powered by **Streamlit** and **Plotly**, reading directly from `../data/processed/`.

## Features
- **4 Interactive Pages:** Executive Overview, Academic Performance, Attendance Analysis, and Student Details.
- **Synchronized Sidebar Filters:** Search by student name/ID, plus multi-select filters for Class, Subject, Gender, and Grade.
- **Interactive Plotly Visuals:** Top 10 students, class comparison, pass/fail donut, grade distribution, subject difficulty & box plots, class × subject heatmap, attendance-vs-marks regression scatter, attendance histogram, and individual student deep-dive.
- **CSV Exports:** One-click download for low-attendance early-warning alerts and filtered student rankings.

## Quick Launch

### Option 1: Double-Click Batch Launcher (Windows)
Run from `dashboard/`:
```bat
run_dashboard.bat
```

### Option 2: Terminal Command
```bash
cd Student-Performance-Attendance-Dashboard/dashboard
pip install -r requirements.txt
streamlit run app.py
```
Then open `http://localhost:8501` in your browser.
