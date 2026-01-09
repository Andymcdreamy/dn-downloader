let isAudio = false;

function selectFormat(format) {
    isAudio = format === 'audio';
    
    // UI Toggle
    document.getElementById('opt-video').classList.toggle('selected', !isAudio);
    document.getElementById('opt-audio').classList.toggle('selected', isAudio);
}

async function startProcess() {
    const url = document.getElementById('url-input').value.trim();
    const btn = document.getElementById('download-btn');
    const statusContainer = document.getElementById('status-container');
    const statusText = document.getElementById('status-text');
    const loader = document.getElementById('loader');
    const videoCard = document.getElementById('video-card');
    
    if (!url) return alert('Please enter a URL');

    // UI Busy State
    btn.disabled = true;
    btn.innerHTML = '<div class="spinner"></div> PROCESSING';
    statusContainer.style.display = 'block';
    loader.style.visibility = 'visible';
    statusText.innerText = 'Fetching info...';
    videoCard.style.display = 'none';

    try {
        // 1. Get Info
        const infoRes = await fetch(`/api/info?url=${encodeURIComponent(url)}`);
        const infoData = await infoRes.json();
        
        if (infoData.error) throw new Error(infoData.error);

        // Show metadata
        document.getElementById('thumb').src = infoData.thumbnail;
        document.getElementById('video-title').innerText = infoData.title;
        videoCard.style.display = 'flex';
        statusText.innerText = isAudio ? 'Converting to MP3...' : 'Downloading Video...';

        // 2. Start Download (Direct Navigation)
        // This lets the browser handle the stream and filename directly
        const downloadUrl = `/api/download?url=${encodeURIComponent(url)}&is_audio=${isAudio}`;
        
        window.location.href = downloadUrl;
        
        statusText.innerText = 'Download Started! Check your browser downloads.';
        
        // Reset button after a delay
        setTimeout(() => {
            btn.disabled = false;
            btn.innerHTML = 'START DOWNLOAD';
            loader.style.visibility = 'hidden';
            statusContainer.style.display = 'block'; // Keep status visible
        }, 3000);

    } catch (e) {
        statusText.innerText = 'Error: ' + e.message;
        alert('Error: ' + e.message);
        btn.disabled = false;
        btn.innerHTML = 'START DOWNLOAD';
        loader.style.visibility = 'hidden';
    }
}
