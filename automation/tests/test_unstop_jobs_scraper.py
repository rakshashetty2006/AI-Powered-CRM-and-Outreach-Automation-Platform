from pathlib import Path

from automation.scrapers.sources.unstop_jobs import UnstopJobsScraper


def test_unstop_jobs_parser():

    # Read the offline HTML fixture
    fixture_path = (
        Path(__file__).parent
        / "fixtures"
        / "unstop_jobs_sample.html"
    )

    html_content = fixture_path.read_text(encoding="utf-8")

    # Create scraper
    scraper = UnstopJobsScraper(
        source_id="unstop_jobs",
        base_url="https://unstop.com/jobs"
    )

    # Parse HTML
    jobs = scraper.parse(html_content)

    # Check number of jobs
    assert len(jobs) == 2

    # Check first job
    first_job = jobs[0]

    assert first_job["organization_name"] == "ABC Technologies"
    assert first_job["title"] == "Python Developer Intern"
    assert first_job["experience_min"] == 0
    assert first_job["experience_max"] == 1
    assert first_job["salary_text"] == "₹10,000 per month"
    assert first_job["location"] == "Hyderabad"
    assert first_job["source_name"] == "unstop_jobs"

    # Check second job
    second_job = jobs[1]

    assert second_job["organization_name"] == "XYZ Solutions"
    assert second_job["title"] == "Data Analyst Intern"
    assert second_job["location"] == "Bangalore"