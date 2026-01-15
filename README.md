# YouTube Video Downloader

A modern desktop application for downloading YouTube videos with a dark-themed interface. Built with Python and PyQt5, this downloader offers precise control over video quality and download ranges.

## Features

- **Modern Dark UI**: Eye-friendly interface with smooth interactions and visual feedback
- **Video Preview**: Display video thumbnail, title, channel, and duration before downloading
- **Quality Selection**: Choose from available resolutions with estimated file sizes
- **Time Range Selection**: Download specific segments of videos instead of the entire content
- **Progress Tracking**: Real-time download progress with speed and ETA indicators
- **Smart Format Selection**: Automatically selects the best video and audio combination

## Screenshots

<img width="902" height="792" alt="screenshot" src="https://github.com/user-attachments/assets/4d42741b-ae1c-4d6d-97e1-f993670c1b71" />


## Requirements

- Python 3.7 or higher
- PyQt5
- yt-dlp
- requests

## Installation

1. **Clone or download this repository**

2. **Install required dependencies:**

```bash
pip install PyQt5 yt-dlp requests
```

## Usage

1. **Launch the application:**

```bash
python youtube_downloader.py
```

## Features in Detail

### Time Range Selection

- Set custom start and end times using spinboxes
- Quick adjustment buttons (±5 seconds) for fine-tuning
- Real-time display of selected duration
- Estimated file size updates based on selected range

### Quality Options

- Multiple resolution options from highest to lowest available
- Estimated file sizes displayed for each quality option
- Automatic merging of best video and audio streams

### Download Progress

- Real-time progress bar showing download percentage
- Download speed and estimated time remaining
- Status updates during processing and merging stages

## Technical Details

- **Threading**: Uses QThread for non-blocking video loading and downloading
- **Video Processing**: Powered by yt-dlp for robust YouTube video extraction
- **Format Selection**: Intelligently selects formats with both video and audio
- **File Naming**: Automatically sanitizes video titles for safe filenames

## Troubleshooting

### "Error loading video"
- Verify the YouTube URL is correct and accessible
- Check your internet connection
- Some videos may be region-restricted or age-restricted

### Download fails or stalls
- Ensure you have sufficient disk space
- Try selecting a different quality option
- Check if ffmpeg is installed (yt-dlp may need it for format merging)

### Missing ffmpeg
yt-dlp requires ffmpeg for merging video and audio streams. Install it:

**Windows:**
- Download from [ffmpeg.org](https://ffmpeg.org/download.html)
- Add to system PATH

**macOS:**
```bash
brew install ffmpeg
```

**Linux:**
```bash
sudo apt install ffmpeg  # Debian/Ubuntu
sudo yum install ffmpeg  # Fedora/RHEL
```

## License

This project is provided as-is for educational purposes. Please respect YouTube's Terms of Service and copyright laws when downloading content.

## Disclaimer

This tool is intended for downloading videos you have permission to download. Users are responsible for ensuring their use complies with applicable laws and YouTube's Terms of Service.
