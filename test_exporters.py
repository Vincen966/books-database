"""
Script di test per exporters.py
Testa tutti i metodi di export in vari formati
OUTPUT SALVATO IN: test_results/exporters_test_results.txt
"""

import sys
import os
import json
import csv
from datetime import datetime
from pathlib import Path

# Aggiungi path per import
sys.path.insert(0, '.')

from exporters import DataExporter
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


def get_file_info(filepath: str) -> dict:
    """Helper per ottenere info su un file"""
    if not filepath or not os.path.exists(filepath):
        return None

    path = Path(filepath)
    return {
        'name': path.name,
        'size_kb': path.stat().st_size / 1024,
        'size_bytes': path.stat().st_size,
        'exists': True
    }


def test_csv_export_all_books(exporter: DataExporter):
    """Test 1: Export tutti i libri in CSV"""
    print_section("TEST 1: CSV EXPORT - ALL BOOKS")

    filepath = exporter.export_all_books_to_csv()

    print(f"\n📄 File creato: {filepath}")

    # Verifica file
    file_info = get_file_info(filepath)
    if file_info:
        print(f"   Nome: {file_info['name']}")
        print(f"   Dimensione: {file_info['size_kb']:.2f} KB")

        # Conta righe
        with open(filepath, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            rows = list(reader)
            header = rows[0]
            data_rows = rows[1:]

        print(f"   Righe totali: {len(rows)} (1 header + {len(data_rows)} data)")
        print(f"   Colonne: {len(header)}")
        print(f"\n   📋 Header: {', '.join(header[:5])}...")

        # Mostra prime 3 righe
        print(f"\n   📚 Prime 3 righe:")
        for i, row in enumerate(data_rows[:3], 1):
            title = row[1][:40] if len(row) > 1 else 'N/A'
            price = row[2] if len(row) > 2 else 'N/A'
            print(f"   {i}. {title} - £{price}")

        assert len(data_rows) > 0, "CSV vuoto!"
        print(f"\n   ✅ Test CSV all books: OK")
    else:
        print(f"   ❌ File non creato!")
        raise AssertionError("File CSV non creato")


def test_csv_export_category(exporter: DataExporter):
    """Test 2: Export categoria specifica in CSV"""
    print_section("TEST 2: CSV EXPORT - CATEGORY")

    category = 'Fiction'
    filepath = exporter.export_category_to_csv(category)

    print(f"\n📄 File creato: {filepath}")
    print(f"   Categoria: {category}")

    file_info = get_file_info(filepath)
    if file_info:
        print(f"   Dimensione: {file_info['size_kb']:.2f} KB")

        # Conta righe
        with open(filepath, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            rows = list(reader)
            data_rows = rows[1:]

        print(f"   Libri {category}: {len(data_rows)}")

        assert len(data_rows) > 0, f"Nessun libro in {category}!"
        print(f"\n   ✅ Test CSV category: OK")
    else:
        raise AssertionError("File CSV categoria non creato")


def test_csv_export_statistics(exporter: DataExporter):
    """Test 3: Export statistiche in CSV"""
    print_section("TEST 3: CSV EXPORT - STATISTICS")

    filepath = exporter.export_statistics_to_csv()

    print(f"\n📄 File creato: {filepath}")

    file_info = get_file_info(filepath)
    if file_info:
        print(f"   Dimensione: {file_info['size_kb']:.2f} KB")

        # Leggi statistiche
        with open(filepath, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            stats = list(reader)

        print(f"   Categorie: {len(stats)}")

        # Mostra top 5
        print(f"\n   📊 Top 5 categorie per numero libri:")
        sorted_stats = sorted(stats, key=lambda x: int(x['total_books']), reverse=True)
        for i, cat in enumerate(sorted_stats[:5], 1):
            print(f"   {i}. {cat['category']:<25} {cat['total_books']:>4} libri - £{cat['avg_price']}")

        assert len(stats) > 0, "Statistiche vuote!"
        print(f"\n   ✅ Test CSV statistics: OK")
    else:
        raise AssertionError("File CSV statistiche non creato")


def test_json_export_all_books(exporter: DataExporter):
    """Test 4: Export tutti i libri in JSON"""
    print_section("TEST 4: JSON EXPORT - ALL BOOKS")

    filepath = exporter.export_all_books_to_json(pretty=True)

    print(f"\n📄 File creato: {filepath}")

    file_info = get_file_info(filepath)
    if file_info:
        print(f"   Dimensione: {file_info['size_kb']:.2f} KB")

        # Leggi JSON
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)

        print(f"   Libri totali: {len(data)}")

        # Mostra primo libro
        if data:
            first_book = data[0]
            print(f"\n   📚 Primo libro nel JSON:")
            print(f"   ID: {first_book['id']}")
            print(f"   Title: {first_book['title'][:50]}")
            print(f"   Price: £{first_book['price']}")
            print(f"   Rating: {first_book['rating']}/5")
            print(f"   Category: {first_book['category']}")

        # Verifica struttura
        assert isinstance(data, list), "JSON non è una lista!"
        assert len(data) > 0, "JSON vuoto!"
        assert 'title' in data[0], "Campo title mancante!"
        assert 'price' in data[0], "Campo price mancante!"

        print(f"\n   ✅ Test JSON all books: OK")
    else:
        raise AssertionError("File JSON non creato")


def test_json_export_category(exporter: DataExporter):
    """Test 5: Export categoria in JSON"""
    print_section("TEST 5: JSON EXPORT - CATEGORY")

    category = 'Fiction'
    filepath = exporter.export_category_to_json(category)

    print(f"\n📄 File creato: {filepath}")
    print(f"   Categoria: {category}")

    file_info = get_file_info(filepath)
    if file_info:
        print(f"   Dimensione: {file_info['size_kb']:.2f} KB")

        # Leggi JSON
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)

        print(f"   Struttura JSON:")
        print(f"     category: {data['category']}")
        print(f"     total_books: {data['total_books']}")
        print(f"     books: {len(data['books'])} items")

        assert data['category'] == category, "Categoria errata!"
        assert len(data['books']) > 0, "Nessun libro!"

        print(f"\n   ✅ Test JSON category: OK")
    else:
        raise AssertionError("File JSON categoria non creato")


def test_json_export_statistics(exporter: DataExporter):
    """Test 6: Export statistiche in JSON"""
    print_section("TEST 6: JSON EXPORT - STATISTICS")

    filepath = exporter.export_statistics_to_json(pretty=True)

    print(f"\n📄 File creato: {filepath}")

    file_info = get_file_info(filepath)
    if file_info:
        print(f"   Dimensione: {file_info['size_kb']:.2f} KB")

        # Leggi JSON
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)

        print(f"\n   📊 Sezioni statistiche:")
        for key in data.keys():
            if key != 'generated_at':
                print(f"     • {key}")

        # Verifica struttura
        assert 'summary' in data, "Sezione summary mancante!"
        assert 'price_statistics' in data, "Sezione price_statistics mancante!"
        assert 'rating_distribution' in data, "Sezione rating_distribution mancante!"

        # Mostra alcuni dati
        print(f"\n   💰 Price Statistics:")
        price_stats = data['price_statistics']
        print(f"     Average: £{price_stats['mean']}")
        print(f"     Min: £{price_stats['min']}")
        print(f"     Max: £{price_stats['max']}")

        print(f"\n   ⭐ Rating Distribution:")
        rating_dist = data['rating_distribution']
        for rating, count in sorted(rating_dist.items()):
            print(f"     {rating}★: {count} libri")

        print(f"\n   ✅ Test JSON statistics: OK")
    else:
        raise AssertionError("File JSON statistiche non creato")


