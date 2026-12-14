"""Phase 2: Reproducible synthetic dataset generator with realistic anomalies."""

from __future__ import annotations

import numpy as np
import pandas as pd

from config import (
    CLASSES,
    DATA_RAW_DIR,
    DEFAULT_WORKING_DAYS,
    ENROLLMENT_YEARS,
    MAX_MARKS_PER_SUBJECT,
    NUM_STUDENTS,
    RANDOM_SEED,
    SUBJECTS,
)

FIRST_NAMES_MALE = [
    "Aarav", "Vivaan", "Aditya", "Vihaan", "Arjun", "Sai", "Reyansh", "Ayaan",
    "Krishna", "Ishaan", "Shaurya", "Atharv", "Advik", "Pranav", "Kabir",
    "Rohan", "Karthik", "Nikhil", "Siddharth", "Rahul", "Dev", "Varun",
    "Manish", "Harsh", "Yash", "Tejas", "Kunal", "Anirudh", "Gaurav", "Rishabh",
]

FIRST_NAMES_FEMALE = [
    "Aadhya", "Ananya", "Diya", "Pari", "Saanvi", "Aarohi", "Myra", "Anika",
    "Navya", "Ira", "Kavya", "Riya", "Sneha", "Pooja", "Neha", "Shruti",
    "Tanvi", "Meera", "Nandini", "Ishita", "Priya", "Aditi", "Khushi", "Simran",
    "Sakshi", "Kritika", "Divya", "Bhavna", "Swati", "Akshara",
]

LAST_NAMES = [
    "Sharma", "Verma", "Patel", "Reddy", "Nair", "Iyer", "Gupta", "Singh",
    "Kumar", "Joshi", "Kulkarni", "Mehta", "Desai", "Chopra", "Bhat",
    "Rao", "Mishra", "Pandey", "Chauhan", "Malhotra", "Bose", "Das",
    "Agarwal", "Banerjee", "Menon", "Saxena", "Tiwari", "Kapoor",
]


def ensure_raw_dir() -> None:
    """Ensure the raw data directory exists."""
    DATA_RAW_DIR.mkdir(parents=True, exist_ok=True)


def generate_students(rng: np.random.Generator) -> pd.DataFrame:
    """Generate clean student master records before injecting controlled anomalies."""
    rows = []
    used_names = set()
    for idx in range(NUM_STUDENTS):
        student_id = f"STU{1001 + idx}"
        gender = rng.choice(["Male", "Female"], p=[0.54, 0.46])
        first_pool = FIRST_NAMES_MALE if gender == "Male" else FIRST_NAMES_FEMALE

        # Generate distinct full names where possible
        for _ in range(25):
            name = f"{rng.choice(first_pool)} {rng.choice(LAST_NAMES)}"
            if name not in used_names:
                used_names.add(name)
                break

        class_name = CLASSES[idx % len(CLASSES)]
        enrollment_year = int(rng.choice(ENROLLMENT_YEARS, p=[0.35, 0.40, 0.25]))
        rows.append(
            {
                "student_id": student_id,
                "student_name": name,
                "gender": str(gender),
                "class_name": class_name,
                "enrollment_year": enrollment_year,
            }
        )
    return pd.DataFrame(rows)


