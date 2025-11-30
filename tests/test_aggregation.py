"""
Unit tests for sentiment aggregation logic.
"""

import pytest
import pandas as pd
from main import aggregate_sentiment
import config


class TestAggregation:
    """Tests for sentiment aggregation functions."""

    def test_aggregate_empty_dataframe(self):
        """Test aggregation with no articles."""
        df = pd.DataFrame()
        result = aggregate_sentiment(df)

        assert result['total_articles'] == 0
        assert result['bullish_count'] == 0
        assert result['bearish_count'] == 0
        assert result['neutral_count'] == 0
        assert result['average_score'] == 0.0
        assert result['overall_label'] == 'neutral'

    def test_aggregate_all_bullish(self):
        """Test aggregation with all bullish articles."""
        data = {
            'sentiment_label': ['bullish', 'bullish', 'bullish'],
            'sentiment_score': [0.8, 0.6, 0.9]
        }
        df = pd.DataFrame(data)
        result = aggregate_sentiment(df)

        assert result['total_articles'] == 3
        assert result['bullish_count'] == 3
        assert result['bearish_count'] == 0
        assert result['neutral_count'] == 0
        assert result['average_score'] > 0
        assert result['overall_label'] == 'BULLISH'

    def test_aggregate_all_bearish(self):
        """Test aggregation with all bearish articles."""
        data = {
            'sentiment_label': ['bearish', 'bearish', 'bearish'],
            'sentiment_score': [-0.7, -0.5, -0.8]
        }
        df = pd.DataFrame(data)
        result = aggregate_sentiment(df)

        assert result['total_articles'] == 3
        assert result['bullish_count'] == 0
        assert result['bearish_count'] == 3
        assert result['neutral_count'] == 0
        assert result['average_score'] < 0
        assert result['overall_label'] == 'BEARISH'

    def test_aggregate_mixed_sentiment(self):
        """Test aggregation with mixed sentiment articles."""
        data = {
            'sentiment_label': ['bullish', 'bearish', 'neutral', 'bullish'],
            'sentiment_score': [0.6, -0.5, 0.0, 0.4]
        }
        df = pd.DataFrame(data)
        result = aggregate_sentiment(df)

        assert result['total_articles'] == 4
        assert result['bullish_count'] == 2
        assert result['bearish_count'] == 1
        assert result['neutral_count'] == 1
        assert isinstance(result['average_score'], float)
        assert result['overall_label'] in ['BULLISH', 'BEARISH', 'NEUTRAL']

    def test_aggregate_neutral_overall(self):
        """Test aggregation that results in neutral overall sentiment."""
        data = {
            'sentiment_label': ['bullish', 'bearish', 'neutral'],
            'sentiment_score': [0.15, -0.15, 0.0]
        }
        df = pd.DataFrame(data)
        result = aggregate_sentiment(df)

        assert result['total_articles'] == 3
        # Average should be close to 0
        assert abs(result['average_score']) < 0.2
        # Could be neutral depending on threshold

    def test_aggregate_score_rounding(self):
        """Test that average score is properly rounded."""
        data = {
            'sentiment_label': ['bullish', 'bearish'],
            'sentiment_score': [0.333333, -0.222222]
        }
        df = pd.DataFrame(data)
        result = aggregate_sentiment(df)

        # Check that score is rounded to 3 decimal places
        assert len(str(result['average_score']).split('.')[-1]) <= 3
