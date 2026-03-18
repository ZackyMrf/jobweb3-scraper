# 📖 Usage Guide

Practical examples and how-to guides for jobweb3-scraper.

## Table of Contents

1. [Quick Start](#quick-start)
2. [Running Services](#running-services)
3. [API Usage](#api-usage)
4. [Database Queries](#database-queries)
5. [Scraper Details](#scraper-details)
6. [Export & Integration](#export--integration)
7. [Advanced Usage](#advanced-usage)

---

## Quick Start

### Simplest Setup (5 minutes)

```bash
# 1. Install (one-time)
pip install -r requirements.txt

# 2. Start API
python3 api.py

# 3. Open browser
# Visit: http://localhost:8000/docs
```

Done! Now you have:
- ✅ API running on port 8000
- ✅ Interactive documentation at `/docs`
- ✅ Jobs endpoint at `/api/jobs`

### Simplest Background Scraper

```bash
# In another terminal:
python3 main.py

# Scrapes jobs every 2 hours automatically
# Press Ctrl+C to stop
```

---

## Running Services

### Option 1: Run Services Separately

**Terminal 1 - Background Scraper**
```bash
python3 main.py

# Output:
# 2026-03-18 10:00:00.123 | INFO | Scraper cycle started
# 2026-03-18 10:00:05.456 | INFO | Scraped 23 jobs total
# 2026-03-18 10:00:05.789 | INFO | Inserted 5 new jobs
# 2026-03-18 10:00:06.012 | INFO | Next cycle in 7200 seconds
```

**Terminal 2 - API Server**
```bash
python3 api.py

# Output:
# INFO:     Started server process [12345]
# INFO:     Waiting for application startup.
# INFO:     Application startup complete.
# INFO:     Uvicorn running on http://0.0.0.0:8000
```

**Terminal 3 - Use API**
```bash
# Query jobs
curl http://localhost:8000/api/jobs | python -m json.tool

# Search for Solidity
curl "http://localhost:8000/api/jobs?category=solidity" | python -m json.tool

# Get statistics
curl http://localhost:8000/api/stats | python -m json.tool
```

### Option 2: Run All at Once

```bash
# Windows
start-all.bat

# macOS/Linux
bash start-all.sh
```

Services start in new terminals:
- Scraper (Terminal 1)
- API (Terminal 2)
- Browser opens to http://localhost:3000

### Option 3: Single Command Test

```bash
# Just get jobs once (no background service)
python3 << 'EOF'
from scraper import scrape_all
jobs = scrape_all()
print(f"Found {len(jobs)} jobs:")
for job in jobs[:5]:
    print(f"  - {job['title']} @ {job['company']}")
EOF
```

---

## API Usage

### Using curl

#### 1. Get All Jobs (Basic)
```bash
curl http://localhost:8000/api/jobs
```

#### 2. Filter by Source
```bash
# Get only Solana jobs
curl "http://localhost:8000/api/jobs?source=solana"

# Get only Remote3 jobs
curl "http://localhost:8000/api/jobs?source=remote3"
```

#### 3. Filter by Category
```bash
# Get Solidity jobs
curl "http://localhost:8000/api/jobs?category=solidity"

# Get DevOps jobs
curl "http://localhost:8000/api/jobs?category=devops"

# Get Web3 jobs
curl "http://localhost:8000/api/jobs?category=web3"
```

#### 4. Combine Filters
```bash
# Solana + Solidity jobs
curl "http://localhost:8000/api/jobs?source=solana&category=solidity"

# Remote3 + Web3 + limit 5
curl "http://localhost:8000/api/jobs?source=remote3&category=web3&limit=5"
```

#### 5. Search by Keyword
```bash
# Search for "Senior"
curl "http://localhost:8000/api/jobs?search=Senior"

# Search for "Lagos" (location)
curl "http://localhost:8000/api/jobs?search=Lagos"

# Combine search with filter
curl "http://localhost:8000/api/jobs?search=Developer&source=solana"
```

#### 6. Pagination
```bash
# Get 10 results per page
curl "http://localhost:8000/api/jobs?limit=10"

# Get page 2 (skip first 10)
curl "http://localhost:8000/api/jobs?limit=10&offset=10"

# Get page 3 (skip first 20)
curl "http://localhost:8000/api/jobs?limit=10&offset=20"
```

#### 7. Get Statistics
```bash
# All statistics
curl http://localhost:8000/api/stats

# Just categories
curl http://localhost:8000/api/categories

# Just sources
curl http://localhost:8000/api/sources
```

#### 8. Pretty Print JSON
```bash
# Install jq first: brew install jq (macOS) or apt-get install jq (Linux)
curl http://localhost:8000/api/jobs | jq .

# Pretty print with colors
curl http://localhost:8000/api/jobs | jq '.' | less
```

### Using Python

#### 1. Simple Request
```python
import requests

response = requests.get("http://localhost:8000/api/jobs")
jobs = response.json()
print(f"Total jobs: {jobs['total']}")
```

#### 2. With Filters
```python
import requests

params = {
    "source": "solana",
    "category": "solidity",
    "limit": 10
}
response = requests.get("http://localhost:8000/api/jobs", params=params)
jobs = response.json()

for job in jobs['jobs']:
    print(f"{job['title']} @ {job['company']}")
```

#### 3. Pagination Loop
```python
import requests

limit = 20
offset = 0
all_jobs = []

while True:
    response = requests.get(
        "http://localhost:8000/api/jobs",
        params={"limit": limit, "offset": offset}
    )
    data = response.json()
    
    if not data['jobs']:
        break
    
    all_jobs.extend(data['jobs'])
    offset += limit

print(f"Retrieved {len(all_jobs)} jobs total")
```

#### 4. Filter and Save
```python
import requests
import json

# Get Solidity jobs
response = requests.get(
    "http://localhost:8000/api/jobs",
    params={"category": "solidity"}
)

jobs = response.json()['jobs']

# Save to file
with open("solidity_jobs.json", "w") as f:
    json.dump(jobs, f, indent=2)

print(f"Saved {len(jobs)} Solidity jobs to solidity_jobs.json")
```

### Using Browser

Visit `http://localhost:8000/docs` for interactive API explorer.

Features:
- 🎯 Try all endpoints
- 📖 See parameters
- 💾 View responses
- 📋 Copy curl commands

---

## Database Queries

### Direct Database Access

#### 1. List All Jobs
```python
from database import Database

db = Database()
cursor = db.cursor

# Get all jobs
jobs = cursor.execute("""
    SELECT title, company, source, category_tag, url 
    FROM jobs 
    LIMIT 10
""").fetchall()

for job in jobs:
    print(f"{job[0]} @ {job[1]} ({job[2]})")
```

#### 2. Count Jobs by Source
```python
from database import Database

db = Database()
cursor = db.cursor

results = cursor.execute("""
    SELECT source, COUNT(*) as count 
    FROM jobs 
    GROUP BY source
    ORDER BY count DESC
""").fetchall()

for source, count in results:
    print(f"{source}: {count} jobs")
```

#### 3. Search Jobs
```python
from database import Database

db = Database()
cursor = db.cursor

# Search for jobs containing keyword
keyword = "Solidity"
results = cursor.execute("""
    SELECT title, company, url 
    FROM jobs 
    WHERE title LIKE ? OR company LIKE ?
    LIMIT 10
""", (f"%{keyword}%", f"%{keyword}%")).fetchall()

for job in results:
    print(f"{job[0]} @ {job[1]}")
    print(f"  URL: {job[2]}\n")
```

#### 4. Get Recent Jobs
```python
from database import Database

db = Database()
cursor = db.cursor

# Get jobs from last 24 hours
results = cursor.execute("""
    SELECT title, company, created_at 
    FROM jobs 
    WHERE created_at > datetime('now', '-1 day')
    ORDER BY created_at DESC
""").fetchall()

print(f"Found {len(results)} jobs in last 24 hours")
```

#### 5. Export to CSV
```python
import csv
from database import Database

db = Database()
cursor = db.cursor

# Get all jobs
jobs = cursor.execute("""
    SELECT title, company, location, salary, url, source, category_tag 
    FROM jobs
""").fetchall()

# Write to CSV
with open("jobs_export.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["Title", "Company", "Location", "Salary", "URL", "Source", "Category"])
    writer.writerows(jobs)

print(f"Exported {len(jobs)} jobs to jobs_export.csv")
```

---

## Scraper Details

### Manual Scraping

#### 1. Scrape Single Source
```python
from scraper import (
    scrape_solana_jobs,
    scrape_remote3,
    scrape_web3_career
)

# Scrape Solana
jobs = scrape_solana_jobs()
print(f"Solana: {len(jobs)} jobs")

# Scrape Remote3
jobs = scrape_remote3()
print(f"Remote3: {len(jobs)} jobs")

# Scrape Web3.Career
jobs = scrape_web3_career()
print(f"Web3.Career: {len(jobs)} jobs")
```

#### 2. Scrape All Sources
```python
from scraper import scrape_all

jobs = scrape_all()
print(f"Total scraped: {len(jobs)} jobs")

# Show categories
categories = {}
for job in jobs:
    cat = job.get('category_tag', 'other')
    categories[cat] = categories.get(cat, 0) + 1

for cat, count in sorted(categories.items(), key=lambda x: x[1], reverse=True):
    print(f"  {cat}: {count}")
```

#### 3. Scrape with Custom Loop
```python
from scraper import scrape_all
from database import Database

db = Database()

# Scrape
jobs = scrape_all()
print(f"Scraped {len(jobs)} jobs")

# Insert to database
inserted = 0
for job in jobs:
    count = db.insert_job(job)
    inserted += count

print(f"Inserted {inserted} new jobs")
print(f"Total in database: {db.cursor.execute('SELECT COUNT(*) FROM jobs').fetchone()[0]}")
```

### Scraper Configuration

Edit `config.py`:
```python
# Scraping interval (seconds)
SCRAPE_INTERVAL = 7200  # 2 hours

# User agent for requests
USER_AGENT = "Mozilla/5.0 ..."

# Request timeout
REQUEST_TIMEOUT = 30

# Number of retry attempts
MAX_RETRIES = 3
```

---

## Export & Integration

### Export to JSON

```bash
# Export all jobs to JSON
python3 scrape_to_json.py

# Output: jobs.json created with all jobs
```

Generated `jobs.json` can be used in:
- React/Vue applications
- Static site generators
- External APIs
- Data analysis tools

### Export to CSV

```python
import csv
from database import Database

db = Database()
cursor = db.cursor

# Export
jobs = cursor.execute("SELECT * FROM jobs").fetchall()
columns = [description[0] for description in cursor.description]

with open("jobs.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(columns)
    writer.writerows(jobs)

print("Exported to jobs.csv")
```

### Web Integration

#### React Component
```jsx
import { useEffect, useState } from 'react';

export default function JobBoard() {
  const [jobs, setJobs] = useState([]);

  useEffect(() => {
    fetch('http://localhost:8000/api/jobs?limit=20')
      .then(r => r.json())
      .then(data => setJobs(data.jobs));
  }, []);

  return (
    <div>
      {jobs.map(job => (
        <div key={job.id}>
          <h3>{job.title}</h3>
          <p>{job.company}</p>
          <a href={job.url}>View</a>
        </div>
      ))}
    </div>
  );
}
```

#### JavaScript Fetch
```javascript
// Get jobs
async function getJobs() {
  const response = await fetch('http://localhost:8000/api/jobs');
  const data = await response.json();
  return data.jobs;
}

// Usage
getJobs().then(jobs => {
  console.log(`Found ${jobs.length} jobs`);
  jobs.forEach(job => {
    console.log(`${job.title} @ ${job.company}`);
  });
});
```

---

## Advanced Usage

### Automated Job Posting to Telegram

```bash
# Send jobs to Telegram channel (requires .env configuration)
curl -X POST "http://localhost:8000/api/telegram/post-jobs" \
  -H "Content-Type: application/json" \
  -d '{"source": "solana", "limit": 5}'
```

### Custom Scraper Function

```python
from scraper import _fetch, _normalize_job
from bs4 import BeautifulSoup

def scrape_custom_source(url):
    """Custom scraper for new job source"""
    
    # Fetch page
    response = _fetch(url)
    if not response:
        return []
    
    soup = BeautifulSoup(response.text, "html.parser")
    jobs = []
    
    # Extract jobs (customize selector based on site)
    for job_elem in soup.select(".job-item"):
        job = _normalize_job(
            title=job_elem.select_one(".title").text.strip(),
            company=job_elem.select_one(".company").text.strip(),
            location=job_elem.select_one(".location").text.strip(),
            salary=job_elem.select_one(".salary").text.strip(),
            url=job_elem.select_one("a")["href"],
            source="custom_source"
        )
        jobs.append(job)
    
    return jobs

# Use it
jobs = scrape_custom_source("https://example.com/jobs")
print(f"Found {len(jobs)} jobs")
```

### Scheduled Tasks with APScheduler

```python
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from scraper import scrape_all
from database import Database
import asyncio

scheduler = AsyncIOScheduler()

async def scheduled_task():
    print("Running scheduled scrape...")
    jobs = scrape_all()
    db = Database()
    for job in jobs:
        db.insert_job(job)
    print(f"Inserted {len(jobs)} jobs")

# Schedule task every hour
scheduler.add_job(scheduled_task, 'interval', hours=1)

# Start scheduler
scheduler.start()

# Keep running
asyncio.get_event_loop().run_forever()
```

### Performance Monitoring

```python
import time
from scraper import scrape_all
from database import Database

def monitor_scraper():
    start = time.time()
    
    # Scrape
    jobs = scrape_all()
    scrape_time = time.time() - start
    
    # Insert
    db = Database()
    insert_start = time.time()
    for job in jobs:
        db.insert_job(job)
    insert_time = time.time() - insert_start
    
    # Report
    total_time = time.time() - start
    print(f"Scrape: {scrape_time:.2f}s")
    print(f"Insert: {insert_time:.2f}s")
    print(f"Total: {total_time:.2f}s")
    print(f"Rate: {len(jobs)/scrape_time:.1f} jobs/sec")

monitor_scraper()
```

---

## Scheduling with Cron (Linux/macOS)

```bash
# Edit crontab
crontab -e

# Add scraper job (runs every 2 hours)
0 */2 * * * cd /path/to/jobweb3-scraper && python3 main.py >> logs/scraper.log 2>&1

# Add API job (runs at startup)
@reboot cd /path/to/jobweb3-scraper && python3 api.py >> logs/api.log 2>&1
```

---

## Windows Task Scheduler

1. Open Task Scheduler
2. Create Basic Task
3. Set Trigger: "Repeat every 2 hours"
4. Set Action: "Start program" → `python3` with args `C:\path\to\main.py`
5. Set to run with highest privileges

---

## Performance Tips

1. **Limit Database Queries**: Use `LIMIT` clause
   ```python
   cursor.execute("SELECT * FROM jobs LIMIT 1000")
   ```

2. **Use Pagination in API**: Always add `limit`
   ```bash
   curl "http://localhost:8000/api/jobs?limit=50"
   ```

3. **Cache Results**: Store API responses in memory/Redis
   ```python
   from functools import lru_cache
   
   @lru_cache(maxsize=100)
   def get_stats():
       return fetch_stats()
   ```

4. **Index Database**: Add indexes for common queries
   ```python
   db.cursor.execute("""
       CREATE INDEX IF NOT EXISTS idx_source 
       ON jobs(source)
   """)
   ```

---

## Debugging

### Enable Verbose Logging

```python
import logging

# Set to DEBUG level
logging.basicConfig(level=logging.DEBUG)

# Now run scraper
from main import run_cycle
asyncio.run(run_cycle())
```

### See All Requests

```python
import httpx

# Enable logging
logging.basicConfig()
logging.getLogger("httpx").setLevel(logging.DEBUG)

# Now scrape
from scraper import scrape_all
jobs = scrape_all()
```

### Profile Code

```python
import cProfile
import pstats

profiler = cProfile.Profile()
profiler.enable()

# Run code
from scraper import scrape_all
jobs = scrape_all()

profiler.disable()
stats = pstats.Stats(profiler)
stats.sort_stats('cumulative')
stats.print_stats(10)  # Top 10 slowest functions
```

---

**Next Steps**:
- [API_ENDPOINTS.md](API_ENDPOINTS.md) - Complete API reference
- [INSTALLATION.md](INSTALLATION.md) - Setup guide
- [README.md](README.md) - Project overview

For questions, open a GitHub issue! 🚀
