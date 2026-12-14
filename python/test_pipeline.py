"""Phase 10: Automated test suite verifying ETL, business logic, SQL sync, and outputs."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

import pandas as pd

from config import (
    CHARTS_DIR,
    DATA_PROCESSED_DIR,
    DATA_RAW_DIR,
    DIAGRAMS_DIR,
    LOW_ATTENDANCE_THRESHOLD,
    NUM_STUDENTS,
    PASS_OVERALL_MIN_PCT,
    REPORTS_DIR,
    SCREENSHOTS_DIR,
    SQL_DIR,
    SUBJECTS,
)
from data_cleaning import assign_grade


class TestStudentAnalyticsPipeline(unittest.TestCase):
    """End-to-end verification tests for datasets, cleaning, metrics, and outputs."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.students_raw = pd.read_csv(DATA_RAW_DIR / "students.csv")
        cls.marks_raw = pd.read_csv(DATA_RAW_DIR / "marks.csv")
        cls.attendance_raw = pd.read_csv(DATA_RAW_DIR / "attendance.csv")

        cls.students_clean = pd.read_csv(DATA_PROCESSED_DIR / "students_clean.csv")
        cls.marks_clean = pd.read_csv(DATA_PROCESSED_DIR / "marks_clean.csv")
        cls.attendance_clean = pd.read_csv(DATA_PROCESSED_DIR / "attendance_clean.csv")
        cls.perf = pd.read_csv(DATA_PROCESSED_DIR / "student_performance_summary.csv")
        cls.audit_log = pd.read_csv(DATA_PROCESSED_DIR / "invalid_records_log.csv")

    def test_01_student_and_row_counts(self) -> None:
        """Verify >=100 students and exact clean relational row counts."""
        self.assertGreaterEqual(len(self.students_clean), 100)
        self.assertEqual(len(self.students_clean), NUM_STUDENTS)
        self.assertEqual(len(self.attendance_clean), NUM_STUDENTS)
        self.assertEqual(len(self.perf), NUM_STUDENTS)
        self.assertEqual(len(self.marks_clean), NUM_STUDENTS * len(SUBJECTS))

    def test_02_raw_anomalies_detected_and_logged(self) -> None:
        """Ensure raw datasets had anomalies and all were logged without silent drops."""
        self.assertGreater(len(self.students_raw), len(self.students_clean))
        self.assertGreater(len(self.marks_raw), len(self.marks_clean))
        self.assertGreater(len(self.attendance_raw), len(self.attendance_clean))
        self.assertGreaterEqual(len(self.audit_log), 20)
        issue_types = set(self.audit_log["issue_type"].tolist())
        self.assertIn("Duplicate Record", issue_types)
        self.assertIn("Out-of-Range Marks", issue_types)
        self.assertIn("Referential Integrity Violation (Orphan student_id)", issue_types)

    def test_03_no_duplicates_or_nulls_in_clean_data(self) -> None:
        """Confirm zero residual duplicates and zero null values in processed CSVs."""
        self.assertEqual(self.students_clean["student_id"].duplicated().sum(), 0)
        self.assertEqual(self.attendance_clean["student_id"].duplicated().sum(), 0)
        self.assertEqual(
            self.marks_clean.duplicated(subset=["student_id", "subject_name"]).sum(), 0
        )

        self.assertEqual(int(self.students_clean.isna().sum().sum()), 0)
        self.assertEqual(int(self.marks_clean.isna().sum().sum()), 0)
        self.assertEqual(int(self.attendance_clean.isna().sum().sum()), 0)
        self.assertEqual(int(self.perf.isna().sum().sum()), 0)

    def test_04_referential_integrity(self) -> None:
        """Verify all IDs in marks, attendance, and summary exist in students_clean."""
        valid_ids = set(self.students_clean["student_id"])
        self.assertTrue(set(self.marks_clean["student_id"]).issubset(valid_ids))
        self.assertEqual(set(self.attendance_clean["student_id"]), valid_ids)
        self.assertEqual(set(self.perf["student_id"]), valid_ids)

    def test_05_marks_validation(self) -> None:
        """Verify all cleaned marks satisfy 0 <= marks_obtained <= maximum_marks > 0."""
        self.assertTrue((self.marks_clean["maximum_marks"] > 0).all())
        self.assertTrue((self.marks_clean["marks_obtained"] >= 0).all())
        self.assertTrue(
            (self.marks_clean["marks_obtained"] <= self.marks_clean["maximum_marks"]).all()
        )

    def test_06_attendance_calculations(self) -> None:
        """Verify attendance arithmetic, percentage rounding, and <75% risk flag."""
        sum_match = (
            self.attendance_clean["present_days"] + self.attendance_clean["absent_days"]
            == self.attendance_clean["total_working_days"]
        )
        self.assertTrue(sum_match.all())
        expected_pct = (
            self.attendance_clean["present_days"]
            / self.attendance_clean["total_working_days"]
            * 100.0
        ).round(2)
        self.assertTrue((self.attendance_clean["attendance_percentage"] == expected_pct).all())
        self.assertTrue(
            (
                self.attendance_clean["is_low_attendance"]
                == (self.attendance_clean["attendance_percentage"] < LOW_ATTENDANCE_THRESHOLD)
            ).all()
        )

    def test_07_grades_and_pass_fail_calculations(self) -> None:
        """Verify Pass/Fail criteria and letter grade assignment for all 120 students."""
        for _, row in self.perf.iterrows():
            expected_pf = (
                "Pass"
                if (row["overall_percentage"] >= PASS_OVERALL_MIN_PCT and row["failed_subjects"] == 0)
                else "Fail"
            )
            self.assertEqual(row["pass_fail_status"], expected_pf)
            self.assertEqual(row["grade"], assign_grade(row["overall_percentage"], expected_pf))

    def test_08_student_rankings(self) -> None:
        """Verify Rank #1 has maximum percentage and ranks are monotonic."""
        self.assertEqual(int(self.perf.iloc[0]["student_rank"]), 1)
        self.assertEqual(
            float(self.perf.iloc[0]["overall_percentage"]),
            float(self.perf["overall_percentage"].max()),
        )
        self.assertTrue(self.perf["student_rank"].is_monotonic_increasing)
        self.assertTrue(self.perf["dense_rank"].is_monotonic_increasing)

    def test_09_output_artifacts_exist(self) -> None:
        """Verify charts, executive preview, diagrams, reports, and SQL scripts exist."""
        expected_charts = [
            "01_top_10_students.png",
            "02_subject_wise_average_marks.png",
            "03_grade_distribution.png",
            "04_pass_vs_fail_percentage.png",
            "05_attendance_distribution.png",
            "06_attendance_vs_performance.png",
            "07_class_wise_performance.png",
            "08_low_attendance_students.png",
        ]
        for fname in expected_charts:
            self.assertTrue((CHARTS_DIR / fname).exists(), f"Missing chart: {fname}")
            self.assertTrue((SCREENSHOTS_DIR / fname).exists(), f"Missing screenshot: {fname}")

        self.assertTrue((SCREENSHOTS_DIR / "dashboard_executive_preview.png").exists())
        self.assertTrue((REPORTS_DIR / "summary_metrics.json").exists())
        self.assertTrue((REPORTS_DIR / "business_insights_report.md").exists())
        self.assertTrue((DIAGRAMS_DIR / "er_diagram.png").exists())
        self.assertTrue((DIAGRAMS_DIR / "system_architecture.png").exists())
        self.assertTrue((DIAGRAMS_DIR / "data_pipeline_flow.png").exists())

        with open(REPORTS_DIR / "summary_metrics.json", encoding="utf-8") as f:
            metrics = json.load(f)
        self.assertEqual(metrics["total_students"], NUM_STUDENTS)

    def test_10_sql_scripts_consistency(self) -> None:
        """Verify all 5 Oracle SQL files exist and 02_insert_data.sql matches row counts."""
        for sql_file in [
            "01_create_tables.sql",
            "02_insert_data.sql",
            "03_analysis_queries.sql",
            "04_views.sql",
            "05_plsql_procedure.sql",
        ]:
            path = SQL_DIR / sql_file
            self.assertTrue(path.exists(), f"Missing SQL file: {sql_file}")
            self.assertGreater(path.stat().st_size, 100)

        insert_text = (SQL_DIR / "02_insert_data.sql").read_text(encoding="utf-8")
        self.assertEqual(insert_text.count("INSERT INTO STUDENTS "), NUM_STUDENTS)
        self.assertEqual(insert_text.count("INSERT INTO MARKS "), NUM_STUDENTS * len(SUBJECTS))
        self.assertEqual(insert_text.count("INSERT INTO ATTENDANCE "), NUM_STUDENTS)
        self.assertEqual(insert_text.count("INSERT INTO DATA_QUALITY_LOG "), len(self.audit_log))


if __name__ == "__main__":
    unittest.main(verbosity=2)
