# Step-by-Step Power BI Desktop Assembly Guide

> **Note:** Microsoft Store Power BI Desktop (`PBIDesktopStore.exe`) is installed on the host, but Store app execution is blocked from the automated terminal sandbox (`The file cannot be accessed by the system`) and Power BI Desktop provides no headless CLI API to generate `.pbix` binaries. Follow the exact steps below in Power BI Desktop to save `Student_Performance_Dashboard.pbix`.

## Step 1: Load Data Into Power BI Desktop
1. Open **Power BI Desktop** -> click **Get data** -> **Text/CSV**.
2. Import these files from `data/processed/`:
   - `student_performance_summary.csv`
   - `marks_clean.csv`
   - `attendance_clean.csv`
3. Open **Transform data** -> **New Source** -> **Blank Query** -> **Advanced Editor**, paste Query 5 (`Dim_Grade`) from `powerbi/power_query_m_scripts.m`, and rename it `Dim_Grade`.
4. Click **Close & Apply**.

## Step 2: Configure Relationships & Theme
1. Go to **Model view** and verify relationships match `powerbi/data_model_documentation.md`:
   - `student_performance_summary[student_id]` (1) -> `marks_clean[student_id]` (*)
   - `Dim_Grade[grade]` (1) -> `student_performance_summary[grade]` (*)
2. In **Data view**, select `Dim_Grade[grade]` -> **Sort by column** -> `grade_sort_order`.
3. Go to **View** -> **Themes** -> **Browse for themes** -> select `powerbi/theme_college_analytics.json`.
4. Click **Enter data** -> create an empty table named `_Measures` -> create all measures from `powerbi/dax_measures.dax`.

## Step 3: Build the 4 Report Pages

### Common Header & Slicers (All 4 Pages)
Add a header banner ("Student Performance & Attendance Dashboard") and 4 synchronized horizontal slicers across the top:
- `student_performance_summary[class_name]` (Dropdown/Tile)
- `marks_clean[subject_name]` (Dropdown)
- `student_performance_summary[gender]` (Tile)
- `Dim_Grade[grade]` (Dropdown)

### Page 1: Executive Overview
- **Top Row (6 KPI Cards):**
  1. `Total Students`
  2. `Average Marks %`
  3. `Average Attendance %`
  4. `Pass Percentage`
  5. `Number of Toppers`
  6. `Low Attendance Count`
- **Middle Left:** Clustered Bar Chart — *Top 10 Students* (Y: `student_name`, X: `overall_percentage`, Top N filter = Top 10 by `overall_percentage`)
- **Middle Right:** Clustered Column Chart — *Class-Wise Performance* (X: `class_name`, Y: `Average Marks %` & `Average Attendance %`)
- **Bottom Left:** Donut Chart — *Pass vs Fail Share* (Legend: `pass_fail_status`, Values: `Total Students`)
- **Bottom Right:** Column Chart — *Grade Distribution* (X: `Dim_Grade[grade]`, Y: `Total Students`)

### Page 2: Academic Performance
- **Clustered Bar Chart:** *Subject-Wise Average Marks* (`marks_clean[subject_name]` vs `Subject Average Marks`, sorted descending)
- **Clustered Column Chart:** *Subject-Wise Pass Rate %* (`marks_clean[subject_name]` vs `Subject Pass Rate %`)
- **Bar Chart:** *Top 10 Academic Performers* (with `Student Tooltip Summary` in Tooltips)
- **Matrix Visual:** *Class × Subject Marks Heatmap* (Rows: `class_name`, Columns: `subject_name`, Values: `Subject Average Marks`, Conditional Background Color)

### Page 3: Attendance Analysis
- **KPI Cards:** `Average Attendance %`, `Low Attendance Count`, `Avg Marks (Adequate Attendance >=75%)`, `Avg Marks (Low Attendance <75%)`
- **Scatter Chart:** *Attendance vs Academic Performance* (X: `attendance_percentage`, Y: `overall_percentage`, Details: `student_id`, Legend: `pass_fail_status`, Play/Trend Line ON, Constant Line at X = 75)
- **Bar/Column Chart:** *Attendance Status Distribution* (`attendance_status` vs `Total Students`)
- **Table Visual:** *Low Attendance Alert List (<75%)* filtered to `is_low_attendance = TRUE`, sorted ascending by `attendance_percentage`, with conditional formatting using `Attendance Risk Color`

### Page 4: Student Details
- **Full Interactive Table:**
  - Columns: `student_rank`, `student_id`, `student_name`, `class_name`, `gender`, `overall_percentage`, `attendance_percentage`, `grade`, `pass_fail_status`, `failed_subjects`, `attendance_status`
  - Enable conditional formatting icons/colors on `pass_fail_status` (`Pass Fail Badge Color`) and data bars on `overall_percentage` & `attendance_percentage`.
  - Add `Student Tooltip Summary` as a custom report tooltip.

## Step 4: Save Final File
Save as `Student-Performance-Attendance-Dashboard/powerbi/Student_Performance_Dashboard.pbix`.
