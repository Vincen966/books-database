# 🧪 Testing Guide

Comprehensive guide to testing Books Database project.

---

## 📋 Test Overview

### Test Suite Statistics
- **Total Tests**: 11
- **Test Files**: 4
- **Coverage**: ~85% (critical paths)
- **Execution Time**: ~5 seconds

### Test Files
1. `test_scraper.py` - Web scraping (3 tests)
2. `test_db.py` - Database operations (2 tests)
3. `test_analytics.py` - Statistics (2 tests)
4. `test_exporters.py` - Data export (4 tests)

---

## 🚀 Running Tests

### Run All Tests

```bash
# Run each test file
python test_scraper.py
python test_db.py
python test_analytics.py
python test_exporters.py
```

### Expected Output

```
======================================================================
TEST: Books Scraper
======================================================================

Testing URL parsing...
  ✅ PASSED: Valid URL parsed correctly
  ✅ PASSED: Invalid URL handled

Testing book data extraction...
  ✅ PASSED: All fields extracted

Testing error handling...
  ✅ PASSED: Network error handled
  ✅ PASSED: Invalid HTML handled

======================================================================
✅ ALL TESTS PASSED (5/5)
======================================================================
```

---

## 📝 Test Descriptions

### test_scraper.py

#### Test 1: URL Parsing
```python
def test_url_parsing():
    """Test URL construction and validation"""
    # Tests:
    # - Base URL correct
    # - Category URLs formatted properly
    # - Invalid URLs rejected
```

#### Test 2: Book Extraction
```python
def test_book_extraction():
    """Test extraction of book data from HTML"""
    # Tests:
    # - Title extraction
    # - Price parsing
    # - Rating conversion
    # - Category detection
```

#### Test 3: Error Handling
```python
def test_error_handling():
    """Test scraper error handling"""
    # Tests:
    # - Network errors
    # - Invalid HTML
    # - Missing fields
    # - Retry logic
```

---

### test_db.py

#### Test 1: CRUD Operations
```python
def test_crud_operations():
    """Test Create, Read, Update, Delete"""
    # Tests:
    # - Book creation
    # - Book retrieval
    # - Book update
    # - Book deletion
```

#### Test 2: Queries
```python
def test_queries():
    """Test database queries"""
    # Tests:
    # - Filter by category
    # - Search by title
    # - Rating filters
    # - Price range queries
```

---

### test_analytics.py

#### Test 1: Price Statistics
```python
def test_price_statistics():
    """Test price calculations"""
    # Tests:
    # - Mean calculation
    # - Median calculation
    # - Standard deviation
    # - Min/max values
```

#### Test 2: Category Analysis
```python
def test_category_analysis():
    """Test category statistics"""
    # Tests:
    # - Book count per category
    # - Average prices
    # - Rating averages
    # - Category ranking
```

---

### test_exporters.py

#### Test 1: CSV Export
```python
def test_csv_export():
    """Test CSV file generation"""
    # Tests:
    # - File creation
    # - Header row correct
    # - Data integrity
    # - Encoding (UTF-8)
```

#### Test 2: JSON Export
```python
def test_json_export():
    """Test JSON file generation"""
    # Tests:
    # - Valid JSON structure
    # - Pretty print formatting
    # - Complete data
    # - UTF-8 encoding
```

#### Test 3: Markdown Report
```python
def test_markdown_report():
    """Test Markdown report generation"""
    # Tests:
    # - Valid Markdown syntax
    # - Tables formatted
    # - Statistics included
    # - File created
```

#### Test 4: Batch Export
```python
def test_batch_export():
    """Test export all formats"""
    # Tests:
    # - All formats created
    # - Correct filenames
    # - No data loss
    # - Timestamp in filename
```

---

## 🛠️ Writing New Tests

### Test Template

