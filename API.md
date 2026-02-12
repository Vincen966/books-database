# 📘 API Documentation

Documentazione completa delle API interne per sviluppatori.

---

## 📦 Moduli

### 1. `models.py` - Database Models

#### Book Model

```python
from models import Book

class Book(Base):
    """SQLAlchemy model per libro"""

    __tablename__ = 'books'

    # Attributi
    id: int                  # Primary key
    title: str              # Titolo libro
    price: float            # Prezzo in £
    rating: int             # Rating 1-5
    availability: str       # "In stock (N available)"
    upc: str                # Universal Product Code (unique)
    category: str           # Categoria
    description: str        # Descrizione (nullable)
    scraped_at: datetime    # Data scraping
    url: str                # URL pagina libro
```

**Esempio Usage**:
```python
from models import Book, SessionLocal

# Query
session = SessionLocal()
books = session.query(Book).filter(Book.rating == 5).all()

# Create
new_book = Book(
    title="Python Mastery",
    price=45.99,
    rating=5,
    category="Programming"
)
session.add(new_book)
session.commit()
```

---

### 2. `db_manager.py` - Database Operations

#### DatabaseManager Class

```python
from db_manager import DatabaseManager

class DatabaseManager:
    """Manager per operazioni database"""

    def __init__(self, db_path: str = None):
        """Inizializza connessione database"""

    def get_all_books(self) -> List[Book]:
        """Recupera tutti i libri"""

    def get_book_by_id(self, book_id: int) -> Optional[Book]:
        """Recupera libro per ID"""

    def get_books_by_category(self, category: str) -> List[Book]:
        """Recupera libri per categoria"""

    def search_books(self, query: str) -> List[Book]:
        """Cerca libri per titolo"""

    def add_book(self, book: Book) -> bool:
        """Aggiungi libro"""

    def update_book(self, book: Book) -> bool:
        """Aggiorna libro"""

    def delete_book(self, book_id: int) -> bool:
        """Elimina libro"""

    def get_all_categories(self) -> List[str]:
        """Recupera tutte le categorie"""

    def get_books_count(self) -> int:
        """Conta totale libri"""
```

**Esempio Usage**:
```python
db = DatabaseManager()

# Get all books
books = db.get_all_books()
print(f"Total: {len(books)}")

# Search
results = db.search_books("python")

# Filter by category
fiction_books = db.get_books_by_category("Fiction")

# Add new book
new_book = Book(title="New Book", price=29.99, rating=4)
db.add_book(new_book)
```

---

### 3. `analytics.py` - Analytics Engine

#### BooksAnalytics Class

```python
from analytics import BooksAnalytics

class BooksAnalytics:
    """Engine per analisi statistiche"""

    def __init__(self, db_manager: DatabaseManager):
        """Inizializza con db manager"""

    def get_price_statistics(self) -> Dict[str, float]:
        """
        Statistiche prezzi

        Returns:
            {
                'mean': float,
                'median': float,
                'mode': float,
                'stdev': float,
                'min': float,
                'max': float,
                'range': float
            }
        """

    def get_rating_statistics(self) -> Dict[str, Any]:
        """
        Statistiche rating

        Returns:
            {
                'mean': float,
                'median': int,
                'mode': int,
                'distribution': Dict[int, int]
            }
        """

    def get_category_statistics(self) -> Dict[str, Dict]:
        """
        Statistiche per categoria

        Returns:
            {
                'Category': {
                    'count': int,
                    'avg_price': float,
                    'min_price': float,
                    'max_price': float,
                    'price_range': Tuple[float, float],
                    'avg_rating': float
                }
            }
        """

    def classify_books_by_price(self) -> Dict[str, int]:
        """
        Classifica libri per fascia prezzo

        Returns:
            {
                'budget': int,      # <£20
                'mid_range': int,   # £20-40
                'premium': int      # >£40
            }
        """

    def get_most_expensive_books(self, limit: int = 10) -> List[Book]:
        """Top N libri più costosi"""

    def get_cheapest_books(self, limit: int = 10) -> List[Book]:
        """Top N libri più economici"""

    def get_most_popular_categories(self, limit: int = 10) -> List[Tuple[str, int]]:
        """Top N categorie per numero libri"""

    def get_availability_summary(self) -> Dict[str, int]:
        """
        Summary disponibilità

        Returns:
            {
                'in_stock': int,
                'out_of_stock': int,
                'total': int
            }
        """

    def get_database_summary(self) -> Dict:
        """Summary completo database"""
```

