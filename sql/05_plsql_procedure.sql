-- ============================================================================
-- File        : 05_plsql_procedure.sql
-- Project     : Student Performance and Attendance Dashboard
-- Description : Oracle PL/SQL function and procedures to calculate student
--               performance, assign grades, update pass/fail status, compute
--               rankings, flag low attendance, and refresh summary tables.
-- ============================================================================

SET DEFINE OFF;
SET SERVEROUTPUT ON;

-- ----------------------------------------------------------------------------
-- 1. Function: FN_CALCULATE_GRADE
--    Maps overall percentage + pass/fail status to institutional letter grade.
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION FN_CALCULATE_GRADE (
    p_percentage   IN NUMBER,
    p_pass_status  IN VARCHAR2
) RETURN VARCHAR2
IS
BEGIN
    IF p_pass_status = 'Fail' THEN
        RETURN 'F';
    ELSIF p_percentage >= 90 THEN
        RETURN 'O';
    ELSIF p_percentage >= 80 THEN
        RETURN 'A+';
    ELSIF p_percentage >= 70 THEN
        RETURN 'A';
    ELSIF p_percentage >= 60 THEN
        RETURN 'B+';
    ELSIF p_percentage >= 50 THEN
        RETURN 'B';
    ELSIF p_percentage >= 40 THEN
        RETURN 'C';
    ELSE
        RETURN 'F';
    END IF;
EXCEPTION
    WHEN OTHERS THEN
        RETURN 'F';
END FN_CALCULATE_GRADE;
/

-- ----------------------------------------------------------------------------
-- 2. Procedure: SP_REFRESH_STUDENT_PERFORMANCE
--    Calculates student marks, attendance %, pass/fail, grades, and rankings,
--    then atomically refreshes STUDENT_PERFORMANCE.
-- ----------------------------------------------------------------------------
CREATE OR REPLACE PROCEDURE SP_REFRESH_STUDENT_PERFORMANCE (
    p_low_att_threshold  IN NUMBER DEFAULT 75,
    p_pass_threshold     IN NUMBER DEFAULT 40,
    p_topper_threshold   IN NUMBER DEFAULT 85
)
IS
    v_total_students    NUMBER := 0;
    v_pass_count        NUMBER := 0;
    v_fail_count        NUMBER := 0;
    v_low_att_count     NUMBER := 0;
    v_topper_count      NUMBER := 0;

    -- Custom exception when source tables are empty
    e_no_source_data    EXCEPTION;
