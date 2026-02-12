"""
Spider per Books to Scrape con gestione paginazione e rate limiting
VERSIONE FINALE - Tutti i bug risolti + Fix duplicati + Fix DetachedInstanceError
"""
import time
import logging
from typing import Dict, List, Optional
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup
from datetime import datetime
from functools import wraps

from config import (
    BASE_URL, CATALOGUE_URL, RATE_LIMIT_DELAY, MAX_RETRIES, 
    TIMEOUT, HEADERS, LOG_LEVEL, LOG_FORMAT
)
from db_manager import DatabaseManager
from models import Book

# Setup logging
logging.basicConfig(level=LOG_LEVEL, format=LOG_FORMAT)
logger = logging.getLogger(__name__)


def rate_limited(delay: float):
    """
    Decorator per rate limiting delle richieste HTTP

    Args:
        delay: Secondi di attesa tra chiamate
    """
    def decorator(func):
        last_called = [0.0]

        @wraps(func)
        def wrapper(*args, **kwargs):
            elapsed = time.time() - last_called[0]
            remaining = delay - elapsed
            if remaining > 0:
                logger.debug(f"Rate limiting: attesa {remaining:.2f}s")
                time.sleep(remaining)
            result = func(*args, **kwargs)
            last_called[0] = time.time()
            return result
        return wrapper
    return decorator


