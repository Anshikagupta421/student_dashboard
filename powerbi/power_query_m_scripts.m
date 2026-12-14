// ============================================================================
// File        : power_query_m_scripts.m
// Project     : Student Performance and Attendance Dashboard
// Description : Power Query M scripts for importing cleaned CSV datasets
//               into Power BI Desktop. Update 'ProjectBasePath' parameter
//               to your local project directory path if moved.
// ============================================================================

// --- Query 1: ProjectBasePath (Create a Text Parameter in Power Query named 'ProjectBasePath') ---
"C:\Users\Lenovo\Desktop\Student performance\Student-Performance-Attendance-Dashboard\data\processed\" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]

// --- Query 2: student_performance_summary ---
let
    Source = Csv.Document(
        File.Contents(ProjectBasePath & "student_performance_summary.csv"),
        [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    TypedTable = Table.TransformColumnTypes(PromotedHeaders, {
        {"student_id", type text},
        {"student_name", type text},
        {"gender", type text},
        {"class_name", type text},
        {"enrollment_year", Int64.Type},
        {"subjects_enrolled", Int64.Type},
        {"total_marks_obtained", Int64.Type},
        {"total_maximum_marks", Int64.Type},
        {"overall_percentage", type number},
        {"total_working_days", Int64.Type},
        {"present_days", Int64.Type},
        {"absent_days", Int64.Type},
        {"attendance_percentage", type number},
        {"is_low_attendance", type logical},
        {"attendance_status", type text},
        {"failed_subjects", Int64.Type},
        {"absent_exams", Int64.Type},
        {"pass_fail_status", type text},
        {"grade", type text},
        {"is_topper", type logical},
        {"student_rank", Int64.Type},
        {"dense_rank", Int64.Type},
        {"class_rank", Int64.Type},
        {"is_top_10", type logical}
    })
in
    TypedTable

// --- Query 3: marks_clean ---
let
    Source = Csv.Document(
        File.Contents(ProjectBasePath & "marks_clean.csv"),
        [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    TypedTable = Table.TransformColumnTypes(PromotedHeaders, {
        {"student_id", type text},
        {"subject_name", type text},
        {"marks_obtained", Int64.Type},
        {"maximum_marks", Int64.Type},
        {"exam_status", type text},
        {"data_quality_flag", type text},
        {"subject_percentage", type number},
        {"subject_pass_status", type text}
    })
in
    TypedTable

// --- Query 4: attendance_clean ---
let
    Source = Csv.Document(
        File.Contents(ProjectBasePath & "attendance_clean.csv"),
        [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    TypedTable = Table.TransformColumnTypes(PromotedHeaders, {
        {"student_id", type text},
        {"total_working_days", Int64.Type},
        {"present_days", Int64.Type},
        {"absent_days", Int64.Type},
        {"data_quality_flag", type text},
        {"attendance_percentage", type number},
        {"is_low_attendance", type logical},
        {"attendance_status", type text}
    })
in
    TypedTable

// --- Query 5: Dim_Grade (Custom Sort Order Dimension) ---
let
    Source = #table(
        type table [grade=text, grade_sort_order=Int64.Type, grade_label=text],
        {
            {"O",  1, "O (Outstanding: 90-100%)"},
            {"A+", 2, "A+ (Excellent: 80-89%)"},
            {"A",  3, "A (Very Good: 70-79%)"},
            {"B+", 4, "B+ (Good: 60-69%)"},
            {"B",  5, "B (Above Avg: 50-59%)"},
            {"C",  6, "C (Pass: 40-49%)"},
            {"F",  7, "F (Fail: <40% or Backlog)"}
        }
    )
in
    Source
