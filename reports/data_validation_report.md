# Data Validation & Cleaning Audit Report

## 1. Executive Summary
The automated Python data validation pipeline (`python/data_cleaning.py`) inspected all three raw input files in `data/raw/` and produced clean, referentially consistent datasets in `data/processed/`. **Zero anomalies were silently discarded**: all **25 detected issues** were transparently logged in `data/processed/invalid_records_log.csv` with original values and remediation actions.

## 2. Dataset Reconciliation Table
| Source Dataset | Raw Rows | Duplicates Removed | Orphans Quarantined | Missing Imputed | Invalid Values Repaired | Clean Output Rows |
|---|---:|---:|---:|---:|---:|---:|
| `students.csv` | 123 | 3 | 0 | 3 | 0 | **120** |
| `marks.csv` | 725 | 4 | 1 | 3 | 4 | **720** |
| `attendance.csv` | 122 | 2 | 0 | 2 | 3 | **120** |
| **Total** | **970** | **9** | **1** | **8** | **7** | **960** |

## 3. Detailed Breakdown of Detected Anomalies (25 Issues)

### A. Referential Integrity Violations (1 Critical)
- **`marks.csv` — `STU9999 | Machine Learning`:** Orphan `student_id` absent from `students.csv`. Quarantined from `marks_clean.csv` and preserved in `invalid_records_log.csv` to prevent foreign-key failures in Oracle SQL (`fk_marks_student`).

### B. Duplicate Records (9 Warnings)
- **`students.csv` (3 duplicates):** `STU1003`, `STU1016`, `STU1031` deduplicated keeping first occurrence.
- **`marks.csv` (4 duplicates):** `STU1001|Operating Systems`, `STU1008|Python Programming`, `STU1021|Machine Learning`, `STU1044|Python Programming` deduplicated on composite key `(student_id, subject_name)`.
- **`attendance.csv` (2 duplicates):** `STU1012`, `STU1078` deduplicated keeping first occurrence.

### C. Missing Values (8 Minor/Warning)
- **`students.csv` (3):** `STU1005` & `STU1053` missing/blank `gender` imputed as `'Not Specified'`; `STU1020` missing `enrollment_year` imputed with dataset mode (`2024`).
- **`marks.csv` (3):** `STU1036|Machine Learning` missing `exam_status` inferred as `'Present'`; `STU1002|Linear Algebra & Statistics` and `STU1015|Database Management Systems` missing `marks_obtained` imputed with subject medians (`69` and `74`).
- **`attendance.csv` (2):** `STU1008` missing `present_days` algebraically recovered (`180 - 81 = 99`); `STU1034` missing `absent_days` algebraically recovered (`180 - 169 = 11`).

### D. Out-of-Range & Consistency Errors (7 Errors)
- **`marks.csv` (4):**
  - `STU1068|Machine Learning`: `maximum_marks = 0` repaired to `100`.
  - `STU1005|Database Management Systems`: `marks_obtained = 112` (>100) repaired with subject median (`74`).
  - `STU1024|Python Programming`: `marks_obtained = -8` (<0) repaired with subject median (`76`).
  - `STU1053|Data Structures & Algorithms`: `marks_obtained = 105` (>100) repaired with subject median (`67`).
- **`attendance.csv` (3):**
  - `STU1015`: `present=195, absent=10, total=180` repaired using median attendance rate (`152/180`).
  - `STU1062`: `present=150, absent=-5, total=180` recomputed `absent_days = 30`.
  - `STU1093`: `present=140, absent=20, total=180` recomputed `absent_days = 40`.

## 4. Post-Cleaning Integrity Verification
All post-cleaning assertions passed in `python/test_pipeline.py`:
- `0` remaining duplicates across all primary/composite keys
- `0` null values in clean datasets
- `100%` of `marks_obtained` within `[0, maximum_marks]`
- `100%` of `attendance` records satisfy `present_days + absent_days == total_working_days`
- `100%` referential integrity across `students_clean`, `marks_clean`, and `attendance_clean`
