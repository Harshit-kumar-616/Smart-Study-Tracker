"""
main.py - Entry point for Smart Study Tracker.

"""

import logging
import tkinter as tk
from ui.app import StudyTrackerApp
from config import LOG_LEVEL

def setup_logging():
    """Configure basic console logging for the application."""
    numeric_level = getattr(logging, LOG_LEVEL.upper(), None)
    if not isinstance(numeric_level, int):
        numeric_level = logging.INFO
        
    logging.basicConfig(
        format='%(asctime)s | %(levelname)-8s | %(name)s | %(message)s',
        level=numeric_level,
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    logging.info("Starting Smart Study Tracker...")

def main():
    # 1. Setup cross-cutting concerns
    setup_logging()
    
    # 2. Initialize GUI root
    root = tk.Tk()
    
    # 3. Instantiate and run application
    app = StudyTrackerApp(root)
    
    # Start the event loop
    try:
        root.mainloop()
    except KeyboardInterrupt:
        logging.info("Application interrupted by user.")
    except Exception as e:
        logging.critical(f"Application crashed: {e}", exc_info=True)
    finally:
        logging.info("Smart Study Tracker closed.")

if __name__ == "__main__":
    main()
