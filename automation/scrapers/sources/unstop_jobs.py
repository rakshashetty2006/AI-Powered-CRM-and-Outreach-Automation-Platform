"""
Unstop Jobs and Internships Scraper (BE-76).
"""

import logging
import requests
import re

from html.parser import HTMLParser
from urllib.parse import urljoin

from typing import Any, Dict, List

from automation.scrapers.base import (
    BaseScraper,
    RateLimitedError,
    AccessDeniedError,
    NetworkTimeoutError
)
from automation.scrapers.registry import register_scraper

logger = logging.getLogger(__name__)


# HTML Parser
  # HTML Parser
class JobHTMLParser(HTMLParser):

    def __init__(self):
        super().__init__()
        self.jobs = []
        self.current_job = None
        self.current_field = None
        self.div_depth = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = attrs.get("class", "").split()

        if tag == "div":
            if self.current_job is None and "job-card" in classes:
                self.current_job = {
                    "organization_name": "",
                    "title": "",
                    "description": "",
                    "experience": "",
                    "salary_text": "",
                    "location": "",
                    "source_url": ""
                }
                self.div_depth = 1

            elif self.current_job is not None:
                self.div_depth += 1

        elif self.current_job is not None:
            field_map = {
                "job-title": "title",
                "company-name": "organization_name",
                "description": "description",
                "experience": "experience",
                "salary": "salary_text",
                "location": "location"
            }

            for class_name, field_name in field_map.items():
                if class_name in classes:
                    self.current_field = field_name
                    break

            if tag == "a" and "job-link" in classes:
                self.current_job["source_url"] = attrs.get("href", "")

    def handle_data(self, data):
        if self.current_job is not None and self.current_field:
            self.current_job[self.current_field] += data

    def handle_endtag(self, tag):
        if tag == "div" and self.current_job is not None:
            self.div_depth -= 1

            if self.div_depth == 0:
                for key in self.current_job:
                    self.current_job[key] = self.current_job[key].strip()

                self.jobs.append(self.current_job)
                self.current_job = None

        elif self.current_field:
            self.current_field = None       

class UnstopJobsScraper(BaseScraper):

    def __init__(self, source_id: str, base_url: str):
        super().__init__(
            source_id=source_id,
            base_url=base_url
        )

    def fetch(self, url: str) -> str:
        try:
            response = requests.get(
                url,
                headers={"User-Agent": "Mozilla/5.0"},
                timeout=20
            )

            if response.status_code == 429:
                raise RateLimitedError("Unstop rate limit reached")

            if response.status_code == 403:
                raise AccessDeniedError("Access denied by Unstop")

            response.raise_for_status()
            return response.text

        except requests.exceptions.Timeout as exc:
            raise NetworkTimeoutError(
                "Unstop request timed out"
            ) from exc

    def parse(self, content: str) -> List[Dict[str, Any]]:

        parser = JobHTMLParser()
        parser.feed(content)

        results = []

        for job in parser.jobs:

            experience = job.get("experience", "")
            numbers = re.findall(r"\d+", experience)

            if len(numbers) >= 2:
                experience_min = int(numbers[0])
                experience_max = int(numbers[1])
            elif len(numbers) == 1:
                experience_min = int(numbers[0])
                experience_max = int(numbers[0])
            else:
                experience_min = 0
                experience_max = 0

            results.append({
                "organization_name": job.get("organization_name", ""),
                "title": job.get("title", ""),
                "description": job.get("description", ""),
                "experience_min": experience_min,
                "experience_max": experience_max,
                "salary_text": job.get("salary_text", ""),
                "location": job.get("location", ""),
                "source_url": urljoin(
                    self.base_url,
                    job.get("source_url", "")
                ),
                "source_name": "unstop_jobs"
            })

        return results
    from automation.scrapers.registry import register_scraper

register_scraper("unstop_jobs", UnstopJobsScraper)