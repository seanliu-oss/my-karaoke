"""Tests for queue management."""
from app.queue import Queue


def test_queue_add():
    """Test adding songs to queue."""
    queue = Queue()
    assert queue.is_empty()
    
    queue.add(1)
    assert not queue.is_empty()
    assert queue.get_current() == 1
    
    queue.add(2)
    queue.add(3)
    
    data = queue.get_all()
    assert len(data['songs']) == 3
    assert data['current_index'] == 0


def test_queue_next():
    """Test moving to next song."""
    queue = Queue()
    queue.add(1)
    queue.add(2)
    queue.add(3)
    
    assert queue.get_current() == 1
    
    next_song = queue.next()
    assert next_song == 2
    assert queue.get_current() == 2
    
    next_song = queue.next()
    assert next_song == 3
    
    next_song = queue.next()
    assert next_song is None


def test_queue_previous():
    """Test moving to previous song."""
    queue = Queue()
    queue.add(1)
    queue.add(2)
    queue.add(3)
    
    queue.next()
    queue.next()
    assert queue.get_current() == 3
    
    prev_song = queue.previous()
    assert prev_song == 2
    
    prev_song = queue.previous()
    assert prev_song == 1
    
    prev_song = queue.previous()
    assert prev_song == 1


def test_queue_remove():
    """Test removing songs from queue."""
    queue = Queue()
    queue.add(1)
    queue.add(2)
    queue.add(3)
    
    removed = queue.remove(1)
    assert removed == 2
    
    data = queue.get_all()
    assert len(data['songs']) == 2
    assert 2 not in data['songs']


def test_queue_clear():
    """Test clearing the queue."""
    queue = Queue()
    queue.add(1)
    queue.add(2)
    
    queue.clear()
    assert queue.is_empty()
    assert queue.get_current() is None
