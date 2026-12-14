"""Master pipeline runner: executes data generation, cleaning, analysis, SQL sync, diagrams, and tests."""

from __future__ import annotations

import sys
import unittest

import data_analysis
import data_cleaning
import generate_datasets
import generate_diagrams
import generate_sql_inserts


def main() -> int:
    """Run all pipeline phases sequentially and verify with automated unit tests."""
    print("=" * 70)
    print("STUDENT PERFORMANCE AND ATTENDANCE DASHBOARD — FULL PIPELINE RUN")
    print("=" * 70)

    print("\n[1/6] Generating synthetic datasets (data/raw/)...")
    generate_datasets.main()

    print("\n[2/6] Running data cleaning, validation, and KPI calculation...")
    data_cleaning.main()

    print("\n[3/6] Running statistical analysis and generating visualizations...")
    data_analysis.main()

    print("\n[4/6] Synchronizing Oracle SQL insert script (sql/02_insert_data.sql)...")
    generate_sql_inserts.generate_inserts()

    print("\n[5/6] Rendering architecture, ER, and workflow diagrams...")
    generate_diagrams.main()

    print("\n[6/6] Running automated test suite (python/test_pipeline.py)...")
    suite = unittest.defaultTestLoader.discover(start_dir=".", pattern="test_*.py")
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    if not result.wasSuccessful():
        print("\nPIPELINE FAILED: One or more automated tests failed.")
        return 1

    print("\n" + "=" * 70)
    print("ALL PIPELINE STAGES AND AUTOMATED TESTS PASSED SUCCESSFULLY!")
    print("=" * 70)
    return 0


if __name__ == "__main__":
    sys.exit(main())
