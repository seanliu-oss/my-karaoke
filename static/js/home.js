// Home page JavaScript - handles video playback and queue display
const socket = io();

let currentQueue = { songs: [], current_index: -1 };
let videoPlayer = document.getElementById('video-player');
let videoPlaceholder = document.getElementById('video-placeholder');
let userHasInteracted = false;

// Enable autoplay after user interaction
document.body.addEventListener('click', () => {
    userHasInteracted = true;
}, { once: true });

// Generate QR code
function generateQRCode() {
    const qrContainer = document.getElementById('qr-code');
    const searchUrl = window.SEARCH_URL;
    
    // Use a QR code API service
    const qrCodeUrl = `https://api.qrserver.com/v1/create-qr-code/?size=200x200&data=${encodeURIComponent(searchUrl)}`;
    const img = document.createElement('img');
    img.src = qrCodeUrl;
    img.alt = 'QR Code';
    qrContainer.appendChild(img);
}

// Load queue from server
async function loadQueue() {
    try {
        const response = await fetch('/api/queue');
        const data = await response.json();
        updateQueueDisplay(data);
    } catch (error) {
        console.error('Error loading queue:', error);
    }
}

// Update queue display
function updateQueueDisplay(queueData) {
    currentQueue = queueData;
    const queueList = document.getElementById('queue-list');
    
    if (!queueData.songs || queueData.songs.length === 0) {
        queueList.innerHTML = '<p class="empty-queue">Queue is empty. Scan the QR code to add songs!</p>';
        return;
    }
    
    queueList.innerHTML = '';
    queueData.songs.forEach((song, index) => {
        const item = document.createElement('div');
        item.className = 'queue-item';
        if (index === queueData.current_index) {
            item.classList.add('playing');
        }
        
        item.innerHTML = `
            <div class="queue-item-number">${index + 1}</div>
            <div class="queue-item-info">
                <div class="queue-item-title">${song.title}</div>
                <div class="queue-item-artist">${song.artist || 'Unknown Artist'}</div>
            </div>
        `;
        
        queueList.appendChild(item);
    });
    
    // Auto-play if there's a current song and no video is currently playing
    if (queueData.current_index >= 0 && queueData.songs[queueData.current_index]) {
        const currentSong = queueData.songs[queueData.current_index];
        // Only auto-play if no video is currently playing (placeholder is visible or video is paused/ended)
        const isPlaceholderVisible = videoPlaceholder.style.display !== 'none';
        const isVideoNotPlaying = videoPlayer.paused || videoPlayer.ended;
        
        if (isPlaceholderVisible || isVideoNotPlaying) {
            playSong(currentSong);
        }
    }
}

// Play a song
function playSong(song) {
    if (!song) return;
    
    const videoUrl = `/songs/${song.youtube_id}.mp4`;
    videoPlayer.src = videoUrl;
    videoPlayer.style.display = 'block';
    videoPlaceholder.style.display = 'none';
    
    // Try to play, handling autoplay restrictions
    const playPromise = videoPlayer.play();
    
    if (playPromise !== undefined) {
        playPromise.catch(error => {
            console.log('Autoplay prevented:', error);
            // Only show play button on very first song if user hasn't interacted
            if (!userHasInteracted) {
                showPlayButton();
            }
        }).then(() => {
            // Successfully playing - mark as interacted
            userHasInteracted = true;
            // Remove any existing play button
            const existingButton = document.getElementById('manual-play-btn');
            if (existingButton) existingButton.remove();
        });
    }
}

// Show a play button overlay when autoplay is blocked
function showPlayButton() {
    const existingButton = document.getElementById('manual-play-btn');
    if (existingButton) return; // Already showing
    
    const playButton = document.createElement('button');
    playButton.id = 'manual-play-btn';
    playButton.className = 'manual-play-button';
    playButton.innerHTML = '▶️ Click to Start';
    playButton.onclick = () => {
        userHasInteracted = true;
        videoPlayer.play();
        playButton.remove();
    };
    
    document.querySelector('.video-section').appendChild(playButton);
}

// Control buttons
document.getElementById('btn-previous').addEventListener('click', async () => {
    try {
        const response = await fetch('/api/queue/previous', { method: 'POST' });
        const data = await response.json();
        if (data.song) {
            playSong(data.song);
        }
    } catch (error) {
        console.error('Error going to previous song:', error);
    }
});

document.getElementById('btn-play-pause').addEventListener('click', () => {
    // Don't allow play/pause when queue is exhausted
    if (currentQueue.current_index === -1) {
        return;
    }
    if (videoPlayer.paused) {
        videoPlayer.play();
    } else {
        videoPlayer.pause();
    }
});

document.getElementById('btn-next').addEventListener('click', async () => {
    try {
        const response = await fetch('/api/queue/next', { method: 'POST' });
        const data = await response.json();
        if (data.song) {
            playSong(data.song);
        } else {
            // Queue ended
            videoPlayer.style.display = 'none';
            videoPlaceholder.style.display = 'flex';
        }
    } catch (error) {
        console.error('Error going to next song:', error);
    }
});

// Auto-play next song when current song ends
videoPlayer.addEventListener('ended', async () => {
    try {
        const response = await fetch('/api/queue/next', { method: 'POST' });
        const data = await response.json();
        if (data.song) {
            playSong(data.song);
        } else {
            videoPlayer.style.display = 'none';
            videoPlaceholder.style.display = 'flex';
        }
    } catch (error) {
        console.error('Error auto-playing next song:', error);
    }
});

// WebSocket events
socket.on('connect', () => {
    console.log('Connected to server');
    socket.emit('request_queue');
});

socket.on('queue_updated', (data) => {
    console.log('Queue updated:', data);
    loadQueue();
});

socket.on('now_playing', (song) => {
    console.log('Now playing:', song);
    if (song) {
        playSong(song);
    }
});

socket.on('download_complete', (data) => {
    console.log('Download complete:', data);
});

socket.on('download_error', (data) => {
    console.error('Download error:', data);
});

// Initialize
generateQRCode();
loadQueue();
