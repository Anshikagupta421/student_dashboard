-- ============================================================================
-- File        : 03_analysis_queries.sql
-- Project     : Student Performance and Attendance Dashboard
-- Description : Analytical Oracle SQL queries using window functions
--               (RANK, DENSE_RANK), aggregations, subject/class breakdowns,
--               toppers, pass/fail rates, and low-attendance alerts.
-- ============================================================================

SET DEFINE OFF;

-- 1. Executive Summary KPIs
SELECT
    COUNT(*)                                                                  AS total_students,
    ROUND(AVG(overall_percentage), 2)                                         AS avg_marks_pct,
    ROUND(AVG(attendance_percentage), 2)                                      AS avg_attendance_pct,
    ROUND(SUM(CASE WHEN pass_fail_status = 'Pass' THEN 1 ELSE 0 END) * 100.0
          / COUNT(*), 2)                                                      AS pass_percentage,
    SUM(CASE WHEN is_topper = 'Y' THEN 1 ELSE 0 END)                          AS number_of_toppers,
    SUM(CASE WHEN is_low_attendance = 'Y' THEN 1 ELSE 0 END)                  AS low_attendance_count
FROM STUDENT_PERFORMANCE;

-- 2. Complete Student Ranking Using RANK() and DENSE_RANK()
SELECT
    student_id,
    student_name,
    class_name,
    overall_percentage,
    attendance_percentage,
    grade,
    pass_fail_status,
    RANK() OVER (
        ORDER BY overall_percentage DESC, total_marks_obtained DESC, attendance_percentage DESC
    ) AS overall_rank,
    DENSE_RANK() OVER (
        ORDER BY overall_percentage DESC
    ) AS overall_dense_rank,
    RANK() OVER (
        PARTITION BY class_name
        ORDER BY overall_percentage DESC, total_marks_obtained DESC
    ) AS class_wise_rank
FROM STUDENT_PERFORMANCE
ORDER BY overall_rank, student_id;

-- 3. Top 10 Students Overall
SELECT *
FROM (
    SELECT
        RANK() OVER (
            ORDER BY overall_percentage DESC, total_marks_obtained DESC, attendance_percentage DESC
        ) AS overall_rank,
        student_id,
        student_name,
        class_name,
        total_marks_obtained,
        overall_percentage,
        attendance_percentage,
        grade
    FROM STUDENT_PERFORMANCE
    WHERE pass_fail_status = 'Pass'
)
WHERE overall_rank <= 10
ORDER BY overall_rank, student_id;

