import requests
from bs4 import BeautifulSoup
import sqlite3
from datetime import datetime
import time
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from config import (
    REQUEST_TIMEOUT, MAX_RETRIES, RETRY_DELAY, USER_AGENT,
    DATABASE_PATH, DB_TIMEOUT, MIN_PRODUCTS_FOR_VIDEO, DANGEROUS_SQL_CHARS
)
from utils.logger import get_logger

logger = get_logger(__name__)


def get_db_connection():
    """Get database connection with proper settings"""
    conn = sqlite3.connect(DATABASE_PATH, timeout=DB_TIMEOUT)
    conn.row_factory = sqlite3.Row
    return conn


def scrape_jumia_search(search_term, min_price, max_price):
    """
    Scrape Jumia based on user search term
    
    Args:
        search_term: What to search for (e.g., "skirts", "laptops")
        min_price: Minimum price filter
        max_price: Maximum price filter
    
    Returns:
        dict with scraping results or None if failed
    """
    
    logger.info(f"Searching Jumia for: '{search_term}'")
    logger.info(f"Price range: KSh {min_price:,} - KSh {max_price:,}")
    
    # Validate search term for SQL injection
    search_upper = search_term.upper()
    for char in DANGEROUS_SQL_CHARS:
        if char in search_upper:
            logger.error(f"Invalid character/keyword in search: {char}")
            return None
    
    # Build Jumia search URL
    base_url = "https://www.jumia.co.ke/catalog/"
    params = f"?q={search_term.replace(' ', '+')}"
    
    # Add price filters
    if min_price and max_price:
        params += f"&price={min_price}-{max_price}"
    
    url = base_url + params
    logger.info(f"URL: {url}")
    
    headers = {'User-Agent': USER_AGENT}
    
    start_time = time.time()
    
    # Retry logic for web requests
    for attempt in range(MAX_RETRIES):
        try:
            response = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT)
            response.raise_for_status()
            break
        except requests.exceptions.RequestException as e:
            logger.warning(f"Request attempt {attempt + 1}/{MAX_RETRIES} failed: {e}")
            if attempt < MAX_RETRIES - 1:
                time.sleep(RETRY_DELAY * (attempt + 1))
            else:
                logger.error(f"All {MAX_RETRIES} request attempts failed")
                return None
    
    soup = BeautifulSoup(response.content, 'html.parser')
    
    # Find products
    product_cards = soup.find_all('article', class_='prd')
    
    logger.info(f"Found {len(product_cards)} products on page")
    
    if len(product_cards) == 0:
        logger.warning("No products found. Try different search terms or price range.")
        return None
    
    # Connect to database using context manager
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        new_products = 0
        updated_products = 0
        price_changes = 0
        valid_products = 0
        
        for i, card in enumerate(product_cards, 1):
            try:
                link_tag = card.find('a', class_='core')
                
                if link_tag:
                    name = link_tag.get('data-ga4-item_name', 'Unknown')
                    brand = link_tag.get('data-ga4-item_brand', 'Unknown')
                    link = "https://www.jumia.co.ke" + link_tag['href']
                    
                    # Extract price
                    price_tag = card.find('div', class_='prc')
                    if price_tag:
                        price_text = price_tag.text.strip().replace('KSh ', '').replace(',', '')
                        try:
                            price = int(price_text)
                        except ValueError:
                            logger.warning(f"Could not parse price: {price_text}")
                            price = 0
                    else:
                        price = 0
                    
                    # Skip if price out of range
                    if price < min_price or price > max_price:
                        continue
                    
                    valid_products += 1
                    
                    # Check if product exists - using parameterized query (safe from SQL injection)
                    cursor.execute('SELECT current_price FROM products WHERE product_url = ?', (link,))
                    existing = cursor.fetchone()
                    
                    if existing:
                        old_price = existing[0]
                        cursor.execute('''
                            UPDATE products 
                            SET current_price = ?, last_updated = ?, user_search_term = ?
                            WHERE product_url = ?
                        ''', (price, datetime.now(), search_term, link))
                        updated_products += 1
                        
                        if price != old_price:
                            cursor.execute('''
                                INSERT INTO price_history (product_url, price, recorded_date)
                                VALUES (?, ?, ?)
                            ''', (link, price, datetime.now()))
                            price_changes += 1
                            logger.info(f"Price change: {name[:40]}... {old_price} → {price}")
                    else:
                        cursor.execute('''
                            INSERT INTO products 
                            (product_url, name, brand, current_price, user_search_term, first_seen, last_updated)
                            VALUES (?, ?, ?, ?, ?, ?, ?)
                        ''', (link, name, brand, price, search_term, datetime.now(), datetime.now()))
                        
                        cursor.execute('''
                            INSERT INTO price_history (product_url, price, recorded_date)
                            VALUES (?, ?, ?)
                        ''', (link, price, datetime.now()))
                        
                        new_products += 1
                    
                    if i % 20 == 0:
                        logger.info(f"Processed {i}/{len(product_cards)}...")
                        
            except Exception as e:
                logger.error(f"Error processing product #{i}: {e}")
        
        conn.commit()
        
        # Check if we have enough valid products
        if valid_products < MIN_PRODUCTS_FOR_VIDEO:
            logger.warning(f"Only {valid_products} products in price range (need {MIN_PRODUCTS_FOR_VIDEO}+)")
            
            # Get actual price range
            all_prices = []
            for card in product_cards:
                price_tag = card.find('div', class_='prc')
                if price_tag:
                    try:
                        price_text = price_tag.text.strip().replace('KSh ', '').replace(',', '')
                        all_prices.append(int(price_text))
                    except (ValueError, AttributeError):
                        pass
            
            if all_prices:
                actual_min = min(all_prices)
                actual_max = max(all_prices)
                logger.info(f"Actual price range for '{search_term}': KSh {actual_min:,} - {actual_max:,}")
            
            return None
        
        elapsed = time.time() - start_time
        
        # Summary
        logger.info("=" * 80)
        logger.info("SCRAPE COMPLETE")
        logger.info("=" * 80)
        logger.info(f"New products: {new_products}")
        logger.info(f"Updated products: {updated_products}")
        logger.info(f"Price changes: {price_changes}")
        logger.info(f"Valid in price range: {valid_products}")
        logger.info(f"Time: {elapsed:.2f} seconds")
        logger.info("=" * 80)
        
        return {
            'new': new_products,
            'updated': updated_products,
            'price_changes': price_changes,
            'total_found': valid_products
        }
        
    except sqlite3.Error as e:
        logger.error(f"Database error: {e}")
        return None
    finally:
        if conn:
            conn.close()


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        search = sys.argv[1]
        min_p = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
        max_p = int(sys.argv[3]) if len(sys.argv) > 3 else 50000
        
        scrape_jumia_search(search, min_p, max_p)
    else:
        print("Usage: py dynamic_scraper.py <search_term> [min_price] [max_price]")
        print("\nExamples:")
        print("  py dynamic_scraper.py skirts 500 5000")
        print("  py dynamic_scraper.py laptops 30000 50000")