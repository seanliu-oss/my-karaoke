"""Queue management for karaoke songs."""
import logging
from threading import RLock

logger = logging.getLogger(__name__)


class Queue:
    """Thread-safe queue for managing song playback."""
    
    def __init__(self):
        self.songs = []
        self.current_index = -1
        self.lock = RLock()
    
    def add(self, song_id):
        """Add a song to the queue."""
        with self.lock:
            was_exhausted = self.current_index == -1 and len(self.songs) > 0
            self.songs.append(song_id)
            logger.info(f"Added song {song_id} to queue. Queue length: {len(self.songs)}")
            if self.current_index == -1 and len(self.songs) == 1:
                self.current_index = 0
            elif was_exhausted:
                self.current_index = len(self.songs) - 1
            return len(self.songs) - 1
    
    def remove(self, index):
        """Remove a song from the queue by index."""
        with self.lock:
            if 0 <= index < len(self.songs):
                removed = self.songs.pop(index)
                if index < self.current_index:
                    self.current_index -= 1
                elif index == self.current_index:
                    if self.current_index >= len(self.songs):
                        self.current_index = len(self.songs) - 1
                return removed
            return None
    
    def next(self):
        """Move to the next song in queue."""
        with self.lock:
            if self.current_index == -1:
                return None
            if self.current_index < len(self.songs) - 1:
                self.current_index += 1
                return self.get_current()
            else:
                self.current_index = -1
                return None
    
    def previous(self):
        """Move to the previous song in queue."""
        with self.lock:
            if self.current_index > 0:
                self.current_index -= 1
            return self.get_current()
    
    def get_current(self):
        """Get the currently playing song."""
        with self.lock:
            if 0 <= self.current_index < len(self.songs):
                return self.songs[self.current_index]
            return None
    
    def get_all(self):
        """Get all songs in queue with current index."""
        with self.lock:
            return {
                'songs': self.songs.copy(),
                'current_index': self.current_index
            }
    
    def clear(self):
        """Clear the queue."""
        with self.lock:
            self.songs = []
            self.current_index = -1
    
    def is_empty(self):
        """Check if queue is empty."""
        with self.lock:
            return len(self.songs) == 0


# Global queue instance
song_queue = Queue()
