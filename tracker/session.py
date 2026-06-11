"""
tracker/session.py - The StudySession model.

Encapsulates data for a single study event and performs initial validation.
"""

from datetime import datetime
from utils.exceptions import InvalidSessionDataError
from config import DIFFICULTY_LEVELS

class StudySession:
    """
    Represents a single learning session.
    
    Validates input and ensures data integrity before the session is saved.
    """
    def __init__(self, subject: str, duration: int, difficulty: str, timestamp: str = None):
        if not subject or len(subject.strip()) == 0:
            raise InvalidSessionDataError("subject", "Subject cannot be empty")
        
        try:
            duration = int(duration)
            if duration <= 0:
                raise ValueError()
        except ValueError:
            raise InvalidSessionDataError("duration", "Must be a positive integer")
            
        if difficulty not in DIFFICULTY_LEVELS:
            raise InvalidSessionDataError("difficulty", f"Must be one of {DIFFICULTY_LEVELS}")
            
        self.subject = subject.strip()
        self.duration = duration
        self.difficulty = difficulty
        # Use provided timestamp or current time
        self.timestamp = timestamp or datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def to_dict(self):
        """Converts object back to dictionary format for CSV writing."""
        return {
            "subject": self.subject,
            "duration_minutes": self.duration,
            "difficulty": self.difficulty,
            "timestamp": self.timestamp
        }

    def __repr__(self):
        return f"StudySession({self.subject}, {self.duration}m, {self.difficulty})"
