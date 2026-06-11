"""
config.py - Central configuration for Smart Study Tracker.


"""

import os

# ── Paths ────────────────────────────────────────────────────────────────────
BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
DATA_DIR   = os.path.join(BASE_DIR, "data")
DATA_FILE  = os.path.join(DATA_DIR, "study_data.csv")

# ── CSV Schema ───────────────────────────────────────────────────────────────
CSV_HEADERS = ["subject", "duration_minutes", "difficulty", "timestamp"]

# ── Difficulty Levels ────────────────────────────────────────────────────────
DIFFICULTY_LEVELS = ["Easy", "Medium", "Hard"]

# ── Chart output directory ───────────────────────────────────────────────────
CHART_DIR = os.path.join(BASE_DIR, "charts")

# ── Logging ──────────────────────────────────────────────────────────────────
LOG_LEVEL = "INFO"       # can be DEBUG, INFO, WARNING, ERROR
