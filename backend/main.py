import os
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from config import BASE_DIR, DATA_DIR, UPLOADS_DIR, RENDERS_DIR, AUDIO_DIR, HOST, PORT
from database import init_db
from routers import projects, media, scripts, render

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("cinecut.main")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize SQLite database and tables
    logger.info("Initializing CineCut AI Database and directories...")
    init_db()
    logger.info("CineCut AI Backend is online and ready on http://%s:%d", HOST, PORT)
    yield
    logger.info("CineCut AI Backend shutting down...")

app = FastAPI(
    title="CineCut AI — Automated Movie Summary & Video Recap Generator",
    description="Local NLE automated video ingestion, AI multimodal indexing, neural voiceover, and FFmpeg assembly pipeline.",
    version="1.0.0",
    lifespan=lifespan
)

# Enable CORS for local Vite React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static storage for media streaming and previews
app.mount("/static/renders", StaticFiles(directory=str(RENDERS_DIR)), name="renders")
app.mount("/static/uploads", StaticFiles(directory=str(UPLOADS_DIR)), name="uploads")
app.mount("/static/audio", StaticFiles(directory=str(AUDIO_DIR)), name="audio")

# Include API Routers
app.include_router(projects.router)
app.include_router(media.router)
app.include_router(scripts.router)
app.include_router(render.router)

FRONTEND_DIST = BASE_DIR.parent / "frontend" / "dist"

if FRONTEND_DIST.exists():
    from fastapi.responses import FileResponse
    # Mount frontend assets
    assets_dir = FRONTEND_DIST / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

    @app.get("/")
    def serve_spa():
        return FileResponse(FRONTEND_DIST / "index.html")
else:
    @app.get("/")
    def root():
        return {
            "app": "CineCut AI",
            "tagline": "Automated Movie Summary & Video Recap Generator",
            "docs_url": "/docs",
            "status": "online"
        }

@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "version": "1.0.0",
        "data_dir": str(DATA_DIR)
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host=HOST, port=PORT, reload=True)