BEGIN
    SELECT COUNT(*) INTO v_total_students FROM STUDENTS;
    IF v_total_students = 0 THEN
        RAISE e_no_source_data;
    END IF;

    -- Clear existing summary before full deterministic refresh
    DELETE FROM STUDENT_PERFORMANCE;

    -- Aggregate, score, and rank using analytical SQL inside PL/SQL
    INSERT INTO STUDENT_PERFORMANCE (
        student_id,
        student_name,
        gender,
        class_name,
        enrollment_year,
        subjects_enrolled,
        total_marks_obtained,
        total_maximum_marks,
        overall_percentage,
        attendance_percentage,
        failed_subjects,
        grade,
        pass_fail_status,
        student_rank,
        dense_rank,
        class_rank,
        is_topper,
        is_low_attendance,
        attendance_status,
        last_refreshed
    )
    WITH base_metrics AS (
        SELECT
            s.student_id,
            s.student_name,
            s.gender,
            s.class_name,
            s.enrollment_year,
            COUNT(m.mark_id) AS subjects_enrolled,
            SUM(m.marks_obtained) AS total_marks_obtained,
            SUM(m.maximum_marks) AS total_maximum_marks,
            ROUND((SUM(m.marks_obtained) / NULLIF(SUM(m.maximum_marks), 0)) * 100, 2) AS overall_percentage,
            ROUND((a.present_days / NULLIF(a.total_working_days, 0)) * 100, 2) AS attendance_percentage,
            SUM(
                CASE
                    WHEN m.exam_status = 'Absent'
                      OR (m.marks_obtained / NULLIF(m.maximum_marks, 0)) * 100 < p_pass_threshold
                    THEN 1 ELSE 0
                END
            ) AS failed_subjects
        FROM STUDENTS s
        JOIN MARKS m      ON s.student_id = m.student_id
        JOIN ATTENDANCE a ON s.student_id = a.student_id
        GROUP BY
            s.student_id, s.student_name, s.gender, s.class_name,
            s.enrollment_year, a.present_days, a.total_working_days
    ),
    evaluated AS (
        SELECT
            bm.*,
            CASE
                WHEN bm.overall_percentage >= p_pass_threshold AND bm.failed_subjects = 0
                THEN 'Pass'
                ELSE 'Fail'
            END AS calc_pass_status
        FROM base_metrics bm
    )
    SELECT
        ev.student_id,
        ev.student_name,
        ev.gender,
        ev.class_name,
        ev.enrollment_year,
        ev.subjects_enrolled,
        ev.total_marks_obtained,
        ev.total_maximum_marks,
        ev.overall_percentage,
        ev.attendance_percentage,
        ev.failed_subjects,
        FN_CALCULATE_GRADE(ev.overall_percentage, ev.calc_pass_status) AS grade,
        ev.calc_pass_status AS pass_fail_status,
        RANK() OVER (
            ORDER BY ev.overall_percentage DESC, ev.total_marks_obtained DESC, ev.attendance_percentage DESC
        ) AS student_rank,
        DENSE_RANK() OVER (
            ORDER BY ev.overall_percentage DESC
        ) AS dense_rank,
        RANK() OVER (
            PARTITION BY ev.class_name
            ORDER BY ev.overall_percentage DESC, ev.total_marks_obtained DESC
        ) AS class_rank,
        CASE
            WHEN ev.overall_percentage >= p_topper_threshold AND ev.calc_pass_status = 'Pass'
            THEN 'Y' ELSE 'N'
        END AS is_topper,
        CASE
            WHEN ev.attendance_percentage < p_low_att_threshold
            THEN 'Y' ELSE 'N'
        END AS is_low_attendance,
        CASE
            WHEN ev.attendance_percentage < p_low_att_threshold THEN 'Low (<75%)'
            WHEN ev.attendance_percentage < 85 THEN 'Moderate (75-84%)'
            ELSE 'Good (>=85%)'
        END AS attendance_status,
        CURRENT_TIMESTAMP
    FROM evaluated ev;

    -- Collect summary statistics for audit output
    SELECT
        COUNT(*),
        NVL(SUM(CASE WHEN pass_fail_status = 'Pass' THEN 1 ELSE 0 END), 0),
        NVL(SUM(CASE WHEN pass_fail_status = 'Fail' THEN 1 ELSE 0 END), 0),
        NVL(SUM(CASE WHEN is_low_attendance = 'Y' THEN 1 ELSE 0 END), 0),
        NVL(SUM(CASE WHEN is_topper = 'Y' THEN 1 ELSE 0 END), 0)
    INTO
        v_total_students, v_pass_count, v_fail_count, v_low_att_count, v_topper_count
    FROM STUDENT_PERFORMANCE;

    COMMIT;

    DBMS_OUTPUT.PUT_LINE('==========================================================');
    DBMS_OUTPUT.PUT_LINE('STUDENT_PERFORMANCE Refresh Completed Successfully');
    DBMS_OUTPUT.PUT_LINE('Total Students Processed : ' || v_total_students);
    DBMS_OUTPUT.PUT_LINE('Passed / Failed          : ' || v_pass_count || ' / ' || v_fail_count);
    DBMS_OUTPUT.PUT_LINE('Academic Toppers         : ' || v_topper_count);
    DBMS_OUTPUT.PUT_LINE('Low Attendance (<' || p_low_att_threshold || '%)    : ' || v_low_att_count);
    DBMS_OUTPUT.PUT_LINE('==========================================================');

