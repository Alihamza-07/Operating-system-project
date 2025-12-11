import tkinter as tk
from tkinter import messagebox, filedialog
import threading
import time
import os
from datetime import datetime
import pyautogui
import cv2
import numpy as np
from PIL import Image, ImageTk

print("🚀 Starting Screen Recorder Application...")

class SimpleScreenRecorder:
    def __init__(self, root):
        print("Initializing application...")
        self.root = root
        self.root.title("Screen Recorder - OS Project")
        self.root.geometry("600x500")
        
        # Make window always on top initially
        self.root.attributes('-topmost', True)
        self.root.after(1000, lambda: self.root.attributes('-topmost', False))
        
        self.is_recording = False
        self.is_paused = False
        
        print("Setting up UI...")
        self.setup_ui()
        print("UI setup complete!")
    
    def setup_ui(self):
        # Title
        title = tk.Label(
            self.root,
            text="🎥 Screen Recorder",
            font=("Arial", 20, "bold"),
            fg="white",
            bg="#2c3e50",
            pady=10
        )
        title.pack(fill="x")
        
        # Preview frame
        preview_frame = tk.Frame(self.root, bg="black", height=250)
        preview_frame.pack(fill="x", padx=20, pady=10)
        preview_frame.pack_propagate(False)
        
        self.preview_label = tk.Label(preview_frame, bg="black")
        self.preview_label.pack(expand=True)
        
        # Timer display
        self.timer_var = tk.StringVar(value="00:00:00")
        timer = tk.Label(
            self.root,
            textvariable=self.timer_var,
            font=("Courier", 24, "bold"),
            fg="green",
            bg="black",
            padx=20
        )
        timer.pack(pady=5)
        
        # Controls frame
        controls = tk.Frame(self.root)
        controls.pack(pady=20)
        
        # Record button
        self.record_btn = tk.Button(
            controls,
            text="⏺️ START",
            command=self.toggle_recording,
            font=("Arial", 14, "bold"),
            bg="red",
            fg="white",
            width=12,
            height=2
        )
        self.record_btn.pack(side="left", padx=10)
        
        # Pause button
        self.pause_btn = tk.Button(
            controls,
            text="⏸️ PAUSE",
            command=self.toggle_pause,
            font=("Arial", 12),
            bg="orange",
            fg="white",
            width=10,
            state="disabled"
        )
        self.pause_btn.pack(side="left", padx=10)
        
        # Stop button
        self.stop_btn = tk.Button(
            controls,
            text="⏹️ STOP",
            command=self.stop_recording,
            font=("Arial", 12),
            bg="gray",
            fg="white",
            width=10,
            state="disabled"
        )
        self.stop_btn.pack(side="left", padx=10)
        
        # Settings
        settings = tk.LabelFrame(self.root, text="Settings", padx=10, pady=10)
        settings.pack(pady=10, fill="x", padx=20)
        
        # FPS
        tk.Label(settings, text="FPS:", font=("Arial", 10)).grid(row=0, column=0, sticky="w", pady=5)
        self.fps_var = tk.IntVar(value=30)
        fps_spin = tk.Spinbox(settings, from_=1, to=60, textvariable=self.fps_var, width=10, font=("Arial", 10))
        fps_spin.grid(row=0, column=1, padx=10, pady=5)
        
        # Output folder
        tk.Label(settings, text="Save to:", font=("Arial", 10)).grid(row=1, column=0, sticky="w", pady=5)
        self.output_var = tk.StringVar(value=os.path.join(os.getcwd(), "recordings"))
        output_entry = tk.Entry(settings, textvariable=self.output_var, width=40, font=("Arial", 10))
        output_entry.grid(row=1, column=1, padx=10, pady=5)
        
        browse_btn = tk.Button(settings, text="📁", command=self.browse_folder, font=("Arial", 10))
        browse_btn.grid(row=1, column=2, padx=5)
        
        # Status
        self.status_var = tk.StringVar(value="Ready to record")
        status = tk.Label(
            self.root,
            textvariable=self.status_var,
            font=("Arial", 10),
            fg="blue"
        )
        status.pack(pady=10)
        
        # Start preview
        print("Starting preview...")
        self.update_preview()
    
    def browse_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.output_var.set(folder)
    
    def update_preview(self):
        if not self.is_recording:
            try:
                screenshot = pyautogui.screenshot()
                screenshot.thumbnail((500, 250))
                img = ImageTk.PhotoImage(screenshot)
                self.preview_label.config(image=img)
                self.preview_label.image = img
            except Exception as e:
                print(f"Preview error: {e}")
        
        # Update timer if recording
        if self.is_recording and not self.is_paused and hasattr(self, 'start_time'):
            elapsed = time.time() - self.start_time
            hours = int(elapsed // 3600)
            minutes = int((elapsed % 3600) // 60)
            seconds = int(elapsed % 60)
            self.timer_var.set(f"{hours:02d}:{minutes:02d}:{seconds:02d}")
        
        # Schedule next update
        self.root.after(200, self.update_preview)
    
    def toggle_recording(self):
        if not self.is_recording:
            self.start_recording()
        else:
            self.toggle_pause()
    
    def toggle_pause(self):
        if self.is_paused:
            self.is_paused = False
            self.pause_btn.config(text="⏸️ PAUSE", bg="orange")
            self.status_var.set("Recording...")
        else:
            self.is_paused = True
            self.pause_btn.config(text="▶️ RESUME", bg="green")
            self.status_var.set("Paused")
    
    def start_recording(self):
        print("Starting recording...")
        
        # Create output folder
        output_dir = self.output_var.get()
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            print(f"Created directory: {output_dir}")
        
        # Generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.video_file = os.path.join(output_dir, f"recording_{timestamp}.avi")
        print(f"Output file: {self.video_file}")
        
        self.is_recording = True
        self.is_paused = False
        self.start_time = time.time()
        
        # Update UI
        self.record_btn.config(text="⏸️ PAUSE", bg="orange", command=self.toggle_pause)
        self.stop_btn.config(state="normal", bg="red")
        self.status_var.set("Recording...")
        
        # Start recording thread
        self.recording_thread = threading.Thread(target=self.record_screen)
        self.recording_thread.daemon = True
        self.recording_thread.start()
        
        print("Recording thread started!")
    
    def record_screen(self):
        screen_size = pyautogui.size()
        fps = self.fps_var.get()
        frame_delay = 1.0 / fps  # Time between frames in seconds
        
        print(f"Recording at {screen_size[0]}x{screen_size[1]}, {fps} FPS")
        print(f"Target frame delay: {frame_delay:.3f} seconds")
        
        fourcc = cv2.VideoWriter_fourcc(*'XVID')
        video_writer = cv2.VideoWriter(self.video_file, fourcc, fps, screen_size)
        
        frame_count = 0
        start_time = time.time()
        next_frame_time = start_time
        
        try:
            while self.is_recording:
                if not self.is_paused:
                    # Calculate time for this frame
                    current_time = time.time()
                    
                    # If we're ahead of schedule, wait
                    if current_time < next_frame_time:
                        sleep_time = next_frame_time - current_time
                        if sleep_time > 0:
                            time.sleep(sleep_time)
                    
                    # Record frame
                    screenshot_start = time.time()
                    screenshot = pyautogui.screenshot()
                    frame = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
                    video_writer.write(frame)
                    frame_count += 1
                    
                    # Calculate actual processing time
                    processing_time = time.time() - screenshot_start
                    
                    # Schedule next frame
                    next_frame_time = start_time + (frame_count * frame_delay)
                    
                    # Show debug info every second
                    if frame_count % fps == 0:
                        elapsed = time.time() - start_time
                        actual_fps = frame_count / elapsed
                        print(f"Frame {frame_count}: Target FPS={fps}, Actual FPS={actual_fps:.1f}, Processing={processing_time:.3f}s")
                
                else:
                    # If paused, just sleep briefly
                    time.sleep(0.1)
                    
        except Exception as e:
            print(f"Recording error: {e}")
        finally:
            video_writer.release()
            total_time = time.time() - start_time
            actual_fps = frame_count / total_time if total_time > 0 else 0
            print(f"Recording complete.")
            print(f"Total frames: {frame_count}")
            print(f"Total time: {total_time:.2f} seconds")
            print(f"Target FPS: {fps}")
            print(f"Actual FPS: {actual_fps:.2f}")
            print(f"File saved to: {self.video_file}")
    
    def stop_recording(self):
        print("Stopping recording...")
        self.is_recording = False
        
        # Wait for recording thread to finish
        if hasattr(self, 'recording_thread'):
            self.recording_thread.join(timeout=2.0)
        
        # Update UI
        self.record_btn.config(text="⏺️ START", bg="red", command=self.toggle_recording)
        self.pause_btn.config(state="disabled", text="⏸️ PAUSE", bg="orange")
        self.stop_btn.config(state="disabled", bg="gray")
        
        # Show completion message
        if os.path.exists(self.video_file):
            file_size = os.path.getsize(self.video_file) / (1024 * 1024)  # MB
            self.status_var.set(f"Saved: {os.path.basename(self.video_file)}")
            
            # Get video duration
            try:
                cap = cv2.VideoCapture(self.video_file)
                fps = cap.get(cv2.CAP_PROP_FPS)
                frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
                duration = frame_count / fps if fps > 0 else 0
                cap.release()
                
                messagebox.showinfo(
                    "Success",
                    f"Recording saved!\n\n"
                    f"File: {os.path.basename(self.video_file)}\n"
                    f"Size: {file_size:.2f} MB\n"
                    f"Duration: {duration:.1f} seconds\n"
                    f"FPS: {fps:.1f}\n"
                    f"Frames: {frame_count}"
                )
            except:
                messagebox.showinfo(
                    "Success",
                    f"Recording saved!\n\n"
                    f"File: {self.video_file}\n"
                    f"Size: {file_size:.2f} MB"
                )
        else:
            self.status_var.set("Recording failed")
            messagebox.showerror("Error", "Recording failed - no file was created")

def main():
    print("Creating main window...")
    root = tk.Tk()
    app = SimpleScreenRecorder(root)
    
    # Center window on screen
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f'{width}x{height}+{x}+{y}')
    
    print("Starting main loop...")
    print("=" * 50)
    print("Application should be visible now!")
    print("If not, check:")
    print("1. Taskbar for minimized window")
    print("2. Alt + Tab to switch windows")
    print("3. System tray")
    print("=" * 50)
    
    root.mainloop()
    print("Application closed.")

if __name__ == "__main__":
    main()