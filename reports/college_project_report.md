# B.Tech (CSE – AI & ML) Mini / Major Project Report

---

**PROJECT TITLE:**  
# STUDENT PERFORMANCE AND ATTENDANCE DASHBOARD

**Submitted in partial fulfillment of the requirements for the award of the degree of**  
**Bachelor of Technology in Computer Science & Engineering (Artificial Intelligence & Machine Learning)**

**Academic Year:** 2026–2027  
**Technology Stack:** Python (Pandas, NumPy, Matplotlib, Seaborn), Oracle SQL & PL/SQL, Power BI & DAX, Jupyter Notebook

---

## ABSTRACT

Academic institutions generate substantial student assessment and attendance data every semester, yet departmental decision-making often suffers from fragmented spreadsheets, undetected data errors, and delayed identification of at-risk students. This project designs and implements an automated, end-to-end **Student Performance and Attendance Dashboard** covering data engineering, relational database management, statistical analysis, and interactive business intelligence.

Using reproducible Python scripts, synthetic datasets for **120 students** across **4 B.Tech sections** and **6 core subjects** (720 subject mark records and 120 attendance records) were generated along with **25 intentional data anomalies**. An automated ETL cleaning pipeline deduplicates records, enforces referential integrity, repairs out-of-range scores and attendance inconsistencies, and preserves every anomaly in an audit log (`invalid_records_log.csv`). Normalized Oracle SQL schemas, analytical queries (`RANK()`, `DENSE_RANK()`), Power BI views, and PL/SQL refresh procedures (`SP_REFRESH_STUDENT_PERFORMANCE`) mirror the business logic at the database tier.

Statistical analysis reveals a strong positive Pearson correlation (**r = 0.781**) between attendance percentage and overall marks: students meeting the 75% attendance threshold achieved a **98.8% pass rate** and **77.40% average marks**, whereas students below 75% averaged **47.87% marks** with only a **40.5% pass rate**. The final deliverable includes 8 analytical charts, an executed Jupyter notebook, Power BI DAX measures and theme assets, automated unit tests, and a single-click batch runner (`run_project.bat`).

---

## TABLE OF CONTENTS

1. **Chapter 1: Introduction**
   - 1.1 Background & Motivation
   - 1.2 Problem Statement
   - 1.3 Objectives
2. **Chapter 2: System Architecture & Technology Stack**
   - 2.1 End-to-End Architecture
   - 2.2 Role of Python, Oracle SQL, PL/SQL, and Power BI
3. **Chapter 3: Dataset Design & Data Cleaning Methodology**
   - 3.1 Schema & Data Dictionary
   - 3.2 Anomaly Injection & Validation Audit
   - 3.3 Grading, Ranking, and Risk Rules
4. **Chapter 4: Database Engineering (Oracle SQL & PL/SQL)**
   - 4.1 Entity-Relationship Model & Constraints
   - 4.2 Analytical Window Queries & Views
   - 4.3 PL/SQL Automation & Exception Handling
5. **Chapter 5: Exploratory Data Analysis & Results**
   - 5.1 Executive KPI Outcomes
   - 5.2 Key Visual Findings
6. **Chapter 6: Power BI Dashboard Design**
   - 6.1 Star Schema & DAX Measures
   - 6.2 Four-Page Interactive Layout
7. **Chapter 7: Testing, Conclusion & Future Scope**
   - 7.1 Automated Verification Suite
   - 7.2 Conclusion & Future Enhancements
8. **References**

---

## CHAPTER 1: INTRODUCTION

### 1.1 Background & Motivation
Early detection of academic distress is one of the highest-impact applications of educational data analytics. When attendance registers and internal assessment marks live in disconnected files, faculty mentors cannot rapidly quantify how absenteeism impacts subject pass rates or identify which cohorts require remedial intervention.

### 1.2 Problem Statement
1. Manual spreadsheet aggregation is error-prone and fails silently when duplicates, missing fields, or invalid values (>100 marks or negative absent days) occur.
2. Faculty lack unified KPIs comparing section-wise pass rates, subject difficulty, topper rankings, and attendance shortages in real time.

