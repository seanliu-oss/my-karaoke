"""Flask routes."""
import os
import logging
from flask import render_template, request, jsonify, send_file, current_app
from app.models import Song
from app.queue import song_queue
from app.youtube import YouTubeService
from app import socketio as socketio_instance
import threading

logger = logging.getLogger(__name__)


def register_routes(app):
    """Register all application routes."""
    
    @app.route('/')
    def home():
        """Render the home page."""
        # Get local IP and generate QR code URL
        import socket
        
        # Try to get the actual local network IP
        try:
            # Create a socket connection to determine local IP
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            local_ip = s.getsockname()[0]
            s.close()
        except Exception:
            # Fallback to hostname method
            hostname = socket.gethostname()
            local_ip = socket.gethostbyname(hostname)
        
        search_url = f"http://{local_ip}:28080/search"
        
        return render_template('home.html', search_url=search_url)
    
    @app.route('/search')
    def search_page():
        """Render the search page."""
        return render_template('search.html')
    
    @app.route('/api/search')
    def api_search():
        """Search YouTube for videos."""
        query = request.args.get('q', '')
        if not query:
            return jsonify({'error': 'Query parameter required'}), 400
        
        results = YouTubeService.search(query)
        return jsonify({'results': results})
    
    @app.route('/api/add', methods=['POST'])
    def api_add():
        """Add a video to the queue."""
        data = request.get_json()
        youtube_url = data.get('url')
        
        if not youtube_url:
            return jsonify({'error': 'URL required'}), 400
        
        try:
            youtube_id = YouTubeService.extract_video_id(youtube_url)
            if not youtube_id:
                return jsonify({'error': 'Invalid YouTube URL'}), 400
            
            # Check if song already exists
            existing_song = Song.find_by_youtube_id(youtube_id)
            
            if existing_song:
                # Check if queue was empty or exhausted before adding
                queue_data = song_queue.get_all()
                was_empty_or_exhausted = (len(queue_data['songs']) == 0 or 
                                         queue_data['current_index'] == -1)
                
                # Add to queue directly
                song_queue.add(existing_song['id'])
                logger.info(f"Added existing song to queue: {existing_song['title']}")
                
                # Broadcast queue update
                socketio_instance.emit('queue_updated', song_queue.get_all())
                
                # Auto-play if queue was empty or exhausted
                if was_empty_or_exhausted:
                    socketio_instance.emit('now_playing', existing_song)
                
                return jsonify({
                    'success': True,
                    'message': 'Song added to queue',
                    'song': existing_song
                })
            else:
                # Download in background thread
                app_instance = current_app._get_current_object()
                
                def download_and_add():
                    with app_instance.app_context():
                        try:
                            metadata = YouTubeService.download(
                                youtube_url,
                                current_app.config['SONGS_DIR']
                            )
                            
                            # Save to database
                            song_id = Song.create(
                                youtube_id=metadata['youtube_id'],
                                title=metadata['title'],
                                artist=metadata['artist'],
                                duration=metadata['duration'],
                                thumbnail_url=metadata['thumbnail_url'],
                                file_path=metadata['file_path'],
                                metadata=metadata
                            )
                            
                            # Check if queue was empty or exhausted before adding
                            queue_data = song_queue.get_all()
                            was_empty_or_exhausted = (len(queue_data['songs']) == 0 or 
                                                     queue_data['current_index'] == -1)
                            
                            # Add to queue
                            song_queue.add(song_id)
                            
                            # Broadcast queue update
                            socketio_instance.emit('queue_updated', song_queue.get_all())
                            socketio_instance.emit('download_complete', {
                                'song_id': song_id,
                                'title': metadata['title']
                            })
                            
                            # Auto-play if queue was empty or exhausted (no current song playing)
                            if was_empty_or_exhausted:
                                song = Song.get_by_id(song_id)
                                socketio_instance.emit('now_playing', song)
                            
                            logger.info(f"Downloaded and added new song: {metadata['title']}")
                            
                        except Exception as e:
                            logger.error(f"Error downloading video: {e}")
                            socketio_instance.emit('download_error', {
                                'url': youtube_url,
                                'error': str(e)
                            })
                
                thread = threading.Thread(target=download_and_add)
                thread.daemon = True
                thread.start()
                
                return jsonify({
                    'success': True,
                    'message': 'Download started, song will be added to queue',
                    'downloading': True
                })
                
        except Exception as e:
            logger.error(f"Error adding song: {e}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/queue')
    def api_queue():
        """Get current queue."""
        queue_data = song_queue.get_all()
        songs = []
        for song_id in queue_data['songs']:
            song = Song.get_by_id(song_id)
            if song:
                songs.append(song)
        
        return jsonify({
            'songs': songs,
            'current_index': queue_data['current_index']
        })
    
    @app.route('/api/queue/next', methods=['POST'])
    def api_queue_next():
        """Skip to next song."""
        next_song_id = song_queue.next()
        socketio_instance.emit('queue_updated', song_queue.get_all())
        
        if next_song_id:
            song = Song.get_by_id(next_song_id)
            socketio_instance.emit('now_playing', song)
            return jsonify({'success': True, 'song': song})
        
        return jsonify({'success': True, 'song': None})
    
    @app.route('/api/queue/previous', methods=['POST'])
    def api_queue_previous():
        """Go to previous song."""
        prev_song_id = song_queue.previous()
        socketio_instance.emit('queue_updated', song_queue.get_all())
        
        if prev_song_id:
            song = Song.get_by_id(prev_song_id)
            socketio_instance.emit('now_playing', song)
            return jsonify({'success': True, 'song': song})
        
        return jsonify({'success': True, 'song': None})
    
    @app.route('/songs/<path:filename>')
    def serve_song(filename):
        """Serve video files."""
        file_path = os.path.join(current_app.config['SONGS_DIR'], filename)
        if os.path.exists(file_path):
            return send_file(file_path)
        return jsonify({'error': 'File not found'}), 404
    
    @app.teardown_appcontext
    def teardown_db(exception):
        """Close database connection."""
        from app.models import close_db
        close_db(exception)
