"""Render crisp PNG architecture, ER, and pipeline diagrams into diagrams/."""

from __future__ import annotations

from config import DIAGRAMS_DIR, PALETTE

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch


def _draw_box(
    ax: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    body: str,
    header_color: str,
) -> None:
    """Draw a rounded card with colored header strip and body text."""
    outer = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.015,rounding_size=0.02",
        facecolor="white",
        edgecolor=header_color,
        linewidth=1.8,
    )
    ax.add_patch(outer)
    hdr_h = min(0.085, h * 0.28)
    hdr = FancyBboxPatch(
        (x, y + h - hdr_h),
        w,
        hdr_h,
        boxstyle="round,pad=0.015,rounding_size=0.02",
        facecolor=header_color,
        edgecolor=header_color,
        linewidth=1.0,
    )
    ax.add_patch(hdr)
    ax.text(
        x + w / 2,
        y + h - hdr_h / 2,
        title,
        ha="center",
        va="center",
        color="white",
        fontsize=10,
        fontweight="bold",
    )
    ax.text(
        x + 0.02,
        y + (h - hdr_h) / 2,
        body,
        ha="left",
        va="center",
        color="#1E293B",
        fontsize=8.2,
        linespacing=1.35,
    )


def _arrow(ax: plt.Axes, x1: float, y1: float, x2: float, y2: float, label: str = "") -> None:
    """Draw directional connector arrow with optional midpoint label."""
    arr = FancyArrowPatch(
        (x1, y1),
        (x2, y2),
        arrowstyle="-|>,head_length=7,head_width=4.5",
        color="#475569",
        linewidth=1.8,
    )
    ax.add_patch(arr)
    if label:
        ax.text(
            (x1 + x2) / 2,
            (y1 + y2) / 2 + 0.022,
            label,
            ha="center",
            va="center",
            fontsize=8,
            color="#334155",
            bbox={"boxstyle": "round,pad=0.15", "facecolor": "#F8FAFC", "edgecolor": "none"},
        )


def render_er_diagram() -> None:
    """Render relational Entity-Relationship diagram PNG."""
    fig, ax = plt.subplots(figsize=(14, 8.5), facecolor="#F8FAFC")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(
        0.5,
        0.95,
        "Entity-Relationship Diagram (Oracle Relational Schema)",
        ha="center",
        va="center",
        fontsize=15,
        fontweight="bold",
        color=PALETTE["primary"],
    )

    _draw_box(
        ax,
        0.05,
        0.48,
        0.26,
        0.34,
        "STUDENTS (PK: student_id)",
        "PK  student_id : VARCHAR2(15)\n    student_name : VARCHAR2(100)\n    gender : VARCHAR2(20)\n    class_name : VARCHAR2(30)\n    enrollment_year : NUMBER(4)\n    created_at : TIMESTAMP",
        PALETTE["primary"],
    )
    _draw_box(
        ax,
        0.40,
        0.60,
        0.26,
        0.28,
        "MARKS (PK: mark_id)",
        "PK  mark_id : NUMBER (IDENTITY)\nFK  student_id : VARCHAR2(15)\n    subject_name : VARCHAR2(80)\n    marks_obtained : NUMBER(5,2)\n    maximum_marks : NUMBER(5,2)\n    exam_status : VARCHAR2(15)",
        PALETTE["secondary"],
    )
    _draw_box(
        ax,
        0.40,
        0.20,
        0.26,
        0.28,
        "ATTENDANCE (PK: attendance_id)",
        "PK  attendance_id : NUMBER (IDENTITY)\nFK  student_id : VARCHAR2(15) [UQ]\n    total_working_days : NUMBER(4)\n    present_days : NUMBER(4)\n    absent_days : NUMBER(4)\n    data_quality_flag : VARCHAR2(60)",
        PALETTE["success"],
    )
    _draw_box(
        ax,
        0.72,
        0.38,
        0.25,
        0.44,
        "STUDENT_PERFORMANCE",
        "PK,FK student_id : VARCHAR2(15)\n    overall_percentage : NUMBER\n    attendance_percentage : NUMBER\n    failed_subjects : NUMBER\n    grade : VARCHAR2(5)\n    pass_fail_status : VARCHAR2(10)\n    student_rank / dense_rank\n    is_topper / is_low_attendance",
        PALETTE["accent"],
    )
    _draw_box(
        ax,
        0.05,
        0.08,
        0.26,
        0.26,
        "DATA_QUALITY_LOG",
        "PK  log_id : NUMBER (IDENTITY)\n    dataset_name : VARCHAR2(40)\n    record_key : VARCHAR2(120)\n    issue_type / severity\n    original_value / action_taken",
        PALETTE["danger"],
    )

    _arrow(ax, 0.31, 0.72, 0.40, 0.74, "1 : N")
    _arrow(ax, 0.31, 0.56, 0.40, 0.36, "1 : 1")
    _arrow(ax, 0.66, 0.72, 0.72, 0.66, "Aggregates")
    _arrow(ax, 0.66, 0.36, 0.72, 0.50, "Joins")

    fig.savefig(DIAGRAMS_DIR / "er_diagram.png", dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)


