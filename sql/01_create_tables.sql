-- ============================================================================
-- File        : 01_create_tables.sql
-- Project     : Student Performance and Attendance Dashboard
-- Database    : Oracle Database 12c / 19c / 21c+
-- Description : Creates normalized core tables, summary table, audit log,
--               primary/foreign keys, check constraints, and indexes.
-- ============================================================================

SET DEFINE OFF;

-- Safe cleanup of existing tables (ignores ORA-00942 if table does not exist)
BEGIN
    FOR t IN (
        SELECT table_name
        FROM user_tables
        WHERE table_name IN (
            'STUDENT_PERFORMANCE',
            'MARKS',
            'ATTENDANCE',
            'DATA_QUALITY_LOG',
            'STUDENTS'
        )
    ) LOOP
        EXECUTE IMMEDIATE 'DROP TABLE ' || t.table_name || ' CASCADE CONSTRAINTS PURGE';
    END LOOP;
END;
/

-- ----------------------------------------------------------------------------
-- 1. STUDENTS (Master Dimension Table)
-- ----------------------------------------------------------------------------
CREATE TABLE STUDENTS (
    student_id       VARCHAR2(15)   NOT NULL,
    student_name     VARCHAR2(100)  NOT NULL,
    gender           VARCHAR2(20)   NOT NULL,
    class_name       VARCHAR2(30)   NOT NULL,
    enrollment_year  NUMBER(4)      NOT NULL,
    created_at       TIMESTAMP      DEFAULT CURRENT_TIMESTAMP NOT NULL,
    CONSTRAINT pk_students PRIMARY KEY (student_id),
    CONSTRAINT chk_students_gender CHECK (gender IN ('Male', 'Female', 'Other', 'Not Specified')),
    CONSTRAINT chk_students_year CHECK (enrollment_year BETWEEN 2018 AND 2030)
);

-- ----------------------------------------------------------------------------
-- 2. MARKS (Subject-Level Fact Table)
-- ----------------------------------------------------------------------------
CREATE TABLE MARKS (
    mark_id            NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    student_id         VARCHAR2(15)   NOT NULL,
    subject_name       VARCHAR2(80)   NOT NULL,
    marks_obtained     NUMBER(5, 2)   NOT NULL,
    maximum_marks      NUMBER(5, 2)   DEFAULT 100 NOT NULL,
    exam_status        VARCHAR2(15)   NOT NULL,
    data_quality_flag  VARCHAR2(60)   DEFAULT 'Clean' NOT NULL,
    CONSTRAINT fk_marks_student FOREIGN KEY (student_id)
        REFERENCES STUDENTS (student_id) ON DELETE CASCADE,
    CONSTRAINT uq_marks_student_subject UNIQUE (student_id, subject_name),
    CONSTRAINT chk_marks_max CHECK (maximum_marks > 0),
    CONSTRAINT chk_marks_range CHECK (marks_obtained >= 0 AND marks_obtained <= maximum_marks),
    CONSTRAINT chk_marks_exam_status CHECK (exam_status IN ('Present', 'Absent'))
);

-- ----------------------------------------------------------------------------
-- 3. ATTENDANCE (Student-Level Attendance Fact Table)
-- ----------------------------------------------------------------------------
CREATE TABLE ATTENDANCE (
    attendance_id       NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    student_id          VARCHAR2(15)   NOT NULL,
    total_working_days  NUMBER(4)      NOT NULL,
    present_days        NUMBER(4)      NOT NULL,
    absent_days         NUMBER(4)      NOT NULL,
    data_quality_flag   VARCHAR2(60)   DEFAULT 'Clean' NOT NULL,
    CONSTRAINT fk_att_student FOREIGN KEY (student_id)
        REFERENCES STUDENTS (student_id) ON DELETE CASCADE,
    CONSTRAINT uq_att_student UNIQUE (student_id),
    CONSTRAINT chk_att_total_days CHECK (total_working_days > 0),
    CONSTRAINT chk_att_present_nonneg CHECK (present_days >= 0),
    CONSTRAINT chk_att_absent_nonneg CHECK (absent_days >= 0),
    CONSTRAINT chk_att_sum_balance CHECK (present_days + absent_days = total_working_days)
);

