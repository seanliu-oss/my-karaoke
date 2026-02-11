"""Tests for Flask routes."""
import json
import time
from unittest.mock import patch, MagicMock


def test_home_route(client):
    """Test home page loads."""
    response = client.get('/')
    assert response.status_code == 200
    assert b'Karaoke System' in response.data


def test_search_route(client):
    """Test search page loads."""
    response = client.get('/search')
    assert response.status_code == 200
    assert b'Search Songs' in response.data


def test_api_search_no_query(client):
    """Test search API without query."""
    response = client.get('/api/search')
    assert response.status_code == 400


@patch('app.routes.YouTubeService.search')
def test_api_search_with_query(mock_search, client):
    """Test search API with query."""
    mock_search.return_value = [
        {
            'id': 'test123',
            'title': 'Test Video',
            'url': 'https://youtube.com/watch?v=test123',
            'thumbnail': 'http://example.com/thumb.jpg',
            'duration': 180,
            'channel': 'Test Channel'
        }
    ]
    
    response = client.get('/api/search?q=test')
    assert response.status_code == 200
    
    data = json.loads(response.data)
    assert 'results' in data
    assert len(data['results']) == 1
    assert data['results'][0]['id'] == 'test123'


def test_api_queue_empty(client):
    """Test getting empty queue."""
    response = client.get('/api/queue')
    assert response.status_code == 200
    
    data = json.loads(response.data)
    assert 'songs' in data
    assert len(data['songs']) == 0


def test_api_add_no_url(client):
    """Test add API without URL."""
    response = client.post(
        '/api/add',
        data=json.dumps({}),
        content_type='application/json'
    )
    assert response.status_code == 400


@patch('app.routes.YouTubeService.extract_video_id')
def test_api_add_invalid_url(mock_extract, client):
    """Test add API with invalid URL."""
    mock_extract.return_value = None
    
    response = client.post(
        '/api/add',
        data=json.dumps({'url': 'invalid'}),
        content_type='application/json'
    )
    assert response.status_code == 400


@patch('app.routes.threading.Thread')
@patch('app.routes.YouTubeService.extract_video_id')
@patch('app.routes.Song.find_by_youtube_id')
def test_api_add_new_song(mock_find, mock_extract, mock_thread, client):
    """Test adding new song that needs download."""
    mock_extract.return_value = 'test123'
    mock_find.return_value = None
    
    # Mock the thread to prevent actual background execution
    mock_thread_instance = MagicMock()
    mock_thread.return_value = mock_thread_instance
    
    response = client.post(
        '/api/add',
        data=json.dumps({'url': 'https://youtube.com/watch?v=test123'}),
        content_type='application/json'
    )
    
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['success'] == True
    assert data['downloading'] == True


def test_serve_song_not_found(client):
    """Test serving non-existent song."""
    response = client.get('/songs/nonexistent.mp4')
    assert response.status_code == 404

