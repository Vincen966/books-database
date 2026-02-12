"""
Script di test per analytics.py
Testa tutti i metodi con dati reali del database
OUTPUT SALVATO IN: test_results/analytics_test_results.txt
"""

import sys
import os
from datetime import datetime

# Aggiungi path per import
sys.path.insert(0, '.')

from analytics import BooksAnalytics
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


def test_price_statistics(analytics: BooksAnalytics):
    """Test 1: Statistiche prezzi"""
    print_section("TEST 1: STATISTICHE PREZZI")

    stats = analytics.get_price_statistics()

    print(f"\n📊 Statistiche Descrittive:")
    print(f"   Totale libri: {stats.get('count', 0)}")
    print(f"   Prezzo minimo: £{stats.get('min', 0)}")
    print(f"   Prezzo massimo: £{stats.get('max', 0)}")
    print(f"   Prezzo medio: £{stats.get('mean', 0)}")
    print(f"   Prezzo mediano: £{stats.get('median', 0)}")
    print(f"   Deviazione standard: £{stats.get('stdev', 0)}")
    print(f"   Range: £{stats.get('range', 0)}")

    print(f"\n📈 Percentili:")
    print(f"   25° percentile: £{stats.get('percentile_25', 0)}")
    print(f"   75° percentile: £{stats.get('percentile_75', 0)}")
    print(f"   90° percentile: £{stats.get('percentile_90', 0)}")

    # Classificazione per fasce
    classification = analytics.classify_books_by_price()
    print(f"\n💰 Classificazione per Fasce:")
    print(f"   Budget (<£20): {classification.get('budget', 0)} libri")
    print(f"   Mid-range (£20-40): {classification.get('mid_range', 0)} libri")
    print(f"   Premium (>£40): {classification.get('premium', 0)} libri")

    # Verifica
    total_classified = sum(classification.values())
    assert total_classified == stats.get('count', 0), "Errore: classificazione non corrisponde al totale"
    print(f"\n   ✅ Test classificazione: OK ({total_classified} libri)")


def test_top_bottom_books(analytics: BooksAnalytics):
    """Test 2: Libri più costosi e più economici"""
    print_section("TEST 2: TOP & BOTTOM LIBRI PER PREZZO")

    # Top 5 più costosi
    expensive = analytics.get_most_expensive_books(5)
    print(f"\n💎 Top 5 Libri Più Costosi:")
    for i, book in enumerate(expensive, 1):
        print(f"   {i}. {book.title[:50]:<50} £{book.price:>6.2f}")

    # Top 5 più economici
    cheap = analytics.get_cheapest_books(5)
    print(f"\n💵 Top 5 Libri Più Economici:")
    for i, book in enumerate(cheap, 1):
        print(f"   {i}. {book.title[:50]:<50} £{book.price:>6.2f}")

    # Verifica
    assert len(expensive) > 0, "Errore: nessun libro costoso trovato"
    assert len(cheap) > 0, "Errore: nessun libro economico trovato"
    print(f"\n   ✅ Test top/bottom: OK")


def test_rating_analysis(analytics: BooksAnalytics):
    """Test 3: Analisi rating"""
    print_section("TEST 3: ANALISI RATING")

    # Distribuzione rating
    distribution = analytics.get_rating_distribution()
    print(f"\n⭐ Distribuzione Rating:")
    for rating in sorted(distribution.keys()):
        stars = "★" * rating + "☆" * (5 - rating)
        count = distribution[rating]
        percentage = (count / sum(distribution.values()) * 100) if sum(distribution.values()) > 0 else 0
        bar = "█" * int(percentage / 2)
        print(f"   {stars} ({rating}): {count:>4} libri ({percentage:>5.1f}%) {bar}")

    # Statistiche rating
    rating_stats = analytics.get_rating_statistics()
    print(f"\n📊 Statistiche Rating:")
    print(f"   Media: {rating_stats.get('mean', 0)}/5")
    print(f"   Mediana: {rating_stats.get('median', 0)}/5")
    print(f"   Moda (più frequente): {rating_stats.get('mode', 0)}/5")

    # Top rated
    top_rated = analytics.get_top_rated_books(min_rating=5, limit=5)
    print(f"\n🏆 Top 5 Libri con 5 Stelle:")
    for i, book in enumerate(top_rated, 1):
        print(f"   {i}. {book.title[:50]:<50} (£{book.price})")

    # Verifica
    assert 1 <= rating_stats.get('mean', 0) <= 5, "Errore: media rating fuori range"
    print(f"\n   ✅ Test rating: OK")


