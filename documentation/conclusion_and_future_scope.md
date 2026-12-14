# Project Conclusion & Future Scope

## 1. Conclusion
The **Student Performance and Attendance Dashboard** successfully demonstrates how raw, error-prone academic spreadsheets can be transformed into a reliable, auditable, and actionable decision-support system. Across the 120-student B.Tech cohort:
- **Data Reliability:** The automated Python validation engine caught and transparently logged **25 data quality anomalies** (duplicates, missing values, out-of-range marks, attendance mismatches, and an orphan foreign key) without silently dropping data.
- **Empirical Academic Findings:** Attendance exhibits a strong positive linear relationship with overall marks (**Pearson r = 0.781**). Students meeting the 75% attendance requirement achieved a **98.8% pass rate** and **77.40% average marks**, compared to only a **40.5% pass rate** and **47.87% average marks** among the **37 low-attendance students**.
- **Enterprise Readiness:** All business rules are mirrored consistently across Python, Oracle SQL (`RANK()`, `DENSE_RANK()`, reusable Power BI views), Oracle PL/SQL (`SP_REFRESH_STUDENT_PERFORMANCE`, `SP_IDENTIFY_LOW_ATTENDANCE`), and Power BI DAX measures.

## 2. Future Scope
1. **Predictive Early-Warning ML Model:** Train a scikit-learn classification model (Logistic Regression / Random Forest) on mid-semester internal marks and weekly attendance trends to predict end-semester failure risk before exams.
2. **Automated Email / SMS Mentor Alerts:** Integrate Oracle Database / Python SMTP notifications to automatically alert faculty mentors and parents whenever a student's rolling attendance drops below 75%.
3. **Live ERP & Biometric Integration:** Replace CSV ingestion with scheduled ETL connectors pulling directly from university ERP and RFID/biometric attendance APIs.
4. **Multi-Semester Longitudinal Tracking:** Extend the Star Schema with a `SEMESTER` dimension (`Dim_Semester`) to track GPA progression, backlog clearance rates, and cohort retention across all 8 B.Tech semesters.
5. **Power BI Service Scheduled Refresh & Row-Level Security (RLS):** Publish the `.pbix` report to Power BI Service with RLS so class coordinators view only their assigned sections while the Dean sees all departments.
