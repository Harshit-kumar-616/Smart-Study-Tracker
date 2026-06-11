"""
utils/file_handler.py - Data persistence layer for Smart Study Tracker.


"""

import csv
import os
import logging
from config import DATA_FILE, CSV_HEADERS, DATA_DIR
from utils.exceptions import DataFileNotFoundError
from utils.decorators import timer

logger = logging.getLogger(__name__)

def ensure_data_dir():
    """Ensures that the data directory and file exist with correct headers."""
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
        logger.info(f"Created data directory: {DATA_DIR}")
    
    # If file doesn't exist OR is empty, initialize it with headers
    if not os.path.exists(DATA_FILE) or os.path.getsize(DATA_FILE) == 0:
        with open(DATA_FILE, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(CSV_HEADERS)
        logger.info(f"Initialized data file with headers: {DATA_FILE}")

@timer
def append_to_csv(data_dict):
    """
    Appends a single study session record to the CSV file.
    
    """
    ensure_data_dir()
    
    try:
        with open(DATA_FILE, 'a', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=CSV_HEADERS)
            writer.writerow(data_dict)
    except Exception as e:
        logger.error(f"Failed to write to CSV: {e}")
        raise

def read_sessions_generator():
    """
    Generator function to yield rows from the CSV one at a time.
    
        """
    if not os.path.exists(DATA_FILE):
        logger.warning(f"Data file not found at {DATA_FILE}")
        return # Yields nothing

    with open(DATA_FILE, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            yield row
