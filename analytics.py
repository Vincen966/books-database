"""
Modulo di analisi dati per Books Database
Fornisce statistiche, aggregazioni e insights sui libri scrapati

Categorie di analisi:
- Prezzi: distribuzione, range, statistiche descrittive
- Rating: distribuzione, top rated, correlazioni
- Categorie: popolarità, confronti, statistiche
- Availability: stock analysis
- Analisi comparative e correlazioni
"""

import logging
from typing import Dict, List, Tuple, Optional
from datetime import datetime
from collections import Counter
import statistics

from sqlalchemy import func, and_, or_
from db_manager import DatabaseManager
from models import Book, ScrapingLog

logger = logging.getLogger(__name__)


class BooksAnalytics:
    """
    Classe per analisi statistiche complete del database libri

    Usage:
        db = DatabaseManager()
        analytics = BooksAnalytics(db)
        stats = analytics.get_price_statistics()
    """

    def __init__(self, db_manager: DatabaseManager):
        """
        Inizializza analytics con database manager

        Args:
            db_manager: Istanza di DatabaseManager
        """
        self.db = db_manager
        logger.info("BooksAnalytics inizializzato")

    # ==================== ANALISI PREZZI ====================

    def get_price_statistics(self) -> Dict:
        """
        Calcola statistiche descrittive complete sui prezzi

        Returns:
            Dict con min, max, mean, median, stdev, percentili
        """
        try:
            with self.db.get_session() as session:
                prices = session.query(Book.price).all()
                prices = [p[0] for p in prices if p[0] is not None]

                if not prices:
                    return {}

                # Calcola percentili
                sorted_prices = sorted(prices)
                n = len(sorted_prices)
                p25_idx = int(n * 0.25)
                p75_idx = int(n * 0.75)
                p90_idx = int(n * 0.90)

                stats = {
                    'count': len(prices),
                    'min': round(min(prices), 2),
                    'max': round(max(prices), 2),
                    'mean': round(statistics.mean(prices), 2),
                    'median': round(statistics.median(prices), 2),
                    'stdev': round(statistics.stdev(prices), 2) if len(prices) > 1 else 0,
                    'variance': round(statistics.variance(prices), 2) if len(prices) > 1 else 0,
                    'percentile_25': round(sorted_prices[p25_idx], 2),
                    'percentile_75': round(sorted_prices[p75_idx], 2),
                    'percentile_90': round(sorted_prices[p90_idx], 2),
                    'range': round(max(prices) - min(prices), 2)
                }

                logger.info(f"Statistiche prezzi calcolate: media £{stats['mean']}")
                return stats

        except Exception as e:
            logger.error(f"Errore calcolo statistiche prezzi: {e}")
            return {}

    def get_price_distribution(self) -> List[float]:
        """
        Ottieni lista completa prezzi per istogrammi

        Returns:
            Lista di tutti i prezzi (utile per grafici)
        """
        try:
            with self.db.get_session() as session:
                prices = session.query(Book.price).all()
                return [p[0] for p in prices if p[0] is not None]
        except Exception as e:
            logger.error(f"Errore recupero distribuzione prezzi: {e}")
            return []

    def classify_books_by_price(self) -> Dict[str, int]:
        """
        Classifica libri in fasce di prezzo

        Fasce:
        - budget: < £20
        - mid_range: £20-40
        - premium: > £40

        Returns:
            Dict con conteggi per fascia
        """
        try:
            with self.db.get_session() as session:
                all_prices = session.query(Book.price).all()

                budget = sum(1 for p in all_prices if p[0] and p[0] < 20)
                mid_range = sum(1 for p in all_prices if p[0] and 20 <= p[0] <= 40)
                premium = sum(1 for p in all_prices if p[0] and p[0] > 40)

                classification = {
                    'budget': budget,
                    'mid_range': mid_range,
                    'premium': premium
                }

                logger.info(f"Classificazione prezzi: {classification}")
                return classification

        except Exception as e:
            logger.error(f"Errore classificazione prezzi: {e}")
            return {'budget': 0, 'mid_range': 0, 'premium': 0}

    def get_books_by_price_range(self, min_price: float, max_price: float) -> List[Book]:
        """
        Filtra libri per range di prezzo

        Args:
            min_price: Prezzo minimo
            max_price: Prezzo massimo

        Returns:
            Lista di Book nel range specificato
        """
        try:
            with self.db.get_session() as session:
                books = session.query(Book).filter(
                    and_(Book.price >= min_price, Book.price <= max_price)
                ).order_by(Book.price).all()

                logger.info(f"Trovati {len(books)} libri tra £{min_price}-{max_price}")
                return books

        except Exception as e:
            logger.error(f"Errore filtro per range prezzi: {e}")
            return []

    def get_most_expensive_books(self, limit: int = 10) -> List[Book]:
        """
        Top N libri più costosi

        Args:
            limit: Numero di libri da ritornare

        Returns:
            Lista di Book ordinati per prezzo decrescente
        """
        try:
            with self.db.get_session() as session:
                books = session.query(Book)                    .order_by(Book.price.desc())                    .limit(limit).all()

                logger.info(f"Recuperati top {limit} libri più costosi")
                return books

        except Exception as e:
            logger.error(f"Errore recupero libri costosi: {e}")
            return []

    def get_cheapest_books(self, limit: int = 10) -> List[Book]:
        """
        Top N libri più economici

        Args:
            limit: Numero di libri da ritornare

        Returns:
            Lista di Book ordinati per prezzo crescente
        """
        try:
            with self.db.get_session() as session:
                books = session.query(Book)                    .order_by(Book.price.asc())                    .limit(limit).all()

                logger.info(f"Recuperati top {limit} libri più economici")
                return books

        except Exception as e:
            logger.error(f"Errore recupero libri economici: {e}")
            return []

    # ==================== ANALISI RATING ====================

    def get_rating_distribution(self) -> Dict[int, int]:
        """
        Distribuzione libri per rating (1-5 stelle)

        Returns:
            Dict {rating: count} es. {1: 195, 2: 205, ...}
        """
        try:
            with self.db.get_session() as session:
                results = session.query(
                    Book.rating,
                    func.count(Book.id).label('count')
                ).group_by(Book.rating).all()

                distribution = {rating: count for rating, count in results}

                # Assicura che tutti i rating 1-5 siano presenti
                for r in range(1, 6):
                    if r not in distribution:
                        distribution[r] = 0

                logger.info(f"Distribuzione rating: {distribution}")
                return dict(sorted(distribution.items()))

        except Exception as e:
            logger.error(f"Errore calcolo distribuzione rating: {e}")
            return {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}

    def get_rating_statistics(self) -> Dict:
        """
        Statistiche descrittive sui rating

        Returns:
            Dict con media, mediana, moda rating
        """
        try:
            with self.db.get_session() as session:
                ratings = session.query(Book.rating).all()
                ratings = [r[0] for r in ratings if r[0] is not None]

                if not ratings:
                    return {}

                # Calcola moda (rating più frequente)
                rating_counts = Counter(ratings)
                mode = rating_counts.most_common(1)[0][0]

                stats = {
                    'count': len(ratings),
                    'mean': round(statistics.mean(ratings), 2),
                    'median': statistics.median(ratings),
                    'mode': mode,
                    'min': min(ratings),
                    'max': max(ratings)
                }

                logger.info(f"Statistiche rating: media {stats['mean']} stelle")
                return stats

        except Exception as e:
            logger.error(f"Errore calcolo statistiche rating: {e}")
            return {}

    def get_top_rated_books(self, min_rating: int = 4, limit: int = 20) -> List[Book]:
        """
        Libri con rating alto

        Args:
            min_rating: Rating minimo (default 4)
            limit: Numero massimo libri

        Returns:
            Lista Book con rating >= min_rating
        """
        try:
            with self.db.get_session() as session:
                books = session.query(Book)                    .filter(Book.rating >= min_rating)                    .order_by(Book.rating.desc(), Book.price.asc())                    .limit(limit).all()

                logger.info(f"Trovati {len(books)} libri con rating >= {min_rating}")
                return books

        except Exception as e:
            logger.error(f"Errore recupero top rated: {e}")
            return []

    def get_low_rated_books(self, max_rating: int = 2, limit: int = 20) -> List[Book]:
        """
        Libri con rating basso

        Args:
            max_rating: Rating massimo (default 2)
            limit: Numero massimo libri

        Returns:
            Lista Book con rating <= max_rating
        """
        try:
            with self.db.get_session() as session:
                books = session.query(Book)                    .filter(Book.rating <= max_rating)                    .order_by(Book.rating.asc(), Book.price.desc())                    .limit(limit).all()

                logger.info(f"Trovati {len(books)} libri con rating <= {max_rating}")
                return books

        except Exception as e:
            logger.error(f"Errore recupero low rated: {e}")
            return []

    def get_average_rating_by_category(self) -> Dict[str, float]:
        """
        Rating medio per ogni categoria

        Returns:
            Dict {categoria: rating_medio}
        """
        try:
            with self.db.get_session() as session:
                results = session.query(
                    Book.category,
                    func.avg(Book.rating).label('avg_rating')
                ).group_by(Book.category).all()

                avg_ratings = {
                    cat: round(avg, 2) 
                    for cat, avg in results if cat and avg
                }

                logger.info(f"Calcolati rating medi per {len(avg_ratings)} categorie")
                return avg_ratings

        except Exception as e:
            logger.error(f"Errore calcolo rating per categoria: {e}")
            return {}

    # ==================== ANALISI CATEGORIE ====================

    def get_category_statistics(self) -> Dict[str, Dict]:
        """
        Statistiche complete per ogni categoria

        Returns:
            Dict {categoria: {count, avg_price, avg_rating, price_range}}
        """
        try:
            with self.db.get_session() as session:
                results = session.query(
                    Book.category,
                    func.count(Book.id).label('count'),
                    func.avg(Book.price).label('avg_price'),
                    func.min(Book.price).label('min_price'),
                    func.max(Book.price).label('max_price'),
                    func.avg(Book.rating).label('avg_rating')
                ).group_by(Book.category).all()

                stats = {}
                for row in results:
                    if row.category:
                        stats[row.category] = {
                            'count': row.count,
                            'avg_price': round(row.avg_price, 2) if row.avg_price else 0,
                            'min_price': round(row.min_price, 2) if row.min_price else 0,
                            'max_price': round(row.max_price, 2) if row.max_price else 0,
                            'avg_rating': round(row.avg_rating, 2) if row.avg_rating else 0,
                            'price_range': (
                                round(row.min_price, 2) if row.min_price else 0,
                                round(row.max_price, 2) if row.max_price else 0
                            )
                        }

                logger.info(f"Statistiche calcolate per {len(stats)} categorie")
                return stats

        except Exception as e:
            logger.error(f"Errore calcolo statistiche categorie: {e}")
            return {}

    def get_books_count_by_category(self) -> Dict[str, int]:
        """
        Conta libri per ogni categoria

        Returns:
            Dict {categoria: count}
        """
        try:
            with self.db.get_session() as session:
                results = session.query(
                    Book.category,
                    func.count(Book.id).label('count')
                ).group_by(Book.category).all()

                counts = {cat: count for cat, count in results if cat}

                logger.info(f"Conteggio libri per {len(counts)} categorie")
                return counts

        except Exception as e:
            logger.error(f"Errore conteggio per categoria: {e}")
            return {}

    def get_most_popular_categories(self, limit: int = 10) -> List[Tuple[str, int]]:
        """
        Top N categorie per numero di libri

        Args:
            limit: Numero di categorie da ritornare

        Returns:
            Lista di tuple (categoria, count) ordinata
        """
        try:
            with self.db.get_session() as session:
                results = session.query(
                    Book.category,
                    func.count(Book.id).label('count')
                ).group_by(Book.category)                 .order_by(func.count(Book.id).desc())                 .limit(limit).all()

                popular = [(cat, count) for cat, count in results if cat]

                logger.info(f"Top {limit} categorie recuperate")
                return popular

        except Exception as e:
            logger.error(f"Errore recupero top categorie: {e}")
            return []

    def get_least_popular_categories(self, limit: int = 10) -> List[Tuple[str, int]]:
        """
        Categorie con meno libri

        Args:
            limit: Numero di categorie da ritornare

        Returns:
            Lista di tuple (categoria, count) ordinata crescente
        """
        try:
            with self.db.get_session() as session:
                results = session.query(
                    Book.category,
                    func.count(Book.id).label('count')
                ).group_by(Book.category)                 .order_by(func.count(Book.id).asc())                 .limit(limit).all()

                least = [(cat, count) for cat, count in results if cat]

                logger.info(f"Bottom {limit} categorie recuperate")
                return least

        except Exception as e:
            logger.error(f"Errore recupero categorie meno popolari: {e}")
            return []

    # ==================== ANALISI AVAILABILITY ====================

    def get_availability_summary(self) -> Dict:
        """
        Riepilogo disponibilità libri

        Returns:
            Dict con conteggi per stato disponibilità
        """
        try:
            with self.db.get_session() as session:
                # Conta libri "In stock"
                in_stock = session.query(func.count(Book.id))                    .filter(Book.availability.like('%In stock%')).scalar()

                # Conta totale
                total = session.query(func.count(Book.id)).scalar()

                out_of_stock = total - in_stock

                summary = {
                    'total': total,
                    'in_stock': in_stock,
                    'out_of_stock': out_of_stock,
                    'in_stock_percentage': round((in_stock / total * 100), 2) if total > 0 else 0
                }

                logger.info(f"Availability: {in_stock}/{total} in stock")
                return summary

        except Exception as e:
            logger.error(f"Errore calcolo availability: {e}")
            return {}

    def get_out_of_stock_books(self) -> List[Book]:
        """
        Lista libri non disponibili

        Returns:
            Lista Book out of stock
        """
        try:
            with self.db.get_session() as session:
                books = session.query(Book)                    .filter(~Book.availability.like('%In stock%')).all()

                logger.info(f"Trovati {len(books)} libri out of stock")
                return books

        except Exception as e:
            logger.error(f"Errore recupero out of stock: {e}")
            return []

    # ==================== ANALISI COMPARATIVE ====================

    def compare_categories(self, cat1: str, cat2: str) -> Dict:
        """
        Confronta due categorie

        Args:
            cat1: Prima categoria
            cat2: Seconda categoria

        Returns:
            Dict con statistiche comparative
        """
        try:
            stats1 = self._get_single_category_stats(cat1)
            stats2 = self._get_single_category_stats(cat2)

            if not stats1 or not stats2:
                logger.warning(f"Una delle categorie non trovata: {cat1}, {cat2}")
                return {}

            comparison = {
                cat1: stats1,
                cat2: stats2,
                'differences': {
                    'price_diff': round(stats1['avg_price'] - stats2['avg_price'], 2),
                    'rating_diff': round(stats1['avg_rating'] - stats2['avg_rating'], 2),
                    'count_diff': stats1['count'] - stats2['count'],
                    'more_expensive': cat1 if stats1['avg_price'] > stats2['avg_price'] else cat2,
                    'better_rated': cat1 if stats1['avg_rating'] > stats2['avg_rating'] else cat2,
                    'more_books': cat1 if stats1['count'] > stats2['count'] else cat2
                }
            }

            logger.info(f"Confronto completato: {cat1} vs {cat2}")
            return comparison

        except Exception as e:
            logger.error(f"Errore confronto categorie: {e}")
            return {}

    def _get_single_category_stats(self, category: str) -> Optional[Dict]:
        """Helper: statistiche singola categoria"""
        try:
            with self.db.get_session() as session:
                books = session.query(Book).filter(Book.category == category).all()

                if not books:
                    return None

                prices = [b.price for b in books if b.price]
                ratings = [b.rating for b in books if b.rating]

                return {
                    'count': len(books),
                    'avg_price': round(statistics.mean(prices), 2) if prices else 0,
                    'avg_rating': round(statistics.mean(ratings), 2) if ratings else 0,
                    'min_price': round(min(prices), 2) if prices else 0,
                    'max_price': round(max(prices), 2) if prices else 0,
                    'price_range': (
                        round(min(prices), 2) if prices else 0,
                        round(max(prices), 2) if prices else 0
                    )
                }
        except Exception as e:
            logger.error(f"Errore stats categoria {category}: {e}")
            return None

    def get_price_vs_rating_correlation(self) -> Dict:
        """
        Analizza correlazione tra prezzo e rating

        Returns:
            Dict con coefficiente correlazione e interpretazione
        """
        try:
            with self.db.get_session() as session:
                books = session.query(Book.price, Book.rating).all()
                prices = [b[0] for b in books if b[0] and b[1]]
                ratings = [b[1] for b in books if b[0] and b[1]]

                if len(prices) < 2:
                    return {'correlation': 0, 'interpretation': 'Dati insufficienti'}

                # Calcola correlazione di Pearson
                correlation = self._pearson_correlation(prices, ratings)

                # Interpreta correlazione
                if abs(correlation) < 0.3:
                    interpretation = "Correlazione debole/nulla"
                elif abs(correlation) < 0.7:
                    interpretation = "Correlazione moderata"
                else:
                    interpretation = "Correlazione forte"

                if correlation > 0:
                    interpretation += " positiva (prezzi alti → rating alti)"
                elif correlation < 0:
                    interpretation += " negativa (prezzi alti → rating bassi)"

                result = {
                    'correlation': round(correlation, 3),
                    'interpretation': interpretation,
                    'sample_size': len(prices)
                }

                logger.info(f"Correlazione prezzo-rating: {correlation:.3f}")
                return result

        except Exception as e:
            logger.error(f"Errore calcolo correlazione: {e}")
            return {}

    def _pearson_correlation(self, x: List[float], y: List[float]) -> float:
        """Helper: calcola correlazione di Pearson"""
        n = len(x)
        if n == 0:
            return 0.0

        mean_x = statistics.mean(x)
        mean_y = statistics.mean(y)

        numerator = sum((x[i] - mean_x) * (y[i] - mean_y) for i in range(n))
        denominator_x = sum((x[i] - mean_x) ** 2 for i in range(n))
        denominator_y = sum((y[i] - mean_y) ** 2 for i in range(n))

        if denominator_x == 0 or denominator_y == 0:
            return 0.0

        return numerator / (denominator_x * denominator_y) ** 0.5

    # ==================== ANALISI GENERALI ====================

    def get_database_summary(self) -> Dict:
        """
        Riepilogo completo del database

        Returns:
            Dict con tutte le metriche principali
        """
        try:
            total_books = self.db.get_total_books_count()
            price_stats = self.get_price_statistics()
            rating_stats = self.get_rating_statistics()
            categories_count = len(self.db.get_categories())
            availability = self.get_availability_summary()

            summary = {
                'overview': {
                    'total_books': total_books,
                    'total_categories': categories_count,
                    'in_stock': availability.get('in_stock', 0),
                    'in_stock_percentage': availability.get('in_stock_percentage', 0)
                },
                'prices': {
                    'average': price_stats.get('mean', 0),
                    'median': price_stats.get('median', 0),
                    'min': price_stats.get('min', 0),
                    'max': price_stats.get('max', 0),
                    'total_value': round(price_stats.get('mean', 0) * total_books, 2)
                },
                'ratings': {
                    'average': rating_stats.get('mean', 0),
                    'median': rating_stats.get('median', 0),
                    'mode': rating_stats.get('mode', 0)
                },
                'timestamp': datetime.utcnow().isoformat()
            }

            logger.info("Database summary generato")
            return summary

        except Exception as e:
            logger.error(f"Errore generazione summary: {e}")
            return {}

    def get_scraping_history(self) -> List[Dict]:
        """
        Storico esecuzioni scraping

        Returns:
            Lista di dict con info su ogni scraping
        """
        try:
            logs = self.db.get_all_scraping_logs()

            history = []
            for log in logs:
                history.append({
                    'id': log.id,
                    'started_at': log.started_at.isoformat() if log.started_at else None,
                    'completed_at': log.completed_at.isoformat() if log.completed_at else None,
                    'books_scraped': log.books_scraped,
                    'errors_count': log.errors_count,
                    'status': log.status,
                    'duration_seconds': (
                        (log.completed_at - log.started_at).total_seconds()
                        if log.completed_at and log.started_at else None
                    )
                })

            logger.info(f"Recuperati {len(history)} log scraping")
            return history

        except Exception as e:
            logger.error(f"Errore recupero scraping history: {e}")
            return []

    # ==================== UTILITY METHODS ====================

    def print_summary_report(self) -> str:
        """
        Genera report testuale formattato

        Returns:
            String con report completo
        """
        summary = self.get_database_summary()
        top_cats = self.get_most_popular_categories(5)

        report = f"""
╔══════════════════════════════════════════════════════════╗
║           BOOKS DATABASE - SUMMARY REPORT                ║
╚══════════════════════════════════════════════════════════╝

📊 OVERVIEW
   Total Books: {summary['overview']['total_books']}
   Total Categories: {summary['overview']['total_categories']}
   In Stock: {summary['overview']['in_stock']} ({summary['overview']['in_stock_percentage']}%)

💰 PRICES
   Average: £{summary['prices']['average']}
   Median: £{summary['prices']['median']}
   Range: £{summary['prices']['min']} - £{summary['prices']['max']}
   Total Value: £{summary['prices']['total_value']}

⭐ RATINGS
   Average: {summary['ratings']['average']}/5
   Median: {summary['ratings']['median']}/5
   Mode: {summary['ratings']['mode']}/5

📚 TOP 5 CATEGORIES
"""
        for i, (cat, count) in enumerate(top_cats, 1):
            report += f"   {i}. {cat:<30} ({count} books)"

        report += f" Report generated: {summary['timestamp']}"
        report += "═" * 60 + ""

        return report