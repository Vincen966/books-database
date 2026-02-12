"""
Database Manager con SQLAlchemy per gestione persistenza dati
"""
import logging
from pathlib import Path
from typing import List, Optional, Set, Iterator
from contextlib import contextmanager
from datetime import datetime

from sqlalchemy import create_engine, func
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.exc import SQLAlchemyError, IntegrityError

from models import Base, Book, ScrapingLog
from config import DATABASE_URL

logger = logging.getLogger(__name__)


class DatabaseManager:
    """
    Gestisce tutte le operazioni database con SQLAlchemy ORM

    Features:
    - Context manager per session management
    - Query helpers per operazioni comuni
    - Gestione transazioni e rollback
    - Logging operazioni
    - Expire_on_commit=False per evitare DetachedInstanceError
    """

    def __init__(self, database_url: str = DATABASE_URL):
        """
        Inizializza database engine e session factory

        Args:
            database_url: Connection string SQLAlchemy
        """
        self.engine = create_engine(
            database_url,
            echo=False,  # Set True per debug SQL
            pool_pre_ping=True,  # Verifica connessioni prima dell'uso
            connect_args={"check_same_thread": False} if "sqlite" in database_url else {}
        )
        self.SessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=self.engine,
            expire_on_commit=False  # ✅ FIX: Evita DetachedInstanceError
        )
        logger.info(f"Database engine inizializzato: {database_url}")

    @contextmanager
    def get_session(self) -> Iterator[Session]:
        """
        Context manager per session SQLAlchemy

        Usage:
            with db_manager.get_session() as session:
                session.query(Book).all()

        Yields:
            Session SQLAlchemy
        """
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception as e:
            session.rollback()
            logger.error(f"Errore durante transazione: {e}")
            raise
        finally:
            session.close()

    def create_tables(self):
        """Crea tutte le tabelle definite nei models"""
        try:
            Base.metadata.create_all(bind=self.engine)
            logger.info("Tabelle database create con successo")
        except SQLAlchemyError as e:
            logger.error(f"Errore creazione tabelle: {e}")
            raise

    def drop_tables(self):
        """Elimina tutte le tabelle (ATTENZIONE: cancella tutti i dati!)"""
        try:
            Base.metadata.drop_all(bind=self.engine)
            logger.warning("Tutte le tabelle sono state eliminate")
        except SQLAlchemyError as e:
            logger.error(f"Errore eliminazione tabelle: {e}")
            raise

    # ==================== Book Operations ====================

    def add_book(self, book_data: dict) -> Optional[Book]:
        """
        Aggiunge nuovo libro al database
        Gestisce automaticamente duplicati su title e UPC

        Args:
            book_data: Dizionario con dati libro

        Returns:
            Oggetto Book salvato o None se duplicato/errore
        """
        try:
            with self.get_session() as session:
                book = Book(**book_data)
                session.add(book)
                session.commit()
                session.refresh(book)
                logger.debug(f"Libro aggiunto: {book.title}")
                return book
        except IntegrityError as e:
            # Gestisce UNIQUE constraint su title o UPC
            logger.debug(f"Libro già esistente (duplicato): {book_data.get('title', 'Unknown')}")
            return None
        except SQLAlchemyError as e:
            logger.error(f"Errore aggiunta libro: {e}")
            return None

    def get_book_by_id(self, book_id: int) -> Optional[Book]:
        """Recupera libro per ID"""
        try:
            with self.get_session() as session:
                book = session.get(Book, book_id)
                return book
        except SQLAlchemyError as e:
            logger.error(f"Errore recupero libro {book_id}: {e}")
            return None

    def get_book_by_upc(self, upc: str) -> Optional[Book]:
        """Recupera libro per UPC"""
        try:
            with self.get_session() as session:
                book = session.query(Book).filter(Book.upc == upc).first()
                return book
        except SQLAlchemyError as e:
            logger.error(f"Errore recupero libro con UPC {upc}: {e}")
            return None

    def get_book_by_title(self, title: str) -> Optional[Book]:
        """Recupera libro per titolo esatto"""
        try:
            with self.get_session() as session:
                book = session.query(Book).filter(Book.title == title).first()
                return book
        except SQLAlchemyError as e:
            logger.error(f"Errore recupero libro con titolo {title}: {e}")
            return None

    def book_exists(self, upc: str = None, title: str = None) -> bool:
        """
        Verifica se libro esiste già nel database (per UPC o title)

        Args:
            upc: UPC del libro
            title: Titolo del libro

        Returns:
            True se libro esiste, False altrimenti
        """
        try:
            with self.get_session() as session:
                query = session.query(Book)

                if upc and title:
                    # Controlla entrambi
                    exists = query.filter((Book.upc == upc) | (Book.title == title)).first() is not None
                elif upc:
                    exists = query.filter(Book.upc == upc).first() is not None
                elif title:
                    exists = query.filter(Book.title == title).first() is not None
                else:
                    return False

                return exists
        except SQLAlchemyError as e:
            logger.error(f"Errore verifica esistenza libro: {e}")
            return False

    def get_all_books(self, limit: Optional[int] = None, offset: int = 0) -> List[Book]:
        """
        Recupera tutti i libri con paginazione opzionale

        Args:
            limit: Numero massimo risultati
            offset: Offset per paginazione

        Returns:
            Lista oggetti Book (expire_on_commit=False evita DetachedInstanceError)
        """
        try:
            with self.get_session() as session:
                query = session.query(Book).offset(offset)
                if limit:
                    query = query.limit(limit)
                books = query.all()
                # Con expire_on_commit=False, gli oggetti restano accessibili
                return books
        except SQLAlchemyError as e:
            logger.error(f"Errore recupero libri: {e}")
            return []

    def get_books_by_category(self, category: str) -> List[Book]:
        """Recupera libri per categoria"""
        try:
            with self.get_session() as session:
                books = session.query(Book).filter(Book.category == category).all()
                return books
        except SQLAlchemyError as e:
            logger.error(f"Errore recupero libri categoria {category}: {e}")
            return []

    def get_books_by_rating(self, min_rating: int) -> List[Book]:
        """Recupera libri con rating >= min_rating"""
        try:
            with self.get_session() as session:
                books = session.query(Book).filter(Book.rating >= min_rating).all()
                return books
        except SQLAlchemyError as e:
            logger.error(f"Errore recupero libri per rating: {e}")
            return []

    def search_books(self, search_term: str) -> List[Book]:
        """
        Cerca libri per titolo o descrizione

        Args:
            search_term: Termine da cercare

        Returns:
            Lista libri che contengono il termine
        """
        try:
            with self.get_session() as session:
                search_pattern = f"%{search_term}%"
                books = session.query(Book).filter(
                    (Book.title.like(search_pattern)) | 
                    (Book.description.like(search_pattern))
                ).all()
                return books
        except SQLAlchemyError as e:
            logger.error(f"Errore ricerca libri: {e}")
            return []

    def update_book(self, book_id: int, **kwargs) -> bool:
        """
        Aggiorna campi di un libro

        Args:
            book_id: ID libro da aggiornare
            **kwargs: Campi da aggiornare

        Returns:
            True se successo, False altrimenti
        """
        try:
            with self.get_session() as session:
                book = session.get(Book, book_id)
                if book:
                    for key, value in kwargs.items():
                        setattr(book, key, value)
                    session.commit()
                    logger.info(f"Libro {book_id} aggiornato")
                    return True
                return False
        except SQLAlchemyError as e:
            logger.error(f"Errore aggiornamento libro {book_id}: {e}")
            return False

    def delete_book(self, book_id: int) -> bool:
        """Elimina libro per ID"""
        try:
            with self.get_session() as session:
                book = session.get(Book, book_id)
                if book:
                    session.delete(book)
                    session.commit()
                    logger.info(f"Libro {book_id} eliminato")
                    return True
                return False
        except SQLAlchemyError as e:
            logger.error(f"Errore eliminazione libro {book_id}: {e}")
            return False

    # ==================== Statistics & Aggregations ====================

    def get_total_books_count(self) -> int:
        """Conta totale libri nel database"""
        try:
            with self.get_session() as session:
                count = session.query(func.count(Book.id)).scalar()
                return count or 0
        except SQLAlchemyError as e:
            logger.error(f"Errore conteggio libri: {e}")
            return 0

    def get_categories(self) -> Set[str]:
        """Recupera lista categorie uniche"""
        try:
            with self.get_session() as session:
                categories = session.query(Book.category).distinct().all()
                return {cat[0] for cat in categories if cat[0]}
        except SQLAlchemyError as e:
            logger.error(f"Errore recupero categorie: {e}")
            return set()

    def get_category_stats(self) -> dict:
        """
        Statistiche per categoria

        Returns:
            Dict {categoria: {count, avg_price, avg_rating}}
        """
        try:
            with self.get_session() as session:
                results = session.query(
                    Book.category,
                    func.count(Book.id).label('count'),
                    func.avg(Book.price).label('avg_price'),
                    func.avg(Book.rating).label('avg_rating')
                ).group_by(Book.category).all()

                return {
                    row.category: {
                        'count': row.count,
                        'avg_price': round(row.avg_price, 2) if row.avg_price else 0,
                        'avg_rating': round(row.avg_rating, 1) if row.avg_rating else 0
                    }
                    for row in results
                }
        except SQLAlchemyError as e:
            logger.error(f"Errore statistiche categorie: {e}")
            return {}

    def get_price_statistics(self) -> dict:
        """Statistiche prezzi"""
        try:
            with self.get_session() as session:
                stats = session.query(
                    func.min(Book.price).label('min'),
                    func.max(Book.price).label('max'),
                    func.avg(Book.price).label('avg')
                ).first()

                return {
                    'min': round(stats.min, 2) if stats.min else 0,
                    'max': round(stats.max, 2) if stats.max else 0,
                    'avg': round(stats.avg, 2) if stats.avg else 0
                }
        except SQLAlchemyError as e:
            logger.error(f"Errore statistiche prezzi: {e}")
            return {'min': 0, 'max': 0, 'avg': 0}

    # ==================== Scraping Log Operations ====================

    def create_scraping_log(self) -> int:
        """
        Crea nuovo log di scraping

        Returns:
            ID del log creato (int)
        """
        try:
            with self.get_session() as session:
                log = ScrapingLog(status="running")
                session.add(log)
                session.commit()
                session.refresh(log)
                log_id = log.id
                logger.info(f"Creato log scraping con ID: {log_id}")
                return log_id
        except SQLAlchemyError as e:
            logger.error(f"Errore creazione log: {e}")
            raise

    def update_scraping_log(self, log_id: int, **kwargs):
        """
        Aggiorna log di scraping

        Args:
            log_id: ID del log da aggiornare
            **kwargs: Campi da aggiornare (completed_at, books_scraped, errors_count, status)
        """
        try:
            with self.get_session() as session:
                log = session.get(ScrapingLog, log_id)
                if log:
                    for key, value in kwargs.items():
                        setattr(log, key, value)
                    session.commit()
                    logger.info(f"Log {log_id} aggiornato: {kwargs}")
                else:
                    logger.warning(f"Log {log_id} non trovato")
        except SQLAlchemyError as e:
            logger.error(f"Errore aggiornamento log: {e}")

    def get_all_scraping_logs(self) -> List[ScrapingLog]:
        """Recupera tutti i log di scraping"""
        try:
            with self.get_session() as session:
                logs = session.query(ScrapingLog).order_by(ScrapingLog.started_at.desc()).all()
                return logs
        except SQLAlchemyError as e:
            logger.error(f"Errore recupero log: {e}")
            return []