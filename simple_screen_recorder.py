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

class SimpleScreenRecorder:
    def __init__(self, root):
        self.root = root
        self.root.title("Simple Screen Recorder")
        self.root.geometry("600x500")
        
        self.is_recording = False
        self.is_paused = False
        
        self.setup_ui()
    
    def setup_ui(self):
        # Title
        tk.Label(
            self.root,
            text="🎥 Simple Screen Recorder",
            font=("Arial", 20, "bold"),
            pady=20
        ).pack()
        
        # Preview
        self.preview_label = tk.Label(self.root, bg="black")
        self.preview_label.pack(pady=10)
        
        # Controls Frame
        controls_frame = tk.Frame(self.root)
        controls_frame.pack(pady=20)
        
        # Record Button
        self.record_btn = tk.Button(
            controls_frame,
            text="⏺️ Start Recording",
            command=self.toggle_recording,
            font=("Arial", 14),
            bg="red",
            fg="white",
            width=15
        )
        self.record_btn.pack(side="left", padx=5)
        
        # Pause Button
        self.pause_btn = tk.Button(
            controls_frame,
            text="⏸️ Pause",
            command=self.toggle_pause,
            font=("Arial", 14),
            bg="orange",
            fg="white",
            width=15,
            state="disabled"
        )
        self.pause_btn.pack(side="left", padx=5)
        
        # Settings Frame
        settings_frame = tk.LabelFrame(self.root, text="Settings", padx=10, pady=10)
        settings_frame.pack(pady=10, fill="x", padx=20)
        
        # FPS
        tk.Label(settings_frame, text="FPS:").grid(row=0, column=0, sticky="w")
        self.fps_var = tk.IntVar(value=30)
        tk.Spinbox(settings_frame, from_=1, to=60, textvariable=self.fps_var, width=10).grid(row=0, column=1, padx=5)
        
        # Output folder
        tk.Label(settings_frame, text="Save to:").grid(row=1, column=0, sticky="w")
        self.output_var = tk.StringVar(value="./recordings")
        tk.Entry(settings_frame, textvariable=self.output_var, width=40).grid(row=1, column=1, padx=5)
        
        tk.Button(
            settings_frame,
            text="Browse",
            command=self.browse_folder
        ).grid(row=1, column=2, padx=5)
        
        # Status
        self.status_var = tk.StringVar(value="Ready to record")
        tk.Label(
            self.root,
            textvariable=self.status_var,
            font=("Arial", 10)
        ).pack(pady=10)
        
        # Timer
        self.timer_var = tk.StringVar(value="00:00:00")
        tk.Label(
            self.root,
            textvariable=self.timer_var,
            font=("Courier", 18, "bold"),
            fg="blue"
        ).pack()
        
        # Start preview
        self.update_preview()
    
    def browse_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.output_var.set(folder)
    
    def update_preview(self):
        if not self.is_recording:
            try:
                screenshot = pyautogui.screenshot()
                screenshot.thumbnail((400, 225))
                img = ImageTk.PhotoImage(screenshot)
                self.preview_label.config(image=img)
                self.preview_label.image = img
            except:
                pass
        
        # Update timer
        if self.is_recording and not self.is_paused and hasattr(self, 'start_time'):
            elapsed = time.time() - self.start_time
            self.timer_var.set(time.strftime('%H:%M:%S', time.gmtime(elapsed)))
        
        self.root.after(200, self.update_preview)
    
    def toggle_recording(self):
        if not self.is_recording:
            self.start_recording()
        else:
            self.stop_recording()
    
    def toggle_pause(self):
        if self.is_paused:
            self.is_paused = False
            self.pause_btn.config(text="⏸️ Pause")
            self.status_var.set("Recording...")
        else:
            self.is_paused = True
            self.pause_btn.config(text="▶️ Resume")
            self.status_var.set("Paused")
    
    def start_recording(self):
        # Create output folder
        output_dir = self.output_var.get()
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        # Generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.video_file = os.path.join(output_dir, f"recording_{timestamp}.avi")
        
        self.is_recording = True
        self.is_paused = False
        self.start_time = time.time()
        
        # Update UI
        self.record_btn.config(text="⏹️ Stop", bg="darkred")
        self.pause_btn.config(state="normal")
        self.status_var.set("Recording...")
        
        # Start recording thread
        self.recording_thread = threading.Thread(target=self.record_screen)
        self.recording_thread.daemon = True
        self.recording_thread.start()
    
    def record_screen(self):
        screen_size = pyautogui.size()
        fps = self.fps_var.get()
        
        fourcc = cv2.VideoWriter_fourcc(*'XVID')
        video_writer = cv2.VideoWriter(self.video_file, fourcc, fps, screen_size)
        
        try:
            while self.is_recording:
                if not self.is_paused:
                    screenshot = pyautogui.screenshot()
                    frame = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
                    video_writer.write(frame)
                
                time.sleep(1.0 / fps)
        except Exception as e:
            print(f"Error: {e}")
        finally:
            video_writer.release()
    
    def stop_recording(self):
        self.is_recording = False
        
        # Update UI
        self.record_btn.config(text="⏺️ Start Recording", bg="red")
        self.pause_btn.config(state="disabled", text="⏸️ Pause")
        self.status_var.set(f"Saved: {os.path.basename(self.video_file)}")
        
        # Show completion message
        if os.path.exists(self.video_file):
            file_size = os.path.getsize(self.video_file) / (1024 * 1024)
            messagebox.showinfo(
                "Success",
                f"Recording saved!\n\n"
                f"File: {self.video_file}\n"
                f"Size: {file_size:.2f} MB"
            )

def main():
    root = tk.Tk()
    app = SimpleScreenRecorder(root)
    root.mainloop()

if __name__ == "__main__":
    main()