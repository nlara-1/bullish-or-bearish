# Market Sentiment Scraper

A Python-based tool that scrapes financial news headlines from multiple sources and analyzes market sentiment to determine whether the current mood is overall bullish, bearish, or neutral.

## Overview

This project collects financial news articles from various sources, applies sentiment analysis to each article, and aggregates the results to provide an overall market sentiment assessment. The tool is designed to be extensible, making it easy to add new news sources and swap between different sentiment analysis models.

## Features

- **Multi-source scraping**: Modular scraper architecture that supports multiple financial news sources
- **Flexible sentiment analysis**: Choose between keyword-based or FinBERT transformer models
- **Article-level insights**: Get sentiment scores for individual articles
- **Aggregated analysis**: Overall market sentiment with statistics
- **Data export**: Save results as CSV and JSON for further analysis
- **Extensible design**: Easy to add new scrapers and sentiment models

## Project Architecture

### Scrapers

The scraping system is built on an abstract base class that defines a standard interface:

- `scrapers/base_scraper.py`: Abstract base class using Python's `abc` module
- `scrapers/yahoo_finance.py`: Yahoo Finance news scraper implementation

All scrapers return a standardized article format with fields: `source`, `title`, `summary`, `url`, and `scraped_at`.

### Sentiment Analysis

Two sentiment analysis approaches are available:

1. **Keyword Model** (default): Simple rule-based model using financial keywords
   - Location: `sentiment/keyword_model.py`
   - Fast and lightweight
   - No external model downloads required

2. **FinBERT Model** (optional): Advanced transformer-based model
   - Location: `sentiment/finbert_model.py`
   - Uses ProsusAI/finbert from Hugging Face
   - More accurate but requires additional dependencies

Both models return a standardized format with `score` (float), `label` (bullish/bearish/neutral), and additional metadata.

### Aggregation

The `main.py` script orchestrates the entire pipeline:
1. Scrapes articles from all enabled sources
2. Applies sentiment analysis to each article
3. Creates a pandas DataFrame with all results
4. Aggregates sentiment across articles
5. Saves results and prints summary

## Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd market-sentiment-scraper
```

2. Create a virtual environment:
```bash
python -m venv venv
```

3. Activate the virtual environment:
```bash
# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

4. Install dependencies:
```bash
pip install -r requirements.txt
```

### Optional: FinBERT Model

To use the advanced FinBERT sentiment model, uncomment the following lines in `requirements.txt` and reinstall:
```
transformers>=4.30.0
torch>=2.0.0
```

Then update `config.py` to set:
```python
SENTIMENT_MODEL = 'finbert'
```

## Usage

### Basic Usage

Run the sentiment analysis:
```bash
python main.py
```

### Output

The script will:
1. Scrape articles from configured sources
2. Analyze sentiment for each article
3. Print a summary to the console
4. Save detailed results to `data/processed/`

### Example Output

```
Market Sentiment Scraper
============================================================

Initialized 1 scraper(s)
Using sentiment model: keyword

Scraping Yahoo Finance...
  Found 20 articles

Analyzing sentiment using keyword model...

Results saved:
  CSV: data/processed/sentiment_20240115_143022.csv
  JSON: data/processed/summary_20240115_143022.json

============================================================
MARKET SENTIMENT ANALYSIS RESULTS
============================================================

Overall market sentiment: BULLISH

Articles analyzed: 20
  Bullish: 12
  Bearish: 5
  Neutral: 3

Average sentiment score: 0.347
  (Range: -1.0 to +1.0, where positive = bullish)

============================================================
```

## Configuration

Edit `config.py` to customize:

- **News sources**: Enable/disable sources and set article limits
- **Sentiment model**: Choose between 'keyword' or 'finbert'
- **Thresholds**: Adjust sensitivity for sentiment classification
- **Output settings**: Customize file naming and formats

## Project Structure

