"""
utils/exceptions.py - Custom exception hierarchy for Smart Study Tracker.


"""


class StudyTrackerError(Exception):
    """Root exception — catch this to handle any application error."""
    pass


class DataFileNotFoundError(StudyTrackerError):
    """Raised when the CSV data file does not exist on disk."""
    pass


class InvalidSessionDataError(StudyTrackerError):
    """Raised when a session's field values fail validation."""

    def __init__(self, field: str, reason: str):
        self.field = field
        self.reason = reason
        super().__init__(f"Invalid value for '{field}': {reason}")


class EmptyDatasetError(StudyTrackerError):
    """Raised when analysis is requested but the dataset is empty."""
    pass
