import sqlite3

def view_products():
    """View products stored in database"""
    
    conn = sqlite3.connect('data/products.db')
    cursor = conn.cursor()
    
    # Get total count
    cursor.execute('SELECT COUNT(*) FROM products')
    total = cursor.fetchone()[0]
    
    print(f"📊 TOTAL PRODUCTS IN DATABASE: {total}\n")
    print("=" * 100)
    
    # Get first 10 products
    cursor.execute('''
        SELECT name, brand, current_price, first_seen 
        FROM products 
        ORDER BY current_price DESC
        LIMIT 10
    ''')
    
    products = cursor.fetchall()
    
    print("💰 TOP 10 MOST EXPENSIVE PRODUCTS:\n")
    for i, (name, brand, price, first_seen) in enumerate(products, 1):
        print(f"{i}. {brand} - {name[:60]}...")
        print(f"   💵 KSh {price:,}")
        print(f"   📅 First seen: {first_seen}")
        print()
    
    conn.close()

if __name__ == "__main__":
    view_products()