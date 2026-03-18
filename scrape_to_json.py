"""Scrape jobs and output as JSON."""

import asyncio
import json
import logging
from scraper import scrape_all_jobs

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
LOGGER = logging.getLogger(__name__)


async def scrape_and_save_json():
    """Scrape all jobs and save to JSON file."""
    LOGGER.info("Scraping jobs...")
    
    jobs = await asyncio.to_thread(scrape_all_jobs)
    
    LOGGER.info(f"Found {len(jobs)} jobs")
    
    # Save to JSON
    output_file = "jobs.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(jobs, f, indent=2, ensure_ascii=False)
    
    LOGGER.info(f"✅ Saved to {output_file}")
    
    # Print summary
    print("\n" + "="*70)
    print("📊 SUMMARY")
    print("="*70)
    print(f"Total jobs: {len(jobs)}")
    print(f"Output file: {output_file}")
    
    sources = {}
    for job in jobs:
        source = job.get("source", "unknown")
        sources[source] = sources.get(source, 0) + 1
    
    print("\nJobs by source:")
    for source, count in sorted(sources.items()):
        print(f"  - {source}: {count}")
    
    if jobs:
        print("\nSample (first job):")
        print(json.dumps(jobs[0], indent=2, ensure_ascii=False))
    
    print("="*70)


if __name__ == "__main__":
    asyncio.run(scrape_and_save_json())
