# 📡 API Documentation

Complete reference for jobweb3-scraper API endpoints.

## Base URL

```
http://localhost:8000
```

## API Standards

- **Format**: JSON
- **Authentication**: None (optional to add)
- **Rate Limiting**: None (optional to add)
- **CORS**: Enabled for all origins

---

## Table of Contents

1. [Jobs Endpoints](#jobs-endpoints)
2. [Statistics Endpoints](#statistics-endpoints)
3. [Telegram Endpoints](#telegram-endpoints-optional)
4. [Response Formats](#response-formats)
5. [Filter Examples](#filter-examples)
6. [Error Handling](#error-handling)

---

## Jobs Endpoints

### GET /api/jobs

Retrieve job listings with optional filters.

#### Request

```bash
GET /api/jobs?source=solana&category=solidity&search=developer&limit=10
```

#### Query Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| source | string | No | - | Filter by job source (solana, remote3, web3career, cryptojobslist) |
| category | string | No | - | Filter by category (solidity, web3, devops, backend, frontend, fullstack, security, other) |
| search | string | No | - | Search term in job titles |
| limit | integer | No | 50 | Results per page (max: 200) |
| offset | integer | No | 0 | Number of results to skip (for pagination) |

#### Response - Success (200)

```json
{
  "total": 142,
  "count": 10,
  "limit": 10,
  "offset": 0,
  "jobs": [
    {
      "id": 1,
      "title": "Senior Solidity Developer",
      "company": "Anza",
      "location": "Remote",
      "salary": "Not disclosed",
      "url": "https://jobs.solana.com/companies/anza-2/jobs/...",
      "category_tag": "solidity",
      "source": "solana",
      "posted_at": null,
      "created_at": "2026-03-18T14:18:00"
    },
    {
      "id": 2,
      "title": "Web3 Solidity Bootcamp - Job Guaranteed 💯",
      "company": "Metana (Sponsored) Web3",
      "location": "Remote",
      "salary": "Not disclosed",
      "url": "https://metana.io/web3-solidity-bootcamp-ethereum-blockchain/?utm_source=remote3",
      "category_tag": "solidity",
      "source": "remote3",
      "posted_at": null,
      "created_at": "2026-03-18T14:18:00"
    }
  ]
}
```

#### Response - Error (400)

```json
{
  "detail": "Invalid category: invalid_category. Valid options: solidity, web3, devops, ..."
}
```

#### Examples

**1. Get all Solana jobs**
```bash
curl "http://localhost:8000/api/jobs?source=solana"
```

**2. Search for Solidity developers**
```bash
curl "http://localhost:8000/api/jobs?category=solidity&search=developer"
```

**3. Get paginated results (20 per page, page 2)**
```bash
curl "http://localhost:8000/api/jobs?limit=20&offset=20"
```

**4. Filter by Remote3 + Web3 category**
```bash
curl "http://localhost:8000/api/jobs?source=remote3&category=web3"
```

**5. Combined filters with limit**
```bash
curl "http://localhost:8000/api/jobs?source=solana&category=solidity&limit=5&search=engineer"
```

---

## Statistics Endpoints

### GET /api/stats

Get aggregated job statistics across all sources.

#### Request

```bash
GET /api/stats
```

#### Response - Success (200)

```json
{
  "total_jobs": 142,
  "by_source": {
    "solana": 95,
    "remote3": 30,
    "web3career": 12,
    "cryptojobslist": 5
  },
  "by_category": {
    "solidity": 45,
    "web3": 38,
    "devops": 22,
    "backend": 18,
    "frontend": 12,
    "fullstack": 5,
    "security": 2,
    "other": 0
  },
  "last_updated": "2026-03-18T14:30:00",
  "average_per_source": 35.5
}
```

#### Example

```bash
curl "http://localhost:8000/api/stats" | jq .
```

---

### GET /api/categories

Get list of available job categories.

#### Request

```bash
GET /api/categories
```

#### Response - Success (200)

```json
{
  "categories": [
    "solidity",
    "web3",
    "devops",
    "backend",
    "frontend",
    "fullstack",
    "security",
    "other"
  ],
  "total": 8
}
```

#### Example

```bash
curl "http://localhost:8000/api/categories"
```

---

### GET /api/sources

Get list of available job sources.

#### Request

```bash
GET /api/sources
```

#### Response - Success (200)

```json
{
  "sources": [
    {
      "id": "solana",
      "name": "Solana Jobs",
      "url": "https://jobs.solana.com",
      "count": 95
    },
    {
      "id": "remote3",
      "name": "Remote3",
      "url": "https://www.remote3.co",
      "count": 30
    },
    {
      "id": "web3career",
      "name": "Web3.Career",
      "url": "https://web3.career",
      "count": 12
    },
    {
      "id": "cryptojobslist",
      "name": "CryptoJobsList",
      "url": "https://cryptojobslist.com",
      "count": 5
    }
  ],
  "total": 4,
  "total_jobs": 142
}
```

#### Example

```bash
curl "http://localhost:8000/api/sources"
```

---

## Telegram Endpoints (Optional)

### POST /api/telegram/post-jobs

Post selected jobs to Telegram channel.

**Requirements**: Telegram bot token and channel ID configured in `.env`

#### Request

```bash
POST /api/telegram/post-jobs
Content-Type: application/json

{
  "source": "solana",
  "category": "solidity",
  "limit": 5
}
```

#### Request Body

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| source | string | No | Filter by source |
| category | string | No | Filter by category |
| limit | integer | No | Number of jobs to post (default: 10) |

#### Response - Success (200)

```json
{
  "status": "success",
  "jobs_posted": 5,
  "channel_id": "your_channel_id",
  "message_ids": [123456, 123457, 123458, 123459, 123460]
}
```

#### Response - Error (400)

```json
{
  "detail": "Telegram not configured. Set TELEGRAM_BOT_TOKEN and TELEGRAM_CHANNEL_ID in .env"
}
```

#### Example

```bash
curl -X POST "http://localhost:8000/api/telegram/post-jobs" \
  -H "Content-Type: application/json" \
  -d '{"source": "solana", "category": "solidity", "limit": 3}'
```

---

### GET /api/telegram/status

Check Telegram integration status.

#### Request

```bash
GET /api/telegram/status
```

#### Response - Success (200)

```json
{
  "configured": true,
  "bot_token_set": true,
  "channel_id_set": true,
  "last_post": "2026-03-18T14:25:00",
  "total_posts": 42
}
```

#### Response - Not Configured (200)

```json
{
  "configured": false,
  "bot_token_set": false,
  "channel_id_set": false,
  "message": "Telegram not configured. Set TELEGRAM_BOT_TOKEN and TELEGRAM_CHANNEL_ID in .env"
}
```

#### Example

```bash
curl "http://localhost:8000/api/telegram/status"
```

---

### POST /api/telegram/run-cycle

Manually trigger scraper cycle and send to Telegram.

#### Request

```bash
POST /api/telegram/run-cycle
```

#### Response - Success (200)

```json
{
  "status": "success",
  "jobs_scraped": 23,
  "new_jobs": 5,
  "posted_to_telegram": true,
  "duration_seconds": 12.5
}
```

#### Example

```bash
curl -X POST "http://localhost:8000/api/telegram/run-cycle"
```

---

## Response Formats

### Success Response (200)

```json
{
  "status": "success",
  "data": { ... }
}
```

### Error Response (4xx/5xx)

```json
{
  "detail": "Error message describing what went wrong"
}
```

### Pagination Response

```json
{
  "total": 142,
  "count": 10,
  "limit": 10,
  "offset": 0,
  "items": [...]
}
```

---

## Filter Examples

### Example 1: Solana Solidity Jobs
```bash
curl "http://localhost:8000/api/jobs?source=solana&category=solidity"
```

### Example 2: Remote Web3 Positions
```bash
curl "http://localhost:8000/api/jobs?source=remote3&category=web3&limit=20"
```

### Example 3: Search for "Engineer"
```bash
curl "http://localhost:8000/api/jobs?search=Engineer"
```

### Example 4: DevOps Across All Sources
```bash
curl "http://localhost:8000/api/jobs?category=devops&limit=50"
```

### Example 5: Pagination - Get 100 results in pages of 25
```bash
# Page 1
curl "http://localhost:8000/api/jobs?limit=25&offset=0"

# Page 2
curl "http://localhost:8000/api/jobs?limit=25&offset=25"

# Page 3
curl "http://localhost:8000/api/jobs?limit=25&offset=50"
```

---

## Error Handling

### Common HTTP Status Codes

| Status | Meaning | Example |
|--------|---------|---------|
| 200 | Success | Successful job query |
| 400 | Bad Request | Invalid query parameters |
| 404 | Not Found | Endpoint doesn't exist |
| 500 | Server Error | Internal server error |
| 503 | Service Unavailable | Database locked or unreachable |

### Common Errors

#### 1. Invalid Category

```json
{
  "detail": "Invalid category: invalid_cat. Valid options: solidity, web3, devops, backend, frontend, fullstack, security, other"
}
```

**Solution**: Use valid category names from `/api/categories`

#### 2. Invalid Source

```json
{
  "detail": "Invalid source: invalid_src. Valid options: solana, remote3, web3career, cryptojobslist"
}
```

**Solution**: Use valid source names from `/api/sources`

#### 3. Database Error

```json
{
  "detail": "Database error: database is locked"
}
```

**Solution**: Wait for database to unlock, or restart service

#### 4. Telegram Not Configured

```json
{
  "detail": "Telegram not configured. Set TELEGRAM_BOT_TOKEN and TELEGRAM_CHANNEL_ID in .env"
}
```

**Solution**: Configure Telegram in `.env` file (optional)

---

## Rate Limiting & Throttling

Currently: **No rate limiting**

Recommendations for production:
- Implement rate limiting (e.g., 100 requests/minute)
- Add request auth tokens
- Cache expensive queries

---

## CORS Configuration

The API is enabled with CORS for all origins:

```python
CORSMiddleware(
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

To restrict origins in production:
```python
allow_origins=["https://yourdomain.com"]
```

---

## Interactive Documentation

Visit `http://localhost:8000/docs` for interactive API explorer (Swagger UI).

Features:
- Try endpoints directly
- See parameter descriptions
- View response schemas
- Copy curl commands

---

## Performance Tips

1. **Use limit parameter**: Default 50, max 200
   ```bash
   curl "http://localhost:8000/api/jobs?limit=10"
   ```

2. **Filter by source**: Reduces results dramatically
   ```bash
   curl "http://localhost:8000/api/jobs?source=solana"
   ```

3. **Cache results**: API results don't change frequently
   - Cache for 1 hour or more

4. **Pagination**: Use limit + offset for large datasets
   ```bash
   curl "http://localhost:8000/api/jobs?limit=50&offset=0"
   ```

---

## WebSocket Support (Future)

Coming soon: WebSocket endpoint for real-time job updates
```
ws://localhost:8000/ws/jobs
```

---

## Versioning

Current API Version: **v1** (available at `/api/v1/`)

Future versions will be at `/api/v2/`, `/api/v3/`, etc.

---

**Last Updated**: 2026-03-18

For issues or questions, please open a GitHub issue.