def test_category_analysis(analytics: BooksAnalytics):
    """Test 4: Analisi categorie"""
    print_section("TEST 4: ANALISI CATEGORIE")

    # Top 10 categorie
    top_cats = analytics.get_most_popular_categories(10)
    print(f"\n📚 Top 10 Categorie Più Popolari:")
    for i, (cat, count) in enumerate(top_cats, 1):
        print(f"   {i:>2}. {cat:<35} {count:>4} libri")

    # Bottom 5 categorie
    bottom_cats = analytics.get_least_popular_categories(5)
    print(f"\n📖 Bottom 5 Categorie Meno Popolari:")
    for i, (cat, count) in enumerate(bottom_cats, 1):
        print(f"   {i}. {cat:<35} {count:>4} libri")

    # Rating medio per categoria (prime 10)
    avg_ratings = analytics.get_average_rating_by_category()
    sorted_by_rating = sorted(avg_ratings.items(), key=lambda x: x[1], reverse=True)[:10]
    print(f"\n⭐ Top 10 Categorie per Rating Medio:")
    for i, (cat, avg_rating) in enumerate(sorted_by_rating, 1):
        stars = "★" * int(avg_rating) + "☆" * (5 - int(avg_rating))
        print(f"   {i:>2}. {cat:<35} {avg_rating:.2f}/5 {stars}")

    # Verifica
    assert len(top_cats) > 0, "Errore: nessuna categoria trovata"
    print(f"\n   ✅ Test categorie: OK")


def test_category_statistics(analytics: BooksAnalytics):
    """Test 5: Statistiche dettagliate categorie"""
    print_section("TEST 5: STATISTICHE DETTAGLIATE CATEGORIE")

    cat_stats = analytics.get_category_statistics()

    # Ordina per numero di libri
    sorted_cats = sorted(cat_stats.items(), key=lambda x: x[1]['count'], reverse=True)[:10]

    print(f"\n📊 Statistiche Top 10 Categorie:")
    print(f"\n{'Categoria':<25} {'Libri':<8} {'Prezzo Avg':<12} {'Rating Avg':<12} {'Range Prezzo'}")
    print("-" * 90)

    for cat, stats in sorted_cats:
        print(f"{cat:<25} {stats['count']:<8} "
              f"£{stats['avg_price']:<11.2f} {stats['avg_rating']:<12.1f} "
              f"£{stats['price_range'][0]:.2f} - £{stats['price_range'][1]:.2f}")

    print(f"\n   ✅ Test statistiche categorie: OK")


def test_compare_categories(analytics: BooksAnalytics):
    """Test 6: Confronto tra categorie"""
    print_section("TEST 6: CONFRONTO CATEGORIE")

    # Prendi le prime 2 categorie più popolari
    top_cats = analytics.get_most_popular_categories(2)

    if len(top_cats) >= 2:
        cat1, cat2 = top_cats[0][0], top_cats[1][0]

        comparison = analytics.compare_categories(cat1, cat2)

        print(f"\n🔄 Confronto: {cat1} vs {cat2}")
        print(f"\n{cat1}:")
        print(f"   Totale libri: {comparison[cat1]['count']}")
        print(f"   Prezzo medio: £{comparison[cat1]['avg_price']}")
        print(f"   Rating medio: {comparison[cat1]['avg_rating']}/5")
        print(f"   Range prezzi: £{comparison[cat1]['price_range'][0]} - £{comparison[cat1]['price_range'][1]}")

        print(f"\n{cat2}:")
        print(f"   Totale libri: {comparison[cat2]['count']}")
        print(f"   Prezzo medio: £{comparison[cat2]['avg_price']}")
        print(f"   Rating medio: {comparison[cat2]['avg_rating']}/5")
        print(f"   Range prezzi: £{comparison[cat2]['price_range'][0]} - £{comparison[cat2]['price_range'][1]}")

        print(f"\n📊 Differenze:")
        diffs = comparison['differences']
        print(f"   Prezzo: £{abs(diffs['price_diff']):.2f} ({'più caro' if diffs['price_diff'] > 0 else 'più economico'}: {diffs['more_expensive']})")
        print(f"   Rating: {abs(diffs['rating_diff']):.2f} ({'migliore' if diffs['rating_diff'] > 0 else 'peggiore'}: {diffs['better_rated']})")
        print(f"   Libri: {abs(diffs['count_diff'])} ({'più libri' if diffs['count_diff'] > 0 else 'meno libri'}: {diffs['more_books']})")

        print(f"\n   ✅ Test confronto: OK")
    else:
        print("\n   ⚠️  Categorie insufficienti per confronto")


def test_correlation(analytics: BooksAnalytics):
    """Test 7: Correlazione prezzo-rating"""
    print_section("TEST 7: CORRELAZIONE PREZZO-RATING")

    corr = analytics.get_price_vs_rating_correlation()

    print(f"\n📈 Analisi Correlazione:")
    print(f"   Coefficiente di Pearson: {corr.get('correlation', 0):.3f}")
    print(f"   Interpretazione: {corr.get('interpretation', 'N/A')}")
    print(f"   Campione: {corr.get('sample_size', 0)} libri")

    # Spiega il risultato
    coeff = corr.get('correlation', 0)
    if coeff > 0.3:
        explanation = "I libri più costosi tendono ad avere rating migliori"
    elif coeff < -0.3:
        explanation = "I libri più costosi tendono ad avere rating peggiori"
    else:
        explanation = "Non c'è relazione significativa tra prezzo e rating"

    print(f"\n   💡 {explanation}")
    print(f"\n   ✅ Test correlazione: OK")


