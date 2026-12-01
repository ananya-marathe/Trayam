"""
Google Maps Platform helpers for Trayam.

Uses API_GMAPS from the backend environment only.
Never put this key in the React app.
"""

from __future__ import annotations

from typing import Any
from urllib.parse import urlencode

import httpx

from ..config import get_settings

PLACES_AUTOCOMPLETE = "https://places.googleapis.com/v1/places:autocomplete"
PLACES_DETAILS = "https://places.googleapis.com/v1/places/{place_id}"
PLACES_NEARBY = "https://places.googleapis.com/v1/places:searchNearby"
PLACES_TEXT = "https://places.googleapis.com/v1/places:searchText"
ROUTE_MATRIX = "https://routes.googleapis.com/distanceMatrix/v2:computeRouteMatrix"
ADDRESS_VALIDATE = "https://addressvalidation.googleapis.com/v1:validateAddress"
GEOCODE = "https://maps.googleapis.com/maps/api/geocode/json"
GEOLOCATE = "https://www.googleapis.com/geolocation/v1/geolocate"

MAX_ROUTE_DESTINATIONS = 25
TRAVEL_MODES = {"DRIVE", "TWO_WHEELER", "WALK", "BICYCLE", "TRANSIT"}

# Places (New) type filters for emergency-adjacent helpers
NEARBY_TYPES = {
    "pharmacy": ["pharmacy"],
    "blood_bank": ["blood_bank"],
    "hospital": ["hospital"],
    "landmark": [
        "tourist_attraction",
        "hindu_temple",
        "shopping_mall",
        "transit_station",
        "bus_station",
        "subway_station",
        "park",
        "lodging",
    ],
}


def maps_status() -> dict[str, Any]:
    settings = get_settings()
    return {
        "configured": settings.google_maps_configured,
        "apis": {
            "placesAutocomplete": True,
            "placeDetails": True,
            "placesNearby": True,
            "placesTextSearch": True,
            "routesMatrix": True,
            "mapsEmbed": True,
            "mapsStatic": True,
            "addressValidation": True,
            "reverseGeocode": True,
        },
        "travelModes": sorted(TRAVEL_MODES),
        "note": "Key stays on the backend. Frontend calls Trayam API endpoints only.",
    }


def _key() -> str | None:
    key = get_settings().google_maps_key
    return key or None


def _client() -> httpx.Client:
    return httpx.Client(timeout=12.0)


def normalize_travel_mode(mode: str | None) -> str:
    value = (mode or "DRIVE").strip().upper().replace("-", "_").replace(" ", "_")
    if value in {"BIKE", "MOTORCYCLE", "SCOOTER", "TWO_WHEEL", "TWOWHEELER"}:
        value = "TWO_WHEELER"
    if value not in TRAVEL_MODES:
        return "DRIVE"
    return value


def maps_travel_mode_param(mode: str) -> str:
    """Google Maps URL travelmode query value."""
    return {
        "DRIVE": "driving",
        "TWO_WHEELER": "two-wheeler",
        "WALK": "walking",
        "BICYCLE": "bicycling",
        "TRANSIT": "transit",
    }.get(normalize_travel_mode(mode), "driving")


def navigate_url(
    *,
    dest_lat: float,
    dest_lng: float,
    dest_label: str = "",
    origin_lat: float | None = None,
    origin_lng: float | None = None,
    travel_mode: str = "DRIVE",
) -> str:
    """Key-free Google Maps directions link (Navigate now)."""
    params: dict[str, str] = {
        "api": "1",
        "destination": f"{dest_lat},{dest_lng}",
        "travelmode": maps_travel_mode_param(travel_mode),
    }
    if dest_label:
        params["destination"] = f"{dest_lat},{dest_lng}"
    if origin_lat is not None and origin_lng is not None:
        params["origin"] = f"{origin_lat},{origin_lng}"
    return f"https://www.google.com/maps/dir/?{urlencode(params)}"


def search_map_url(*, lat: float, lng: float, label: str = "Emergency location") -> str:
    q = urlencode({"api": "1", "query": f"{lat},{lng}"})
    return f"https://www.google.com/maps/search/?{q}"


