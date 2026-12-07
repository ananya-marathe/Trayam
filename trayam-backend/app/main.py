"""
Trayam backend (FastAPI)

Reuses ranking / health-card logic from trayati-python.
Talks to the existing Supabase project via environment variables.
Serves JSON APIs for trayam-frontend.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .routers import api, system

settings = get_settings()

app = FastAPI(
    title="Trayam Backend",
    description="Python API for Trayam — React frontend ↔ existing Supabase database",
    version="1.0.0",
)

_origins = {
    settings.frontend_origin,
    "https://trayamcare.in",
    "https://www.trayamcare.in",
    "http://localhost:5173",
    "http://127.0.0.1:5173",
}
app.add_middleware(
    CORSMiddleware,
    allow_origins=sorted(o for o in _origins if o),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(system.router)
app.include_router(api.router)


@app.get("/")
def root():
    return {
        "app": "Trayam Backend",
        "docs": "/docs",
        "health": "/api/health",
        "inspect": "/api/db/inspect",
        "note": "Provide SUPABASE_URL and keys in .env before live data works.",
    }
