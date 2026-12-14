"""Phase 4: Statistical analysis, Seaborn/Matplotlib visualizations, and insight generation."""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from config import (
    CHARTS_DIR,
    DATA_PROCESSED_DIR,
    LOW_ATTENDANCE_THRESHOLD,
    PALETTE,
    REPORTS_DIR,
    SCREENSHOTS_DIR,
)

# Import matplotlib/seaborn after config sets MPLCONFIGDIR
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid", context="notebook")
plt.rcParams["figure.dpi"] = 150
plt.rcParams["savefig.bbox"] = "tight"
plt.rcParams["axes.titleweight"] = "bold"


def load_processed_data() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Load cleaned datasets and performance summary."""
    students = pd.read_csv(DATA_PROCESSED_DIR / "students_clean.csv")
    marks = pd.read_csv(DATA_PROCESSED_DIR / "marks_clean.csv")
    attendance = pd.read_csv(DATA_PROCESSED_DIR / "attendance_clean.csv")
    perf = pd.read_csv(DATA_PROCESSED_DIR / "student_performance_summary.csv")
    return students, marks, attendance, perf


def compute_metrics(
    students: pd.DataFrame,
    marks: pd.DataFrame,
    attendance: pd.DataFrame,
    perf: pd.DataFrame,
) -> dict[str, Any]:
    """Compute comprehensive KPIs and analytical breakdowns."""
    corr_r = float(np.corrcoef(perf["attendance_percentage"], perf["overall_percentage"])[0, 1])

    subject_stats = (
        marks.groupby("subject_name", as_index=False)
        .agg(
            avg_marks=("marks_obtained", "mean"),
            median_marks=("marks_obtained", "median"),
            std_marks=("marks_obtained", "std"),
            min_marks=("marks_obtained", "min"),
            max_marks=("marks_obtained", "max"),
            pass_rate=("subject_pass_status", lambda s: (s == "Pass").mean() * 100.0),
        )
        .sort_values("avg_marks", ascending=False)
    )
    subject_stats["avg_marks"] = subject_stats["avg_marks"].round(2)
    subject_stats["std_marks"] = subject_stats["std_marks"].round(2)
    subject_stats["pass_rate"] = subject_stats["pass_rate"].round(2)

    class_stats = (
        perf.groupby("class_name", as_index=False)
        .agg(
            student_count=("student_id", "count"),
            avg_marks_pct=("overall_percentage", "mean"),
            avg_attendance_pct=("attendance_percentage", "mean"),
            pass_rate=("pass_fail_status", lambda s: (s == "Pass").mean() * 100.0),
            topper_count=("is_topper", "sum"),
            low_att_count=("is_low_attendance", "sum"),
        )
        .sort_values("avg_marks_pct", ascending=False)
    )
    for col in ["avg_marks_pct", "avg_attendance_pct", "pass_rate"]:
        class_stats[col] = class_stats[col].round(2)

    gender_stats = (
        perf.groupby("gender", as_index=False)
        .agg(
            student_count=("student_id", "count"),
            avg_marks_pct=("overall_percentage", "mean"),
            avg_attendance_pct=("attendance_percentage", "mean"),
            pass_rate=("pass_fail_status", lambda s: (s == "Pass").mean() * 100.0),
        )
    )
    for col in ["avg_marks_pct", "avg_attendance_pct", "pass_rate"]:
        gender_stats[col] = gender_stats[col].round(2)

    low_att_pass_rate = float(
        (perf.loc[perf["is_low_attendance"], "pass_fail_status"] == "Pass").mean() * 100.0
    )
    ok_att_pass_rate = float(
        (perf.loc[~perf["is_low_attendance"], "pass_fail_status"] == "Pass").mean() * 100.0
    )
    low_att_avg_marks = float(perf.loc[perf["is_low_attendance"], "overall_percentage"].mean())
    ok_att_avg_marks = float(perf.loc[~perf["is_low_attendance"], "overall_percentage"].mean())

    grade_order = ["O", "A+", "A", "B+", "B", "C", "F"]
    grade_counts = perf["grade"].value_counts().reindex(grade_order, fill_value=0).to_dict()

    metrics = {
        "total_students": int(len(perf)),
        "avg_marks_pct": round(float(perf["overall_percentage"].mean()), 2),
        "median_marks_pct": round(float(perf["overall_percentage"].median()), 2),
        "std_marks_pct": round(float(perf["overall_percentage"].std()), 2),
        "avg_attendance_pct": round(float(perf["attendance_percentage"].mean()), 2),
        "median_attendance_pct": round(float(perf["attendance_percentage"].median()), 2),
        "pass_count": int((perf["pass_fail_status"] == "Pass").sum()),
        "fail_count": int((perf["pass_fail_status"] == "Fail").sum()),
        "pass_percentage": round(float((perf["pass_fail_status"] == "Pass").mean() * 100.0), 2),
        "toppers_count": int(perf["is_topper"].sum()),
        "low_attendance_count": int(perf["is_low_attendance"].sum()),
        "low_attendance_pct_of_students": round(
            float(perf["is_low_attendance"].mean() * 100.0), 2
        ),
        "attendance_marks_correlation": round(corr_r, 4),
        "low_att_pass_rate": round(low_att_pass_rate, 2),
        "adequate_att_pass_rate": round(ok_att_pass_rate, 2),
        "low_att_avg_marks": round(low_att_avg_marks, 2),
        "adequate_att_avg_marks": round(ok_att_avg_marks, 2),
        "grade_distribution": {k: int(v) for k, v in grade_counts.items()},
        "top_10_students": perf.head(10)[
            [
                "student_rank",
                "student_id",
                "student_name",
                "class_name",
                "overall_percentage",
                "attendance_percentage",
                "grade",
            ]
        ].to_dict(orient="records"),
        "subject_stats": subject_stats.to_dict(orient="records"),
        "class_stats": class_stats.to_dict(orient="records"),
        "gender_stats": gender_stats.to_dict(orient="records"),
    }
    return metrics


def plot_top_10_students(perf: pd.DataFrame, out_path: Path) -> None:
    """Plot horizontal bar chart of the Top 10 ranked students."""
    top10 = perf.head(10).iloc[::-1]
    fig, ax = plt.subplots(figsize=(10, 6))
    labels = [f"#{r} {n} ({c})" for r, n, c in zip(top10["student_rank"], top10["student_name"], top10["class_name"])]
    bars = ax.barh(labels, top10["overall_percentage"], color=PALETTE["primary"], edgecolor="white")
    bars[-1].set_color(PALETTE["accent"])

    for bar, (_, row) in zip(bars, top10.iterrows()):
        ax.text(
            bar.get_width() + 0.6,
            bar.get_y() + bar.get_height() / 2,
            f"{row['overall_percentage']:.1f}% | Att: {row['attendance_percentage']:.0f}%",
            va="center",
            fontsize=9,
            color="#222222",
        )

    ax.set_xlim(0, 112)
    ax.set_xlabel("Overall Percentage (%)")
    ax.set_title("Top 10 Students by Overall Academic Performance", pad=12)
    sns.despine(left=True, bottom=False)
    fig.savefig(out_path)
    plt.close(fig)


def plot_subject_wise_marks(marks: pd.DataFrame, out_path: Path) -> None:
    """Plot subject-wise average marks with pass rate labels."""
    subj_df = (
        marks.groupby("subject_name", as_index=False)
        .agg(
            avg_marks=("marks_obtained", "mean"),
            pass_rate=("subject_pass_status", lambda s: (s == "Pass").mean() * 100.0),
        )
        .sort_values("avg_marks", ascending=True)
    )
    fig, ax = plt.subplots(figsize=(10, 5.5))
    colors = [
        PALETTE["secondary"] if val >= subj_df["avg_marks"].mean() else PALETTE["danger"]
        for val in subj_df["avg_marks"]
    ]
    bars = ax.barh(subj_df["subject_name"], subj_df["avg_marks"], color=colors, height=0.6)
    ax.axvline(subj_df["avg_marks"].mean(), color=PALETTE["primary"], linestyle="--", linewidth=1.3, label="Overall Subject Mean")

    for bar, (_, row) in zip(bars, subj_df.iterrows()):
        ax.text(
            bar.get_width() + 0.8,
            bar.get_y() + bar.get_height() / 2,
            f"{row['avg_marks']:.1f} (Pass: {row['pass_rate']:.1f}%)",
            va="center",
            fontsize=9,
        )

    ax.set_xlim(0, 100)
    ax.set_xlabel("Average Marks (out of 100)")
    ax.set_title("Subject-Wise Average Marks and Pass Rate", pad=12)
    ax.legend(loc="lower right")
    sns.despine(left=True)
    fig.savefig(out_path)
    plt.close(fig)


def plot_grade_distribution(perf: pd.DataFrame, out_path: Path) -> None:
    """Plot ordered grade distribution bar chart."""
    grade_order = ["O", "A+", "A", "B+", "B", "C", "F"]
    counts = perf["grade"].value_counts().reindex(grade_order, fill_value=0)
    colors = [
        PALETTE["success"],
        PALETTE["secondary"],
        "#4EA8DE",
        PALETTE["warning"],
        "#F4A261",
        PALETTE["accent"],
        PALETTE["danger"],
    ]

    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.bar(counts.index, counts.values, color=colors, width=0.62, edgecolor="white")
    total = len(perf)
    for bar, val in zip(bars, counts.values):
        pct = val / total * 100.0
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.6,
            f"{val}\n({pct:.1f}%)",
            ha="center",
            va="bottom",
            fontsize=9,
        )

    ax.set_ylim(0, max(counts.values) * 1.22 + 2)
    ax.set_xlabel("Grade")
    ax.set_ylabel("Number of Students")
    ax.set_title("Student Grade Distribution", pad=12)
    sns.despine()
    fig.savefig(out_path)
    plt.close(fig)


def plot_pass_vs_fail(perf: pd.DataFrame, out_path: Path) -> None:
    """Plot overall Pass vs Fail donut and class-wise pass percentage."""
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    status_counts = perf["pass_fail_status"].value_counts().reindex(["Pass", "Fail"], fill_value=0)
    axes[0].pie(
        status_counts.values,
        labels=[f"Pass ({status_counts['Pass']})", f"Fail ({status_counts['Fail']})"],
        autopct="%1.1f%%",
        startangle=140,
        colors=[PALETTE["success"], PALETTE["danger"]],
        wedgeprops={"width": 0.45, "edgecolor": "white", "linewidth": 2},
        textprops={"fontsize": 11, "fontweight": "bold"},
    )
    axes[0].set_title("Overall Pass vs Fail Percentage")

    class_pass = (
        perf.groupby(["class_name", "pass_fail_status"])
        .size()
        .unstack(fill_value=0)
        .reindex(columns=["Pass", "Fail"], fill_value=0)
    )
    class_pass_pct = class_pass.div(class_pass.sum(axis=1), axis=0) * 100.0
    class_pass_pct.plot(
        kind="bar",
        stacked=True,
        ax=axes[1],
        color=[PALETTE["success"], PALETTE["danger"]],
        width=0.55,
    )
    axes[1].set_title("Pass vs Fail Percentage by Class")
    axes[1].set_ylabel("Percentage of Students (%)")
    axes[1].set_xlabel("Class")
    axes[1].tick_params(axis="x", rotation=15)
    axes[1].legend(title="Status", loc="upper right")
    for idx, cls in enumerate(class_pass_pct.index):
        pass_val = class_pass_pct.loc[cls, "Pass"]
        axes[1].text(idx, pass_val / 2, f"{pass_val:.1f}%", ha="center", va="center", color="white", fontweight="bold")

    sns.despine(ax=axes[1])
    fig.suptitle("Academic Pass vs Fail Analysis", fontsize=14, fontweight="bold", y=1.02)
    fig.savefig(out_path)
    plt.close(fig)


def plot_attendance_distribution(perf: pd.DataFrame, out_path: Path) -> None:
    """Plot attendance percentage histogram with KDE and threshold marker."""
    fig, ax = plt.subplots(figsize=(10, 5))
    sns.histplot(
        perf["attendance_percentage"],
        bins=15,
        kde=True,
        color=PALETTE["secondary"],
        edgecolor="white",
        ax=ax,
    )
    ax.axvline(
        LOW_ATTENDANCE_THRESHOLD,
        color=PALETTE["danger"],
        linestyle="--",
        linewidth=2,
        label=f"Minimum Required ({LOW_ATTENDANCE_THRESHOLD:.0f}%)",
    )
    ax.axvline(
        perf["attendance_percentage"].mean(),
        color=PALETTE["primary"],
        linestyle="-.",
        linewidth=1.8,
        label=f"Mean ({perf['attendance_percentage'].mean():.1f}%)",
    )
    ax.set_xlabel("Attendance Percentage (%)")
    ax.set_ylabel("Number of Students")
    ax.set_title("Distribution of Student Attendance Percentage", pad=12)
    ax.legend()
    sns.despine()
    fig.savefig(out_path)
    plt.close(fig)


def plot_attendance_vs_performance(perf: pd.DataFrame, out_path: Path) -> None:
    """Plot scatter + regression line comparing attendance and overall marks."""
    corr_r = float(np.corrcoef(perf["attendance_percentage"], perf["overall_percentage"])[0, 1])
    fig, ax = plt.subplots(figsize=(10, 6))

    sns.scatterplot(
        data=perf,
        x="attendance_percentage",
        y="overall_percentage",
        hue="pass_fail_status",
        palette={"Pass": PALETTE["success"], "Fail": PALETTE["danger"]},
        s=75,
        alpha=0.85,
        ax=ax,
    )
    sns.regplot(
        data=perf,
        x="attendance_percentage",
        y="overall_percentage",
        scatter=False,
        color=PALETTE["primary"],
        line_kws={"linewidth": 2, "label": f"Linear Trend (r = {corr_r:.2f})"},
        ax=ax,
    )
    ax.axvline(LOW_ATTENDANCE_THRESHOLD, color=PALETTE["accent"], linestyle="--", linewidth=1.4, label="75% Attendance Cutoff")
    ax.axhline(40.0, color=PALETTE["neutral"], linestyle=":", linewidth=1.4, label="40% Pass Cutoff")

    ax.set_xlabel("Attendance Percentage (%)")
    ax.set_ylabel("Overall Marks Percentage (%)")
    ax.set_title(f"Attendance vs Academic Performance (Pearson r = {corr_r:.3f})", pad=12)
    ax.legend(loc="upper left")
    sns.despine()
    fig.savefig(out_path)
    plt.close(fig)


def plot_class_wise_performance(perf: pd.DataFrame, out_path: Path) -> None:
    """Plot class-wise average marks and attendance comparison."""
    cls_df = (
        perf.groupby("class_name", as_index=False)
        .agg(
            avg_marks=("overall_percentage", "mean"),
            avg_attendance=("attendance_percentage", "mean"),
        )
        .sort_values("avg_marks", ascending=False)
    )
    melted = cls_df.melt(
        id_vars="class_name",
        value_vars=["avg_marks", "avg_attendance"],
        var_name="Metric",
        value_name="Percentage",
    )
    melted["Metric"] = melted["Metric"].map(
        {"avg_marks": "Average Marks (%)", "avg_attendance": "Average Attendance (%)"}
    )

    fig, ax = plt.subplots(figsize=(10, 5.5))
    sns.barplot(
        data=melted,
        x="class_name",
        y="Percentage",
        hue="Metric",
        palette=[PALETTE["primary"], PALETTE["secondary"]],
        ax=ax,
    )
    for container in ax.containers:
        ax.bar_label(container, fmt="%.1f%%", padding=3, fontsize=9)

    ax.set_ylim(0, 105)
    ax.set_xlabel("Class / Section")
    ax.set_ylabel("Percentage (%)")
    ax.set_title("Class-Wise Average Academic Marks vs Attendance", pad=12)
    ax.legend(loc="upper right")
    sns.despine()
    fig.savefig(out_path)
    plt.close(fig)


def plot_low_attendance_students(perf: pd.DataFrame, out_path: Path) -> None:
    """Plot students below the 75% attendance threshold (lowest 15 for readability)."""
    low_df = perf[perf["is_low_attendance"]].sort_values("attendance_percentage", ascending=True).head(15)
    low_df = low_df.iloc[::-1]

    fig, ax = plt.subplots(figsize=(10.5, 6.5))
    colors = [
        PALETTE["danger"] if status == "Fail" else PALETTE["warning"]
        for status in low_df["pass_fail_status"]
    ]
    labels = [f"{n} ({sid} | {cls})" for n, sid, cls in zip(low_df["student_name"], low_df["student_id"], low_df["class_name"])]
    bars = ax.barh(labels, low_df["attendance_percentage"], color=colors, edgecolor="white")
    ax.axvline(LOW_ATTENDANCE_THRESHOLD, color=PALETTE["primary"], linestyle="--", linewidth=1.6, label="75% Threshold")

    for bar, (_, row) in zip(bars, low_df.iterrows()):
        ax.text(
            bar.get_width() + 0.8,
            bar.get_y() + bar.get_height() / 2,
            f"{row['attendance_percentage']:.1f}% | Marks: {row['overall_percentage']:.1f}% ({row['pass_fail_status']})",
            va="center",
            fontsize=8.5,
        )

    ax.set_xlim(0, 105)
    ax.set_xlabel("Attendance Percentage (%)")
    ax.set_title("Lowest Attendance Students (<75% Threshold — Top 15 Critical Cases)", pad=12)
    ax.legend(loc="lower right")
    sns.despine(left=True)
    fig.savefig(out_path)
    plt.close(fig)


def plot_executive_dashboard_preview(
    perf: pd.DataFrame, marks: pd.DataFrame, metrics: dict[str, Any], out_path: Path
) -> None:
    """Render an executive visual summary board in screenshots/ resembling the Power BI layout."""
    fig = plt.figure(figsize=(16, 9.5), facecolor="#F1F5F9")
    gs = fig.add_gridspec(3, 3, height_ratios=[0.95, 1.8, 1.8], hspace=0.44, wspace=0.46)

    fig.suptitle(
        "STUDENT PERFORMANCE & ATTENDANCE DASHBOARD — EXECUTIVE SUMMARY",
        fontsize=16,
        fontweight="bold",
        color=PALETTE["primary"],
        y=0.97,
    )

    # Top KPI strip (6 cards rendered in top row)
    kpis = [
        ("Total Students", f"{metrics['total_students']}", PALETTE["primary"]),
        ("Average Marks", f"{metrics['avg_marks_pct']:.1f}%", PALETTE["secondary"]),
        ("Average Attendance", f"{metrics['avg_attendance_pct']:.1f}%", PALETTE["secondary"]),
        ("Pass Percentage", f"{metrics['pass_percentage']:.1f}%", PALETTE["success"]),
        ("Toppers (>=85%)", f"{metrics['toppers_count']}", PALETTE["accent"]),
        ("Low Attendance (<75%)", f"{metrics['low_attendance_count']}", PALETTE["danger"]),
    ]

    ax_kpi = fig.add_subplot(gs[0, :])
    ax_kpi.set_xlim(0, 1)
    ax_kpi.set_ylim(-0.05, 1.05)
    ax_kpi.axis("off")
    card_w = 1.0 / 6.0
    for idx, (title, val, col) in enumerate(kpis):
        x0 = idx * card_w + 0.008
        rect = matplotlib.patches.FancyBboxPatch(
            (x0, 0.08),
            card_w - 0.016,
            0.84,
            boxstyle="round,pad=0.02,rounding_size=0.03",
            facecolor="white",
            edgecolor=col,
            linewidth=2,
            transform=ax_kpi.transAxes,
        )
        ax_kpi.add_patch(rect)
        ax_kpi.text(x0 + (card_w - 0.016) / 2, 0.65, val, ha="center", va="center", fontsize=18, fontweight="bold", color=col, transform=ax_kpi.transAxes)
        ax_kpi.text(x0 + (card_w - 0.016) / 2, 0.27, title, ha="center", va="center", fontsize=9.5, color="#334155", fontweight="bold", transform=ax_kpi.transAxes)

    # Panel 1: Top 8 Students
    ax1 = fig.add_subplot(gs[1, 0])
    top8 = perf.head(8).iloc[::-1]
    ax1.barh(top8["student_name"], top8["overall_percentage"], color=PALETTE["primary"])
    ax1.set_xlim(0, 108)
    ax1.set_title("Top 8 Students (%)", fontsize=11)
    ax1.tick_params(axis="y", labelsize=8)

    # Panel 2: Subject-wise Average Marks
    ax2 = fig.add_subplot(gs[1, 1])
    subj = marks.groupby("subject_name")["marks_obtained"].mean().sort_values()
    short_names = [s.replace("Database Management Systems", "DBMS").replace("Data Structures & Algorithms", "DSA").replace("Linear Algebra & Statistics", "Linear Alg & Stats") for s in subj.index]
    ax2.barh(short_names, subj.values, color=PALETTE["secondary"])
    ax2.set_xlim(0, 100)
    ax2.set_title("Subject-Wise Avg Marks", fontsize=11)
    ax2.tick_params(axis="y", labelsize=8)

    # Panel 3: Grade Distribution
    ax3 = fig.add_subplot(gs[1, 2])
    grade_order = ["O", "A+", "A", "B+", "B", "C", "F"]
    g_counts = perf["grade"].value_counts().reindex(grade_order, fill_value=0)
    ax3.bar(g_counts.index, g_counts.values, color=PALETTE["accent"])
    ax3.set_title("Grade Distribution", fontsize=11)

    # Panel 4: Attendance vs Marks
    ax4 = fig.add_subplot(gs[2, 0:2])
    for status, col in [("Pass", PALETTE["success"]), ("Fail", PALETTE["danger"])]:
        sub = perf[perf["pass_fail_status"] == status]
        ax4.scatter(sub["attendance_percentage"], sub["overall_percentage"], label=status, color=col, alpha=0.8, s=45)
    ax4.axvline(75, color=PALETTE["accent"], linestyle="--", linewidth=1.2)
    ax4.set_xlabel("Attendance (%)")
    ax4.set_ylabel("Overall Marks (%)")
    ax4.set_title(f"Attendance vs Performance (r = {metrics['attendance_marks_correlation']:.2f})", fontsize=11)
    ax4.legend(fontsize=8.5)

    # Panel 5: Pass vs Fail
    ax5 = fig.add_subplot(gs[2, 2])
    pf = perf["pass_fail_status"].value_counts().reindex(["Pass", "Fail"], fill_value=0)
    ax5.pie(
        pf.values,
        labels=pf.index,
        autopct="%1.1f%%",
        colors=[PALETTE["success"], PALETTE["danger"]],
        wedgeprops={"width": 0.45, "edgecolor": "white"},
    )
    ax5.set_title("Pass vs Fail Split", fontsize=11)

    fig.savefig(out_path, facecolor=fig.get_facecolor())
    plt.close(fig)


def write_insights_markdown(metrics: dict[str, Any], out_path: Path) -> None:
    """Write business insights markdown report derived directly from computed metrics."""
    top_subj = metrics["subject_stats"][0]
    hard_subj = metrics["subject_stats"][-1]
    top_cls = metrics["class_stats"][0]
    low_cls = metrics["class_stats"][-1]
    topper_1 = metrics["top_10_students"][0]

    lines = [
        "# Business Insights & Analytical Findings Report",
        "",
        "## 1. Executive KPI Summary",
        f"- **Total Clean Student Cohort:** {metrics['total_students']} students",
        f"- **Overall Average Marks:** {metrics['avg_marks_pct']:.2f}% (Median: {metrics['median_marks_pct']:.2f}%, SD: {metrics['std_marks_pct']:.2f}%)",
        f"- **Overall Average Attendance:** {metrics['avg_attendance_pct']:.2f}% (Median: {metrics['median_attendance_pct']:.2f}%)",
        f"- **Overall Pass Rate:** {metrics['pass_percentage']:.2f}% ({metrics['pass_count']} Passed, {metrics['fail_count']} Failed)",
        f"- **Academic Toppers (>=85% & Pass):** {metrics['toppers_count']} students",
        f"- **Low-Attendance Risk Cohort (<75%):** {metrics['low_attendance_count']} students ({metrics['low_attendance_pct_of_students']:.1f}% of cohort)",
        "",
        "## 2. Key Analytical Insights",
        f"1. **Strong Positive Attendance-Performance Correlation (r = {metrics['attendance_marks_correlation']:.3f}):**",
        f"   Students maintaining >=75% attendance achieved an average score of **{metrics['adequate_att_avg_marks']:.2f}%** and a **{metrics['adequate_att_pass_rate']:.1f}%** pass rate, whereas students below 75% attendance averaged **{metrics['low_att_avg_marks']:.2f}%** with only a **{metrics['low_att_pass_rate']:.1f}%** pass rate.",
        f"2. **Subject Difficulty & Mastery Gap:**",
        f"   - Highest-scoring subject: **{top_subj['subject_name']}** (Mean: {top_subj['avg_marks']:.2f}%, Pass Rate: {top_subj['pass_rate']:.1f}%).",
        f"   - Most challenging subject: **{hard_subj['subject_name']}** (Mean: {hard_subj['avg_marks']:.2f}%, Pass Rate: {hard_subj['pass_rate']:.1f}%).",
        "   - Recommended action: Schedule targeted remedial labs and peer-mentoring clinics for the lowest-performing technical subjects.",
        "3. **Section-Wise Performance Variance:**",
        f"   - Leading section: **{top_cls['class_name']}** (Avg Marks: {top_cls['avg_marks_pct']:.2f}%, Avg Attendance: {top_cls['avg_attendance_pct']:.2f}%, Pass Rate: {top_cls['pass_rate']:.1f}%).",
        f"   - Trailing section: **{low_cls['class_name']}** (Avg Marks: {low_cls['avg_marks_pct']:.2f}%, Avg Attendance: {low_cls['avg_attendance_pct']:.2f}%, Pass Rate: {low_cls['pass_rate']:.1f}%).",
        "4. **Top Academic Performers:**",
        f"   - Rank #1 overall is **{topper_1['student_name']} ({topper_1['student_id']}, {topper_1['class_name']})** with **{topper_1['overall_percentage']:.2f}%** overall marks and **{topper_1['attendance_percentage']:.1f}%** attendance.",
        "5. **Early Warning Intervention Opportunity:**",
        f"   - {metrics['low_attendance_count']} students fall below the mandatory 75% attendance threshold and require automated parent/mentor alerts before end-semester exams.",
        "",
    ]
    out_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> dict[str, Any]:
    """Run statistical analysis, render all charts, and export insight reports."""
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    students, marks, attendance, perf = load_processed_data()
    metrics = compute_metrics(students, marks, attendance, perf)

    chart_files = {
        "01_top_10_students.png": lambda p: plot_top_10_students(perf, p),
        "02_subject_wise_average_marks.png": lambda p: plot_subject_wise_marks(marks, p),
        "03_grade_distribution.png": lambda p: plot_grade_distribution(perf, p),
        "04_pass_vs_fail_percentage.png": lambda p: plot_pass_vs_fail(perf, p),
        "05_attendance_distribution.png": lambda p: plot_attendance_distribution(perf, p),
        "06_attendance_vs_performance.png": lambda p: plot_attendance_vs_performance(perf, p),
        "07_class_wise_performance.png": lambda p: plot_class_wise_performance(perf, p),
        "08_low_attendance_students.png": lambda p: plot_low_attendance_students(perf, p),
    }

    for fname, plot_fn in chart_files.items():
        chart_path = CHARTS_DIR / fname
        plot_fn(chart_path)
        shutil.copy2(chart_path, SCREENSHOTS_DIR / fname)

    plot_executive_dashboard_preview(
        perf, marks, metrics, SCREENSHOTS_DIR / "dashboard_executive_preview.png"
    )

    with open(REPORTS_DIR / "summary_metrics.json", "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)

    write_insights_markdown(metrics, REPORTS_DIR / "business_insights_report.md")
    print(f"Analysis complete. Generated {len(chart_files)} charts + executive preview.")
    return metrics


if __name__ == "__main__":
    main()
