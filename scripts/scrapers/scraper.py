import requests
from bs4 import BeautifulSoup
import sqlite3
from datetime import datetime
import time

def scrape_and_save():
    """Scrape Jumia and save to database"""
    
    print("🔍 Starting Jumia scrape...\n")
    
    url = "https://www.jumia.co.ke/smartphones/"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    start_time = time.time()
    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.content, 'html.parser')
    
    product_cards = soup.find_all('article', class_='prd')
    print(f"📊 Found {len(product_cards)} products\n")
    
    # Connect to database
    conn = sqlite3.connect('data/products.db')
    cursor = conn.cursor()
    
    new_products = 0
    updated_products = 0
    price_changes = 0
    
    for i, card in enumerate(product_cards, 1):
        try:
            link_tag = card.find('a', class_='core')
            
            if link_tag:
                name = link_tag.get('data-ga4-item_name', 'Unknown')
                brand = link_tag.get('data-ga4-item_brand', 'Unknown')
                link = "https://www.jumia.co.ke" + link_tag['href']
                
                # Extract price as integer (remove "KSh " and commas)
                price_tag = card.find('div', class_='prc')
                if price_tag:
                    price_text = price_tag.text.strip().replace('KSh ', '').replace(',', '')
                    price = int(price_text)
                else:
                    price = 0
                
                # Check if product exists
                cursor.execute('SELECT current_price FROM products WHERE product_url = ?', (link,))
                existing = cursor.fetchone()
                
                if existing:
                    old_price = existing[0]
                    
                    # Update product
                    cursor.execute('''
                        UPDATE products 
                        SET current_price = ?, last_updated = ?
                        WHERE product_url = ?
                    ''', (price, datetime.now(), link))
                    
                    updated_products += 1
                    
                    # Log price change
                    if price != old_price:
                        cursor.execute('''
                            INSERT INTO price_history (product_url, price, recorded_date)
                            VALUES (?, ?, ?)
                        ''', (link, price, datetime.now()))
                        price_changes += 1
                        print(f"💰 Price change: {name[:50]}... {old_price} → {price}")
                else:
                    # Insert new product
                    cursor.execute('''
                        INSERT INTO products (product_url, name, brand, current_price, first_seen, last_updated)
                        VALUES (?, ?, ?, ?, ?, ?)
                    ''', (link, name, brand, price, datetime.now(), datetime.now()))
                    
                    # Log initial price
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
    
    # Print summary
    print("\n" + "=" * 80)
    print("📊 SCRAPE COMPLETE")
    print("=" * 80)
    print(f"✨ New products: {new_products}")
    print(f"🔄 Updated products: {updated_products}")
    print(f"💰 Price changes detected: {price_changes}")
    print(f"⏱️  Time: {time.time() - start_time:.2f} seconds")
    print("=" * 80)

if __name__ == "__main__":
    scrape_and_save()