#!/usr/bin/env python3
"""
JUMIA VIDEO AUTOMATION - Master Script
=======================================
Generates product review videos from Jumia search

Usage:
    py run.py --search "skirts" --min 500 --max 5000
"""

import argparse
import sys
import os
import time
import sqlite3
import shutil
from datetime import datetime
from pathlib import Path

# Add scripts folder to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'scripts'))

from config import (
    DATABASE_PATH, DB_TIMEOUT, VIDEOS_DIR, FRAMES_DIR, PRODUCT_IMAGES_DIR,
    VIDEO_FRAMERATE, VIDEO_OUTPUT_FPS, VIDEO_WIDTH, VIDEO_HEIGHT,
    FONT_TITLE_SIZE, FONT_SUBTITLE_SIZE, FONT_PRICE_SIZE, FONT_SMALL_SIZE,
    FONT_FALLBACK, FONT_BOLD_FALLBACK, DEFAULT_PRODUCT_LIMIT, MIN_PRODUCTS_FOR_VIDEO,
    MIN_IMAGES_REQUIRED
)
from utils.logger import get_logger
from utils.validators import validate_search_input, suggest_price_range

logger = get_logger(__name__)


def get_db_connection():
    """Get database connection with proper settings"""
    conn = sqlite3.connect(DATABASE_PATH, timeout=DB_TIMEOUT)
    return conn


def cleanup_frames():
    """Clean up temporary frame files"""
    try:
        if FRAMES_DIR.exists():
            shutil.rmtree(FRAMES_DIR)
            logger.info("Cleaned up temporary frame files")
    except Exception as e:
        logger.warning(f"Could not clean up frames: {e}")


def print_header():
    """Print fancy header"""
    print("\n" + "=" * 80)
    print(" " * 20 + "🎬 JUMIA VIDEO AUTOMATION SYSTEM 🎬")
    print("=" * 80)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80 + "\n")

def print_step(step_num, total_steps, title):
    """Print step header"""
    print(f"\n{'─' * 80}")
    print(f"📍 STEP {step_num}/{total_steps}: {title}")
    print(f"{'─' * 80}\n")

