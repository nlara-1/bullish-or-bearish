"""
Base scraper class defining the interface for all news scrapers.
"""

from abc import ABC, abstractmethod
from typing import List, Dict
from datetime import datetime


class BaseScraper(ABC):
    """
    Abstract base class for financial news scrapers.

    All scrapers must implement the scrape() method which returns
    a list of article dictionaries with standardized fields.
    """

    def __init__(self, user_agent: str):
        """
        Initialize the scraper with a user agent.

        Args:
            user_agent: User agent string for HTTP requests
        """
        self.user_agent = user_agent
        self.source_name = self._get_source_name()

    @abstractmethod
    def _get_source_name(self) -> str:
        """
        Return the name of the news source.

        Returns:
            Source name as a string
        """
        pass

    @abstractmethod
    def scrape(self) -> List[Dict[str, str]]:
        """
        Scrape news articles from the source.

        Returns:
            List of article dictionaries with fields:
                - source (str): Name of the news source
                - title (str): Article title
                - summary (str): Article summary/description (can be empty)
                - url (str): Full URL to the article
                - scraped_at (str): ISO format timestamp when scraped
        """
        pass

    def _get_timestamp(self) -> str:
        """
        Get current timestamp in ISO format.

        Returns:
            ISO format timestamp string
        """
        return datetime.utcnow().isoformat() + 'Z'
