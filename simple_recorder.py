import time
import os
import cv2
import numpy as np
import pyautogui
from datetime import datetime

print("=" * 50)
print("Simple Screen Recorder for OS Project")
print("=" * 50)

# Get recording settings
fps = int(input("Enter FPS (15, 24, 30, or 60): ") or "30")
duration = int(input("Enter duration in seconds (0 for manual stop): ") or "0")

# Create recordings folder
output_dir = "recordings"
if not os.path.exists(output_dir):
    os.makedirs(output_dir)

# Generate filename
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
filename = os.path.join(output_dir, f"recording_{timestamp}.avi")

# Setup video writer
screen_size = pyautogui.size()
fourcc = cv2.VideoWriter_fourcc(*'XVID')
video_writer = cv2.VideoWriter(filename, fourcc, fps, screen_size)

print(f"\n📹 Recording started!")
print(f"📁 Saving to: {filename}")
print(f"📏 Resolution: {screen_size}")
print(f"🎞️ FPS: {fps}")
print("\nPress Ctrl+C to stop recording...")
print("-" * 50)

# Recording loop
frame_count = 0
start_time = time.time()

try:
    while True:
        # Check duration
        if duration > 0 and (time.time() - start_time) >= duration:
            break
            
        # Capture screen
        screenshot = pyautogui.screenshot()
        frame = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
        video_writer.write(frame)
        frame_count += 1
        
        # Show progress every second
        if frame_count % fps == 0:
            elapsed = time.time() - start_time
            print(f"Recording: {elapsed:.1f}s | Frames: {frame_count}")
        
        time.sleep(1.0 / fps)
        
except KeyboardInterrupt:
    print("\n\n🛑 Recording stopped by user")
finally:
    video_writer.release()
    elapsed = time.time() - start_time
    
    print("=" * 50)
    print("📊 Recording Summary:")
    print(f"  Duration: {elapsed:.2f} seconds")
    print(f"  Total frames: {frame_count}")
    print(f"  Actual FPS: {frame_count/elapsed:.2f}")
    print(f"  File size: {os.path.getsize(filename)/1024/1024:.2f} MB")
    print(f"  Saved to: {filename}")
    print("=" * 50)