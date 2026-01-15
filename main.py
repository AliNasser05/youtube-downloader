"""
YouTube Video Downloader - Pure Python Desktop App
Requirements: PyQt5, yt-dlp, requests

Install with:
pip install PyQt5 yt-dlp requests
"""

import sys
import os
import subprocess
import json
import requests
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QLineEdit, QPushButton, 
                             QComboBox, QProgressBar, QFileDialog, QMessageBox,
                             QGroupBox, QGridLayout, QSpinBox)
from PyQt5.QtCore import QThread, pyqtSignal, Qt
from PyQt5.QtGui import QPixmap, QFont
import yt_dlp


class VideoInfoThread(QThread):
    """Thread for fetching video information"""
    finished = pyqtSignal(dict)
    error = pyqtSignal(str)

    def __init__(self, url):
        super().__init__()
        self.url = url

    def run(self):
        try:
            ydl_opts = {
                'quiet': True,
                'no_warnings': True,
                'skip_download': True,
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(self.url, download=False)
                
                # Get available formats with video - prefer formats with both video and audio
                formats = []
                seen_heights = set()
                
                # First, collect all formats with their sizes
                all_formats = {}
                for f in info.get('formats', []):
                    height = f.get('height')
                    if height and height not in all_formats:
                        # Try multiple ways to get file size
                        filesize = (f.get('filesize') or 
                                  f.get('filesize_approx') or 
                                  0)
                        
                        # Estimate size based on bitrate if filesize not available
                        if filesize == 0 and f.get('tbr') and info.get('duration'):
                            # tbr is in kbps, duration in seconds
                            estimated_size = (f.get('tbr') * 1000 * info.get('duration')) / 8
                            filesize = int(estimated_size)
                        
                        all_formats[height] = {
                            'quality': f"{height}p",
                            'height': height,
                            'size_mb': round(filesize / (1024 * 1024), 1) if filesize else 0,
                            'format_id': f.get('format_id'),
                            'has_audio': f.get('acodec') != 'none'
                        }
                
                # Convert to list and sort
                formats = sorted(all_formats.values(), key=lambda x: x['height'], reverse=True)
                
                # If sizes are still 0, estimate based on quality ratios
                if formats and formats[0]['size_mb'] > 0:
                    base_size = formats[0]['size_mb']
                    base_height = formats[0]['height']
                    
                    for fmt in formats:
                        if fmt['size_mb'] == 0:
                            # Rough estimation: size scales with resolution squared
                            ratio = (fmt['height'] / base_height) ** 1.5
                            fmt['size_mb'] = round(base_size * ratio, 1)
                
                result = {
                    'title': info.get('title', 'Unknown'),
                    'channel': info.get('uploader', 'Unknown'),
                    'duration': info.get('duration', 0),
                    'thumbnail': info.get('thumbnail', ''),
                    'formats': formats
                }
                
                self.finished.emit(result)
                
        except Exception as e:
            self.error.emit(f"Error loading video: {str(e)}")


class DownloadThread(QThread):
    """Thread for downloading video"""
    progress = pyqtSignal(float)
    finished = pyqtSignal(str)
    error = pyqtSignal(str)
    status = pyqtSignal(str)

    def __init__(self, url, quality, start_time, end_time, save_path, video_title):
        super().__init__()
        self.url = url
        self.quality = quality
        self.start_time = start_time
        self.end_time = end_time
        self.save_path = save_path
        self.video_title = video_title

    def progress_hook(self, d):
        if d['status'] == 'downloading':
            # Try to get percentage from multiple sources
            percent = 0
            
            if 'downloaded_bytes' in d and 'total_bytes' in d and d['total_bytes'] > 0:
                percent = (d['downloaded_bytes'] / d['total_bytes']) * 100
            elif 'downloaded_bytes' in d and 'total_bytes_estimate' in d and d['total_bytes_estimate'] > 0:
                percent = (d['downloaded_bytes'] / d['total_bytes_estimate']) * 100
            elif '_percent_str' in d:
                try:
                    percent_str = d['_percent_str'].strip().replace('%', '')
                    percent = float(percent_str)
                except:
                    pass
            
            if percent > 0:
                self.progress.emit(min(percent, 100))
                
            # Emit status message
            if 'speed' in d and 'eta' in d:
                speed = d.get('speed', 0)
                eta = d.get('eta', 0)
                if speed and eta:
                    speed_mb = speed / (1024 * 1024)
                    self.status.emit(f"Speed: {speed_mb:.1f} MB/s | ETA: {eta}s")
                    
        elif d['status'] == 'finished':
            self.progress.emit(100)
            self.status.emit("Processing... (merging audio/video)")

    def run(self):
        try:
            # Sanitize filename
            safe_title = "".join(c for c in self.video_title if c.isalnum() or c in (' ', '-', '_')).strip()
            safe_title = safe_title[:50]  # Limit length
            output_file = os.path.join(self.save_path, f"{safe_title}.mp4")
            
            ydl_opts = {
                'format': f'bestvideo[height<={self.quality}]+bestaudio/best[height<={self.quality}]',
                'outtmpl': output_file,
                'progress_hooks': [self.progress_hook],
                'merge_output_format': 'mp4',
                'quiet': False,
                'no_warnings': False,
            }
            
            # Add time range if not full video
            if self.start_time > 0 or self.end_time > 0:
                ydl_opts['download_ranges'] = yt_dlp.utils.download_range_func(
                    None, [(self.start_time, self.end_time)]
                )
                ydl_opts['force_keyframes_at_cuts'] = True
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([self.url])
            
            self.finished.emit(output_file)
            
        except Exception as e:
            self.error.emit(f"Download error: {str(e)}")


class YouTubeDownloader(QMainWindow):
    def __init__(self):
        super().__init__()
        self.video_data = None
        self.start_time = 0
        self.end_time = 0
        self.save_path = ""
        self.thumbnail_data = None
        
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle('YouTube Video Downloader')
        self.setGeometry(100, 100, 900, 700)
        self.setStyleSheet("""
            QMainWindow {
                background-color: #1a1a2e;
            }
            QWidget {
                background-color: #1a1a2e;
                color: #ffffff;
                font-size: 13px;
            }
            QLineEdit {
                padding: 10px;
                background-color: #2d2d44;
                border: 2px solid #3d3d5c;
                border-radius: 8px;
                color: #ffffff;
            }
            QLineEdit:focus {
                border: 2px solid #ff4757;
            }
            QPushButton {
                padding: 10px 20px;
                background-color: #ff4757;
                border: none;
                border-radius: 8px;
                color: #ffffff;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #ff6b81;
            }
            QPushButton:disabled {
                background-color: #555555;
            }
            QGroupBox {
                border: 2px solid #3d3d5c;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 10px;
                font-weight: bold;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
            QComboBox {
                padding: 8px;
                background-color: #2d2d44;
                border: 2px solid #3d3d5c;
                border-radius: 8px;
            }
            QComboBox:hover {
                border: 2px solid #ff4757;
            }
            QComboBox::drop-down {
                border: none;
            }
            QSpinBox {
                padding: 8px;
                background-color: #2d2d44;
                border: 2px solid #3d3d5c;
                border-radius: 8px;
            }
            QProgressBar {
                border: 2px solid #3d3d5c;
                border-radius: 8px;
                text-align: center;
                background-color: #2d2d44;
            }
            QProgressBar::chunk {
                background-color: #ff4757;
                border-radius: 6px;
            }
            QLabel {
                color: #ffffff;
            }
        """)

        # Main widget and layout
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        layout = QVBoxLayout()
        layout.setSpacing(15)
        main_widget.setLayout(layout)

        # Title
        title = QLabel('YouTube Video Downloader')
        title.setFont(QFont('Arial', 24, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        # URL Input
        url_layout = QHBoxLayout()
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText('Enter YouTube URL...')
        self.load_btn = QPushButton('Load Video')
        self.load_btn.clicked.connect(self.load_video)
        url_layout.addWidget(self.url_input, 4)
        url_layout.addWidget(self.load_btn, 1)
        layout.addLayout(url_layout)

        # Video Info Group
        self.info_group = QGroupBox('Video Information')
        self.info_group.setVisible(False)
        info_layout = QHBoxLayout()
        
        self.thumbnail_label = QLabel()
        self.thumbnail_label.setFixedSize(240, 135)
        self.thumbnail_label.setStyleSheet("border: 2px solid #3d3d5c; border-radius: 8px;")
        info_layout.addWidget(self.thumbnail_label)
        
        details_layout = QVBoxLayout()
        self.title_label = QLabel()
        self.title_label.setWordWrap(True)
        self.title_label.setFont(QFont('Arial', 12, QFont.Bold))
        self.channel_label = QLabel()
        self.duration_label = QLabel()
        details_layout.addWidget(self.title_label)
        details_layout.addWidget(self.channel_label)
        details_layout.addWidget(self.duration_label)
        details_layout.addStretch()
        
        info_layout.addLayout(details_layout, 1)
        self.info_group.setLayout(info_layout)
        layout.addWidget(self.info_group)

        # Time Range Group
        self.time_group = QGroupBox('Download Range')
        self.time_group.setVisible(False)
        time_layout = QGridLayout()
        
        # Start time
        time_layout.addWidget(QLabel('Start Time (seconds):'), 0, 0)
        self.start_spin = QSpinBox()
        self.start_spin.setMaximum(99999)
        self.start_spin.valueChanged.connect(self.update_time_range)
        time_layout.addWidget(self.start_spin, 0, 1)
        
        start_btn_layout = QHBoxLayout()
        self.start_back_btn = QPushButton('-5s')
        self.start_back_btn.clicked.connect(lambda: self.adjust_time('start', -5))
        self.start_forward_btn = QPushButton('+5s')
        self.start_forward_btn.clicked.connect(lambda: self.adjust_time('start', 5))
        start_btn_layout.addWidget(self.start_back_btn)
        start_btn_layout.addWidget(self.start_forward_btn)
        time_layout.addLayout(start_btn_layout, 0, 2)
        
        # End time
        time_layout.addWidget(QLabel('End Time (seconds):'), 1, 0)
        self.end_spin = QSpinBox()
        self.end_spin.setMaximum(99999)
        self.end_spin.valueChanged.connect(self.update_time_range)
        time_layout.addWidget(self.end_spin, 1, 1)
        
        end_btn_layout = QHBoxLayout()
        self.end_back_btn = QPushButton('-5s')
        self.end_back_btn.clicked.connect(lambda: self.adjust_time('end', -5))
        self.end_forward_btn = QPushButton('+5s')
        self.end_forward_btn.clicked.connect(lambda: self.adjust_time('end', 5))
        end_btn_layout.addWidget(self.end_back_btn)
        end_btn_layout.addWidget(self.end_forward_btn)
        time_layout.addLayout(end_btn_layout, 1, 2)
        
        # Time display
        self.time_display = QLabel()
        time_layout.addWidget(self.time_display, 2, 0, 1, 3)
        
        self.time_group.setLayout(time_layout)
        layout.addWidget(self.time_group)

        # Resolution Group
        self.resolution_group = QGroupBox('Select Resolution')
        self.resolution_group.setVisible(False)
        res_layout = QVBoxLayout()
        
        res_select_layout = QHBoxLayout()
        res_select_layout.addWidget(QLabel('Quality:'))
        self.resolution_combo = QComboBox()
        self.resolution_combo.currentIndexChanged.connect(self.update_estimated_size)
        res_select_layout.addWidget(self.resolution_combo, 1)
        res_layout.addLayout(res_select_layout)
        
        self.size_label = QLabel('Estimated size: 0 MB')
        res_layout.addWidget(self.size_label)
        
        self.resolution_group.setLayout(res_layout)
        layout.addWidget(self.resolution_group)

        # Save Location Group
        self.save_group = QGroupBox('Save Location')
        self.save_group.setVisible(False)
        save_layout = QHBoxLayout()
        
        self.save_path_input = QLineEdit()
        self.save_path_input.setReadOnly(True)
        self.save_path_input.setPlaceholderText('Click Browse to select folder...')
        self.browse_btn = QPushButton('Browse')
        self.browse_btn.clicked.connect(self.browse_folder)
        
        save_layout.addWidget(self.save_path_input, 4)
        save_layout.addWidget(self.browse_btn, 1)
        self.save_group.setLayout(save_layout)
        layout.addWidget(self.save_group)

        # Progress Bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setFormat("%p%")
        layout.addWidget(self.progress_bar)
        
        # Status Label
        self.status_label = QLabel()
        self.status_label.setVisible(False)
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet("color: #a0a0a0; font-size: 12px;")
        layout.addWidget(self.status_label)

        # Download Button
        self.download_btn = QPushButton('Start Download')
        self.download_btn.setVisible(False)
        self.download_btn.clicked.connect(self.start_download)
        self.download_btn.setMinimumHeight(50)
        layout.addWidget(self.download_btn)

        layout.addStretch()

    def format_time(self, seconds):
        mins = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{mins}:{secs:02d}"

    def load_video(self):
        url = self.url_input.text().strip()
        if not url:
            QMessageBox.warning(self, 'Error', 'Please enter a valid YouTube URL')
            return

        self.load_btn.setEnabled(False)
        self.load_btn.setText('Loading...')
        
        self.video_thread = VideoInfoThread(url)
        self.video_thread.finished.connect(self.on_video_loaded)
        self.video_thread.error.connect(self.on_video_error)
        self.video_thread.start()

    def on_video_loaded(self, data):
        self.video_data = data
        self.load_btn.setEnabled(True)
        self.load_btn.setText('Load Video')
        
        # Update UI
        self.title_label.setText(data['title'])
        self.channel_label.setText(f"Channel: {data['channel']}")
        self.duration_label.setText(f"Duration: {self.format_time(data['duration'])}")
        
        # Load thumbnail
        if data['thumbnail']:
            try:
                response = requests.get(data['thumbnail'])
                pixmap = QPixmap()
                pixmap.loadFromData(response.content)
                self.thumbnail_label.setPixmap(pixmap.scaled(240, 135, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            except:
                pass
        
        # Set time range
        self.start_time = 0
        self.end_time = data['duration']
        self.start_spin.setMaximum(data['duration'])
        self.end_spin.setMaximum(data['duration'])
        self.start_spin.setValue(0)
        self.end_spin.setValue(data['duration'])
        
        # Populate resolutions
        self.resolution_combo.clear()
        for fmt in data['formats']:
            size_text = f" (~{fmt['size_mb']} MB)" if fmt['size_mb'] > 0 else ""
            self.resolution_combo.addItem(f"{fmt['quality']}{size_text}", fmt['height'])
        
        # Show all groups
        self.info_group.setVisible(True)
        self.time_group.setVisible(True)
        self.resolution_group.setVisible(True)
        self.save_group.setVisible(True)
        self.download_btn.setVisible(True)
        
        self.update_time_range()

    def on_video_error(self, error):
        self.load_btn.setEnabled(True)
        self.load_btn.setText('Load Video')
        QMessageBox.critical(self, 'Error', error)

    def adjust_time(self, which, delta):
        if which == 'start':
            new_val = max(0, min(self.start_spin.value() + delta, self.end_spin.value() - 1))
            self.start_spin.setValue(new_val)
        else:
            new_val = max(self.start_spin.value() + 1, min(self.end_spin.value() + delta, self.video_data['duration']))
            self.end_spin.setValue(new_val)

    def update_time_range(self):
        self.start_time = self.start_spin.value()
        self.end_time = self.end_spin.value()
        
        if self.video_data:
            duration = self.end_time - self.start_time
            self.time_display.setText(
                f"Selected range: {self.format_time(self.start_time)} to {self.format_time(self.end_time)} "
                f"(Duration: {self.format_time(duration)})"
            )
        
        self.update_estimated_size()

    def update_estimated_size(self):
        if not self.video_data:
            return
        
        current_index = self.resolution_combo.currentIndex()
        if current_index < 0:
            return
        
        fmt = self.video_data['formats'][current_index]
        if fmt['size_mb'] > 0:
            ratio = (self.end_time - self.start_time) / self.video_data['duration']
            estimated = round(fmt['size_mb'] * ratio, 1)
            self.size_label.setText(f"Estimated size: {estimated} MB")
        else:
            self.size_label.setText("Estimated size: Unknown")

    def browse_folder(self):
        folder = QFileDialog.getExistingDirectory(self, 'Select Download Folder')
        if folder:
            self.save_path = folder
            self.save_path_input.setText(folder)

    def start_download(self):
        if not self.save_path:
            QMessageBox.warning(self, 'Error', 'Please select a save location')
            return
        
        quality = self.resolution_combo.currentData()
        
        self.download_btn.setEnabled(False)
        self.download_btn.setText('Downloading...')
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        self.status_label.setVisible(True)
        self.status_label.setText('Starting download...')
        
        self.download_thread = DownloadThread(
            self.url_input.text().strip(),
            quality,
            self.start_time,
            self.end_time,
            self.save_path,
            self.video_data['title']
        )
        self.download_thread.progress.connect(self.on_download_progress)
        self.download_thread.status.connect(self.on_download_status)
        self.download_thread.finished.connect(self.on_download_finished)
        self.download_thread.error.connect(self.on_download_error)
        self.download_thread.start()

    def on_download_progress(self, percent):
        self.progress_bar.setValue(int(percent))

    def on_download_status(self, status):
        self.status_label.setText(status)

    def on_download_finished(self, filepath):
        self.download_btn.setEnabled(True)
        self.download_btn.setText('Start Download')
        self.progress_bar.setValue(100)
        self.status_label.setText('Download complete!')
        QMessageBox.information(self, 'Success', f'Video downloaded successfully!\n\nSaved to:\n{filepath}')

    def on_download_error(self, error):
        self.download_btn.setEnabled(True)
        self.download_btn.setText('Start Download')
        self.progress_bar.setVisible(False)
        self.status_label.setVisible(False)
        QMessageBox.critical(self, 'Error', error)


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = YouTubeDownloader()
    window.show()
    sys.exit(app.exec_())