-- 4. Class-Wise Topper Identification (Rank #1 per Section)
SELECT
    class_name,
    student_id,
    student_name,
    overall_percentage,
    attendance_percentage,
    grade
FROM (
    SELECT
        sp.*,
        DENSE_RANK() OVER (
            PARTITION BY class_name
            ORDER BY overall_percentage DESC, attendance_percentage DESC
        ) AS sec_rank
    FROM STUDENT_PERFORMANCE sp
    WHERE pass_fail_status = 'Pass'
)
WHERE sec_rank = 1
ORDER BY overall_percentage DESC;

-- 5. Subject-Wise Academic Performance Analysis
SELECT
    subject_name,
    COUNT(*)                                                                 AS total_appeared,
    ROUND(AVG(marks_obtained), 2)                                            AS avg_marks,
    ROUND(MEDIAN(marks_obtained), 2)                                         AS median_marks,
    ROUND(STDDEV(marks_obtained), 2)                                         AS std_dev_marks,
    MIN(marks_obtained)                                                      AS min_marks,
    MAX(marks_obtained)                                                      AS max_marks,
    SUM(CASE WHEN exam_status = 'Present' AND marks_obtained >= 40 THEN 1 ELSE 0 END) AS pass_count,
    ROUND(
        SUM(CASE WHEN exam_status = 'Present' AND marks_obtained >= 40 THEN 1 ELSE 0 END) * 100.0
        / COUNT(*), 2
    )                                                                        AS subject_pass_pct
FROM MARKS
GROUP BY subject_name
ORDER BY avg_marks DESC;

-- 6. Grade Distribution and Share Percentage
SELECT
    grade,
    COUNT(*) AS student_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS pct_of_cohort
FROM STUDENT_PERFORMANCE
GROUP BY grade
ORDER BY CASE grade
    WHEN 'O'  THEN 1
    WHEN 'A+' THEN 2
    WHEN 'A'  THEN 3
    WHEN 'B+' THEN 4
    WHEN 'B'  THEN 5
    WHEN 'C'  THEN 6
    ELSE 7
END;

-- 7. Class-Wise Pass/Fail and Attendance Summary
SELECT
    class_name,
    COUNT(*)                                                                 AS total_students,
    ROUND(AVG(overall_percentage), 2)                                        AS avg_marks_pct,
    ROUND(AVG(attendance_percentage), 2)                                     AS avg_attendance_pct,
    SUM(CASE WHEN pass_fail_status = 'Pass' THEN 1 ELSE 0 END)               AS passed_students,
    SUM(CASE WHEN pass_fail_status = 'Fail' THEN 1 ELSE 0 END)               AS failed_students,
    ROUND(
        SUM(CASE WHEN pass_fail_status = 'Pass' THEN 1 ELSE 0 END) * 100.0
        / COUNT(*), 2
    )                                                                        AS pass_rate_pct,
    SUM(CASE WHEN is_low_attendance = 'Y' THEN 1 ELSE 0 END)                 AS low_attendance_students
FROM STUDENT_PERFORMANCE
GROUP BY class_name
ORDER BY avg_marks_pct DESC;

-- 8. Attendance Tier vs Academic Performance Comparison
SELECT
    CASE
        WHEN attendance_percentage < 60  THEN '1. Critical (<60%)'
        WHEN attendance_percentage < 75  THEN '2. Low (60% - 74.9%)'
        WHEN attendance_percentage < 85  THEN '3. Moderate (75% - 84.9%)'
        ELSE '4. High (>=85%)'
    END AS attendance_band,
    COUNT(*)                                                                 AS student_count,
    ROUND(AVG(overall_percentage), 2)                                        AS avg_marks_pct,
    ROUND(
        SUM(CASE WHEN pass_fail_status = 'Pass' THEN 1 ELSE 0 END) * 100.0
        / COUNT(*), 2
    )                                                                        AS pass_rate_pct
FROM STUDENT_PERFORMANCE
GROUP BY
    CASE
        WHEN attendance_percentage < 60  THEN '1. Critical (<60%)'
        WHEN attendance_percentage < 75  THEN '2. Low (60% - 74.9%)'
        WHEN attendance_percentage < 85  THEN '3. Moderate (75% - 84.9%)'
        ELSE '4. High (>=85%)'
    END
ORDER BY attendance_band;

-- 9. Low Attendance Students (<75%) Requiring Immediate Intervention
SELECT
    student_id,
    student_name,
    class_name,
    attendance_percentage,
    overall_percentage,
    failed_subjects,
    pass_fail_status,
    grade
FROM STUDENT_PERFORMANCE
WHERE is_low_attendance = 'Y'
ORDER BY attendance_percentage ASC, overall_percentage ASC;

-- 10. Gender-Wise Performance Summary
SELECT
    gender,
    COUNT(*)                                                                 AS student_count,
    ROUND(AVG(overall_percentage), 2)                                        AS avg_marks_pct,
    ROUND(AVG(attendance_percentage), 2)                                     AS avg_attendance_pct,
    ROUND(
        SUM(CASE WHEN pass_fail_status = 'Pass' THEN 1 ELSE 0 END) * 100.0
        / COUNT(*), 2
    )                                                                        AS pass_rate_pct
FROM STUDENT_PERFORMANCE
GROUP BY gender
ORDER BY avg_marks_pct DESC;
