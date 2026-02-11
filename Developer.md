# Developer Documentation

## Application Overview

This is a web-based karaoke application that allows users to search for songs on YouTube, download them, and manage a playback queue. The system consists of a main display for the karaoke host and a mobile-friendly search interface for guests to add songs.

## Architecture

### Technology Stack

- **Backend**: Flask (Python web framework)
- **Database**: SQLite
- **Real-time Communication**: Flask-SocketIO (WebSocket)
- **Video Downloads**: yt-dlp
- **Frontend**: Vanilla JavaScript, HTML5, CSS3
- **Package Management**: uv

### Application Components

```
my-karaoke/
├── app/                      # Application package
│   ├── __init__.py          # Flask app factory, SocketIO initialization
│   ├── models.py            # Database models and operations
│   ├── queue.py             # Thread-safe queue management
│   ├── routes.py            # HTTP routes and API endpoints
│   ├── socketio_handlers.py # WebSocket event handlers
│   └── youtube.py           # YouTube search and download service
├── static/                   # Static assets
│   ├── css/
│   │   └── style.css        # Application styles
│   └── js/
│       ├── home.js          # Main display page JavaScript
│       └── search.js        # Search page JavaScript
├── templates/                # Jinja2 templates
│   ├── home.html            # Main karaoke display
│   └── search.html          # Mobile search interface
├── songs/                    # Downloaded video files
├── tests/                    # Test suite
├── main.py                  # Application entry point
└── pyproject.toml           # Project dependencies
```

## Core Components

### 1. Application Factory (`app/__init__.py`)

Creates and configures the Flask application with:
- Flask-SocketIO for real-time communication
- Flask-CORS for cross-origin requests
- Template and static folder configuration
- Database initialization

**Key Configuration:**
- `SONGS_DIR`: Directory for downloaded videos
- `DATABASE`: SQLite database path
- `SECRET_KEY`: Flask session encryption key
- `async_mode='threading'`: SocketIO async mode (changed from eventlet to avoid deprecation)

### 2. Database Layer (`app/models.py`)

**Database Schema:**
```sql
CREATE TABLE songs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    youtube_id TEXT UNIQUE NOT NULL,
    title TEXT NOT NULL,
    artist TEXT,
    duration INTEGER,
    thumbnail_url TEXT,
    file_path TEXT NOT NULL,
    download_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    metadata_json TEXT
)
```

**Song Model Methods:**
- `find_by_youtube_id(youtube_id)`: Check if song exists
- `create(...)`: Insert new song into database
- `get_by_id(song_id)`: Retrieve song by ID
- `get_all()`: Get all songs
- `delete(song_id)`: Remove song from database

### 3. Queue Management (`app/queue.py`)

Thread-safe queue implementation using `RLock` (reentrant lock) to prevent deadlocks.

**Queue Class:**
- Uses `threading.RLock` for thread safety (reentrant lock allows same thread to acquire multiple times)
- Maintains `songs` list and `current_index`
- Global instance: `song_queue`

**Methods:**
- `add(song_id)`: Add song to queue
- `remove(index)`: Remove song by index
- `next()`: Move to next song
- `previous()`: Move to previous song (stays at first if already there)
- `get_current()`: Get currently playing song
- `get_all()`: Get queue state
- `clear()`: Clear entire queue
- `is_empty()`: Check if queue is empty

**Important Note:** Changed from `Lock` to `RLock` because `next()` method calls `get_current()` while holding the lock, which would cause deadlock with non-reentrant locks.

### 4. YouTube Service (`app/youtube.py`)

Handles YouTube video search and download using yt-dlp.

**YouTubeService Class:**
- `search(query, max_results=10)`: Search YouTube videos
- `extract_video_id(url)`: Parse YouTube video ID from URL
- `download(youtube_url, output_dir)`: Download video in MP4 format

**Download Configuration:**
- Format: MP4 (video + audio merged)
- Quality: Best available up to 1080p
- Filename: `{youtube_id}.mp4`

### 5. Routes (`app/routes.py`)

**Web Pages:**
- `GET /` - Main karaoke display (home.html)
- `GET /search` - Mobile search interface (search.html)

**API Endpoints:**
- `GET /api/search?q={query}` - Search YouTube videos
- `GET /api/queue` - Get current queue state
- `POST /api/add` - Add song to queue (downloads if needed)
- `POST /api/queue/next` - Skip to next song
- `POST /api/queue/previous` - Go to previous song
- `GET /songs/{filename}` - Serve video files

**Background Download:**
When a new song is added:
1. Check if already downloaded (by youtube_id)
2. If exists: Add to queue immediately
3. If not: Start background thread with app context
4. Download video, save to database, add to queue
5. Emit `queue_updated` and `download_complete` events
6. Auto-play only if queue was empty (first song)

**Important:** Background download uses `app._get_current_object()` and `with app.app_context()` to maintain Flask context in thread.

### 6. WebSocket Handlers (`app/socketio_handlers.py`)

**Events from Client:**
- `connect` - New client connected, send current queue
- `disconnect` - Client disconnected
- `request_queue` - Client requests queue state

**Events to Client:**
- `queue_updated` - Queue state changed
- `now_playing` - New song started
- `download_complete` - Song download finished
- `download_error` - Download failed

### 7. Frontend - Main Display (`static/js/home.js`)

**Features:**
- QR code generation for search URL
- Real-time queue display with current song highlight
- Video player with controls (previous, play/pause, next)
- Auto-play next song on completion
- Handles browser autoplay restrictions with "Click to Start" button