def main():
    parser = argparse.ArgumentParser(
        description='Generate Jumia product review videos automatically'
    )
    
    parser.add_argument('--search', required=True, help='Search term')
    parser.add_argument('--min', type=int, required=True, help='Min price KSh')
    parser.add_argument('--max', type=int, required=True, help='Max price KSh')
    parser.add_argument('--limit', type=int, default=DEFAULT_PRODUCT_LIMIT, help='Products in video')
    
    args = parser.parse_args()
    
    print_header()
    logger.info(f"Starting video generation for '{args.search}'")
    
    # ========================================================================
    # STEP 0: VALIDATE INPUT
    # ========================================================================
    print_step(0, 4, "Input Validation")
    
    valid, errors = validate_search_input(args.search, args.min, args.max)
    
    if not valid:
        logger.error("Input validation failed")
        print("❌ Invalid input:\n")
        for error in errors:
            print(f"  • {error}")
        
        suggestion = suggest_price_range(args.search)
        print(f"\n💡 Suggestion: KSh {suggestion['suggested_min']:,} - {suggestion['suggested_max']:,}")
        sys.exit(1)
    
    logger.info("Input validated successfully")
    print(f"✅ Input validated")
    print(f"   Search: '{args.search}'")
    print(f"   Price: KSh {args.min:,} - {args.max:,}")
    print(f"   Limit: {args.limit} products")
    
    pipeline_start = time.time()
    
    # ========================================================================
    # STEP 1: SCRAPE JUMIA
    # ========================================================================
    print_step(1, 4, f"Scraping Jumia for '{args.search}'")
    
    from scrapers.dynamic_scraper import scrape_jumia_search
    
    step_start = time.time()
    try:
        scrape_result = scrape_jumia_search(args.search, args.min, args.max)
    except Exception as e:
        logger.error(f"Scraping failed: {e}")
        print(f"\n❌ FAILED: Scraping error - {e}")
        sys.exit(1)
    
    step_time = time.time() - step_start
    
    if not scrape_result:
        logger.warning("No products found")
        print("\n❌ FAILED: No products found")
        sys.exit(1)
    
    if scrape_result['total_found'] == 0:
        logger.warning("0 products in price range")
        print("\n❌ FAILED: 0 products in price range")
        sys.exit(1)
    
    logger.info(f"Scraping complete in {step_time:.1f}s, found {scrape_result['total_found']} products")
    print(f"\n✅ Scraping complete in {step_time:.1f}s")
    
    # ========================================================================
    # STEP 2: DOWNLOAD IMAGES
    # ========================================================================
    print_step(2, 4, "Downloading Product Images")
    
    from scrapers.fast_downloader import download_all_images
    
    step_start = time.time()
    try:
        download_result = download_all_images(args.search, args.min, args.max, limit=args.limit)
    except Exception as e:
        logger.error(f"Image download failed: {e}")
        print(f"\n❌ FAILED: Download error - {e}")
        sys.exit(1)
    
    step_time = time.time() - step_start
    
    if not download_result or download_result.get('downloaded', 0) < MIN_IMAGES_REQUIRED:
        downloaded_count = download_result.get('downloaded', 0) if download_result else 0
        logger.error(f"Need {MIN_IMAGES_REQUIRED}+ images, got {downloaded_count}")
        print(f"\n❌ FAILED: Need {MIN_IMAGES_REQUIRED}+ images, got {downloaded_count}")
        sys.exit(1)
    
    logger.info(f"Download complete in {step_time:.1f}s")
    print(f"\n✅ Download complete in {step_time:.1f}s")
    
    # ========================================================================
    # STEP 3: GENERATE VIDEO FRAMES
    # ========================================================================
    print_step(3, 4, "Generating Video Frames")
    
    from PIL import Image, ImageDraw, ImageFont
    
    step_start = time.time()
    
    logger.info("Creating video frames...")
    print(f"🎬 Creating frames...\n")
    
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Use parameterized query to prevent SQL injection
        cursor.execute('''
            SELECT p.id, p.name, p.brand, p.current_price,
                   GROUP_CONCAT(di.image_path, '|') as images
            FROM products p
            JOIN downloaded_images di ON p.id = di.product_id
            WHERE p.user_search_term = ?
              AND p.current_price BETWEEN ? AND ?
            GROUP BY p.id
            HAVING COUNT(di.id) >= ?
            ORDER BY p.current_price ASC
            LIMIT ?
        ''', (args.search, args.min, args.max, MIN_IMAGES_REQUIRED, args.limit))
        
        products = cursor.fetchall()
        
        if not products:
            logger.error("No products with images found")
            print("❌ No products with images found")
            sys.exit(1)
        
        # Create frames directory
        FRAMES_DIR.mkdir(parents=True, exist_ok=True)
        
        # Load fonts with fallback
        try:
            title_font = ImageFont.truetype(FONT_FALLBACK, FONT_TITLE_SIZE)
            subtitle_font = ImageFont.truetype(FONT_FALLBACK, FONT_SUBTITLE_SIZE)
            price_font = ImageFont.truetype(FONT_BOLD_FALLBACK, FONT_PRICE_SIZE)
            small_font = ImageFont.truetype(FONT_FALLBACK, FONT_SMALL_SIZE)
        except IOError:
            logger.warning("Custom fonts not found, using default fonts")
            title_font = ImageFont.load_default()
            subtitle_font = ImageFont.load_default()
            price_font = ImageFont.load_default()
            small_font = ImageFont.load_default()
        
        frame_count = 0
        
        # Intro
        logger.info("Creating intro frame")
        print("Creating intro...")
        intro = Image.new('RGB', (VIDEO_WIDTH, VIDEO_HEIGHT), color='#0a0a0a')
        draw = ImageDraw.Draw(intro)
        draw.text((350, 400), f"Best {args.search.capitalize()}", fill='white', font=title_font)
        draw.text((500, 520), f"KSh {args.min:,} - {args.max:,}", fill='#00d4ff', font=subtitle_font)
        draw.text((650, 900), "Prices from Jumia Kenya", fill='#666', font=small_font)
        intro.save(FRAMES_DIR / f'frame_{frame_count:04d}.png')
        frame_count += 1
        logger.info("Intro created")
        print("✅ Intro created\n")
        
        # Product frames
        for rank, (pid, name, brand, price, images_str) in enumerate(products, 1):
            logger.info(f"Creating frames for product #{rank}: {brand}")
            print(f"Creating frames for #{rank}: {brand}...")
            
            images = images_str.split('|')
            
            for img_idx, img_path in enumerate(images[:MIN_IMAGES_REQUIRED], 1):
                slide = Image.new('RGB', (VIDEO_WIDTH, VIDEO_HEIGHT), color='#1a1a2e')
                
                try:
                    # Validate and open image
                    if not os.path.exists(img_path):
                        logger.warning(f"Image not found: {img_path}")
                        continue
                    
                    product_img = Image.open(img_path)
                    
                    # Validate image is not corrupted
                    product_img.verify()
                    product_img = Image.open(img_path)  # Reopen after verify
                    
                    product_img.thumbnail((800, 800), Image.Resampling.LANCZOS)
                    img_x = (VIDEO_WIDTH // 2 - product_img.width) // 2 + VIDEO_WIDTH // 4
                    img_y = (VIDEO_HEIGHT - product_img.height) // 2
                    slide.paste(product_img, (img_x, img_y))
                except Exception as e:
                    logger.warning(f"Image error for {img_path}: {e}")
                    print(f"  ⚠️  Image error: {e}")
                
                draw = ImageDraw.Draw(slide)
                draw.text((1100, 150), f"#{rank}", fill='#00d4ff', font=title_font)
                draw.text((1100, 300), brand.upper()[:20], fill='white', font=subtitle_font)
                draw.text((1100, 450), name[:40], fill='#ccc', font=small_font)
                draw.text((1100, 700), f"KSh {price:,}", fill='#00ff88', font=price_font)
                draw.text((1100, 950), f"Photo {img_idx}/{MIN_IMAGES_REQUIRED}", fill='#666', font=small_font)
                
                slide.save(FRAMES_DIR / f'frame_{frame_count:04d}.png')
                frame_count += 1
            
            logger.info(f"Created 3 frames for product #{rank}")
            print(f"  ✅ Created 3 frames\n")
        
        # Outro
        logger.info("Creating outro frame")
        print("Creating outro...")
        outro = Image.new('RGB', (VIDEO_WIDTH, VIDEO_HEIGHT), color='#0a0a0a')
        draw = ImageDraw.Draw(outro)
        draw.text((350, 450), "Subscribe for Daily Deals!", fill='#00ff88', font=title_font)
        draw.text((550, 600), "Links in Description", fill='white', font=subtitle_font)
        outro.save(FRAMES_DIR / f'frame_{frame_count:04d}.png')
        frame_count += 1
        logger.info("Outro created")
        print("✅ Outro created\n")
        
        step_time = time.time() - step_start
        logger.info(f"Frames complete in {step_time:.1f}s ({frame_count} frames)")
        print(f"✅ Frames complete in {step_time:.1f}s ({frame_count} frames)")
        
    except sqlite3.Error as e:
        logger.error(f"Database error: {e}")
        print(f"❌ Database error: {e}")
        sys.exit(1)
    finally:
        if conn:
            conn.close()
    
    # ========================================================================
    # STEP 4: RENDER MP4 VIDEO
    # ========================================================================
    print_step(4, 4, "Rendering Final MP4")
    
    import subprocess
    import imageio_ffmpeg
    
    step_start = time.time()
    
    try:
        ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()
    except Exception as e:
        logger.error(f"FFmpeg not found: {e}")
        print("❌ FFmpeg not found. Please install imageio-ffmpeg: pip install imageio-ffmpeg")
        sys.exit(1)
    
    safe_search = args.search.replace(' ', '_').lower()
    VIDEOS_DIR.mkdir(parents=True, exist_ok=True)
    output_file = VIDEOS_DIR / f"{safe_search}_{args.min}_{args.max}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4"
    
    command = [
        ffmpeg_path,
        '-framerate', VIDEO_FRAMERATE,
        '-i', str(FRAMES_DIR / 'frame_%04d.png'),
        '-c:v', 'libx264',
        '-pix_fmt', 'yuv420p',
        '-r', str(VIDEO_OUTPUT_FPS),
        '-y',
        str(output_file)
    ]
    
    logger.info("Rendering video...")
    print(f"🎬 Rendering video...\n")
    
    try:
        result = subprocess.run(command, capture_output=True, text=True, check=False)
    except Exception as e:
        logger.error(f"FFmpeg execution failed: {e}")
        print(f"❌ Rendering failed: {e}")
        sys.exit(1)
    
    step_time = time.time() - step_start
    
    if result.returncode == 0 and output_file.exists():
        file_size = output_file.stat().st_size / 1024 / 1024
        duration = frame_count * 3
        
        logger.info(f"Video complete in {step_time:.1f}s")
        logger.info(f"File: {output_file}")
        logger.info(f"Size: {file_size:.2f} MB")
        logger.info(f"Duration: ~{duration}s")
        
        print(f"✅ Video complete in {step_time:.1f}s")
        print(f"   File: {output_file}")
        print(f"   Size: {file_size:.2f} MB")
        print(f"   Duration: ~{duration}s")
    else:
        logger.error(f"Rendering failed: {result.stderr}")
        print(f"❌ Rendering failed")
        print(result.stderr)
        cleanup_frames()
        sys.exit(1)
    
    # ========================================================================
    # COMPLETE
    # ========================================================================
    pipeline_time = time.time() - pipeline_start
    
    print("\n" + "=" * 80)
    print(" " * 25 + "✅ PIPELINE COMPLETE! ✅")
    print("=" * 80)
    print(f"\n📊 SUMMARY:")
    print(f"   Search: '{args.search}'")
    print(f"   Price: KSh {args.min:,} - {args.max:,}")
    print(f"   Products: {len(products)}")
    print(f"   Frames: {frame_count}")
    print(f"   Output: {output_file}")
    print(f"   Size: {file_size:.2f} MB")
    print(f"   Total time: {pipeline_time:.1f}s ({pipeline_time/60:.1f} min)")
    print("\n" + "=" * 80)
    print("🎉 Video ready for YouTube!")
    print("=" * 80 + "\n")
    
    logger.info(f"Pipeline complete! Total time: {pipeline_time:.1f}s")
    
    # Cleanup temporary files
    cleanup_frames()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logger.warning("Interrupted by user")
        print("\n\n⚠️  Interrupted by user")
        cleanup_frames()
        sys.exit(1)
    except Exception as e:
        logger.exception(f"FATAL ERROR: {e}")
        print(f"\n\n❌ FATAL ERROR: {e}")
        import traceback
        traceback.print_exc()
        cleanup_frames()
        sys.exit(1)