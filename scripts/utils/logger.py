"""
Logging utility for Jumia Video Automation System
Provides centralized logging configuration
"""

import logging
from pathlib import Path
import sys

# Add parent directory to path for config import
sys.path.insert(0, str(Path(__file__).parent.parent))

from config import LOG_LEVEL, LOG_FORMAT, LOG_FILE

def setup_logger(name=__name__):
    """
    Set up and return a logger instance
    
    Args:
        name: Logger name (usually __name__)
    
    Returns:
        logging.Logger instance
    """
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, LOG_LEVEL))
    
    # Prevent duplicate handlers
    if logger.handlers:
        return logger
    
    # Create formatter
    formatter = logging.Formatter(LOG_FORMAT)
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(getattr(logging, LOG_LEVEL))
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # File handler
    try:
        file_handler = logging.FileHandler(LOG_FILE)
        file_handler.setLevel(getattr(logging, LOG_LEVEL))
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    except Exception as e:
        logger.warning(f"Could not create log file: {e}")
    
    return logger


def get_logger(name=__name__):
    """Get a logger instance with the given name"""
    return setup_logger(name)


# Example usage
if __name__ == "__main__":
    logger = get_logger("test")
    logger.info("Testing logger...")
    logger.debug("Debug message")
    logger.warning("Warning message")
    logger.error("Error message")
    print(f"\nLog file created at: {LOG_FILE}")
