# 🚀 jobweb3-scraper

A powerful Web3 job scraper that aggregates job listings from multiple sources including Solana Jobs, Remote3, Web3.Career, and CryptoJobsList.

[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.12%2B-blue)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Latest-green)](https://fastapi.tiangolo.com/)

## ✨ Features

- **Multi-source Job Aggregation**: Scrapes jobs from:
  - 🔗 [Solana Jobs](https://jobs.solana.com)
  - 🔗 [Remote3](https://www.remote3.co)
  - 🔗 [Web3.Career](https://web3.career)
  - 🔗 [CryptoJobsList](https://cryptojobslist.com)

- **Smart Data Extraction**:
  - Automatic company name detection from URLs and HTML elements
  - Category classification (Solidity, Web3, DevOps, etc.)
  - Job deduplication using SHA-256 hashing
  - Salary and location normalization

- **FastAPI Server**:
  - RESTful API with advanced filtering
  - Real-time job search
  - Job statistics and analytics
  - CORS-enabled for web integration
  - Interactive API documentation (Swagger UI)

- **Database**:
  - SQLite with automatic retention management
  - 50,000+ job capacity
  - Smart deduplication preventing duplicates
  - Auto-cleanup after 7 days

- **Background Scheduler**:
  - Configurable scraping intervals (default: 2 hours)
  - Non-blocking async operations
  - Automatic retry on failure

## 📦 Installation

### Prerequisites
- Python 3.12+
- pip or conda

### Quick Start

1. **Clone Repository**
   ```bash
   git clone https://github.com/yourusername/jobweb3-scraper.git
   cd jobweb3-scraper
   ```

2. **Create Virtual Environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # Linux/Mac
   venv\Scripts\activate      # Windows
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure (Optional)**
   ```bash
   cp .env.example .env
   # Edit .env for Telegram integration or custom settings
   ```

## 🚀 Quick Usage

### Run Background Scraper
```bash
python main.py
```
- Scrapes all sources every 2 hours
- Saves to `jobs.db` SQLite database
- Logs output to console

### Run API Server
```bash
python api.py
```
- Starts FastAPI on `http://localhost:8000`
- Interactive docs at: `http://localhost:8000/docs`
- Jobs data available at: `/api/jobs`

### Export Jobs to JSON
```bash
python scrape_to_json.py
```
- Scrapes fresh data
- Exports to `jobs.json`

## 📚 API Endpoints

### Get Jobs
```bash
GET /api/jobs
```
Query Parameters:
- `source`: Filter by source (solana, remote3, web3career, cryptojobslist)
- `category`: Filter by category (solidity, web3, devops, etc.)
- `search`: Search in job titles
- `limit`: Results per page (default: 50, max: 200)

Example:
```bash
curl "http://localhost:8000/api/jobs?source=solana&category=solidity&limit=10"
```

### Get Statistics
```bash
GET /api/stats
```
Returns job distribution by source and category.

### Get Categories
```bash
GET /api/categories
```
Returns list of available job categories.

### Get Sources
```bash
GET /api/sources
```
Returns list of available job sources.

### Post to Telegram (Optional)
```bash
POST /api/telegram/post-jobs
```
Requires `.env` configuration with Telegram credentials.

**See [API_ENDPOINTS.md](API_ENDPOINTS.md) for complete documentation**

## 📁 Project Structure

```
jobweb3-scraper/
├── main.py                 # Background scraper service
├── api.py                  # FastAPI server
├── scraper.py              # Core scraping engine
├── database.py             # SQLite database layer
├── config.py               # Configuration management
├── scrape_to_json.py       # JSON export utility
├── requirements.txt        # Python dependencies
├── jobs.db                 # SQLite database (auto-generated)
├── jobs.json               # JSON export (auto-generated)
├── README.md               # This file
├── API_ENDPOINTS.md        # API documentation
├── INSTALLATION.md         # Detailed setup guide
└── USAGE.md                # Usage examples
```

## 🛠️ Configuration

### Main Settings (config.py)
```python
# Scraping interval (seconds)
SCRAPE_INTERVAL = 7200  # 2 hours

# Database settings
DB_PATH = "jobs.db"
MAX_ROWS = 50000
AUTO_RESET_DAYS = 7

# API settings
API_HOST = "0.0.0.0"
API_PORT = 8000
```

### Environment Variables (.env)
```env
# Telegram (optional)
TELEGRAM_BOT_TOKEN=your_token_here
TELEGRAM_CHANNEL_ID=your_channel_id

# API (optional)
API_HOST=0.0.0.0
API_PORT=8000
```

## 📊 Database Schema

### jobs table
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Primary key |
| job_hash | TEXT | SHA-256 hash for deduplication |
| title | TEXT | Job title |
| company | TEXT | Company name |
| location | TEXT | Job location |
| salary | TEXT | Salary range |
| url | TEXT | Job URL |
| category_tag | TEXT | Job category |
| source | TEXT | Source website |
| posted_at | TIMESTAMP | Posted date |
| created_at | TIMESTAMP | Added to DB date |

## 📈 Job Statistics

### Supported Categories
- `solidity` - Solidity development
- `web3` - Web3 development
- `devops` - DevOps/Infrastructure
- `backend` - Backend development
- `frontend` - Frontend development
- `fullstack` - Full-stack development
- `security` - Security/Auditing
- `other` - Other positions

### Supported Sources
- `solana` - Solana blockchain jobs
- `remote3` - Web3 remote work board
- `web3career` - Web3.Career platform
- `cryptojobslist` - CryptoJobsList

## 🔄 Scraper Details

### Company Detection
The scraper uses multiple strategies to extract company names:
1. URL path analysis (e.g., `/companies/anza-2/`)
2. HTML element class detection
3. Sibling/parent element traversal
4. Text parsing and normalization

### Deduplication
Jobs are deduplicated using SHA-256 hash of:
```
{company}|{title}|{url}
```
Preventing duplicate entries even if scraped from multiple sources.

### Data Normalization
- Titles: Trimmed, excess whitespace removed
- Companies: Title-cased, kebab-case converted
- Locations: Standardized (Remote, City, etc.)
- Salaries: Normalized ranges or marked "Not disclosed"

## 🚨 Troubleshooting

### No jobs scraped
```bash
# Check logs
tail -f logs/scraper.log

# Verify internet connection
ping jobs.solana.com

# Test individual scraper
python -c "from scraper import scrape_solana_jobs; print(len(scrape_solana_jobs()))"
```

### API connection error
- Ensure API is running: `python api.py`
- Check port 8000 is available: `lsof -i :8000` (Linux/Mac)
- Verify CORS configuration if using from different domain

### Database locked
- Stop all services first
- Check no Python processes running: `ps aux | grep python`
- Delete `jobs.db-wal` and `jobs.db-shm` files if present

## 📝 Examples

### Example 1: Search for Solidity Jobs
```bash
curl "http://localhost:8000/api/jobs?source=solana&category=solidity&limit=5"
```

### Example 2: Get Remote Job Statistics
```bash
curl "http://localhost:8000/api/stats"
```

### Example 3: Extract to JSON
```bash
python scrape_to_json.py
# Check jobs.json for results
```

### Example 4: Run Scraper Once
```bash
python -c "
from scraper import scrape_all
from database import Database

db = Database()
jobs = scrape_all()
print(f'Found {len(jobs)} jobs')
"
```

## 🤝 Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 🐛 Bug Reports

Found a bug? Please open an issue with:
- Detailed description
- Steps to reproduce
- Expected vs actual behavior
- Logs/error messages

## 📄 License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file.

## 🔗 Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [BeautifulSoup Documentation](https://www.crummy.com/software/BeautifulSoup/)
- [SQLite Documentation](https://www.sqlite.org/docs.html)
- [Solana Jobs](https://jobs.solana.com/)

## 💬 Support

For questions or support:
- Open an issue on GitHub
- Check [INSTALLATION.md](INSTALLATION.md) for setup help
- See [USAGE.md](USAGE.md) for usage examples
- Review [API_ENDPOINTS.md](API_ENDPOINTS.md) for API details

---

**Made with ❤️ for the Web3 community**
