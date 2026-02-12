"""
Query SQL avanzate per Books Database
Fornisce query complesse, ottimizzate e parametrizzate

Categorie:
- Query con aggregazioni complesse
- Query con subquery
- Query con JOIN
- Full-text search avanzato
- Query builder dinamico
- Query ottimizzate per performance
"""

import logging
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime, timedelta

from sqlalchemy import func, case, and_, or_, cast, Float, Integer, desc, asc, text
from sqlalchemy.orm import Session
from db_manager import DatabaseManager
from models import Book, ScrapingLog

logger = logging.getLogger(__name__)


class AdvancedQueries:
    """
    Classe per query SQL avanzate e ottimizzate

    Usage:
        db = DatabaseManager()
        queries = AdvancedQueries(db)
        results = queries.get_books_above_category_average('Fiction')
    """

    def __init__(self, db_manager: DatabaseManager):
        """
        Inizializza con database manager

        Args:
            db_manager: Istanza DatabaseManager
        """
        self.db = db_manager
        logger.info("AdvancedQueries inizializzato")

    # ==================== QUERY CON SUBQUERY ====================

    def get_books_above_category_average(self, category: str = None) -> List[Book]:
        """
        Trova libri con prezzo superiore alla media della loro categoria

        Args:
            category: Categoria specifica (None = tutte)

        Returns:
            Lista Book con prezzo > media categoria
        """
        try:
            with self.db.get_session() as session:
                # Subquery: calcola media per categoria
                avg_subquery = session.query(
                    Book.category,
                    func.avg(Book.price).label('avg_price')
                ).group_by(Book.category).subquery()

                # Query principale: JOIN con subquery
                query = session.query(Book).join(
                    avg_subquery,
                    Book.category == avg_subquery.c.category
                ).filter(Book.price > avg_subquery.c.avg_price)

                if category:
                    query = query.filter(Book.category == category)

                books = query.all()

                logger.info(f"Trovati {len(books)} libri sopra media categoria")
                return books

        except Exception as e:
            logger.error(f"Errore query above average: {e}")
            return []

    def get_books_below_category_average(self, category: str = None) -> List[Book]:
        """
        Trova libri con prezzo inferiore alla media della loro categoria

        Args:
            category: Categoria specifica (None = tutte)

        Returns:
            Lista Book con prezzo < media categoria
        """
        try:
            with self.db.get_session() as session:
                # Subquery: calcola media per categoria
                avg_subquery = session.query(
                    Book.category,
                    func.avg(Book.price).label('avg_price')
                ).group_by(Book.category).subquery()

                # Query principale
                query = session.query(Book).join(
                    avg_subquery,
                    Book.category == avg_subquery.c.category
                ).filter(Book.price < avg_subquery.c.avg_price)

                if category:
                    query = query.filter(Book.category == category)

                books = query.all()

                logger.info(f"Trovati {len(books)} libri sotto media categoria")
                return books

        except Exception as e:
            logger.error(f"Errore query below average: {e}")
            return []

    def get_outlier_books(self, std_threshold: float = 2.0) -> Dict[str, List[Book]]:
        """
        Trova libri outlier (prezzo molto alto/basso rispetto alla categoria)

        Args:
            std_threshold: Soglia deviazioni standard (default 2.0)

        Returns:
            Dict {'high_outliers': [...], 'low_outliers': [...]}
        """
        try:
            with self.db.get_session() as session:
                import statistics

                outliers = {'high_outliers': [], 'low_outliers': []}

                # Per ogni categoria
                categories = session.query(Book.category).distinct().all()

                for (cat,) in categories:
                    if not cat:
                        continue

                    # Ottieni prezzi categoria
                    prices = session.query(Book.price).filter(
                        Book.category == cat
                    ).all()
                    prices = [p[0] for p in prices if p[0]]

                    if len(prices) < 3:
                        continue

                    mean = statistics.mean(prices)
                    stdev = statistics.stdev(prices)

                    threshold_high = mean + (std_threshold * stdev)
                    threshold_low = mean - (std_threshold * stdev)

                    # Trova outliers alti
                    high = session.query(Book).filter(
                        and_(
                            Book.category == cat,
                            Book.price > threshold_high
                        )
                    ).all()
                    outliers['high_outliers'].extend(high)

                    # Trova outliers bassi
                    low = session.query(Book).filter(
                        and_(
                            Book.category == cat,
                            Book.price < threshold_low
                        )
                    ).all()
                    outliers['low_outliers'].extend(low)

                logger.info(f"Outliers: {len(outliers['high_outliers'])} alti, "
                           f"{len(outliers['low_outliers'])} bassi")
                return outliers

        except Exception as e:
            logger.error(f"Errore ricerca outliers: {e}")
            return {'high_outliers': [], 'low_outliers': []}

    # ==================== QUERY CON CASE WHEN ====================

    def classify_books_multi_criteria(self) -> List[Dict]:
        """
        Classifica libri su più criteri con CASE WHEN

        Criteri:
        - Price tier (Budget/Mid/Premium)
        - Rating tier (Low/Medium/High)
        - Combined tier (Bargain/Good Value/Luxury)

        Returns:
            Lista dict con classificazione
        """
        try:
            with self.db.get_session() as session:
                # CASE WHEN per price tier
                price_tier = case(
                    (Book.price < 20, 'Budget'),
                    (Book.price.between(20, 40), 'Mid-range'),
                    (Book.price > 40, 'Premium')
                )

                # CASE WHEN per rating tier
                rating_tier = case(
                    (Book.rating <= 2, 'Low'),
                    (Book.rating.between(3, 4), 'Medium'),
                    (Book.rating >= 5, 'High')
                )

                # CASE WHEN combinato
                combined_tier = case(
                    (and_(Book.price < 20, Book.rating >= 4), 'Bargain'),
                    (and_(Book.price.between(20, 40), Book.rating >= 3), 'Good Value'),
                    (and_(Book.price > 40, Book.rating >= 4), 'Luxury'),
                    (and_(Book.price > 40, Book.rating < 3), 'Overpriced'),
                    else_='Average'
                )

                results = session.query(
                    Book.id,
                    Book.title,
                    Book.price,
                    Book.rating,
                    Book.category,
                    price_tier.label('price_tier'),
                    rating_tier.label('rating_tier'),
                    combined_tier.label('combined_tier')
                ).all()

                # Converti in lista di dict
                classified = []
                for row in results:
                    classified.append({
                        'id': row.id,
                        'title': row.title,
                        'price': row.price,
                        'rating': row.rating,
                        'category': row.category,
                        'price_tier': row.price_tier,
                        'rating_tier': row.rating_tier,
                        'combined_tier': row.combined_tier
                    })

                logger.info(f"Classificati {len(classified)} libri su più criteri")
                return classified

        except Exception as e:
            logger.error(f"Errore classificazione multi-criteria: {e}")
            return []

    def get_tier_distribution(self) -> Dict[str, Dict[str, int]]:
        """
        Distribuzione libri per tier

        Returns:
            Dict con conteggi per ogni tier
        """
        try:
            with self.db.get_session() as session:
                # Price tiers
                price_tier = case(
                    (Book.price < 20, 'Budget'),
                    (Book.price.between(20, 40), 'Mid-range'),
                    (Book.price > 40, 'Premium')
                )

                price_counts = session.query(
                    price_tier.label('tier'),
                    func.count(Book.id).label('count')
                ).group_by(price_tier).all()

                # Rating tiers
                rating_tier = case(
                    (Book.rating <= 2, 'Low'),
                    (Book.rating.between(3, 4), 'Medium'),
                    (Book.rating >= 5, 'High')
                )

                rating_counts = session.query(
                    rating_tier.label('tier'),
                    func.count(Book.id).label('count')
                ).group_by(rating_tier).all()

                distribution = {
                    'price_tiers': {tier: count for tier, count in price_counts},
                    'rating_tiers': {tier: count for tier, count in rating_counts}
                }

                logger.info("Distribuzione tier calcolata")
                return distribution

        except Exception as e:
            logger.error(f"Errore distribuzione tier: {e}")
            return {}

    # ==================== QUERY CON AGGREGAZIONI COMPLESSE ====================

    def get_category_comparison_matrix(self) -> List[Dict]:
        """
        Matrice comparativa completa tra categorie

        Returns:
            Lista dict con metriche per categoria
        """
        try:
            with self.db.get_session() as session:
                results = session.query(
                    Book.category,
                    func.count(Book.id).label('total_books'),
                    func.avg(Book.price).label('avg_price'),
                    func.min(Book.price).label('min_price'),
                    func.max(Book.price).label('max_price'),
                    func.avg(Book.rating).label('avg_rating'),
                    func.count(case((Book.rating >= 4, 1))).label('high_rated_count'),
                    func.sum(Book.price).label('total_value'),
                    func.count(case((Book.price < 20, 1))).label('budget_count'),
                    func.count(case((Book.price > 40, 1))).label('premium_count')
                ).group_by(Book.category).all()

                matrix = []
                for row in results:
                    if row.category:
                        matrix.append({
                            'category': row.category,
                            'total_books': row.total_books,
                            'avg_price': round(row.avg_price, 2) if row.avg_price else 0,
                            'min_price': round(row.min_price, 2) if row.min_price else 0,
                            'max_price': round(row.max_price, 2) if row.max_price else 0,
                            'price_range': round(row.max_price - row.min_price, 2) if row.max_price and row.min_price else 0,
                            'avg_rating': round(row.avg_rating, 2) if row.avg_rating else 0,
                            'high_rated_count': row.high_rated_count,
                            'high_rated_percentage': round((row.high_rated_count / row.total_books * 100), 1) if row.total_books > 0 else 0,
                            'total_value': round(row.total_value, 2) if row.total_value else 0,
                            'budget_count': row.budget_count,
                            'premium_count': row.premium_count
                        })

                # Ordina per total_books decrescente
                matrix.sort(key=lambda x: x['total_books'], reverse=True)

                logger.info(f"Matrice comparativa generata per {len(matrix)} categorie")
                return matrix

        except Exception as e:
            logger.error(f"Errore generazione matrice: {e}")
            return []

    def get_price_rating_segments(self) -> Dict[str, Dict]:
        """
        Segmentazione incrociata prezzo x rating

        Returns:
            Dict con conteggi e medie per ogni segmento
        """
        try:
            with self.db.get_session() as session:
                segments = {}

                price_ranges = [
                    ('Budget', 0, 20),
                    ('Mid-range', 20, 40),
                    ('Premium', 40, 100)
                ]

                rating_ranges = [
                    ('Low', 0, 2),
                    ('Medium', 3, 4),
                    ('High', 5, 5)
                ]

                for price_name, price_min, price_max in price_ranges:
                    for rating_name, rating_min, rating_max in rating_ranges:
                        segment_key = f"{price_name}_{rating_name}"

                        books = session.query(Book).filter(
                            and_(
                                Book.price >= price_min,
                                Book.price < price_max,
                                Book.rating >= rating_min,
                                Book.rating <= rating_max
                            )
                        ).all()

                        if books:
                            segments[segment_key] = {
                                'count': len(books),
                                'avg_price': round(sum(b.price for b in books) / len(books), 2),
                                'avg_rating': round(sum(b.rating for b in books) / len(books), 2),
                                'percentage': 0  # Calcolato dopo
                            }
                        else:
                            segments[segment_key] = {
                                'count': 0,
                                'avg_price': 0,
                                'avg_rating': 0,
                                'percentage': 0
                            }

                # Calcola percentuali
                total_books = sum(s['count'] for s in segments.values())
                for segment in segments.values():
                    segment['percentage'] = round((segment['count'] / total_books * 100), 1) if total_books > 0 else 0

                logger.info(f"Segmentazione completata: {len(segments)} segmenti")
                return segments

        except Exception as e:
            logger.error(f"Errore segmentazione: {e}")
            return {}

    # ==================== FULL-TEXT SEARCH AVANZATO ====================

    def search_books_advanced(
        self,
        keywords: str = None,
        category: str = None,
        min_price: float = None,
        max_price: float = None,
        min_rating: int = None,
        max_rating: int = None,
        availability: str = None,
        sort_by: str = 'title',
        sort_order: str = 'asc',
        limit: int = 100
    ) -> List[Book]:
        """
        Ricerca avanzata multi-criterio

        Args:
            keywords: Cerca in title e description
            category: Filtra per categoria
            min_price: Prezzo minimo
            max_price: Prezzo massimo
            min_rating: Rating minimo
            max_rating: Rating massimo
            availability: Filtra per disponibilità
            sort_by: Campo ordinamento (title, price, rating)
            sort_order: Ordine (asc, desc)
            limit: Massimo risultati

        Returns:
            Lista Book filtrati e ordinati
        """
        try:
            with self.db.get_session() as session:
                query = session.query(Book)

                # Filtro keywords (title OR description)
                if keywords:
                    search_pattern = f"%{keywords}%"
                    query = query.filter(
                        or_(
                            Book.title.like(search_pattern),
                            Book.description.like(search_pattern)
                        )
                    )

                # Filtro categoria
                if category:
                    query = query.filter(Book.category == category)

                # Filtro prezzo
                if min_price is not None:
                    query = query.filter(Book.price >= min_price)
                if max_price is not None:
                    query = query.filter(Book.price <= max_price)

                # Filtro rating
                if min_rating is not None:
                    query = query.filter(Book.rating >= min_rating)
                if max_rating is not None:
                    query = query.filter(Book.rating <= max_rating)

                # Filtro availability
                if availability:
                    query = query.filter(Book.availability.like(f"%{availability}%"))

                # Ordinamento
                sort_column = getattr(Book, sort_by, Book.title)
                if sort_order.lower() == 'desc':
                    query = query.order_by(desc(sort_column))
                else:
                    query = query.order_by(asc(sort_column))

                # Limit
                query = query.limit(limit)

                books = query.all()

                logger.info(f"Ricerca avanzata: trovati {len(books)} risultati")
                return books

        except Exception as e:
            logger.error(f"Errore ricerca avanzata: {e}")
            return []

    def search_by_multiple_keywords(self, keywords: List[str], match_all: bool = False) -> List[Book]:
        """
        Ricerca con multiple keywords

        Args:
            keywords: Lista di parole chiave
            match_all: Se True richiede tutte le keywords (AND), altrimenti almeno una (OR)

        Returns:
            Lista Book che matchano
        """
        try:
            with self.db.get_session() as session:
                query = session.query(Book)

                conditions = []
                for keyword in keywords:
                    pattern = f"%{keyword}%"
                    conditions.append(
                        or_(
                            Book.title.like(pattern),
                            Book.description.like(pattern)
                        )
                    )

                if match_all:
                    # AND: tutti i keywords devono matchare
                    query = query.filter(and_(*conditions))
                else:
                    # OR: almeno un keyword deve matchare
                    query = query.filter(or_(*conditions))

                books = query.all()

                logger.info(f"Multi-keyword search: {len(books)} risultati")
                return books

        except Exception as e:
            logger.error(f"Errore multi-keyword search: {e}")
            return []

    # ==================== RANKING & TOP N ====================

    def get_top_books_by_value(self, limit: int = 20) -> List[Tuple[Book, float]]:
        """
        Top libri per rapporto qualità/prezzo

        Value score = (rating / 5) / (price / max_price)

        Args:
            limit: Numero di libri da ritornare

        Returns:
            Lista di tuple (Book, value_score)
        """
        try:
            with self.db.get_session() as session:
                # Trova max price
                max_price = session.query(func.max(Book.price)).scalar()

                if not max_price or max_price == 0:
                    return []

                # Calcola value score per ogni libro
                books_with_score = []

                books = session.query(Book).filter(
                    and_(Book.price > 0, Book.rating > 0)
                ).all()

                for book in books:
                    # Normalizza rating (0-1) e prezzo (0-1)
                    normalized_rating = book.rating / 5.0
                    normalized_price = book.price / max_price

                    # Value score: alto rating e basso prezzo = alto valore
                    value_score = normalized_rating / normalized_price if normalized_price > 0 else 0

                    books_with_score.append((book, round(value_score, 3)))

                # Ordina per value score decrescente
                books_with_score.sort(key=lambda x: x[1], reverse=True)

                logger.info(f"Top {limit} libri per value calcolati")
                return books_with_score[:limit]

        except Exception as e:
            logger.error(f"Errore calcolo value: {e}")
            return []

    def get_category_rankings(self, metric: str = 'avg_price') -> List[Tuple[str, float]]:
        """
        Ranking categorie per metrica specifica

        Args:
            metric: 'avg_price', 'avg_rating', 'total_books', 'total_value'

        Returns:
            Lista tuple (categoria, valore) ordinata
        """
        try:
            with self.db.get_session() as session:
                if metric == 'avg_price':
                    results = session.query(
                        Book.category,
                        func.avg(Book.price).label('value')
                    ).group_by(Book.category).all()

                elif metric == 'avg_rating':
                    results = session.query(
                        Book.category,
                        func.avg(Book.rating).label('value')
                    ).group_by(Book.category).all()

                elif metric == 'total_books':
                    results = session.query(
                        Book.category,
                        func.count(Book.id).label('value')
                    ).group_by(Book.category).all()

                elif metric == 'total_value':
                    results = session.query(
                        Book.category,
                        func.sum(Book.price).label('value')
                    ).group_by(Book.category).all()

                else:
                    logger.warning(f"Metrica non valida: {metric}")
                    return []

                # Filtra None e ordina
                rankings = [
                    (cat, round(float(val), 2) if val else 0) 
                    for cat, val in results if cat
                ]
                rankings.sort(key=lambda x: x[1], reverse=True)

                logger.info(f"Ranking categorie per {metric} calcolato")
                return rankings

        except Exception as e:
            logger.error(f"Errore ranking categorie: {e}")
            return []

    # ==================== ANALISI TEMPORALI ====================

    def get_scraping_performance_metrics(self) -> Dict:
        """
        Metriche performance scraping nel tempo

        Returns:
            Dict con metriche performance
        """
        try:
            with self.db.get_session() as session:
                logs = session.query(ScrapingLog).filter(
                    ScrapingLog.status == 'completed'
                ).all()

                if not logs:
                    return {}

                durations = []
                books_per_second = []

                for log in logs:
                    if log.started_at and log.completed_at:
                        duration = (log.completed_at - log.started_at).total_seconds()
                        durations.append(duration)

                        if duration > 0 and log.books_scraped:
                            speed = log.books_scraped / duration
                            books_per_second.append(speed)

                import statistics

                metrics = {
                    'total_scraping_runs': len(logs),
                    'total_books_scraped': sum(log.books_scraped for log in logs if log.books_scraped),
                    'total_errors': sum(log.errors_count for log in logs if log.errors_count),
                    'avg_duration_seconds': round(statistics.mean(durations), 2) if durations else 0,
                    'min_duration_seconds': round(min(durations), 2) if durations else 0,
                    'max_duration_seconds': round(max(durations), 2) if durations else 0,
                    'avg_speed_books_per_sec': round(statistics.mean(books_per_second), 3) if books_per_second else 0,
                    'last_scraping': logs[-1].started_at.isoformat() if logs[-1].started_at else None
                }

                logger.info("Metriche performance scraping calcolate")
                return metrics

        except Exception as e:
            logger.error(f"Errore metriche performance: {e}")
            return {}

    # ==================== UTILITY METHODS ====================

    def get_random_books(self, limit: int = 10) -> List[Book]:
        """
        Ottieni libri casuali (per featured/suggestions)

        Args:
            limit: Numero libri casuali

        Returns:
            Lista Book casuali
        """
        try:
            with self.db.get_session() as session:
                # SQLite usa RANDOM(), PostgreSQL usa RANDOM(), MySQL usa RAND()
                books = session.query(Book).order_by(func.random()).limit(limit).all()

                logger.info(f"Recuperati {len(books)} libri casuali")
                return books

        except Exception as e:
            logger.error(f"Errore random books: {e}")
            return []

    def get_books_count_by_filters(
        self,
        category: str = None,
        min_price: float = None,
        max_price: float = None,
        min_rating: int = None
    ) -> int:
        """
        Conta libri che matchano filtri (per paginazione)

        Args:
            category: Categoria
            min_price: Prezzo min
            max_price: Prezzo max
            min_rating: Rating min

        Returns:
            Conteggio libri
        """
        try:
            with self.db.get_session() as session:
                query = session.query(func.count(Book.id))

                if category:
                    query = query.filter(Book.category == category)
                if min_price is not None:
                    query = query.filter(Book.price >= min_price)
                if max_price is not None:
                    query = query.filter(Book.price <= max_price)
                if min_rating is not None:
                    query = query.filter(Book.rating >= min_rating)

                count = query.scalar()
                return count or 0

        except Exception as e:
            logger.error(f"Errore conteggio filtri: {e}")
            return 0
