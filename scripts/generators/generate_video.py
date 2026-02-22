import sqlite3
from PIL import Image, ImageDraw, ImageFont
import os
import glob

print("🎬 Generating professional product video...\n")

# Get products that have downloaded images
conn = sqlite3.connect('data/products.db')
cursor = conn.cursor()

cursor.execute('''
    SELECT id, name, brand, current_price
    FROM products
    WHERE current_price BETWEEN 8000 AND 25000
    ORDER BY current_price ASC
    LIMIT 5
''')

products = cursor.fetchall()
conn.close()

os.makedirs('final_video_frames', exist_ok=True)

# Load fonts
try:
    title_font = ImageFont.truetype("arial.ttf", 70)
    subtitle_font = ImageFont.truetype("arial.ttf", 35)
    price_font = ImageFont.truetype("arialbd.ttf", 80)
    small_font = ImageFont.truetype("arial.ttf", 28)
except:
    title_font = ImageFont.load_default()
    subtitle_font = ImageFont.load_default()
    price_font = ImageFont.load_default()
    small_font = ImageFont.load_default()

frame_count = 0

# INTRO (1 frame = 3 seconds when played at 24fps)
print("Creating intro...")
intro = Image.new('RGB', (1920, 1080), color='#0a0a0a')
draw = ImageDraw.Draw(intro)

draw.text((450, 400), "Top 5 Budget Phones", fill='white', font=title_font)
draw.text((600, 520), "Kenya 2024", fill='#00d4ff', font=subtitle_font)
draw.text((650, 900), "Prices from Jumia", fill='#666666', font=small_font)

intro.save(f'final_video_frames/frame_{frame_count:04d}.png')
frame_count += 1
print("✅ Intro created\n")

# PRODUCT SLIDES (3 frames per product = 9 seconds each)
for i, (product_id, name, brand, price) in enumerate(products, 1):
    print(f"Creating slides for product {i}/5: {brand}")
    
    # Find downloaded images for this product
    image_folder = f'product_images/product_{product_id}'
    image_files = sorted(glob.glob(f'{image_folder}/image_*.jpg'))
    
    if len(image_files) == 0:
        print(f"  ⚠️  No images found, skipping\n")
        continue
    
    # Use first 3 images
    for img_idx, img_path in enumerate(image_files[:3], 1):
        # Create slide
        slide = Image.new('RGB', (1920, 1080), color='#1a1a2e')
        
        # Load and resize product image
        try:
            product_img = Image.open(img_path)
            product_img.thumbnail((800, 800), Image.Resampling.LANCZOS)
            
            # Paste product image on left side
            img_x = (960 - product_img.width) // 2
            img_y = (1080 - product_img.height) // 2
            slide.paste(product_img, (img_x, img_y))
            
        except Exception as e:
            print(f"  ⚠️  Error loading image: {e}")
        
        # Draw text on right side
        draw = ImageDraw.Draw(slide)
        
        # Product rank
        draw.text((1100, 150), f"#{i}", fill='#00d4ff', font=title_font)
        
        # Brand
        draw.text((1100, 300), brand.upper(), fill='white', font=subtitle_font)
        
        # Product name (wrapped)
        name_lines = []
        words = name.split()
        current_line = ""
        for word in words:
            test_line = current_line + " " + word if current_line else word
            if len(test_line) < 25:
                current_line = test_line
            else:
                name_lines.append(current_line)
                current_line = word
        if current_line:
            name_lines.append(current_line)
        
        y_offset = 400
        for line in name_lines[:3]:  # Max 3 lines
            draw.text((1100, y_offset), line, fill='#cccccc', font=small_font)
            y_offset += 40
        
        # Price (big and bold)
        draw.text((1100, 700), f"KSh {price:,}", fill='#00ff88', font=price_font)
        
        # Image indicator
        draw.text((1100, 950), f"Photo {img_idx}/3", fill='#666666', font=small_font)
        
        # Save frame
        slide.save(f'final_video_frames/frame_{frame_count:04d}.png')
        frame_count += 1
    
    print(f"  ✅ Created 3 frames\n")

# OUTRO
print("Creating outro...")
outro = Image.new('RGB', (1920, 1080), color='#0a0a0a')
draw = ImageDraw.Draw(outro)

draw.text((350, 450), "Subscribe for Daily Deals!", fill='#00ff88', font=title_font)
draw.text((550, 600), "Links in Description 👇", fill='white', font=subtitle_font)

outro.save(f'final_video_frames/frame_{frame_count:04d}.png')
frame_count += 1
print("✅ Outro created\n")

print("=" * 80)
print("✅ ALL FRAMES GENERATED!")
print("=" * 80)
print(f"📁 Location: final_video_frames/")
print(f"📊 Total frames: {frame_count}")
print(f"⏱️  Video duration: ~{frame_count * 3} seconds (at 3 sec per frame)")
print("=" * 80)
print("\n🎯 NEXT: Check 'final_video_frames' folder to see frames")
print("Then we'll stitch them into MP4!")