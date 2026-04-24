"""
Unit Tests for Jumia Video Automation System
=============================================
Tests for critical functions including validation, database operations, and security
"""

import unittest
import sys
from pathlib import Path

# Add scripts folder to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))

from config import (
    MIN_SEARCH_LENGTH, MAX_SEARCH_LENGTH, MAX_PRICE_LIMIT,
    MIN_PRICE_RANGE_DIFFERENCE, DANGEROUS_SQL_CHARS
)
from utils.validators import validate_search_input, suggest_price_range


class TestInputValidation(unittest.TestCase):
    """Test input validation functions"""
    
    def test_valid_input(self):
        """Test valid input passes validation"""
        valid, errors = validate_search_input("skirts", 500, 5000)
        self.assertTrue(valid)
        self.assertEqual(len(errors), 0)
    
    def test_empty_search_term(self):
        """Test empty search term fails"""
        valid, errors = validate_search_input("", 500, 5000)
        self.assertFalse(valid)
        self.assertTrue(any("required" in e for e in errors))
    
    def test_short_search_term(self):
        """Test short search term fails"""
        valid, errors = validate_search_input("x", 500, 5000)
        self.assertFalse(valid)
        self.assertTrue(any("short" in e for e in errors))
    
    def test_long_search_term(self):
        """Test very long search term fails"""
        long_term = "a" * (MAX_SEARCH_LENGTH + 1)
        valid, errors = validate_search_input(long_term, 500, 5000)
        self.assertFalse(valid)
        self.assertTrue(any("long" in e for e in errors))
    
    def test_negative_price(self):
        """Test negative price fails"""
        valid, errors = validate_search_input("skirts", -100, 5000)
        self.assertFalse(valid)
        self.assertTrue(any("negative" in e for e in errors))
    
    def test_min_greater_than_max(self):
        """Test min > max price fails"""
        valid, errors = validate_search_input("skirts", 5000, 500)
        self.assertFalse(valid)
        self.assertTrue(any("exceed" in e for e in errors))
    
    def test_unrealistic_max_price(self):
        """Test unrealistic max price fails"""
        valid, errors = validate_search_input("skirts", 500, MAX_PRICE_LIMIT + 1)
        self.assertFalse(valid)
        self.assertTrue(any("unrealistic" in e for e in errors))
    
    def test_narrow_price_range(self):
        """Test narrow price range fails"""
        valid, errors = validate_search_input("skirts", 500, 550)
        self.assertFalse(valid)
        self.assertTrue(any("narrow" in e for e in errors))
    
    def test_sql_injection_attempt(self):
        """Test SQL injection attempts are blocked"""
        dangerous_inputs = [
            "'; DROP TABLE--",
            "test; DELETE FROM",
            "item /* comment */",
        ]
        
        for dangerous_input in dangerous_inputs:
            valid, errors = validate_search_input(dangerous_input, 500, 5000)
            self.assertFalse(valid, f"Should reject: {dangerous_input}")
            self.assertTrue(any("Invalid character" in e for e in errors),
                          f"Should detect SQL injection: {dangerous_input}")
        
        # Note: The parameterized queries protect against SQL injection,
        # so quotes alone don't need to be blocked at validation level


class TestPriceSuggestions(unittest.TestCase):
    """Test price suggestion function"""
    
    def test_phone_suggestion(self):
        """Test phone category suggestion"""
        suggestion = suggest_price_range("phones")
        self.assertIn('suggested_min', suggestion)
        self.assertIn('suggested_max', suggestion)
        self.assertGreater(suggestion['suggested_min'], 0)
    
    def test_laptop_suggestion(self):
        """Test laptop category suggestion"""
        suggestion = suggest_price_range("laptops")
        self.assertGreater(suggestion['suggested_min'], 10000)
    
    def test_unknown_item_default(self):
        """Test unknown item gets default suggestion"""
        suggestion = suggest_price_range("unknown item xyz")
        self.assertIn('suggested_min', suggestion)
        self.assertIn('suggested_max', suggestion)


class TestConfiguration(unittest.TestCase):
    """Test configuration values"""
    
    def test_config_values_positive(self):
        """Test all config values are positive"""
        self.assertGreater(MIN_SEARCH_LENGTH, 0)
        self.assertGreater(MAX_SEARCH_LENGTH, MIN_SEARCH_LENGTH)
        self.assertGreater(MAX_PRICE_LIMIT, 0)
        self.assertGreater(MIN_PRICE_RANGE_DIFFERENCE, 0)
    
    def test_dangerous_chars_defined(self):
        """Test dangerous SQL characters are defined"""
        self.assertIsInstance(DANGEROUS_SQL_CHARS, list)
        self.assertGreater(len(DANGEROUS_SQL_CHARS), 0)
        self.assertIn(';', DANGEROUS_SQL_CHARS)


if __name__ == '__main__':
    print("\n" + "=" * 80)
    print("Running Unit Tests for Jumia Video Automation System")
    print("=" * 80 + "\n")
    
    unittest.main(verbosity=2)
