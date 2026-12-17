

"""
HackerEarth Challenges Scraper (BE-78).
Extracts public hiring challenges and hackathon details.
"""

import re
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

from automation.scrapers.base import BaseScraper


class HackerEarthScraper(BaseScraper):

    BASE_URL = "https://www.hackerearth.com"

    def fetch(self, url: str) -> str:
        """Fetch the HackerEarth webpage."""

        response = requests.get(
            url,
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=20
        )

        response.raise_for_status()
        return response.text

    def parse(self, content: str) -> list:
        """Extract hiring challenges and hackathons from HTML."""

        soup = BeautifulSoup(content, "html.parser")

        challenges = []
        seen_urls = set()

        # Find known challenge card containers
        cards = soup.select(
            ".challenge-card, "
            ".challenge-card-wrapper, "
            ".challenge-list-item"
        )

        for card in cards:

            # Extract challenge title
            title_element = card.select_one(
                ".challenge-title, "
                "h2.challenge-title, "
                "h3.challenge-title"
            )

            if not title_element:
                continue

            title = title_element.get_text(" ", strip=True)

            # Extract challenge URL
            link_element = card.select_one(
                "a.challenge-title[href], "
                "a.challenge-link[href], "
                "a[href]"
            )

            source_url = ""

            if link_element:
                href = link_element.get("href", "").strip()

                if href:
                    source_url = urljoin(self.BASE_URL, href)

            # Prevent duplicate challenges
            if source_url and source_url in seen_urls:
                continue

            if source_url:
                seen_urls.add(source_url)

            # Extract organization name
            organization = card.select_one(
                ".organization-name, "
                ".company-name, "
                ".organizer"
            )

            # Extract description
            description = card.select_one(
                ".challenge-description, "
                ".event-description"
            )

            # Extract event location
            location = card.select_one(
                ".event-location, "
                ".location"
            )

            # Extract start date
            start_date = card.select_one(
                ".start-date, "
                "[data-start-date]"
            )

            # Extract end date
            end_date = card.select_one(
                ".end-date, "
                "[data-end-date]"
            )

            # Store extracted challenge details
            challenges.append({
                "organization_name": (
                    organization.get_text(" ", strip=True)
                    if organization else ""
                ),

                "title": title,

                "description": (
                    " ".join(
                        description.get_text(" ", strip=True).split()
                    )
                    if description else ""
                ),

                "event_location": (
                    location.get_text(" ", strip=True)
                    if location else ""
                ),

                "event_start_date": (
                    start_date.get("datetime")
                    or start_date.get("data-start-date")
                    or start_date.get_text(" ", strip=True)
                    if start_date else ""
                ),

                "event_end_date": (
                    end_date.get("datetime")
                    or end_date.get("data-end-date")
                    or end_date.get_text(" ", strip=True)
                    if end_date else ""
                ),

                "source_url": source_url,
                "source_name": "hackerearth"
            })

        return challenges

