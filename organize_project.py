import os
import shutil

print("📁 ORGANIZING PROJECT STRUCTURE...\n")

# Create organized folder structure
folders = {
    'scripts': 'Core automation scripts',
    'scripts/scrapers': 'Data collection scripts',
    'scripts/generators': 'Video generation scripts',
    'scripts/utils': 'Utility scripts',
    'output': 'Generated videos',
    'output/videos': 'Final MP4 files',
    'data': 'Database and persistent data',
    'temp': 'Temporary files (auto-deleted)',
    'docs': 'Documentation'
}

print("Creating folder structure...")
for folder, description in folders.items():
    os.makedirs(folder, exist_ok=True)
    print(f"  ✅ {folder}/ - {description}")

print("\n📦 Moving files to organized locations...\n")

# File organization map
file_moves = {
    # Scrapers
    'scraper.py': 'scripts/scrapers/',
    'download_images.py': 'scripts/scrapers/',
    'inspect_product.py': 'scripts/scrapers/',
    'test_jumia.py': 'scripts/scrapers/',
    'test_amazon.py': 'scripts/scrapers/',
    
    # Generators
    'generate_video.py': 'scripts/generators/',
    'create_mp4.py': 'scripts/generators/',
    
    # Utils
    'database.py': 'scripts/utils/',
    'upgrade_database.py': 'scripts/utils/',
    'view_products.py': 'scripts/utils/',
    'audit_files.py': 'scripts/utils/',
    'cleanup.py': 'scripts/utils/',
    
    # Data
    'products.db': 'data/',
    
    # Output
    'budget_phones_kenya.mp4': 'output/videos/'
}

for file, destination in file_moves.items():
    if os.path.exists(file):
        shutil.move(file, destination + os.path.basename(file))
        print(f"  ✅ Moved: {file} → {destination}")
    else:
        print(f"  ⏭️  Skipped: {file} (doesn't exist)")

print("\n" + "=" * 80)
print("✅ PROJECT ORGANIZED!")
print("=" * 80)
print("\nNew structure:")
print("├── scripts/")
print("│   ├── scrapers/     (data collection)")
print("│   ├── generators/   (video creation)")
print("│   └── utils/        (helpers)")
print("├── data/             (database)")
print("├── output/")
print("│   └── videos/       (final MP4s)")
print("└── temp/             (auto-cleaned)")
print("=" * 80)