// Search page JavaScript
const searchInput = document.getElementById('search-input');
const searchBtn = document.getElementById('search-btn');
const resultsContainer = document.getElementById('results');
const loadingDiv = document.getElementById('loading');
const messageDiv = document.getElementById('message');

// Search on button click
searchBtn.addEventListener('click', performSearch);

// Search on Enter key
searchInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        performSearch();
    }
});

async function performSearch() {
    const query = searchInput.value.trim();
    if (!query) return;
    
    // Show loading
    loadingDiv.style.display = 'block';
    resultsContainer.innerHTML = '';
    messageDiv.style.display = 'none';
    
    try {
        const response = await fetch(`/api/search?q=${encodeURIComponent(query)}`);
        const data = await response.json();
        
        loadingDiv.style.display = 'none';
        
        if (data.results && data.results.length > 0) {
            displayResults(data.results);
        } else {
            resultsContainer.innerHTML = '<p style="color: white; text-align: center;">No results found</p>';
        }
    } catch (error) {
        loadingDiv.style.display = 'none';
        showMessage('Error searching. Please try again.', 'error');
        console.error('Search error:', error);
    }
}

function displayResults(results) {
    resultsContainer.innerHTML = '';
    
    results.forEach(result => {
        const item = document.createElement('div');
        item.className = 'result-item';
        
        item.innerHTML = `
            <img src="${result.thumbnail}" alt="${result.title}" class="result-thumbnail">
            <div class="result-info">
                <div class="result-title">${result.title}</div>
                <div class="result-channel">${result.channel || 'Unknown'}</div>
                <button class="add-btn" data-url="${result.url}">Add to Queue</button>
            </div>
        `;
        
        const addBtn = item.querySelector('.add-btn');
        addBtn.addEventListener('click', () => addToQueue(result.url, addBtn));
        
        resultsContainer.appendChild(item);
    });
}

async function addToQueue(url, button) {
    const originalText = button.textContent;
    button.disabled = true;
    button.textContent = 'Adding...';
    
    try {
        const response = await fetch('/api/add', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ url: url })
        });
        
        const data = await response.json();
        
        if (data.success) {
            button.textContent = '✓ Added';
            button.style.background = '#4caf50';
            
            if (data.downloading) {
                showMessage('Download started! Song will be added to queue.', 'success');
            } else {
                showMessage('Song added to queue!', 'success');
            }
            
            setTimeout(() => {
                button.disabled = false;
                button.textContent = originalText;
                button.style.background = '';
            }, 3000);
        } else {
            throw new Error(data.error || 'Failed to add song');
        }
    } catch (error) {
        button.disabled = false;
        button.textContent = originalText;
        showMessage('Error adding song. Please try again.', 'error');
        console.error('Add error:', error);
    }
}

function showMessage(text, type) {
    messageDiv.textContent = text;
    messageDiv.className = `message ${type}`;
    messageDiv.style.display = 'block';
    
    setTimeout(() => {
        messageDiv.style.display = 'none';
    }, 5000);
}

// Focus search input on load
searchInput.focus();