class BooksToScraper:
    """
    Spider principale per scraping di Books to Scrape

    Features:
    - Gestione automatica paginazione
    - Rate limiting configurabile
    - Retry logic per resilienza
    - Estrazione completa metadati
    - Integrazione database automatica
    - Gestione duplicati su UPC e title
    """

    def __init__(self, db_manager: Optional[DatabaseManager] = None):
        self.base_url = BASE_URL
        self.catalogue_url = CATALOGUE_URL
        self.session = requests.Session()
        self.session.headers.update(HEADERS)
        self.db_manager = db_manager or DatabaseManager()
        self.stats = {
            'total_scraped': 0,
            'total_errors': 0,
            'total_duplicates': 0,
            'start_time': None,
            'end_time': None
        }
        logger.info("BooksToScraper inizializzato")

    @rate_limited(RATE_LIMIT_DELAY)
    def _make_request(self, url: str, retries: int = MAX_RETRIES) -> Optional[requests.Response]:
        """
        Esegue richiesta HTTP con retry logic

        Args:
            url: URL target
            retries: Numero massimo tentativi

        Returns:
            Response object o None se fallisce
        """
        for attempt in range(retries):
            try:
                response = self.session.get(url, timeout=TIMEOUT)
                response.raise_for_status()
                return response
            except requests.RequestException as e:
                logger.warning(f"Tentativo {attempt + 1}/{retries} fallito per {url}: {e}")
                if attempt == retries - 1:
                    logger.error(f"Tutti i tentativi falliti per {url}")
                    self.stats['total_errors'] += 1
                    return None
                time.sleep(2 ** attempt)  # Exponential backoff
        return None

    def _parse_rating(self, rating_class: str) -> int:
        """
        Converte rating testuale in numerico

        Args:
            rating_class: Classe CSS (es. "star-rating Three")

        Returns:
            Rating da 1 a 5
        """
        rating_map = {
            'One': 1, 'Two': 2, 'Three': 3, 'Four': 4, 'Five': 5
        }
        for word in rating_class.split():
            if word in rating_map:
                return rating_map[word]
        return 0

    def _parse_price(self, price_text: str) -> float:
        """
        Estrae valore numerico dal prezzo

        Args:
            price_text: Testo prezzo (es. "£51.77")

        Returns:
            Prezzo come float
        """
        try:
            # Rimuovi simbolo valuta e converti
            return float(price_text.replace('£', '').replace('Â', '').strip())
        except ValueError:
            logger.warning(f"Impossibile parsare prezzo: {price_text}")
            return 0.0

    def scrape_book_details(self, book_url: str) -> Optional[Dict]:
        """
        Scrape dettagli completi di un singolo libro

        Args:
            book_url: URL completo pagina libro

        Returns:
            Dizionario con tutti i dati del libro
        """
        response = self._make_request(book_url)

        if not response:
            return None

        soup = BeautifulSoup(response.content, 'lxml')

        try:
            # Estrai informazioni dalla pagina prodotto
            product_main = soup.find('div', class_='product_main')
            if not product_main:
                logger.error(f"Elemento product_main non trovato in {book_url}")
                return None

            title = product_main.find('h1').text.strip()
            price = self._parse_price(product_main.find('p', class_='price_color').text)

            # Rating
            rating_tag = product_main.find('p', class_='star-rating')
            if rating_tag:
                rating_class = rating_tag.get('class', [])
                rating = self._parse_rating(' '.join(rating_class))
            else:
                rating = 0

            # Availability
            availability = product_main.find('p', class_='instock availability')
            availability_text = availability.text.strip() if availability else "Unknown"

            # Descrizione
            description_tag = soup.find('div', id='product_description')
            if description_tag:
                description_p = description_tag.find_next('p')
                description = description_p.text.strip() if description_p else "No description available"
            else:
                description = "No description available"

            # Categoria (dal breadcrumb)
            breadcrumb = soup.find('ul', class_='breadcrumb')
            if breadcrumb:
                category_links = breadcrumb.find_all('a')
                if len(category_links) >= 3:
                    category = category_links[2].text.strip()
                else:
                    category = "Unknown"
            else:
                category = "Unknown"

            # UPC dalla tabella prodotto
            product_table = soup.find('table', class_='table-striped')
            if product_table:
                upc_cell = product_table.find('td')
                upc = upc_cell.text.strip() if upc_cell else "Unknown"
            else:
                upc = "Unknown"

            book_data = {
                'title': title,
                'price': price,
                'rating': rating,
                'availability': availability_text,
                'description': description,
                'category': category,
                'upc': upc,
                'url': book_url
            }

            logger.debug(f"Libro scrapato: {title}")
            return book_data

        except (AttributeError, IndexError) as e:
            logger.error(f"Errore parsing libro {book_url}: {e}")
            self.stats['total_errors'] += 1
            return None

    def scrape_page(self, page_url: str) -> List[str]:
        """
        Scrape lista libri da una pagina catalogo

        Args:
            page_url: URL pagina catalogo

        Returns:
            Lista URL COMPLETI libri trovati
        """
        response = self._make_request(page_url)
        if not response:
            return []

        soup = BeautifulSoup(response.content, 'lxml')
        books = []

        # Trova tutti gli articoli libro
        articles = soup.find_all('article', class_='product_pod')

        for article in articles:
            h3_tag = article.find('h3')
            if not h3_tag:
                continue

            a_tag = h3_tag.find('a')
            if not a_tag or 'href' not in a_tag.attrs:
                continue

            book_link = a_tag['href']

            # Usa urljoin per gestire automaticamente percorsi relativi
            full_url = urljoin(page_url, book_link)
            books.append(full_url)

        logger.info(f"Trovati {len(books)} libri in {page_url}")
        return books

    def get_total_pages(self) -> int:
        """
        Determina numero totale pagine nel catalogo

        Returns:
            Numero pagine o 1 se non determinabile
        """
        response = self._make_request(f"{self.catalogue_url}/page-1.html")
        if not response:
            return 1

        soup = BeautifulSoup(response.content, 'lxml')
        pager = soup.find('li', class_='current')

        if pager:
            # Formato: "Page 1 of 50"
            text = pager.text.strip()
            try:
                total = int(text.split()[-1])
                logger.info(f"Totale pagine rilevate: {total}")
                return total
            except (ValueError, IndexError):
                logger.warning("Impossibile determinare numero totale pagine")
                return 1

        return 1

    def scrape_all(self, max_pages: Optional[int] = None, save_to_db: bool = True) -> List[Dict]:
        """
        Scrape completo di tutto il catalogo con paginazione

        Args:
            max_pages: Limite opzionale numero pagine da scrapare
            save_to_db: Se True salva automaticamente nel database

        Returns:
            Lista di dizionari con dati libri
        """
        self.stats['start_time'] = datetime.utcnow()
        logger.info("=" * 60)
        logger.info("INIZIO SCRAPING COMPLETO")
        logger.info("=" * 60)

        # Crea log di scraping (ritorna direttamente l'ID)
        scraping_log_id = self.db_manager.create_scraping_log()

        total_pages = self.get_total_pages()
        if max_pages:
            total_pages = min(total_pages, max_pages)

        all_books_data = []

        # Itera su tutte le pagine
        for page_num in range(1, total_pages + 1):
            page_url = f"{self.catalogue_url}/page-{page_num}.html"
            logger.info(f"\n--- Scraping pagina {page_num}/{total_pages} ---")

            # Ottieni lista URL libri dalla pagina
            book_urls = self.scrape_page(page_url)

            # Scrape dettagli ogni libro
            for book_url in book_urls:
                book_data = self.scrape_book_details(book_url)

                if book_data:
                    all_books_data.append(book_data)
                    self.stats['total_scraped'] += 1

                    # Salva nel database se richiesto
                    if save_to_db:
                        # Controlla duplicati su UPC e title
                        if not self.db_manager.book_exists(
                            upc=book_data['upc'], 
                            title=book_data['title']
                        ):
                            result = self.db_manager.add_book(book_data)
                            if result:
                                logger.info(f"✅ Salvato: {book_data['title'][:50]}")
                            else:
                                # add_book ha gestito il duplicato
                                self.stats['total_duplicates'] += 1
                                logger.debug(f"⏭️  Duplicato saltato: {book_data['title'][:50]}")
                        else:
                            self.stats['total_duplicates'] += 1
                            logger.debug(f"⏭️  Già presente: {book_data['title'][:50]}")

            logger.info(f"Progresso: {self.stats['total_scraped']} scrapati, "
                       f"{self.stats['total_duplicates']} duplicati")

        # Finalizza statistiche
        self.stats['end_time'] = datetime.utcnow()
        duration = (self.stats['end_time'] - self.stats['start_time']).total_seconds()

        # Aggiorna log di scraping
        try:
            self.db_manager.update_scraping_log(
                scraping_log_id,
                completed_at=self.stats['end_time'],
                books_scraped=self.stats['total_scraped'],
                errors_count=self.stats['total_errors'],
                status='completed'
            )
        except Exception as e:
            logger.warning(f"Impossibile aggiornare log scraping: {e}")

        logger.info("=" * 60)
        logger.info("SCRAPING COMPLETATO")
        logger.info(f"Libri scrapati: {self.stats['total_scraped']}")
        logger.info(f"Libri salvati: {self.stats['total_scraped'] - self.stats['total_duplicates']}")
        logger.info(f"Duplicati: {self.stats['total_duplicates']}")
        logger.info(f"Errori: {self.stats['total_errors']}")
        logger.info(f"Durata: {duration:.2f}s")
        if duration > 0:
            logger.info(f"Velocità: {self.stats['total_scraped']/duration:.2f} libri/secondo")
        logger.info("=" * 60)

        return all_books_data


