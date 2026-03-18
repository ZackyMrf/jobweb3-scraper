"""Integrated API dengan Telegram posting untuk Web3 Job Bot (FastAPI)."""

from fastapi import FastAPI, Query, BackgroundTasks, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import asyncio
import json
import logging
import urllib.parse
import os
from datetime import datetime
from typing import Any
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger

from scraper import scrape_all_jobs
from database import JobDatabase, JobRecord
from telegram_poster import post_jobs
from config import load_settings, ConfigError

logging.basicConfig(level=logging.INFO)
LOGGER = logging.getLogger(__name__)

app = FastAPI(
    title="Web3 Job Bot API (with Telegram)",
    description="API untuk scraping, filtering, dan posting Web3/Crypto jobs ke Telegram",
    version="2.0.0"
)

# Add CORS middleware untuk allow requests dari frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins (dapat di-restrict untuk production)
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods
    allow_headers=["*"],  # Allow all headers
)

# Initialize database
db = JobDatabase()
db.initialize()

# Initialize scheduler
scheduler = AsyncIOScheduler()
scheduler_started = False

# Settings
try:
    settings = load_settings()
    telegram_available = True
except ConfigError as e:
    LOGGER.warning(f"Telegram not configured: {e}. API will work without Telegram.")
    telegram_available = False
    settings = None


def _to_job_record(job_dict: dict[str, Any]) -> JobRecord:
    """Convert a scraped dictionary to a JobRecord."""
    return JobRecord(
        title=str(job_dict.get("title", "Untitled role")).strip() or "Untitled role",
        company=str(job_dict.get("company", "Unknown company")).strip() or "Unknown company",
        location=str(job_dict.get("location", "Remote")).strip() or "Remote",
        salary=str(job_dict.get("salary", "Not disclosed")).strip() or "Not disclosed",
        url=str(job_dict.get("url", "")).strip(),
        category_tag=str(job_dict.get("category_tag", "general")).strip() or "general",
        source=str(job_dict.get("source", "unknown")).strip() or "unknown",
        posted_at=(
            str(job_dict.get("posted_at", "")).strip() if job_dict.get("posted_at") else None
        ),
    )


