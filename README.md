# 🎬 YouTube Downloader

A simple and powerful graphical interface application built with **Python** and **Tkinter** for downloading YouTube videos and audio. This application utilizes the robust **`yt-dlp`** library for handling all the heavy lifting of media fetching and processing.



---

## ✨ Features

* **GUI Interface:** Easy-to-use graphical user interface built with **Tkinter**.
* **Video & Audio Download:** Choose to download the full **video** or **audio only** (MP3, M4A, WAV).
* **Quality Selection:** Select video quality (**1080p, 720p**, etc.) or audio bitrate (**320kbps, 192kbps**, etc.).
* **Format Choice:** Select output format (**MP4, WebM** for video; **MP3, M4A, WAV** for audio).
* **Progress Tracking:** Real-time **progress bar** and **status updates**.
* **Info Fetching:** Get video **title, uploader, and duration** before downloading.
* **Download Location:** Easily browse and set the save destination.
* **Multi-threaded:** Downloading runs in a separate thread to keep the GUI responsive.

---
## 🖼️ Screenshot
<!-- <img width="881" height="793" alt="screenshot" src="https://github.com/user-attachments/assets/0369b327-98f9-445d-8205-16bc42424e04" /> -->
<img width="500" height="600" alt="screenshot" src="https://github.com/user-attachments/assets/0369b327-98f9-445d-8205-16bc42424e04" />


---

## ⚙️ Requirements

This application requires **Python 3.x** and the following libraries:

* **`tkinter`**: Standard Python GUI library (usually included with Python installation).
* **`yt-dlp`**: The primary media downloading engine.
* **`ffmpeg` or `libav`**: Required by `yt-dlp` for format conversion and merging, especially for audio downloads. You must install this separately on your system.

---

## 🚀 Installation

### 1. Install Dependencies

You'll need `yt-dlp` and optionally `ffmpeg` for advanced audio/video processing.

```bash
# Install yt-dlp
pip install yt-dlp

# Install ffmpeg/libav on your system
# (e.g., on Ubuntu/Debian: sudo apt install ffmpeg)
# (e.g., on macOS via Homebrew: brew install ffmpeg)
# (e.g., on Windows, download from ffmpeg.org and add to PATH)
```

### 2. Clone the Repository
Clone this repository and navigate to the project directory. Replace `YourUsername/youtube-downloader.git` with the correct path to your repository on GitHub.

```Bash

git clone https://github.com/YourUsername/youtube-downloader.git
cd youtube-downloader
```

---
## 💻 Usage
Run the Python script directly to launch the GUI application:

```Bash
python3 youtube_downloader.py
```

Steps:
* **Enter URL:** Paste the YouTube video URL into the "YouTube URL" field.

* **Get Info:** Click the "Get Info" button to fetch and display the video details (Title, Uploader, Duration) and populate the quality options with estimated file sizes.

* **Select Options:** Choose the Type (Video or Audio Only), Quality, and Format you prefer.

* **Set Location:** Optionally, click "Browse..." to change the save location.

* **Download:** Click the "Download" button to start the process.

The Progress Bar will update in real-time, and status messages will appear in the Log section.
