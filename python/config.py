"""Central configuration for the Student Performance and Attendance Dashboard pipeline."""

from __future__ import annotations

import os
import tempfile
from pathlib import Path

# Project directory paths
PYTHON_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = PYTHON_DIR.parent

DATA_RAW_DIR = PROJECT_ROOT / "data" / "raw"
DATA_PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
SQL_DIR = PROJECT_ROOT / "sql"
REPORTS_DIR = PROJECT_ROOT / "reports"
CHARTS_DIR = REPORTS_DIR / "charts"
SCREENSHOTS_DIR = PROJECT_ROOT / "screenshots"
DIAGRAMS_DIR = PROJECT_ROOT / "diagrams"
POWERBI_DIR = PROJECT_ROOT / "powerbi"
NOTEBOOKS_DIR = PROJECT_ROOT / "notebooks"
DOCUMENTATION_DIR = PROJECT_ROOT / "documentation"

# Configure Matplotlib cache directory to a writable temp folder before import
MPL_CACHE_DIR = Path(tempfile.gettempdir()) / "spad_mpl_cache"
MPL_CACHE_DIR.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(MPL_CACHE_DIR))

# Reproducibility
RANDOM_SEED = 42

# Dataset parameters
NUM_STUDENTS = 120
CLASSES = ["CSE-AIML-A", "CSE-AIML-B", "CSE-DS-A", "CSE-CS-A"]
ENROLLMENT_YEARS = [2023, 2024, 2025]
SUBJECTS = [
    "Machine Learning",
    "Database Management Systems",
    "Python Programming",
    "Data Structures & Algorithms",
    "Linear Algebra & Statistics",
    "Operating Systems",
]
MAX_MARKS_PER_SUBJECT = 100
DEFAULT_WORKING_DAYS = 180

# Academic & attendance business rules
PASS_SUBJECT_MIN_PCT = 40.0
PASS_OVERALL_MIN_PCT = 40.0
LOW_ATTENDANCE_THRESHOLD = 75.0
TOPPER_MIN_PCT = 85.0
TOP_N_STUDENTS = 10

GRADE_THRESHOLDS = [
    (90.0, "O"),   # Outstanding
    (80.0, "A+"),  # Excellent
    (70.0, "A"),   # Very Good
    (60.0, "B+"),  # Good
    (50.0, "B"),   # Above Average
    (40.0, "C"),   # Pass
    (0.0, "F"),    # Fail
]

# Visual styling palette
PALETTE = {
    "primary": "#1E3A5F",
    "secondary": "#2E86AB",
    "accent": "#F18F01",
    "success": "#2A9D8F",
    "warning": "#E9C46A",
    "danger": "#E76F51",
    "neutral": "#6C757D",
    "bg": "#F8FAFC",
}