**Esempio Usage**:
```python
db = DatabaseManager()
analytics = BooksAnalytics(db)

# Price stats
price_stats = analytics.get_price_statistics()
print(f"Average: £{price_stats['mean']:.2f}")

# Category analysis
cat_stats = analytics.get_category_statistics()
for category, stats in cat_stats.items():
    print(f"{category}: {stats['count']} books, avg £{stats['avg_price']:.2f}")

# Top expensive
expensive = analytics.get_most_expensive_books(10)
for book in expensive:
    print(f"{book.title}: £{book.price}")
```

---

### 4. `exporters.py` - Export System

#### DataExporter Class

```python
from exporters import DataExporter

class DataExporter:
    """Sistema export dati"""

    def __init__(self, db_manager: DatabaseManager, export_dir: str = "exports"):
        """Inizializza con db e directory export"""

    def export_all_books_to_csv(self, filename: str = None) -> str:
        """Export tutti i libri in CSV"""

    def export_all_books_to_json(self, filename: str = None) -> str:
        """Export tutti i libri in JSON"""

    def export_category_to_csv(self, category: str, filename: str = None) -> str:
        """Export categoria in CSV"""

    def export_category_to_json(self, category: str, filename: str = None) -> str:
        """Export categoria in JSON"""

    def export_statistics_to_csv(self, filename: str = None) -> str:
        """Export statistiche in CSV"""

    def export_statistics_to_json(self, filename: str = None) -> str:
        """Export statistiche in JSON"""

    def generate_markdown_report(self, filename: str = None) -> str:
        """Genera report Markdown completo"""

    def export_all_formats(self, base_name: str = None) -> Dict[str, str]:
        """
        Export in tutti i formati

        Returns:
            {
                'csv': filepath,
                'json': filepath,
                'markdown': filepath,
                'stats_csv': filepath,
                'stats_json': filepath
            }
        """

    def get_export_summary(self) -> Dict:
        """
        Summary directory export

        Returns:
            {
                'export_directory': str,
                'total_files': int,
                'files': List[Dict]
            }
        """
```

**Esempio Usage**:
```python
db = DatabaseManager()
exporter = DataExporter(db)

# CSV export
csv_path = exporter.export_all_books_to_csv()
print(f"Exported to: {csv_path}")

# Category export
fiction_path = exporter.export_category_to_json("Fiction")

# All formats
results = exporter.export_all_formats("complete_export")
for format_type, path in results.items():
    print(f"{format_type}: {path}")

# Export summary
summary = exporter.get_export_summary()
print(f"Total files: {summary['total_files']}")
```

---

### 5. `scraper.py` - Web Scraper

#### BookScraper Class

```python
from scraper import BookScraper

class BookScraper:
    """Scraper per books.toscrape.com"""

    def __init__(self, base_url: str = "http://books.toscrape.com"):
        """Inizializza scraper"""

    def scrape_all_books(self) -> List[Dict]:
        """
        Scrape tutti i libri

        Returns:
            List[{
                'title': str,
                'price': float,
                'rating': int,
                'availability': str,
                'upc': str,
                'category': str,
                'url': str
            }]
        """

    def scrape_category(self, category_url: str) -> List[Dict]:
        """Scrape categoria specifica"""

    def scrape_book_details(self, book_url: str) -> Dict:
        """Scrape dettagli singolo libro"""

    def save_to_database(self, books: List[Dict]) -> int:
        """
        Salva libri in database

        Returns:
            Numero libri salvati
        """
```

**Esempio Usage**:
```python
scraper = BookScraper()

# Scrape all
books = scraper.scrape_all_books()
print(f"Scraped {len(books)} books")

# Save to DB
count = scraper.save_to_database(books)
print(f"Saved {count} books to database")
```

---

## 🔌 Integrazione API

### Esempio: App Custom

