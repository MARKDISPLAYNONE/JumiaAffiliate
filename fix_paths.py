import os

print("🔧 Fixing database paths in all scripts...\n")

script_files = [
    'scripts/scrapers/scraper.py',
    'scripts/scrapers/download_images.py',
    'scripts/generators/generate_video.py',
    'scripts/utils/view_products.py',
    'scripts/utils/upgrade_database.py',
    'scripts/utils/database.py'
]

old_path = "sqlite3.connect('products.db')"
new_path = "sqlite3.connect('data/products.db')"

fixed_count = 0

for filepath in script_files:
    if os.path.exists(filepath):
        try:
            with open(filepath, 'r', encoding='utf-8') as file:
                content = file.read()
            
            if old_path in content:
                content = content.replace(old_path, new_path)
                with open(filepath, 'w', encoding='utf-8') as file:
                    file.write(content)
                print(f"✅ Fixed: {filepath}")
                fixed_count += 1
            else:
                print(f"⏭️  Already correct: {filepath}")
        except Exception as e:
            print(f"❌ Error in {filepath}: {e}")
    else:
        print(f"❌ Missing: {filepath}")

print(f"\n✅ Updated {fixed_count} files")