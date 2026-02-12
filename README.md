# 📚 Books Database Management System

Un sistema completo per lo scraping, gestione, analisi ed export di dati sui libri con dashboard interattiva e CLI tool.

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.30+-red.svg)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0+-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

---

## 🎯 Features

### 📊 Dashboard Web Interattiva
- **6 pagine complete** con visualizzazioni Plotly
- **Overview Dashboard** con KPI e grafici real-time
- **Analytics avanzata** con statistiche dettagliate
- **Search & Filter** con filtri multipli
- **Export integrato** in CSV, JSON, Markdown
- **CLI Terminal** integrato nella dashboard
- **Responsive design** ottimizzato

### 💻 CLI Tool Professionale
- **6 comandi completi** per gestione da terminale
- **Output colorato** con ANSI colors
- **Filtri avanzati** per ricerca precisa
- **Export batch** in tutti i formati
- **Cross-platform** (Windows, Linux, macOS)

### 🗄️ Database Management
- **SQLite** con SQLAlchemy ORM
- **999 libri** scraped automaticamente
- **50 categorie** organizzate
- **CRUD operations** complete
- **Query ottimizzate** con indicizzazione

### 📥 Export System
- **CSV** - Excel compatible
- **JSON** - API ready con pretty print
- **Markdown** - Report formattati
- **Statistics** - Dati aggregati

### 🧪 Quality Assurance
- **Test Suite completa** (11/11 passing)
- **Error handling** robusto
- **Logging** configurabile
- **Type hints** per code quality

---

## 📦 Installazione

### Prerequisiti
- Python 3.10 o superiore
- pip (package manager)
- Virtual environment (consigliato)

### Setup Rapido

```bash
# 1. Clone repository
git clone https://github.com/yourusername/books-database.git
cd books-database

# 2. Crea virtual environment
python -m venv venv

# 3. Attiva virtual environment
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

# 4. Installa dipendenze
pip install -r requirements.txt

# 5. Verifica installazione
python check_deps.bat  # Windows
```

### Dipendenze Principali
```
streamlit>=1.30.0      # Dashboard web
plotly>=5.18.0         # Grafici interattivi
pandas>=2.0.0          # Manipolazione dati
sqlalchemy>=2.0.0      # Database ORM
beautifulsoup4>=4.12.0 # Web scraping
requests>=2.31.0       # HTTP requests
```

---

## 🚀 Quick Start

### 1️⃣ Scraping Iniziale

```bash
# Scraping completo (999 libri)
python scraper.py

# Output:
# ✅ Scraped 999 books
# ✅ Database created: books_database.db
```

### 2️⃣ Avvia Dashboard

```bash
streamlit run dashboard.py
```

La dashboard si aprirà automaticamente su `http://localhost:8501`

### 3️⃣ Usa CLI Tool

```bash
# Statistiche
python cli.py stats

# Ricerca
python cli.py search "fiction" --rating 5

# Export
python cli.py export --format csv
```

---

## 📖 Guida Utilizzo

### Dashboard Web

#### Overview Page
- **KPI Cards**: Metriche principali (Total Books, Categories, Avg Price, Rating)
- **Price Distribution**: Distribuzione Budget/Mid-range/Premium
- **Rating Distribution**: Distribuzione stelle 1-5
- **Top Categories**: Top 10 categorie più popolari
- **Availability**: Pie chart disponibilità stock

#### Analytics Page
- **Price Analysis**: Statistiche dettagliate prezzi (Mean, Median, Min, Max, Std Dev)
- **Top Expensive**: Top 10 libri più costosi
- **Top Cheapest**: Top 10 libri più economici
- **Category Statistics**: Tabella completa 50 categorie

#### Search & Filter Page
- **Search by Title**: Ricerca full-text nel titolo
- **Filter by Category**: Dropdown 50 categorie
- **Filter by Rating**: Stelle 1-5
- **Price Range**: Slider min-max
- **Download Results**: Export CSV risultati filtrati

#### Export Data Page
- **Quick Export**: 3 bottoni rapidi (CSV, JSON, MD)
- **Export All Formats**: Export completo con un click
- **Export Directory**: Browser file esportati

#### Categories Page
- **Category Selector**: Dropdown categorie
- **Category Metrics**: 4 KPI per categoria
- **Books Table**: Tabella libri nella categoria
- **Export Category**: CSV/JSON per categoria

#### CLI Terminal Page ⭐
- **Quick Commands**: 4 bottoni rapidi
- **Command Builder**: Form interattivo per costruire comandi
- **Terminal Output**: Output stile console con colori
- **Help Section**: Documentazione comandi

### CLI Tool

#### Comandi Disponibili

##### 📊 Stats - Statistiche Complete
```bash
python cli.py stats
```
Mostra:
- Overview (Total Books, Categories, Stock)
- Price Statistics (Average, Median, Min, Max, Std Dev, Range)
- Price Distribution (Budget/Mid/Premium)
- Rating Statistics (Average, Median, Mode)
- Rating Distribution (1-5 stelle con barre)
- Top 10 Categories

