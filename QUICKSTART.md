# 🚀 Quick Start Guide

Inizia a usare Books Database in **5 minuti**!

---

## ⚡ Setup Ultra-Rapido

### 1. Installa Dipendenze (1 minuto)

```bash
pip install -r requirements.txt
```

### 2. Verifica Database (10 secondi)

Il database è già incluso con **999 libri**!

```bash
# Verifica che esista
dir books_database.db  # Windows
ls books_database.db   # Linux/macOS
```

### 3. Avvia Dashboard (30 secondi)

```bash
streamlit run dashboard.py
```

✅ Il browser si aprirà automaticamente su `http://localhost:8501`

---

## 🎯 Primi Passi nella Dashboard

### Overview (Landing Page)
1. Vedi **4 KPI** principali in alto
2. Esplora **4 grafici interattivi**:
   - Price Distribution (Budget/Mid/Premium)
   - Rating Distribution (1-5 stelle)
   - Top 10 Categories
   - Availability Status

### Ricerca Rapida
1. **Sidebar** → Click su **🔍 Search & Filter**
2. Scrivi nel campo Search: `"fiction"`
3. Seleziona Rating: `5`
4. Vedi risultati filtrati in tempo reale

### Export Immediato
1. **Sidebar** → **📁 Export Data**
2. Click su **📄 Export All Books (CSV)**
3. File salvato in `exports/`

---

## 💻 Comandi CLI Essenziali

### Statistiche Complete
```bash
python cli.py stats
```

**Output**: Overview, prezzi, rating, top categorie

### Ricerca Libri
```bash
python cli.py search "fiction" --rating 5 --limit 10
```

**Output**: 10 libri fiction con 5 stelle

### Export CSV
```bash
python cli.py export --format csv
```

**Output**: `exports/books_export_YYYYMMDD_HHMMSS.csv`

---

## 🎨 Features da Provare

### 1. CLI nella Dashboard ⭐
1. **Sidebar** → **💻 CLI Terminal**
2. Click su **📊 Show Stats** (Quick Command)
3. Vedi output stile terminale

### 2. Grafici Interattivi
1. **Overview** → Passa mouse su grafici
2. Tooltips mostrano valori esatti
3. Click per zoom/pan

### 3. Filtri Multipli
1. **Search & Filter** → Combina più filtri:
   - Search: `"python"`
   - Category: `Technical`
   - Rating: `4`
   - Price Range: `20-40`

### 4. Export Categoria
1. **Categories** → Seleziona `Fiction`
2. Click **Export Category (JSON)**
3. Solo libri Fiction esportati

---

## 📊 Dati Inclusi

Il database contiene:
- **999 libri** completi
- **50 categorie** diverse
- **Prezzi**: £10.00 - £59.99
- **Rating**: 1-5 stelle
- **100% in stock**

---

## 🆘 Problemi Comuni

### Dashboard non si apre
```bash
# Chiudi e riavvia
CTRL+C
streamlit run dashboard.py
```

### Porta occupata
```bash
streamlit run dashboard.py --server.port 8502
```

### ModuleNotFoundError
```bash
pip install -r requirements.txt
```

### UnicodeError (Windows)
✅ **Già risolto!** Il CLI usa UTF-8 automaticamente

---

## 📖 Prossimi Passi

### Esplora Tutte le Pagine
1. 🏠 **Overview** - KPI e grafici
2. 📊 **Analytics** - Statistiche dettagliate
3. 🔍 **Search & Filter** - Ricerca avanzata
4. 📁 **Export Data** - Export dati
5. 📂 **Categories** - Analisi categorie
6. 💻 **CLI Terminal** - Comandi integrati

### Leggi la Documentazione
- **README.md** - Guida completa
- **CONTRIBUTING.md** - Come contribuire
- **API.md** - Documentazione API

### Prova i Test
```bash
python test_scraper.py
python test_db.py
python test_analytics.py
python test_exporters.py
# Output: 11/11 tests passed ✅
```

---

## 🎯 Comandi Rapidi di Riferimento

```bash
# Dashboard
streamlit run dashboard.py

# CLI Stats
python cli.py stats

# CLI Search
python cli.py search "query" [--rating N] [--min-price N] [--max-price N]

# CLI Export
python cli.py export --format [csv|json|md|stats|all]

# CLI List
python cli.py list [categories|top]

# CLI Category
python cli.py category NOME [--show-books]

# CLI Info
python cli.py info

# Tests
python test_*.py
```

---

## ✨ Suggerimenti Pro

### Dashboard
- **F11** per fullscreen
- **CTRL+Click** su link per aprire in nuova tab
- **Sidebar collapsabile** con freccia

### CLI
- Usa `--verbose` per dettagli estesi
- `--limit` controlla numero risultati
- Output colorato per leggibilità

### Export
- Format `all` crea tutti i formati
- Files salvati in `exports/` con timestamp
- CSV compatibile con Excel

---

**Hai domande? Consulta README.md per la guida completa!** 📚

**Happy Coding!** 🎉
