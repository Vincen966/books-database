"""
Configurazioni per scraping e database
"""
import os
from pathlib import Path

# Scraping Configuration
BASE_URL = "https://books.toscrape.com"
CATALOGUE_URL = f"{BASE_URL}/catalogue"

# Rate limiting
RATE_LIMIT_DELAY = 2.0  # secondi tra richieste
MAX_RETRIES = 5
TIMEOUT = 15  # secondi

# Headers per evitare blocchi
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'it-IT,it;q=0.9,en-US;q=0.8,en;q=0.7',
}

# Database Configuration
PROJECT_ROOT = Path(__file__).parent.parent
DB_PATH = PROJECT_ROOT / "books_database.db"
DATABASE_URL = f"sqlite:///{DB_PATH}"

# Logging
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
