"""Interactive Streamlit Dashboard for Student Performance and Attendance Analytics."""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from data_loader import GRADE_ORDER, PALETTE, apply_filters, load_datasets

st.set_page_config(
    page_title="Student Performance & Attendance Dashboard",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Professional College Analytics CSS styling
st.markdown(
    """
    <style>
    .main {
        background-color: #F8FAFC;
    }
    .dashboard-header {
        background: linear-gradient(135deg, #1E3A5F 0%, #2E86AB 100%);
        padding: 1.25rem 1.6rem;
        border-radius: 12px;
        color: #FFFFFF;
        margin-bottom: 1.1rem;
        box-shadow: 0 4px 14px rgba(30, 58, 95, 0.14);
    }
    .dashboard-header h1 {
        margin: 0;
        font-size: 1.7rem;
        font-weight: 700;
        color: #FFFFFF;
    }
    .dashboard-header p {
        margin: 0.3rem 0 0 0;
        font-size: 0.95rem;
        color: #E2E8F0;
    }
    .kpi-card {
        background-color: #FFFFFF;
        border-radius: 10px;
        padding: 0.95rem 1.05rem;
        border: 1px solid #E2E8F0;
        border-top: 4px solid #1E3A5F;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.05);
        text-align: center;
    }
    .kpi-value {
        font-size: 1.75rem;
        font-weight: 700;
        color: #1E3A5F;
        line-height: 1.2;
    }
    .kpi-label {
        font-size: 0.82rem;
        font-weight: 600;
        color: #64748B;
        margin-top: 0.28rem;
        text-transform: uppercase;
        letter-spacing: 0.03em;
    }
    .kpi-sub {
        font-size: 0.76rem;
        color: #94A3B8;
        margin-top: 0.15rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def render_kpi_card(label: str, value: str, color: str, subtitle: str = "") -> None:
    """Render a styled KPI metric card using HTML/CSS."""
    sub_html = f'<div class="kpi-sub">{subtitle}</div>' if subtitle else ""
    st.markdown(
        f"""
        <div class="kpi-card" style="border-top-color: {color};">
            <div class="kpi-value" style="color: {color};">{value}</div>
            <div class="kpi-label">{label}</div>
            {sub_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def style_plotly_fig(fig: go.Figure, height: int = 380) -> go.Figure:
    """Apply consistent college analytics theme layout to Plotly figures."""
    fig.update_layout(
        height=height,
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font={"family": "Segoe UI, sans-serif", "color": "#1E293B", "size": 12},
        title={"font": {"size": 15, "color": PALETTE["primary"]}},
        margin={"l": 20, "r": 20, "t": 50, "b": 25},
        legend={"orientation": "h", "yanchor": "bottom", "y": 1.02, "xanchor": "right", "x": 1},
    )
    fig.update_xaxes(gridcolor="#E2E8F0", zerolinecolor="#CBD5E1")
    fig.update_yaxes(gridcolor="#E2E8F0", zerolinecolor="#CBD5E1")
    return fig


def render_executive_overview(p_df: pd.DataFrame, m_df: pd.DataFrame, subject_filtered: bool) -> None:
    """Page 1: Executive Overview KPIs and summary visuals."""
    st.subheader("Executive Overview")

    total_students = len(p_df)
    avg_marks = float(m_df["subject_percentage"].mean()) if subject_filtered else float(p_df["overall_percentage"].mean())
    avg_att = float(p_df["attendance_percentage"].mean())
    pass_pct = float((p_df["pass_fail_status"] == "Pass").mean() * 100.0)
    toppers = int(p_df["is_topper"].sum())
    low_att = int(p_df["is_low_attendance"].sum())

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    with c1:
        render_kpi_card("Total Students", f"{total_students}", PALETTE["primary"], "Filtered cohort")
    with c2:
        lbl = "Subject Avg Marks" if subject_filtered else "Average Marks"
        render_kpi_card(lbl, f"{avg_marks:.1f}%", PALETTE["secondary"], "Mean score")
    with c3:
        render_kpi_card("Avg Attendance", f"{avg_att:.1f}%", PALETTE["secondary"], "180 working days")
    with c4:
        render_kpi_card("Pass Percentage", f"{pass_pct:.1f}%", PALETTE["success"], f"{int((p_df['pass_fail_status'] == 'Pass').sum())} Passed")
    with c5:
        render_kpi_card("Toppers (>=85%)", f"{toppers}", PALETTE["accent"], "Distinction cohort")
    with c6:
        render_kpi_card("Low Attendance", f"{low_att}", PALETTE["danger"], "<75% threshold")

    st.markdown("<br>", unsafe_allow_html=True)

    col_left, col_right = st.columns(2)

    with col_left:
        top10 = p_df.sort_values(
            ["overall_percentage", "attendance_percentage"], ascending=[False, False]
        ).head(10).iloc[::-1]
        fig_top = px.bar(
            top10,
            x="overall_percentage",
            y="student_name",
            orientation="h",
            color="class_name",
            text=top10["overall_percentage"].map(lambda v: f"{v:.1f}%"),
            hover_data=["student_id", "student_rank", "attendance_percentage", "grade"],
            color_discrete_sequence=[PALETTE["primary"], PALETTE["secondary"], PALETTE["success"], PALETTE["accent"]],
            title="Top 10 Students by Overall Percentage",
            labels={"overall_percentage": "Overall %", "student_name": "Student", "class_name": "Class"},
        )
        fig_top.update_traces(textposition="outside")
        fig_top.update_xaxes(range=[0, 112])
        st.plotly_chart(style_plotly_fig(fig_top, 400), width="stretch")

    with col_right:
        cls_df = (
            p_df.groupby("class_name", as_index=False)
            .agg(
                Avg_Marks=("overall_percentage", "mean"),
                Avg_Attendance=("attendance_percentage", "mean"),
            )
            .sort_values("Avg_Marks", ascending=False)
        )
        cls_melt = cls_df.melt(id_vars="class_name", var_name="Metric", value_name="Percentage")
        cls_melt["Metric"] = cls_melt["Metric"].map(
            {"Avg_Marks": "Average Marks (%)", "Avg_Attendance": "Average Attendance (%)"}
        )
        fig_cls = px.bar(
            cls_melt,
            x="class_name",
            y="Percentage",
            color="Metric",
            barmode="group",
            text=cls_melt["Percentage"].map(lambda v: f"{v:.1f}%"),
            color_discrete_sequence=[PALETTE["primary"], PALETTE["secondary"]],
            title="Class-Wise Average Marks vs Attendance",
            labels={"class_name": "Class / Section", "Percentage": "Percentage (%)"},
        )
        fig_cls.update_traces(textposition="outside")
        fig_cls.update_yaxes(range=[0, 108])
        st.plotly_chart(style_plotly_fig(fig_cls, 400), width="stretch")

    col_b1, col_b2 = st.columns(2)

    with col_b1:
        pf_counts = (
            p_df["pass_fail_status"]
            .value_counts()
            .reindex(["Pass", "Fail"], fill_value=0)
            .reset_index()
        )
        pf_counts.columns = ["Status", "Students"]
        fig_pf = px.pie(
            pf_counts,
            names="Status",
            values="Students",
            hole=0.5,
            color="Status",
            color_discrete_map={"Pass": PALETTE["success"], "Fail": PALETTE["danger"]},
            title="Overall Pass vs Fail Distribution",
        )
        fig_pf.update_traces(textinfo="label+percent+value")
        st.plotly_chart(style_plotly_fig(fig_pf, 370), width="stretch")

    with col_b2:
        g_counts = (
            p_df["grade"]
            .value_counts()
            .reindex(GRADE_ORDER, fill_value=0)
            .reset_index()
        )
        g_counts.columns = ["Grade", "Students"]
        fig_grade = px.bar(
            g_counts,
            x="Grade",
            y="Students",
            color="Grade",
            text="Students",
            color_discrete_sequence=[
                PALETTE["success"],
                PALETTE["secondary"],
                "#4EA8DE",
                PALETTE["warning"],
                "#F4A261",
                PALETTE["accent"],
                PALETTE["danger"],
            ],
            title="Student Grade Distribution",
        )
        fig_grade.update_traces(textposition="outside")
        fig_grade.update_layout(showlegend=False)
        fig_grade.update_yaxes(range=[0, max(int(g_counts["Students"].max()), 1) * 1.2 + 2])
        st.plotly_chart(style_plotly_fig(fig_grade, 370), width="stretch")


def render_academic_performance(p_df: pd.DataFrame, m_df: pd.DataFrame) -> None:
    """Page 2: Subject-level metrics, spread, class-subject heatmap, and pass/fail."""
    st.subheader("Academic Performance Analysis")

    subj_agg = (
        m_df.groupby("subject_name", as_index=False)
        .agg(
            Avg_Marks=("marks_obtained", "mean"),
            Median_Marks=("marks_obtained", "median"),
            Pass_Rate=("subject_pass_status", lambda s: (s == "Pass").mean() * 100.0),
            Appeared=("student_id", "count"),
        )
        .sort_values("Avg_Marks", ascending=False)
        .round(2)
    )

    best_subj = subj_agg.iloc[0]
    hard_subj = subj_agg.iloc[-1]

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card("Subject Evaluations", f"{len(m_df)}", PALETTE["primary"], f"{subj_agg['subject_name'].nunique()} subjects")
    with k2:
        render_kpi_card("Highest Scoring", f"{best_subj['Avg_Marks']:.1f}%", PALETTE["success"], best_subj["subject_name"])
    with k3:
        render_kpi_card("Most Challenging", f"{hard_subj['Avg_Marks']:.1f}%", PALETTE["danger"], hard_subj["subject_name"])
    with k4:
        render_kpi_card("Subject Pass Rate", f"{(m_df['subject_pass_status'] == 'Pass').mean() * 100:.1f}%", PALETTE["secondary"], "Across filtered marks")

    st.markdown("<br>", unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        subj_plot = subj_agg.sort_values("Avg_Marks", ascending=True)
        fig_subj = px.bar(
            subj_plot,
            x="Avg_Marks",
            y="subject_name",
            orientation="h",
            color="Pass_Rate",
            text=subj_plot["Avg_Marks"].map(lambda v: f"{v:.1f}%"),
            color_continuous_scale="Tealgrn",
            hover_data=["Median_Marks", "Pass_Rate", "Appeared"],
            title="Subject-Wise Average Marks (Colored by Pass Rate %)",
            labels={"Avg_Marks": "Average Marks", "subject_name": "Subject", "Pass_Rate": "Pass %"},
        )
        fig_subj.update_traces(textposition="outside")
        fig_subj.update_xaxes(range=[0, 108])
        st.plotly_chart(style_plotly_fig(fig_subj, 400), width="stretch")

    with c2:
        fig_box = px.box(
            m_df,
            x="subject_name",
            y="marks_obtained",
            color="subject_name",
            points="outliers",
            title="Subject-Wise Score Distribution & Spread",
            labels={"subject_name": "Subject", "marks_obtained": "Marks Obtained"},
            color_discrete_sequence=px.colors.qualitative.Set2,
        )
        fig_box.update_layout(showlegend=False)
        fig_box.update_xaxes(tickangle=18)
        st.plotly_chart(style_plotly_fig(fig_box, 400), width="stretch")

    c3, c4 = st.columns([1.25, 1])
    with c3:
        pivot_hm = (
            m_df.pivot_table(
                index="class_name",
                columns="subject_name",
                values="marks_obtained",
                aggfunc="mean",
            )
            .round(1)
        )
        fig_hm = px.imshow(
            pivot_hm,
            text_auto=".1f",
            aspect="auto",
            color_continuous_scale=[[0, "#E76F51"], [0.5, "#E9C46A"], [1, "#2A9D8F"]],
            title="Class × Subject Average Marks Heatmap",
            labels={"x": "Subject", "y": "Class", "color": "Avg Marks"},
        )
        fig_hm.update_xaxes(tickangle=18)
        st.plotly_chart(style_plotly_fig(fig_hm, 390), width="stretch")

    with c4:
        st.markdown("#### Subject Summary Table")
        st.dataframe(
            subj_agg.rename(
                columns={
                    "subject_name": "Subject",
                    "Avg_Marks": "Avg Marks",
                    "Median_Marks": "Median",
                    "Pass_Rate": "Pass Rate (%)",
                    "Appeared": "Students",
                }
            ),
            width="stretch",
            hide_index=True,
            height=340,
        )


def render_attendance_analysis(p_df: pd.DataFrame) -> None:
    """Page 3: Attendance distribution, correlation scatter, and low-attendance alerts."""
    st.subheader("Attendance Analysis & Risk Correlation")

    ok_att = p_df[~p_df["is_low_attendance"]]
    low_att = p_df[p_df["is_low_attendance"]]

    ok_pass = float((ok_att["pass_fail_status"] == "Pass").mean() * 100.0) if len(ok_att) else 0.0
    low_pass = float((low_att["pass_fail_status"] == "Pass").mean() * 100.0) if len(low_att) else 0.0
    corr_r = (
        float(np.corrcoef(p_df["attendance_percentage"], p_df["overall_percentage"])[0, 1])
        if len(p_df) > 1 and p_df["attendance_percentage"].std() > 0
        else 0.0
    )

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card("Average Attendance", f"{p_df['attendance_percentage'].mean():.1f}%", PALETTE["secondary"], "Cohort mean")
    with k2:
        render_kpi_card("Low Attendance (<75%)", f"{len(low_att)}", PALETTE["danger"], f"{len(low_att)/max(len(p_df),1)*100:.1f}% of cohort")
    with k3:
        render_kpi_card("Pass Rate (>=75% Att)", f"{ok_pass:.1f}%", PALETTE["success"], f"{len(ok_att)} students")
    with k4:
        render_kpi_card("Pass Rate (<75% Att)", f"{low_pass:.1f}%", PALETTE["accent"], f"Pearson r = {corr_r:.3f}")

    st.markdown("<br>", unsafe_allow_html=True)

    c1, c2 = st.columns([1.45, 1])
    with c1:
        fig_sc = px.scatter(
            p_df,
            x="attendance_percentage",
            y="overall_percentage",
            color="pass_fail_status",
            size="total_marks_obtained",
            size_max=13,
            color_discrete_map={"Pass": PALETTE["success"], "Fail": PALETTE["danger"]},
            hover_data=["student_id", "student_name", "class_name", "grade", "failed_subjects"],
            title=f"Attendance vs Academic Performance (Pearson r = {corr_r:.3f})",
            labels={
                "attendance_percentage": "Attendance Percentage (%)",
                "overall_percentage": "Overall Marks (%)",
                "pass_fail_status": "Status",
            },
        )
        if len(p_df) > 1 and p_df["attendance_percentage"].std() > 0:
            slope, intercept = np.polyfit(p_df["attendance_percentage"], p_df["overall_percentage"], 1)
            x_line = np.linspace(p_df["attendance_percentage"].min(), p_df["attendance_percentage"].max(), 50)
            fig_sc.add_trace(
                go.Scatter(
                    x=x_line,
                    y=slope * x_line + intercept,
                    mode="lines",
                    name="Trend Line",
                    line={"color": PALETTE["primary"], "width": 2.2},
                )
            )
        fig_sc.add_vline(x=75, line_dash="dash", line_color=PALETTE["accent"], annotation_text="75% Cutoff")
        fig_sc.add_hline(y=40, line_dash="dot", line_color=PALETTE["neutral"], annotation_text="40% Pass")
        st.plotly_chart(style_plotly_fig(fig_sc, 420), width="stretch")

    with c2:
        fig_hist = px.histogram(
            p_df,
            x="attendance_percentage",
            nbins=15,
            color="attendance_status",
            color_discrete_map={
                "Good (>=85%)": PALETTE["success"],
                "Moderate (75-84%)": PALETTE["secondary"],
                "Low (<75%)": PALETTE["danger"],
            },
            title="Attendance Percentage Distribution",
            labels={"attendance_percentage": "Attendance (%)", "attendance_status": "Tier"},
        )
        fig_hist.add_vline(x=75, line_dash="dash", line_color=PALETTE["primary"])
        st.plotly_chart(style_plotly_fig(fig_hist, 420), width="stretch")

    st.markdown("#### Low Attendance Early-Warning List (<75%)")
    if low_att.empty:
        st.success("No students in the current filter fall below the 75% attendance threshold.")
    else:
        alert_df = low_att.sort_values("attendance_percentage", ascending=True)[
            [
                "student_id",
                "student_name",
                "class_name",
                "attendance_percentage",
                "present_days",
                "absent_days",
                "overall_percentage",
                "failed_subjects",
                "pass_fail_status",
                "grade",
            ]
        ]
        st.dataframe(alert_df, width="stretch", hide_index=True, height=300)
        st.download_button(
            "Download Low Attendance Alert CSV",
            data=alert_df.to_csv(index=False).encode("utf-8"),
            file_name="low_attendance_alerts.csv",
            mime="text/csv",
        )


def render_student_details(p_df: pd.DataFrame, m_df: pd.DataFrame) -> None:
    """Page 4: Full searchable student ranking table and individual student inspector."""
    st.subheader("Student Details & Individual Performance Inspector")

    display_cols = [
        "student_rank",
        "dense_rank",
        "student_id",
        "student_name",
        "class_name",
        "gender",
        "overall_percentage",
        "attendance_percentage",
        "grade",
        "pass_fail_status",
        "failed_subjects",
        "attendance_status",
    ]
    sorted_df = p_df.sort_values(["student_rank", "student_id"])[display_cols]

    st.dataframe(
        sorted_df,
        width="stretch",
        hide_index=True,
        height=340,
        column_config={
            "student_rank": st.column_config.NumberColumn("Rank", format="#%d"),
            "dense_rank": st.column_config.NumberColumn("Dense Rank", format="%d"),
            "overall_percentage": st.column_config.ProgressColumn(
                "Overall %", min_value=0, max_value=100, format="%.2f%%"
            ),
            "attendance_percentage": st.column_config.ProgressColumn(
                "Attendance %", min_value=0, max_value=100, format="%.2f%%"
            ),
        },
    )

    st.download_button(
        "Export Filtered Student Table (CSV)",
        data=sorted_df.to_csv(index=False).encode("utf-8"),
        file_name="filtered_student_performance.csv",
        mime="text/csv",
    )

    st.markdown("---")
    st.markdown("#### Individual Student Deep-Dive")

    student_options = [
        f"{row['student_id']} — {row['student_name']} ({row['class_name']})"
        for _, row in sorted_df.iterrows()
    ]
    selected_label = st.selectbox("Select Student for Subject-Level Breakdown", student_options)
    selected_id = selected_label.split(" — ")[0]

    s_row = p_df[p_df["student_id"] == selected_id].iloc[0]
    s_marks = m_df[m_df["student_id"] == selected_id].copy()
    subj_avg = m_df.groupby("subject_name", as_index=False)["marks_obtained"].mean().rename(
        columns={"marks_obtained": "Cohort_Avg"}
    )
    compare_df = s_marks.merge(subj_avg, on="subject_name", how="left")

    sc1, sc2, sc3, sc4, sc5 = st.columns(5)
    with sc1:
        render_kpi_card("Overall Rank", f"#{int(s_row['student_rank'])}", PALETTE["primary"], f"Class #{int(s_row['class_rank'])}")
    with sc2:
        render_kpi_card("Overall Marks", f"{s_row['overall_percentage']:.2f}%", PALETTE["secondary"], f"{int(s_row['total_marks_obtained'])}/{int(s_row['total_maximum_marks'])}")
    with sc3:
        render_kpi_card("Attendance", f"{s_row['attendance_percentage']:.2f}%", PALETTE["success"] if not s_row["is_low_attendance"] else PALETTE["danger"], f"{int(s_row['present_days'])}/{int(s_row['total_working_days'])} days")
    with sc4:
        render_kpi_card("Grade", str(s_row["grade"]), PALETTE["accent"], s_row["pass_fail_status"])
    with sc5:
        render_kpi_card("Failed Subjects", f"{int(s_row['failed_subjects'])}", PALETTE["danger"] if s_row["failed_subjects"] > 0 else PALETTE["success"], s_row["attendance_status"])

    st.markdown("<br>", unsafe_allow_html=True)
    comp_melt = compare_df.melt(
        id_vars="subject_name",
        value_vars=["marks_obtained", "Cohort_Avg"],
        var_name="Series",
        value_name="Marks",
    )
    comp_melt["Series"] = comp_melt["Series"].map(
        {"marks_obtained": f"{s_row['student_name']} Marks", "Cohort_Avg": "Filtered Cohort Mean"}
    )
    fig_stu = px.bar(
        comp_melt,
        x="subject_name",
        y="Marks",
        color="Series",
        barmode="group",
        text=comp_melt["Marks"].map(lambda v: f"{v:.1f}"),
        color_discrete_sequence=[PALETTE["primary"], PALETTE["warning"]],
        title=f"Subject-Wise Performance: {s_row['student_name']} vs Cohort Average",
        labels={"subject_name": "Subject", "Marks": "Marks (out of 100)"},
    )
    fig_stu.update_traces(textposition="outside")
    fig_stu.update_yaxes(range=[0, 112])
    st.plotly_chart(style_plotly_fig(fig_stu, 360), width="stretch")


def main() -> None:
    """Entry point for the Streamlit dashboard application."""
    perf, marks, _, audit_log = load_datasets()

    st.markdown(
        """
        <div class="dashboard-header">
            <h1>🎓 Student Performance & Attendance Dashboard</h1>
            <p>Interactive College Analytics Portal — B.Tech CSE (AIML / DS / CS) Cohort</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Sidebar Navigation & Synchronized Filters
    st.sidebar.title("Navigation & Filters")
    page = st.sidebar.radio(
        "Select Dashboard Page",
        [
            "Executive Overview",
            "Academic Performance",
            "Attendance Analysis",
            "Student Details",
        ],
    )

    st.sidebar.markdown("---")
    search_query = st.sidebar.text_input(
        "🔍 Search Student (Name or ID)",
        placeholder="e.g. Siddharth or STU1045",
    )

    all_classes = sorted(perf["class_name"].unique().tolist())
    all_subjects = sorted(marks["subject_name"].unique().tolist())
    all_genders = sorted(perf["gender"].unique().tolist())
    present_grades = [g for g in GRADE_ORDER if g in set(perf["grade"].unique())]

    selected_classes = st.sidebar.multiselect("Filter by Class / Section", all_classes, default=all_classes)
    selected_subjects = st.sidebar.multiselect("Filter by Subject", all_subjects, default=all_subjects)
    selected_genders = st.sidebar.multiselect("Filter by Gender", all_genders, default=all_genders)
    selected_grades = st.sidebar.multiselect("Filter by Grade", present_grades, default=present_grades)

    st.sidebar.markdown("---")
    st.sidebar.caption(
        f"Dataset: {len(perf)} clean students | {len(marks)} subject marks | "
        f"{len(audit_log)} data quality anomalies logged"
    )

    p_df, m_df = apply_filters(
        perf,
        marks,
        selected_classes,
        selected_subjects,
        selected_genders,
        selected_grades,
        search_query,
    )

    if p_df.empty or m_df.empty:
        st.warning("No student records match the selected filters or search query. Adjust sidebar filters to view analytics.")
        return

    subject_filtered = 0 < len(selected_subjects) < len(all_subjects)

    if page == "Executive Overview":
        render_executive_overview(p_df, m_df, subject_filtered)
    elif page == "Academic Performance":
        render_academic_performance(p_df, m_df)
    elif page == "Attendance Analysis":
        render_attendance_analysis(p_df)
    else:
        render_student_details(p_df, m_df)


if __name__ == "__main__":
    main()
