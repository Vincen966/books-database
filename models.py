"""
SQLAlchemy ORM Models per Books Database
"""
from datetime import datetime
from typing import Optional
from sqlalchemy import String, Float, Integer, DateTime, Text, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session

class Base(DeclarativeBase):
    """Base class per tutti i models"""
    pass


class Book(Base):
    """
    Model per rappresentare un libro da Books to Scrape
    
    Attributes:
        id: Primary key auto-incrementale
        title: Titolo del libro (unique)
        price: Prezzo in GBP
        rating: Rating da 1 a 5
        availability: Stock disponibile (es. "In stock (22 available)")
        description: Descrizione completa del libro
        category: Categoria di appartenenza
        upc: Universal Product Code (unique identifier)
        url: URL pagina prodotto
        scraped_at: Timestamp dello scraping
    """
    __tablename__ = "books"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(500), unique=True, nullable=False, index=True)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    rating: Mapped[int] = mapped_column(Integer, nullable=False)  # 1-5
    availability: Mapped[Optional[str]] = mapped_column(String(100))
    description: Mapped[Optional[str]] = mapped_column(Text)
    category: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    upc: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    url: Mapped[str] = mapped_column(String(500), nullable=False)
    scraped_at: Mapped[datetime] = mapped_column(
        DateTime, 
        default=datetime.utcnow, 
        nullable=False
    )
    
    def __repr__(self) -> str:
        return f"<Book(id={self.id}, title='{self.title[:30]}...', price={self.price})>"
    
    def to_dict(self) -> dict:
        """Converti l'oggetto in dizionario per serializzazione"""
        return {
            'id': self.id,
            'title': self.title,
            'price': self.price,
            'rating': self.rating,
            'availability': self.availability,
            'description': self.description,
            'category': self.category,
            'upc': self.upc,
            'url': self.url,
            'scraped_at': self.scraped_at.isoformat()
        }


class ScrapingLog(Base):
    """
    Model per tracciare le sessioni di scraping
    """
    __tablename__ = "scraping_logs"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    books_scraped: Mapped[int] = mapped_column(Integer, default=0)
    errors_count: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[str] = mapped_column(String(50))  # running, completed, failed
    
    def __repr__(self) -> str:
        return f"<ScrapingLog(id={self.id}, status='{self.status}', books={self.books_scraped})>"