```
market-sentiment-scraper/
│
├── README.md
├── requirements.txt
├── config.py                         # Configuration settings
├── main.py                          # Main execution script
│
├── scrapers/                        # News scraper modules
│   ├── __init__.py
│   ├── base_scraper.py             # Abstract base class
│   └── yahoo_finance.py            # Yahoo Finance scraper
│
├── sentiment/                       # Sentiment analysis modules
│   ├── __init__.py
│   ├── keyword_model.py            # Keyword-based sentiment
│   └── finbert_model.py            # FinBERT transformer model
│
├── tests/                          # Unit tests
│   ├── __init__.py
│   ├── test_sentiment.py           # Sentiment model tests
│   └── test_aggregation.py         # Aggregation logic tests
│
├── data/
│   ├── raw/                        # Raw scraped data (if saved)
│   └── processed/                  # Analysis results (CSV/JSON)
│
└── analysis/
    └── daily_report_example.ipynb  # Example Jupyter notebook
```

## Testing

Run the test suite:
```bash
pytest
```

Run tests with coverage:
```bash
pytest --cov=. --cov-report=html
```

Run specific test file:
```bash
pytest tests/test_sentiment.py
```

## Adding New Scrapers

To add a new news source:

1. Create a new file in `scrapers/` (e.g., `marketwatch.py`)
2. Inherit from `BaseScraper` and implement required methods:
   - `_get_source_name()`: Return the source name
   - `scrape()`: Return list of article dictionaries
3. Add the scraper to `config.py` in the `NEWS_SOURCES` list
4. Update `main.py` to initialize your new scraper

Example:
```python
from scrapers.base_scraper import BaseScraper

class MarketWatchScraper(BaseScraper):
    def _get_source_name(self):
        return "MarketWatch"

    def scrape(self):
        # Implementation here
        return articles
```

## Future Work

- **Additional news sources**: Add scrapers for MarketWatch, CNBC, Bloomberg, Reuters, etc.
- **Historical tracking**: Store sentiment data over time and track trends
- **Advanced models**: Experiment with other sentiment models (VADER, TextBlob, custom FinBERT fine-tuning)
- **Streamlit dashboard**: Build an interactive web dashboard to visualize sentiment trends
- **Real-time monitoring**: Schedule periodic scraping and alert on significant sentiment shifts
- **Sector analysis**: Break down sentiment by market sector or industry
- **Social media integration**: Include sentiment from Twitter/X, Reddit, and other platforms
- **API endpoints**: Expose sentiment data via REST API
- **Email reports**: Automated daily/weekly sentiment summary emails

## Data Output

### CSV File
Contains one row per article with columns:
- `source`: News source name
- `title`: Article headline
- `summary`: Article description
- `url`: Full article URL
- `scraped_at`: Timestamp when scraped
- `sentiment_label`: bullish, bearish, or neutral
- `sentiment_score`: Numeric score (-1 to +1)

### JSON File
Contains aggregated summary:
- `total_articles`: Number of articles analyzed
- `bullish_count`: Count of bullish articles
- `bearish_count`: Count of bearish articles
- `neutral_count`: Count of neutral articles
- `average_score`: Mean sentiment score
- `overall_label`: BULLISH, BEARISH, or NEUTRAL
- `timestamp`: When analysis was performed
- `model_used`: Which sentiment model was used

## Legal and Ethical Considerations

- **Robots.txt**: All scrapers respect robots.txt files
- **Rate limiting**: Built-in delays prevent aggressive scraping
- **Terms of Service**: Review and comply with each site's ToS
- **User Agent**: Identifies the scraper appropriately
- **Not financial advice**: This tool is for informational purposes only

## Contributing

Contributions are welcome! Areas for contribution:
- New scrapers for additional financial news sources
- Improved sentiment models
- Bug fixes and performance improvements
- Documentation enhancements
- Additional tests

## License

MIT License - feel free to use and modify for your own purposes.

## Disclaimer

This tool is for educational and informational purposes only. The sentiment analysis provided should not be considered financial advice. Always do your own research and consult with qualified financial professionals before making investment decisions.