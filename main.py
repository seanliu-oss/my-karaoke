"""Main entry point for the karaoke application."""
import webbrowser
import time
import threading
from app import create_app, socketio


def open_browser():
    """Open the default browser after a short delay."""
    time.sleep(2)
    webbrowser.get('windows-default').open('http://localhost:28080')


def main():
    """Run the karaoke application."""
    app = create_app()
    
    # Open browser in a separate thread on Windows
    browser_thread = threading.Thread(target=open_browser)
    browser_thread.daemon = True
    browser_thread.start()
    
    print("Starting Karaoke System on http://localhost:28080")
    print("Press Ctrl+C to stop")
    
    # Run with eventlet
    socketio.run(app, host='0.0.0.0', port=28080, debug=False)


if __name__ == "__main__":
    main()
