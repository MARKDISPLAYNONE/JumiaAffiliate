import os
import glob

print("📁 PROJECT FILE AUDIT\n")
print("=" * 80)

# Scan directory
all_files = []
for root, dirs, files in os.walk('.'):
    for file in files:
        filepath = os.path.join(root, file)
        size = os.path.getsize(filepath)
        all_files.append((filepath, size))

# Categorize files
categories = {
    'Core Scripts': [],
    'Database': [],
    'Images': [],
    'Video Frames': [],
    'Final Videos': [],
    'Temp/Test Files': [],
    'System Files': []
}

for filepath, size in all_files:
    if filepath.endswith('.py'):
        categories['Core Scripts'].append((filepath, size))
    elif filepath.endswith('.db'):
        categories['Database'].append((filepath, size))
    elif 'product_images' in filepath:
        categories['Images'].append((filepath, size))
    elif 'final_video_frames' in filepath or 'video_slides' in filepath:
        categories['Video Frames'].append((filepath, size))
    elif filepath.endswith('.mp4'):
        categories['Final Videos'].append((filepath, size))
    elif filepath.endswith(('.png', '.jpg')) and 'temp' in filepath.lower():
        categories['Temp/Test Files'].append((filepath, size))
    elif filepath.startswith('./.git') or filepath.endswith(('.pyc', '__pycache__')):
        categories['System Files'].append((filepath, size))
    else:
        categories['Temp/Test Files'].append((filepath, size))

# Print categorized report
for category, files in categories.items():
    if files:
        total_size = sum(size for _, size in files) / 1024 / 1024  # MB
        print(f"\n📂 {category} ({len(files)} files, {total_size:.2f} MB)")
        print("-" * 80)
        for filepath, size in sorted(files):
            size_kb = size / 1024
            if size_kb > 1024:
                print(f"  {filepath:60s} {size_kb/1024:8.2f} MB")
            else:
                print(f"  {filepath:60s} {size_kb:8.2f} KB")

print("\n" + "=" * 80)
print("💡 RECOMMENDATIONS:")
print("=" * 80)

# Calculate deletable files
deletable_size = 0
for category in ['Video Frames', 'Temp/Test Files', 'Images']:
    if category in categories:
        deletable_size += sum(size for _, size in categories[category])

print(f"🗑️  Can safely delete: {deletable_size/1024/1024:.2f} MB (temp files)")
print(f"✅ Should keep: {sum(s for _,s in categories['Core Scripts'])/1024:.2f} KB (scripts)")
print(f"✅ Should keep: {sum(s for _,s in categories['Database'])/1024/1024:.2f} MB (database)")
print(f"✅ Should keep: {sum(s for _,s in categories['Final Videos'])/1024/1024:.2f} MB (videos)")