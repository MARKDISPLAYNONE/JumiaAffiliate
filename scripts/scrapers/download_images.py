import sqlite3
import requests
from bs4 import BeautifulSoup
import os
from time import sleep

print("🖼️  Downloading product images from Jumia...\n")

os.makedirs('product_images', exist_ok=True)

conn = sqlite3.connect('data/products.db')
cursor = conn.cursor()

cursor.execute('''
    SELECT id, name, brand, product_url
    FROM products
    WHERE current_price BETWEEN 8000 AND 25000
    ORDER BY current_price ASC
    LIMIT 5
''')

products = cursor.fetchall()
conn.close()

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}

successful_downloads = 0
total_images = 0

for product_id, name, brand, url in products:
    print(f"📱 {brand} - {name[:50]}...")
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Find images with data-src attribute and product in alt
        img_tags = soup.find_all('img', {'alt': lambda x: x and 'product_image_name' in x})
        
        product_folder = f'product_images/product_{product_id}'
        os.makedirs(product_folder, exist_ok=True)
        
        downloaded = 0
        
        for i, img in enumerate(img_tags[:4], 1):  # Get first 4 images
            img_url = img.get('data-src')
            
            if img_url and 'product' in img_url:
                try:
                    # Get higher resolution version (change 500x500 to 800x800)
                    img_url_hd = img_url.replace('500x500', '800x800')
                    
                    img_response = requests.get(img_url_hd, timeout=10)
                    
                    if img_response.status_code == 200:
                        img_path = f'{product_folder}/image_{i}.jpg'
                        with open(img_path, 'wb') as f:
                            f.write(img_response.content)
                        
                        file_size = len(img_response.content) / 1024  # KB
                        print(f"  ✅ Image {i}: {file_size:.1f} KB")
                        downloaded += 1
                        total_images += 1
                        
                except Exception as e:
                    print(f"  ⚠️  Failed image {i}: {e}")
        
        if downloaded > 0:
            successful_downloads += 1
            print(f"  📊 Total: {downloaded} images downloaded\n")
        else:
            print(f"  ❌ No images downloaded\n")
        
        sleep(2)  # Be polite to Jumia
        
    except Exception as e:
        print(f"  ❌ Error: {e}\n")

print("=" * 80)
print("📊 DOWNLOAD SUMMARY")
print("=" * 80)
print(f"✅ Products processed: {len(products)}")
print(f"✅ Products with images: {successful_downloads}")
print(f"✅ Total images: {total_images}")
print("=" * 80)

if total_images > 0:
    print("\n🎉 SUCCESS! Images ready in 'product_images' folder")
    print("Next: Generate video with REAL product photos!")
else:
    print("\n⚠️  No images - need to debug further")