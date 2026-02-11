"""Test configuration and fixtures."""
import pytest
import os
import tempfile
from app import create_app
from app.models import init_db
from app.queue import Queue


@pytest.fixture
def app():
    """Create application for testing."""
    db_fd, db_path = tempfile.mkstemp()
    songs_dir = tempfile.mkdtemp()
    
    # Set environment variable to disable threading in tests
    os.environ['TESTING'] = '1'
    
    app = create_app()
    app.config.update({
        'TESTING': True,
        'DATABASE': db_path,
        'SONGS_DIR': songs_dir,
    })
    
    with app.app_context():
        init_db()
    
    yield app
    
    os.close(db_fd)
    os.unlink(db_path)


@pytest.fixture
def client(app):
    """Create test client."""
    return app.test_client()


@pytest.fixture
def runner(app):
    """Create test CLI runner."""
    return app.test_cli_runner()


@pytest.fixture(autouse=True)
def reset_queue():
    """Reset the global queue before each test."""
    from app.queue import song_queue
    song_queue.clear()
    yield
    song_queue.clear()

