"""Flask application factory."""
import os
import logging
from flask import Flask
from flask_socketio import SocketIO
from flask_cors import CORS

socketio = SocketIO()


def create_app():
    """Create and configure the Flask application."""
    # Set template and static folders relative to project root
    project_root = os.path.dirname(os.path.dirname(__file__))
    template_folder = os.path.join(project_root, 'templates')
    static_folder = os.path.join(project_root, 'static')
    
    app = Flask(__name__, template_folder=template_folder, static_folder=static_folder)
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
    app.config['SONGS_DIR'] = os.path.join(project_root, 'songs')
    app.config['DATABASE'] = os.path.join(project_root, 'karaoke.db')
    
    # Create songs directory if it doesn't exist
    os.makedirs(app.config['SONGS_DIR'], exist_ok=True)
    
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Initialize extensions
    CORS(app)
    socketio.init_app(app, cors_allowed_origins="*", async_mode='threading')
    
    # Import and register routes
    from app import routes, socketio_handlers
    routes.register_routes(app)
    
    # Initialize database
    from app.models import init_db
    with app.app_context():
        init_db()
    
    return app
