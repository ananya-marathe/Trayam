"""
Core Trayam logic reused from trayati-python/trayati.py.

Kept as pure functions so the API and database layers stay simple.
"""

from __future__ import annotations

import math
from typing import Any


def haversine_km(a: dict[str, float], b: dict[str, float]) -> float:
    """Great-circle distance in km between two {lat, lng} points."""
    radius = 6371.0
    d_lat = math.radians(b["lat"] - a["lat"])
    d_lng = math.radians(b["lng"] - a["lng"])
    s = (
        math.sin(d_lat / 2) ** 2
        + math.cos(math.radians(a["lat"]))
        * math.cos(math.radians(b["lat"]))
        * math.sin(d_lng / 2) ** 2
    )
    return radius * 2 * math.atan2(math.sqrt(s), math.sqrt(1 - s))


def eta_min(km: float) -> int:
    """Rough driving time at ~24 km/h urban speed (minimum 3 min)."""
    return max(3, round((km / 24) * 60))


def health_payload(card: dict[str, Any]) -> str:
    """Build the plain-text string encoded into the health-card QR."""
    contacts = card.get("contacts") or []
    emergency_contacts = " | ".join(
        "%s (%s) %s"
        % (c.get("name", ""), c.get("relation", ""), c.get("phone", ""))
        for c in contacts
        if c.get("name")
    )
    lines = [
        "TRAYAM EMERGENCY HEALTH CARD",
        "Name: %s" % card.get("name", ""),
        "Age: %s  Sex: %s  Blood: %s"
        % (card.get("age", ""), card.get("sex", ""), card.get("blood", card.get("bloodGroup", ""))),
        "Allergies: %s" % (card.get("allergies") or "None known"),
        "Conditions: %s" % (card.get("conditions") or "None"),
        "Medications: %s" % (card.get("meds", card.get("medicines")) or "None"),
        "Emergency: %s" % (emergency_contacts or "—"),
    ]
    return "\n".join(lines)


def rank_hospitals(
    hospitals: list[dict[str, Any]],
    origin: dict[str, float],
    emergency: dict[str, Any] | None = None,
    insurer_id: str | None = None,
    require_insurance: bool = False,
    require_24x7: bool = False,
    required_facility: str | None = None,
    max_distance_km: float | None = None,
) -> dict[str, Any]:
    """
    Rank hospitals for an emergency.

    Accepts flexible hospital shapes from either the old JSON prototype
    or Supabase rows (after normalisation).
    """
    def _is_unsure(em: dict[str, Any] | None) -> bool:
        if not em:
            return False
        eid = str(em.get("id") or "").lower()
        title = str(em.get("title") or em.get("name") or "").lower()
        return eid in {"unsure", "7"} or "not sure" in title

    # Unsure emergencies intentionally skip facility filtering.
    if _is_unsure(emergency):
        needed = None
        needed_set: set[str] = set()
    else:
        needed = required_facility
        if not needed and emergency:
            req = emergency.get("req") or emergency.get("required_facilities") or []
            if isinstance(req, list) and req:
                needed = req[0]
            else:
                needed = emergency.get("requiredFacility") or emergency.get("required_facility")
        needed_set = set()
        if emergency:
            for item in emergency.get("facilities") or emergency.get("requiredFacilities") or []:
                if item:
                    needed_set.add(str(item))
        if needed:
            needed_set.add(str(needed))

    results: list[dict[str, Any]] = []
    for hospital in hospitals:
        facilities = (
            hospital.get("facilities")
            or hospital.get("fac")
            or hospital.get("facility_keys")
            or []
        )
        insurers = hospital.get("insurers") or hospital.get("ins") or []
        facility_names = [str(f) for f in facilities]

        dist = haversine_km(
            origin,
            {"lat": float(hospital["lat"]), "lng": float(hospital["lng"])},
        )
        # MUST: hospital confirms at least one facility for this emergency type.
        if needed_set:
            matched_facilities = [f for f in facility_names if f in needed_set]
            has_required = bool(matched_facilities)
            has_primary = bool(needed) and needed in facility_names
        else:
            matched_facilities = []
            has_required = True
            has_primary = True

        insurer_ids = [str(x) for x in insurers]
        if not insurer_id:
            insurance_status = "unknown"
        elif not insurer_ids:
            insurance_status = "unknown"
        elif str(insurer_id) in insurer_ids:
            insurance_status = "yes"
        else:
            insurance_status = "no"

        entry = dict(hospital)
        entry.update(
            {
                "dist": round(dist, 1),
                "eta": eta_min(dist),
                "facilities": facilities,
                "insurers": insurers,
                "insuranceStatus": insurance_status,
                "insuranceAccepted": insurance_status == "yes",
                "hasRequired": has_required,
                "hasPrimaryFacility": has_primary,
                "matchedEmergencyFacilities": matched_facilities,
                "facilityDataIncomplete": bool(needed_set) and not facilities,
                "openNow": bool(hospital.get("openNow", hospital.get("open_now", True))),
                "has24x7": bool(
                    hospital.get("has24x7", hospital.get("has_24x7", hospital.get("is_24x7", True)))
                ),
            }
        )
        results.append(entry)

    if max_distance_km is not None:
        results = [h for h in results if h["dist"] <= max_distance_km]
    if require_24x7:
        results = [h for h in results if h["has24x7"]]
    if require_insurance and insurer_id:
        results = [h for h in results if h["insuranceAccepted"]]

    def _sort_key(h: dict[str, Any]) -> tuple:
        # Primary facility → fastest travel → insurance → distance.
        ins_weight = {"yes": 0, "unknown": 1, "no": 2}.get(
            h.get("insuranceStatus") or "unknown", 1
        )
        return (
            0 if h.get("hasPrimaryFacility") else 1,
            h.get("eta") if h.get("eta") is not None else 10**9,
            ins_weight,
            h.get("dist") if h.get("dist") is not None else 10**9,
        )

    matched = sorted((h for h in results if h["hasRequired"]), key=_sort_key)
    others = sorted((h for h in results if not h["hasRequired"]), key=_sort_key)
    return {
        "matched": matched,
        "others": others,
        "emergency": emergency,
        "critical": needed,
        "isSampleData": False,
    }
