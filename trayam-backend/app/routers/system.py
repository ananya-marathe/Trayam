from fastapi import APIRouter

from ..config import get_settings
from ..db import db_status, require_supabase
from ..services import schema_map, supabase_data

router = APIRouter(tags=["system"])


@router.get("/api/health")
def health():
    settings = get_settings()
    return {
        "app": "trayam-backend",
        "status": "ok",
        "supabase": db_status(),
        "frontendOrigin": settings.frontend_origin,
        "missingTables": schema_map.MISSING_TABLES,
    }


@router.get("/api/db/status")
def database_status():
    return db_status()


@router.get("/api/db/inspect")
def inspect_database():
    require_supabase()
    return supabase_data.inspect_schema()