def test_availability(analytics: BooksAnalytics):
    """Test 8: Analisi disponibilità"""
    print_section("TEST 8: ANALISI DISPONIBILITÀ")

    availability = analytics.get_availability_summary()

    print(f"\n📦 Riepilogo Disponibilità:")
    print(f"   Totale libri: {availability.get('total', 0)}")
    print(f"   In stock: {availability.get('in_stock', 0)} ({availability.get('in_stock_percentage', 0)}%)")
    print(f"   Out of stock: {availability.get('out_of_stock', 0)}")

    # Libri esauriti
    out_of_stock = analytics.get_out_of_stock_books()
    if out_of_stock:
        print(f"\n🚫 Primi 5 Libri Esauriti:")
        for i, book in enumerate(out_of_stock[:5], 1):
            print(f"   {i}. {book.title[:50]} - £{book.price}")
    else:
        print(f"\n   ✅ Tutti i libri sono disponibili!")

    print(f"\n   ✅ Test availability: OK")


def test_database_summary(analytics: BooksAnalytics):
    """Test 9: Summary completo database"""
    print_section("TEST 9: DATABASE SUMMARY")

    summary = analytics.get_database_summary()

    print(f"\n📊 OVERVIEW:")
    print(f"   Totale libri: {summary['overview']['total_books']}")
    print(f"   Totale categorie: {summary['overview']['total_categories']}")
    print(f"   In stock: {summary['overview']['in_stock']} ({summary['overview']['in_stock_percentage']}%)")

    print(f"\n💰 PREZZI:")
    print(f"   Media: £{summary['prices']['average']}")
    print(f"   Mediana: £{summary['prices']['median']}")
    print(f"   Range: £{summary['prices']['min']} - £{summary['prices']['max']}")
    print(f"   Valore totale catalogo: £{summary['prices']['total_value']:,.2f}")

    print(f"\n⭐ RATING:")
    print(f"   Media: {summary['ratings']['average']}/5")
    print(f"   Mediana: {summary['ratings']['median']}/5")
    print(f"   Moda: {summary['ratings']['mode']}/5")

    print(f"\n   ✅ Test summary: OK")


def test_scraping_history(analytics: BooksAnalytics):
    """Test 10: Storico scraping"""
    print_section("TEST 10: STORICO SCRAPING")

    history = analytics.get_scraping_history()

    print(f"\n📅 Ultime {min(len(history), 5)} Esecuzioni Scraping:")
    print(f"\n{'ID':<5} {'Data':<20} {'Libri':<8} {'Errori':<8} {'Durata (s)':<12} {'Status'}")
    print("-" * 75)

    for log in history[:5]:
        started = log['started_at'][:19] if log['started_at'] else 'N/A'
        duration = f"{log['duration_seconds']:.1f}" if log['duration_seconds'] else 'N/A'
        print(f"{log['id']:<5} {started:<20} {log['books_scraped']:<8} "
              f"{log['errors_count']:<8} {duration:<12} {log['status']}")

    print(f"\n   Totale esecuzioni: {len(history)}")
    print(f"\n   ✅ Test history: OK")


def test_report_generation(analytics: BooksAnalytics):
    """Test 11: Generazione report testuale"""
    print_section("TEST 11: REPORT TESTUALE")

    report = analytics.print_summary_report()
    print(report)

    print(f"   ✅ Test report: OK")


def run_all_tests():
    """Esegue tutti i test in sequenza"""

    # Crea directory per risultati se non esiste
    os.makedirs('test_results', exist_ok=True)

    # Setup output file
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = f'test_results/analytics_test_{timestamp}.txt'

    # Redirect output to file AND console
    output_tee = OutputTee(output_file)
    sys.stdout = output_tee

    print("=" * 70)
    print("  🧪 TEST SUITE analytics.py")
    print("  Data: " + datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print(f"  Output salvato in: {output_file}")
    print("=" * 70)

    try:
        # Inizializza
        print("\n⏳ Inizializzazione database manager...")
        db = DatabaseManager()

        print("⏳ Inizializzazione analytics...")
        analytics = BooksAnalytics(db)

        print("✅ Setup completato\n")

        # Esegui tutti i test
        tests = [
            test_price_statistics,
            test_top_bottom_books,
            test_rating_analysis,
            test_category_analysis,
            test_category_statistics,
            test_compare_categories,
            test_correlation,
            test_availability,
            test_database_summary,
            test_scraping_history,
            test_report_generation
        ]

        passed = 0
        failed = 0

        for test_func in tests:
            try:
                test_func(analytics)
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
