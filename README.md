# Student Performance and Attendance Dashboard

An end-to-end **Data Analytics & Business Intelligence** project built with **Python, Pandas, NumPy, Matplotlib, Seaborn, Oracle SQL, Oracle PL/SQL, Power BI, DAX, and Jupyter Notebook**.

![Executive Dashboard Preview](screenshots/dashboard_executive_preview.png)

---

## Key Highlights
- **120 Synthetic B.Tech Students** across 4 sections (`CSE-AIML-A`, `CSE-AIML-B`, `CSE-DS-A`, `CSE-CS-A`) and 6 core subjects (**720 mark records** + **120 attendance records**).
- **Transparent Data Quality Auditing:** 25 realistic anomalies (duplicates, missing fields, out-of-range marks, attendance mismatches, orphan FK) detected, repaired/quarantined, and preserved in `data/processed/invalid_records_log.csv`.
- **Strong Analytical Signal:** Pearson correlation **r = 0.781** between attendance and overall marks (`>=75%` attendance -> **98.8% pass rate** vs `<75%` -> **40.5% pass rate**).
- **Complete Oracle SQL & PL/SQL Suite:** DDL constraints, auto-generated `INSERT` statements matching the CSVs, `RANK()`/`DENSE_RANK()` analytics, Power BI views, and PL/SQL stored procedures with exception handling.
- **Power BI Ready:** Custom JSON theme, Power Query M ingestion scripts, 20+ DAX measures, Star Schema docs, and step-by-step 4-page build guide.
- **One-Click Execution & Testing:** Run `run_project.bat` to execute data generation, cleaning, analysis, SQL insert generation, diagram rendering, and automated `unittest` verification.

---

## Project Structure

```text
Student-Performance-Attendance-Dashboard/
├── data/
│   ├── raw/                     # Raw CSVs with realistic anomalies (students, marks, attendance)
│   └── processed/               # Cleaned CSVs, performance summary, invalid_records_log.csv
├── python/
│   ├── config.py                # Central paths, thresholds, grading rules, palette
│   ├── generate_datasets.py     # Reproducible 120-student dataset generator
│   ├── data_cleaning.py         # ETL cleaning, anomaly audit logging, grades, rankings
│   ├── data_analysis.py         # Statistical metrics, 8 charts, executive preview, insights
│   ├── generate_sql_inserts.py  # Generates sql/02_insert_data.sql from clean CSVs
│   ├── generate_diagrams.py     # Renders ER, architecture, and pipeline PNG diagrams
│   ├── run_pipeline.py          # Master Python pipeline orchestrator
│   └── test_pipeline.py         # Automated unittest suite
├── sql/
│   ├── 01_create_tables.sql     # Oracle DDL (PK, FK, CHECK constraints, indexes)
│   ├── 02_insert_data.sql       # Auto-generated INSERT statements (120 + 720 + 120 + 25 rows)
│   ├── 03_analysis_queries.sql  # Analytical queries (RANK, DENSE_RANK, subjects, attendance)
│   ├── 04_views.sql             # Reusable Oracle views for Power BI
│   └── 05_plsql_procedure.sql   # PL/SQL function & refresh/alert procedures
├── powerbi/
│   ├── dax_measures.dax         # Complete DAX measures for all 4 dashboard pages
│   ├── power_query_m_scripts.m  # Power Query M import & Dim_Grade scripts
│   ├── theme_college_analytics.json
│   ├── data_model_documentation.md
│   └── powerbi_assembly_guide.md
├── notebooks/
│   └── student_performance_analysis.ipynb
├── reports/
│   ├── charts/                  # 8 high-DPI analytical PNG charts
│   ├── business_insights_report.md
│   ├── data_validation_report.md
│   ├── college_project_report.md
│   └── summary_metrics.json
├── diagrams/
│   ├── er_diagram.mmd / .png
│   ├── system_architecture.mmd / .png
│   └── data_pipeline_flow.mmd / .png
├── screenshots/                 # Dashboard preview & exported analytical visuals
├── documentation/               # Problem statement, methodology, data dictionary, conclusion, viva Q&A
├── requirements.txt
├── run_project.bat
└── README.md
```

---

## Quick Start (One Command)

### 1. Run Full Data Pipeline & Automated Tests
Double-click **`run_project.bat`** or run from Command Prompt / PowerShell inside the project folder:

```bat
run_project.bat
```

This automatically runs:
1. Dataset generation (`data/raw/`)
2. Data cleaning & audit logging (`data/processed/`)
3. Statistical analysis & chart generation (`reports/charts/`, `screenshots/`)
4. Oracle SQL insert script synchronization (`sql/02_insert_data.sql`)
5. Diagram rendering (`diagrams/`)
6. Automated unit tests (`python/test_pipeline.py`)

### 2. Launch Interactive Web Dashboard (Streamlit + Plotly)
Double-click **`dashboard\run_dashboard.bat`** or run from your terminal:

```bat
cd Student-Performance-Attendance-Dashboard\dashboard
pip install -r requirements.txt
streamlit run app.py
```

Then open **`http://localhost:8501`** in your browser to explore all 4 interactive pages (*Executive Overview*, *Academic Performance*, *Attendance Analysis*, and *Student Details*).

---

## External Application Steps (Oracle DB & Power BI Desktop)
- **Oracle Database:** Execute `sql/01_create_tables.sql` through `sql/05_plsql_procedure.sql` sequentially in Oracle SQL*Plus or SQL Developer.
- **Power BI Desktop:** Follow `powerbi/powerbi_assembly_guide.md` to import `data/processed/*.csv` (or Oracle views), apply `powerbi/theme_college_analytics.json`, paste `powerbi/dax_measures.dax`, and save your `.pbix` file.
