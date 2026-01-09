# DN-Downloader

A premium YouTube downloader web application powered by Python (FastAPI) and yt-dlp.

## Prerequisites

- **Python 3.8+** must be installed.
- (Optional) **FFmpeg** installed and added to PATH for MP3 conversion and 1080p+ video merging.
  - _Note: The app works without FFmpeg (max 720p video, m4a audio)._

## Installation

1.  Navigate to the project folder:

    ```powershell
    cd py_downloader
    ```

2.  Install dependencies:
    ```powershell
    pip install -r requirements.txt
    ```

## How to Run

1.  Start the server:

    ```powershell
    python -m uvicorn main:app --host 0.0.0.0 --port 8000
    ```

2.  Open your browser and visit:
    [http://127.0.0.1:8000](http://127.0.0.1:8000)

## Features

- **Video Mode**: Downloads MP4 (auto-fallback to 720p if no FFmpeg).
- **Audio Mode**: Downloads MP3 (auto-fallback to m4a if no FFmpeg).
- **Premium UI**: Dark theme, animations, and responsive layout.
