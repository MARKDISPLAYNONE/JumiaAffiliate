import requests
from bs4 import BeautifulSoup
import sqlite3
from datetime import datetime
import time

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
    
    print(f"🔍 Searching Jumia for: '{search_term}'")
    print(f"💰 Price range: KSh {min_price:,} - KSh {max_price:,}\n")
    
    # Build Jumia search URL
    base_url = "https://www.jumia.co.ke/catalog/"
    params = f"?q={search_term.replace(' ', '+')}"
    
    # Add price filters
    if min_price and max_price:
        params += f"&price={min_price}-{max_price}"
    
    url = base_url + params
    print(f"📡 URL: {url}\n")
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    start_time = time.time()
    
    try:
        response = requests.get(url, headers=headers, timeout=15)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Find products
        product_cards = soup.find_all('article', class_='prd')
        
        print(f"📊 Found {len(product_cards)} products on page\n")
        
        if len(product_cards) == 0:
            print("⚠️  No products found. Try different search terms or price range.")
            return None
        
        # Connect to database
        conn = sqlite3.connect('data/products.db')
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
                        except:
                            price = 0
                    else:
                        price = 0
                    
                    # Skip if price out of range
                    if price < min_price or price > max_price:
                        continue
                    
                    valid_products += 1
                    
                    # Check if product exists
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
                            print(f"💰 Price change: {name[:40]}... {old_price} → {price}")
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
                        print(f"✅ Processed {i}/{len(product_cards)}...")
                        
            except Exception as e:
                print(f"❌ Error on product #{i}: {e}")
        
        conn.commit()
        conn.close()
        
        elapsed = time.time() - start_time
        
        # Check if we have enough valid products
        if valid_products < 3:
            print(f"\n⚠️  Only {valid_products} products in price range (need 3+)")
            
            # Get actual price range
            all_prices = []
            for card in product_cards:
                price_tag = card.find('div', class_='prc')
                if price_tag:
                    try:
                        price_text = price_tag.text.strip().replace('KSh ', '').replace(',', '')
                        all_prices.append(int(price_text))
                    except:
                        pass
            
            if all_prices:
                actual_min = min(all_prices)
                actual_max = max(all_prices)
                print(f"💡 Actual price range for '{search_term}': KSh {actual_min:,} - {actual_max:,}")
            
            return None
        
        # Summary
        print(f"\n{'=' * 80}")
        print("📊 SCRAPE COMPLETE")
        print(f"{'=' * 80}")
        print(f"✨ New products: {new_products}")
        print(f"🔄 Updated products: {updated_products}")
        print(f"💰 Price changes: {price_changes}")
        print(f"📦 Valid in price range: {valid_products}")
        print(f"⏱️  Time: {elapsed:.2f} seconds")
        print(f"{'=' * 80}")
        
        return {
            'new': new_products,
            'updated': updated_products,
            'price_changes': price_changes,
            'total_found': valid_products
        }
        
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        return None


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