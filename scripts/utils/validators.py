"""
Input validation utilities for Jumia Video Automation System
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from config import (
    DANGEROUS_SQL_CHARS, MIN_SEARCH_LENGTH, MAX_SEARCH_LENGTH,
    MAX_PRICE_LIMIT, MIN_PRICE_RANGE_DIFFERENCE,
    DEFAULT_SUGGESTED_MIN, DEFAULT_SUGGESTED_MAX, CATEGORY_PRICE_GUIDES
)


def validate_search_input(search_term, min_price, max_price):
    """
    Validate user input before processing
    
    Returns:
        (is_valid: bool, errors: list)
    """
    errors = []
    
    # Validate search term
    if not search_term:
        errors.append("Search term is required")
    elif len(search_term.strip()) < MIN_SEARCH_LENGTH:
        errors.append(f"Search term too short (minimum {MIN_SEARCH_LENGTH} characters)")
    elif len(search_term) > MAX_SEARCH_LENGTH:
        errors.append(f"Search term too long (maximum {MAX_SEARCH_LENGTH} characters)")
    
    # Validate prices
    if min_price is None or max_price is None:
        errors.append("Both min and max prices are required")
    elif min_price < 0:
        errors.append("Minimum price cannot be negative")
    elif max_price < 0:
        errors.append("Maximum price cannot be negative")
    elif min_price > max_price:
        errors.append(f"Min price (KSh {min_price:,}) cannot exceed max price (KSh {max_price:,})")
    elif max_price > MAX_PRICE_LIMIT:
        errors.append(f"Maximum price unrealistic (limit: KSh {MAX_PRICE_LIMIT:,})")
    elif max_price - min_price < MIN_PRICE_RANGE_DIFFERENCE:
        errors.append(f"Price range too narrow (minimum KSh {MIN_PRICE_RANGE_DIFFERENCE:,} difference)")
    
    # Sanitize search term (prevent SQL injection attempts)
    search_upper = search_term.upper()
    for char in DANGEROUS_SQL_CHARS:
        if char in search_upper:
            errors.append(f"Invalid character/keyword in search: {char}")
            break
    
    is_valid = len(errors) == 0
    
    return is_valid, errors


def suggest_price_range(search_term):
    """
    Suggest reasonable price ranges based on search term
    
    Returns:
        dict with suggested min/max prices
    """
    
    search_lower = search_term.lower()
    
    for keyword, (min_p, max_p) in CATEGORY_PRICE_GUIDES.items():
        if keyword in search_lower:
            return {
                'suggested_min': min_p,
                'suggested_max': max_p,
                'reason': f"Typical price range for {keyword}s in Kenya"
            }
    
    # Default suggestion
    return {
        'suggested_min': DEFAULT_SUGGESTED_MIN,
        'suggested_max': DEFAULT_SUGGESTED_MAX,
        'reason': "General product range"
    }


# Test the validator
if __name__ == "__main__":
    print("🧪 Testing Input Validator\n")
    
    # Test cases
    test_cases = [
        ("skirts", 500, 5000, True, "Valid input"),
        ("", 500, 5000, False, "Empty search term"),
        ("x", 500, 5000, False, "Search too short"),
        ("skirts", 5000, 500, False, "Min > Max"),
        ("skirts", -100, 5000, False, "Negative price"),
        ("skirts'; DROP TABLE--", 500, 5000, False, "SQL injection attempt"),
        ("laptops", 20000, 50000, True, "Valid laptop search")
    ]
    
    for search, min_p, max_p, should_pass, description in test_cases:
        valid, errors = validate_search_input(search, min_p, max_p)
        
        status = "✅ PASS" if valid == should_pass else "❌ FAIL"
        print(f"{status}: {description}")
        
        if errors:
            for error in errors:
                print(f"     Error: {error}")
        print()
    
    # Test price suggestions
    print("\n💡 Price Range Suggestions:\n")
    for term in ["skirts", "laptops", "phones", "unknown item"]:
        suggestion = suggest_price_range(term)
        print(f"'{term}': KSh {suggestion['suggested_min']:,} - {suggestion['suggested_max']:,}")
        print(f"   Reason: {suggestion['reason']}\n")