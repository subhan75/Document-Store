"""Utility functions for document store"""

import logging
from .config import settings


def get_logger(name: str):
    """Get a configured logger instance"""
    logging.basicConfig(
        level=settings.log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    return logging.getLogger(name)