def render_system_architecture() -> None:
    """Render end-to-end system architecture diagram PNG."""
    fig, ax = plt.subplots(figsize=(14, 7), facecolor="#F8FAFC")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(
        0.5,
        0.93,
        "System Architecture — End-to-End Analytics Pipeline",
        ha="center",
        va="center",
        fontsize=15,
        fontweight="bold",
        color=PALETTE["primary"],
    )

    _draw_box(
        ax,
        0.03,
        0.48,
        0.19,
        0.30,
        "1. Data Ingestion",
        "Raw CSV Sources:\n• students.csv\n• marks.csv\n• attendance.csv\n(With realistic anomalies)",
        PALETTE["neutral"],
    )
    _draw_box(
        ax,
        0.27,
        0.48,
        0.21,
        0.30,
        "2. Python ETL & QA",
        "Pandas & NumPy:\n• Deduplication\n• Imputation & bounds\n• Anomaly audit log\n• Grades & rankings",
        PALETTE["primary"],
    )
    _draw_box(
        ax,
        0.53,
        0.60,
        0.21,
        0.25,
        "3A. Oracle SQL/PLSQL",
        "• Normalized Tables\n• Analytical Queries\n• Power BI Views\n• PL/SQL Refresh Proc",
        PALETTE["danger"],
    )
    _draw_box(
        ax,
        0.53,
        0.22,
        0.21,
        0.25,
        "3B. Python Analytics",
        "Matplotlib/Seaborn:\n• 8 Analytical Charts\n• Jupyter Notebook\n• Automated Unit Tests",
        PALETTE["success"],
    )
    _draw_box(
        ax,
        0.78,
        0.40,
        0.19,
        0.35,
        "4. Power BI & Reports",
        "• Star Schema + DAX\n• 4 Interactive Pages\n• Slicers & Tooltips\n• Faculty Reports",
        PALETTE["accent"],
    )

    _arrow(ax, 0.22, 0.63, 0.27, 0.63, "CSV")
    _arrow(ax, 0.48, 0.67, 0.53, 0.72, "SQL")
    _arrow(ax, 0.48, 0.56, 0.53, 0.35, "Clean CSV")
    _arrow(ax, 0.74, 0.72, 0.78, 0.62, "Views")
    _arrow(ax, 0.74, 0.35, 0.78, 0.50, "Insights")

    fig.savefig(DIAGRAMS_DIR / "system_architecture.png", dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)


def render_pipeline_flow() -> None:
    """Render vertical/horizontal data pipeline flow diagram PNG."""
    fig, ax = plt.subplots(figsize=(13.5, 6.2), facecolor="#F8FAFC")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(
        0.5,
        0.92,
        "Automated Execution & Data Validation Workflow",
        ha="center",
        va="center",
        fontsize=15,
        fontweight="bold",
        color=PALETTE["primary"],
    )

    stages = [
        ("Stage 1", "Generate Raw\nCSV Datasets", PALETTE["neutral"]),
        ("Stage 2", "Clean & Log\n25 Anomalies", PALETTE["danger"]),
        ("Stage 3", "Compute Grades,\nRanks & Flags", PALETTE["primary"]),
        ("Stage 4", "Generate SQL\nInserts & Charts", PALETTE["secondary"]),
        ("Stage 5", "Run Unit Tests &\nVerify Outputs", PALETTE["success"]),
    ]

    w = 0.155
    gap = 0.04
    start_x = 0.03
    for i, (title, desc, col) in enumerate(stages):
        x = start_x + i * (w + gap)
        _draw_box(ax, x, 0.36, w, 0.38, title, desc, col)
        if i < len(stages) - 1:
            _arrow(ax, x + w, 0.55, x + w + gap, 0.55)

    ax.text(
        0.5,
        0.16,
        "Single-Command Runner: run_project.bat -> Executes Stages 1–5 end-to-end with zero manual intervention",
        ha="center",
        va="center",
        fontsize=10.5,
        fontweight="bold",
        color="#334155",
        bbox={"boxstyle": "round,pad=0.45", "facecolor": "white", "edgecolor": PALETTE["primary"], "linewidth": 1.5},
    )

    fig.savefig(DIAGRAMS_DIR / "data_pipeline_flow.png", dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)


def main() -> None:
    """Generate all diagram PNGs."""
    DIAGRAMS_DIR.mkdir(parents=True, exist_ok=True)
    render_er_diagram()
    render_system_architecture()
    render_pipeline_flow()
    print(f"Generated PNG diagrams in {DIAGRAMS_DIR}")


if __name__ == "__main__":
    main()
