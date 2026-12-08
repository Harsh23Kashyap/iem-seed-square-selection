"""Clean rerun of the sealed runner on the first N cohort images (time box), into a new folder.

Usage: python -B scripts/rerun_subset.py <out_dir> <n>
Uses the sealed run_extension.main unchanged; only COHORT_N is lowered in memory.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_extension  # noqa: E402

out, n = sys.argv[1], int(sys.argv[2])
run_extension.COHORT_N = n
run_extension.main([out])
