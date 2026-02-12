"""
📚 Books Database - Command Line Interface (CLI)
CLI professionale per gestione database e automazione

Features:
- Query database da terminale
- Statistiche rapide
- Export batch
- Report automatici
- Ricerca avanzata

Usage:
    python cli.py --help
    python cli.py stats
    python cli.py search "fiction"
    python cli.py export --format csv
"""

import argparse
import sys
import os
import logging
from datetime import datetime
from typing import List, Optional
import json

# Fix encoding per Windows
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

from db_manager import DatabaseManager
from analytics import BooksAnalytics
from exporters import DataExporter

# Setup logging
logging.basicConfig(
    level=logging.WARNING,  # Solo warning ed errori
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

# ==================== COLORS & FORMATTING ====================

class Colors:
    """ANSI color codes per output colorato"""
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

def print_header(text: str):
    """Stampa header colorato"""
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'=' * 70}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}  {text}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{'=' * 70}{Colors.ENDC}\n")

def print_success(text: str):
    """Stampa messaggio successo"""
    print(f"{Colors.OKGREEN}[OK] {text}{Colors.ENDC}")

def print_error(text: str):
    """Stampa messaggio errore"""
    print(f"{Colors.FAIL}[ERROR] {text}{Colors.ENDC}")

def print_warning(text: str):
    """Stampa messaggio warning"""
    print(f"{Colors.WARNING}[WARNING] {text}{Colors.ENDC}")

def print_info(text: str):
    """Stampa messaggio info"""
    print(f"{Colors.OKCYAN}[INFO] {text}{Colors.ENDC}")

# ==================== CLI COMMANDS ====================

