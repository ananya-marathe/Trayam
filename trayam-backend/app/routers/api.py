from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from ..logic import health_payload
from ..schemas import AddressValidateRequest, HealthCard, RankRequest
from ..services import google_maps, schema_map, supabase_data

router = APIRouter(tags=["trayam"])


@router.get("/api/bootstrap")
def bootstrap():
    return {
        "emergencyTypes": supabase_data.get_emergency_types(),
        "insurers": supabase_data.get_insurers(),
        "locations": supabase_data.get_locations(limit=40),
        "facilities": supabase_data.fetch_all(schema_map.ACTIVE_MAP["facilities"]),
        "healthCard": supabase_data.get_health_card(),
        "missingTables": schema_map.MISSING_TABLES,
        "googleMaps": google_maps.maps_status(),
        "source": "supabase",
    }


@router.get("/api/emergency-types")
def emergency_types():
    return supabase_data.get_emergency_types()


@router.get("/api/insurers")
def insurers(all: bool = False):
    """Insurers for pickers. By default only those linked to ≥1 hospital in our DB."""
    return supabase_data.get_insurers(only_with_hospitals=not all)


@router.get("/api/locations")
def locations(q: str | None = None, limit: int = 30):
    return {
        "items": supabase_data.get_locations(query=q, limit=limit),
        "source": "supabase",
        "note": "Derived from hospital city centres in your database (no cities table).",
    }


@router.get("/api/places/autocomplete")
def places_autocomplete(q: str = Query("", min_length=0), limit: int = 8):
    """Google Places autocomplete (India). Falls back to DB city list if Maps is off."""
    status = google_maps.maps_status()
    if status["configured"] and (q or "").strip():
        items = google_maps.autocomplete_places(q, limit=limit)
        if items and len(items) == 1 and items[0].get("error"):
            raise HTTPException(status_code=502, detail=items[0]["error"])
        return {"items": items, "source": "google_places", "googleMaps": status}
    return {
        "items": supabase_data.get_locations(query=q or None, limit=limit),
        "source": "supabase",
        "googleMaps": status,
    }


@router.get("/api/places/details")
def places_details(
    place_id: str = Query(..., min_length=3),
    rich: bool = Query(False),
):
    details = google_maps.place_details(place_id, rich=rich)
    if not details:
        raise HTTPException(
            status_code=404,
            detail="Place not found. Check API_GMAPS and that Places API (New) is enabled.",
        )
    return details


@router.get("/api/geo/reverse")
def geo_reverse(lat: float = Query(...), lng: float = Query(...)):
    """Readable address for a GPS coordinate."""
    return google_maps.reverse_geocode(lat, lng)


@router.post("/api/geo/approximate")
def geo_approximate():
    """Network/IP approximate location when browser GPS is unavailable."""
    result = google_maps.approximate_location()
    if not result:
        raise HTTPException(
            status_code=503,
            detail=(
                "Could not estimate location. Enable the Geolocation API for API_GMAPS, "
                "or enter your location manually."
            ),
        )
    return result


@router.get("/api/places/nearby")
def places_nearby(
    lat: float = Query(...),
    lng: float = Query(...),
    kind: str = Query("pharmacy", pattern="^(pharmacy|blood_bank|hospital|landmark)$"),
    radius_m: int = Query(2500, ge=200, le=10000),
    limit: int = Query(6, ge=1, le=10),
):
    items = google_maps.nearby_places(lat, lng, kind=kind, radius_m=radius_m, limit=limit)
    return {
        "items": items,
        "kind": kind,
        "googleMaps": google_maps.maps_status(),
        "source": "google_places" if items else "empty",
    }


@router.post("/api/address/validate")
def address_validate(body: AddressValidateRequest):
    return google_maps.validate_address(body.address, region_code=body.region_code)


@router.get("/api/maps/embed")
def maps_embed(
    lat: float = Query(...),
    lng: float = Query(...),
    zoom: int = Query(14, ge=1, le=21),
    label: str = Query("Emergency location"),
):
    url = google_maps.embed_map_url(lat=lat, lng=lng, zoom=zoom)
    return {
        "embedUrl": url,
        "openUrl": google_maps.search_map_url(lat=lat, lng=lng, label=label),
        "googleMaps": google_maps.maps_status(),
    }


@router.get("/api/maps/status")
def maps_status():
    return google_maps.maps_status()


@router.get("/api/helplines")
def helplines():
    return {
        "available": False,
        "items": [],
        "source": "missing_table",
        "detail": schema_map.MISSING_TABLES["helplines"],
    }


@router.get("/api/first-aid")
def first_aid():
    return {
        "available": False,
        "items": [],
        "source": "missing_table",
        "detail": schema_map.MISSING_TABLES["firstAid"],
    }


@router.get("/api/first-aid/{topic_id}")
def first_aid_topic(topic_id: str):
    raise HTTPException(
        status_code=404,
        detail=schema_map.MISSING_TABLES["firstAid"],
    )


@router.get("/api/hospitals/{hospital_id}")
def hospital_detail(hospital_id: str):
    row = supabase_data.get_hospital(hospital_id)
    if not row:
        raise HTTPException(status_code=404, detail="Hospital not found")
    return row


@router.post("/api/rank")
def rank(body: RankRequest):
    return supabase_data.rank_nearby(
        lat=body.lat,
        lng=body.lng,
        emergency_id=body.emergency_id,
        insurer_id=body.insurer_id,
        require_insurance=body.require_insurance,
        require_24x7=body.require_24x7,
        required_facility=body.required_facility,
        max_distance_km=body.max_distance_km,
        travel_mode=body.travel_mode,
        enrich_places=body.enrich_places,
        city=None,
    )


@router.get("/api/rank")
def rank_get(
    lat: float = Query(...),
    lng: float = Query(...),
    emergency_id: str | None = None,
    insurer_id: str | None = None,
    require_insurance: bool = False,
    require_24x7: bool = False,
    required_facility: str | None = None,
    max_distance_km: float | None = None,
    travel_mode: str = "DRIVE",
    enrich_places: bool = True,
):
    return supabase_data.rank_nearby(
        lat=lat,
        lng=lng,
        emergency_id=emergency_id,
        insurer_id=insurer_id,
        require_insurance=require_insurance,
        require_24x7=require_24x7,
        required_facility=required_facility,
        max_distance_km=max_distance_km,
        travel_mode=travel_mode,
        enrich_places=enrich_places,
    )


@router.get("/api/health-card")
def get_health_card():
    return supabase_data.get_health_card()


@router.put("/api/health-card")
def put_health_card(card: HealthCard):
    return supabase_data.save_health_card(card.normalised())


@router.get("/api/health-card/qr-payload")
def qr_payload():
    card = supabase_data.get_health_card()
    if not card.get("created"):
        raise HTTPException(status_code=404, detail="No health card saved yet")
    return {"payload": health_payload(card)}