-- ----------------------------------------------------------------------------
-- 4. STUDENT_PERFORMANCE (Aggregated Analytical Summary Table)
--    Populated and refreshed by PL/SQL procedure SP_REFRESH_STUDENT_PERFORMANCE
-- ----------------------------------------------------------------------------
CREATE TABLE STUDENT_PERFORMANCE (
    student_id             VARCHAR2(15)   NOT NULL,
    student_name           VARCHAR2(100)  NOT NULL,
    gender                 VARCHAR2(20)   NOT NULL,
    class_name             VARCHAR2(30)   NOT NULL,
    enrollment_year        NUMBER(4)      NOT NULL,
    subjects_enrolled      NUMBER(2)      NOT NULL,
    total_marks_obtained   NUMBER(7, 2)   NOT NULL,
    total_maximum_marks    NUMBER(7, 2)   NOT NULL,
    overall_percentage     NUMBER(5, 2)   NOT NULL,
    attendance_percentage  NUMBER(5, 2)   NOT NULL,
    failed_subjects        NUMBER(2)      DEFAULT 0 NOT NULL,
    grade                  VARCHAR2(5)    NOT NULL,
    pass_fail_status       VARCHAR2(10)   NOT NULL,
    student_rank           NUMBER(5),
    dense_rank             NUMBER(5),
    class_rank             NUMBER(5),
    is_topper              CHAR(1)        DEFAULT 'N' NOT NULL,
    is_low_attendance      CHAR(1)        DEFAULT 'N' NOT NULL,
    attendance_status      VARCHAR2(25)   NOT NULL,
    last_refreshed         TIMESTAMP      DEFAULT CURRENT_TIMESTAMP NOT NULL,
    CONSTRAINT pk_student_perf PRIMARY KEY (student_id),
    CONSTRAINT fk_perf_student FOREIGN KEY (student_id)
        REFERENCES STUDENTS (student_id) ON DELETE CASCADE,
    CONSTRAINT chk_perf_grade CHECK (grade IN ('O', 'A+', 'A', 'B+', 'B', 'C', 'F')),
    CONSTRAINT chk_perf_status CHECK (pass_fail_status IN ('Pass', 'Fail')),
    CONSTRAINT chk_perf_topper CHECK (is_topper IN ('Y', 'N')),
    CONSTRAINT chk_perf_low_att CHECK (is_low_attendance IN ('Y', 'N'))
);

-- ----------------------------------------------------------------------------
-- 5. DATA_QUALITY_LOG (Audit Trail for Detected Cleaning Anomalies)
-- ----------------------------------------------------------------------------
CREATE TABLE DATA_QUALITY_LOG (
    log_id          NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    dataset_name    VARCHAR2(40)   NOT NULL,
    record_key      VARCHAR2(120)  NOT NULL,
    issue_type      VARCHAR2(120)  NOT NULL,
    severity        VARCHAR2(20)   NOT NULL,
    original_value  VARCHAR2(500),
    action_taken    VARCHAR2(500)  NOT NULL,
    logged_at       TIMESTAMP      DEFAULT CURRENT_TIMESTAMP NOT NULL
);

-- ----------------------------------------------------------------------------
-- 6. PERFORMANCE INDEXES
-- ----------------------------------------------------------------------------
CREATE INDEX idx_students_class ON STUDENTS (class_name);
CREATE INDEX idx_students_year  ON STUDENTS (enrollment_year);
CREATE INDEX idx_marks_student  ON MARKS (student_id);
CREATE INDEX idx_marks_subject  ON MARKS (subject_name);
CREATE INDEX idx_perf_class     ON STUDENT_PERFORMANCE (class_name, student_rank);
CREATE INDEX idx_perf_grade     ON STUDENT_PERFORMANCE (grade);
CREATE INDEX idx_perf_low_att   ON STUDENT_PERFORMANCE (is_low_attendance);

COMMIT;
