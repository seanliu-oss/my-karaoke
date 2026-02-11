"""Tests for YouTube service."""
import pytest
from unittest.mock import patch, MagicMock
from app.youtube import YouTubeService


def test_extract_video_id_regular_url():
    """Test extracting video ID from regular YouTube URL."""
    url = 'https://www.youtube.com/watch?v=dQw4w9WgXcQ'
    video_id = YouTubeService.extract_video_id(url)
    assert video_id == 'dQw4w9WgXcQ'


def test_extract_video_id_short_url():
    """Test extracting video ID from short YouTube URL."""
    url = 'https://youtu.be/dQw4w9WgXcQ'
    video_id = YouTubeService.extract_video_id(url)
    assert video_id == 'dQw4w9WgXcQ'


def test_extract_video_id_with_params():
    """Test extracting video ID from URL with parameters."""
    url = 'https://www.youtube.com/watch?v=dQw4w9WgXcQ&feature=share'
    video_id = YouTubeService.extract_video_id(url)
    assert video_id == 'dQw4w9WgXcQ'


def test_extract_video_id_invalid():
    """Test extracting video ID from invalid URL."""
    url = 'https://example.com/video'
    video_id = YouTubeService.extract_video_id(url)
    assert video_id is None


@patch('app.youtube.yt_dlp.YoutubeDL')
def test_search(mock_ydl_class):
    """Test YouTube search."""
    mock_ydl = MagicMock()
    mock_ydl_class.return_value.__enter__.return_value = mock_ydl
    
    mock_ydl.extract_info.return_value = {
        'entries': [
            {
                'id': 'test1',
                'title': 'Test Video 1',
                'thumbnail': 'http://example.com/thumb1.jpg',
                'duration': 180,
                'channel': 'Test Channel'
            },
            {
                'id': 'test2',
                'title': 'Test Video 2',
                'thumbnail': 'http://example.com/thumb2.jpg',
                'duration': 240,
                'uploader': 'Test Uploader'
            }
        ]
    }
    
    results = YouTubeService.search('test query')
    
    assert len(results) == 2
    assert results[0]['id'] == 'test1'
    assert results[0]['title'] == 'Test Video 1'
    assert results[1]['id'] == 'test2'
    assert results[1]['channel'] == 'Test Uploader'