EXCEPTION
    WHEN e_no_source_data THEN
        ROLLBACK;
        DBMS_OUTPUT.PUT_LINE('ERROR: STUDENTS table is empty. Load source data before refreshing.');
    WHEN NO_DATA_FOUND THEN
        ROLLBACK;
        DBMS_OUTPUT.PUT_LINE('ERROR: Required student/marks/attendance records were not found.');
    WHEN VALUE_ERROR THEN
        ROLLBACK;
        DBMS_OUTPUT.PUT_LINE('ERROR: Numeric or value conversion error during performance calculation.');
    WHEN OTHERS THEN
        ROLLBACK;
        DBMS_OUTPUT.PUT_LINE('UNEXPECTED ERROR [' || SQLCODE || ']: ' || SQLERRM);
        RAISE;
END SP_REFRESH_STUDENT_PERFORMANCE;
/

-- ----------------------------------------------------------------------------
-- 3. Procedure: SP_IDENTIFY_LOW_ATTENDANCE
--    Iterates through students below attendance threshold and prints alerts.
-- ----------------------------------------------------------------------------
CREATE OR REPLACE PROCEDURE SP_IDENTIFY_LOW_ATTENDANCE (
    p_threshold IN NUMBER DEFAULT 75
)
IS
    CURSOR c_low_att IS
        SELECT
            student_id,
            student_name,
            class_name,
            attendance_percentage,
            overall_percentage,
            pass_fail_status
        FROM STUDENT_PERFORMANCE
        WHERE attendance_percentage < p_threshold
        ORDER BY attendance_percentage ASC, overall_percentage ASC;

    v_count NUMBER := 0;
BEGIN
    IF p_threshold <= 0 OR p_threshold > 100 THEN
        RAISE_APPLICATION_ERROR(-20001, 'Attendance threshold must be between 1 and 100.');
    END IF;

    DBMS_OUTPUT.PUT_LINE('--- LOW ATTENDANCE ALERT REPORT (Threshold < ' || p_threshold || '%) ---');
    FOR rec IN c_low_att LOOP
        v_count := v_count + 1;
        DBMS_OUTPUT.PUT_LINE(
            LPAD(v_count, 3, '0') || '. ' ||
            RPAD(rec.student_id, 9) || ' | ' ||
            RPAD(rec.student_name, 22) || ' | ' ||
            RPAD(rec.class_name, 11) || ' | Att: ' ||
            TO_CHAR(rec.attendance_percentage, '990.00') || '% | Marks: ' ||
            TO_CHAR(rec.overall_percentage, '990.00') || '% | ' ||
            rec.pass_fail_status
        );
    END LOOP;

    IF v_count = 0 THEN
        DBMS_OUTPUT.PUT_LINE('No students found below ' || p_threshold || '% attendance.');
    ELSE
        DBMS_OUTPUT.PUT_LINE('Total Low-Attendance Students Flagged: ' || v_count);
    END IF;

EXCEPTION
    WHEN OTHERS THEN
        DBMS_OUTPUT.PUT_LINE('ERROR in SP_IDENTIFY_LOW_ATTENDANCE: ' || SQLERRM);
        RAISE;
END SP_IDENTIFY_LOW_ATTENDANCE;
/

-- ----------------------------------------------------------------------------
-- 4. Execution Block: Run Refresh and Low-Attendance Alert Procedures
-- ----------------------------------------------------------------------------
BEGIN
    SP_REFRESH_STUDENT_PERFORMANCE(
        p_low_att_threshold => 75,
        p_pass_threshold    => 40,
        p_topper_threshold  => 85
    );
    SP_IDENTIFY_LOW_ATTENDANCE(p_threshold => 75);
END;
/
