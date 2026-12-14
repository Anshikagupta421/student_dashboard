"""Phase 3: Data cleaning, validation, quality logging, and performance computation."""

from __future__ import annotations

import json
from typing import Any

import numpy as np
import pandas as pd

from config import (
    DATA_PROCESSED_DIR,
    DATA_RAW_DIR,
    GRADE_THRESHOLDS,
    LOW_ATTENDANCE_THRESHOLD,
    MAX_MARKS_PER_SUBJECT,
    PASS_OVERALL_MIN_PCT,
    PASS_SUBJECT_MIN_PCT,
    TOPPER_MIN_PCT,
)


def assign_grade(percentage: float, pass_status: str) -> str:
    """Assign letter grade based on overall percentage and pass/fail status."""
    if pass_status == "Fail":
        return "F"
    for threshold, grade in GRADE_THRESHOLDS:
        if percentage >= threshold:
            return grade
    return "F"


def classify_attendance(att_pct: float) -> str:
    """Categorize attendance percentage into readable status buckets."""
    if att_pct < LOW_ATTENDANCE_THRESHOLD:
        return "Low (<75%)"
    if att_pct < 85.0:
        return "Moderate (75-84%)"
    return "Good (>=85%)"


def _log_issue(
    log_rows: list[dict[str, Any]],
    dataset: str,
    record_key: str,
    issue_type: str,
    severity: str,
    original_value: Any,
    action_taken: str,
) -> None:
    """Append a structured data quality record without losing anomaly details."""
    log_rows.append(
        {
            "dataset": dataset,
            "record_key": str(record_key),
            "issue_type": issue_type,
            "severity": severity,
            "original_value": str(original_value),
            "action_taken": action_taken,
        }
    )


def clean_students(
    students_raw: pd.DataFrame, log_rows: list[dict[str, Any]]
) -> tuple[pd.DataFrame, dict[str, int]]:
    """Clean students master table: trim strings, log & drop duplicates, impute missing."""
    df = students_raw.copy()
    stats = {"raw_rows": len(df), "duplicates_removed": 0, "missing_imputed": 0}

    # Normalize whitespace strings to NaN
    for col in ["student_id", "student_name", "gender", "class_name"]:
        df[col] = df[col].astype("string").str.strip()
        df.loc[df[col] == "", col] = pd.NA

    # Detect and log duplicate student_id rows
    dup_mask = df.duplicated(subset=["student_id"], keep="first")
    for _, row in df[dup_mask].iterrows():
        _log_issue(
            log_rows,
            "students.csv",
            row["student_id"],
            "Duplicate Record",
            "Warning",
            row.to_dict(),
            "Removed duplicate student_id keeping first occurrence",
        )
    stats["duplicates_removed"] = int(dup_mask.sum())
    df = df[~dup_mask].copy()

    # Handle missing gender
    missing_gender = df["gender"].isna()
    for _, row in df[missing_gender].iterrows():
        _log_issue(
            log_rows,
            "students.csv",
            row["student_id"],
            "Missing Value (gender)",
            "Minor",
            "NULL/Blank",
            "Imputed as 'Not Specified'",
        )
    stats["missing_imputed"] += int(missing_gender.sum())
    df["gender"] = df["gender"].fillna("Not Specified")

    # Handle missing enrollment_year
    df["enrollment_year"] = pd.to_numeric(df["enrollment_year"], errors="coerce")
    missing_year = df["enrollment_year"].isna()
    mode_year = int(df["enrollment_year"].mode().iloc[0])
    for _, row in df[missing_year].iterrows():
        _log_issue(
            log_rows,
            "students.csv",
            row["student_id"],
            "Missing Value (enrollment_year)",
            "Minor",
            "NULL",
            f"Imputed with dataset mode ({mode_year})",
        )
    stats["missing_imputed"] += int(missing_year.sum())
    df["enrollment_year"] = df["enrollment_year"].fillna(mode_year).astype(int)

    # Handle missing student_name / class_name defensively
    missing_name = df["student_name"].isna()
    if missing_name.any():
        stats["missing_imputed"] += int(missing_name.sum())
        df.loc[missing_name, "student_name"] = "Unknown Student"

    df = df.sort_values("student_id").reset_index(drop=True)
    stats["clean_rows"] = len(df)
    return df, stats


