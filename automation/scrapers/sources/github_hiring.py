import re
import urllib.request
from typing import Any, Dict, List, Optional
from bs4 import BeautifulSoup

from automation.scrapers.base import (
    AccessDeniedError,
    BaseScraper,
    NetworkTimeoutError,
    RateLimitedError,
    SelectorNotFoundError,
)


class GitHubHiringScraper(BaseScraper):
    """Scraper for public GitHub hiring repositories and fresher job boards."""

    SOURCE_NAME = "github_hiring"

    def __init__(
        self,
        source_id: str = "github_hiring",
        base_url: str = "https://github.com",
        snapshot_dir: str = "snapshots",
    ):
        super().__init__(source_id=source_id, base_url=base_url, snapshot_dir=snapshot_dir)

    def fetch(self, url: str) -> str:
        """Retrieves raw HTML from public GitHub hiring repositories without exceeding rate limits."""
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": "Mozilla/5.0 (compatible; OutreachBot/1.0)",
                "Accept": "text/html,application/xhtml+xml",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as response:
                return response.read().decode("utf-8", errors="replace")
        except Exception as exc:
            status = self._extract_status_code(exc)
            if status == 429:
                self.is_rate_limited = True
                raise RateLimitedError(f"Rate limited while fetching {url}") from exc
            if status == 403:
                raise AccessDeniedError(f"Access denied or private repo at {url}") from exc
            raise NetworkTimeoutError(f"Failed to fetch {url}: {exc}") from exc

    def _parse_experience(self, text: str) -> tuple[Optional[int], Optional[int]]:
        """Extracts min and max years of experience from text."""
        if not text:
            return None, None
        clean = text.lower()
        if "fresher" in clean or "entry" in clean or "0 year" in clean:
            range_match = re.search(r"(\d+)\s*[-–to]+\s*(\d+)", clean)
            if range_match:
                return int(range_match.group(1)), int(range_match.group(2))
            return 0, 1

        range_match = re.search(r"(\d+)\s*[-–to]+\s*(\d+)", clean)
        if range_match:
            return int(range_match.group(1)), int(range_match.group(2))

        single_match = re.search(r"(\d+)\+?\s*(?:yrs?|years?)", clean)
        if single_match:
            val = int(single_match.group(1))
            return val, None

        return None, None

    def parse(self, content: str) -> List[Dict[str, Any]]:
        """Parses HTML tables or job listing items from GitHub README / job boards."""
        if not content or not content.strip():
            return []

        soup = BeautifulSoup(content, "html.parser")
        jobs: List[Dict[str, Any]] = []

        tables = soup.find_all("table")
        for table in tables:
            headers = [th.get_text(strip=True).lower() for th in table.find_all("th")]
            rows = table.find_all("tr")
            for row in rows:
                cells = row.find_all("td")
                if not cells:
                    continue

                cell_texts = [c.get_text(" ", strip=True) for c in cells]
                link_tag = row.find("a", href=True)
                source_url = link_tag["href"] if link_tag else self.base_url
                if source_url.startswith("/"):
                    source_url = f"{self.base_url.rstrip('/')}{source_url}"

                org_name = cell_texts[0] if len(cell_texts) > 0 else "Unknown"
                title = cell_texts[1] if len(cell_texts) > 1 else "Software Engineer"
                location = cell_texts[2] if len(cell_texts) > 2 else "Remote"
                exp_text = cell_texts[3] if len(cell_texts) > 3 else ""
                description = cell_texts[4] if len(cell_texts) > 4 else f"{title} at {org_name}"

                for idx, h in enumerate(headers):
                    if idx >= len(cell_texts):
                        break
                    if "company" in h or "org" in h:
                        org_name = cell_texts[idx]
                    elif "role" in h or "title" in h or "position" in h:
                        title = cell_texts[idx]
                    elif "loc" in h or "city" in h:
                        location = cell_texts[idx]
                    elif "exp" in h or "yoe" in h:
                        exp_text = cell_texts[idx]
                    elif "desc" in h or "note" in h or "skill" in h:
                        description = cell_texts[idx]

                exp_min, exp_max = self._parse_experience(f"{exp_text} {title} {description}")

                jobs.append(
                    {
                        "organization_name": org_name,
                        "title": title,
                        "description": description,
                        "experience_min": exp_min,
                        "experience_max": exp_max,
                        "location": location,
                        "source_url": source_url,
                        "source_name": self.SOURCE_NAME,
                    }
                )

        if not jobs:
            self._save_snapshot(content)
            raise SelectorNotFoundError("No job tables or listings found in GitHub HTML content.")

        return jobs