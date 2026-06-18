"""
backend/app/main.py

This is the entry point of the entire backend.
Every HTTP request to our server comes here first.

FastAPI is built on top of Starlette (async web framework)
and Pydantic (data validation). It generates interactive
API documentation automatically — visit /docs to see it.
"""

import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.core.config import settings

# Set up logging — this gives us timestamped console output
# so we can see what the server is doing at each step
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager — FastAPI's way of running code
    at startup and shutdown.

    WHY THIS MATTERS FOR ML:
    Loading a PyTorch model from disk takes 5-15 seconds.
    If we loaded the model on every request, each analysis
    would take 15+ seconds just for model loading.

    Instead, we load all models ONCE when the server starts,
    keep them in memory (on GPU/CPU), and reuse them for
    every request. This is standard ML serving practice.

    In Phases 3-6, we'll add the actual model loading here.
    """
    # ── STARTUP ───────────────────────────────────────────
    logger.info("=" * 50)
    logger.info(f"🛡️  {settings.app_name} v{settings.app_version} starting...")
    logger.info(f"📍 Device: {settings.device}")
    logger.info(f"📁 Upload dir: {settings.upload_dir}")

    # Ensure required directories exist
    # exist_ok=True means "don't crash if the folder already exists"
    Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
    Path(settings.reports_dir).mkdir(parents=True, exist_ok=True)
    logger.info("📂 Storage directories verified")

    # Placeholder — model loading will go here in Phases 3-6
    logger.info("📦 ML models: [will load in Phase 3]")
    logger.info("✅ TruthShield AI is operational")
    logger.info("=" * 50)

    yield  # ← Server runs here, handling requests

    # ── SHUTDOWN ──────────────────────────────────────────
    logger.info("🔴 TruthShield AI shutting down gracefully...")


# Create the FastAPI app instance
# The lifespan parameter connects our startup/shutdown logic
app = FastAPI(
    title=settings.app_name,
    description="Multimodal Deepfake Propaganda Detection & Information Integrity Platform",
    version=settings.app_version,
    docs_url="/docs",        # Interactive API docs at /docs
    redoc_url="/redoc",      # Alternative docs at /redoc
    lifespan=lifespan,
)

# ── CORS MIDDLEWARE ────────────────────────────────────────
# CORS (Cross-Origin Resource Sharing) is a browser security feature.
# Without this, your Next.js app at localhost:3000 would be BLOCKED
# from calling the API at localhost:8000 — browsers treat different
# ports as different "origins" and block requests between them by default.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],     # Allow GET, POST, PUT, DELETE, etc.
    allow_headers=["*"],     # Allow all headers
)

# ── STATIC FILES ──────────────────────────────────────────
# This makes generated files (heatmap images, frame thumbnails)
# accessible via URL. E.g. /uploads/frame_044.jpg
# We mount the uploads directory as a static file server.
app.mount(
    "/uploads",
    StaticFiles(directory=str(settings.upload_dir)),
    name="uploads",
)


# ── ROUTES ────────────────────────────────────────────────
# We'll add these as we build each module (Phases 3-9)
# from app.api.routes import visual, audio, nlp, temporal, fusion, reports


# ── HEALTH ENDPOINTS ──────────────────────────────────────

@app.get("/", tags=["System"])
async def root():
    """
    Root endpoint — confirms the server is running.
    This is what you'll see at http://localhost:8000
    """
    return {
        "system": settings.app_name,
        "version": settings.app_version,
        "status": "operational",
        "docs": "http://localhost:8000/docs",
    }


@app.get("/health", tags=["System"])
async def health_check():
    """
    Health check endpoint.
    Used by Docker and deployment platforms (Railway, Render)
    to verify the server is alive. They call this every 30 seconds —
    if it stops responding, they restart the container automatically.
    """
    return {
        "status": "healthy",
        "device": settings.device,
        "modules": {
            "visual": "pending",     # Will be "ready" after Phase 3
            "audio": "pending",      # Will be "ready" after Phase 5
            "nlp": "pending",        # Will be "ready" after Phase 6
            "temporal": "pending",   # Will be "ready" after Phase 4
            "fusion": "pending",     # Will be "ready" after Phase 7
        },
    }