def autocomplete_places(query: str, limit: int = 8) -> list[dict[str, Any]]:
    key = _key()
    if not key:
        return []
    q = (query or "").strip()
    if len(q) < 2:
        return []

    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": key,
        "X-Goog-FieldMask": (
            "suggestions.placePrediction.placeId,"
            "suggestions.placePrediction.text,"
            "suggestions.placePrediction.structuredFormat"
        ),
    }
    body = {
        "input": q,
        "includedRegionCodes": ["in"],
        "languageCode": "en",
    }
    try:
        with _client() as client:
            response = client.post(PLACES_AUTOCOMPLETE, headers=headers, json=body)
            response.raise_for_status()
            payload = response.json()
    except Exception as exc:  # noqa: BLE001
        return [{"error": f"Places autocomplete failed: {exc}"}]

    items: list[dict[str, Any]] = []
    for suggestion in payload.get("suggestions") or []:
        prediction = suggestion.get("placePrediction") or {}
        place_id = prediction.get("placeId")
        if not place_id:
            continue
        text = ((prediction.get("text") or {}).get("text")) or ""
        structured = prediction.get("structuredFormat") or {}
        main = ((structured.get("mainText") or {}).get("text")) or text
        secondary = ((structured.get("secondaryText") or {}).get("text")) or ""
        items.append(
            {
                "id": place_id,
                "placeId": place_id,
                "name": main,
                "state": secondary,
                "description": text,
                "source": "google_places",
            }
        )
        if len(items) >= limit:
            break
    return items


def place_details(place_id: str, *, rich: bool = False) -> dict[str, Any] | None:
    key = _key()
    if not key or not place_id:
        return None

    fields = "id,displayName,formattedAddress,location"
    if rich:
        fields += ",nationalPhoneNumber,internationalPhoneNumber,regularOpeningHours,currentOpeningHours,shortFormattedAddress,types"

    # Places IDs from New API may be "places/XXXX"
    resource = place_id if place_id.startswith("places/") else f"places/{place_id}"
    headers = {
        "X-Goog-Api-Key": key,
        "X-Goog-FieldMask": fields,
    }
    url = f"https://places.googleapis.com/v1/{resource}"
    try:
        with _client() as client:
            response = client.get(url, headers=headers)
            response.raise_for_status()
            payload = response.json()
    except Exception:  # noqa: BLE001
        return None

    location = payload.get("location") or {}
    lat = location.get("latitude")
    lng = location.get("longitude")
    name = ((payload.get("displayName") or {}).get("text")) or payload.get("formattedAddress") or "Selected location"
    open_now = None
    hours = payload.get("currentOpeningHours") or payload.get("regularOpeningHours") or {}
    if "openNow" in hours:
        open_now = bool(hours.get("openNow"))

    result = {
        "id": payload.get("id") or place_id,
        "placeId": place_id.replace("places/", ""),
        "name": name,
        "address": payload.get("formattedAddress") or payload.get("shortFormattedAddress") or name,
        "state": "",
        "lat": float(lat) if lat is not None else None,
        "lng": float(lng) if lng is not None else None,
        "phone": payload.get("nationalPhoneNumber") or payload.get("internationalPhoneNumber") or "",
        "openNow": open_now,
        "types": payload.get("types") or [],
        "source": "google_places",
    }
    if result["lat"] is None or result["lng"] is None:
        if not rich:
            return None
    return result


def approximate_location() -> dict[str, Any] | None:
    """
    Network/IP-based location via Google Geolocation API.

    Useful when the browser never shows a GPS permission prompt
    (common in embedded previews) or GPS times out.
    """
    key = _key()
    if not key:
        return None
    try:
        with _client() as client:
            response = client.post(
                GEOLOCATE,
                params={"key": key},
                json={"considerIp": True},
            )
            if response.status_code != 200:
                return None
            payload = response.json() or {}
            loc = payload.get("location") or {}
            lat, lng = loc.get("lat"), loc.get("lng")
            if lat is None or lng is None:
                return None
            accuracy = payload.get("accuracy")
            labeled = reverse_geocode(float(lat), float(lng))
            return {
                "id": "approx",
                "name": labeled.get("name") or "Approximate location",
                "address": labeled.get("address")
                or f"{float(lat):.5f}, {float(lng):.5f}",
                "lat": float(lat),
                "lng": float(lng),
                "accuracyMeters": accuracy,
                "placeId": labeled.get("placeId"),
                "source": "google_geolocation",
                "approximate": True,
            }
    except Exception:  # noqa: BLE001
        return None


