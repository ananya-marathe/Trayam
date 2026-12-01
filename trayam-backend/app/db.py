"""
Supabase client for Trayam.

Credentials come only from environment variables (.env).
Never put service-role keys in the React frontend.
"""

from __future__ import annotations

from functools import lru_cache

from fastapi import HTTPException
from supabase import Client, create_client

from .config import get_settings


class DatabaseNotConfigured(Exception):
    """Raised when SUPABASE_URL / keys are missing."""


@lru_cache
def get_supabase() -> Client:
    settings = get_settings()
    if not settings.supabase_configured:
        raise DatabaseNotConfigured(
            "Supabase is not configured. Set SUPABASE_URL and a key in trayam-backend/.env"
        )
    return create_client(settings.clean_url, settings.supabase_key)


def require_supabase() -> Client:
    try:
        return get_supabase()
    except DatabaseNotConfigured as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


def db_status() -> dict:
    settings = get_settings()
    return {
        "configured": settings.supabase_configured,
        "url_present": bool(settings.supabase_url),
        "key_mode": settings.supabase_key_mode,
        "ready_for_live_queries": settings.supabase_configured,
        "google_maps_configured": settings.google_maps_configured,
    }