def test_markdown_report(exporter: DataExporter):
    """Test 7: Genera report Markdown"""
    print_section("TEST 7: MARKDOWN REPORT")

    filepath = exporter.generate_markdown_report()

    print(f"\n📄 File creato: {filepath}")

    file_info = get_file_info(filepath)
    if file_info:
        print(f"   Dimensione: {file_info['size_kb']:.2f} KB")

        # Leggi Markdown
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        lines = content.split('\n')
        print(f"   Righe totali: {len(lines)}")

        # Conta sezioni (##)
        sections = [line for line in lines if line.startswith('##')]
        print(f"   Sezioni (##): {len(sections)}")

        # Conta tabelle (|)
        table_lines = [line for line in lines if '|' in line]
        print(f"   Righe tabelle: {len(table_lines)}")

        # Mostra prime 10 righe
        print(f"\n   📝 Prime 10 righe:")
        for i, line in enumerate(lines[:10], 1):
            print(f"   {i}. {line[:70]}")

        # Verifica contenuto
        assert '# 📚 Books Database Report' in content, "Titolo mancante!"
        assert '## 📊 Overview' in content, "Sezione Overview mancante!"
        assert '## 💰 Price Statistics' in content, "Sezione Price mancante!"
        assert '## ⭐ Rating Statistics' in content, "Sezione Rating mancante!"

        print(f"\n   ✅ Test Markdown report: OK")
    else:
        raise AssertionError("File Markdown non creato")


