"""Tech News Scraper

Scrapes technology news articles from Hacker News and exports
structured data to CSV and JSON.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any
from urllib.parse import urljoin

import pandas as pd
import requests
from bs4 import BeautifulSoup, Tag

BASE_URL = "https://news.ycombinator.com/"
START_URL = urljoin(BASE_URL, "news")
OUTPUT_DIR = Path("output")
CSV_OUTPUT_PATH = OUTPUT_DIR / "news_data.csv"
JSON_OUTPUT_PATH = OUTPUT_DIR / "news_data.json"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    )
}
TIMEOUT_SECONDS = 20


def fetch_page(url: str) -> BeautifulSoup:
    """Fetch a page and return a BeautifulSoup parser object."""
    response = requests.get(url, headers=HEADERS, timeout=TIMEOUT_SECONDS)
    response.raise_for_status()
    return BeautifulSoup(response.text, "html.parser")


def _extract_int(text: str, default: int = 0) -> int:
    """Extract the first integer found in a string."""
    digits = "".join(char for char in text if char.isdigit())
    return int(digits) if digits else default


def parse_articles(soup: BeautifulSoup) -> tuple[list[dict[str, Any]], str | None]:
    """Parse article rows from one Hacker News page.

    Returns:
        A tuple with:
        - list of article dictionaries
        - URL for the next page (or None if not found)
    """
    articles: list[dict[str, Any]] = []

    # Each story row has class "athing".
    story_rows = soup.find_all("tr", class_="athing")

    for row in story_rows:
        if not isinstance(row, Tag):
            continue

        # Title and rank are in the story row.
        title_tag = row.select_one("span.titleline > a")
        rank_tag = row.select_one("span.rank")

        # Metadata (points, author, comments) is in the next row.
        metadata_row = row.find_next_sibling("tr")
        score_tag = metadata_row.select_one("span.score") if metadata_row else None
        author_tag = metadata_row.select_one("a.hnuser") if metadata_row else None

        comments_tag = None
        if metadata_row:
            comment_links = metadata_row.select("a")
            comments_tag = next(
                (
                    link
                    for link in comment_links
                    if "comment" in link.get_text(strip=True).lower()
                    or link.get_text(strip=True).lower() == "discuss"
                ),
                None,
            )

        article = {
            "title": title_tag.get_text(strip=True) if title_tag else "",
            "url": title_tag.get("href", "") if title_tag else "",
            "rank": rank_tag.get_text(strip=True).replace(".", "") if rank_tag else "",
            "points": score_tag.get_text(strip=True) if score_tag else "0 points",
            "author": author_tag.get_text(strip=True) if author_tag else "",
            "comments": comments_tag.get_text(strip=True) if comments_tag else "0 comments",
        }
        articles.append(article)

    # Find pagination URL for the next page.
    more_link = soup.select_one("a.morelink")
    next_page_url = urljoin(BASE_URL, more_link.get("href", "")) if more_link else None

    return articles, next_page_url


def clean_data(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Clean and normalize scraped records."""
    cleaned: list[dict[str, Any]] = []

    for record in records:
        raw_comments = str(record.get("comments", "")).strip().lower()
        comment_count = 0 if raw_comments == "discuss" else _extract_int(raw_comments, default=0)

        normalized_url = urljoin(BASE_URL, str(record.get("url", "")).strip())

        cleaned_record = {
            "title": str(record.get("title", "")).strip(),
            "url": normalized_url,
            "rank": _extract_int(str(record.get("rank", "")), default=0),
            "points": _extract_int(str(record.get("points", "")), default=0),
            "author": str(record.get("author", "")).strip(),
            "comments": comment_count,
        }
        cleaned.append(cleaned_record)

    return cleaned


def save_data(records: list[dict[str, Any]]) -> None:
    """Save records as CSV and JSON files."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    dataframe = pd.DataFrame(records)
    dataframe.to_csv(CSV_OUTPUT_PATH, index=False)
    dataframe.to_json(JSON_OUTPUT_PATH, orient="records", indent=2, force_ascii=False)

    print(f"Saved {len(dataframe)} articles to {CSV_OUTPUT_PATH.resolve()}")
    print(f"Saved {len(dataframe)} articles to {JSON_OUTPUT_PATH.resolve()}")


def scrape_hacker_news(pages: int = 3) -> list[dict[str, Any]]:
    """Scrape multiple Hacker News pages and return cleaned records."""
    if pages < 1:
        raise ValueError("Number of pages must be at least 1.")

    all_records: list[dict[str, Any]] = []
    next_url: str | None = START_URL

    for page_number in range(1, pages + 1):
        if not next_url:
            print("No more pages found. Stopping early.")
            break

        print(f"Scraping page {page_number}: {next_url}")
        soup = fetch_page(next_url)
        page_records, next_url = parse_articles(soup)
        all_records.extend(page_records)

    return clean_data(all_records)


def main() -> None:
    """Main entry point for script execution."""
    try:
        records = scrape_hacker_news(pages=3)
        save_data(records)
        print("Scraping completed successfully.")
    except requests.RequestException as error:
        print(f"Request error: {error}")
    except Exception as error:  # noqa: BLE001
        print(f"Unexpected error: {error}")


if __name__ == "__main__":
    main()
