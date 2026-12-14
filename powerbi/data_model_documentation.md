# Power BI Data Model Documentation

## 1. Architecture Pattern
The Power BI semantic model follows a **Star/Snowflake Analytical Schema** centered on `student_performance_summary` (student-grain dimension/fact hybrid) and `marks_clean` (subject-level fact table), ensuring slicers on Class, Gender, Grade, and Subject filter all visuals consistently without circular dependencies.

## 2. Tables Loaded
| Table Name | Source | Grain | Row Count |
|---|---|---|---|
| `student_performance_summary` | `data/processed/student_performance_summary.csv` | 1 row per student | 120 |
| `marks_clean` | `data/processed/marks_clean.csv` | 1 row per student × subject | 720 |
| `attendance_clean` | `data/processed/attendance_clean.csv` | 1 row per student | 120 |
| `Dim_Grade` | Power Query calculated table | 1 row per grade | 7 |
| `_Measures` | Empty DAX measure container | N/A | 0 |

*(Optional Oracle DirectQuery/Import alternative: replace the 3 CSV tables with `VW_STUDENT_PERFORMANCE_DETAILS`, `VW_SUBJECT_PERFORMANCE`, and `VW_LOW_ATTENDANCE_ALERT` from `sql/04_views.sql`.)*

## 3. Model Relationships
| From Table (Column) | To Table (Column) | Cardinality | Cross-Filter Direction | Active |
|---|---|---|---|---|
| `student_performance_summary[student_id]` | `marks_clean[student_id]` | One-to-Many (`1:*`) | Single (`student_performance_summary` filters `marks_clean`) | Yes |
| `student_performance_summary[student_id]` | `attendance_clean[student_id]` | One-to-One (`1:1`) | Single | Yes |
| `Dim_Grade[grade]` | `student_performance_summary[grade]` | One-to-Many (`1:*`) | Single (`Dim_Grade` filters `student_performance_summary`) | Yes |

## 4. Column Sorting & Formatting Rules
1. In `Dim_Grade`, select `grade` -> **Column tools** -> **Sort by column** -> `grade_sort_order`.
2. Format percentage columns (`overall_percentage`, `attendance_percentage`, `subject_percentage`) as Decimal Number (`0.00`).
3. Format `Pass Percentage`, `Subject Pass Rate %`, `Low Attendance Share %` DAX measures as Percentage (`0.0%`).
4. Set `enrollment_year` and `student_rank` Summarization to **Don't summarize**.
