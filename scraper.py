"""
Production-grade scrapers for Web3 job sources.

Sources:
1) CryptoJobsList
2) Web3.career (HTML fallback)
3) Remote3
4) Solana Jobs

Improvements:
- follow_redirects=True
- Browser-like headers
- Structured logging
- Safer JSON handling
- Per-source health visibility
"""

from __future__ import annotations

import logging
from typing import Any
from urllib.parse import urljoin

import httpx
from bs4 import BeautifulSoup

LOGGER = logging.getLogger(__name__)

TIMEOUT_SECONDS = 15.0

CRYPTOJOBSLIST_URL = "https://cryptojobslist.com/jobs-json"
WEB3_CAREER_URL = "https://web3.career"
REMOTE3_URL = "https://www.remote3.co/web3-jobs"
SOLANA_JOBS_URL = "https://jobs.solana.com"

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/json",
    "Accept-Language": "en-US,en;q=0.9",
    "Connection": "keep-alive",
}


# ---------------------------------------------------------
# Utility helpers
# ---------------------------------------------------------

def _safe_str(value: Any, default: str = "") -> str:
    if value is None:
        return default
    text = str(value).strip()
    return text if text else default


def _category_tag_from_text(title: str, company: str, source: str) -> str:
    blob = f"{title} {company} {source}".lower()
    if any(token in blob for token in ("solidity", "smart contract", "evm")):
        return "solidity"
    if any(token in blob for token in ("rust", "solana", "anchor")):
        return "solana"
    if any(token in blob for token in ("frontend", "react", "typescript")):
        return "frontend"
    if any(token in blob for token in ("python", "backend", "infra", "devops")):
        return "backend"
    if any(token in blob for token in ("marketing", "growth", "community")):
        return "marketing"
    return "general"


def _normalize_job(
    *,
    title: str,
    company: str,
    location: str,
    salary: str,
    url: str,
    source: str,
    posted_at: str | None = None,
) -> dict[str, str | None]:

    clean_title = _safe_str(title, "Untitled role")
    clean_company = _safe_str(company, "Unknown company")
    clean_location = _safe_str(location, "Remote")
    clean_salary = _safe_str(salary, "Not disclosed")
    clean_url = _safe_str(url)

    return {
        "title": clean_title,
        "company": clean_company,
        "location": clean_location,
        "salary": clean_salary,
        "url": clean_url,
        "category_tag": _category_tag_from_text(clean_title, clean_company, source),
        "source": source,
        "posted_at": _safe_str(posted_at) if posted_at else None,
    }


def _fetch(url: str) -> httpx.Response | None:
    try:
        with httpx.Client(
            timeout=TIMEOUT_SECONDS,
            headers=DEFAULT_HEADERS,
            follow_redirects=True,
        ) as client:
            response = client.get(url)
            response.raise_for_status()
            LOGGER.info("Fetched %s bytes from %s", len(response.content), response.url)
            return response
    except Exception as exc:
        LOGGER.exception("Fetch failed for %s: %s", url, exc)
        return None


# ---------------------------------------------------------
# Scrapers
# ---------------------------------------------------------

def scrape_cryptojobslist() -> list[dict[str, str | None]]:
    try:
        response = _fetch(CRYPTOJOBSLIST_URL)
        if not response:
            return []

        payload = response.json()

        if isinstance(payload, dict):
            LOGGER.info("CryptoJobsList JSON keys: %s", payload.keys())
            records = payload.get("jobs") or payload.get("data") or []
        else:
            records = payload

        jobs = []

        for item in records:
            if not isinstance(item, dict):
                continue

            raw_url = (
                item.get("url")
                or item.get("jobUrl")
                or item.get("slug")
            )

            job_url = _safe_str(raw_url)
            if job_url and not job_url.startswith("http"):
                job_url = urljoin("https://cryptojobslist.com/", job_url)

            jobs.append(
                _normalize_job(
                    title=item.get("title") or item.get("jobTitle"),
                    company=item.get("company") or item.get("companyName"),
                    location=item.get("location"),
                    salary=item.get("salary") or item.get("salaryRange"),
                    url=job_url,
                    source="cryptojobslist",
                    posted_at=item.get("publishedAt") or item.get("date"),
                )
            )

        return [job for job in jobs if job["url"]]
    except Exception as exc:
        LOGGER.exception("scrape_cryptojobslist failed: %s", exc)
        return []


def scrape_web3_career() -> list[dict[str, str | None]]:
    try:
        response = _fetch(WEB3_CAREER_URL)
        if not response:
            return []

        html = response.text
        soup = BeautifulSoup(html, "html.parser")

        jobs = []
        job_links = soup.select("a[href*='/job']")

        seen = set()

        for link in job_links:
            href = _safe_str(link.get("href"))
            job_url = urljoin(WEB3_CAREER_URL, href)

            if not job_url or job_url in seen:
                continue
            seen.add(job_url)

            # Extract title
            title = _safe_str(link.get_text(" ", strip=True))

            # Try to extract company from parent container
            company = "Unknown company"
            
            # Look for company in parent elements
            parent = link.find_parent(["div", "article", "section"], 
                class_=lambda x: x and any(c in str(x).lower() for c in ["job", "listing", "card", "post"]))
            
            if parent:
                # Try to find company element within parent
                company_elem = parent.find(["strong", "b", "a", "span", "p"], 
                    class_=lambda x: x and any(c in str(x).lower() for c in ["company", "org", "employer"]))
                if company_elem:
                    company_text = _safe_str(company_elem.get_text(strip=True))
                    if company_text and company_text != title:
                        company = company_text
                
                # Try siblings or next elements
                if company == "Unknown company":
                    next_sibling = link.find_next(["strong", "b", "p", "span"])
                    if next_sibling:
                        company_text = _safe_str(next_sibling.get_text(strip=True))
                        if company_text and len(company_text) < 100:
                            company = company_text

            jobs.append(
                _normalize_job(
                    title=title,
                    company=company,
                    location="Remote",
                    salary="Not disclosed",
                    url=job_url,
                    source="web3career",
                )
            )

        return jobs
    except Exception as exc:
        LOGGER.exception("scrape_web3_career failed: %s", exc)
        return []