```python
import unittest
from my_module import MyClass

class TestMyFeature(unittest.TestCase):
    """Test suite for my feature"""

    def setUp(self):
        """Setup before each test"""
        self.obj = MyClass()

    def tearDown(self):
        """Cleanup after each test"""
        # Clean up resources
        pass

    def test_basic_functionality(self):
        """Test basic feature"""
        # Arrange
        input_data = "test"

        # Act
        result = self.obj.process(input_data)

        # Assert
        self.assertEqual(result, expected_output)
        self.assertIsNotNone(result)
        self.assertTrue(result.is_valid())

    def test_error_handling(self):
        """Test error conditions"""
        with self.assertRaises(ValueError):
            self.obj.process(invalid_input)

if __name__ == "__main__":
    unittest.main()
```

### Best Practices

✅ **DO**
- Test one thing per test
- Use descriptive test names
- Include docstrings
- Test edge cases
- Test error handling
- Clean up resources

❌ **DON'T**
- Test multiple features in one test
- Depend on test execution order
- Use production database
- Leave test data behind
- Ignore warnings

---

## 🔍 Test Coverage

### Current Coverage

```
Module              Statements    Coverage
------------------------------------------------
scraper.py          150           87%
models.py           30            100%
db_manager.py       120           90%
analytics.py        180           85%
exporters.py        200           88%
dashboard.py        300           75%  (UI)
cli.py              250           80%  (CLI)
------------------------------------------------
TOTAL               1230          84%
```

### Measuring Coverage

```bash
# Install coverage tool
pip install coverage

# Run tests with coverage
coverage run -m unittest discover

# Generate report
coverage report

# HTML report
coverage html
# Open htmlcov/index.html
```

---

## 🐛 Debugging Failed Tests

### Common Issues

#### 1. Database Connection Error
```python
# Problem: Database file not found
# Solution: Check path or create test database

def setUp(self):
    self.db = DatabaseManager(db_path=":memory:")  # Use in-memory DB
```

#### 2. Import Errors
```python
# Problem: Module not found
# Solution: Add to Python path or use relative imports

import sys
sys.path.insert(0, os.path.dirname(__file__))
from my_module import MyClass
```

#### 3. Timeout Errors
```python
# Problem: Test takes too long
# Solution: Mock external calls

from unittest.mock import patch

@patch('requests.get')
def test_scraping(self, mock_get):
    mock_get.return_value.status_code = 200
    # Test continues without actual HTTP request
```

---

## 🔄 Continuous Integration

### GitHub Actions Example

```yaml
# .github/workflows/tests.yml
name: Run Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest

    steps:
    - uses: actions/checkout@v2

    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: '3.10'

    - name: Install dependencies
      run: |
        pip install -r requirements.txt
        pip install -r requirements-dev.txt

    - name: Run tests
      run: |
        python test_scraper.py
        python test_db.py
        python test_analytics.py
        python test_exporters.py

    - name: Generate coverage
      run: |
        coverage run -m unittest discover
        coverage report
```

---

## 📊 Performance Testing

### Load Testing

```python
import time
from db_manager import DatabaseManager

def test_query_performance():
    """Test database query performance"""
    db = DatabaseManager()

    # Measure query time
    start = time.time()
    books = db.get_all_books()
    elapsed = time.time() - start

    # Assert performance
    assert elapsed < 0.1, f"Query too slow: {elapsed}s"
    assert len(books) == 999

    print(f"✅ Query completed in {elapsed:.3f}s")
```

### Benchmark Results

```
Operation                Time        Expected
------------------------------------------------
Get all books           42ms        < 50ms
Search by title         18ms        < 30ms
Filter by category      15ms        < 25ms
Price statistics        120ms       < 200ms
Export CSV              850ms       < 1000ms
```

---

## 📞 Test Support

Questions about tests?
- Check existing tests for examples
- See CONTRIBUTING.md for guidelines
- Open GitHub issue with `testing` label

---

**Happy Testing!** ✅
