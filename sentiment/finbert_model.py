"""
FinBERT-based sentiment analysis for financial text.

Optional advanced sentiment model using the ProsusAI/finbert model
from Hugging Face. Requires transformers and torch libraries.
"""

from typing import Dict


class FinBertSentiment:
    """
    Advanced sentiment analyzer using FinBERT transformer model.

    Uses the ProsusAI/finbert model for financial sentiment analysis.
    Requires transformers and torch to be installed.
    """

    def __init__(self, model_name: str = "ProsusAI/finbert"):
        """
        Initialize FinBERT sentiment analyzer.

        Args:
            model_name: Name of the Hugging Face model to use

        Raises:
            ImportError: If transformers or torch are not installed
        """
        try:
            from transformers import AutoTokenizer, AutoModelForSequenceClassification
            import torch
        except ImportError:
            raise ImportError(
                "FinBERT model requires 'transformers' and 'torch' packages. "
                "Install with: pip install transformers torch"
            )

        self.model_name = model_name
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForSequenceClassification.from_pretrained(model_name)
        self.model.eval()  # Set to evaluation mode

        # Map FinBERT labels to our standard labels
        # FinBERT outputs: positive, negative, neutral
        self.label_mapping = {
            'positive': 'bullish',
            'negative': 'bearish',
            'neutral': 'neutral'
        }

    def score_text(self, text: str) -> Dict:
        """
        Score text sentiment using FinBERT model.

        Args:
            text: Text to analyze (typically title + summary)

        Returns:
            Dictionary with:
                - score (float): Sentiment score (positive = bullish, negative = bearish)
                - label (str): "bullish", "bearish", or "neutral"
                - confidence (float): Model confidence (0-1)
        """
        import torch

        if not text:
            return {
                'score': 0.0,
                'label': 'neutral',
                'confidence': 0.0
            }

        # Tokenize and prepare input
        inputs = self.tokenizer(
            text,
            return_tensors="pt",
            truncation=True,
            max_length=512,
            padding=True
        )

        # Get model predictions
        with torch.no_grad():
            outputs = self.model(**inputs)
            logits = outputs.logits
            probabilities = torch.nn.functional.softmax(logits, dim=-1)

        # Get the predicted class and confidence
        predicted_class_idx = torch.argmax(probabilities, dim=-1).item()
        confidence = probabilities[0][predicted_class_idx].item()

        # Map to label (FinBERT labels: negative=0, neutral=1, positive=2)
        finbert_labels = ['negative', 'neutral', 'positive']
        finbert_label = finbert_labels[predicted_class_idx]
        label = self.label_mapping[finbert_label]

        # Calculate score from probabilities
        # Score = P(positive) - P(negative), ranges from -1 to +1
        prob_positive = probabilities[0][2].item()  # positive
        prob_negative = probabilities[0][0].item()  # negative
        score = prob_positive - prob_negative

        return {
            'score': round(score, 3),
            'label': label,
            'confidence': round(confidence, 3)
        }
