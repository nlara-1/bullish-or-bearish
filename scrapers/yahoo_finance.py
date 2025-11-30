"""
Yahoo Finance news scraper.
"""

import requests
from bs4 import BeautifulSoup
from typing import List, Dict
import time
from .base_scraper import BaseScraper


class YahooFinanceScraper(BaseScraper):
    """
    Scraper for Yahoo Finance news articles.

    Scrapes financial news headlines and summaries from Yahoo Finance.
    """

    def __init__(self, user_agent: str, max_articles: int = 20):
        """
        Initialize Yahoo Finance scraper.

        Args:
            user_agent: User agent string for HTTP requests
            max_articles: Maximum number of articles to scrape
        """
        super().__init__(user_agent)
        self.max_articles = max_articles
        self.base_url = "https://finance.yahoo.com/topic/stock-market-news"

    def _get_source_name(self) -> str:
        """Return the source name."""
        return "Yahoo Finance"

    def scrape(self) -> List[Dict[str, str]]:
        """
        Scrape news articles from Yahoo Finance.

        Returns:
            List of article dictionaries with standardized fields
        """
        articles = []

        try:
            headers = {
                'User-Agent': self.user_agent,
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.5',
            }

            # Add a small delay to be respectful
            time.sleep(1)

            response = requests.get(self.base_url, headers=headers, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')
            scraped_at = self._get_timestamp()

            # Find article containers
            # Yahoo Finance uses various HTML structures, so we try multiple selectors
            article_elements = soup.find_all('li', class_='js-stream-content')

            if not article_elements:
                # Try alternative structure
                article_elements = soup.find_all('div', class_='Ov(h)')

            count = 0
            for element in article_elements:
                if count >= self.max_articles:
                    break

                try:
                    # Find the link and title
                    link_elem = element.find('a', href=True)
                    if not link_elem:
                        continue

                    title_elem = link_elem.find('h3') or link_elem.find('h2')
                    if not title_elem:
                        # Sometimes title is directly in the link
                        title = link_elem.get_text(strip=True)
                    else:
                        title = title_elem.get_text(strip=True)

                    if not title:
                        continue

                    # Get the URL
                    url = link_elem['href']
                    if url.startswith('/'):
                        url = 'https://finance.yahoo.com' + url

                    # Try to find summary/description
                    summary_elem = element.find('p')
                    summary = summary_elem.get_text(strip=True) if summary_elem else ""

                    article = {
                        'source': self.source_name,
                        'title': title,
                        'summary': summary,
                        'url': url,
                        'scraped_at': scraped_at
                    }

                    articles.append(article)
                    count += 1

                except Exception as e:
                    # Skip individual articles that fail to parse
                    continue

        except requests.RequestException as e:
            print(f"Error scraping {self.source_name}: {e}")
        except Exception as e:
            print(f"Unexpected error scraping {self.source_name}: {e}")

        return articles