### 1.3 Objectives
- Build an automated Python ETL pipeline that cleans raw CSVs and logs all anomalies transparently.
- Implement normalized Oracle SQL tables, views, analytical ranking queries, and PL/SQL stored procedures.
- Deliver statistical insights and visualizations using Pandas, NumPy, Matplotlib, Seaborn, and Jupyter.
- Design a 4-page Power BI dashboard backed by DAX measures, custom theming, and slicers.
- Verify everything through automated unit tests and a one-click batch execution script.

---

## CHAPTER 2: SYSTEM ARCHITECTURE & TECHNOLOGY STACK

### 2.1 End-to-End Architecture
Refer to `diagrams/system_architecture.png` and `diagrams/data_pipeline_flow.png`:
1. **Ingestion Layer (`data/raw/`):** `students.csv`, `marks.csv`, `attendance.csv`.
2. **Processing & QA Layer (`python/`):** Cleaning, validation logging, KPI derivation, chart rendering, and SQL insert generation.
3. **Database Layer (`sql/`):** Oracle DDL (`01_create_tables.sql`), dataset inserts (`02_insert_data.sql`), analytical queries (`03_analysis_queries.sql`), Power BI views (`04_views.sql`), and PL/SQL procedures (`05_plsql_procedure.sql`).
4. **Presentation Layer (`powerbi/`, `reports/`, `notebooks/`):** Interactive Power BI blueprint, Jupyter notebook, and college documentation.

### 2.2 Technology Roles
- **Python (3.13), Pandas, NumPy:** Automated ETL, cleaning, deduplication, statistical computation, unit testing.
- **Matplotlib & Seaborn:** 8 high-resolution analytical charts, executive summary board, ER & architecture diagrams.
- **Oracle SQL & PL/SQL:** Enterprise relational modeling, integrity constraints, `RANK()`/`DENSE_RANK()` analytics, Power BI views, and transactional summary refresh procedures.
- **Power BI & DAX:** Dynamic KPIs, cross-filtering slicers (class, subject, gender, grade), conditional formatting, and custom tooltips.

---

## CHAPTER 3: DATASET DESIGN & DATA CLEANING METHODOLOGY

### 3.1 Cohort Design
- **Students:** 120 unique students (`STU1001`–`STU1120`) evenly distributed across 4 sections (`CSE-AIML-A`, `CSE-AIML-B`, `CSE-DS-A`, `CSE-CS-A`) and 3 enrollment years (`2023`, `2024`, `2025`).
- **Subjects (6):** Machine Learning, Database Management Systems, Python Programming, Data Structures & Algorithms, Linear Algebra & Statistics, and Operating Systems.
- **Attendance:** 180 working days per student, generated with realistic latent engagement correlation.

### 3.2 Data Cleaning & Audit Results
The cleaning script detected, repaired/quarantined, and logged **25 anomalies**:
- **9 Duplicates:** 3 in `students.csv`, 4 in `marks.csv`, 2 in `attendance.csv`.
- **1 Referential Integrity Violation:** Orphan student `STU9999` quarantined from `marks_clean.csv`.
- **8 Missing Values:** Imputed/recovered algebraically (e.g., `present_days = total - absent`) or via subject medians/modes.
- **7 Out-of-Range / Consistency Errors:** Negative marks (`-8`), marks >100 (`112`, `105`), zero maximum marks (`0`), `present_days > 180` (`195`), negative `absent_days` (`-5`), and unbalanced attendance sums.

### 3.3 Grading & Classification Rules
- **Pass Criteria:** `overall_percentage >= 40%` AND `failed_subjects == 0` (every subject `>= 40%` and `Present`).
- **Grades:** `O` (>=90%), `A+` (>=80%), `A` (>=70%), `B+` (>=60%), `B` (>=50%), `C` (>=40%), `F` (Fail).
- **Topper Flag:** `overall_percentage >= 85%` AND `pass_fail_status == 'Pass'`.
- **Low Attendance Flag:** `attendance_percentage < 75%`.

---

## CHAPTER 4: DATABASE ENGINEERING (ORACLE SQL & PL/SQL)

