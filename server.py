from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import subprocess
import json
import sys
import os
import shutil
from typing import List

app = FastAPI()

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class FetchRequest(BaseModel):
    username: str
    cursor: int = 0

class StreamRequest(BaseModel):
    url: str
    username: str # Optional, for filename formatting

@app.get("/", response_class=HTMLResponse)
async def read_root():
    with open("index.html", "r", encoding="utf-8") as f:
        return f.read()

def is_valid_tiktok_url(url: str) -> bool:
    """
    Security check: Ensure the URL is a valid TikTok link and not a local file or internal IP.
    Prevents SSRF and Argument Injection.
    """
    if not url or url.startswith('-'):
        return False
    
    allowed_prefixes = [
        "https://www.tiktok.com/",
        "https://tiktok.com/",
        "https://m.tiktok.com/",
        "https://vm.tiktok.com/",
        "https://vt.tiktok.com/"
    ]
    return any(url.startswith(prefix) for prefix in allowed_prefixes)

@app.post("/api/fetch")
async def fetch_videos(request: FetchRequest):
    username = request.username.strip()
    if not username:
        return JSONResponse(content={"error": "Username is required"}, status_code=400)
    
    if not username.startswith('@'):
        username = f"@{username}"
    
    profile_url = f"https://www.tiktok.com/{username}"
    
    if not is_valid_tiktok_url(profile_url):
        return JSONResponse(content={"error": "Invalid profile format"}, status_code=400)
    
    # Pagination logic
    BATCH_SIZE = 10
    start_index = request.cursor + 1
    end_index = request.cursor + BATCH_SIZE
    
    print(f"Fetching metadata for {profile_url} (Index {start_index}-{end_index})...")
    
    try:
        cmd = [
            sys.executable, "-m", "yt_dlp",
            "--dump-json",
            "--flat-playlist",
            "--no-warnings",
            "--playlist-start", str(start_index),
            "--playlist-end", str(end_index),
            "--", # Use double dash to stop flag parsing
            profile_url
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        
        videos = []
        for line in result.stdout.splitlines():
            if not line.strip():
                continue
            try:
                data = json.loads(line)
                thumb = None
                if data.get('thumbnails'):
                    thumb = data['thumbnails'][-1].get('url')
                
                video_info = {
                    "id": data.get("id"),
                    "title": data.get("title", "No Title"),
                    "url": data.get("url") or data.get("webpage_url"),
                    "thumbnail": thumb,
                    "view_count": data.get("view_count", 0),
                    "like_count": data.get("like_count", 0)
                }
                videos.append(video_info)
            except json.JSONDecodeError:
                continue
                
        return {"videos": videos, "count": len(videos), "has_more": len(videos) == BATCH_SIZE}
        
    except subprocess.CalledProcessError as e:
        print(f"Error: {e.stderr}")
        return JSONResponse(content={"error": "Failed to fetch profile."}, status_code=500)
    except Exception as e:
        print(f"Error: {e}")
        return JSONResponse(content={"error": str(e)}, status_code=500)

@app.get("/api/stream")
async def stream_video(url: str, title: str = "video"):
    """
    Streams a video directly from yt-dlp stdout to the client.
    """
    if not is_valid_tiktok_url(url):
        return JSONResponse(content={"error": "Unauthorized URL"}, status_code=403)

    # Sanitize title for filename
    safe_title = "".join([c for c in title if c.isalpha() or c.isdigit() or c in (' ', '-', '_')]).strip()
    filename = f"{safe_title}.mp4"

    # Command to dump video bytes to stdout
    # -o - means output to stdout
    cmd = [
        sys.executable, "-m", "yt_dlp",
        "--no-warnings",
        "-o", "-", 
        "--", # Security: stop flag parsing
        url
    ]

    # We use subprocess.Popen to get a pipe we can read from
    process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    def iterfile():
        try:
            while True:
                data = process.stdout.read(1024 * 64) # Read 64k chunks
                if not data:
                    break
                yield data
        finally:
            process.stdout.close()
            process.terminate()

    return StreamingResponse(
        iterfile(),
        media_type="video/mp4",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
