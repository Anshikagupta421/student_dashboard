# Data Dictionary

## 1. Raw Input Datasets (`data/raw/`)

### 1.1 `students.csv`
| Column | Data Type | Description | Constraints / Notes |
|---|---|---|---|
| `student_id` | String | Unique student identifier (e.g., `STU1001`) | Primary Key after deduplication |
| `student_name` | String | Full name of the student | Non-null |
| `gender` | String | `Male` / `Female` (missing values imputed to `Not Specified`) | Categorical |
| `class_name` | String | Section (`CSE-AIML-A`, `CSE-AIML-B`, `CSE-DS-A`, `CSE-CS-A`) | 30 students per section |
| `enrollment_year` | Integer | Admission cohort year (`2023`, `2024`, `2025`) | Mode-imputed if missing |

### 1.2 `marks.csv`
| Column | Data Type | Description | Constraints / Notes |
|---|---|---|---|
| `student_id` | String | Foreign key referencing `students.student_id` | Orphan `STU9999` quarantined |
| `subject_name` | String | Course name (6 B.Tech subjects) | Composite key `(student_id, subject_name)` |
| `marks_obtained` | Numeric | Score earned in the subject | Valid range `0` to `maximum_marks` |
| `maximum_marks` | Integer | Maximum possible score (standard `100`) | Must be `> 0` |
| `exam_status` | String | `Present` or `Absent` | Inferred if null |

### 1.3 `attendance.csv`
| Column | Data Type | Description | Constraints / Notes |
|---|---|---|---|
| `student_id` | String | Foreign key referencing `students.student_id` | Unique per student |
| `total_working_days` | Integer | Total instructional days (`180`) | Must be `> 0` |
| `present_days` | Integer | Number of days attended | `0 <= present_days <= total_working_days` |
| `absent_days` | Integer | Number of days absent | `present_days + absent_days == total_working_days` |

## 2. Processed Datasets (`data/processed/`)

### 2.1 `student_performance_summary.csv` (120 rows)
| Column | Data Type | Formula / Business Rule |
|---|---|---|
| `subjects_enrolled` | Integer | Count of valid subject records per student (`6`) |
| `total_marks_obtained` | Integer | Sum of `marks_obtained` across all 6 subjects |
| `total_maximum_marks` | Integer | Sum of `maximum_marks` (`600`) |
| `overall_percentage` | Float | `(total_marks_obtained / total_maximum_marks) * 100` |
| `attendance_percentage` | Float | `(present_days / total_working_days) * 100` |
| `is_low_attendance` | Boolean | `True` when `attendance_percentage < 75.0` |
| `attendance_status` | String | `Low (<75%)`, `Moderate (75-84%)`, `Good (>=85%)` |
| `failed_subjects` | Integer | Count of subjects with `subject_percentage < 40` or `Absent` |
| `pass_fail_status` | String | `Pass` if `overall_percentage >= 40` AND `failed_subjects == 0`, else `Fail` |
| `grade` | String | `O` (>=90), `A+` (>=80), `A` (>=70), `B+` (>=60), `B` (>=50), `C` (>=40), `F` (Fail) |
| `is_topper` | Boolean | `True` when `overall_percentage >= 85.0` AND `pass_fail_status == 'Pass'` |
| `student_rank` | Integer | Standard competition rank (`RANK()`) descending by `overall_percentage` |
| `dense_rank` | Integer | Dense rank (`DENSE_RANK()`) descending by `overall_percentage` |
| `class_rank` | Integer | Section-level rank partitioned by `class_name` |
| `is_top_10` | Boolean | `True` when `student_rank <= 10` |

### 2.2 `invalid_records_log.csv` (25 rows)
Preserves every detected anomaly with `dataset`, `record_key`, `issue_type`, `severity`, `original_value`, and `action_taken`.
