# 📦 Installation Guide

Step-by-step guide to install and configure jobweb3-scraper.

## Table of Contents

1. [System Requirements](#system-requirements)
2. [Installation Steps](#installation-steps)
3. [Configuration](#configuration)
4. [Verification](#verification)
5. [Troubleshooting](#troubleshooting)
6. [Platform-Specific Guides](#platform-specific-guides)

---

## System Requirements

### Required
- **Python**: 3.12 or higher
- **pip**: Package manager (comes with Python)
- **Virtual Environment**: venv or conda
- **OS**: Windows, macOS, or Linux
- **Disk Space**: ~200MB (including dependencies)

### Optional
- **Telegram Bot Token**: For Telegram integration
- **Docker**: For containerized deployment
- **VS Code**: For development

### Check Python Version
```bash
python3 --version
# or
python --version
```

Must show 3.12+. If not, [download Python 3.12+](https://www.python.org/downloads/)

---

## Installation Steps

### Step 1: Clone Repository

```bash
# Clone the repository
git clone https://github.com/yourusername/jobweb3-scraper.git

# Navigate to folder
cd jobweb3-scraper
```

### Step 2: Create Virtual Environment

#### Option A: venv (Built-in)
```bash
# Create virtual environment
python3 -m venv venv

# Activate it
# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate
```

#### Option B: conda
```bash
# Create environment
conda create -n jobweb3 python=3.12

# Activate it
conda activate jobweb3
```

**Verify activation**: Your terminal should show `(venv)` or `(jobweb3)` prefix.

### Step 3: Install Dependencies

```bash
# Upgrade pip (recommended)
pip install --upgrade pip

# Install requirements
pip install -r requirements.txt
```

**Expected packages to install**:
- fastapi (0.104+)
- uvicorn (0.24+)
- httpx (0.25+)
- beautifulsoup4 (4.12+)
- python-dotenv (1.0+)
- apscheduler (3.10+)
- python-telegram-bot (20.0+) - optional

**Installation should take 1-2 minutes**

### Step 4: Verify Installation

```bash
# Test imports
python3 -c "import fastapi, httpx, bs4; print('✅ All imports successful!')"

# Check installed packages
pip list | grep -E "fastapi|httpx|beautifulsoup"
```

---

## Configuration

### Default Configuration

The scraper works out-of-the-box with default settings.

Default values in `config.py`:
```python
SCRAPE_INTERVAL = 7200        # 2 hours
DB_PATH = "jobs.db"           # Local database
MAX_ROWS = 50000              # Database limit
AUTO_RESET_DAYS = 7           # Reset after 7 days
API_HOST = "0.0.0.0"          # Listen on all interfaces
API_PORT = 8000               # API port
```

### Custom Configuration (Optional)

#### Method 1: Environment Variables

Create `.env` file:
```bash
cp .env.example .env
```

Edit `.env`:
```env
# Scraper Settings
SCRAPE_INTERVAL=3600
DB_PATH=/path/to/jobs.db

# API Settings
API_HOST=0.0.0.0
API_PORT=8000

# Telegram (Optional)
TELEGRAM_BOT_TOKEN=your_bot_token_here
TELEGRAM_CHANNEL_ID=your_channel_id_here
```

#### Method 2: Edit config.py

```python
# config.py
import os

SCRAPE_INTERVAL = int(os.getenv("SCRAPE_INTERVAL", 7200))
DB_PATH = os.getenv("DB_PATH", "jobs.db")
MAX_ROWS = 50000
AUTO_RESET_DAYS = 7
API_HOST = os.getenv("API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("API_PORT", 8000))
```

### Telegram Integration Setup (Optional)

To enable Telegram posting:

1. **Create Telegram Bot**
   - Chat with [@BotFather](https://t.me/botfather) on Telegram
   - Send `/newbot` command
   - Follow prompts to create bot
   - Copy bot token (e.g., `123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11`)

2. **Get Channel ID**
   - Create a Telegram channel (private or public)
   - Add your bot to the channel
   - Send a test message to channel
   - Visit: `https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates`
   - Find `"chat":{"id":-1001234567890}` - that's your channel ID (negative number)

3. **Configure .env**
   ```env
   TELEGRAM_BOT_TOKEN=123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11
   TELEGRAM_CHANNEL_ID=-1001234567890
   ```

4. **Test Connection**
   ```python
   python3 -c "
   from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHANNEL_ID
   if TELEGRAM_BOT_TOKEN and TELEGRAM_CHANNEL_ID:
       print('✅ Telegram configured')
   else:
       print('⚠️  Telegram not configured')
   "
   ```

---

## Verification

### Test 1: Import Modules

```bash
python3 -c "
import scraper
import database
import config

print('✅ All modules imported successfully!')
"
```

### Test 2: Check Database

```bash
python3 << 'EOF'
from database import Database
db = Database()
count = db.cursor.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]
print(f"✅ Database is accessible ({count} jobs)")
EOF
```

### Test 3: Test Scraper

```bash
python3 << 'EOF'
from scraper import scrape_solana_jobs
jobs = scrape_solana_jobs()
print(f"✅ Scraper working ({len(jobs)} jobs found)")
EOF
```

### Test 4: Start API

```bash
# Start API server
python3 api.py

# In another terminal, test it:
curl http://localhost:8000/api/stats
```

Expected response:
```json
{
  "total_jobs": 0,
  "by_source": {...},
  "by_category": {...}
}
```

### Test 5: Full Cycle

```bash
python3 << 'EOF'
from scraper import scrape_all
from database import Database

# Scrape jobs
jobs = scrape_all()
print(f"📊 Scraped {len(jobs)} jobs total")

# Insert to database
db = Database()
for job in jobs:
    db.insert_job(job)

# Check insertion
count = db.cursor.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]
print(f"✅ Jobs in database: {count}")
EOF
```

---

## Platform-Specific Guides

### Windows Installation

```powershell
# 1. Install Python 3.12+
# Download from https://www.python.org/downloads/

# 2. Clone repository
git clone https://github.com/yourusername/jobweb3-scraper.git
cd jobweb3-scraper

# 3. Create virtual environment
python -m venv venv
venv\Scripts\activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Verify
python -c "import fastapi; print('✅ Ready!')"

# 6. Run scraper
python main.py

# 7. Run API (in another terminal)
python api.py
```

### macOS Installation

```bash
# 1. Install Python (if not installed)
brew install python@3.12

# 2. Clone repository
git clone https://github.com/yourusername/jobweb3-scraper.git
cd jobweb3-scraper

# 3. Create virtual environment
python3 -m venv venv
source venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Verify
python3 -c "import fastapi; print('✅ Ready!')"

# 6. Run scraper
python3 main.py

# 7. Run API (in another terminal)
python3 api.py
```

### Linux Installation

```bash
# 1. Install Python and dependencies
sudo apt-get update
sudo apt-get install python3.12 python3.12-venv python3-pip

# 2. Clone repository
git clone https://github.com/yourusername/jobweb3-scraper.git
cd jobweb3-scraper

# 3. Create virtual environment
python3.12 -m venv venv
source venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Verify
python3 -c "import fastapi; print('✅ Ready!')"

# 6. Run scraper
python3 main.py

# 7. Run API (in another terminal)
python3 api.py
```

### Docker Installation

```bash
# 1. Build Docker image
docker build -t jobweb3-scraper .

# 2. Run container
docker run -p 8000:8000 jobweb3-scraper

# 3. Access API
curl http://localhost:8000/api/stats
```

---

## Troubleshooting

### Error: "Python 3.12 not found"

```bash
# Check Python version
python3 --version

# If < 3.12, download from https://www.python.org/downloads/
# Or use package manager:
# Ubuntu: sudo apt-get install python3.12
# macOS: brew install python@3.12 && brew link python@3.12
# Windows: Download from python.org
```

### Error: "ModuleNotFoundError"

```bash
# Make sure virtual environment is activated
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate

# Reinstall requirements
pip install -r requirements.txt

# Verify installation
pip list
```

### Error: "pip: command not found"

```bash
# Use python -m pip instead
python -m pip install -r requirements.txt
```

### Error: "Database is locked"

```bash
# Stop all services
# Delete lock files
rm -f jobs.db-wal jobs.db-shm

# Restart service
python3 main.py
```

### Error: "Port 8000 already in use"

```bash
# Find process using port 8000
# Windows: netstat -ano | findstr :8000
# macOS/Linux: lsof -i :8000

# Kill process or use different port
# Edit API_PORT in config.py or .env
API_PORT=8001
```

### Error: "Cannot connect to internet"

```bash
# Check internet connection
ping google.com

# Check if job sites are accessible
curl https://jobs.solana.com

# Scraper may fail on some sites (403 Forbidden, etc)
# This is normal - it continues with other sources
```

### ImportError: "No module named 'httpx'"

```bash
# Install missing package
pip install httpx

# Or reinstall all requirements
pip install -r requirements.txt --force-reinstall
```

---

## Next Steps

1. **Start API Server**
   ```bash
   python3 api.py
   ```
   - Visit `http://localhost:8000/docs` for interactive API explorer

2. **Run Background Scraper**
   ```bash
   python3 main.py
   ```
   - Scrapes jobs every 2 hours automatically

3. **Export Jobs to JSON**
   ```bash
   python3 scrape_to_json.py
   ```
   - Generates `jobs.json` with all jobs

4. **Read Documentation**
   - [API_ENDPOINTS.md](API_ENDPOINTS.md) - API reference
   - [USAGE.md](USAGE.md) - Usage examples
   - [README.md](README.md) - Project overview

5. **Configure Telegram (Optional)**
   - Follow steps in [Configuration](#telegram-integration-setup-optional)

---

## Getting Help

- Check [Troubleshooting](#troubleshooting) section
- Review error messages carefully
- Check logs for details
- Open GitHub issue if stuck

---

**Installation Complete!** 🎉

Now read [USAGE.md](USAGE.md) to learn how to use the scraper.