def reverse_geocode(lat: float, lng: float) -> dict[str, Any]:
    """Human-readable label for GPS coordinates."""
    key = _key()
    fallback = {
        "name": "Current location",
        "address": f"{lat:.5f}, {lng:.5f}",
        "lat": lat,
        "lng": lng,
        "source": "coordinates",
    }
    if not key:
        return fallback

    # Prefer Geocoding API when available
    try:
        with _client() as client:
            response = client.get(
                GEOCODE,
                params={"latlng": f"{lat},{lng}", "key": key, "language": "en"},
            )
            if response.status_code == 200:
                payload = response.json()
                if payload.get("status") == "OK" and payload.get("results"):
                    top = payload["results"][0]
                    comps = top.get("address_components") or []
                    locality = next(
                        (
                            c["long_name"]
                            for c in comps
                            if "locality" in c.get("types", [])
                            or "sublocality" in c.get("types", [])
                            or "neighborhood" in c.get("types", [])
                        ),
                        None,
                    )
                    return {
                        "name": locality or (top.get("formatted_address") or "Current location").split(",")[0],
                        "address": top.get("formatted_address") or fallback["address"],
                        "lat": lat,
                        "lng": lng,
                        "placeId": top.get("place_id"),
                        "source": "google_geocode",
                    }
    except Exception:  # noqa: BLE001
        pass

    # Fallback: nearest Places result
    nearby = nearby_places(lat, lng, kind="landmark", radius_m=400, limit=1)
    if nearby:
        spot = nearby[0]
        return {
            "name": f"Near {spot['name']}",
            "address": spot.get("address") or spot["name"],
            "lat": lat,
            "lng": lng,
            "placeId": spot.get("placeId"),
            "source": "google_places_nearby",
        }
    return fallback


def nearby_places(
    lat: float,
    lng: float,
    *,
    kind: str = "pharmacy",
    radius_m: int = 2500,
    limit: int = 6,
) -> list[dict[str, Any]]:
    key = _key()
    if not key:
        return []

    included = NEARBY_TYPES.get(kind) or NEARBY_TYPES["pharmacy"]
    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": key,
        "X-Goog-FieldMask": (
            "places.id,places.displayName,places.formattedAddress,"
            "places.location,places.nationalPhoneNumber,places.currentOpeningHours,"
            "places.types,places.shortFormattedAddress"
        ),
    }
    body = {
        "includedTypes": included,
        "maxResultCount": min(max(limit, 1), 10),
        "rankPreference": "DISTANCE",
        "locationRestriction": {
            "circle": {
                "center": {"latitude": lat, "longitude": lng},
                "radius": float(radius_m),
            }
        },
        "languageCode": "en",
    }
    try:
        with _client() as client:
            response = client.post(PLACES_NEARBY, headers=headers, json=body)
            response.raise_for_status()
            payload = response.json()
    except Exception:  # noqa: BLE001
        return []

    items: list[dict[str, Any]] = []
    for place in payload.get("places") or []:
        loc = place.get("location") or {}
        plat, plng = loc.get("latitude"), loc.get("longitude")
        if plat is None or plng is None:
            continue
        hours = place.get("currentOpeningHours") or {}
        place_id = (place.get("id") or "").replace("places/", "")
        items.append(
            {
                "id": place_id,
                "placeId": place_id,
                "name": ((place.get("displayName") or {}).get("text")) or "Place",
                "address": place.get("shortFormattedAddress")
                or place.get("formattedAddress")
                or "",
                "lat": float(plat),
                "lng": float(plng),
                "phone": place.get("nationalPhoneNumber") or "",
                "openNow": hours.get("openNow"),
                "types": place.get("types") or [],
                "kind": kind,
                "navigateUrl": navigate_url(
                    dest_lat=float(plat),
                    dest_lng=float(plng),
                    origin_lat=lat,
                    origin_lng=lng,
                ),
                "source": "google_places",
            }
        )
    return items


def find_place_match(
    *,
    name: str,
    lat: float | None,
    lng: float | None,
    address: str | None = None,
) -> dict[str, Any] | None:
    """Text search near a hospital to pull phone / open-now from Places."""
    key = _key()
    if not key or not name:
        return None

    query = name
    if address:
        query = f"{name} {address}"

    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": key,
        "X-Goog-FieldMask": (
            "places.id,places.displayName,places.formattedAddress,"
            "places.location,places.nationalPhoneNumber,places.internationalPhoneNumber,"
            "places.currentOpeningHours,places.regularOpeningHours"
        ),
    }
    body: dict[str, Any] = {
        "textQuery": query,
        "languageCode": "en",
        "pageSize": 1,
        "includedType": "hospital",
    }
    if lat is not None and lng is not None:
        body["locationBias"] = {
            "circle": {
                "center": {"latitude": lat, "longitude": lng},
                "radius": 1500.0,
            }
        }

    try:
        with _client() as client:
            response = client.post(PLACES_TEXT, headers=headers, json=body)
            response.raise_for_status()
            places = (response.json() or {}).get("places") or []
    except Exception:  # noqa: BLE001
        return None
    if not places:
        return None

    place = places[0]
    hours = place.get("currentOpeningHours") or place.get("regularOpeningHours") or {}
    loc = place.get("location") or {}
    return {
        "placeId": (place.get("id") or "").replace("places/", ""),
        "phone": place.get("nationalPhoneNumber")
        or place.get("internationalPhoneNumber")
        or "",
        "openNow": hours.get("openNow"),
        "address": place.get("formattedAddress"),
        "lat": loc.get("latitude"),
        "lng": loc.get("longitude"),
        "source": "google_places",
    }


