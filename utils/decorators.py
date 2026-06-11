"""
utils/decorators.py - Reusable decorators for the Smart Study Tracker.

Decorators are used here to apply cross-cutting concerns (logging, timing)
"""

import time
import logging
import functools

logger = logging.getLogger(__name__)


def log_call(func):
    """
    Decorator: logs entry/exit of any function it wraps.
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        logger.info("→ Calling %s()", func.__name__)
        try:
            result = func(*args, **kwargs)
            logger.info("✓ %s() completed successfully", func.__name__)
            return result
        except Exception as exc:
            logger.error("✗ %s() raised %s: %s", func.__name__, type(exc).__name__, exc)
            raise
    return wrapper


def timer(func):
    """
    Decorator: measures and logs the wall-clock execution time of a function.
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = time.perf_counter() - start
        logger.debug("%s() took %.4f s", func.__name__, elapsed)
        return result
    return wrapper


def validate_session(func):
    """
    Decorator: catches InvalidSessionDataError at the call boundary and
    re-raises with a user-friendly prefix message.
    """
    from utils.exceptions import InvalidSessionDataError

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except InvalidSessionDataError as exc:
            logger.warning("Validation failed — %s", exc)
            raise
    return wrapper
