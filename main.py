#!/usr/bin/env python3
"""
YouTube Downloader with GUI
A graphical interface to download YouTube videos
"""

import os
import sys
import re
import threading
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext

try:
    from yt_dlp import YoutubeDL
except ImportError:
    print("Error: yt-dlp is not installed.")
    print("Install it using: pip install yt-dlp")
    sys.exit(1)


class YouTubeDownloaderGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("YouTube Downloader")
        self.root.geometry("700x600")
        self.root.resizable(True, True)
        
        # Default download path
        self.download_path = str(Path.home() / "Downloads")
        self.is_downloading = False
        
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the GUI interface."""
        # Main container with padding
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Title
        title_label = ttk.Label(
            main_frame, 
            text="YouTube Video Downloader", 
            font=("Arial", 16, "bold")
        )
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # URL Entry
        ttk.Label(main_frame, text="YouTube URL:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.url_entry = ttk.Entry(main_frame, width=50)
        self.url_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=5, pady=5)
        
        # Get Info Button
        self.info_btn = ttk.Button(main_frame, text="Get Info", command=self.get_video_info)
        self.info_btn.grid(row=1, column=2, padx=5, pady=5)
        
        # Video Info Display
        info_frame = ttk.LabelFrame(main_frame, text="Video Information", padding="10")
        info_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        info_frame.columnconfigure(1, weight=1)
        
        self.title_label = ttk.Label(info_frame, text="Title: -", wraplength=500)
        self.title_label.grid(row=0, column=0, columnspan=2, sticky=tk.W, pady=2)
        
        self.uploader_label = ttk.Label(info_frame, text="Uploader: -")
        self.uploader_label.grid(row=1, column=0, columnspan=2, sticky=tk.W, pady=2)
        
        self.duration_label = ttk.Label(info_frame, text="Duration: -")
        self.duration_label.grid(row=2, column=0, columnspan=2, sticky=tk.W, pady=2)
        
        # Download Options
        options_frame = ttk.LabelFrame(main_frame, text="Download Options", padding="10")
        options_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        options_frame.columnconfigure(1, weight=1)
        
        # Download Type
        ttk.Label(options_frame, text="Type:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.download_type = tk.StringVar(value="video")
        type_frame = ttk.Frame(options_frame)
        type_frame.grid(row=0, column=1, sticky=tk.W, pady=5)
        ttk.Radiobutton(type_frame, text="Video", variable=self.download_type, 
                       value="video", command=self.update_quality_options).pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(type_frame, text="Audio Only", variable=self.download_type, 
                       value="audio", command=self.update_quality_options).pack(side=tk.LEFT, padx=5)
        
        # Quality Selection
        ttk.Label(options_frame, text="Quality:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.quality_var = tk.StringVar(value="best")
        self.quality_combo = ttk.Combobox(options_frame, textvariable=self.quality_var, 
                                         state="readonly", width=20)
        self.quality_combo['values'] = ("Best Quality", "1080p", "720p", "480p", "360p")
        self.quality_combo.current(0)
        self.quality_combo.grid(row=1, column=1, sticky=tk.W, pady=5)
        
        # Format Selection
        ttk.Label(options_frame, text="Format:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.format_var = tk.StringVar(value="mp4")
        self.format_combo = ttk.Combobox(options_frame, textvariable=self.format_var, 
                                        state="readonly", width=20)
        self.format_combo['values'] = ("mp4", "webm")
        self.format_combo.current(0)
        self.format_combo.grid(row=2, column=1, sticky=tk.W, pady=5)
        
        # Download Location
        ttk.Label(options_frame, text="Save to:").grid(row=3, column=0, sticky=tk.W, pady=5)
        location_frame = ttk.Frame(options_frame)
        location_frame.grid(row=3, column=1, sticky=(tk.W, tk.E), pady=5)
        location_frame.columnconfigure(0, weight=1)
        
        self.location_entry = ttk.Entry(location_frame)
        self.location_entry.insert(0, self.download_path)
        self.location_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        
        browse_btn = ttk.Button(location_frame, text="Browse...", command=self.browse_location)
        browse_btn.grid(row=0, column=1)
        
        # Progress Bar
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(
            main_frame, 
            variable=self.progress_var, 
            maximum=100,
            mode='determinate'
        )
        self.progress_bar.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        
        # Status Label
        self.status_label = ttk.Label(main_frame, text="Ready", foreground="blue")
        self.status_label.grid(row=5, column=0, columnspan=3, pady=5)
        
        # Download Button
        self.download_btn = ttk.Button(
            main_frame, 
            text="Download", 
            command=self.start_download,
            style="Accent.TButton"
        )
        self.download_btn.grid(row=6, column=0, columnspan=3, pady=10)
        
        # Log/Console Output
        log_frame = ttk.LabelFrame(main_frame, text="Log", padding="5")
        log_frame.grid(row=7, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=8, state='disabled', wrap=tk.WORD)
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights for resizing
        main_frame.rowconfigure(7, weight=1)
        
    def update_quality_options(self):
        """Update quality options based on download type."""
        if self.download_type.get() == "audio":
            self.quality_combo['values'] = ("High (320kbps)", "Medium (192kbps)", "Low (128kbps)")
            self.format_combo['values'] = ("mp3", "m4a", "wav")
            self.quality_combo.current(0)
            self.format_combo.current(0)
        else:
            self.quality_combo['values'] = ("Best Quality", "1080p", "720p", "480p", "360p")
            self.format_combo['values'] = ("mp4", "webm")
            self.quality_combo.current(0)
            self.format_combo.current(0)
    
    def browse_location(self):
        """Open folder browser dialog."""
        folder = filedialog.askdirectory(initialdir=self.download_path)
        if folder:
            self.download_path = folder
            self.location_entry.delete(0, tk.END)
            self.location_entry.insert(0, folder)
            self.log_message(f"Download location set to: {folder}")
    
    def log_message(self, message):
        """Add message to log window."""
        self.log_text.configure(state='normal')
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.log_text.configure(state='disabled')
    
    def validate_url(self, url):
        """Validate if the URL is a valid YouTube URL."""
        youtube_regex = (
            r'(https?://)?(www\.)?'
            r'(youtube|youtu|youtube-nocookie)\.(com|be)/'
            r'(watch\?v=|embed/|v/|.+\?v=)?([^&=%\?]{11})'
        )
        return bool(re.match(youtube_regex, url))
    
    def get_video_info(self):
        """Fetch and display video information."""
        url = self.url_entry.get().strip()
        
        if not url:
            messagebox.showwarning("No URL", "Please enter a YouTube URL")
            return
        
        if not self.validate_url(url):
            messagebox.showerror("Invalid URL", "Please enter a valid YouTube URL")
            return
        
        self.info_btn.configure(state='disabled')
        self.status_label.configure(text="Fetching video info...", foreground="blue")
        self.log_message("Fetching video information...")
        
        def fetch_info():
            ydl_opts = {'quiet': True, 'no_warnings': True}
            
            try:
                with YoutubeDL(ydl_opts) as ydl:
                    info = ydl.extract_info(url, download=False)
                    
                    title = info.get('title', 'Unknown')
                    uploader = info.get('uploader', 'Unknown')
                    duration = info.get('duration', 0)
                    
                    # Extract format information with file sizes
                    formats = info.get('formats', [])
                    format_sizes = self.extract_format_sizes(formats)
                    
                    # Update UI in main thread
                    self.root.after(0, self.update_video_info, title, uploader, duration, format_sizes)
                    
            except Exception as e:
                self.root.after(0, self.show_error, f"Error fetching info: {str(e)}")
            finally:
                self.root.after(0, lambda: self.info_btn.configure(state='normal'))
        
        threading.Thread(target=fetch_info, daemon=True).start()
    
    def extract_format_sizes(self, formats):
        """Extract file sizes for different resolutions."""
        size_map = {}
        
        # Common resolutions to look for
        resolutions = ['1080', '720', '480', '360']
        
        for fmt in formats:
            height = fmt.get('height')
            filesize = fmt.get('filesize') or fmt.get('filesize_approx', 0)
            
            if height and filesize:
                height_str = str(height)
                # Keep the largest file size for each resolution
                if height_str in resolutions:
                    if height_str not in size_map or filesize > size_map[height_str]:
                        size_map[height_str] = filesize
        
        return size_map
    
    def format_bytes(self, bytes_size):
        """Convert bytes to human-readable format."""
        if bytes_size == 0:
            return "Unknown"
        
        for unit in ['B', 'KB', 'MB', 'GB']:
            if bytes_size < 1024.0:
                return f"{bytes_size:.1f} {unit}"
            bytes_size /= 1024.0
        return f"{bytes_size:.1f} TB"
    
    def update_video_info(self, title, uploader, duration, format_sizes=None):
        """Update video info labels."""
        self.title_label.configure(text=f"Title: {title}")
        self.uploader_label.configure(text=f"Uploader: {uploader}")
        self.duration_label.configure(text=f"Duration: {duration // 60}:{duration % 60:02d}")
        self.status_label.configure(text="Ready to download", foreground="green")
        self.log_message("Video information fetched successfully")
        
        # Update quality dropdown with file sizes
        if format_sizes and self.download_type.get() == "video":
            quality_options = []
            
            # Add "Best Quality" option
            best_size = max(format_sizes.values()) if format_sizes else 0
            if best_size > 0:
                quality_options.append(f"Best Quality ({self.format_bytes(best_size)})")
            else:
                quality_options.append("Best Quality")
            
            # Add resolution options with sizes
            for res in ['1080', '720', '480', '360']:
                if res in format_sizes:
                    size_str = self.format_bytes(format_sizes[res])
                    quality_options.append(f"{res}p ({size_str})")
                else:
                    quality_options.append(f"{res}p")
            
            self.quality_combo['values'] = quality_options
            self.quality_combo.current(0)
            
            # Log available formats
            self.log_message("Available formats:")
            for res, size in sorted(format_sizes.items(), key=lambda x: int(x[0]), reverse=True):
                self.log_message(f"  {res}p: {self.format_bytes(size)}")
    
    def show_error(self, message):
        """Show error message."""
        messagebox.showerror("Error", message)
        self.status_label.configure(text="Error occurred", foreground="red")
        self.log_message(f"ERROR: {message}")
    
    def start_download(self):
        """Start the download process."""
        if self.is_downloading:
            messagebox.showwarning("Download in Progress", "A download is already in progress")
            return
        
        url = self.url_entry.get().strip()
        
        if not url:
            messagebox.showwarning("No URL", "Please enter a YouTube URL")
            return
        
        if not self.validate_url(url):
            messagebox.showerror("Invalid URL", "Please enter a valid YouTube URL")
            return
        
        self.download_path = self.location_entry.get()
        
        if not os.path.exists(self.download_path):
            messagebox.showerror("Invalid Path", "The download path does not exist")
            return
        
        self.is_downloading = True
        self.download_btn.configure(state='disabled')
        self.progress_var.set(0)
        self.status_label.configure(text="Downloading...", foreground="blue")
        
        # Start download in separate thread
        download_thread = threading.Thread(target=self.download_video, args=(url,), daemon=True)
        download_thread.start()
    
    def download_video(self, url):
        """Download video in separate thread."""
        try:
            download_type = self.download_type.get()
            quality = self.quality_var.get()
            format_type = self.format_var.get()
            
            # Map quality selections
            quality_map = {
                "Best Quality": "best",
                "1080p": "1080",
                "720p": "720",
                "480p": "480",
                "360p": "360",
                "High (320kbps)": "320",
                "Medium (192kbps)": "192",
                "Low (128kbps)": "128"
            }
            
            # Extract quality value (handle sizes in parentheses)
            quality_text = quality
            if '(' in quality_text:
                quality_text = quality_text.split('(')[0].strip()
            
            quality_value = quality_map.get(quality_text, "best")
            
            if download_type == "audio":
                self.download_audio_file(url, format_type, quality_value)
            else:
                self.download_video_file(url, format_type, quality_value)
                
        except Exception as e:
            self.root.after(0, self.show_error, str(e))
        finally:
            self.is_downloading = False
            self.root.after(0, lambda: self.download_btn.configure(state='normal'))
    
    def download_video_file(self, url, format_type, quality):
        """Download video file."""
        self.root.after(0, self.log_message, f"Starting video download ({quality}, {format_type})...")
        
        ydl_opts = {
            'format': f'best[ext={format_type}]/best',
            'outtmpl': os.path.join(self.download_path, '%(title)s.%(ext)s'),
            'progress_hooks': [self.progress_hook],
            'merge_output_format': format_type,
        }
        
        if quality != "best" and quality.isdigit():
            ydl_opts['format'] = f'best[height<={quality}][ext={format_type}]/best[height<={quality}]/best'
        
        try:
            with YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            
            self.root.after(0, self.download_complete, "Video downloaded successfully!")
            
        except Exception as e:
            self.root.after(0, self.show_error, f"Download failed: {str(e)}")
    
    def download_audio_file(self, url, format_type, quality):
        """Download audio file."""
        self.root.after(0, self.log_message, f"Starting audio download ({format_type})...")
        
        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': os.path.join(self.download_path, '%(title)s.%(ext)s'),
            'progress_hooks': [self.progress_hook],
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': format_type,
                'preferredquality': quality,
            }],
        }
        
        try:
            with YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            
            self.root.after(0, self.download_complete, "Audio downloaded successfully!")
            
        except Exception as e:
            self.root.after(0, self.show_error, f"Download failed: {str(e)}")
    
    def progress_hook(self, d):
        """Update progress bar."""
        if d['status'] == 'downloading':
            try:
                downloaded = d.get('downloaded_bytes', 0)
                total = d.get('total_bytes') or d.get('total_bytes_estimate', 0)
                
                if total > 0:
                    percent = (downloaded / total) * 100
                    self.root.after(0, self.progress_var.set, percent)
                    
                speed = d.get('speed', 0)
                if speed:
                    speed_mb = speed / (1024 * 1024)
                    status_text = f"Downloading... {percent:.1f}% @ {speed_mb:.2f} MB/s"
                    self.root.after(0, self.status_label.configure, {'text': status_text})
            except:
                pass
                
        elif d['status'] == 'finished':
            self.root.after(0, self.progress_var.set, 100)
            self.root.after(0, self.status_label.configure, {'text': 'Processing...', 'foreground': 'blue'})
            self.root.after(0, self.log_message, "Download finished, processing...")
    
    def download_complete(self, message):
        """Handle download completion."""
        self.status_label.configure(text=message, foreground="green")
        self.log_message(message)
        self.progress_var.set(100)
        messagebox.showinfo("Success", f"{message}\n\nSaved to: {self.download_path}")


def main():
    """Main function to run the GUI."""
    root = tk.Tk()
    app = YouTubeDownloaderGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()