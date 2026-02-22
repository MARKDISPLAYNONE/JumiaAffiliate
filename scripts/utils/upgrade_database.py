import sqlite3

def upgrade_database():
    """Add category management to database"""
    
    conn = sqlite3.connect('data/products.db')
    cursor = conn.cursor()
    
    # 1. CATEGORIES TABLE (master list)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_name TEXT UNIQUE,
            parent_category TEXT,
            jumia_url TEXT,
            created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 2. CATEGORY SYNONYMS (handles variations)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS category_synonyms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            synonym TEXT UNIQUE,
            maps_to_category TEXT,
            FOREIGN KEY (maps_to_category) REFERENCES categories(category_name)
        )
    ''')
    
    # 3. Add category column to products table (if not exists)
    try:
        cursor.execute('''
            ALTER TABLE products 
            ADD COLUMN category TEXT
        ''')
        print("✅ Added category column to products table")
    except sqlite3.OperationalError:
        print("⚠️  Category column already exists")
    
    # 4. Add jumia_category column (raw category from Jumia)
    try:
        cursor.execute('''
            ALTER TABLE products 
            ADD COLUMN jumia_category TEXT
        ''')
        print("✅ Added jumia_category column")
    except sqlite3.OperationalError:
        print("⚠️  jumia_category column already exists")
    
    # 5. Pre-populate common categories
    categories = [
        ('Smartphones', 'Electronics', 'https://www.jumia.co.ke/smartphones/'),
        ('Laptops', 'Electronics', 'https://www.jumia.co.ke/laptops/'),
        ('Tablets', 'Electronics', 'https://www.jumia.co.ke/tablets/'),
        ('TVs', 'Electronics', 'https://www.jumia.co.ke/televisions/'),
        ('Fashion-Men', 'Fashion', 'https://www.jumia.co.ke/mens-fashion/'),
        ('Fashion-Women', 'Fashion', 'https://www.jumia.co.ke/womens-fashion/'),
        ('Home-Kitchen', 'Home', 'https://www.jumia.co.ke/home-kitchen/'),
    ]
    
    for cat_name, parent, url in categories:
        try:
            cursor.execute('''
                INSERT INTO categories (category_name, parent_category, jumia_url)
                VALUES (?, ?, ?)
            ''', (cat_name, parent, url))
        except sqlite3.IntegrityError:
            pass  # Category already exists
    
    # 6. Pre-populate synonyms (handles variations)
    synonyms = [
        ('smartphones', 'Smartphones'),
        ('mobile phones', 'Smartphones'),
        ('android phones', 'Smartphones'),
        ('phones', 'Smartphones'),
        ('laptop', 'Laptops'),
        ('notebook', 'Laptops'),
        ('laptops & computers', 'Laptops'),
        ('tablet', 'Tablets'),
        ('ipad', 'Tablets'),
    ]
    
    for synonym, maps_to in synonyms:
        try:
            cursor.execute('''
                INSERT INTO category_synonyms (synonym, maps_to_category)
                VALUES (?, ?)
            ''', (synonym.lower(), maps_to))
        except sqlite3.IntegrityError:
            pass
    
    conn.commit()
    conn.close()
    
    print("\n" + "=" * 80)
    print("✅ DATABASE UPGRADED!")
    print("=" * 80)
    print("Added:")
    print("  ✓ Categories table (master category list)")
    print("  ✓ Category synonyms (handles variations)")
    print("  ✓ Product categorization (links products to categories)")
    print("=" * 80)

if __name__ == "__main__":
    upgrade_database()