def test_markdown_category(exporter: DataExporter):
    """Test 8: Genera report Markdown categoria"""
    print_section("TEST 8: MARKDOWN CATEGORY REPORT")

    category = 'Fiction'
    filepath = exporter.generate_category_markdown(category)

    print(f"\n📄 File creato: {filepath}")
    print(f"   Categoria: {category}")

    file_info = get_file_info(filepath)
    if file_info:
        print(f"   Dimensione: {file_info['size_kb']:.2f} KB")

        # Leggi Markdown
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        lines = content.split('\n')
        print(f"   Righe totali: {len(lines)}")

        # Conta libri nella tabella
        book_rows = [line for line in lines if line.startswith('|') and '£' in line]
        print(f"   Libri nella tabella: {len(book_rows)}")

        # Verifica contenuto
        assert f'# 📚 {category}' in content, "Titolo categoria mancante!"
        assert '## 📊 Overview' in content, "Overview mancante!"

        print(f"\n   ✅ Test Markdown category: OK")
    else:
        raise AssertionError("File Markdown categoria non creato")


def test_export_all_formats(exporter: DataExporter):
    """Test 9: Export multiplo (tutti i formati)"""
    print_section("TEST 9: EXPORT ALL FORMATS")

    base_name = "test_multi"
    results = exporter.export_all_formats(base_name)

    print(f"\n📦 Export multiplo con base_name: {base_name}")
    print(f"   File generati: {len(results)}")

    print(f"\n   📁 File creati:")
    total_size = 0
    for format_type, filepath in results.items():
        file_info = get_file_info(filepath)
        if file_info:
            print(f"     • {format_type:<20} {file_info['name']:<40} {file_info['size_kb']:>8.2f} KB")
            total_size += file_info['size_kb']
        else:
            print(f"     ❌ {format_type}: FILE NON CREATO!")

    print(f"\n   📊 Dimensione totale: {total_size:.2f} KB")

    # Verifica che tutti i file siano stati creati
    assert len(results) == 5, f"Attesi 5 file, creati {len(results)}!"
    for format_type, filepath in results.items():
        assert filepath, f"Path vuoto per {format_type}!"
        assert os.path.exists(filepath), f"File {format_type} non esiste!"

    print(f"\n   ✅ Test export all formats: OK")


