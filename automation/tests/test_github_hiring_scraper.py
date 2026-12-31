from pathlib import Path
import pytest

from automation.scrapers.base import BaseScraper, SelectorNotFoundError
from automation.scrapers.registry import _SCRAPER_CLASS_MAP, is_source_approved
from automation.scrapers.sources.github_hiring import GitHubHiringScraper

FIXTURE_PATH = Path(__file__).parent / "fixtures" / "github_hiring_sample.html"

def test_github_hiring_scraper_subclasses_base():
    scraper = GitHubHiringScraper()
    assert isinstance(scraper, BaseScraper)
    assert scraper.source_id == "github_hiring"

def test_github_hiring_registered_in_registry():
    assert is_source_approved("github_hiring") is True
    assert _SCRAPER_CLASS_MAP.get("github_hiring") is GitHubHiringScraper

def test_parse_offline_html_fixture():
    html_content = FIXTURE_PATH.read_text(encoding="utf-8")
    scraper = GitHubHiringScraper()
    results = scraper.parse(html_content)

    assert len(results) == 2

    first = results[0]
    assert first["organization_name"] == "Acme Cloud"
    assert first["title"] == "Backend Python Developer"
    assert first["location"] == "Bengaluru, India"
    assert first["experience_min"] == 0
    assert first["experience_max"] == 2
    assert "FastAPI" in first["description"]
    assert first["source_url"] == "https://github.com"
    assert first["source_name"] == "github_hiring"

    second = results[1]
    assert second["organization_name"] == "Nova AI"
    assert second["experience_min"] == 0
    assert second["experience_max"] == 1
    assert second["source_url"] == "https://github.com"
    assert second["source_name"] == "github_hiring"

def test_parse_empty_raises_selector_error(tmp_path):
    scraper = GitHubHiringScraper(snapshot_dir=str(tmp_path))
    with pytest.raises(SelectorNotFoundError):
        scraper.parse("<html><body><p>No tables here</p></body></html>")