def filter_new_jobs(jobs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Filter out duplicate jobs."""
    new_jobs: list[dict[str, Any]] = []
    for job in jobs:
        url = str(job.get("url", "")).strip()
        if not url:
            continue
        company = str(job.get("company", "")).strip()
        title = str(job.get("title", "")).strip()
        job_hash = db.make_job_hash(company, title, url)
        if not db.has_job(job_hash):
            new_jobs.append(job)
    return new_jobs


def save_new_jobs(jobs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Save new jobs to database."""
    inserted_jobs: list[dict[str, Any]] = []
    for job in jobs:
        record = _to_job_record(job)
        if not record.url:
            continue
        if db.insert_job(record):
            inserted_jobs.append(job)
    return inserted_jobs


async def scheduled_job_cycle():
    """Background scheduler - scrape, dedupe, save, post to Telegram."""
    try:
        LOGGER.info("=== Scheduled Job Cycle Started ===")
        
        all_jobs = await asyncio.to_thread(scrape_all_jobs)
        LOGGER.info(f"Scraped {len(all_jobs)} jobs")
        
        new_jobs = await asyncio.to_thread(filter_new_jobs, all_jobs)
        LOGGER.info(f"Found {len(new_jobs)} new jobs after dedup")
        
        saved_jobs = await asyncio.to_thread(save_new_jobs, new_jobs)
        LOGGER.info(f"Saved {len(saved_jobs)} to database")
        
        if saved_jobs and telegram_available:
            await post_jobs(saved_jobs)
            LOGGER.info(f"Posted to Telegram: {len(saved_jobs)} jobs")
        
        LOGGER.info("=== Scheduled Job Cycle Complete ===")
    except Exception as e:
        LOGGER.exception(f"Scheduled cycle error: {e}")


@app.on_event("startup")
async def startup_event():
    """Start background scheduler on app startup."""
    global scheduler_started
    
    if telegram_available and settings:
        scheduler.add_job(
            scheduled_job_cycle,
            trigger=IntervalTrigger(hours=settings.job_check_interval_hours),
            max_instances=1,
            coalesce=True,
            misfire_grace_time=300,
        )
        scheduler.start()
        scheduler_started = True
        LOGGER.info(
            f"✅ Scheduler started. Running every {settings.job_check_interval_hours} hour(s)"
        )
    else:
        LOGGER.info("⚠️  Scheduler skipped (Telegram not configured)")


@app.on_event("shutdown")
async def shutdown_event():
    """Shutdown scheduler on app shutdown."""
    if scheduler_started:
        scheduler.shutdown(wait=False)
        LOGGER.info("Scheduler shut down")


@app.get("/")
async def root():
    """Health check endpoint."""
    return {
        "status": "ok",
        "service": "Web3 Job Bot API",
        "timestamp": datetime.now().isoformat()
    }


@app.get("/api/jobs")
async def get_all_jobs(
    source: str = Query(None, description="Filter by source (remote3, solana, etc)"),
    category: str = Query(None, description="Filter by category (solidity, frontend, backend, etc)"),
    limit: int = Query(100, ge=1, le=1000, description="Max results")
):
    """
    Get all scraped jobs with optional filtering.
    
    Query parameters:
    - source: Filter by job source (remote3, solana, cryptojobslist, web3career)
    - category: Filter by category tag (solidity, frontend, backend, marketing, general)
    - limit: Maximum number of results (1-1000, default 100)
    """
    LOGGER.info(f"GET /api/jobs - source={source}, category={category}, limit={limit}")
    
    jobs = await asyncio.to_thread(scrape_all_jobs)
    
    # Apply filters
    if source:
        jobs = [j for j in jobs if j.get("source", "").lower() == source.lower()]
    
    if category:
        jobs = [j for j in jobs if j.get("category_tag", "").lower() == category.lower()]
    
    # Apply limit
    jobs = jobs[:limit]
    
    return {
        "data": jobs,
        "total": len(jobs),
        "filters": {
            "source": source,
            "category": category,
            "limit": limit
        }
    }


@app.get("/api/jobs/{job_id}")
async def get_job_by_url(job_id: str):
    """Get a specific job by URL (URL-encoded)."""
    url = urllib.parse.unquote(job_id)
    
    LOGGER.info(f"GET /api/jobs/{job_id}")
    
    jobs = await asyncio.to_thread(scrape_all_jobs)
    job = next((j for j in jobs if j.get("url") == url), None)
    
    if not job:
        return JSONResponse(
            status_code=404,
            content={"error": "Job not found", "url": url}
        )
    
    return {"data": job}


@app.get("/api/sources")
async def get_sources():
    """Get list of all available job sources."""
    LOGGER.info("GET /api/sources")
    
    jobs = await asyncio.to_thread(scrape_all_jobs)
    
    sources = {}
    for job in jobs:
        source = job.get("source", "unknown")
        sources[source] = sources.get(source, 0) + 1
    
    return {
        "sources": sources,
        "total_sources": len(sources),
        "total_jobs": len(jobs)
    }


@app.get("/api/categories")
async def get_categories():
    """Get list of all job categories found."""
    LOGGER.info("GET /api/categories")
    
    jobs = await asyncio.to_thread(scrape_all_jobs)
    
    categories = {}
    for job in jobs:
        category = job.get("category_tag", "general")
        categories[category] = categories.get(category, 0) + 1
    
    return {
        "categories": categories,
        "total_categories": len(categories),
        "total_jobs": len(jobs)
    }


@app.post("/api/telegram/post-jobs")
async def post_jobs_to_telegram(
    source: str = Query(None, description="Post only jobs from this source"),
    category: str = Query(None, description="Post only jobs from this category"),
    limit: int = Query(5, ge=1, le=5, description="Max jobs to post (max 5)"),
    auto_save: bool = Query(True, description="Auto-save to database first")
):
    """
    Scrape jobs dan post ke Telegram channel.
    
    ⚠️  Requires TELEGRAM_BOT_TOKEN dan TELEGRAM_CHANNEL_ID configured
    
    Query parameters:
    - source: Filter by source (optional)
    - category: Filter by category (optional)
    - limit: Berapa job di-post (1-5, default 5)
    - auto_save: Simpan ke database sebelum post (default true)
    
    Returns:
    - count: Berapa job berhasil di-post
    - jobs: List of posted jobs
    - status: Success/error message
    """
    if not telegram_available:
        raise HTTPException(
            status_code=503,
            detail="Telegram not configured. Set TELEGRAM_BOT_TOKEN and TELEGRAM_CHANNEL_ID"
        )
    
    try:
        LOGGER.info(f"POST /api/telegram/post-jobs - source={source}, category={category}")
        
        # Scrape jobs
        all_jobs = await asyncio.to_thread(scrape_all_jobs)
        
        # Filter by source
        if source:
            all_jobs = [j for j in all_jobs if j.get("source", "").lower() == source.lower()]
        
        # Filter by category
        if category:
            all_jobs = [j for j in all_jobs if j.get("category_tag", "").lower() == category.lower()]
        
        # Apply limit
        jobs_to_post = all_jobs[:limit]
        
        if not jobs_to_post:
            return {
                "status": "no_jobs",
                "message": "No jobs found matching filters",
                "count": 0,
                "jobs": []
            }
        
        # Optional: Save to database first
        if auto_save:
            new_jobs = await asyncio.to_thread(filter_new_jobs, jobs_to_post)
            saved_jobs = await asyncio.to_thread(save_new_jobs, new_jobs)
            jobs_to_post = saved_jobs
            LOGGER.info(f"Saved {len(saved_jobs)} new jobs to database")
        
        # Post to Telegram
        await post_jobs(jobs_to_post)
        
        return {
            "status": "success",
            "message": f"Posted {len(jobs_to_post)} jobs to Telegram",
            "count": len(jobs_to_post),
            "jobs": jobs_to_post
        }
    
    except Exception as e:
        LOGGER.exception(f"Error posting to Telegram: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Error posting to Telegram: {str(e)}"
        )


@app.post("/api/telegram/run-cycle")
async def run_full_cycle(background_tasks: BackgroundTasks):
    """
    Run full cycle asynchronously: scrape -> dedupe -> save -> post to Telegram.
    
    Returns immediately, execution happens in background.
    Check logs for progress.
    """
    if not telegram_available:
        raise HTTPException(
            status_code=503,
            detail="Telegram not configured. Set TELEGRAM_BOT_TOKEN and TELEGRAM_CHANNEL_ID"
        )
    
    LOGGER.info("POST /api/telegram/run-cycle - background task queued")
    background_tasks.add_task(scheduled_job_cycle)
    
    return {
        "status": "queued",
        "message": "Job cycle started in background",
        "check_logs": "Monitor server logs for progress"
    }


@app.get("/api/telegram/status")
async def telegram_status():
    """Check Telegram configuration and connection status."""
    status = {
        "configured": telegram_available,
        "scheduler_running": scheduler_started,
    }
    
    if telegram_available:
        status.update({
            "bot_token": "***hidden***" if settings else None,
            "channel_id": "***hidden***" if settings else None,
            "check_interval_hours": settings.job_check_interval_hours if settings else None,
        })
    
    return status


@app.get("/api/stats")
async def get_stats():
    """Get statistics about scraped jobs."""
    LOGGER.info("GET /api/stats")
    
    jobs = await asyncio.to_thread(scrape_all_jobs)
    
    sources = {}
    categories = {}
    
    for job in jobs:
        source = job.get("source", "unknown")
        category = job.get("category_tag", "general")
        sources[source] = sources.get(source, 0) + 1
        categories[category] = categories.get(category, 0) + 1
    
    # Database stats
    total_in_db = db.get_total_jobs()
    
    return {
        "scrape_stats": {
            "total_jobs_scraped": len(jobs),
            "sources": sources,
            "categories": categories
        },
        "database_stats": {
            "total_jobs_stored": total_in_db,
            "max_rows": 50000,
            "retention_days": 7
        },
        "timestamp": datetime.now().isoformat()
    }


if __name__ == "__main__":
    import uvicorn
    import asyncio
    
    LOGGER.info("Starting Web3 Job Bot API...")
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )
