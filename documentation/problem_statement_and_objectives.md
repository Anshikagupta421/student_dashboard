# Problem Statement & Project Objectives

## 1. Problem Statement
In engineering and undergraduate academic institutions, student academic records (internal/semester examination marks) and attendance logs are frequently stored in fragmented spreadsheets or disparate departmental registers. Faculty coordinators and Heads of Department face recurring challenges:
1. **Data Quality Issues:** Duplicate student entries, missing gender or enrollment fields, out-of-range scores (e.g., negative marks or marks exceeding maximum marks), and inconsistent attendance totals skew departmental reports.
2. **Delayed Risk Identification:** Identifying students falling below the mandatory 75% attendance threshold or failing core technical subjects often happens too late—after end-semester examinations rather than mid-semester when mentorship could still help.
3. **Lack of Unified Analytics:** Raw tabular spreadsheets cannot easily answer cross-dimensional questions such as *"How strongly does attendance correlate with pass rates?"* or *"Which section and subject require remedial sessions?"*

This project builds an end-to-end **Student Performance and Attendance Dashboard** pipeline combining **Python** (ETL, validation, statistical analysis), **Oracle SQL & PL/SQL** (relational persistence, analytical window functions, automated summary refresh), and **Power BI & DAX** (interactive executive decision-making).

## 2. Project Objectives
1. **Synthetic Realistic Data Engineering:** Generate reproducible datasets for 120 students across 4 engineering sections and 6 subjects, embedding realistic anomalies (duplicates, missing values, out-of-range marks, attendance mismatches, orphan foreign keys) to prove data quality handling.
2. **Automated Data Cleaning & Auditability:** Build a Python pipeline that cleans, validates, imputes/repairs anomalies, computes grades, pass/fail status, rankings, toppers, and low-attendance alerts while preserving every detected issue in an audit log (`invalid_records_log.csv`).
3. **Exploratory & Statistical Analysis:** Compute descriptive statistics, Pearson correlation between attendance and marks, and generate 8 publication-grade charts using Matplotlib and Seaborn.
4. **Enterprise Relational Storage (Oracle SQL & PL/SQL):** Design normalized tables with primary/foreign keys, check constraints, indexes, analytical `RANK()` / `DENSE_RANK()` queries, reusable Power BI views, and PL/SQL stored procedures with exception handling.
5. **Interactive Business Intelligence (Power BI):** Deliver a 4-page Power BI design with custom theme, DAX measures, slicers (class, subject, gender, grade), tooltips, and step-by-step assembly instructions.
6. **Reproducibility & Automated Testing:** Provide a single-click runner (`run_project.bat`), automated `unittest` suite, executed Jupyter notebook, and formal college project report.