##### 🔍 Search - Ricerca Avanzata
```bash
# Ricerca base
python cli.py search "fiction"

# Con filtri
python cli.py search "light" --rating 5 --min-price 20 --max-price 40 --limit 10

# Verbose mode
python cli.py search "python" --verbose
```

Opzioni:
- `--category CATEGORY`: Filtra per categoria
- `--rating {1,2,3,4,5}`: Filtra per rating
- `--min-price FLOAT`: Prezzo minimo
- `--max-price FLOAT`: Prezzo massimo
- `--limit INT`: Numero massimo risultati (default: 20)
- `-v, --verbose`: Mostra dettagli estesi (UPC, URL)

##### 📥 Export - Export Dati
```bash
# Export CSV
python cli.py export --format csv

# Export JSON
python cli.py export --format json

# Export Markdown report
python cli.py export --format md

# Export statistiche
python cli.py export --format stats

# Export tutti i formati
python cli.py export --format all

# Export categoria specifica
python cli.py export --format json --category Fiction

# Custom output filename
python cli.py export --format csv --output my_books.csv
```

##### 📋 List - Liste
```bash
# Lista tutte le categorie
python cli.py list categories

# Top 10 libri più costosi
python cli.py list top --sort price --limit 10

# Top 10 libri più economici
python cli.py list top --sort cheapest --limit 10
```

##### 📂 Category - Dettagli Categoria
```bash
# Info categoria
python cli.py category Fiction

# Con lista libri
python cli.py category Fiction --show-books --limit 30
```

##### ℹ️ Info - Database Info
```bash
python cli.py info
```
Mostra:
- Database location e engine
- Content (Books, Categories)
- Tables
- Export directory e files

---

## 🏗️ Architettura

### Struttura Progetto

```
progetto_books/
├── 📄 scraper.py              # Web scraping engine
├── 📄 models.py               # SQLAlchemy models
├── 📄 db_manager.py           # Database operations
├── 📄 analytics.py            # Statistics & analytics
├── 📄 exporters.py            # Data export system
├── 📄 dashboard.py            # Streamlit dashboard
├── 📄 cli.py                  # Command-line interface
├── 📄 test_scraper.py         # Scraper tests
├── 📄 test_db.py              # Database tests
├── 📄 test_analytics.py       # Analytics tests
├── 📄 test_exporters.py       # Exporter tests
├── 📄 requirements.txt        # Python dependencies
├── 🔧 run_dashboard.bat       # Dashboard launcher
├── 🔧 check_deps.bat          # Dependencies checker
├── 🗄️ books_database.db       # SQLite database
├── 📁 exports/                # Exported files
├── 📁 test_results/           # Test logs
└── 📁 venv/                   # Virtual environment
```

### Database Schema

```sql
CREATE TABLE books (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    price REAL NOT NULL,
    rating INTEGER CHECK(rating BETWEEN 1 AND 5),
    availability TEXT,
    upc TEXT UNIQUE,
    category TEXT,
    description TEXT,
    scraped_at TIMESTAMP,
    url TEXT,
    INDEX idx_category (category),
    INDEX idx_rating (rating),
    INDEX idx_price (price)
);
```

### Componenti

#### 1. Scraper (`scraper.py`)
- **BeautifulSoup4** per parsing HTML
- **Requests** per HTTP
- **Retry logic** con backoff exponential
- **Rate limiting** per non sovraccaricare server
- **Error handling** robusto

#### 2. Database Manager (`db_manager.py`)
- **SQLAlchemy ORM** per abstraction
- **CRUD operations** complete
- **Query builder** con filtri
- **Connection pooling**
- **Transaction management**

#### 3. Analytics Engine (`analytics.py`)
- **Price statistics**: Mean, Median, Mode, Std Dev, Range
- **Rating statistics**: Distribution, Average, Mode
- **Category analysis**: Count, Avg Price, Price Range
- **Classification**: Budget/Mid-range/Premium
- **Availability tracking**

#### 4. Export System (`exporters.py`)
- **CSV Export**: Pandas-based, Excel compatible
- **JSON Export**: Pretty print, UTF-8 encoding
- **Markdown Reports**: Formatted tables e statistics
- **Batch Export**: Tutti i formati con un comando

#### 5. Dashboard (`dashboard.py`)
- **Streamlit** framework
- **Plotly** per grafici interattivi
- **Pandas** per tabelle
- **Caching** intelligente (5 min TTL)
- **Responsive design**

#### 6. CLI Tool (`cli.py`)
- **Argparse** per argument parsing
- **Subprocess** per integrazione dashboard
- **ANSI colors** per output colorato
- **UTF-8 encoding** per Windows compatibility

---

## 📊 Database Statistics

