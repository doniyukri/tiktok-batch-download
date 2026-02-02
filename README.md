# TikTok Batch Downloader (Web UI)

A modern, Docker-ready web application to batch download TikTok videos from any public profile. Features a responsive UI, infinite scroll, and sequential browser-based downloads (no server storage required).

![Screenshot Placeholder](https://via.placeholder.com/800x400?text=App+Screenshot)

## Features

*   **Web UI:** Clean Vue.js + Tailwind CSS interface.
*   **Infinite Scroll:** Efficiently fetches thousands of videos using server-side pagination.
*   **Batch Download:** Select multiple videos and download them sequentially to your device.
*   **No Server Storage:** Videos are streamed directly to your browser, making it compatible with ephemeral hosting (Heroku, Render, etc.).
*   **Download History:** Tracks downloaded videos in your browser to prevent duplicates.
*   **Docker Ready:** deploy easily with the included `Dockerfile`.

## Quick Start (Local)

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/your-username/tiktok-batch-download.git
    cd tiktok-batch-download
    ```

2.  **Set up Python environment:**
    ```bash
    python -m venv venv
    # Windows
    .\venv\Scripts\activate
    # Mac/Linux
    source venv/bin/activate
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Run the server:**
    ```bash
    python server.py
    ```

5.  **Open in Browser:**
    Go to `http://127.0.0.1:8000`

## Deployment (Docker)

This app is designed to be deployed on any Docker-compatible platform (Render, Railway, DigitalOcean, etc.).

### Dockerfile
The included `Dockerfile` sets up a lightweight Python environment with `ffmpeg` (required for TikTok extraction).

### Deploying to Render
1.  Push this repo to GitHub.
2.  Create a new **Web Service** on Render.
3.  Connect your repository.
4.  Render will automatically detect the `Dockerfile`.
5.  Deploy!

## Tech Stack

*   **Backend:** Python (FastAPI, Uvicorn)
*   **Core Engine:** `yt-dlp` (for extracting video URLs)
*   **Frontend:** HTML5, Vue.js 3 (CDN), Tailwind CSS (CDN)

## Disclaimer

This tool is for educational purposes only. Please respect TikTok's terms of service and copyright laws. Do not use this tool to infringe on content creators' rights.