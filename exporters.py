"""
Modulo di export dati per Books Database
Esporta dati in vari formati: CSV, JSON, Excel, Markdown

Formati supportati:
- CSV: compatibile Excel, UTF-8
- JSON: per API e JavaScript
- Markdown: per documentazione e GitHub
"""

import logging
import os
import json
import csv
from typing import List, Dict, Optional, Any
from datetime import datetime
from pathlib import Path

from db_manager import DatabaseManager
from analytics import BooksAnalytics
from models import Book

logger = logging.getLogger(__name__)


class DataExporter:
    """
    Classe per export dati in vari formati

    Usage:
        db = DatabaseManager()
        exporter = DataExporter(db)
        exporter.export_all_books_to_csv('exports/books.csv')
    """

    def __init__(self, db_manager: DatabaseManager, export_dir: str = 'exports'):
        """
        Inizializza exporter

        Args:
            db_manager: Istanza DatabaseManager
            export_dir: Directory per file esportati (default: 'exports')
        """
        self.db = db_manager
        self.analytics = BooksAnalytics(db_manager)
        self.export_dir = export_dir

        # Crea directory export se non esiste
        Path(export_dir).mkdir(parents=True, exist_ok=True)

        logger.info(f"DataExporter inizializzato con export_dir: {export_dir}")

    # ==================== CSV EXPORT ====================

    def export_all_books_to_csv(self, filename: str = None) -> str:
        """
        Esporta tutti i libri in CSV

        Args:
            filename: Nome file (default: books_YYYYMMDD_HHMMSS.csv)

        Returns:
            Path del file creato
        """
        try:
            if filename is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"books_{timestamp}.csv"

            filepath = os.path.join(self.export_dir, filename)

            # Ottieni tutti i libri
            books = self.db.get_all_books()

            # Converti in lista se è un generatore
            if books is not None:
                books = list(books)

            if not books:
                logger.warning("Nessun libro da esportare")
                # Crea file vuoto comunque
                with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
                    fieldnames = [
                        'id', 'title', 'price', 'rating', 'availability',
                        'upc', 'category', 'description', 'scraped_at', 'url'
                    ]
                    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                    writer.writeheader()
                return filepath

            # Scrivi CSV
            with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = [
                    'id', 'title', 'price', 'rating', 'availability',
                    'upc', 'category', 'description', 'scraped_at', 'url'
                ]

                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()

                for book in books:
                    writer.writerow({
                        'id': book.id,
                        'title': book.title,
                        'price': book.price,
                        'rating': book.rating,
                        'availability': book.availability,
                        'upc': book.upc,
                        'category': book.category,
                        'description': book.description or '',
                        'scraped_at': book.scraped_at.isoformat() if book.scraped_at else '',
                        'url': book.url
                    })

            logger.info(f"Esportati {len(books)} libri in {filepath}")
            return filepath

        except Exception as e:
            logger.error(f"Errore export CSV: {e}")
            import traceback
            traceback.print_exc()
            return ""

    def export_category_to_csv(self, category: str, filename: str = None) -> str:
        """
        Esporta libri di una categoria specifica in CSV

        Args:
            category: Nome categoria
            filename: Nome file (default: {category}_YYYYMMDD.csv)

        Returns:
            Path del file creato
        """
        try:
            if filename is None:
                timestamp = datetime.now().strftime("%Y%m%d")
                safe_category = category.replace(' ', '_').replace('/', '-')
                filename = f"{safe_category}_{timestamp}.csv"

            filepath = os.path.join(self.export_dir, filename)

            # Ottieni libri della categoria
            books = self.db.get_books_by_category(category)

            # Converti in lista se è un generatore
            if books is not None:
                books = list(books)

            if not books:
                logger.warning(f"Nessun libro nella categoria {category}")
                # Crea file vuoto comunque
                with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
                    fieldnames = [
                        'id', 'title', 'price', 'rating', 'availability',
                        'upc', 'description', 'url'
                    ]
                    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                    writer.writeheader()
                return filepath

            # Scrivi CSV
            with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = [
                    'id', 'title', 'price', 'rating', 'availability',
                    'upc', 'description', 'url'
                ]

                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()

                for book in books:
                    writer.writerow({
                        'id': book.id,
                        'title': book.title,
                        'price': book.price,
                        'rating': book.rating,
                        'availability': book.availability,
                        'upc': book.upc,
                        'description': book.description or '',
                        'url': book.url
                    })

            logger.info(f"Esportati {len(books)} libri ({category}) in {filepath}")
            return filepath

        except Exception as e:
            logger.error(f"Errore export categoria CSV: {e}")
            import traceback
            traceback.print_exc()
            return ""

    def export_statistics_to_csv(self, filename: str = None) -> str:
        """
        Esporta statistiche per categoria in CSV

        Args:
            filename: Nome file (default: category_stats_YYYYMMDD.csv)

        Returns:
            Path del file creato
        """
        try:
            if filename is None:
                timestamp = datetime.now().strftime("%Y%m%d")
                filename = f"category_stats_{timestamp}.csv"

            filepath = os.path.join(self.export_dir, filename)

            # Ottieni statistiche
            stats = self.analytics.get_category_statistics()

            if not stats:
                logger.warning("Nessuna statistica da esportare")
                return ""

            # Scrivi CSV
            with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = [
                    'category', 'total_books', 'avg_price', 'min_price',
                    'max_price', 'price_range', 'avg_rating'
                ]

                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()

                for category, data in sorted(stats.items(), key=lambda x: x[1]['count'], reverse=True):
                    writer.writerow({
                        'category': category,
                        'total_books': data['count'],
                        'avg_price': data['avg_price'],
                        'min_price': data['min_price'],
                        'max_price': data['max_price'],
                        'price_range': f"{data['price_range'][0]}-{data['price_range'][1]}",
                        'avg_rating': data['avg_rating']
                    })

            logger.info(f"Statistiche {len(stats)} categorie esportate in {filepath}")
            return filepath

        except Exception as e:
            logger.error(f"Errore export statistiche CSV: {e}")
            return ""

    # ==================== JSON EXPORT ====================

    def export_all_books_to_json(self, filename: str = None, pretty: bool = True) -> str:
        """
        Esporta tutti i libri in JSON

        Args:
            filename: Nome file (default: books_YYYYMMDD.json)
            pretty: Se True formatta JSON con indentazione

        Returns:
            Path del file creato
        """
        try:
            if filename is None:
                timestamp = datetime.now().strftime("%Y%m%d")
                filename = f"books_{timestamp}.json"

            filepath = os.path.join(self.export_dir, filename)

            # Ottieni tutti i libri
            books = self.db.get_all_books()

            # Converti in lista se è un generatore
            if books is not None:
                books = list(books)

            if not books:
                logger.warning("Nessun libro da esportare")
                # Crea file JSON vuoto
                with open(filepath, 'w', encoding='utf-8') as jsonfile:
                    json.dump([], jsonfile)
                return filepath

            # Converti in dict
            books_data = []
            for book in books:
                books_data.append({
                    'id': book.id,
                    'title': book.title,
                    'price': float(book.price) if book.price else None,
                    'rating': book.rating,
                    'availability': book.availability,
                    'upc': book.upc,
                    'category': book.category,
                    'description': book.description,
                    'scraped_at': book.scraped_at.isoformat() if book.scraped_at else None,
                    'url': book.url
                })

            # Scrivi JSON
            with open(filepath, 'w', encoding='utf-8') as jsonfile:
                if pretty:
                    json.dump(books_data, jsonfile, indent=2, ensure_ascii=False)
                else:
                    json.dump(books_data, jsonfile, ensure_ascii=False)

            logger.info(f"Esportati {len(books)} libri in {filepath}")
            return filepath

        except Exception as e:
            logger.error(f"Errore export JSON: {e}")
            import traceback
            traceback.print_exc()
            return ""

    def export_statistics_to_json(self, filename: str = None, pretty: bool = True) -> str:
        """
        Esporta statistiche complete in JSON

        Args:
            filename: Nome file (default: statistics_YYYYMMDD.json)
            pretty: Se True formatta JSON con indentazione

        Returns:
            Path del file creato
        """
        try:
            if filename is None:
                timestamp = datetime.now().strftime("%Y%m%d")
                filename = f"statistics_{timestamp}.json"

            filepath = os.path.join(self.export_dir, filename)

            # Raccogli tutte le statistiche
            stats_data = {
                'summary': self.analytics.get_database_summary(),
                'price_statistics': self.analytics.get_price_statistics(),
                'rating_distribution': self.analytics.get_rating_distribution(),
                'category_statistics': self.analytics.get_category_statistics(),
                'top_categories': [
                    {'category': cat, 'count': count}
                    for cat, count in self.analytics.get_most_popular_categories(10)
                ],
                'availability': self.analytics.get_availability_summary(),
                'generated_at': datetime.now().isoformat()
            }

            # Scrivi JSON
            with open(filepath, 'w', encoding='utf-8') as jsonfile:
                if pretty:
                    json.dump(stats_data, jsonfile, indent=2, ensure_ascii=False)
                else:
                    json.dump(stats_data, jsonfile, ensure_ascii=False)

            logger.info(f"Statistiche complete esportate in {filepath}")
            return filepath

        except Exception as e:
            logger.error(f"Errore export statistiche JSON: {e}")
            return ""

    def export_category_to_json(self, category: str, filename: str = None) -> str:
        """
        Esporta libri di una categoria in JSON

        Args:
            category: Nome categoria
            filename: Nome file

        Returns:
            Path del file creato
        """
        try:
            if filename is None:
                timestamp = datetime.now().strftime("%Y%m%d")
                safe_category = category.replace(' ', '_').replace('/', '-')
                filename = f"{safe_category}_{timestamp}.json"

            filepath = os.path.join(self.export_dir, filename)

            # Ottieni libri
            books = self.db.get_books_by_category(category)

            # Converti in lista se è un generatore
            if books is not None:
                books = list(books)

            if not books:
                logger.warning(f"Nessun libro nella categoria {category}")
                # Crea JSON vuoto
                data = {
                    'category': category,
                    'total_books': 0,
                    'exported_at': datetime.now().isoformat(),
                    'books': []
                }
                with open(filepath, 'w', encoding='utf-8') as jsonfile:
                    json.dump(data, jsonfile, indent=2, ensure_ascii=False)
                return filepath

            # Converti in dict
            data = {
                'category': category,
                'total_books': len(books),
                'exported_at': datetime.now().isoformat(),
                'books': [
                    {
                        'id': book.id,
                        'title': book.title,
                        'price': float(book.price) if book.price else None,
                        'rating': book.rating,
                        'availability': book.availability,
                        'description': book.description,
                        'url': book.url
                    }
                    for book in books
                ]
            }

            # Scrivi JSON
            with open(filepath, 'w', encoding='utf-8') as jsonfile:
                json.dump(data, jsonfile, indent=2, ensure_ascii=False)

            logger.info(f"Categoria {category} esportata in {filepath}")
            return filepath

        except Exception as e:
            logger.error(f"Errore export categoria JSON: {e}")
            import traceback
            traceback.print_exc()
            return ""

    # ==================== MARKDOWN EXPORT ====================

    def generate_markdown_report(self, filename: str = None) -> str:
        """
        Genera report completo in Markdown

        Args:
            filename: Nome file (default: report_YYYYMMDD.md)

        Returns:
            Path del file creato
        """
        try:
            if filename is None:
                timestamp = datetime.now().strftime("%Y%m%d")
                filename = f"report_{timestamp}.md"

            filepath = os.path.join(self.export_dir, filename)

            # Raccogli dati
            summary = self.analytics.get_database_summary()
            price_stats = self.analytics.get_price_statistics()
            rating_stats = self.analytics.get_rating_statistics()
            top_cats = self.analytics.get_most_popular_categories(10)
            top_expensive = self.analytics.get_most_expensive_books(10)
            top_cheap = self.analytics.get_cheapest_books(10)

            # Genera Markdown
            md_content = f"""# 📚 Books Database Report

**Generated**: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

---

## 📊 Overview

- **Total Books**: {summary['overview']['total_books']:,}
- **Total Categories**: {summary['overview']['total_categories']}
- **In Stock**: {summary['overview']['in_stock']} ({summary['overview']['in_stock_percentage']}%)

---

## 💰 Price Statistics

| Metric | Value |
|--------|-------|
| Average | £{price_stats['mean']:.2f} |
| Median | £{price_stats['median']:.2f} |
| Minimum | £{price_stats['min']:.2f} |
| Maximum | £{price_stats['max']:.2f} |
| Std Dev | £{price_stats['stdev']:.2f} |
| Range | £{price_stats['range']:.2f} |

### Price Distribution

- **Budget** (<£20): {self.analytics.classify_books_by_price()['budget']} books
- **Mid-range** (£20-40): {self.analytics.classify_books_by_price()['mid_range']} books
- **Premium** (>£40): {self.analytics.classify_books_by_price()['premium']} books

---

## ⭐ Rating Statistics

| Metric | Value |
|--------|-------|
| Average | {rating_stats['mean']:.2f}/5 |
| Median | {rating_stats['median']}/5 |
| Mode | {rating_stats['mode']}/5 |

---

## 📚 Top 10 Categories

| Rank | Category | Books |
|------|----------|-------|
"""

            for i, (cat, count) in enumerate(top_cats, 1):
                md_content += f"| {i} | {cat} | {count} |\n"

            md_content += f"""
---

## 💎 Top 10 Most Expensive Books

| Rank | Title | Price |
|------|-------|-------|
"""

            for i, book in enumerate(top_expensive, 1):
                title = book.title[:50] + '...' if len(book.title) > 50 else book.title
                md_content += f"| {i} | {title} | £{book.price:.2f} |\n"

            md_content += f"""
---

## 💵 Top 10 Cheapest Books

| Rank | Title | Price | Rating |
|------|-------|-------|--------|
"""

            for i, book in enumerate(top_cheap, 1):
                title = book.title[:50] + '...' if len(book.title) > 50 else book.title
                stars = "⭐" * book.rating if book.rating else "N/A"
                md_content += f"| {i} | {title} | £{book.price:.2f} | {stars} |\n"

            md_content += """
---

## 📈 Summary

This report was automatically generated from the Books Database.
Data is current as of the generation timestamp shown at the top.

---

*Generated by Books Database Exporter*
"""

            # Scrivi file
            with open(filepath, 'w', encoding='utf-8') as mdfile:
                mdfile.write(md_content)

            logger.info(f"Report Markdown generato in {filepath}")
            return filepath

        except Exception as e:
            logger.error(f"Errore generazione Markdown: {e}")
            return ""

    def generate_category_markdown(self, category: str, filename: str = None) -> str:
        """
        Genera report Markdown per una categoria specifica

        Args:
            category: Nome categoria
            filename: Nome file

        Returns:
            Path del file creato
        """
        try:
            if filename is None:
                safe_category = category.replace(' ', '_').replace('/', '-')
                filename = f"{safe_category}_report.md"

            filepath = os.path.join(self.export_dir, filename)

            # Ottieni dati categoria
            books = self.db.get_books_by_category(category)

            # Converti in lista se è un generatore
            if books is not None:
                books = list(books)

            if not books:
                logger.warning(f"Nessun libro nella categoria {category}")
                # Crea report vuoto
                md_content = f"""# 📚 {category} - Category Report

**Generated**: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

---

## 📊 Overview

- **Total Books**: 0
- **Average Price**: £0.00
- **Average Rating**: 0.0/5

---

*No books found in this category*

---

*Generated by Books Database Exporter*
"""
                with open(filepath, 'w', encoding='utf-8') as mdfile:
                    mdfile.write(md_content)
                return filepath

            # Calcola statistiche
            prices = [b.price for b in books if b.price]
            ratings = [b.rating for b in books if b.rating]

            avg_price = sum(prices) / len(prices) if prices else 0
            avg_rating = sum(ratings) / len(ratings) if ratings else 0

            # Genera Markdown
            md_content = f"""# 📚 {category} - Category Report

**Generated**: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

---

## 📊 Overview

- **Total Books**: {len(books)}
- **Average Price**: £{avg_price:.2f}
- **Average Rating**: {avg_rating:.2f}/5

---

## 📖 All Books in {category}

| Title | Price | Rating | Availability |
|-------|-------|--------|--------------|
"""

            # Ordina per prezzo
            sorted_books = sorted(books, key=lambda b: b.price if b.price else 0)

            for book in sorted_books:
                title = book.title[:60] + '...' if len(book.title) > 60 else book.title
                stars = "⭐" * book.rating if book.rating else "N/A"
                md_content += f"| {title} | £{book.price:.2f} | {stars} | {book.availability} |\n"

            md_content += """
---

*Generated by Books Database Exporter*
"""

            # Scrivi file
            with open(filepath, 'w', encoding='utf-8') as mdfile:
                mdfile.write(md_content)

            logger.info(f"Report categoria {category} generato in {filepath}")
            return filepath

        except Exception as e:
            logger.error(f"Errore generazione Markdown categoria: {e}")
            import traceback
            traceback.print_exc()
            return ""

    # ==================== UTILITY METHODS ====================

    def export_all_formats(self, base_name: str = None) -> Dict[str, str]:
        """
        Esporta in tutti i formati contemporaneamente

        Args:
            base_name: Nome base per i file (default: export_YYYYMMDD)

        Returns:
            Dict con paths dei file creati
        """
        try:
            if base_name is None:
                timestamp = datetime.now().strftime("%Y%m%d")
                base_name = f"export_{timestamp}"

            results = {
                'csv_books': self.export_all_books_to_csv(f"{base_name}_books.csv"),
                'csv_stats': self.export_statistics_to_csv(f"{base_name}_stats.csv"),
                'json_books': self.export_all_books_to_json(f"{base_name}_books.json"),
                'json_stats': self.export_statistics_to_json(f"{base_name}_stats.json"),
                'markdown_report': self.generate_markdown_report(f"{base_name}_report.md")
            }

            logger.info(f"Export completo: {len(results)} file generati")
            return results

        except Exception as e:
            logger.error(f"Errore export multiplo: {e}")
            return {}

    def get_export_summary(self) -> Dict:
        """
        Riepilogo file nella directory export

        Returns:
            Dict con info sui file presenti
        """
        try:
            export_path = Path(self.export_dir)

            if not export_path.exists():
                return {'total_files': 0, 'files': []}

            files = []
            for file in export_path.iterdir():
                if file.is_file():
                    files.append({
                        'name': file.name,
                        'size_kb': file.stat().st_size / 1024,
                        'modified': datetime.fromtimestamp(file.stat().st_mtime).isoformat()
                    })

            return {
                'total_files': len(files),
                'export_directory': str(export_path.absolute()),
                'files': sorted(files, key=lambda x: x['modified'], reverse=True)
            }

        except Exception as e:
            logger.error(f"Errore riepilogo export: {e}")
            return {}