def clean_marks(
    marks_raw: pd.DataFrame,
    valid_student_ids: set[str],
    log_rows: list[dict[str, Any]],
) -> tuple[pd.DataFrame, dict[str, int]]:
    """Clean marks table: validate referential integrity, duplicates, nulls, and bounds."""
    df = marks_raw.copy()
    stats = {
        "raw_rows": len(df),
        "duplicates_removed": 0,
        "orphans_quarantined": 0,
        "missing_imputed": 0,
        "invalid_values_repaired": 0,
    }

    df["student_id"] = df["student_id"].astype("string").str.strip()
    df["subject_name"] = df["subject_name"].astype("string").str.strip()

    # 1. Referential integrity check against valid students
    orphan_mask = ~df["student_id"].isin(valid_student_ids)
    for _, row in df[orphan_mask].iterrows():
        _log_issue(
            log_rows,
            "marks.csv",
            f"{row['student_id']}|{row['subject_name']}",
            "Referential Integrity Violation (Orphan student_id)",
            "Critical",
            row.to_dict(),
            "Quarantined from marks_clean.csv and preserved in invalid_records_log.csv",
        )
    stats["orphans_quarantined"] = int(orphan_mask.sum())
    df = df[~orphan_mask].copy()

    # 2. Duplicate (student_id, subject_name) check
    dup_mask = df.duplicated(subset=["student_id", "subject_name"], keep="first")
    for _, row in df[dup_mask].iterrows():
        _log_issue(
            log_rows,
            "marks.csv",
            f"{row['student_id']}|{row['subject_name']}",
            "Duplicate Record",
            "Warning",
            row.to_dict(),
            "Removed duplicate (student_id, subject_name) keeping first record",
        )
    stats["duplicates_removed"] = int(dup_mask.sum())
    df = df[~dup_mask].copy()

    # Track data quality flags on surviving rows
    df["data_quality_flag"] = "Clean"

    # 3. Validate maximum_marks
    df["maximum_marks"] = pd.to_numeric(df["maximum_marks"], errors="coerce")
    bad_max_mask = df["maximum_marks"].isna() | (df["maximum_marks"] <= 0)
    for idx, row in df[bad_max_mask].iterrows():
        _log_issue(
            log_rows,
            "marks.csv",
            f"{row['student_id']}|{row['subject_name']}",
            "Invalid maximum_marks",
            "Error",
            row["maximum_marks"],
            f"Replaced invalid maximum_marks with standard {MAX_MARKS_PER_SUBJECT}",
        )
        df.loc[idx, "data_quality_flag"] = "Repaired (Invalid Max Marks)"
    stats["invalid_values_repaired"] += int(bad_max_mask.sum())
    df.loc[bad_max_mask, "maximum_marks"] = MAX_MARKS_PER_SUBJECT
    df["maximum_marks"] = df["maximum_marks"].astype(int)

    # 4. Handle missing exam_status
    df["exam_status"] = df["exam_status"].astype("string").str.strip()
    df.loc[df["exam_status"] == "", "exam_status"] = pd.NA
    missing_status = df["exam_status"].isna()
    for idx, row in df[missing_status].iterrows():
        inferred = "Absent" if pd.notna(row["marks_obtained"]) and float(row["marks_obtained"]) == 0 else "Present"
        _log_issue(
            log_rows,
            "marks.csv",
            f"{row['student_id']}|{row['subject_name']}",
            "Missing Value (exam_status)",
            "Minor",
            "NULL",
            f"Inferred exam_status as '{inferred}'",
        )
        df.loc[idx, "exam_status"] = inferred
        if df.loc[idx, "data_quality_flag"] == "Clean":
            df.loc[idx, "data_quality_flag"] = "Imputed (Exam Status)"
    stats["missing_imputed"] += int(missing_status.sum())

    # 5. Validate and impute marks_obtained
    df["marks_obtained"] = pd.to_numeric(df["marks_obtained"], errors="coerce")
    valid_subject_medians = (
        df[
            df["marks_obtained"].notna()
            & (df["marks_obtained"] >= 0)
            & (df["marks_obtained"] <= df["maximum_marks"])
        ]
        .groupby("subject_name")["marks_obtained"]
        .median()
        .to_dict()
    )

    missing_marks = df["marks_obtained"].isna()
    for idx, row in df[missing_marks].iterrows():
        if row["exam_status"] == "Absent":
            imputed_val = 0.0
            action = "Set marks_obtained to 0 for Absent student"
        else:
            imputed_val = round(float(valid_subject_medians.get(row["subject_name"], 50.0)), 0)
            action = f"Imputed missing marks with subject median ({int(imputed_val)})"
        _log_issue(
            log_rows,
            "marks.csv",
            f"{row['student_id']}|{row['subject_name']}",
            "Missing Value (marks_obtained)",
            "Warning",
            "NULL",
            action,
        )
        df.loc[idx, "marks_obtained"] = imputed_val
        df.loc[idx, "data_quality_flag"] = "Imputed (Missing Marks)"
    stats["missing_imputed"] += int(missing_marks.sum())

    out_of_range = (df["marks_obtained"] < 0) | (df["marks_obtained"] > df["maximum_marks"])
    for idx, row in df[out_of_range].iterrows():
        subj_med = round(float(valid_subject_medians.get(row["subject_name"], 50.0)), 0)
        _log_issue(
            log_rows,
            "marks.csv",
            f"{row['student_id']}|{row['subject_name']}",
            "Out-of-Range Marks",
            "Error",
            row["marks_obtained"],
            f"Replaced out-of-range marks with subject median ({int(subj_med)})",
        )
        df.loc[idx, "marks_obtained"] = subj_med
        df.loc[idx, "data_quality_flag"] = "Repaired (Out-of-Range Marks)"
    stats["invalid_values_repaired"] += int(out_of_range.sum())

    df["marks_obtained"] = df["marks_obtained"].round(0).astype(int)
    df["subject_percentage"] = (df["marks_obtained"] / df["maximum_marks"] * 100.0).round(2)
    df["subject_pass_status"] = np.where(
        (df["exam_status"] == "Present") & (df["subject_percentage"] >= PASS_SUBJECT_MIN_PCT),
        "Pass",
        "Fail",
    )

    df = df.sort_values(["student_id", "subject_name"]).reset_index(drop=True)
    stats["clean_rows"] = len(df)
    return df, stats


