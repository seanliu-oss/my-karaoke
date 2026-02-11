"""Tests for database models."""
import pytest
from app.models import Song


def test_song_create(app):
    """Test creating a song."""
    with app.app_context():
        song_id = Song.create(
            youtube_id='test123',
            title='Test Song',
            artist='Test Artist',
            duration=180,
            thumbnail_url='http://example.com/thumb.jpg',
            file_path='/songs/test123.mp4',
            metadata={'test': 'data'}
        )
        
        assert song_id is not None
        
        song = Song.get_by_id(song_id)
        assert song is not None
        assert song['youtube_id'] == 'test123'
        assert song['title'] == 'Test Song'
        assert song['artist'] == 'Test Artist'


def test_song_find_by_youtube_id(app):
    """Test finding song by YouTube ID."""
    with app.app_context():
        Song.create(
            youtube_id='abc123',
            title='Find Me',
            artist='Artist',
            duration=200,
            thumbnail_url='http://example.com/thumb.jpg',
            file_path='/songs/abc123.mp4',
            metadata={}
        )
        
        song = Song.find_by_youtube_id('abc123')
        assert song is not None
        assert song['title'] == 'Find Me'
        
        not_found = Song.find_by_youtube_id('nonexistent')
        assert not_found is None


def test_song_all(app):
    """Test getting all songs."""
    with app.app_context():
        Song.create('id1', 'Song 1', 'Artist 1', 180, 'url1', 'path1', {})
        Song.create('id2', 'Song 2', 'Artist 2', 200, 'url2', 'path2', {})
        
        songs = Song.all()
        assert len(songs) == 2
        assert songs[0]['youtube_id'] in ['id1', 'id2']
