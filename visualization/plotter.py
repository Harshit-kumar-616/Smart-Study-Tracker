"""
visualization/plotter.py - Chart generation module.

Uses Matplotlib to turn raw numbers into visual insights.
"""

import matplotlib.pyplot as plt
import logging
from analysis.stats import StudyAnalyzer

logger = logging.getLogger(__name__)

class StudyPlotter:
    def __init__(self):
        self.analyzer = StudyAnalyzer()

    def plot_subject_breakdown(self):
        """Generates a bar chart of time per subject."""
        try:
            data = self.analyzer.get_subject_distribution()
            
            plt.figure(figsize=(10, 6))
            data.plot(kind='bar', color='skyblue', edgecolor='navy')
            plt.title('Study Time Distribution by Subject')
            plt.xlabel('Subject')
            plt.ylabel('Total Minutes')
            plt.grid(axis='y', linestyle='--', alpha=0.7)
            plt.tight_layout()
            plt.show()
            
        except Exception as e:
            logger.error(f"Visualization failed: {e}")
            raise

    def plot_productivity_gap(self, target=120):
        """Shows how much more time is needed per subject to meet goals."""
        try:
            data = self.analyzer.get_productivity_data(target_daily_mins=target)
            
            # Sort by actual
            data = data.sort_values(by='Actual', ascending=False)
            
            plt.figure(figsize=(12, 7))
            ax = plt.gca()

            # Using built-in stacked plotting
            plot_df = data[['Actual', 'Gap']].rename(columns={'Actual': 'Already Studied', 'Gap': 'Time Still Needed'})
            plot_df.plot(kind='bar', stacked=True, color=['#27ae60', '#e74c3c'], ax=ax)
            
            # Base Target Line (for reference)
            plt.axhline(y=target, color='#2980b9', linestyle='--', linewidth=1, alpha=0.5, label='Base Target (Med)')
            
            # Add text labels for individual goals and values
            for i, (subject, row) in enumerate(data.iterrows()):
                final_goal = row['Target']
                actual = row['Actual']
                
                # Show the individual goal above the bar
                plt.text(i, final_goal + 5, f'Goal: {int(final_goal)}m', 
                         ha='center', va='bottom', fontsize=8, fontweight='bold', color='#34495e')
                
                # Optionally show actual time inside the bar
                if actual > 20: # only if bar is tall enough
                    plt.text(i, actual / 2, f'{int(actual)}m', ha='center', va='center', color='white', fontsize=8)

            plt.title('Productivity Gap Analysis (Progress vs Individual Weighted Targets)')
            plt.xlabel('Subject')
            plt.ylabel('Total Minutes')
            
            # Add logic explanation
            plt.text(0.5, -0.22, 'Note: Hard subjects (+30%) and Easy subjects (-30%) have adjusted goals.', 
                     ha='center', va='center', transform=ax.transAxes, fontsize=9, color='#7f8c8d', style='italic')
            
            plt.legend()
            plt.grid(axis='y', linestyle='--', alpha=0.2)
            plt.tight_layout()
            plt.show()
            
        except Exception as e:
            logger.error(f"Productivity analysis failed: {e}")
            raise
