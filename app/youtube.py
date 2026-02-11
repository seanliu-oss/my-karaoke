"""YouTube integration using yt-dlp."""
import os
import logging
import yt_dlp
from flask import current_app

logger = logging.getLogger(__name__)


class YouTubeService:
    """Service for YouTube video search and download."""
    
    @staticmethod
    def search(query, max_results=20):
        """Search YouTube for videos."""
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'extract_flat': True,
        }
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                search_results = ydl.extract_info(f"ytsearch{max_results}:{query}", download=False)
                
                results = []
                if search_results and 'entries' in search_results:
                    for entry in search_results['entries']:
                        if entry:
                            results.append({
                                'id': entry.get('id'),
                                'title': entry.get('title'),
                                'url': f"https://www.youtube.com/watch?v={entry.get('id')}",
                                'thumbnail': entry.get('thumbnail') or f"https://img.youtube.com/vi/{entry.get('id')}/mqdefault.jpg",
                                'duration': entry.get('duration'),
                                'channel': entry.get('channel') or entry.get('uploader'),
                            })
                
                logger.info(f"Search for '{query}' returned {len(results)} results")
                return results
        except Exception as e:
            logger.error(f"Error searching YouTube: {e}")
            return []
    
    @staticmethod
    def download(youtube_url, output_dir):
        """Download a YouTube video in 720p."""
        try:
            ydl_opts = {
                'format': 'bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/best[height<=720][ext=mp4]/best',
                'outtmpl': os.path.join(output_dir, '%(id)s.%(ext)s'),
                'writeinfojson': True,
                'writethumbnail': True,
                'quiet': False,
                'no_warnings': False,
                'merge_output_format': 'mp4',
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(youtube_url, download=True)
                
                youtube_id = info.get('id')
                file_path = os.path.join(output_dir, f"{youtube_id}.mp4")
                
                metadata = {
                    'youtube_id': youtube_id,
                    'title': info.get('title'),
                    'artist': info.get('uploader') or info.get('channel'),
                    'duration': info.get('duration'),
                    'thumbnail_url': info.get('thumbnail'),
                    'file_path': file_path,
                }
                
                logger.info(f"Successfully downloaded: {metadata['title']}")
                return metadata
                
        except Exception as e:
            logger.error(f"Error downloading video: {e}")
            raise
    
    @staticmethod
    def extract_video_id(url):
        """Extract YouTube video ID from URL."""
        if 'youtu.be/' in url:
            return url.split('youtu.be/')[-1].split('?')[0]
        elif 'youtube.com/watch?v=' in url:
            return url.split('v=')[1].split('&')[0]
        return None