class BooksCLI:
    """Command Line Interface per Books Database"""

    def __init__(self):
        """Inizializza CLI"""
        self.db = DatabaseManager()
        self.analytics = BooksAnalytics(self.db)
        self.exporter = DataExporter(self.db)

    # ==================== STATS COMMAND ====================

    def cmd_stats(self, args):
        """Mostra statistiche database"""
        print_header("DATABASE STATISTICS")

        try:
            summary = self.analytics.get_database_summary()
            price_stats = self.analytics.get_price_statistics()
            rating_stats = self.analytics.get_rating_statistics()
            avail = self.analytics.get_availability_summary()

            # Overview
            print(f"{Colors.BOLD}OVERVIEW{Colors.ENDC}")
            print(f"  Total Books:      {summary['overview']['total_books']:,}")
            print(f"  Total Categories: {summary['overview']['total_categories']}")
            print(f"  In Stock:         {avail['in_stock']} ({summary['overview']['in_stock_percentage']}%)")
            print(f"  Out of Stock:     {avail['out_of_stock']}")

            # Price Statistics
            print(f"\n{Colors.BOLD}PRICE STATISTICS{Colors.ENDC}")
            print(f"  Average:  £{price_stats['mean']:.2f}")
            print(f"  Median:   £{price_stats['median']:.2f}")
            print(f"  Min:      £{price_stats['min']:.2f}")
            print(f"  Max:      £{price_stats['max']:.2f}")
            print(f"  Std Dev:  £{price_stats['stdev']:.2f}")
            print(f"  Range:    £{price_stats['range']:.2f}")

            # Price Classification
            price_class = self.analytics.classify_books_by_price()
            print(f"\n{Colors.BOLD}PRICE DISTRIBUTION{Colors.ENDC}")
            print(f"  Budget (<£20):       {price_class['budget']} books")
            print(f"  Mid-range (£20-40):  {price_class['mid_range']} books")
            print(f"  Premium (>£40):      {price_class['premium']} books")

            # Rating Statistics
            print(f"\n{Colors.BOLD}RATING STATISTICS{Colors.ENDC}")
            print(f"  Average:  {rating_stats['mean']:.2f}/5")
            print(f"  Median:   {rating_stats['median']}/5")
            print(f"  Mode:     {rating_stats['mode']}/5")

            # Rating Distribution
            rating_dist = self.analytics.get_rating_distribution()
            print(f"\n{Colors.BOLD}RATING DISTRIBUTION{Colors.ENDC}")
            for rating in range(1, 6):
                count = rating_dist.get(rating, 0)
                stars = "*" * rating
                bar = "#" * int(count / 10)
                print(f"  {stars:5} {count:3d} books {bar}")

            # Top Categories
            print(f"\n{Colors.BOLD}TOP 10 CATEGORIES{Colors.ENDC}")
            top_cats = self.analytics.get_most_popular_categories(10)
            for i, (cat, count) in enumerate(top_cats, 1):
                print(f"  {i:2d}. {cat:30s} {count:3d} books")

            print_success("Statistics displayed successfully")

        except Exception as e:
            print_error(f"Error displaying statistics: {e}")
            logger.error(f"Stats error: {e}", exc_info=True)

    # ==================== SEARCH COMMAND ====================

    def cmd_search(self, args):
        """Ricerca libri"""
        print_header(f"SEARCH: '{args.query}'")

        try:
            # Get all books
            all_books = list(self.db.get_all_books())

            # Filter by query
            query = args.query.lower()
            results = [
                book for book in all_books
                if query in book.title.lower() or 
                   query in book.category.lower()
            ]

            # Apply filters
            if args.category:
                results = [b for b in results if b.category == args.category]

            if args.rating:
                results = [b for b in results if b.rating == args.rating]

            if args.min_price:
                results = [b for b in results if b.price >= args.min_price]

            if args.max_price:
                results = [b for b in results if b.price <= args.max_price]

            # Display results
            print_info(f"Found {len(results)} book(s)")

            if not results:
                print_warning("No books found matching your criteria")
                return

            # Limit results
            limit = args.limit or len(results)
            results = results[:limit]

            print(f"\n{Colors.BOLD}RESULTS (showing {len(results)}):{Colors.ENDC}\n")

            for i, book in enumerate(results, 1):
                stars = "*" * book.rating
                print(f"{Colors.BOLD}{i:3d}. {book.title[:60]}{Colors.ENDC}")
                print(f"     Price: £{book.price:.2f}  |  Rating: {stars:5}  |  Category: {book.category}")
                print(f"     Stock: {book.availability}")
                if args.verbose:
                    print(f"     UPC: {book.upc}")
                    print(f"     URL: {book.url}")
                print()

            print_success(f"Search completed: {len(results)} results")

        except Exception as e:
            print_error(f"Search error: {e}")
            logger.error(f"Search error: {e}", exc_info=True)

    # ==================== EXPORT COMMAND ====================

    def cmd_export(self, args):
        """Export dati"""
        print_header(f"EXPORT: {args.format.upper()}")

        try:
            output_file = args.output

            if args.format == 'csv':
                if args.category:
                    filepath = self.exporter.export_category_to_csv(args.category, output_file)
                    print_info(f"Exporting category '{args.category}' to CSV...")
                else:
                    filepath = self.exporter.export_all_books_to_csv(output_file)
                    print_info("Exporting all books to CSV...")

            elif args.format == 'json':
                if args.category:
                    filepath = self.exporter.export_category_to_json(args.category, output_file)
                    print_info(f"Exporting category '{args.category}' to JSON...")
                else:
                    filepath = self.exporter.export_all_books_to_json(output_file)
                    print_info("Exporting all books to JSON...")

            elif args.format == 'md':
                if args.category:
                    filepath = self.exporter.generate_category_markdown(args.category, output_file)
                    print_info(f"Generating category '{args.category}' report...")
                else:
                    filepath = self.exporter.generate_markdown_report(output_file)
                    print_info("Generating complete report...")

            elif args.format == 'stats':
                if args.output and args.output.endswith('.json'):
                    filepath = self.exporter.export_statistics_to_json(output_file)
                else:
                    filepath = self.exporter.export_statistics_to_csv(output_file)
                print_info("Exporting statistics...")

            elif args.format == 'all':
                print_info("Exporting all formats...")
                base_name = output_file or f"export_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                results = self.exporter.export_all_formats(base_name)

                if results:
                    print(f"\n{Colors.BOLD}FILES CREATED:{Colors.ENDC}")
                    for format_type, path in results.items():
                        if path:
                            print(f"  [+] {format_type:20s} -> {path}")
                    print_success(f"All formats exported: {len(results)} files created")
                else:
                    print_error("Export failed")
                return

            else:
                print_error(f"Unknown format: {args.format}")
                return

            if filepath:
                print_success(f"Export completed: {filepath}")
            else:
                print_error("Export failed")

        except Exception as e:
            print_error(f"Export error: {e}")
            logger.error(f"Export error: {e}", exc_info=True)

    # ==================== LIST COMMAND ====================

    def cmd_list(self, args):
        """Lista categorie o libri"""
        print_header("LIST")

        try:
            if args.type == 'categories':
                print_info("Listing all categories...")
                cat_stats = self.analytics.get_category_statistics()

                categories = sorted(cat_stats.items(), key=lambda x: x[1]['count'], reverse=True)

                print(f"\n{Colors.BOLD}CATEGORIES ({len(categories)} total):{Colors.ENDC}\n")
                print(f"{'#':>3} {'Category':30} {'Books':>6} {'Avg Price':>10} {'Avg Rating':>11}")
                print("-" * 65)

                for i, (cat, stats) in enumerate(categories, 1):
                    print(f"{i:3d} {cat:30} {stats['count']:6d} £{stats['avg_price']:8.2f} {stats['avg_rating']:10.2f}/5")

                print_success(f"Listed {len(categories)} categories")

            elif args.type == 'top':
                print_info("Listing top books by price...")

                if args.sort == 'price':
                    books = self.analytics.get_most_expensive_books(args.limit)
                    title = "MOST EXPENSIVE BOOKS"
                elif args.sort == 'cheapest':
                    books = self.analytics.get_cheapest_books(args.limit)
                    title = "CHEAPEST BOOKS"
                else:
                    print_error(f"Unknown sort: {args.sort}")
                    return

                print(f"\n{Colors.BOLD}{title} (top {args.limit}):{Colors.ENDC}\n")

                for i, book in enumerate(books, 1):
                    stars = "*" * book.rating
                    print(f"{i:2d}. £{book.price:6.2f} {stars:5} {book.title[:50]}")

                print_success(f"Listed top {len(books)} books")

        except Exception as e:
            print_error(f"List error: {e}")
            logger.error(f"List error: {e}", exc_info=True)

    # ==================== INFO COMMAND ====================

    def cmd_info(self, args):
        """Mostra info database"""
        print_header("DATABASE INFO")

        try:
            summary = self.analytics.get_database_summary()

            print(f"{Colors.BOLD}DATABASE:{Colors.ENDC}")
            # Fix: usa engine.url invece di db_path
            db_url = str(self.db.engine.url)
            print(f"  Location: {db_url}")
            print(f"  Engine:   SQLite")

            print(f"\n{Colors.BOLD}CONTENT:{Colors.ENDC}")
            print(f"  Books:      {summary['overview']['total_books']:,}")
            print(f"  Categories: {summary['overview']['total_categories']}")

            print(f"\n{Colors.BOLD}TABLES:{Colors.ENDC}")
            print(f"  - books (main table)")

            print(f"\n{Colors.BOLD}EXPORT DIRECTORY:{Colors.ENDC}")
            export_summary = self.exporter.get_export_summary()
            print(f"  Location: {export_summary.get('export_directory', 'N/A')}")
            print(f"  Files:    {export_summary.get('total_files', 0)}")

            print_success("Database info displayed")

        except Exception as e:
            print_error(f"Info error: {e}")
            logger.error(f"Info error: {e}", exc_info=True)

    # ==================== CATEGORY COMMAND ====================

    def cmd_category(self, args):
        """Mostra dettagli categoria"""
        print_header(f"CATEGORY: {args.name}")

        try:
            # Get category stats
            cat_stats = self.analytics.get_category_statistics()

            if args.name not in cat_stats:
                print_error(f"Category '{args.name}' not found")
                print_info("Use 'python cli.py list categories' to see all categories")
                return

            stats = cat_stats[args.name]

            # Display stats
            print(f"{Colors.BOLD}STATISTICS:{Colors.ENDC}")
            print(f"  Total Books:  {stats['count']}")
            print(f"  Avg Price:    £{stats['avg_price']:.2f}")
            print(f"  Price Range:  £{stats['price_range'][0]:.2f} - £{stats['price_range'][1]:.2f}")
            print(f"  Avg Rating:   {stats['avg_rating']:.2f}/5")

            # Get books
            books = list(self.db.get_books_by_category(args.name))

            if args.show_books:
                print(f"\n{Colors.BOLD}BOOKS IN CATEGORY ({len(books)}):{Colors.ENDC}\n")

                for i, book in enumerate(books[:args.limit], 1):
                    stars = "*" * book.rating
                    print(f"{i:3d}. £{book.price:6.2f} {stars:5} {book.title[:50]}")

            print_success(f"Category info displayed: {stats['count']} books")

        except Exception as e:
            print_error(f"Category error: {e}")
            logger.error(f"Category error: {e}", exc_info=True)


