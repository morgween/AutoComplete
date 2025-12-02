"""
Centralized logging configuration for the Sentence Autocomplete application.

This module provides a consistent logging setup across all components.
"""

import logging
import os
from datetime import datetime
from typing import Optional


def setup_logger(
    name: str,
    log_file: Optional[str] = None,
    level: int = logging.WARNING,
    console_output: bool = False
) -> logging.Logger:
    """
    set up a logger with file and optionally console output.

    args:
        name: logger name (typically __name__ of the calling module)
        log_file: path to log file (if None, uses default logs/app.log)
        level: logging level (default: INFO)
        console_output: whether to also log to console (default: False)

    returns:
        configured logger instance
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)

    # prevent duplicate handlers
    if logger.handlers:
        return logger

    # create logs directory if it doesn't exist
    if log_file is None:
        log_dir = 'logs'
        os.makedirs(log_dir, exist_ok=True)
        log_file = os.path.join(log_dir, 'app.log')
    else:
        log_dir = os.path.dirname(log_file)
        if log_dir:
            os.makedirs(log_dir, exist_ok=True)

    # file handler with detailed format
    file_handler = logging.FileHandler(log_file)
    file_handler.setLevel(level)
    file_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)

    # optional console handler with simpler format
    if console_output:
        console_handler = logging.StreamHandler()
        console_handler.setLevel(level)
        console_formatter = logging.Formatter(
            '%(levelname)s - %(name)s - %(message)s'
        )
        console_handler.setFormatter(console_formatter)
        logger.addHandler(console_handler)

    return logger


def log_function_call(logger: logging.Logger, func_name: str, **kwargs):
    """
    log a function call with its parameters.

    args:
        logger: logger instance
        func_name: name of the function being called
        **kwargs: function parameters to log
    """
    params_str = ', '.join(f'{k}={v}' for k, v in kwargs.items())
    logger.debug(f"Calling {func_name}({params_str})")


def log_performance(logger: logging.Logger, operation: str, duration: float, details: str = ""):
    """
    log performance metrics for an operation.

    args:
        logger: logger instance
        operation: name of the operation
        duration: duration in seconds
        details: additional details about the operation
    """
    msg = f"Performance: {operation} completed in {duration:.4f}s"
    if details:
        msg += f" - {details}"
    logger.debug(msg)


def log_error_with_context(logger: logging.Logger, error: Exception, context: str):
    """
    log an error with additional context.

    args:
        logger: logger instance
        error: the exception that occurred
        context: context description of where/why the error occurred
    """
    logger.error(
        f"{context}: {type(error).__name__}: {str(error)}", exc_info=True)


# session ID for tracking related log entries
SESSION_ID = datetime.now().strftime('%Y%m%d_%H%M%S')


def get_session_id() -> str:
    """get the current session ID."""
    return SESSION_ID