def test_export_summary(exporter: DataExporter):
    """Test 10: Riepilogo file esportati"""
    print_section("TEST 10: EXPORT SUMMARY")

    summary = exporter.get_export_summary()

    print(f"\n📊 Riepilogo directory exports/")
    print(f"   Directory: {summary.get('export_directory', 'N/A')}")
    print(f"   File totali: {summary.get('total_files', 0)}")

    files = summary.get('files', [])

    if files:
        print(f"\n   📁 Ultimi 10 file (ordinati per data):")
        print(f"\n   {'Nome':<45} {'Dim (KB)':<10} {'Modificato'}")
        print("   " + "-" * 80)

        for file in files[:10]:
            name = file['name'][:43]
            size = file['size_kb']
            modified = file['modified'][:19]
            print(f"   {name:<45} {size:<10.2f} {modified}")

        # Statistiche per tipo
        csv_files = [f for f in files if f['name'].endswith('.csv')]
        json_files = [f for f in files if f['name'].endswith('.json')]
        md_files = [f for f in files if f['name'].endswith('.md')]

        print(f"\n   📈 Statistiche per tipo:")
        print(f"     CSV files: {len(csv_files)}")
        print(f"     JSON files: {len(json_files)}")
        print(f"     Markdown files: {len(md_files)}")

        # Dimensione totale
        total_size = sum(f['size_kb'] for f in files)
        print(f"\n   💾 Dimensione totale exports: {total_size:.2f} KB ({total_size/1024:.2f} MB)")

    assert summary.get('total_files', 0) > 0, "Nessun file nella directory exports!"

    print(f"\n   ✅ Test export summary: OK")


def test_file_verification(exporter: DataExporter):
    """Test 11: Verifica integrità file"""
    print_section("TEST 11: FILE VERIFICATION")

    print(f"\n🔍 Verifica integrità file esportati...")

    # Test CSV
    csv_path = exporter.export_all_books_to_csv("test_verify.csv")
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        csv_data = list(reader)

    print(f"   ✅ CSV readable: {len(csv_data)} righe")

    # Test JSON
    json_path = exporter.export_all_books_to_json("test_verify.json")
    with open(json_path, 'r', encoding='utf-8') as f:
        json_data = json.load(f)

    print(f"   ✅ JSON parseable: {len(json_data)} items")

    # Test Markdown
    md_path = exporter.generate_markdown_report("test_verify.md")
    with open(md_path, 'r', encoding='utf-8') as f:
        md_content = f.read()

    print(f"   ✅ Markdown readable: {len(md_content)} caratteri")

    # Verifica consistenza dati
    assert len(csv_data) == len(json_data), "CSV e JSON hanno numero diverso di record!"
    print(f"   ✅ Consistenza CSV-JSON: OK")

    print(f"\n   ✅ Test file verification: OK")


def run_all_tests():
    """Esegue tutti i test in sequenza"""

    # Crea directory per risultati se non esiste
    os.makedirs('test_results', exist_ok=True)

    # Setup output file
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = f'test_results/exporters_test_{timestamp}.txt'

    # Redirect output to file AND console
    output_tee = OutputTee(output_file)
    sys.stdout = output_tee

    print("=" * 70)
    print("  🧪 TEST SUITE exporters.py")
    print("  Data: " + datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print(f"  Output salvato in: {output_file}")
    print("=" * 70)

    try:
        # Inizializza
        print("\n⏳ Inizializzazione database manager...")
        db = DatabaseManager()

        print("⏳ Inizializzazione exporter...")
        exporter = DataExporter(db)

        print("✅ Setup completato\n")

        # Esegui tutti i test
        tests = [
            test_csv_export_all_books,
            test_csv_export_category,
            test_csv_export_statistics,
            test_json_export_all_books,
            test_json_export_category,
            test_json_export_statistics,
            test_markdown_report,
            test_markdown_category,
            test_export_all_formats,
            test_export_summary,
            test_file_verification
        ]

        passed = 0
        failed = 0

        for test_func in tests:
            try:
                test_func(exporter)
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

        # Mostra riepilogo file exports
        summary = exporter.get_export_summary()
        print(f"\n📦 File nella directory exports/: {summary.get('total_files', 0)}")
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