**Key Variables:**
- `currentQueue`: Current queue state
- `userHasInteracted`: Tracks user interaction for autoplay

**Important Logic:**
- Only auto-plays in `updateQueueDisplay()` if placeholder is visible or video is paused/ended (prevents restart on queue updates)
- Tracks user interaction to handle browser autoplay policies
- Shows manual play button if autoplay is blocked on first song

### 8. Frontend - Search Page (`static/js/search.js`)

**Features:**
- YouTube search interface
- Display search results with thumbnails
- Add songs to queue with visual feedback
- Mobile-responsive design

## Data Flow

### Adding a Song

1. User searches on `/search` page
2. Frontend calls `GET /api/search?q={query}`
3. Backend queries YouTube API via `YouTubeService.search()`
4. Results displayed in grid
5. User clicks "Add" button
6. Frontend calls `POST /api/add` with YouTube URL
7. Backend checks if song exists in database
8. If new: Background thread downloads video
9. Song added to queue
10. SocketIO emits `queue_updated` to all clients
11. Main display updates queue and auto-plays if first song

### Playing Songs

1. Queue updated via SocketIO
2. Frontend checks if should auto-play (placeholder visible or video paused)
3. If yes: Load video source and play
4. On video end: Auto-skip to next song
5. Controls allow manual previous/next navigation

## Development Workflow

### Running the Application

```bash
# Install dependencies
uv sync

# Run development server
uv run python main.py

# Server starts on http://0.0.0.0:28080
```

### Running Tests

```bash
# Run all tests
uv run pytest

# Run specific test file
uv run pytest tests/test_queue.py

# Run with verbose output
uv run pytest -v

# Run with timeout (useful for detecting hangs)
uv run pytest --timeout=5
```

### Testing Components

- `tests/test_models.py` - Database operations
- `tests/test_queue.py` - Queue management
- `tests/test_routes.py` - HTTP endpoints
- `tests/test_youtube.py` - YouTube service
- `tests/conftest.py` - Test fixtures and configuration

**Test Fixtures:**
- `app`: Creates test Flask app with temp database
- `client`: Flask test client
- `reset_queue`: Clears queue before/after each test

## Common Issues & Solutions

### 1. Deadlock in Queue
**Problem:** Tests hang or application freezes
**Solution:** Use `RLock` instead of `Lock` in queue.py to allow reentrant locking

### 2. App Context in Threads
**Problem:** `RuntimeError: Working outside of application context`
**Solution:** Capture app with `app._get_current_object()` and use `with app.app_context()`

### 3. SocketIO Emit Errors
**Problem:** `AttributeError: 'SocketIO' object has no attribute 'socketio'`
**Solution:** Use `socketio.emit()` not `socketio.socketio.emit()`

### 4. Current Song Restarts
**Problem:** Adding new song causes current song to restart
**Solution:** Check if video is playing before auto-playing in `updateQueueDisplay()`

### 5. Browser Autoplay Blocked
**Problem:** First song doesn't auto-play
**Solution:** Track user interaction, show manual play button if autoplay fails

### 6. Mobile Layout Issues
**Problem:** Search button outside viewport on mobile
**Solution:** Use `flex-wrap: wrap` and responsive breakpoints in CSS

## Configuration

### Environment Variables

- `SECRET_KEY`: Flask secret key (default: 'dev-secret-key-change-in-production')
- `TESTING`: Set to '1' to disable threading in tests

### App Configuration

```python
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['SONGS_DIR'] = os.path.join(project_root, 'songs')
app.config['DATABASE'] = os.path.join(project_root, 'karaoke.db')
```

## API Reference

### GET /api/search
Search YouTube videos

**Query Parameters:**
- `q` (required): Search query string

**Response:**
```json
{
  "results": [
    {
      "id": "youtube_video_id",
      "title": "Video Title",
      "url": "https://youtube.com/watch?v=...",
      "thumbnail": "https://...",
      "duration": 180,
      "channel": "Channel Name"
    }
  ]
}
```

### POST /api/add
Add song to queue

**Request Body:**
```json
{
  "url": "https://youtube.com/watch?v=..."
}
```

**Response:**
```json
{
  "success": true,
  "message": "Song added to queue",
  "downloading": false,
  "song": {...}
}
```

### GET /api/queue
Get current queue state

**Response:**
```json
{
  "songs": [...],
  "current_index": 0
}
```

### POST /api/queue/next
Skip to next song

**Response:**
```json
{
  "success": true,
  "song": {...}
}
```

### POST /api/queue/previous
Go to previous song

**Response:**
```json
{
  "success": true,
  "song": {...}
}
```

## Future Enhancement Ideas

- User authentication and playlist management
- Song history and favorites
- Volume control and audio effects
- Lyrics display with synchronization
- Multiple queue support for different rooms
- Song request voting system
- Admin panel for queue management
- CDG (karaoke format) support
- Background music during idle time
- Queue persistence across restarts

## Debugging Tips

1. **Check logs**: Application logs HTTP requests and errors
2. **Browser console**: Watch for JavaScript errors and SocketIO events
3. **Network tab**: Monitor API calls and responses
4. **Database**: Use sqlite3 CLI to inspect database state
5. **Queue state**: Add logging in queue operations to track state changes

## Contributing

When adding new features:
1. Write tests first (test-driven development)
2. Update this documentation
3. Follow existing code style and patterns
4. Test on both desktop and mobile
5. Handle errors gracefully with user-friendly messages
6. Consider thread safety for shared state