```python
from db_manager import DatabaseManager
from analytics import BooksAnalytics
from exporters import DataExporter

class MyBookApp:
    def __init__(self):
        self.db = DatabaseManager()
        self.analytics = BooksAnalytics(self.db)
        self.exporter = DataExporter(self.db)

    def get_top_fiction_books(self):
        """Top 10 fiction con rating 5"""
        all_fiction = self.db.get_books_by_category("Fiction")
        top_rated = [b for b in all_fiction if b.rating == 5]
        return sorted(top_rated, key=lambda x: x.price, reverse=True)[:10]

    def export_premium_books(self):
        """Export libri premium (>£40)"""
        all_books = self.db.get_all_books()
        premium = [b for b in all_books if b.price > 40]

        # Export to custom CSV
        import pandas as pd
        df = pd.DataFrame([{
            'Title': b.title,
            'Price': b.price,
            'Rating': b.rating,
            'Category': b.category
        } for b in premium])

        df.to_csv('premium_books.csv', index=False)
        return len(premium)

    def analyze_category(self, category: str):
        """Analisi completa categoria"""
        cat_stats = self.analytics.get_category_statistics()

        if category not in cat_stats:
            return None

        books = self.db.get_books_by_category(category)
        stats = cat_stats[category]

        return {
            'category': category,
            'total_books': stats['count'],
            'price_stats': {
                'average': stats['avg_price'],
                'min': stats['min_price'],
                'max': stats['max_price']
            },
            'avg_rating': stats['avg_rating'],
            'books': [{'title': b.title, 'price': b.price} for b in books]
        }

# Usage
app = MyBookApp()
top_fiction = app.get_top_fiction_books()
premium_count = app.export_premium_books()
analysis = app.analyze_category("Science Fiction")
```

---

## 🔄 Response Formats

### CSV Export Format
```csv
id,title,price,rating,category,availability,upc,url
1,"Book Title",29.99,5,"Fiction","In stock (10 available)","abc123","http://..."
```

### JSON Export Format
```json
{
  "books": [
    {
      "id": 1,
      "title": "Book Title",
      "price": 29.99,
      "rating": 5,
      "category": "Fiction",
      "availability": "In stock (10 available)",
      "upc": "abc123",
      "url": "http://...",
      "scraped_at": "2026-02-12T10:30:00"
    }
  ],
  "metadata": {
    "total_books": 999,
    "export_date": "2026-02-12T12:00:00",
    "version": "1.0.0"
  }
}
```

### Statistics JSON Format
```json
{
  "overview": {
    "total_books": 999,
    "total_categories": 50,
    "in_stock": 999,
    "out_of_stock": 0
  },
  "price_statistics": {
    "mean": 35.07,
    "median": 36.00,
    "min": 10.00,
    "max": 59.99,
    "stdev": 14.45
  },
  "rating_statistics": {
    "mean": 2.92,
    "median": 3,
    "mode": 1,
    "distribution": {
      "1": 226,
      "2": 196,
      "3": 203,
      "4": 179,
      "5": 195
    }
  }
}
```

---

## 🛠️ Utility Functions

### Price Conversion
```python
def format_price(price: float) -> str:
    """Format price as £XX.XX"""
    return f"£{price:.2f}"

def parse_price(price_str: str) -> float:
    """Parse '£29.99' to 29.99"""
    return float(price_str.replace('£', ''))
```

### Rating Helpers
```python
def stars_to_number(stars: str) -> int:
    """Convert 'Five' to 5"""
    mapping = {
        'One': 1, 'Two': 2, 'Three': 3,
        'Four': 4, 'Five': 5
    }
    return mapping.get(stars, 0)

def rating_stars(rating: int) -> str:
    """Convert 5 to '⭐⭐⭐⭐⭐'"""
    return '⭐' * rating
```

---

## 🔐 Error Handling

Tutte le API gestiscono errori e ritornano valori appropriati:

```python
try:
    books = db.get_all_books()
except DatabaseError as e:
    logger.error(f"Database error: {e}")
    return []

try:
    stats = analytics.get_price_statistics()
except ValueError as e:
    logger.error(f"Invalid data: {e}")
    return {}
```

---

## 📊 Performance Tips

### Query Optimization
```python
# ❌ Inefficient
all_books = db.get_all_books()
fiction = [b for b in all_books if b.category == "Fiction"]

# ✅ Efficient
fiction = db.get_books_by_category("Fiction")
```

### Batch Operations
```python
# ❌ Multiple queries
for book in books:
    db.add_book(book)

# ✅ Bulk insert
db.session.bulk_save_objects(books)
db.session.commit()
```

---

## 📞 Support

Per domande sull'API:
- GitHub Issues
- Email: project-email@example.com
- Documentation: README.md

---

**Happy Developing!** 🚀
