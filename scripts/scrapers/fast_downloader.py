import os
import sqlite3
import requests
from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor, as_completed
import sys
from pathlib import Path
import time

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from config import (
    RATE_LIMIT_MIN_DELAY, RATE_LIMIT_MAX_DELAY, RATE_LIMIT_MAX_PER_MINUTE,
    MAX_IMAGES_PER_PRODUCT, IMAGE_DOWNLOAD_TIMEOUT, THREAD_POOL_MAX_WORKERS,
    DATABASE_PATH, DB_TIMEOUT, MIN_IMAGES_REQUIRED
)
from utils.logger import get_logger
from utils.rate_limiter import RateLimiter

logger = get_logger(__name__)

# Global rate limiter (shared across threads)
limiter = RateLimiter(min_delay=RATE_LIMIT_MIN_DELAY, max_delay=RATE_LIMIT_MAX_DELAY, max_per_minute=RATE_LIMIT_MAX_PER_MINUTE)


def get_db_connection():
    """Get database connection with proper settings"""
    conn = sqlite3.connect(DATABASE_PATH, timeout=DB_TIMEOUT)
    return conn


def download_single_image(img_url, save_path):
    """Download one image with error handling"""
    try:
        limiter.wait()  # Rate limit
        response = requests.get(img_url, timeout=IMAGE_DOWNLOAD_TIMEOUT)
        
        if response.status_code == 200:
            # Validate image content
            if len(response.content) < 1024:  # Less than 1KB is suspicious
                logger.warning(f"Image too small: {img_url}")
                return False, 0
            
            with open(save_path, 'wb') as f:
                f.write(response.content)
            
            file_size = len(response.content)
            return True, file_size
        else:
            logger.warning(f"Failed to download {img_url}: HTTP {response.status_code}")
            return False, 0
    except requests.exceptions.Timeout:
        logger.error(f"Timeout downloading {img_url}")
        return False, 0
    except requests.exceptions.RequestException as e:
        logger.error(f"Failed to download {img_url}: {e}")
        return False, 0
    except IOError as e:
        logger.error(f"Failed to save image {save_path}: {e}")
        return False, 0


def download_product_images(product_id, product_url, product_name):
    """Download all images for one product (parallel)"""
    
    logger.info(f"Downloading images for: {product_name[:50]}...")
    
    conn = None
    try:
        # Visit product page
        limiter.wait()
        response = requests.get(product_url, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }, timeout=IMAGE_DOWNLOAD_TIMEOUT)
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Find images
        img_tags = soup.find_all('img', {'alt': lambda x: x and 'product_image' in x})
        
        if not img_tags:
            logger.warning(f"No images found for product {product_id}")
            return 0
        
        # Prepare download tasks
        product_folder = f'product_images/product_{product_id}'
        os.makedirs(product_folder, exist_ok=True)
        
        download_tasks = []
        for i, img_tag in enumerate(img_tags[:MAX_IMAGES_PER_PRODUCT], 1):  # Max 4 images
            img_url = img_tag.get('data-src')
            if img_url and 'product' in img_url:
                # Get HD version
                img_url_hd = img_url.replace('500x500', '800x800')
                save_path = f'{product_folder}/image_{i}.jpg'
                download_tasks.append((img_url_hd, save_path, i))
        
        if not download_tasks:
            logger.warning(f"No valid image URLs for product {product_id}")
            return 0
        
        # Download in parallel (max 4 at once)
        downloaded = 0
        total_size = 0
        
        with ThreadPoolExecutor(max_workers=THREAD_POOL_MAX_WORKERS) as executor:
            futures = {
                executor.submit(download_single_image, url, path): order 
                for url, path, order in download_tasks
            }
            
            for future in as_completed(futures):
                order = futures[future]
                success, file_size = future.result()
                
                if success:
                    logger.info(f"  Image {order}: {file_size/1024:.1f} KB")
                    downloaded += 1
                    total_size += file_size
                    
                    # Log in database
                    try:
                        conn = get_db_connection()
                        cursor = conn.cursor()
                        cursor.execute('''
                            INSERT INTO downloaded_images (product_id, image_path, image_order, file_size)
                            VALUES (?, ?, ?, ?)
                        ''', (product_id, f'{product_folder}/image_{order}.jpg', order, file_size))
                        conn.commit()
                    except sqlite3.Error as e:
                        logger.error(f"Database error logging image: {e}")
                    finally:
                        if conn:
                            conn.close()
                            conn = None
        
        logger.info(f"Total: {downloaded} images ({total_size/1024:.1f} KB)")
        return downloaded
        
    except Exception as e:
        logger.error(f"Error downloading images for product {product_id}: {e}")
        return 0
    finally:
        if conn:
            conn.close()


def download_all_images(search_term, min_price, max_price, limit=5):
    """Download images for products matching search criteria"""
    
    logger.info(f"Downloading images for '{search_term}' (KSh {min_price:,} - {max_price:,})")
    
    conn = None
    try:
        # Get products that need images
        conn = get_db_connection()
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
        
        if not products:
            logger.warning("No products need images (already downloaded or no products found)")
            return {'downloaded': 0, 'total': 0}
        
        logger.info(f"Found {len(products)} products needing images")
        
        start_time = time.time()
        total_downloaded = 0
        
        for product_id, url, name in products:
            downloaded = download_product_images(product_id, url, name)
            total_downloaded += downloaded
        
        elapsed = time.time() - start_time
        
        logger.info("=" * 80)
        logger.info("DOWNLOAD COMPLETE")
        logger.info("=" * 80)
        logger.info(f"Products processed: {len(products)}")
        logger.info(f"Total images: {total_downloaded}")
        logger.info(f"Time: {elapsed:.1f}s")
        logger.info("=" * 80)
        
        return {
            'downloaded': total_downloaded,
            'products': len(products),
            'time': elapsed
        }
        
    except sqlite3.Error as e:
        logger.error(f"Database error: {e}")
        return {'downloaded': 0, 'total': 0, 'error': str(e)}
    finally:
        if conn:
            conn.close()

# Test
if __name__ == "__main__":
    # This will download images for products we scraped earlier
    result = download_all_images('smartphones', 8000, 25000, limit=3)
    
    if result['downloaded'] == 0:
        print("\n💡 TIP: Run scraper first to get products:")
        print("   py scripts/scrapers/scraper.py")