def generate_attendance_and_marks(
    students_df: pd.DataFrame, rng: np.random.Generator
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Generate correlated attendance and subject marks for every student."""
    attendance_rows = []
    marks_rows = []

    subject_difficulty = {
        "Machine Learning": -2.5,
        "Database Management Systems": 1.5,
        "Python Programming": 3.5,
        "Data Structures & Algorithms": -4.0,
        "Linear Algebra & Statistics": -3.0,
        "Operating Systems": 0.5,
    }

    for i, row in students_df.iterrows():
        sid = row["student_id"]
        # Latent academic engagement drives both attendance and marks
        tier = rng.choice(["high", "medium", "low"], p=[0.32, 0.50, 0.18])
        if tier == "high":
            att_rate = float(np.clip(rng.normal(0.91, 0.05), 0.76, 0.99))
            base_ability = float(np.clip(rng.normal(84, 7), 65, 98))
        elif tier == "medium":
            att_rate = float(np.clip(rng.normal(0.80, 0.07), 0.62, 0.95))
            base_ability = float(np.clip(rng.normal(66, 9), 42, 86))
        else:
            att_rate = float(np.clip(rng.normal(0.62, 0.10), 0.35, 0.80))
            base_ability = float(np.clip(rng.normal(42, 11), 18, 68))

        total_days = DEFAULT_WORKING_DAYS
        present_days = int(round(total_days * att_rate))
        absent_days = total_days - present_days

        attendance_rows.append(
            {
                "student_id": sid,
                "total_working_days": total_days,
                "present_days": present_days,
                "absent_days": absent_days,
            }
        )

        # Class-level minor offset to create realistic class-wise variations
        class_offset = {
            "CSE-AIML-A": 2.5,
            "CSE-AIML-B": 0.5,
            "CSE-DS-A": 1.2,
            "CSE-CS-A": -1.5,
        }.get(row["class_name"], 0.0)

        for subj in SUBJECTS:
            # Blend base ability with attendance effect and subject difficulty
            att_bonus = (att_rate - 0.75) * 20.0
            raw_score = (
                base_ability
                + att_bonus
                + subject_difficulty[subj]
                + class_offset
                + rng.normal(0, 6.5)
            )
            marks_obtained = int(round(np.clip(raw_score, 12, MAX_MARKS_PER_SUBJECT)))
            exam_status = "Present"
            # Occasional legitimate exam absence for very low attendance students
            if att_rate < 0.50 and rng.random() < 0.08:
                marks_obtained = 0
                exam_status = "Absent"

            marks_rows.append(
                {
                    "student_id": sid,
                    "subject_name": subj,
                    "marks_obtained": marks_obtained,
                    "maximum_marks": MAX_MARKS_PER_SUBJECT,
                    "exam_status": exam_status,
                }
            )

    return pd.DataFrame(attendance_rows), pd.DataFrame(marks_rows)


def inject_realistic_anomalies(
    students_df: pd.DataFrame,
    marks_df: pd.DataFrame,
    attendance_df: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Inject controlled duplicates, missing values, and invalid records for cleaning."""
    s_df = students_df.copy()
    m_df = marks_df.copy()
    a_df = attendance_df.copy()

    # 1. Missing values in students.csv
    s_df.loc[4, "gender"] = np.nan
    s_df.loc[19, "enrollment_year"] = np.nan
    s_df.loc[52, "gender"] = "  "  # whitespace-only string

    # 2. Duplicate rows in students.csv (2 exact + 1 near duplicate)
    dup_students = pd.DataFrame(
        [
            s_df.iloc[2].to_dict(),
            s_df.iloc[15].to_dict(),
            {
                "student_id": s_df.iloc[30]["student_id"],
                "student_name": s_df.iloc[30]["student_name"],
                "gender": s_df.iloc[30]["gender"],
                "class_name": s_df.iloc[30]["class_name"],
                "enrollment_year": s_df.iloc[30]["enrollment_year"],
            },
        ]
    )
    s_df = pd.concat([s_df, dup_students], ignore_index=True)

    # 3. Missing and invalid values in marks.csv
    # Missing marks_obtained (NaN)
    m_df.loc[10, "marks_obtained"] = np.nan
    m_df.loc[85, "marks_obtained"] = np.nan
    m_df.loc[210, "exam_status"] = np.nan
    # Marks out of range (> maximum_marks and < 0)
    m_df.loc[25, "marks_obtained"] = 112
    m_df.loc[140, "marks_obtained"] = -8
    m_df.loc[315, "marks_obtained"] = 105
    # Invalid maximum_marks
    m_df.loc[402, "maximum_marks"] = 0

    # Duplicate marks rows
    dup_marks = m_df.iloc[[5, 44, 120, 260]].copy()
    m_df = pd.concat([m_df, dup_marks], ignore_index=True)

    # Orphan student_id in marks.csv (referential integrity anomaly)
    orphan_mark = pd.DataFrame(
        [
            {
                "student_id": "STU9999",
                "subject_name": "Machine Learning",
                "marks_obtained": 78,
                "maximum_marks": 100,
                "exam_status": "Present",
            }
        ]
    )
    m_df = pd.concat([m_df, orphan_mark], ignore_index=True)

    # 4. Missing, inconsistent, and invalid values in attendance.csv
    # Missing present_days / absent_days (recoverable from total_working_days)
    a_df.loc[7, "present_days"] = np.nan
    a_df.loc[33, "absent_days"] = np.nan
    # Invalid: present_days > total_working_days
    a_df.loc[14, "present_days"] = 195
    a_df.loc[14, "absent_days"] = 10
    # Invalid: negative absent_days
    a_df.loc[61, "absent_days"] = -5
    # Inconsistent sum: present + absent != total_working_days
    a_df.loc[92, "present_days"] = 140
    a_df.loc[92, "absent_days"] = 20

    # Duplicate attendance rows
    dup_att = a_df.iloc[[11, 77]].copy()
    a_df = pd.concat([a_df, dup_att], ignore_index=True)

    return s_df, m_df, a_df


def main() -> dict[str, int]:
    """Generate all raw CSV datasets and return row counts."""
    ensure_raw_dir()
    rng = np.random.default_rng(RANDOM_SEED)

    clean_students = generate_students(rng)
    clean_attendance, clean_marks = generate_attendance_and_marks(clean_students, rng)
    raw_students, raw_marks, raw_attendance = inject_realistic_anomalies(
        clean_students, clean_marks, clean_attendance
    )

    raw_students.to_csv(DATA_RAW_DIR / "students.csv", index=False)
    raw_marks.to_csv(DATA_RAW_DIR / "marks.csv", index=False)
    raw_attendance.to_csv(DATA_RAW_DIR / "attendance.csv", index=False)

    summary = {
        "students_raw_rows": len(raw_students),
        "marks_raw_rows": len(raw_marks),
        "attendance_raw_rows": len(raw_attendance),
    }
    print(f"Generated raw datasets in {DATA_RAW_DIR}: {summary}")
    return summary


if __name__ == "__main__":
    main()