def scrape_remote3() -> list[dict[str, str | None]]:
    try:
        response = _fetch(REMOTE3_URL)
        if not response:
            return []

        soup = BeautifulSoup(response.text, "html.parser")

        jobs = []
        # Try to find job listing containers
        job_containers = soup.select("[class*='job'], [class*='listing'], .job-item, .listing-item, [data-job-id]")
        
        # If containers not found, fallback to links
        if not job_containers:
            job_containers = soup.select("a[href*='/job']")

        seen = set()

        for container in job_containers:
            # Extract job URL
            link = container.find("a", href=True)
            if not link:
                link = container if container.name == "a" else None
                
            if not link:
                continue

            href = _safe_str(link.get("href"))
            job_url = urljoin(REMOTE3_URL, href)

            if not job_url or job_url in seen:
                continue
            seen.add(job_url)

            # Extract title - primary heading or link text
            title = "Untitled role"
            heading = container.find(["h2", "h3", "h4"])
            if heading:
                title = _safe_str(heading.get_text(strip=True))
            else:
                title = _safe_str(link.get_text(strip=True))

            # Extract company name
            company = "Unknown company"
            
            # Try multiple strategies to find company
            # 1. Look for element with company/employer/org class
            company_elem = container.find(["p", "span", "div"], 
                class_=lambda x: x and any(c in str(x).lower() for c in ["company", "org", "employer", "host"]))
            if company_elem:
                company_text = _safe_str(company_elem.get_text(strip=True))
                if company_text:
                    company = company_text
            
            # 2. If still unknown, look at text nodes near link
            if company == "Unknown company":
                parent_text = container.get_text(" ", strip=True)
                text_parts = parent_text.split()
                # Try to find company name (usually 1-3 words)
                for i, part in enumerate(text_parts):
                    if i > 0 and title not in part and len(part) > 2:
                        potential_company = " ".join(text_parts[max(0, i-1):i+2]).strip()
                        if len(potential_company) < 80 and title not in potential_company:
                            company = potential_company
                            break

            jobs.append(
                _normalize_job(
                    title=title,
                    company=company,
                    location="Remote",
                    salary="Not disclosed",
                    url=job_url,
                    source="remote3",
                )
            )

        return jobs
    except Exception as exc:
        LOGGER.exception("scrape_remote3 failed: %s", exc)
        return []


def scrape_solana_jobs() -> list[dict[str, str | None]]:
    try:
        response = _fetch(SOLANA_JOBS_URL)
        if not response:
            return []

        soup = BeautifulSoup(response.text, "html.parser")

        jobs = []
        links = soup.select("a[href*='job']")

        seen = set()

        for link in links:
            href = _safe_str(link.get("href"))
            job_url = urljoin(SOLANA_JOBS_URL, href)

            if not job_url or job_url in seen:
                continue
            seen.add(job_url)

            # Extract title
            title = _safe_str(link.get_text(" ", strip=True))

            # Try to extract company name
            company = "Unknown company"
            
            # Strategy 1: Extract from URL path (e.g., /companies/anza-2/jobs/...)
            if "/companies/" in job_url:
                try:
                    parts = job_url.split("/companies/")
                    if len(parts) > 1:
                        company_part = parts[1].split("/")[0]
                        # Convert kebab-case to Title Case
                        company = " ".join(word.capitalize() for word in company_part.split("-"))
                except:
                    pass
            
            # Strategy 2: Look for company element in parent
            if company == "Unknown company":
                parent = link.find_parent(class_=lambda x: x and any(c in str(x).lower() for c in ["job", "listing", "card"]))
                if parent:
                    company_elem = parent.find(["strong", "b", "p", "span"], 
                        class_=lambda x: x and any(c in str(x).lower() for c in ["company", "org", "employer"]))
                    if company_elem:
                        company_text = _safe_str(company_elem.get_text(strip=True))
                        if company_text and company_text != title:
                            company = company_text

            jobs.append(
                _normalize_job(
                    title=title,
                    company=company,
                    location="Remote",
                    salary="Not disclosed",
                    url=job_url,
                    source="solana",
                )
            )

        return jobs
    except Exception as exc:
        LOGGER.exception("scrape_solana_jobs failed: %s", exc)
        return []


# ---------------------------------------------------------
# Aggregator
# ---------------------------------------------------------

def scrape_all_jobs() -> list[dict[str, str | None]]:
    jobs: list[dict[str, str | None]] = []

    for name, fn in [
        ("cryptojobslist", scrape_cryptojobslist),
        ("web3career", scrape_web3_career),
        ("remote3", scrape_remote3),
        ("solana", scrape_solana_jobs),
    ]:
        try:
            source_jobs = fn()
            LOGGER.info("Source %s returned %d jobs", name, len(source_jobs))
            jobs.extend(source_jobs)
        except Exception as exc:
            LOGGER.exception("Source %s crashed: %s", name, exc)

    LOGGER.info("Total jobs before dedupe: %d", len(jobs))
    return jobs
