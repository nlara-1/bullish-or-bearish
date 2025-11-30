"""
Configuration settings for the market sentiment scraper.
"""

import os

# Project root directory
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))

# Data directories
DATA_DIR = os.path.join(PROJECT_ROOT, 'data')
RAW_DATA_DIR = os.path.join(DATA_DIR, 'raw')
PROCESSED_DATA_DIR = os.path.join(DATA_DIR, 'processed')

# User agent for web scraping
USER_AGENT = (
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
    '(KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
)

# News sources configuration
NEWS_SOURCES = [
    {
        'name': 'yahoo_finance',
        'enabled': True,
        'max_articles': 20
    },
    # Add more sources here as they are implemented
    # {
    #     'name': 'marketwatch',
    #     'enabled': False,
    #     'max_articles': 20
    # },
]

# Sentiment analysis configuration
# Options: 'keyword' or 'finbert'
SENTIMENT_MODEL = 'keyword'

# Keyword model settings
KEYWORD_NEUTRAL_THRESHOLD = 0.15

# FinBERT model settings (if using FinBERT)
FINBERT_MODEL_NAME = 'ProsusAI/finbert'

# Aggregation settings
# Thresholds for overall market sentiment classification
OVERALL_BULLISH_THRESHOLD = 0.2
OVERALL_BEARISH_THRESHOLD = -0.2

# Output settings
OUTPUT_TIMESTAMP_FORMAT = '%Y%m%d_%H%M%S'
CSV_FILENAME_TEMPLATE = 'sentiment_{timestamp}.csv'
JSON_FILENAME_TEMPLATE = 'summary_{timestamp}.json'

# Scraping behavior
REQUEST_DELAY_SECONDS = 1  # Delay between requests to be respectful
REQUEST_TIMEOUT_SECONDS = 10