### Overview
- **Total Books**: 999
- **Categories**: 50
- **Average Price**: £35.07
- **Average Rating**: 2.92/5
- **In Stock**: 100%

### Top 5 Categories
1. **Default** - 152 books (£34.39 avg)
2. **Nonfiction** - 110 books (£34.26 avg)
3. **Sequential Art** - 75 books (£34.57 avg)
4. **Add a comment** - 67 books (£35.80 avg)
5. **Fiction** - 65 books (£36.07 avg)

### Price Distribution
- **Budget (<£20)**: 196 books (19.6%)
- **Mid-range (£20-40)**: 400 books (40.0%)
- **Premium (>£40)**: 403 books (40.3%)

### Rating Distribution
- **1 star**: 226 books (22.6%)
- **2 stars**: 196 books (19.6%)
- **3 stars**: 203 books (20.3%)
- **4 stars**: 179 books (17.9%)
- **5 stars**: 195 books (19.5%)

---

## 🧪 Testing

### Run Test Suite

```bash
# Test completo
python test_scraper.py
python test_db.py
python test_analytics.py
python test_exporters.py

# Output atteso: 11/11 tests passed
```

### Test Coverage

- ✅ **Scraper**: URL parsing, data extraction, error handling
- ✅ **Database**: CRUD operations, queries, transactions
- ✅ **Analytics**: Statistics calculation, aggregations
- ✅ **Exporters**: CSV/JSON/MD generation, file integrity

---

## 🔧 Configurazione

### Environment Variables (opzionale)

```bash
# .env file
DATABASE_URL=sqlite:///books_database.db
EXPORT_DIR=exports
LOG_LEVEL=INFO
SCRAPE_DELAY=1  # secondi tra requests
```

### Logging

```python
# Cambia livello logging
import logging
logging.basicConfig(level=logging.DEBUG)  # DEBUG, INFO, WARNING, ERROR
```

### Dashboard Port

```bash
# Cambia porta dashboard
streamlit run dashboard.py --server.port 8502
```

---

## 📈 Performance

### Benchmark
- **Scraping**: ~5 min per 999 libri (rate limited)
- **Database Query**: <50ms per query complessa
- **Export CSV**: <1s per 999 libri
- **Dashboard Load**: <2s cold start, <500ms cached

### Ottimizzazioni
- ✅ Database indexing su category, rating, price
- ✅ Streamlit caching (5 min TTL)
- ✅ Pandas vectorization per analytics
- ✅ Lazy loading per grandi dataset

---

## 🤝 Contribuire

### Development Setup

```bash
# Install dev dependencies
pip install -r requirements-dev.txt

# Code formatting
black .

# Linting
flake8 .

# Run tests
pytest
```

### Git Workflow

```bash
# Create feature branch
git checkout -b feature/nome-feature

# Commit changes
git commit -m "Add: descrizione feature"

# Push branch
git push origin feature/nome-feature

# Create Pull Request
```

---

## 📝 Roadmap

### Versione 2.0 (Planned)
- [ ] **API REST** con FastAPI
- [ ] **Authentication** sistema utenti
- [ ] **Multi-source scraping** (Amazon, Goodreads)
- [ ] **Real-time updates** con WebSocket
- [ ] **Email notifications** per report
- [ ] **Scheduler** per scraping automatico
- [ ] **Docker** containerization
- [ ] **Cloud deployment** (Heroku/AWS)

### Versione 1.5 (In Progress)
- [x] CLI integrato in dashboard
- [x] Export system completo
- [x] Test suite completa
- [ ] Documentazione API
- [ ] Video tutorial

---

## 🐛 Troubleshooting

### Problema: UnicodeEncodeError su Windows
**Soluzione**: Il CLI è già configurato per UTF-8. Se persiste:
```python
# In cli.py, verifica che ci sia:
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
```

### Problema: Port 8501 già in uso
**Soluzione**:
```bash
streamlit run dashboard.py --server.port 8502
```

### Problema: ModuleNotFoundError
**Soluzione**:
```bash
pip install -r requirements.txt
```

### Problema: Database locked
**Soluzione**:
```bash
# Chiudi tutte le connessioni aperte
# Riavvia dashboard/CLI
```

---

## 📄 License

MIT License - vedi [LICENSE](LICENSE) file per dettagli

---

## 👥 Autori

**Your Name**
- GitHub: [@yourusername](https://github.com/yourusername)
- Email: your.email@example.com

---

## 🙏 Acknowledgments

- **Books to Scrape** - Dataset source
- **Streamlit** - Amazing dashboard framework
- **Plotly** - Beautiful interactive charts
- **SQLAlchemy** - Powerful ORM
- **BeautifulSoup** - HTML parsing made easy

---

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/books-database/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/books-database/discussions)
- **Email**: your.email@example.com

---

<div align="center">

**⭐ Se questo progetto ti è stato utile, lascia una stella! ⭐**

Made with ❤️ in Italy

</div>
