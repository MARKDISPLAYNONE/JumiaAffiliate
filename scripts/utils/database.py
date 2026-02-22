import sqlite3
from datetime import datetime

def setup_database():
    """Create database tables if they don't exist"""
    
    conn = sqlite3.connect('data/products.db')
    cursor = conn.cursor()
    
    # Products table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_url TEXT UNIQUE,
            name TEXT,
            brand TEXT,
            current_price INTEGER,
            first_seen DATE,
            last_updated DATE
        )
    ''')
    
    # Price history table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS price_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_url TEXT,
            price INTEGER,
            recorded_date DATE,
            FOREIGN KEY (product_url) REFERENCES products(product_url)
        )
    ''')
    
    conn.commit()
    conn.close()
    
    print("✅ Database created successfully!")

if __name__ == "__main__":
    setup_database()