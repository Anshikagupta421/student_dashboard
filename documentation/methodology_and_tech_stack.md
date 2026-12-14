# Methodology & Technology Stack

## 1. Project Methodology (CRISP-DM Adapted Analytics Workflow)
The project follows an automated, modular 6-stage lifecycle:

1. **Data Generation (`python/generate_datasets.py`)**
   - Uses `numpy.random.default_rng(seed=42)` to create 120 students across `CSE-AIML-A`, `CSE-AIML-B`, `CSE-DS-A`, and `CSE-CS-A`, 6 core B.Tech subjects, correlated attendance (`total_working_days = 180`), and 25 controlled data anomalies.
2. **Data Cleaning & Validation (`python/data_cleaning.py`)**
   - Enforces referential integrity (quarantines orphan `STU9999`), deduplicates keys, repairs out-of-range marks and attendance imbalances, imputes missing values, and records all 25 anomalies in `data/processed/invalid_records_log.csv`.
   - Computes `overall_percentage`, `attendance_percentage`, `grade`, `pass_fail_status`, `student_rank`, `dense_rank`, `class_rank`, `is_topper`, and `is_low_attendance`.
3. **Exploratory Data Analysis & Visualization (`python/data_analysis.py`)**
   - Produces descriptive statistics, Pearson correlation (`r = 0.781`), subject/class/gender aggregations, 8 PNG charts, and an executive dashboard preview.
4. **Relational Database & PL/SQL Processing (`sql/`)**
   - Normalizes entities into `STUDENTS`, `MARKS`, `ATTENDANCE`, `STUDENT_PERFORMANCE`, and `DATA_QUALITY_LOG` with Oracle constraints, indexes, analytical queries, Power BI views, and PL/SQL refresh/alert procedures.
5. **Business Intelligence Layer (`powerbi/`)**
   - Provides Power Query M ingestion queries, Star Schema documentation, JSON visual theme, and 20+ DAX measures for 4 interactive Power BI pages.
6. **Automated Verification & Packaging (`python/test_pipeline.py`, `run_project.bat`)**
   - Validates every business rule programmatically and executes the entire pipeline end-to-end with one command.

## 2. Role of Each Technology

| Technology | Role in Project | Key Deliverables |
|---|---|---|
| **Python (Pandas, NumPy)** | Automated data generation, ETL cleaning, anomaly audit logging, grading/ranking computation, and unit testing | `generate_datasets.py`, `data_cleaning.py`, `test_pipeline.py`, `run_pipeline.py` |
| **Matplotlib & Seaborn** | Statistical charting, regression trend visualization, distribution analysis, and diagram rendering | 8 analytical PNG charts, executive preview, ER & architecture PNGs |
| **Jupyter Notebook** | Interactive narrative combining code, tables, charts, insights, and executive conclusions | `notebooks/student_performance_analysis.ipynb` |
| **Oracle SQL** | Relational schema DDL, data integrity constraints, dataset loading, analytical window queries (`RANK`, `DENSE_RANK`), and Power BI views | `01_create_tables.sql` through `04_views.sql` |
| **Oracle PL/SQL** | Stored function (`FN_CALCULATE_GRADE`) and procedures (`SP_REFRESH_STUDENT_PERFORMANCE`, `SP_IDENTIFY_LOW_ATTENDANCE`) with cursor loops and exception handling | `05_plsql_procedure.sql` |
| **Power BI & DAX** | Interactive executive dashboard design, custom theme, Star Schema modeling, and dynamic KPI/ranking/conditional formatting measures | `dax_measures.dax`, `power_query_m_scripts.m`, `theme_college_analytics.json`, `powerbi_assembly_guide.md` |
