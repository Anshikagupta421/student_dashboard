# Faculty Viva & Presentation Preparation Guide

Use these clear, concise answers when presenting your project to faculty evaluators:

1. **Q: Why did you inject errors into the raw CSV datasets instead of starting with clean data?**
   - **A:** Real-world institutional data almost always contains duplicates, missing values, out-of-range marks, and attendance discrepancies. Injecting 25 controlled anomalies proves that our Python ETL pipeline detects, repairs, and logs every anomaly in `invalid_records_log.csv` rather than failing or silently dropping records.

2. **Q: Why use both Python and Oracle SQL/PLSQL?**
   - **A:** Python (Pandas/NumPy) excels at rapid data cleaning, statistical correlation, and exploratory visualization, while Oracle SQL & PL/SQL provide enterprise-grade relational integrity (PK/FK/CHECK constraints), window ranking (`RANK()`, `DENSE_RANK()`), reusable Power BI views, and transactional stored procedures (`SP_REFRESH_STUDENT_PERFORMANCE`) with exception handling.

3. **Q: What is the difference between `RANK()` and `DENSE_RANK()` in your project?**
   - **A:** If two students tie at Rank #3, `RANK()` assigns both `3` and skips `4` (next is `5`), which matches standard competitive academic ranking. `DENSE_RANK()` assigns both `3` and gives the next distinct percentage `4` with no gaps. We compute both so faculty can inspect either view.

4. **Q: How is Pass/Fail determined?**
   - **A:** A student is marked `Pass` only if their `overall_percentage >= 40%` **and** they have `0` failed subjects (`subject_percentage >= 40%` and `exam_status = 'Present'` in every subject). This matches university backlog rules.

5. **Q: What is the single biggest analytical insight from your dashboard?**
   - **A:** Attendance strongly drives academic outcomes (`r = 0.781`): students with `>=75%` attendance have a **98.8% pass rate**, whereas students with `<75%` attendance drop to a **40.5% pass rate**. Flagging the 37 low-attendance students early can dramatically improve departmental pass percentages.

6. **Q: What is the difference between Power Query (M) and DAX in Power BI?**
   - **A:** Power Query (M) runs during data import/refresh to extract, clean, and shape tables (`power_query_m_scripts.m`), whereas DAX (`dax_measures.dax`) runs dynamically at query time inside visuals so KPIs like `Pass Percentage` and `Average Marks %` recalculate instantly when slicers change.
