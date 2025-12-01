import logging
import sys
from datetime import datetime
from typing import Any
import json


def setup_logger(name: str = "excelgen_pro") -> logging.Logger:
    """Setup structured logging"""
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.DEBUG)
    
    # Formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    console_handler.setFormatter(formatter)
    
    logger.addHandler(console_handler)
    
    return logger


# Create default logger instance
logger = setup_logger()


def log_api_request(method: str, path: str, user_id: str = None, **kwargs):
    """Log API request"""
    log_data = {
        "type": "api_request",
        "method": method,
        "path": path,
        "timestamp": datetime.utcnow().isoformat(),
        "user_id": user_id
    }
    log_data.update(kwargs)
    logger.info(json.dumps(log_data))


def log_api_response(method: str, path: str, status_code: int, user_id: str = None, **kwargs):
    """Log API response"""
    log_data = {
        "type": "api_response",
        "method": method,
        "path": path,
        "status_code": status_code,
        "timestamp": datetime.utcnow().isoformat(),
        "user_id": user_id
    }
    log_data.update(kwargs)
    logger.info(json.dumps(log_data))


def log_error(error: Exception, context: dict = None):
    """Log error with stack trace"""
    log_data = {
        "type": "error",
        "error_type": type(error).__name__,
        "error_message": str(error),
        "timestamp": datetime.utcnow().isoformat()
    }
    if context:
        log_data.update(context)
    logger.error(json.dumps(log_data), exc_info=True)