def attach_navigate_urls(
    hospitals: list[dict[str, Any]],
    *,
    origin: dict[str, float] | None = None,
    travel_mode: str = "DRIVE",
) -> None:
    mode = normalize_travel_mode(travel_mode)
    for hospital in hospitals:
        if hospital.get("lat") is None or hospital.get("lng") is None:
            continue
        hospital["navigateUrl"] = navigate_url(
            dest_lat=float(hospital["lat"]),
            dest_lng=float(hospital["lng"]),
            dest_label=str(hospital.get("name") or ""),
            origin_lat=(origin or {}).get("lat"),
            origin_lng=(origin or {}).get("lng"),
            travel_mode=mode,
        )


def enrich_hospital_places(
    hospitals: list[dict[str, Any]],
    *,
    limit: int = 5,
    origin: dict[str, float] | None = None,
    travel_mode: str = "DRIVE",
) -> dict[str, Any]:
    """Fill missing phone / openNow from Places for the top shortlist."""
    meta = {"enrichedCount": 0, "error": None}
    mode = normalize_travel_mode(travel_mode)
    attach_navigate_urls(hospitals, origin=origin, travel_mode=mode)

    if not _key() or not hospitals:
        return meta

    for hospital in hospitals[:limit]:
        try:
            match = find_place_match(
                name=str(hospital.get("name") or ""),
                lat=hospital.get("lat"),
                lng=hospital.get("lng"),
                address=hospital.get("address") or hospital.get("area"),
            )
            if not match:
                continue
            if not (hospital.get("phone") or "").strip() and match.get("phone"):
                hospital["phone"] = match["phone"]
                hospital["phoneSource"] = "google_places"
            if match.get("openNow") is not None:
                hospital["openNow"] = bool(match["openNow"])
                hospital["openNowSource"] = "google_places"
            if match.get("placeId"):
                hospital["googlePlaceId"] = match["placeId"]
            meta["enrichedCount"] += 1
        except Exception as exc:  # noqa: BLE001
            meta["error"] = str(exc)
    return meta


def validate_address(address: str, *, region_code: str = "IN") -> dict[str, Any]:
    key = _key()
    raw = (address or "").strip()
    if not raw:
        return {"ok": False, "error": "Address is empty", "source": "local"}
    if not key:
        return {
            "ok": True,
            "input": raw,
            "formattedAddress": raw,
            "validated": False,
            "note": "API_GMAPS not set — address accepted without Google validation",
            "source": "local",
        }

    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": key,
    }
    body = {
        "address": {
            "regionCode": region_code,
            "addressLines": [raw],
        },
        "enableUspsCass": False,
    }
    try:
        with _client() as client:
            response = client.post(ADDRESS_VALIDATE, headers=headers, json=body)
            response.raise_for_status()
            payload = response.json()
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": str(exc), "input": raw, "source": "google_address_validation"}

    result = payload.get("result") or {}
    verdict = result.get("verdict") or {}
    address = result.get("address") or {}
    geocode = result.get("geocode") or {}
    location = (geocode.get("location") or {}) if geocode else {}
    formatted = address.get("formattedAddress") or raw
    ok = bool(
        verdict.get("addressComplete")
        or verdict.get("hasInferredComponents")
        or verdict.get("validationGranularity")
        or formatted
    )
    return {
        "ok": ok,
        "validated": True,
        "input": raw,
        "formattedAddress": formatted,
        "verdict": verdict,
        "lat": location.get("latitude"),
        "lng": location.get("longitude"),
        "placeId": (geocode.get("placeId") if geocode else None),
        "source": "google_address_validation",
    }


def embed_map_url(
    *,
    lat: float,
    lng: float,
    zoom: int = 14,
    markers: list[dict[str, Any]] | None = None,
) -> str | None:
    key = _key()
    if not key:
        return None
    # Multi-marker: Static Maps works better than Embed view
    if markers:
        return static_compare_url(lat=lat, lng=lng, markers=markers, zoom=zoom)
    params = {
        "key": key,
        "center": f"{lat},{lng}",
        "zoom": str(zoom),
        "maptype": "roadmap",
    }
    return f"https://www.google.com/maps/embed/v1/view?{urlencode(params)}"


