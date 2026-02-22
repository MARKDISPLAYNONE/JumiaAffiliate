import sqlite3

print("🔧 Upgrading database schema to production version...\n")

conn = sqlite3.connect('data/products.db')
cursor = conn.cursor()

upgrades_done = 0

# Add missing columns to products table
columns_to_add = [
    ('user_search_term', 'TEXT'),
    ('jumia_category', 'TEXT'),
    ('video_generated', 'BOOLEAN DEFAULT 0'),
    ('video_path', 'TEXT'),
    ('link_active', 'BOOLEAN DEFAULT 1'),
    ('link_checked_date', 'TIMESTAMP')
]

for column_name, column_type in columns_to_add:
    try:
        cursor.execute(f'ALTER TABLE products ADD COLUMN {column_name} {column_type}')
        print(f"✅ Added column: products.{column_name}")
        upgrades_done += 1
    except sqlite3.OperationalError as e:
        if 'duplicate column name' in str(e).lower():
            print(f"⏭️  Column already exists: products.{column_name}")
        else:
            print(f"⚠️  Error adding {column_name}: {e}")

# Create downloaded_images table
try:
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS downloaded_images (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER,
            image_path TEXT,
            image_order INTEGER,
            file_size INTEGER,
            download_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (product_id) REFERENCES products(id)
        )
    ''')
    print("✅ Created table: downloaded_images")
    upgrades_done += 1
except Exception as e:
    print(f"⚠️  Error creating downloaded_images: {e}")

# Create videos table
try:
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS videos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT,
            search_term TEXT,
            price_min INTEGER,
            price_max INTEGER,
            product_count INTEGER,
            frame_count INTEGER,
            duration_seconds INTEGER,
            video_path TEXT,
            file_size_mb REAL,
            created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            youtube_uploaded BOOLEAN DEFAULT 0,
            youtube_video_id TEXT
        )
    ''')
    print("✅ Created table: videos")
    upgrades_done += 1
except Exception as e:
    print(f"⚠️  Error creating videos: {e}")

# Create video_products junction table
try:
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS video_products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            video_id INTEGER,
            product_id INTEGER,
            position INTEGER,
            FOREIGN KEY (video_id) REFERENCES videos(id),
            FOREIGN KEY (product_id) REFERENCES products(id)
        )
    ''')
    print("✅ Created table: video_products")
    upgrades_done += 1
except Exception as e:
    print(f"⚠️  Error creating video_products: {e}")

# Create failed_searches log table
try:
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS failed_searches (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            search_term TEXT,
            min_price INTEGER,
            max_price INTEGER,
            reason TEXT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    print("✅ Created table: failed_searches")
    upgrades_done += 1
except Exception as e:
    print(f"⚠️  Error creating failed_searches: {e}")

conn.commit()
conn.close()

print(f"\n{'=' * 80}")
print(f"✅ DATABASE UPGRADED! {upgrades_done} changes applied")
print(f"{'=' * 80}")
print("\nNew capabilities unlocked:")
print("  ✓ Track user search terms")
print("  ✓ Track downloaded images")
print("  ✓ Track generated videos")
print("  ✓ Log failed searches for analytics")