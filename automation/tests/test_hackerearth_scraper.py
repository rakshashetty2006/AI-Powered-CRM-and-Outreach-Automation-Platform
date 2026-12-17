
from pathlib import Path

from automation.scrapers.sources.hackerearth import HackerEarthScraper


def test_hackerearth_scraper_extracts_challenge_details():

    scraper = HackerEarthScraper(
        source_id=1,
        base_url="https://www.hackerearth.com/challenges/"
    )

    fixture_path = (
        Path(__file__).parent
        / "fixtures"
        / "hackerearth_sample.html"
    )

    html = fixture_path.read_text(encoding="utf-8")

    result = scraper.parse(html)

    assert len(result) == 3

    # First challenge - Python Hackathon
    assert result[0]["organization_name"] == "ABC Technologies"
    assert result[0]["title"] == "Python Hackathon"
    assert result[0]["description"] == "Build a Python project"
    assert result[0]["event_location"] == "Chennai"
    assert result[0]["event_start_date"] == "2026-12-20"
    assert result[0]["event_end_date"] == "2026-12-25"
    assert result[0]["source_url"] == (
        "https://www.hackerearth.com/challenges/python-hackathon/"
    )
    assert result[0]["source_name"] == "hackerearth"

    # Second challenge - Web Development Hackathon
    assert result[1]["organization_name"] == "XYZ Solutions"
    assert result[1]["title"] == "Web Development Hackathon"
    assert result[1]["description"] == "Create a responsive website"
    assert result[1]["event_location"] == "Bangalore"
    assert result[1]["event_start_date"] == "2026-12-22"
    assert result[1]["event_end_date"] == "2026-12-28"
    assert result[1]["source_url"] == (
        "https://www.hackerearth.com/challenges/web-development/"
    )
    assert result[1]["source_name"] == "hackerearth"

    # Third challenge - Python Developer Hiring Challenge
    assert result[2]["organization_name"] == "Tech Solutions"
    assert result[2]["title"] == "Python Developer Hiring Challenge"
    assert result[2]["description"] == (
        "Solve Python programming problems "
        "to demonstrate your development skills."
    )
    assert result[2]["event_location"] == "Remote"
    assert result[2]["event_start_date"] == "2026-12-24"
    assert result[2]["event_end_date"] == "2026-12-30"
    assert result[2]["source_url"] == (
        "https://www.hackerearth.com/challenges/python-developer-hiring/"
    )
    assert result[2]["source_name"] == "hackerearth"


def test_hackerearth_scraper_prevents_duplicate_urls():

    scraper = HackerEarthScraper(
        source_id=1,
        base_url="https://www.hackerearth.com/challenges/"
    )

    html = """
    <article class="challenge-card">
        <h2 class="challenge-title">Python Hackathon</h2>
        <a href="/challenges/python-hackathon/">View</a>
    </article>

    <article class="challenge-card">
        <h2 class="challenge-title">Python Hackathon</h2>
        <a href="/challenges/python-hackathon/">View</a>
    </article>
    """

    result = scraper.parse(html)

    assert len(result) == 1
    assert result[0]["title"] == "Python Hackathon"


def test_hackerearth_scraper_handles_missing_fields():

    scraper = HackerEarthScraper(
        source_id=1,
        base_url="https://www.hackerearth.com/challenges/"
    )

    html = """
    <article class="challenge-card">
        <h2 class="challenge-title">
            AI Hackathon
        </h2>
    </article>
    """

    result = scraper.parse(html)

    assert len(result) == 1
    assert result[0]["title"] == "AI Hackathon"
    assert result[0]["organization_name"] == ""
    assert result[0]["description"] == ""
    assert result[0]["event_location"] == ""
    assert result[0]["event_start_date"] == ""
    assert result[0]["event_end_date"] == ""
    assert result[0]["source_url"] == ""
    assert result[0]["source_name"] == "hackerearth"


def test_hackerearth_scraper_handles_empty_html():

    scraper = HackerEarthScraper(
        source_id=1,
        base_url="https://www.hackerearth.com/challenges/"
    )

    result = scraper.parse("")

    assert result == []


def test_hackerearth_scraper_ignores_unrelated_content():

    scraper = HackerEarthScraper(
        source_id=1,
        base_url="https://www.hackerearth.com/challenges/"
    )

    html = """
    <article>
        <h2>Unrelated Article</h2>
        <p>This is not a challenge.</p>
    </article>

    <div class="sidebar">
        <h2>Other Content</h2>
    </div>
    """

    result = scraper.parse(html)

    assert result == []