def static_compare_url(
    *,
    lat: float,
    lng: float,
    markers: list[dict[str, Any]],
    zoom: int = 13,
) -> str | None:
    """Maps Static API image URL with origin + top hospital pins."""
    key = _key()
    if not key:
        return None
    parts = [
        f"markers=color:black%7Clabel:Y%7C{lat},{lng}",
    ]
    labels = "123456789"
    for i, marker in enumerate(markers[:5]):
        mlat, mlng = marker.get("lat"), marker.get("lng")
        if mlat is None or mlng is None:
            continue
        label = labels[i] if i < len(labels) else str(i + 1)
        parts.append(f"markers=color:0x243D56%7Clabel:{label}%7C{mlat},{mlng}")
    query = "&".join(
        [
            f"size=640x280",
            f"scale=2",
            f"zoom={zoom}",
            f"maptype=roadmap",
            *parts,
            f"key={key}",
        ]
    )
    return f"https://maps.googleapis.com/maps/api/staticmap?{query}"


def enrich_with_driving_times(
    origin: dict[str, float],
    hospitals: list[dict[str, Any]],
    *,
    limit: int = MAX_ROUTE_DESTINATIONS,
    travel_mode: str = "DRIVE",
) -> dict[str, Any]:
    key = _key()
    mode = normalize_travel_mode(travel_mode)
    meta: dict[str, Any] = {
        "usedGoogleRoutes": False,
        "routedCount": 0,
        "travelMode": mode,
        "error": None,
    }
    if not key or not hospitals:
        return meta

    shortlist = hospitals[: max(1, min(limit, MAX_ROUTE_DESTINATIONS))]
    destinations = [
        {
            "waypoint": {
                "location": {
                    "latLng": {
                        "latitude": float(hospital["lat"]),
                        "longitude": float(hospital["lng"]),
                    }
                }
            }
        }
        for hospital in shortlist
    ]

    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": key,
        "X-Goog-FieldMask": (
            "originIndex,destinationIndex,duration,distanceMeters,status,condition"
        ),
    }
    body: dict[str, Any] = {
        "origins": [
            {
                "waypoint": {
                    "location": {
                        "latLng": {
                            "latitude": float(origin["lat"]),
                            "longitude": float(origin["lng"]),
                        }
                    }
                }
            }
        ],
        "destinations": destinations,
        "travelMode": mode,
    }
    if mode in {"DRIVE", "TWO_WHEELER"}:
        body["routingPreference"] = "TRAFFIC_AWARE"

    try:
        with _client() as client:
            response = client.post(ROUTE_MATRIX, headers=headers, json=body)
            response.raise_for_status()
            rows = response.json()
            if not isinstance(rows, list):
                rows = rows.get("rows") or []
    except Exception as exc:  # noqa: BLE001
        meta["error"] = str(exc)
        return meta

    applied = 0
    for row in rows:
        if row.get("condition") not in (None, "ROUTE_EXISTS"):
            continue
        dest_index = row.get("destinationIndex")
        if dest_index is None or dest_index >= len(shortlist):
            continue
        status = row.get("status") or {}
        if status.get("code") not in (None, 0):
            continue

        hospital = shortlist[dest_index]
        meters = row.get("distanceMeters")
        duration = row.get("duration") or ""
        seconds = None
        if isinstance(duration, str) and duration.endswith("s"):
            try:
                seconds = float(duration[:-1])
            except ValueError:
                seconds = None
        elif isinstance(duration, dict) and "seconds" in duration:
            seconds = float(duration["seconds"])

        if meters is not None:
            hospital["dist"] = round(float(meters) / 1000.0, 1)
            hospital["roadDistanceKm"] = hospital["dist"]
        if seconds is not None:
            hospital["eta"] = max(1, round(seconds / 60.0))
            hospital["etaSource"] = "google_routes"
            hospital["travelMode"] = mode
            applied += 1
        else:
            hospital.setdefault("etaSource", "estimate")

        hospital["navigateUrl"] = navigate_url(
            dest_lat=float(hospital["lat"]),
            dest_lng=float(hospital["lng"]),
            dest_label=str(hospital.get("name") or ""),
            origin_lat=float(origin["lat"]),
            origin_lng=float(origin["lng"]),
            travel_mode=mode,
        )

    meta["usedGoogleRoutes"] = applied > 0
    meta["routedCount"] = applied
    return meta
