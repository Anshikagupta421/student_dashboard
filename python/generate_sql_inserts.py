"""Generate sql/02_insert_data.sql directly from processed CSV datasets."""

from __future__ import annotations

import pandas as pd

from config import DATA_PROCESSED_DIR, SQL_DIR


def sql_str(value: object) -> str:
    """Safely format a Python string for Oracle SQL single-quoted literals."""
    text = str(value).replace("'", "''")
    return f"'{text}'"


def generate_inserts() -> None:
    """Emit Oracle INSERT statements for STUDENTS, MARKS, ATTENDANCE, and DATA_QUALITY_LOG."""
    SQL_DIR.mkdir(parents=True, exist_ok=True)

    students = pd.read_csv(DATA_PROCESSED_DIR / "students_clean.csv")
    marks = pd.read_csv(DATA_PROCESSED_DIR / "marks_clean.csv")
    attendance = pd.read_csv(DATA_PROCESSED_DIR / "attendance_clean.csv")
    issues = pd.read_csv(DATA_PROCESSED_DIR / "invalid_records_log.csv")

    lines = [
        "-- ============================================================================",
        "-- File        : 02_insert_data.sql",
        "-- Project     : Student Performance and Attendance Dashboard",
        "-- Description : Auto-generated Oracle INSERT statements matching the exact",
        "--               cleaned CSV datasets (120 students, 720 marks, 120 attendance).",
        "-- ============================================================================",
        "",
        "SET DEFINE OFF;",
        "",
        "-- ----------------------------------------------------------------------------",
        f"-- 1. STUDENTS ({len(students)} rows)",
        "-- ----------------------------------------------------------------------------",
    ]

    for _, r in students.iterrows():
        lines.append(
            "INSERT INTO STUDENTS (student_id, student_name, gender, class_name, enrollment_year) "
            f"VALUES ({sql_str(r['student_id'])}, {sql_str(r['student_name'])}, "
            f"{sql_str(r['gender'])}, {sql_str(r['class_name'])}, {int(r['enrollment_year'])});"
        )

    lines.extend(
        [
            "",
            "-- ----------------------------------------------------------------------------",
            f"-- 2. MARKS ({len(marks)} rows)",
            "-- ----------------------------------------------------------------------------",
        ]
    )
    for _, r in marks.iterrows():
        lines.append(
            "INSERT INTO MARKS (student_id, subject_name, marks_obtained, maximum_marks, exam_status, data_quality_flag) "
            f"VALUES ({sql_str(r['student_id'])}, {sql_str(r['subject_name'])}, "
            f"{int(r['marks_obtained'])}, {int(r['maximum_marks'])}, "
            f"{sql_str(r['exam_status'])}, {sql_str(r['data_quality_flag'])});"
        )

    lines.extend(
        [
            "",
            "-- ----------------------------------------------------------------------------",
            f"-- 3. ATTENDANCE ({len(attendance)} rows)",
            "-- ----------------------------------------------------------------------------",
        ]
    )
    for _, r in attendance.iterrows():
        lines.append(
            "INSERT INTO ATTENDANCE (student_id, total_working_days, present_days, absent_days, data_quality_flag) "
            f"VALUES ({sql_str(r['student_id'])}, {int(r['total_working_days'])}, "
            f"{int(r['present_days'])}, {int(r['absent_days'])}, {sql_str(r['data_quality_flag'])});"
        )

    lines.extend(
        [
            "",
            "-- ----------------------------------------------------------------------------",
            f"-- 4. DATA_QUALITY_LOG ({len(issues)} audit entries)",
            "-- ----------------------------------------------------------------------------",
        ]
    )
    for _, r in issues.iterrows():
        orig = str(r["original_value"])[:450]
        action = str(r["action_taken"])[:450]
        lines.append(
            "INSERT INTO DATA_QUALITY_LOG (dataset_name, record_key, issue_type, severity, original_value, action_taken) "
            f"VALUES ({sql_str(r['dataset'])}, {sql_str(r['record_key'])}, "
            f"{sql_str(r['issue_type'])}, {sql_str(r['severity'])}, "
            f"{sql_str(orig)}, {sql_str(action)});"
        )

    lines.extend(
        [
            "",
            "COMMIT;",
            "",
            "-- Run PL/SQL refresh procedure next (05_plsql_procedure.sql) to populate STUDENT_PERFORMANCE.",
        ]
    )

    out_file = SQL_DIR / "02_insert_data.sql"
    out_file.write_text("\n".join(lines), encoding="utf-8")
    print(f"Generated {out_file} ({len(lines)} lines).")


if __name__ == "__main__":
    generate_inserts()
