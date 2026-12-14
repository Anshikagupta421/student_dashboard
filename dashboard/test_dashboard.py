"""Automated tests for the Streamlit dashboard using streamlit.testing.v1.AppTest."""

from __future__ import annotations

import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest

APP_PATH = Path(__file__).resolve().parent / "app.py"


class TestStreamlitDashboard(unittest.TestCase):
    """Verify all 4 pages, search, and filters render with zero exceptions."""

    def test_01_executive_overview_renders(self) -> None:
        at = AppTest.from_file(str(APP_PATH), default_timeout=15)
        at.run()
        self.assertFalse(at.exception, f"Unexpected exception: {at.exception}")
        self.assertIn("Executive Overview", [s.value for s in at.subheader])

    def test_02_academic_performance_page(self) -> None:
        at = AppTest.from_file(str(APP_PATH), default_timeout=15)
        at.run()
        at.sidebar.radio[0].set_value("Academic Performance").run()
        self.assertFalse(at.exception, f"Unexpected exception: {at.exception}")
        self.assertIn("Academic Performance Analysis", [s.value for s in at.subheader])

    def test_03_attendance_analysis_page(self) -> None:
        at = AppTest.from_file(str(APP_PATH), default_timeout=15)
        at.run()
        at.sidebar.radio[0].set_value("Attendance Analysis").run()
        self.assertFalse(at.exception, f"Unexpected exception: {at.exception}")
        self.assertIn("Attendance Analysis & Risk Correlation", [s.value for s in at.subheader])

    def test_04_student_details_and_search(self) -> None:
        at = AppTest.from_file(str(APP_PATH), default_timeout=15)
        at.run()
        at.sidebar.radio[0].set_value("Student Details").run()
        at.sidebar.text_input[0].input("STU1045").run()
        self.assertFalse(at.exception, f"Unexpected exception: {at.exception}")
        self.assertIn("Student Details & Individual Performance Inspector", [s.value for s in at.subheader])

    def test_05_class_and_subject_filters(self) -> None:
        at = AppTest.from_file(str(APP_PATH), default_timeout=15)
        at.run()
        at.sidebar.multiselect[0].select("CSE-AIML-A").run()
        at.sidebar.multiselect[1].select("Machine Learning").run()
        self.assertFalse(at.exception, f"Unexpected exception: {at.exception}")

    def test_06_empty_search_shows_warning_gracefully(self) -> None:
        at = AppTest.from_file(str(APP_PATH), default_timeout=15)
        at.run()
        at.sidebar.text_input[0].input("NON_EXISTENT_STUDENT_XYZ").run()
        self.assertFalse(at.exception, f"Unexpected exception: {at.exception}")
        self.assertEqual(len(at.warning), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
