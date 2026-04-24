"""
Configuration Settings for Jumia Video Automation System
=========================================================
Centralized configuration to avoid magic numbers and hardcoded paths
"""

import os
from pathlib import Path

# Base directories
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / 'data'
OUTPUT_DIR = BASE_DIR / 'output'
VIDEOS_DIR = OUTPUT_DIR / 'videos'
PRODUCT_IMAGES_DIR = BASE_DIR / 'product_images'
FRAMES_DIR = BASE_DIR / 'final_video_frames'

# Database settings
DATABASE_PATH = DATA_DIR / 'products.db'
DB_TIMEOUT = 30  # seconds
DB_POOL_SIZE = 5  # connection pool size

# Web scraping settings
REQUEST_TIMEOUT = 15  # seconds
MAX_RETRIES = 3
RETRY_DELAY = 2  # seconds
USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'

# Rate limiting
RATE_LIMIT_MIN_DELAY = 1  # seconds
RATE_LIMIT_MAX_DELAY = 2  # seconds
RATE_LIMIT_MAX_PER_MINUTE = 15

# Image download settings
MAX_IMAGES_PER_PRODUCT = 4
MIN_IMAGES_REQUIRED = 3
IMAGE_DOWNLOAD_TIMEOUT = 10  # seconds
THREAD_POOL_MAX_WORKERS = 4

# Price validation
MAX_PRICE_LIMIT = 10000000  # 10 million KSh
MIN_PRICE_RANGE_DIFFERENCE = 100

# Video generation
VIDEO_FRAMERATE = '1/3'  # 3 seconds per frame
VIDEO_OUTPUT_FPS = 24
VIDEO_WIDTH = 1920
VIDEO_HEIGHT = 1080

# Fonts
FONT_TITLE_SIZE = 70
FONT_SUBTITLE_SIZE = 35
FONT_PRICE_SIZE = 80
FONT_SMALL_SIZE = 28
FONT_FALLBACK = 'arial.ttf'
FONT_BOLD_FALLBACK = 'arialbd.ttf'

# Product limits
DEFAULT_PRODUCT_LIMIT = 5
MIN_PRODUCTS_FOR_VIDEO = 3

# Logging
LOG_LEVEL = 'INFO'
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
LOG_FILE = BASE_DIR / 'jumia_automation.log'

# Dangerous SQL characters for validation
DANGEROUS_SQL_CHARS = [';', '--', '/*', '*/', 'DROP', 'DELETE', 'UPDATE', 'INSERT']

# Search validation
MIN_SEARCH_LENGTH = 2
MAX_SEARCH_LENGTH = 100

# Price suggestion defaults
DEFAULT_SUGGESTED_MIN = 1000
DEFAULT_SUGGESTED_MAX = 20000

# Category price guides (min, max)
CATEGORY_PRICE_GUIDES = {
    'phone': (5000, 50000),
    'laptop': (20000, 100000),
    'tv': (10000, 80000),
    'shoes': (1000, 10000),
    'shirt': (500, 5000),
    'skirt': (500, 5000),
    'dress': (800, 8000),
    'watch': (1000, 20000),
    'headphone': (500, 15000),
    'speaker': (1000, 30000)
}

# Ensure directories exist
def ensure_directories():
    """Create necessary directories if they don't exist"""
    for directory in [DATA_DIR, OUTPUT_DIR, VIDEOS_DIR, PRODUCT_IMAGES_DIR, FRAMES_DIR]:
        directory.mkdir(parents=True, exist_ok=True)
