"""
Keyword-based sentiment analysis for financial text.
"""

from typing import Dict
import re


class KeywordSentiment:
    """
    Simple rule-based sentiment analyzer using financial keywords.

    Classifies text as bullish, bearish, or neutral based on the presence
    of predefined financial keywords.
    """

    # Bullish keywords indicating positive market sentiment
    BULLISH_KEYWORDS = {
        'surge', 'rally', 'soar', 'jump', 'climb', 'gain', 'rise', 'up',
        'bullish', 'boom', 'growth', 'profit', 'earnings beat', 'outperform',
        'upgrade', 'breakout', 'high', 'record', 'strong', 'strength',
        'positive', 'optimistic', 'recovery', 'rebound', 'advance', 'beat',
        'exceed', 'uptrend', 'momentum', 'bull', 'gains', 'winning',
        'success', 'breakthrough', 'expansion', 'improve', 'upside'
    }

    # Bearish keywords indicating negative market sentiment
    BEARISH_KEYWORDS = {
        'plunge', 'crash', 'tumble', 'fall', 'drop', 'decline', 'down',
        'bearish', 'loss', 'losses', 'slump', 'sink', 'slide', 'weak',
        'weakness', 'downgrade', 'miss', 'disappointing', 'negative',
        'pessimistic', 'recession', 'crisis', 'risk', 'fears', 'concern',
        'worried', 'uncertainty', 'volatility', 'bear', 'correction',
        'selloff', 'sell-off', 'plummet', 'tank', 'underperform', 'cut',
        'layoffs', 'bankruptcy', 'default', 'downtrend', 'downturn'
    }

    def __init__(self, neutral_threshold: float = 0.15):
        """
        Initialize keyword sentiment analyzer.

        Args:
            neutral_threshold: Score threshold for neutral classification.
                              Scores between -threshold and +threshold are neutral.
        """
        self.neutral_threshold = neutral_threshold

    def score_text(self, text: str) -> Dict:
        """
        Score text sentiment based on keyword matching.

        Args:
            text: Text to analyze (typically title + summary)

        Returns:
            Dictionary with:
                - score (float): Sentiment score (positive = bullish, negative = bearish)
                - label (str): "bullish", "bearish", or "neutral"
                - bullish_count (int): Number of bullish keywords found
                - bearish_count (int): Number of bearish keywords found
        """
        if not text:
            return {
                'score': 0.0,
                'label': 'neutral',
                'bullish_count': 0,
                'bearish_count': 0
            }

        # Convert to lowercase for case-insensitive matching
        text_lower = text.lower()

        # Count keyword occurrences
        bullish_count = sum(1 for keyword in self.BULLISH_KEYWORDS
                           if self._find_keyword(keyword, text_lower))
        bearish_count = sum(1 for keyword in self.BEARISH_KEYWORDS
                           if self._find_keyword(keyword, text_lower))

        # Calculate raw score
        total_keywords = bullish_count + bearish_count
        if total_keywords == 0:
            score = 0.0
        else:
            # Score ranges from -1 (all bearish) to +1 (all bullish)
            score = (bullish_count - bearish_count) / total_keywords

        # Determine label
        if score > self.neutral_threshold:
            label = 'bullish'
        elif score < -self.neutral_threshold:
            label = 'bearish'
        else:
            label = 'neutral'

        return {
            'score': round(score, 3),
            'label': label,
            'bullish_count': bullish_count,
            'bearish_count': bearish_count
        }

    def _find_keyword(self, keyword: str, text: str) -> bool:
        """
        Check if a keyword exists in text as a whole word.

        Args:
            keyword: Keyword to search for
            text: Text to search in (should be lowercased)

        Returns:
            True if keyword found as whole word, False otherwise
        """
        # Use word boundaries to match whole words only
        pattern = r'\b' + re.escape(keyword) + r'\b'
        return bool(re.search(pattern, text))
