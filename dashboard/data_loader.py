"""Data loading and filtering helpers for the Streamlit Student Performance Dashboard."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

DASHBOARD_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = DASHBOARD_DIR.parent
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

GRADE_ORDER = ["O", "A+", "A", "B+", "B", "C", "F"]
PALETTE = {
    "primary": "#1E3A5F",
    "secondary": "#2E86AB",
    "success": "#2A9D8F",
    "accent": "#F18F01",
    "warning": "#E9C46A",
    "danger": "#E76F51",
    "neutral": "#6C757D",
}


@st.cache_data(show_spinner=False)
def load_datasets() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Load processed CSV datasets from data/processed/."""
    perf = pd.read_csv(PROCESSED_DIR / "student_performance_summary.csv")
    marks = pd.read_csv(PROCESSED_DIR / "marks_clean.csv")
    attendance = pd.read_csv(PROCESSED_DIR / "attendance_clean.csv")
    audit_log = pd.read_csv(PROCESSED_DIR / "invalid_records_log.csv")

    # Enrich marks with student attributes for cross-filtering
    marks_enriched = marks.merge(
        perf[
            [
                "student_id",
                "student_name",
                "gender",
                "class_name",
                "enrollment_year",
                "grade",
                "pass_fail_status",
                "attendance_percentage",
                "is_low_attendance",
            ]
        ],
        on="student_id",
        how="left",
    )
    return perf, marks_enriched, attendance, audit_log


def apply_filters(
    perf: pd.DataFrame,
    marks: pd.DataFrame,
    selected_classes: list[str],
    selected_subjects: list[str],
    selected_genders: list[str],
    selected_grades: list[str],
    search_query: str,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Filter student summary and subject marks consistently across all pages."""
    p_df = perf.copy()
    m_df = marks.copy()

    if selected_classes:
        p_df = p_df[p_df["class_name"].isin(selected_classes)]
        m_df = m_df[m_df["class_name"].isin(selected_classes)]

    if selected_genders:
        p_df = p_df[p_df["gender"].isin(selected_genders)]
        m_df = m_df[m_df["gender"].isin(selected_genders)]

    if selected_grades:
        p_df = p_df[p_df["grade"].isin(selected_grades)]
        m_df = m_df[m_df["grade"].isin(selected_grades)]

    if selected_subjects:
        m_df = m_df[m_df["subject_name"].isin(selected_subjects)]
        matching_ids = set(m_df["student_id"].unique())
        p_df = p_df[p_df["student_id"].isin(matching_ids)]

    query = search_query.strip().lower()
    if query:
        mask_p = (
            p_df["student_name"].str.lower().str.contains(query, na=False)
            | p_df["student_id"].str.lower().str.contains(query, na=False)
        )
        p_df = p_df[mask_p]
        matching_ids = set(p_df["student_id"].unique())
        m_df = m_df[m_df["student_id"].isin(matching_ids)]

    return p_df.reset_index(drop=True), m_df.reset_index(drop=True)
