"""WebSocket event handlers."""
import logging
from flask_socketio import emit
from app import socketio
from app.queue import song_queue
from app.models import Song

logger = logging.getLogger(__name__)


@socketio.on('connect')
def handle_connect():
    """Handle client connection."""
    logger.info('Client connected')
    # Send current queue state to newly connected client
    emit('queue_updated', song_queue.get_all())


@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection."""
    logger.info('Client disconnected')


@socketio.on('request_queue')
def handle_request_queue():
    """Handle request for current queue state."""
    emit('queue_updated', song_queue.get_all())
