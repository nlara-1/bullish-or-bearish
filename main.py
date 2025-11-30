"""
Main script for market sentiment analysis.

Scrapes financial news from configured sources, analyzes sentiment,
and produces an overall market sentiment assessment.
"""

import os
import json
from datetime import datetime
from typing import List, Dict
import pandas as pd

import config
from scrapers import YahooFinanceScraper
from sentiment.keyword_model import KeywordSentiment


def initialize_scrapers() -> List:
    """
    Initialize all enabled news scrapers.

    Returns:
        List of scraper instances
    """
    scrapers = []

    for source in config.NEWS_SOURCES:
        if not source['enabled']:
            continue

        if source['name'] == 'yahoo_finance':
            scraper = YahooFinanceScraper(
                user_agent=config.USER_AGENT,
                max_articles=source['max_articles']
            )
            scrapers.append(scraper)

    return scrapers


def initialize_sentiment_model():
    """
    Initialize the configured sentiment analysis model.

    Returns:
        Sentiment model instance

    Raises:
        ValueError: If configured model is not recognized
    """
    if config.SENTIMENT_MODEL == 'keyword':
        return KeywordSentiment(neutral_threshold=config.KEYWORD_NEUTRAL_THRESHOLD)
    elif config.SENTIMENT_MODEL == 'finbert':
        try:
            from sentiment.finbert_model import FinBertSentiment
            return FinBertSentiment(model_name=config.FINBERT_MODEL_NAME)
        except ImportError as e:
            print(f"Error: {e}")
            print("Falling back to keyword model...")
            return KeywordSentiment(neutral_threshold=config.KEYWORD_NEUTRAL_THRESHOLD)
    else:
        raise ValueError(f"Unknown sentiment model: {config.SENTIMENT_MODEL}")


def scrape_all_articles(scrapers: List) -> List[Dict]:
    """
    Scrape articles from all configured scrapers.

    Args:
        scrapers: List of scraper instances

    Returns:
        Combined list of all articles
    """
    all_articles = []

    for scraper in scrapers:
        print(f"\nScraping {scraper.source_name}...")
        articles = scraper.scrape()
        print(f"  Found {len(articles)} articles")
        all_articles.extend(articles)

    return all_articles


def analyze_sentiment(articles: List[Dict], sentiment_model) -> pd.DataFrame:
    """
    Analyze sentiment for all articles.

    Args:
        articles: List of article dictionaries
        sentiment_model: Initialized sentiment model

    Returns:
        DataFrame with articles and sentiment scores
    """
    print(f"\nAnalyzing sentiment using {config.SENTIMENT_MODEL} model...")

    # Analyze each article
    for article in articles:
        # Combine title and summary for analysis
        text = f"{article['title']} {article['summary']}"
        sentiment = sentiment_model.score_text(text)

        # Add sentiment fields to article
        article['sentiment_label'] = sentiment['label']
        article['sentiment_score'] = sentiment['score']

    # Create DataFrame
    df = pd.DataFrame(articles)

    return df


def aggregate_sentiment(df: pd.DataFrame) -> Dict:
    """
    Aggregate sentiment across all articles.

    Args:
        df: DataFrame with article sentiment data

    Returns:
        Dictionary with aggregated sentiment metrics
    """
    total_articles = len(df)

    if total_articles == 0:
        return {
            'total_articles': 0,
            'bullish_count': 0,
            'bearish_count': 0,
            'neutral_count': 0,
            'average_score': 0.0,
            'overall_label': 'neutral'
        }

    # Count by sentiment label
    bullish_count = len(df[df['sentiment_label'] == 'bullish'])
    bearish_count = len(df[df['sentiment_label'] == 'bearish'])
    neutral_count = len(df[df['sentiment_label'] == 'neutral'])

    # Calculate average sentiment score
    average_score = df['sentiment_score'].mean()

    # Determine overall market sentiment
    if average_score > config.OVERALL_BULLISH_THRESHOLD:
        overall_label = 'BULLISH'
    elif average_score < config.OVERALL_BEARISH_THRESHOLD:
        overall_label = 'BEARISH'
    else:
        overall_label = 'NEUTRAL'

    return {
        'total_articles': total_articles,
        'bullish_count': bullish_count,
        'bearish_count': bearish_count,
        'neutral_count': neutral_count,
        'average_score': round(average_score, 3),
        'overall_label': overall_label
    }


def save_results(df: pd.DataFrame, summary: Dict) -> tuple:
    """
    Save analysis results to CSV and JSON files.

    Args:
        df: DataFrame with article sentiment data
        summary: Dictionary with aggregated sentiment metrics

    Returns:
        Tuple of (csv_path, json_path)
    """
    # Create timestamp for filenames
    timestamp = datetime.now().strftime(config.OUTPUT_TIMESTAMP_FORMAT)

    # Ensure output directory exists
    os.makedirs(config.PROCESSED_DATA_DIR, exist_ok=True)

    # Save CSV with article-level data
    csv_filename = config.CSV_FILENAME_TEMPLATE.format(timestamp=timestamp)
    csv_path = os.path.join(config.PROCESSED_DATA_DIR, csv_filename)
    df.to_csv(csv_path, index=False)

    # Save JSON summary
    json_filename = config.JSON_FILENAME_TEMPLATE.format(timestamp=timestamp)
    json_path = os.path.join(config.PROCESSED_DATA_DIR, json_filename)

    # Add timestamp to summary
    summary['timestamp'] = datetime.now().isoformat()
    summary['model_used'] = config.SENTIMENT_MODEL

    with open(json_path, 'w') as f:
        json.dump(summary, f, indent=2)

    return csv_path, json_path


def print_summary(summary: Dict):
    """
    Print a human-readable summary to stdout.

    Args:
        summary: Dictionary with aggregated sentiment metrics
    """
    print("\n" + "="*60)
    print("MARKET SENTIMENT ANALYSIS RESULTS")
    print("="*60)
    print(f"\nOverall market sentiment: {summary['overall_label']}")
    print(f"\nArticles analyzed: {summary['total_articles']}")
    print(f"  Bullish: {summary['bullish_count']}")
    print(f"  Bearish: {summary['bearish_count']}")
    print(f"  Neutral: {summary['neutral_count']}")
    print(f"\nAverage sentiment score: {summary['average_score']:.3f}")
    print(f"  (Range: -1.0 to +1.0, where positive = bullish)")
    print("\n" + "="*60 + "\n")


def main():
    """Main execution function."""
    print("Market Sentiment Scraper")
    print("="*60)

    # Initialize components
    scrapers = initialize_scrapers()
    print(f"\nInitialized {len(scrapers)} scraper(s)")

    sentiment_model = initialize_sentiment_model()
    print(f"Using sentiment model: {config.SENTIMENT_MODEL}")

    # Scrape articles
    articles = scrape_all_articles(scrapers)

    if not articles:
        print("\nNo articles found. Exiting.")
        return

    # Analyze sentiment
    df = analyze_sentiment(articles, sentiment_model)

    # Aggregate results
    summary = aggregate_sentiment(df)

    # Save results
    csv_path, json_path = save_results(df, summary)
    print(f"\nResults saved:")
    print(f"  CSV: {csv_path}")
    print(f"  JSON: {json_path}")

    # Print summary
    print_summary(summary)


if __name__ == '__main__':
    main()
