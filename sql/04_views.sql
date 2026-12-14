-- ============================================================================
-- File        : 04_views.sql
-- Project     : Student Performance and Attendance Dashboard
-- Description : Reusable Oracle SQL views designed for direct consumption
--               by Power BI Desktop and faculty reporting dashboards.
-- ============================================================================

SET DEFINE OFF;

-- 1. Executive KPI Summary View
CREATE OR REPLACE VIEW VW_EXECUTIVE_KPI AS
SELECT
    COUNT(*)                                                                  AS total_students,
    ROUND(AVG(overall_percentage), 2)                                         AS avg_marks_pct,
    ROUND(AVG(attendance_percentage), 2)                                      AS avg_attendance_pct,
    SUM(CASE WHEN pass_fail_status = 'Pass' THEN 1 ELSE 0 END)                AS pass_count,
    SUM(CASE WHEN pass_fail_status = 'Fail' THEN 1 ELSE 0 END)                AS fail_count,
    ROUND(
        SUM(CASE WHEN pass_fail_status = 'Pass' THEN 1 ELSE 0 END) * 100.0
        / NULLIF(COUNT(*), 0), 2
    )                                                                         AS pass_percentage,
    SUM(CASE WHEN is_topper = 'Y' THEN 1 ELSE 0 END)                          AS toppers_count,
    SUM(CASE WHEN is_low_attendance = 'Y' THEN 1 ELSE 0 END)                  AS low_attendance_count
FROM STUDENT_PERFORMANCE;

-- 2. Comprehensive Student Performance Details View (Primary Power BI Table)
CREATE OR REPLACE VIEW VW_STUDENT_PERFORMANCE_DETAILS AS
SELECT
    sp.student_id,
    sp.student_name,
    sp.gender,
    sp.class_name,
    sp.enrollment_year,
    sp.subjects_enrolled,
    sp.total_marks_obtained,
    sp.total_maximum_marks,
    sp.overall_percentage,
    a.total_working_days,
    a.present_days,
    a.absent_days,
    sp.attendance_percentage,
    sp.attendance_status,
    sp.is_low_attendance,
    sp.failed_subjects,
    sp.grade,
    sp.pass_fail_status,
    sp.student_rank,
    sp.dense_rank,
    sp.class_rank,
    sp.is_topper,
    CASE WHEN sp.student_rank <= 10 THEN 'Y' ELSE 'N' END AS is_top_10,
    sp.last_refreshed
FROM STUDENT_PERFORMANCE sp
JOIN ATTENDANCE a ON sp.student_id = a.student_id;

-- 3. Subject-Wise Marks and Student Join View (For Power BI Subject Slicing)
CREATE OR REPLACE VIEW VW_SUBJECT_PERFORMANCE AS
SELECT
    m.mark_id,
    s.student_id,
    s.student_name,
    s.gender,
    s.class_name,
    s.enrollment_year,
    m.subject_name,
    m.marks_obtained,
    m.maximum_marks,
    ROUND((m.marks_obtained / m.maximum_marks) * 100, 2) AS subject_percentage,
    m.exam_status,
    CASE
        WHEN m.exam_status = 'Present' AND (m.marks_obtained / m.maximum_marks) * 100 >= 40
        THEN 'Pass'
        ELSE 'Fail'
    END AS subject_pass_status
FROM MARKS m
JOIN STUDENTS s ON m.student_id = s.student_id;

-- 4. Class-Wise Analytical Summary View
CREATE OR REPLACE VIEW VW_CLASS_WISE_SUMMARY AS
SELECT
    class_name,
    COUNT(*)                                                                  AS total_students,
    ROUND(AVG(overall_percentage), 2)                                         AS avg_marks_pct,
    ROUND(AVG(attendance_percentage), 2)                                      AS avg_attendance_pct,
    SUM(CASE WHEN pass_fail_status = 'Pass' THEN 1 ELSE 0 END)                AS passed_count,
    SUM(CASE WHEN pass_fail_status = 'Fail' THEN 1 ELSE 0 END)                AS failed_count,
    ROUND(
        SUM(CASE WHEN pass_fail_status = 'Pass' THEN 1 ELSE 0 END) * 100.0
        / NULLIF(COUNT(*), 0), 2
    )                                                                         AS pass_percentage,
    SUM(CASE WHEN is_topper = 'Y' THEN 1 ELSE 0 END)                          AS toppers_count,
    SUM(CASE WHEN is_low_attendance = 'Y' THEN 1 ELSE 0 END)                  AS low_attendance_count
FROM STUDENT_PERFORMANCE
GROUP BY class_name;

-- 5. Low Attendance Early-Warning View
CREATE OR REPLACE VIEW VW_LOW_ATTENDANCE_ALERT AS
SELECT
    student_id,
    student_name,
    gender,
    class_name,
    attendance_percentage,
    overall_percentage,
    failed_subjects,
    pass_fail_status,
    grade,
    CASE
        WHEN attendance_percentage < 60 THEN 'Critical (<60%)'
        ELSE 'Warning (60-74.9%)'
    END AS risk_level
FROM STUDENT_PERFORMANCE
WHERE is_low_attendance = 'Y';

-- 6. Grade Distribution Summary View
CREATE OR REPLACE VIEW VW_GRADE_DISTRIBUTION AS
SELECT
    grade,
    COUNT(*) AS student_count,
    ROUND(COUNT(*) * 100.0 / NULLIF(SUM(COUNT(*)) OVER (), 0), 2) AS cohort_share_pct
FROM STUDENT_PERFORMANCE
GROUP BY grade;
