import os
import subprocess

print("🎬 Creating MP4 video from frames...\n")

# Check if ffmpeg is available
try:
    result = subprocess.run(['ffmpeg', '-version'], capture_output=True, text=True)
    print("✅ FFmpeg found!\n")
except FileNotFoundError:
    print("❌ FFmpeg not found - installing via imageio-ffmpeg...\n")
    import imageio_ffmpeg
    ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()
    print(f"✅ Using bundled FFmpeg: {ffmpeg_path}\n")
else:
    ffmpeg_path = 'ffmpeg'

# Build video from frames (3 seconds per frame)
input_pattern = 'final_video_frames/frame_%04d.png'
output_file = 'budget_phones_kenya.mp4'

command = [
    ffmpeg_path,
    '-framerate', '1/3',  # 1 frame every 3 seconds
    '-i', input_pattern,
    '-c:v', 'libx264',
    '-pix_fmt', 'yuv420p',
    '-r', '24',  # Output 24fps for compatibility
    '-y',  # Overwrite if exists
    output_file
]

print("🎬 Rendering video...")
print("⏱️  This will take 1-2 minutes...\n")

result = subprocess.run(command, capture_output=True, text=True)

if result.returncode == 0:
    # Get file size
    file_size = os.path.getsize(output_file) / 1024 / 1024  # MB
    
    print("\n" + "=" * 80)
    print("✅ VIDEO CREATION SUCCESSFUL!")
    print("=" * 80)
    print(f"📹 File: {output_file}")
    print(f"💾 Size: {file_size:.2f} MB")
    print(f"⏱️  Duration: ~51 seconds")
    print("=" * 80)
    print("\n🎉 YOUR FIRST AUTOMATED PRODUCT VIDEO IS READY!")
    print("\nYou can:")
    print("  1. Watch it in VLC Media Player")
    print("  2. Upload to YouTube")
    print("  3. Share the link!")
else:
    print("\n❌ Error creating video:")
    print(result.stderr)