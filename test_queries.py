"""
Script di test per queries.py
Testa tutte le query avanzate con dati reali del database
OUTPUT SALVATO IN: test_results/queries_test_results.txt
"""

import sys
import os
from datetime import datetime

# Aggiungi path per import
sys.path.insert(0, '.')

from queries import AdvancedQueries
from db_manager import DatabaseManager
from config import LOG_LEVEL
import logging

# Setup logging
logging.basicConfig(
    level=LOG_LEVEL,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class OutputTee:
    """Classe per duplicare output su console E file"""
    def __init__(self, file_path):
        self.terminal = sys.stdout
        self.log_file = open(file_path, 'w', encoding='utf-8')

    def write(self, message):
        self.terminal.write(message)
        self.log_file.write(message)

    def flush(self):
        self.terminal.flush()
        self.log_file.flush()

    def close(self):
        self.log_file.close()


def print_section(title: str):
    """Helper per stampare sezioni formattate"""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def test_books_above_average(queries: AdvancedQueries):
    """Test 1: Libri sopra/sotto media categoria"""
    print_section("TEST 1: SUBQUERY - ABOVE/BELOW CATEGORY AVERAGE")

    # Test categoria specifica
    category = 'Fiction'
    above = queries.get_books_above_category_average(category)
    below = queries.get_books_below_category_average(category)

    print(f"\n📊 Categoria: {category}")
    print(f"   Libri sopra media: {len(above)}")
    print(f"   Libri sotto media: {len(below)}")

    if above:
        print(f"\n💎 Top 3 Più Costosi (sopra media {category}):")
        for i, book in enumerate(sorted(above, key=lambda b: b.price, reverse=True)[:3], 1):
            print(f"   {i}. {book.title[:50]:<50} £{book.price:>6.2f}")

    if below:
        print(f"\n💵 Top 3 Più Economici (sotto media {category}):")
        for i, book in enumerate(sorted(below, key=lambda b: b.price)[:3], 1):
            print(f"   {i}. {book.title[:50]:<50} £{book.price:>6.2f}")

    # Test tutte le categorie
    all_above = queries.get_books_above_category_average()
    all_below = queries.get_books_below_category_average()

    print(f"\n📈 Tutte le Categorie:")
    print(f"   Totale sopra media: {len(all_above)}")
    print(f"   Totale sotto media: {len(all_below)}")

    print(f"\n   ✅ Test above/below average: OK")


def test_outliers(queries: AdvancedQueries):
    """Test 2: Outlier detection"""
    print_section("TEST 2: OUTLIER DETECTION")

    outliers = queries.get_outlier_books(std_threshold=2.0)

    print(f"\n📊 Outliers (±2 deviazioni standard):")
    print(f"   High outliers (troppo cari): {len(outliers['high_outliers'])}")
    print(f"   Low outliers (troppo economici): {len(outliers['low_outliers'])}")

    if outliers['high_outliers']:
        print(f"\n🔺 Top 5 High Outliers:")
        for i, book in enumerate(outliers['high_outliers'][:5], 1):
            print(f"   {i}. {book.title[:45]:<45} £{book.price:>6.2f} ({book.category})")

    if outliers['low_outliers']:
        print(f"\n🔻 Top 5 Low Outliers:")
        for i, book in enumerate(outliers['low_outliers'][:5], 1):
            print(f"   {i}. {book.title[:45]:<45} £{book.price:>6.2f} ({book.category})")

    print(f"\n   ✅ Test outliers: OK")


def test_multi_criteria_classification(queries: AdvancedQueries):
    """Test 3: Classificazione multi-criterio"""
    print_section("TEST 3: CLASSIFICAZIONE MULTI-CRITERIO")

    classified = queries.classify_books_multi_criteria()

    # Conta per combined tier
    tier_counts = {}
    for book in classified:
        tier = book['combined_tier']
        tier_counts[tier] = tier_counts.get(tier, 0) + 1

    print(f"\n📊 Distribuzione Combined Tiers:")
    for tier, count in sorted(tier_counts.items(), key=lambda x: x[1], reverse=True):
        percentage = (count / len(classified) * 100) if classified else 0
        bar = "█" * int(percentage / 2)
        print(f"   {tier:<15} {count:>4} libri ({percentage:>5.1f}%) {bar}")

    # Mostra esempi per tier
    bargains = [b for b in classified if b['combined_tier'] == 'Bargain']
    if bargains:
        print(f"\n💎 Top 5 Bargain Books (economici + alta qualità):")
        for i, book in enumerate(sorted(bargains, key=lambda b: b['price'])[:5], 1):
            print(f"   {i}. {book['title'][:45]:<45} £{book['price']:>6.2f} ⭐{book['rating']}")

    overpriced = [b for b in classified if b['combined_tier'] == 'Overpriced']
    if overpriced:
        print(f"\n⚠️  Top 5 Overpriced Books (cari + bassa qualità):")
        for i, book in enumerate(sorted(overpriced, key=lambda b: b['price'], reverse=True)[:5], 1):
            print(f"   {i}. {book['title'][:45]:<45} £{book['price']:>6.2f} ⭐{book['rating']}")

    print(f"\n   ✅ Test classificazione: OK")


def test_tier_distribution(queries: AdvancedQueries):
    """Test 4: Distribuzione tier"""
    print_section("TEST 4: TIER DISTRIBUTION")

    distribution = queries.get_tier_distribution()

    print(f"\n💰 Price Tiers:")
    for tier, count in sorted(distribution['price_tiers'].items(), key=lambda x: x[1], reverse=True):
        print(f"   {tier:<12} {count:>4} libri")

    print(f"\n⭐ Rating Tiers:")
    for tier, count in sorted(distribution['rating_tiers'].items(), key=lambda x: x[1], reverse=True):
        print(f"   {tier:<12} {count:>4} libri")

    print(f"\n   ✅ Test tier distribution: OK")


def test_category_comparison_matrix(queries: AdvancedQueries):
    """Test 5: Matrice comparativa categorie"""
    print_section("TEST 5: CATEGORY COMPARISON MATRIX")

    matrix = queries.get_category_comparison_matrix()

    print(f"\n📊 Top 10 Categorie (per numero libri):")
    print(f"\n{'Categoria':<25} {'Libri':<7} {'Avg €':<8} {'Avg ⭐':<7} {'High %':<8} {'Value €'}")
    print("-" * 80)

    for cat in matrix[:10]:
        print(f"{cat['category']:<25} "
              f"{cat['total_books']:<7} "
              f"£{cat['avg_price']:<7.2f} "
              f"{cat['avg_rating']:<7.1f} "
              f"{cat['high_rated_percentage']:<7.1f}% "
              f"£{cat['total_value']:,.2f}")

    # Statistiche aggregate
    total_books = sum(c['total_books'] for c in matrix)
    total_value = sum(c['total_value'] for c in matrix)

    print(f"\n📈 Aggregate:")
    print(f"   Totale libri: {total_books}")
    print(f"   Valore totale: £{total_value:,.2f}")
    print(f"   Categorie: {len(matrix)}")

    print(f"\n   ✅ Test matrice comparativa: OK")


def test_price_rating_segments(queries: AdvancedQueries):
    """Test 6: Segmentazione prezzo x rating"""
    print_section("TEST 6: PRICE x RATING SEGMENTATION")

    segments = queries.get_price_rating_segments()

    print(f"\n📊 Matrice 3x3 Segmentazione (Prezzo x Rating):")
    print(f"\n{'Segment':<20} {'Count':<8} {'Avg Price':<12} {'Avg Rating':<12} {'%'}")
    print("-" * 70)

    # Ordina per count decrescente
    sorted_segments = sorted(segments.items(), key=lambda x: x[1]['count'], reverse=True)

    for segment_name, data in sorted_segments:
        print(f"{segment_name:<20} "
              f"{data['count']:<8} "
              f"£{data['avg_price']:<11.2f} "
              f"{data['avg_rating']:<12.1f} "
              f"{data['percentage']:.1f}%")

    # Identifica segmenti chiave
    print(f"\n🎯 Segmenti Chiave:")

    budget_high = segments.get('Budget_High', {})
    if budget_high['count'] > 0:
        print(f"   💎 Budget + High Rating: {budget_high['count']} libri "
              f"(£{budget_high['avg_price']} avg) - BEST VALUE!")

    premium_low = segments.get('Premium_Low', {})
    if premium_low['count'] > 0:
        print(f"   ⚠️  Premium + Low Rating: {premium_low['count']} libri "
              f"(£{premium_low['avg_price']} avg) - AVOID!")

    print(f"\n   ✅ Test segmentazione: OK")


def test_advanced_search(queries: AdvancedQueries):
    """Test 7: Ricerca avanzata"""
    print_section("TEST 7: ADVANCED SEARCH")

    # Test 1: Ricerca per keywords
    print(f"\n🔍 Test 1: Keywords 'love'")
    results1 = queries.search_books_advanced(
        keywords='love',
        limit=5
    )
    print(f"   Trovati: {len(results1)} libri")
    for i, book in enumerate(results1[:3], 1):
        print(f"   {i}. {book.title[:50]}")

    # Test 2: Ricerca filtrata
    print(f"\n🔍 Test 2: Rating >= 4 AND Price <= 30")
    results2 = queries.search_books_advanced(
        min_rating=4,
        max_price=30,
        sort_by='price',
        sort_order='asc',
        limit=10
    )
    print(f"   Trovati: {len(results2)} libri")
    for i, book in enumerate(results2[:5], 1):
        print(f"   {i}. {book.title[:40]:<40} £{book.price:>6.2f} ⭐{book.rating}")

    # Test 3: Ricerca per categoria
    print(f"\n🔍 Test 3: Categoria 'Fiction' + Alta valutazione")
    results3 = queries.search_books_advanced(
        category='Fiction',
        min_rating=4,
        sort_by='rating',
        sort_order='desc',
        limit=5
    )
    print(f"   Trovati: {len(results3)} libri Fiction con rating >= 4")

    print(f"\n   ✅ Test advanced search: OK")


def test_multi_keyword_search(queries: AdvancedQueries):
    """Test 8: Ricerca multi-keyword"""
    print_section("TEST 8: MULTI-KEYWORD SEARCH")

    keywords = ['love', 'life']

    # OR logic (almeno una keyword)
    print(f"\n🔍 Keywords: {keywords} (OR logic)")
    results_or = queries.search_by_multiple_keywords(keywords, match_all=False)
    print(f"   Trovati: {len(results_or)} libri (almeno 1 keyword)")

    # AND logic (tutte le keywords)
    print(f"\n🔍 Keywords: {keywords} (AND logic)")
    results_and = queries.search_by_multiple_keywords(keywords, match_all=True)
    print(f"   Trovati: {len(results_and)} libri (tutte le keywords)")

    if results_and:
        print(f"\n   Top 3 risultati AND:")
        for i, book in enumerate(results_and[:3], 1):
            print(f"   {i}. {book.title[:60]}")

    print(f"\n   ✅ Test multi-keyword: OK")


def test_top_value_books(queries: AdvancedQueries):
    """Test 9: Top value books"""
    print_section("TEST 9: TOP VALUE BOOKS (Quality/Price Ratio)")

    top_value = queries.get_top_books_by_value(15)

    print(f"\n💎 Top 15 Libri per Rapporto Qualità/Prezzo:")
    print(f"\n{'#':<4} {'Title':<45} {'Price':<8} {'Rating':<8} {'Value'}")
    print("-" * 80)

    for i, (book, score) in enumerate(top_value, 1):
        print(f"{i:<4} {book.title[:45]:<45} £{book.price:<7.2f} "
              f"⭐{book.rating:<7} {score:.3f}")

    # Analizza risultati
    if top_value:
        avg_price = sum(book.price for book, _ in top_value) / len(top_value)
        avg_rating = sum(book.rating for book, _ in top_value) / len(top_value)

        print(f"\n📊 Analisi Top Value:")
        print(f"   Prezzo medio: £{avg_price:.2f}")
        print(f"   Rating medio: {avg_rating:.2f}/5")
        print(f"   💡 Best value = Basso prezzo + Alto rating")

    print(f"\n   ✅ Test top value: OK")


def test_category_rankings(queries: AdvancedQueries):
    """Test 10: Ranking categorie"""
    print_section("TEST 10: CATEGORY RANKINGS")

    # Test diversi ranking
    metrics = ['avg_price', 'avg_rating', 'total_books', 'total_value']

    for metric in metrics:
        rankings = queries.get_category_rankings(metric)

        print(f"\n📊 Ranking per {metric}:")
        for i, (category, value) in enumerate(rankings[:5], 1):
            if metric == 'total_books':
                print(f"   {i}. {category:<30} {int(value)} libri")
            elif metric in ['avg_price', 'total_value']:
                print(f"   {i}. {category:<30} £{value:.2f}")
            else:
                print(f"   {i}. {category:<30} {value:.2f}/5")

    print(f"\n   ✅ Test rankings: OK")


def test_scraping_performance(queries: AdvancedQueries):
    """Test 11: Performance metrics scraping"""
    print_section("TEST 11: SCRAPING PERFORMANCE METRICS")

    metrics = queries.get_scraping_performance_metrics()

    if metrics:
        print(f"\n📊 Metriche Performance Scraping:")
        print(f"   Totale esecuzioni: {metrics['total_scraping_runs']}")
        print(f"   Totale libri scrapati: {metrics['total_books_scraped']}")
        print(f"   Totale errori: {metrics['total_errors']}")
        print(f"   Durata media: {metrics['avg_duration_seconds']:.2f} secondi")
        print(f"   Durata min: {metrics['min_duration_seconds']:.2f} secondi")
        print(f"   Durata max: {metrics['max_duration_seconds']:.2f} secondi")
        print(f"   Velocità media: {metrics['avg_speed_books_per_sec']:.3f} libri/sec")
        print(f"   Ultimo scraping: {metrics['last_scraping'][:19] if metrics['last_scraping'] else 'N/A'}")

        # Calcola stima tempo per 1000 libri
        if metrics['avg_speed_books_per_sec'] > 0:
            estimated_time = 1000 / metrics['avg_speed_books_per_sec']
            print(f"\n   📈 Stima per 1000 libri: {estimated_time:.0f} secondi ({estimated_time/60:.1f} minuti)")
    else:
        print(f"\n   ⚠️  Nessun log scraping disponibile")

    print(f"\n   ✅ Test performance: OK")


def test_random_books(queries: AdvancedQueries):
    """Test 12: Random books"""
    print_section("TEST 12: RANDOM BOOKS")

    random_books = queries.get_random_books(10)

    print(f"\n🎲 10 Libri Casuali (per suggestions/featured):")
    for i, book in enumerate(random_books, 1):
        print(f"   {i}. {book.title[:50]:<50} £{book.price:>6.2f} ⭐{book.rating}")

    print(f"\n   ✅ Test random: OK")


def test_count_with_filters(queries: AdvancedQueries):
    """Test 13: Count con filtri"""
    print_section("TEST 13: COUNT WITH FILTERS")

    # Test vari filtri
    tests = [
        {'category': 'Fiction', 'label': 'Fiction'},
        {'min_rating': 4, 'label': 'Rating >= 4'},
        {'max_price': 20, 'label': 'Price <= £20'},
        {'category': 'Fiction', 'min_rating': 4, 'label': 'Fiction + Rating >= 4'},
        {'min_price': 40, 'min_rating': 4, 'label': 'Premium (>£40) + High rated (>=4)'}
    ]

    print(f"\n📊 Conteggi con Filtri:")
    for test in tests:
        label = test.pop('label')
        count = queries.get_books_count_by_filters(**test)
        print(f"   {label:<40} {count:>4} libri")

    print(f"\n   ✅ Test count filters: OK")


def run_all_tests():
    """Esegue tutti i test in sequenza"""

    # Crea directory per risultati se non esiste
    os.makedirs('test_results', exist_ok=True)

    # Setup output file
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = f'test_results/queries_test_{timestamp}.txt'

    # Redirect output to file AND console
    output_tee = OutputTee(output_file)
    sys.stdout = output_tee

    print("=" * 70)
    print("  🧪 TEST SUITE queries.py")
    print("  Data: " + datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print(f"  Output salvato in: {output_file}")
    print("=" * 70)

    try:
        # Inizializza
        print("\n⏳ Inizializzazione database manager...")
        db = DatabaseManager()

        print("⏳ Inizializzazione advanced queries...")
        queries = AdvancedQueries(db)

        print("✅ Setup completato\n")

        # Esegui tutti i test
        tests = [
            test_books_above_average,
            test_outliers,
            test_multi_criteria_classification,
            test_tier_distribution,
            test_category_comparison_matrix,
            test_price_rating_segments,
            test_advanced_search,
            test_multi_keyword_search,
            test_top_value_books,
            test_category_rankings,
            test_scraping_performance,
            test_random_books,
            test_count_with_filters
        ]

        passed = 0
        failed = 0

        for test_func in tests:
            try:
                test_func(queries)
                passed += 1
            except AssertionError as e:
                print(f"\n   ❌ FALLITO: {e}")
                failed += 1
            except Exception as e:
                print(f"\n   ❌ ERRORE: {e}")
                failed += 1

        # Summary finale
        print("\n" + "=" * 70)
        print("  📊 RISULTATI TEST SUITE")
        print("=" * 70)
        print(f"\n   ✅ Test passati: {passed}/{len(tests)}")
        print(f"   ❌ Test falliti: {failed}/{len(tests)}")

        if failed == 0:
            print(f"\n   🎉 TUTTI I TEST PASSATI CON SUCCESSO!")
        else:
            print(f"\n   ⚠️  Alcuni test hanno fallito. Verifica gli errori sopra.")

        print("\n" + "=" * 70)
        print(f"\n📁 Risultati completi salvati in: {output_file}")
        print("=" * 70)

    except Exception as e:
        print(f"\n❌ ERRORE FATALE: {e}")
        import traceback
        traceback.print_exc()

    finally:
        # Ripristina stdout e chiudi file
        sys.stdout = output_tee.terminal
        output_tee.close()
        print(f"\n✅ Output salvato in: {output_file}")


if __name__ == "__main__":
    run_all_tests()