# ==================== MAIN CLI ====================

def main():
    """Main CLI entry point"""

    # Create parser
    parser = argparse.ArgumentParser(
        description="Books Database CLI - Manage your books database from command line",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python cli.py stats                              # Show database statistics
  python cli.py search "fiction"                   # Search books
  python cli.py search "light" --rating 5          # Search 5-star books
  python cli.py export --format csv                # Export all books to CSV
  python cli.py export --format json --category Fiction  # Export category
  python cli.py list categories                    # List all categories
  python cli.py category Fiction --show-books      # Show category details
        """
    )

    # Create subparsers
    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # STATS command
    parser_stats = subparsers.add_parser('stats', help='Show database statistics')

    # SEARCH command
    parser_search = subparsers.add_parser('search', help='Search books')
    parser_search.add_argument('query', help='Search query (title or category)')
    parser_search.add_argument('--category', help='Filter by category')
    parser_search.add_argument('--rating', type=int, choices=[1,2,3,4,5], help='Filter by rating')
    parser_search.add_argument('--min-price', type=float, help='Minimum price')
    parser_search.add_argument('--max-price', type=float, help='Maximum price')
    parser_search.add_argument('--limit', type=int, default=20, help='Max results (default: 20)')
    parser_search.add_argument('-v', '--verbose', action='store_true', help='Show detailed info')

    # EXPORT command
    parser_export = subparsers.add_parser('export', help='Export data')
    parser_export.add_argument('--format', choices=['csv', 'json', 'md', 'stats', 'all'], 
                               required=True, help='Export format')
    parser_export.add_argument('--output', help='Output filename')
    parser_export.add_argument('--category', help='Export specific category')

    # LIST command
    parser_list = subparsers.add_parser('list', help='List items')
    parser_list.add_argument('type', choices=['categories', 'top'], help='What to list')
    parser_list.add_argument('--sort', choices=['price', 'cheapest'], default='price', 
                            help='Sort order (for top)')
    parser_list.add_argument('--limit', type=int, default=10, help='Number of items')

    # INFO command
    parser_info = subparsers.add_parser('info', help='Show database info')

    # CATEGORY command
    parser_category = subparsers.add_parser('category', help='Show category details')
    parser_category.add_argument('name', help='Category name')
    parser_category.add_argument('--show-books', action='store_true', help='Show books in category')
    parser_category.add_argument('--limit', type=int, default=20, help='Max books to show')

    # Parse arguments
    args = parser.parse_args()

    # Execute command
    if not args.command:
        parser.print_help()
        return

    try:
        cli = BooksCLI()

        if args.command == 'stats':
            cli.cmd_stats(args)
        elif args.command == 'search':
            cli.cmd_search(args)
        elif args.command == 'export':
            cli.cmd_export(args)
        elif args.command == 'list':
            cli.cmd_list(args)
        elif args.command == 'info':
            cli.cmd_info(args)
        elif args.command == 'category':
            cli.cmd_category(args)
        else:
            print_error(f"Unknown command: {args.command}")
            parser.print_help()

    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user")
        sys.exit(0)
    except Exception as e:
        print_error(f"Unexpected error: {e}")
        logger.error(f"CLI error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
