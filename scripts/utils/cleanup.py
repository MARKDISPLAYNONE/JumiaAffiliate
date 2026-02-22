import os
import shutil

print("🧹 CLEANING UP PROJECT...\n")

# Folders to delete (temp files)
folders_to_delete = [
    'product_images',
    'final_video_frames', 
    'video_slides'
]

# Files to delete (individual temp files if any)
files_to_delete = [
    'temp_intro.png',
    'temp_outro.png'
]

deleted_size = 0

# Delete folders
for folder in folders_to_delete:
    if os.path.exists(folder):
        # Calculate size before deleting
        folder_size = sum(
            os.path.getsize(os.path.join(dirpath, filename))
            for dirpath, dirnames, filenames in os.walk(folder)
            for filename in filenames
        )
        
        shutil.rmtree(folder)
        deleted_size += folder_size
        print(f"✅ Deleted: {folder}/ ({folder_size/1024/1024:.2f} MB)")
    else:
        print(f"⏭️  Skipped: {folder}/ (doesn't exist)")

# Delete individual files
for file in files_to_delete:
    if os.path.exists(file):
        file_size = os.path.getsize(file)
        os.remove(file)
        deleted_size += file_size
        print(f"✅ Deleted: {file} ({file_size/1024:.2f} KB)")

print("\n" + "=" * 80)
print("📊 CLEANUP SUMMARY")
print("=" * 80)
print(f"🗑️  Total space freed: {deleted_size/1024/1024:.2f} MB")
print(f"✅ Kept: Core scripts, database, final video")
print("=" * 80)
print("\n✨ Project is now clean and production-ready!")