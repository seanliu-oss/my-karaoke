# Web-Based Karaoke System 🎤

A modern web-based karaoke application that allows users to search YouTube videos, queue songs, and play them with video controls. Features mobile QR code scanning for easy song addition and real-time queue updates.

## Features

- 🎵 YouTube video search and download (720p quality)
- 📱 Mobile-friendly search interface with QR code access
- 🎬 Video playback with controls (previous, pause/play, next)
- 📋 Real-time queue management with WebSocket updates
- 💾 SQLite database for fast metadata queries
- 🎨 Modern, beautiful UI with gradient backgrounds and smooth animations
- ⚡ Automatic video download and caching

## Prerequisites

- uv (Python package manager)
  - winget install --id=astral-sh.uv  -e
- Windows OS (configured for Edge browser auto-launch)
- Git
  - winget install --id Git.Git -e --source winget
- ffmpeg
  - winget install ffmpeg
## Installation

1. Clone the repository:
```bash
git clone https://github.com/seanliu-oss/my-karaoke.git
cd my-karaoke
```

2. Install dependencies:
```bash
uv sync
```

## Usage

1. Start the application:
```bash
uv run python main.py
```

2. The application will:
   - Start the web server on port 28080
   - Automatically open Edge browser to http://localhost:28080
   - Display the home page with QR code and video player

3. To add songs:
   - Scan the QR code with your phone
   - Search for songs on the mobile search page
   - Click "Add" to queue songs
   - Songs will automatically download and play

## Testing

Run the test suite:
```bash
uv run pytest
```

## Technology Stack

- **Backend**: Flask, Flask-SocketIO
- **Frontend**: HTML, CSS, JavaScript (Vanilla)
- **Video Download**: yt-dlp
- **Database**: SQLite
- **WebSocket**: Socket.IO with eventlet
- **Testing**: pytest
