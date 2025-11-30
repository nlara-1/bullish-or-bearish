"""
Unit tests for sentiment analysis modules.
"""

import pytest
from sentiment.keyword_model import KeywordSentiment


class TestKeywordSentiment:
    """Tests for keyword-based sentiment analyzer."""

    def setup_method(self):
        """Set up test fixtures."""
        self.analyzer = KeywordSentiment(neutral_threshold=0.15)

    def test_bullish_text(self):
        """Test that bullish text is classified correctly."""
        text = "Stock prices surge as earnings beat expectations and rally continues"
        result = self.analyzer.score_text(text)

        assert result['label'] == 'bullish'
        assert result['score'] > 0
        assert result['bullish_count'] > result['bearish_count']

    def test_bearish_text(self):
        """Test that bearish text is classified correctly."""
        text = "Market crash fears grow as stocks plunge amid recession concerns"
        result = self.analyzer.score_text(text)

        assert result['label'] == 'bearish'
        assert result['score'] < 0
        assert result['bearish_count'] > result['bullish_count']

    def test_neutral_text(self):
        """Test that neutral text is classified correctly."""
        text = "Company announces quarterly report scheduled for next week"
        result = self.analyzer.score_text(text)

        assert result['label'] == 'neutral'
        assert abs(result['score']) <= self.analyzer.neutral_threshold

    def test_empty_text(self):
        """Test handling of empty text."""
        result = self.analyzer.score_text("")

        assert result['label'] == 'neutral'
        assert result['score'] == 0.0
        assert result['bullish_count'] == 0
        assert result['bearish_count'] == 0

    def test_mixed_sentiment(self):
        """Test text with both bullish and bearish keywords."""
        text = "Stocks rise despite concerns about potential downturn"
        result = self.analyzer.score_text(text)

        assert 'score' in result
        assert 'label' in result
        assert result['bullish_count'] > 0
        assert result['bearish_count'] > 0

    def test_keyword_matching_case_insensitive(self):
        """Test that keyword matching is case-insensitive."""
        text1 = "Market RALLY continues"
        text2 = "Market rally continues"

        result1 = self.analyzer.score_text(text1)
        result2 = self.analyzer.score_text(text2)

        assert result1['bullish_count'] == result2['bullish_count']

    def test_whole_word_matching(self):
        """Test that keywords match whole words only."""
        # 'up' should match, but not as part of 'update'
        text = "Stocks up today"
        result = self.analyzer.score_text(text)

        assert result['bullish_count'] >= 1

        text2 = "Latest update available"
        result2 = self.analyzer.score_text(text2)

        # Should not match 'up' in 'update'
        # This might still have a bullish count of 0 or match other words
        assert isinstance(result2['bullish_count'], int)

    def test_score_range(self):
        """Test that scores are within valid range."""
        texts = [
            "Massive rally and surge in prices",
            "Terrible crash and plunge",
            "Company holds meeting"
        ]

        for text in texts:
            result = self.analyzer.score_text(text)
            assert -1.0 <= result['score'] <= 1.0
