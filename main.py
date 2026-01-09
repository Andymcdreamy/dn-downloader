import os
import re
import shutil
import glob
from fastapi import FastAPI, Request, BackgroundTasks
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import FileResponse, JSONResponse
import yt_dlp

app = FastAPI()

# Mount static files (CSS, JS)
app.mount("/static", StaticFiles(directory="static"), name="static")

# Setup templates
templates = Jinja2Templates(directory="templates")

# Temporary download folder
DOWNLOAD_FOLDER = "downloads"
if not os.path.exists(DOWNLOAD_FOLDER):
    os.makedirs(DOWNLOAD_FOLDER)

def cleanup_file(path: str):
    """Deletes the file after response is sent."""
    try:
        if os.path.exists(path):
            os.remove(path)
    except Exception as e:
        print(f"Error deleting file {path}: {e}")

@app.get("/")
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/api/info")
async def get_info(url: str):
    """Fetches video metadata (title, thumbnail) without downloading."""
    try:
        ydl_opts = {'quiet': True, 'skip_download': True}
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            return JSONResponse({
                "title": info.get('title'),
                "thumbnail": info.get('thumbnail'),
                "duration": info.get('duration_string')
            })
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=400)

@app.get("/api/download")
async def download_video(url: str, is_audio: str = "false", background_tasks: BackgroundTasks = None):
    """Downloads video/audio and streams it to the client."""
    is_audio_bool = is_audio.lower() == 'true'

    if not url:
        return JSONResponse({"error": "No URL provided"}, status_code=400)

    try:
        # Generate unique filename ID
        import uuid
        file_id = str(uuid.uuid4())
        
        # Configure yt-dlp
        ydl_opts = {
            'outtmpl': f'{DOWNLOAD_FOLDER}/{file_id}.%(ext)s',
            'quiet': True,
        }

        # Check for local FFmpeg in bin/
        fs_ffmpeg = os.path.join(os.getcwd(), 'bin', 'ffmpeg.exe')
        if os.path.exists(fs_ffmpeg):
            ydl_opts['ffmpeg_location'] = fs_ffmpeg
            has_ffmpeg = True
        else:
            has_ffmpeg = shutil.which('ffmpeg') is not None
        
        if is_audio_bool:
            if has_ffmpeg:
                ydl_opts.update({
                    'format': 'bestaudio/best',
                    'postprocessors': [{
                        'key': 'FFmpegExtractAudio',
                        'preferredcodec': 'mp3',
                        'preferredquality': '192',
                    }],
                })
            else:
                # Fallback without encryption: Get m4a directly
                print("FFmpeg not found. Falling back to m4a.")
                ydl_opts.update({
                    'format': 'bestaudio[ext=m4a]/bestaudio',
                })
        else:
             if has_ffmpeg:
                 ydl_opts.update({
                    'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
                 })
             else:
                 # Fallback: Single file (max 720p usually)
                 print("FFmpeg not found. Falling back to 'best' single file.")
                 ydl_opts.update({
                    'format': 'best[ext=mp4]/best',
                 })

        # Download
        print(f"Starting download for {url}...")
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            title = info.get('title', 'video')
            # Sanitize title for filename (allow Unicode, remove only invalid chars)
            # Windows invalid: < > : " / \ | ? *
            import re
            clean_title = re.sub(r'[<>:"/\\|?*]', '', title).strip()
            
            if not clean_title:
                clean_title = f"video_{file_id}"
        
        # Find the downloaded file
        # yt-dlp might have changed extension (e.g. .mp4 -> .mp3)
        files = glob.glob(f"{DOWNLOAD_FOLDER}/{file_id}.*")
        if not files:
             return JSONResponse({"error": "Download failed, file not found"}, status_code=500)
        
        file_path = files[0]
        extension = os.path.splitext(file_path)[1]
        final_filename = f"{clean_title}{extension}"

        # Schedule deletion after sending
        if background_tasks:
             background_tasks.add_task(cleanup_file, file_path)

        return FileResponse(
            path=file_path, 
            filename=final_filename, 
            media_type='application/octet-stream',
            headers={"Access-Control-Expose-Headers": "Content-Disposition"}
        )

    except Exception as e:
        print(f"Error: {e}")
        return JSONResponse({"error": str(e)}, status_code=500)
