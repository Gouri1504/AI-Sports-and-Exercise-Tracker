"""
Logging utility
Centralized logging configuration and management
"""

import logging
import logging.config
from pathlib import Path
from typing import Optional

# Store loggers to avoid recreation
_loggers = {}


def setup_logger(name: Optional[str] = None, config: Optional[dict] = None) -> logging.Logger:
    """
    Set up and configure a logger.
    
    Args:
        name: Logger name. If None, returns root logger
        config: Optional logging configuration dict
        
    Returns:
        Configured logger instance
    """
    if config:
        logging.config.dictConfig(config)
    
    logger_name = name or __name__
    
    if logger_name in _loggers:
        return _loggers[logger_name]
    
    logger = logging.getLogger(logger_name)
    _loggers[logger_name] = logger
    
    return logger


def get_logger(name: str) -> logging.Logger:
    """
    Get an existing logger or create a new one.
    
    Args:
        name: Logger name
        
    Returns:
        Logger instance
    """
    if name in _loggers:
        return _loggers[name]
    
    logger = logging.getLogger(name)
    _loggers[name] = logger
    
    return logger


class LoggerMixin:
    """
    Mixin class to add logging capability to any class.
    
    Usage:
        class MyClass(LoggerMixin):
            def my_method(self):
                self.logger.info("Doing something")
    """
    
    @property
    def logger(self) -> logging.Logger:
        """Get logger for this class."""
        if not hasattr(self, '_logger'):
            self._logger = get_logger(self.__class__.__name__)
        return self._logger