- **Schema (`diagrams/er_diagram.png`):** `STUDENTS` (`1:N` -> `MARKS`, `1:1` -> `ATTENDANCE`, `1:1` -> `STUDENT_PERFORMANCE`) plus `DATA_QUALITY_LOG`.
- **Analytical Queries (`03_analysis_queries.sql`):** Computes competition rankings (`RANK()`), dense rankings (`DENSE_RANK()`), section-wise toppers (`PARTITION BY class_name`), subject `MEDIAN` & `STDDEV`, and attendance-band pass rates.
- **PL/SQL Automation (`05_plsql_procedure.sql`):** `FN_CALCULATE_GRADE`, `SP_REFRESH_STUDENT_PERFORMANCE` (with atomic `DELETE` + `INSERT` + `COMMIT` and `NO_DATA_FOUND`/`VALUE_ERROR`/`OTHERS` rollback handling), and `SP_IDENTIFY_LOW_ATTENDANCE` (parameterized cursor alert loop).

---

## CHAPTER 5: EXPLORATORY DATA ANALYSIS & RESULTS

### 5.1 Summary Metrics (120 Clean Students)
| Metric | Value |
|---|---|
| Total Students | 120 |
| Overall Average Marks | 68.29% (Median: 70.50%, SD: 19.53%) |
| Overall Average Attendance | 80.25% (Median: 84.16%) |
| Overall Pass Rate | 80.83% (97 Passed / 23 Failed) |
| Academic Toppers (>=85% & Pass) | 28 students |
| Low-Attendance Cohort (<75%) | 37 students (30.8%) |
| Attendance–Marks Correlation (r) | **0.781** |

### 5.2 Key Analytical Findings
1. **Attendance Strongly Predicts Success:** Students with >=75% attendance achieved a **98.8% pass rate** and **77.40% average marks**, compared to **40.5% pass rate** and **47.87% average marks** for students below 75%.
2. **Subject Insights:** **Python Programming** had the highest mean score (**73.02%**, pass rate **91.7%**), while **Data Structures & Algorithms** had the lowest mean (**64.49%**, pass rate **88.3%**).
3. **Section Comparison:** **CSE-AIML-A** led with **73.98%** average marks and **93.3%** pass rate; **CSE-CS-A** trailed at **61.07%** average marks and **70.0%** pass rate.
4. **Top Ranker:** Rank #1 overall is **Siddharth Mishra (`STU1045`, `CSE-AIML-A`)** with **99.00%** marks and **95.6%** attendance.

*(Charts are stored in `reports/charts/` and `screenshots/`.)*

---

## CHAPTER 6: POWER BI DASHBOARD DESIGN

The Power BI layer (`powerbi/`) defines a 4-page dashboard:
1. **Executive Overview:** 6 KPI cards, Top 10 students bar chart, class-wise comparison, Pass vs Fail donut, Grade distribution.
2. **Academic Performance:** Subject-wise average marks & pass rate, Class × Subject conditional heatmap matrix.
3. **Attendance Analysis:** Attendance vs Marks scatter plot with 75% cutoff line, attendance tier breakdown, low-attendance alert table.
4. **Student Details:** Full searchable/sortable rank table with conditional badges and dynamic report tooltips.

All pages share synchronized slicers for **Class**, **Subject**, **Gender**, and **Grade**, styled via `theme_college_analytics.json` and powered by 20+ DAX measures in `dax_measures.dax`.

---

## CHAPTER 7: TESTING, CONCLUSION & FUTURE SCOPE

### 7.1 Automated Verification
`python/test_pipeline.py` runs automated `unittest` assertions verifying raw vs clean counts, zero residual duplicates or nulls, marks bounds, attendance sum consistency, grade accuracy, pass/fail logic, ranking order, and output file creation. `run_project.bat` executes the full pipeline and test suite automatically.

### 7.2 Conclusion & Future Scope
The system provides a reproducible, college-ready analytics foundation. Future extensions include scikit-learn failure-risk prediction, automated SMTP alerts for <75% attendance, live ERP/biometric integration, and multi-semester CGPA tracking.

---

## REFERENCES
1. Wes McKinney, *Python for Data Analysis*, O'Reilly Media.
2. Oracle Corporation, *Oracle Database SQL & PL/SQL Language Reference*.
3. Microsoft Corporation, *Power BI & DAX Documentation*.
4. Seaborn & Matplotlib Official Documentation.