def clean_attendance(
    attendance_raw: pd.DataFrame,
    valid_student_ids: set[str],
    students_df: pd.DataFrame,
    log_rows: list[dict[str, Any]],
) -> tuple[pd.DataFrame, dict[str, int]]:
    """Clean attendance table: deduplicate, recover missing days, repair invalid counts."""
    df = attendance_raw.copy()
    stats = {
        "raw_rows": len(df),
        "duplicates_removed": 0,
        "orphans_quarantined": 0,
        "missing_imputed": 0,
        "invalid_values_repaired": 0,
    }

    df["student_id"] = df["student_id"].astype("string").str.strip()

    orphan_mask = ~df["student_id"].isin(valid_student_ids)
    for _, row in df[orphan_mask].iterrows():
        _log_issue(
            log_rows,
            "attendance.csv",
            row["student_id"],
            "Referential Integrity Violation (Orphan student_id)",
            "Critical",
            row.to_dict(),
            "Quarantined from attendance_clean.csv",
        )
    stats["orphans_quarantined"] = int(orphan_mask.sum())
    df = df[~orphan_mask].copy()

    dup_mask = df.duplicated(subset=["student_id"], keep="first")
    for _, row in df[dup_mask].iterrows():
        _log_issue(
            log_rows,
            "attendance.csv",
            row["student_id"],
            "Duplicate Record",
            "Warning",
            row.to_dict(),
            "Removed duplicate student_id keeping first occurrence",
        )
    stats["duplicates_removed"] = int(dup_mask.sum())
    df = df[~dup_mask].copy()

    df["data_quality_flag"] = "Clean"
    for col in ["total_working_days", "present_days", "absent_days"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Compute valid median attendance rate for fallback repairs
    valid_rows = df[
        (df["total_working_days"] > 0)
        & (df["present_days"] >= 0)
        & (df["absent_days"] >= 0)
        & (df["present_days"] <= df["total_working_days"])
        & (df["present_days"] + df["absent_days"] == df["total_working_days"])
    ]
    median_att_rate = float((valid_rows["present_days"] / valid_rows["total_working_days"]).median())

    for idx, row in df.iterrows():
        total_d = row["total_working_days"]
        pres_d = row["present_days"]
        abs_d = row["absent_days"]

        # Missing present_days recoverable from total - absent
        if pd.isna(pres_d) and pd.notna(abs_d) and pd.notna(total_d) and 0 <= abs_d <= total_d:
            repaired_pres = int(total_d - abs_d)
            _log_issue(
                log_rows,
                "attendance.csv",
                row["student_id"],
                "Missing Value (present_days)",
                "Minor",
                "NULL",
                f"Recovered present_days = total_working_days - absent_days ({repaired_pres})",
            )
            df.loc[idx, "present_days"] = repaired_pres
            df.loc[idx, "data_quality_flag"] = "Recovered (Missing Present Days)"
            stats["missing_imputed"] += 1
            continue

        # Missing absent_days recoverable from total - present
        if pd.isna(abs_d) and pd.notna(pres_d) and pd.notna(total_d) and 0 <= pres_d <= total_d:
            repaired_abs = int(total_d - pres_d)
            _log_issue(
                log_rows,
                "attendance.csv",
                row["student_id"],
                "Missing Value (absent_days)",
                "Minor",
                "NULL",
                f"Recovered absent_days = total_working_days - present_days ({repaired_abs})",
            )
            df.loc[idx, "absent_days"] = repaired_abs
            df.loc[idx, "data_quality_flag"] = "Recovered (Missing Absent Days)"
            stats["missing_imputed"] += 1
            continue

        # Invalid ranges or sum mismatch
        invalid_cond = (
            pd.isna(total_d)
            or total_d <= 0
            or pd.isna(pres_d)
            or pd.isna(abs_d)
            or pres_d < 0
            or abs_d < 0
            or pres_d > total_d
            or (pres_d + abs_d != total_d)
        )
        if invalid_cond:
            orig = f"total={total_d}, present={pres_d}, absent={abs_d}"
            # If present_days is valid (0..total_d), recompute absent_days; otherwise impute via median
            if pd.notna(total_d) and total_d > 0 and pd.notna(pres_d) and 0 <= pres_d <= total_d:
                new_pres = int(pres_d)
                new_abs = int(total_d - new_pres)
                action = f"Recomputed absent_days={new_abs} so present + absent == {int(total_d)}"
            else:
                safe_total = int(total_d) if pd.notna(total_d) and total_d > 0 else 180
                new_pres = int(round(safe_total * median_att_rate))
                new_abs = safe_total - new_pres
                df.loc[idx, "total_working_days"] = safe_total
                action = f"Repaired invalid counts using median attendance rate ({new_pres}/{safe_total})"

            _log_issue(
                log_rows,
                "attendance.csv",
                row["student_id"],
                "Invalid Attendance Consistency/Bounds",
                "Error",
                orig,
                action,
            )
            df.loc[idx, "present_days"] = new_pres
            df.loc[idx, "absent_days"] = new_abs
            df.loc[idx, "data_quality_flag"] = "Repaired (Invalid Attendance)"
            stats["invalid_values_repaired"] += 1

    for col in ["total_working_days", "present_days", "absent_days"]:
        df[col] = df[col].astype(int)

    df["attendance_percentage"] = (df["present_days"] / df["total_working_days"] * 100.0).round(2)
    df["is_low_attendance"] = df["attendance_percentage"] < LOW_ATTENDANCE_THRESHOLD
    df["attendance_status"] = df["attendance_percentage"].apply(classify_attendance)

    df = df.sort_values("student_id").reset_index(drop=True)
    stats["clean_rows"] = len(df)
    return df, stats


def build_student_performance_summary(
    students_clean: pd.DataFrame,
    marks_clean: pd.DataFrame,
    attendance_clean: pd.DataFrame,
) -> pd.DataFrame:
    """Aggregate student-level metrics, grades, pass/fail, toppers, and ranks."""
    marks_agg = (
        marks_clean.groupby("student_id", as_index=False)
        .agg(
            subjects_enrolled=("subject_name", "count"),
            total_marks_obtained=("marks_obtained", "sum"),
            total_maximum_marks=("maximum_marks", "sum"),
            failed_subjects=("subject_pass_status", lambda s: int((s == "Fail").sum())),
            absent_exams=("exam_status", lambda s: int((s == "Absent").sum())),
        )
    )
    marks_agg["overall_percentage"] = (
        marks_agg["total_marks_obtained"] / marks_agg["total_maximum_marks"] * 100.0
    ).round(2)

    perf = (
        students_clean.merge(marks_agg, on="student_id", how="inner")
        .merge(
            attendance_clean[
                [
                    "student_id",
                    "total_working_days",
                    "present_days",
                    "absent_days",
                    "attendance_percentage",
                    "is_low_attendance",
                    "attendance_status",
                ]
            ],
            on="student_id",
            how="inner",
        )
    )

    perf["pass_fail_status"] = np.where(
        (perf["overall_percentage"] >= PASS_OVERALL_MIN_PCT) & (perf["failed_subjects"] == 0),
        "Pass",
        "Fail",
    )
    perf["grade"] = [
        assign_grade(pct, status)
        for pct, status in zip(perf["overall_percentage"], perf["pass_fail_status"])
    ]
    perf["is_topper"] = (perf["overall_percentage"] >= TOPPER_MIN_PCT) & (
        perf["pass_fail_status"] == "Pass"
    )

    # Sort deterministically for ranking
    perf = perf.sort_values(
        by=["overall_percentage", "total_marks_obtained", "attendance_percentage", "student_id"],
        ascending=[False, False, False, True],
    ).reset_index(drop=True)

    # Standard competition rank (Oracle RANK) and dense rank (Oracle DENSE_RANK)
    perf["student_rank"] = (
        perf["overall_percentage"].rank(method="min", ascending=False).astype(int)
    )
    perf["dense_rank"] = (
        perf["overall_percentage"].rank(method="dense", ascending=False).astype(int)
    )
    perf["class_rank"] = (
        perf.groupby("class_name")["overall_percentage"]
        .rank(method="min", ascending=False)
        .astype(int)
    )
    perf["is_top_10"] = perf["student_rank"] <= 10

    return perf


def main() -> dict[str, Any]:
    """Execute full cleaning and validation pipeline and write processed datasets."""
    DATA_PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    students_raw = pd.read_csv(DATA_RAW_DIR / "students.csv")
    marks_raw = pd.read_csv(DATA_RAW_DIR / "marks.csv")
    attendance_raw = pd.read_csv(DATA_RAW_DIR / "attendance.csv")

    log_rows: list[dict[str, Any]] = []

    students_clean, s_stats = clean_students(students_raw, log_rows)
    valid_ids = set(students_clean["student_id"].tolist())

    marks_clean, m_stats = clean_marks(marks_raw, valid_ids, log_rows)
    attendance_clean, a_stats = clean_attendance(attendance_raw, valid_ids, students_clean, log_rows)

    performance_df = build_student_performance_summary(
        students_clean, marks_clean, attendance_clean
    )

    # Persist cleaned outputs
    students_clean.to_csv(DATA_PROCESSED_DIR / "students_clean.csv", index=False)
    marks_clean.to_csv(DATA_PROCESSED_DIR / "marks_clean.csv", index=False)
    attendance_clean.to_csv(DATA_PROCESSED_DIR / "attendance_clean.csv", index=False)
    performance_df.to_csv(DATA_PROCESSED_DIR / "student_performance_summary.csv", index=False)

    log_df = pd.DataFrame(log_rows)
    log_df.to_csv(DATA_PROCESSED_DIR / "invalid_records_log.csv", index=False)

    validation_summary = {
        "students": s_stats,
        "marks": m_stats,
        "attendance": a_stats,
        "total_issues_logged": len(log_df),
        "performance_summary_rows": len(performance_df),
        "pass_count": int((performance_df["pass_fail_status"] == "Pass").sum()),
        "fail_count": int((performance_df["pass_fail_status"] == "Fail").sum()),
        "toppers_count": int(performance_df["is_topper"].sum()),
        "low_attendance_count": int(performance_df["is_low_attendance"].sum()),
    }

    summary_rows = [
        {"table": "students.csv", **s_stats},
        {"table": "marks.csv", **m_stats},
        {"table": "attendance.csv", **a_stats},
    ]
    pd.DataFrame(summary_rows).fillna(0).to_csv(
        DATA_PROCESSED_DIR / "data_validation_summary.csv", index=False
    )
    with open(DATA_PROCESSED_DIR / "data_validation_summary.json", "w", encoding="utf-8") as f:
        json.dump(validation_summary, f, indent=2)

    print(
        f"Data cleaning complete. Clean students={len(students_clean)}, "
        f"marks={len(marks_clean)}, attendance={len(attendance_clean)}, "
        f"issues logged={len(log_df)}"
    )
    return validation_summary


if __name__ == "__main__":
    main()
