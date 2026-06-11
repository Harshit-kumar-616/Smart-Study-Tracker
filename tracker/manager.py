"""
tracker/manager.py - Orchestrator for study sessions.

Acts as the bridge between UI/Main and the Data/Model layers.
"""

import logging
from tracker.session import StudySession
from utils.file_handler import append_to_csv, read_sessions_generator
from utils.decorators import log_call, validate_session

logger = logging.getLogger(__name__)

class SessionManager:
    """
    Manages the lifecycle of study sessions.
    """
    
    @log_call
    @validate_session
    def add_new_session(self, subject, duration, difficulty):
        """
        Creates, validates, and saves a new study session.
        
        """
        session = StudySession(subject, duration, difficulty)
        append_to_csv(session.to_dict())
        return session

    def get_all_sessions(self):
        """
        Returns a list of all sessions using the generator.
        
        """
        
        return [row for row in read_sessions_generator()]
