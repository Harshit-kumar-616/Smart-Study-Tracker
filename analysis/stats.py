"""
analysis/stats.py - Data Analysis module using Pandas.

Handles complex grouping and aggregation tasks. 
Using Pandas is much cleaner than hand-rolling logic for these operations.
"""

import pandas as pd
import logging
from config import DATA_FILE
from utils.exceptions import EmptyDatasetError, DataFileNotFoundError
import os

logger = logging.getLogger(__name__)

class StudyAnalyzer:
    def __init__(self):
        self.df = None

    def _load_data(self):
        """Internal helper to load CSV into DataFrame."""
        if not os.path.exists(DATA_FILE) or os.path.getsize(DATA_FILE) == 0:
             raise DataFileNotFoundError()
        
        try:
            self.df = pd.read_csv(DATA_FILE)
        except pd.errors.EmptyDataError:
            raise EmptyDatasetError("No study data available yet.")
        
        if self.df.empty:
            raise EmptyDatasetError("No study data available yet.")
            
        # Ensure correct types
        self.df['duration_minutes'] = pd.to_numeric(self.df['duration_minutes'])
        self.df['timestamp'] = pd.to_datetime(self.df['timestamp'])
        return self.df

    def get_summary_stats(self):
        """
        Calculates high-level statistics.
        
        WHY: Demonstrates Pandas aggregation and descriptive statistics.
        """
        df = self._load_data()
        
        summary = {
            "total_hours": round(df['duration_minutes'].sum() / 60, 2),
            "session_count": len(df),
            "avg_duration": round(df['duration_minutes'].mean(), 1),
            "top_subject": df.groupby('subject')['duration_minutes'].sum().idxmax()
        }
        return summary

    def get_subject_distribution(self):
        """Groups data by subject to see where time is spent."""
        df = self._load_data()
        # Aggregation: sum duration by subject
        return df.groupby('subject')['duration_minutes'].sum()

    def get_productivity_data(self, target_daily_mins=120):
        """
        Calculates study time vs weighted target based on difficulty.
        """
        df = self._load_data()
        
        # Difficulty multipliers
        diff_weights = {'Hard': 1.3, 'Medium': 1.0, 'Easy': 0.7}
        
        # Calculate actual total minutes
        actual = df.groupby('subject')['duration_minutes'].sum()
        
        # Calculate weighted target per subject
        # We find the 'average' difficulty for each subject
        subject_diffs = df.groupby('subject')['difficulty'].last() # Use most recent difficulty
        
        num_days = df['timestamp'].dt.date.nunique()
        if num_days == 0: num_days = 1
        
        # Build the results
        prod_df = pd.DataFrame({'Actual': actual})
        
        def calculate_target(row):
            diff = subject_diffs[row.name]
            weight = diff_weights.get(diff, 1.0)
            return target_daily_mins * num_days * weight

        prod_df['Target'] = prod_df.apply(calculate_target, axis=1)
        prod_df['Gap'] = (prod_df['Target'] - prod_df['Actual']).clip(lower=0)
        
        return prod_df