def main():
    """Entry point per esecuzione scraping"""
    # Inizializza database
    db_manager = DatabaseManager()
    db_manager.create_tables()

    # Inizializza scraper
    scraper = BooksToScraper(db_manager)

    # Esegui scraping completo
    # Per test rapido: max_pages=2
    # Per scraping completo: max_pages=None
    books = scraper.scrape_all(max_pages=None, save_to_db=True)

    # Stampa statistiche finali database
    total_in_db = db_manager.get_total_books_count()
    categories = db_manager.get_categories()

    print(f"\n📚 DATABASE STATISTICS:")
    print(f"   Totale libri in DB: {total_in_db}")
    print(f"   Categorie uniche: {len(categories)}")
    if categories:
        print(f"   Categorie: {', '.join(sorted(categories)[:10])}...")

    # Mostra alcuni esempi
    # ✅ FIX: Gli oggetti Book ora sono accessibili grazie a expire_on_commit=False
    if total_in_db > 0:
        print(f"\n📖 ESEMPI LIBRI:")
        sample_books = db_manager.get_all_books(limit=5)
        for book in sample_books:
            # Ora questo funziona senza DetachedInstanceError
            print(f"   - {book.title[:50]} | £{book.price} | Rating: {book.rating}/5")


if __name__ == "__main__":
    main()