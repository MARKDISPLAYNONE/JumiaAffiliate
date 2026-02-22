import os
import sqlite3
import requests
from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor, as_completed
from scripts.utils.rate_limiter import RateLimiter
import time

# Global rate limiter (shared across threads)
limiter = RateLimiter(min_delay=1, max_delay=2, max_per_minute=15)

def download_single_image(img_url, save_path):
    """Download one image with error handling"""
    try:
        limiter.wait()  # Rate limit
        response = requests.get(img_url, timeout=10)
        
        if response.status_code == 200:
            with open(save_path, 'wb') as f:
                f.write(response.content)
            
            file_size = len(response.content)
            return True, file_size
        else:
            return False, 0
    except Exception as e:
        print(f"    ⚠️  Failed: {e}")
        return False, 0

def download_product_images(product_id, product_url, product_name):
    """Download all images for one product (parallel)"""
    
    print(f"📱 {product_name[:50]}...")
    
    try:
        # Visit product page
        limiter.wait()
        response = requests.get(product_url, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }, timeout=10)
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Find images
        img_tags = soup.find_all('img', {'alt': lambda x: x and 'product_image' in x})
        
        if not img_tags:
            print(f"  ❌ No images found\n")
            return 0
        
        # Prepare download tasks
        product_folder = f'product_images/product_{product_id}'
        os.makedirs(product_folder, exist_ok=True)
        
        download_tasks = []
        for i, img_tag in enumerate(img_tags[:4], 1):  # Max 4 images
            img_url = img_tag.get('data-src')
            if img_url and 'product' in img_url:
                # Get HD version
                img_url_hd = img_url.replace('500x500', '800x800')
                save_path = f'{product_folder}/image_{i}.jpg'
                download_tasks.append((img_url_hd, save_path, i))
        
        if not download_tasks:
            print(f"  ❌ No valid image URLs\n")
            return 0
        
        # Download in parallel (max 4 at once)
        downloaded = 0
        total_size = 0
        
        with ThreadPoolExecutor(max_workers=4) as executor:
            futures = {
                executor.submit(download_single_image, url, path): order 
                for url, path, order in download_tasks
            }
            
            for future in as_completed(futures):
                order = futures[future]
                success, file_size = future.result()
                
                if success:
                    print(f"  ✅ Image {order}: {file_size/1024:.1f} KB")
                    downloaded += 1
                    total_size += file_size
                    
                    # Log in database
                    conn = sqlite3.connect('data/products.db')
                    cursor = conn.cursor()
                    cursor.execute('''
                        INSERT INTO downloaded_images (product_id, image_path, image_order, file_size)
                        VALUES (?, ?, ?, ?)
                    ''', (product_id, f'{product_folder}/image_{order}.jpg', order, file_size))
                    conn.commit()
                    conn.close()
        
        print(f"  📊 Total: {downloaded} images ({total_size/1024:.1f} KB)\n")
        return downloaded
        
    except Exception as e:
        print(f"  ❌ Error: {e}\n")
        return 0

def download_all_images(search_term, min_price, max_price, limit=5):
    """Download images for products matching search criteria"""
    
    print(f"🖼️  Downloading images for '{search_term}' (KSh {min_price:,} - {max_price:,})\n")
    
    # Get products that need images
    conn = sqlite3.connect('data/products.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT DISTINCT p.id, p.product_url, p.name
        FROM products p
        LEFT JOIN downloaded_images di ON p.id = di.product_id
        WHERE p.user_search_term = ?
          AND p.current_price BETWEEN ? AND ?
          AND di.id IS NULL
        LIMIT ?
    ''', (search_term, min_price, max_price, limit))
    
    products = cursor.fetchall()
    conn.close()
    
    if not products:
        print("⚠️  No products need images (already downloaded or no products found)\n")
        return {'downloaded': 0, 'total': 0}
    
    print(f"📊 Found {len(products)} products needing images\n")
    
    start_time = time.time()
    total_downloaded = 0
    
    for product_id, url, name in products:
        downloaded = download_product_images(product_id, url, name)
        total_downloaded += downloaded
    
    elapsed = time.time() - start_time
    
    print("=" * 80)
    print("📊 DOWNLOAD COMPLETE")
    print("=" * 80)
    print(f"✅ Products processed: {len(products)}")
    print(f"✅ Total images: {total_downloaded}")
    print(f"⏱️  Time: {elapsed:.1f}s")
    print("=" * 80)
    
    return {
        'downloaded': total_downloaded,
        'products': len(products),
        'time': elapsed
    }

# Test
if __name__ == "__main__":
    # This will download images for products we scraped earlier
    result = download_all_images('smartphones', 8000, 25000, limit=3)
    
    if result['downloaded'] == 0:
        print("\n💡 TIP: Run scraper first to get products:")
        print("   py scripts/scrapers/scraper.py")