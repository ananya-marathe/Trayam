"""
Live Supabase read/write for Trayam, matched to the existing schema.
"""

from __future__ import annotations

from typing import Any

from fastapi import HTTPException

from ..db import require_supabase
from ..logic import health_payload, rank_hospitals
from . import ai_rank, google_maps, schema_map


def inspect_schema() -> dict[str, Any]:
    client = require_supabase()
    discovered: dict[str, Any] = {"tables_checked": {}, "notes": []}

    for feature, table in schema_map.ACTIVE_MAP.items():
        try:
            response = client.table(table).select("*").limit(1).execute()
            rows = response.data or []
            count_res = client.table(table).select("id", count="exact").limit(1).execute()
            discovered["tables_checked"][table] = {
                "feature": feature,
                "exists": True,
                "sample_columns": list(rows[0].keys()) if rows else [],
                "approx_count": count_res.count,
            }
        except Exception as exc:  # noqa: BLE001
            discovered["tables_checked"][table] = {
                "feature": feature,
                "exists": False,
                "error": str(exc),
            }

    discovered["missing_features"] = schema_map.MISSING_TABLES
    discovered["active_map"] = schema_map.ACTIVE_MAP
    discovered["notes"].append(
        "Schema mapped to your existing Supabase tables. No tables were created or altered."
    )
    return discovered


def fetch_all(table: str, columns: str = "*", limit: int | None = None) -> list[dict[str, Any]]:
    client = require_supabase()
    try:
        query = client.table(table).select(columns)
        if limit is not None:
            query = query.limit(limit)
        response = query.execute()
        return response.data or []
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=f"Failed reading '{table}': {exc}") from exc


def fetch_one(table: str, id_value: Any, id_column: str = "id") -> dict[str, Any] | None:
    client = require_supabase()
    try:
        response = (
            client.table(table).select("*").eq(id_column, id_value).limit(1).execute()
        )
        rows = response.data or []
        return rows[0] if rows else None
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(
            status_code=500, detail=f"Failed reading '{table}' {id_column}={id_value}: {exc}"
        ) from exc


def _normalize_hospital(row: dict[str, Any], facility_names: list[str], insurer_ids: list[Any]) -> dict[str, Any]:
    lat = row.get("latitude")
    lng = row.get("longitude")
    phone = row.get("emergency_phone") or row.get("phone") or row.get("telephone") or ""
    address_parts = [
        row.get("address"),
        row.get("landmark"),
        row.get("city"),
        row.get("state"),
        row.get("postal_code"),
    ]
    address = ", ".join(str(p) for p in address_parts if p)
    return {
        "id": str(row["id"]),
        "name": row.get("name") or "Hospital",
        "area": row.get("subdistrict") or row.get("district") or row.get("city") or "",
        "city": row.get("city") or "",
        "state": row.get("state") or "",
        "address": address,
        "lat": float(lat) if lat is not None else None,
        "lng": float(lng) if lng is not None else None,
        "phone": phone,
        "openNow": bool(row.get("emergency_24_7")),
        "has24x7": bool(row.get("emergency_24_7")),
        "facilities": facility_names,
        "insurers": [str(i) for i in insurer_ids],
        "emergencySuitable": bool(row.get("emergency_suitable", True)),
        "source": row.get("source"),
        "raw": {
            "total_beds": row.get("total_beds"),
            "website": row.get("website"),
            "is_verified": row.get("is_verified"),
        },
    }


def _facility_maps() -> tuple[dict[Any, str], dict[Any, list[dict[str, Any]]]]:
    facilities = fetch_all(schema_map.ACTIVE_MAP["facilities"])
    id_to_name = {f["id"]: f["name"] for f in facilities}
    by_emergency: dict[Any, list[dict[str, Any]]] = {}
    for link in fetch_all(schema_map.ACTIVE_MAP["emergencyFacilities"]):
        by_emergency.setdefault(link["emergency_type_id"], []).append(link)
    return id_to_name, by_emergency


def get_emergency_types() -> list[dict[str, Any]]:
    rows = fetch_all(schema_map.ACTIVE_MAP["emergencyTypes"])
    id_to_name, by_emergency = _facility_maps()
    icon_cycle = ["heart", "brain", "ambulance", "flame", "baby", "stethoscope", "help"]
    result = []
    for idx, row in enumerate(sorted(rows, key=lambda r: r.get("display_order") or 0)):
        links = by_emergency.get(row["id"], [])
        essential = [id_to_name.get(l["facility_id"], str(l["facility_id"])) for l in links if l.get("is_essential")]
        all_fac = [id_to_name.get(l["facility_id"], str(l["facility_id"])) for l in links]
        required = essential[0] if essential else (all_fac[0] if all_fac else "24/7 Emergency Department")
        result.append(
            {
                "id": str(row["id"]),
                "title": row.get("name") or f"Emergency {row['id']}",
                "name": row.get("name"),
                "icon": icon_cycle[idx % len(icon_cycle)],
                "display_order": row.get("display_order"),
                "facilities": all_fac,
                "requiredFacility": required,
                "requiredFacilities": essential or all_fac[:1],
            }
        )
    return result


def _insurer_ids_with_hospitals() -> set[Any]:
    """Distinct insurer ids that appear on at least one hospital_insurers row."""
    client = require_supabase()
    table = schema_map.ACTIVE_MAP["hospitalInsurers"]
    linked: set[Any] = set()
    start = 0
    while True:
        chunk = (
            client.table(table)
            .select("insurer_id")
            .range(start, start + 999)
            .execute()
            .data
            or []
        )
        for row in chunk:
            iid = row.get("insurer_id")
            if iid is not None:
                linked.add(iid)
        if len(chunk) < 1000:
            break
        start += 1000
    return linked


def get_insurers(*, only_with_hospitals: bool = True) -> list[dict[str, Any]]:
    rows = fetch_all(schema_map.ACTIVE_MAP["insurers"])
    if only_with_hospitals:
        linked = _insurer_ids_with_hospitals()
        rows = [r for r in rows if r.get("id") in linked]
    return [
        {
            "id": str(r["id"]),
            "name": r.get("name") or "",
            "provider_type": r.get("provider_type"),
        }
        for r in rows
    ]


# Prefer major metros in suggestions so the first hit is never a tiny island default.
_PRIORITY_CITIES = (
    "pune",
    "bengaluru",
    "bangalore",
    "mumbai",
    "delhi",
    "new delhi",
    "hyderabad",
    "chennai",
    "kolkata",
    "ahmedabad",
)


def get_locations(query: str | None = None, limit: int = 30) -> list[dict[str, Any]]:
    """Build suggested locations from distinct hospital cities near India."""
    client = require_supabase()
    table = schema_map.ACTIVE_MAP["hospitals"]
    rows: list[dict[str, Any]] = []

    try:
        if query:
            rows = (
                client.table(table)
                .select("city,state,latitude,longitude")
                .not_.is_("latitude", "null")
                .not_.is_("longitude", "null")
                .not_.is_("city", "null")
                .ilike("city", f"%{query}%")
                .limit(400)
                .execute()
                .data
                or []
            )
        else:
            # Seed with major cities first so suggestions aren't Andaman-first.
            for city_name in _PRIORITY_CITIES:
                chunk = (
                    client.table(table)
                    .select("city,state,latitude,longitude")
                    .not_.is_("latitude", "null")
                    .not_.is_("longitude", "null")
                    .ilike("city", f"%{city_name}%")
                    .limit(40)
                    .execute()
                    .data
                    or []
                )
                rows.extend(chunk)
            extra = (
                client.table(table)
                .select("city,state,latitude,longitude")
                .not_.is_("latitude", "null")
                .not_.is_("longitude", "null")
                .not_.is_("city", "null")
                .limit(500)
                .execute()
                .data
                or []
            )
            rows.extend(extra)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=f"Location query failed: {exc}") from exc

    seen: set[str] = set()
    out: list[dict[str, Any]] = []
    for row in rows:
        city = (row.get("city") or "").strip()
        state = (row.get("state") or "").strip()
        if not city:
            continue
        key = f"{city}|{state}".lower()
        if key in seen:
            continue
        seen.add(key)
        out.append(
            {
                "id": key.replace(" ", "-"),
                "name": f"{city}, {state}" if state else city,
                "city": city,
                "state": state,
                "lat": float(row["latitude"]),
                "lng": float(row["longitude"]),
            }
        )

    def _rank(item: dict[str, Any]) -> tuple:
        city = (item.get("city") or "").lower()
        for i, name in enumerate(_PRIORITY_CITIES):
            if name in city:
                return (0, i, item["name"])
        return (1, 99, item["name"])

    out.sort(key=_rank)
    return out[:limit]


def get_hospital(hospital_id: str) -> dict[str, Any] | None:
    row = fetch_one(schema_map.ACTIVE_MAP["hospitals"], int(hospital_id) if str(hospital_id).isdigit() else hospital_id)
    if not row:
        return None
    facility_names, insurer_ids = _hospital_links(row["id"])
    return _normalize_hospital(row, facility_names, insurer_ids)


def _hospital_links(hospital_id: Any) -> tuple[list[str], list[Any]]:
    client = require_supabase()
    id_to_name, _ = _facility_maps()
    fac_rows = (
        client.table(schema_map.ACTIVE_MAP["hospitalFacilities"])
        .select("facility_id")
        .eq("hospital_id", hospital_id)
        .execute()
        .data
        or []
    )
    ins_rows = (
        client.table(schema_map.ACTIVE_MAP["hospitalInsurers"])
        .select("insurer_id")
        .eq("hospital_id", hospital_id)
        .execute()
        .data
        or []
    )
    names = [id_to_name.get(r["facility_id"], str(r["facility_id"])) for r in fac_rows]
    insurers = [r["insurer_id"] for r in ins_rows]
    return names, insurers


def rank_nearby(
    *,
    lat: float,
    lng: float,
    emergency_id: str | None,
    insurer_id: str | None,
    require_insurance: bool,
    require_24x7: bool,
    required_facility: str | None,
    max_distance_km: float | None,
    city: str | None = None,
    travel_mode: str | None = "DRIVE",
    enrich_places: bool = True,
) -> dict[str, Any]:
    """
    Pull a geographic subset of hospitals from Supabase, attach facilities,
    then rank with the reused trayati logic + Google travel times.
    """
    client = require_supabase()
    mode = google_maps.normalize_travel_mode(travel_mode)
    radius = max_distance_km if max_distance_km is not None else 25.0
    # rough degree window (~111 km per degree latitude)
    delta = max(radius / 111.0, 0.05)

    try:
        query = (
            client.table(schema_map.ACTIVE_MAP["hospitals"])
            .select("*")
            .not_.is_("latitude", "null")
            .not_.is_("longitude", "null")
            .gte("latitude", lat - delta)
            .lte("latitude", lat + delta)
            .gte("longitude", lng - delta)
            .lte("longitude", lng + delta)
            .eq("emergency_suitable", True)
            .limit(400)
        )
        if city:
            query = query.ilike("city", f"%{city}%")
        rows = query.execute().data or []
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=f"Hospital query failed: {exc}") from exc

    # Prefetch facility links for these hospitals
    hospital_ids = [r["id"] for r in rows]
    id_to_name, by_emergency = _facility_maps()
    fac_by_hospital: dict[Any, list[str]] = {hid: [] for hid in hospital_ids}
    ins_by_hospital: dict[Any, list[Any]] = {hid: [] for hid in hospital_ids}

    if hospital_ids:
        # chunk to avoid huge IN filters
        for i in range(0, len(hospital_ids), 150):
            chunk = hospital_ids[i : i + 150]
            fac_rows = (
                client.table(schema_map.ACTIVE_MAP["hospitalFacilities"])
                .select("hospital_id,facility_id")
                .in_("hospital_id", chunk)
                .execute()
                .data
                or []
            )
            for fr in fac_rows:
                fac_by_hospital.setdefault(fr["hospital_id"], []).append(
                    id_to_name.get(fr["facility_id"], str(fr["facility_id"]))
                )
            ins_rows = (
                client.table(schema_map.ACTIVE_MAP["hospitalInsurers"])
                .select("hospital_id,insurer_id")
                .in_("hospital_id", chunk)
                .execute()
                .data
                or []
            )
            for ir in ins_rows:
                ins_by_hospital.setdefault(ir["hospital_id"], []).append(ir["insurer_id"])

    hospitals = [
        _normalize_hospital(
            row,
            fac_by_hospital.get(row["id"], []),
            ins_by_hospital.get(row["id"], []),
        )
        for row in rows
        if row.get("latitude") is not None and row.get("longitude") is not None
    ]

    emergency = None
    if emergency_id is not None:
        types = get_emergency_types()
        emergency = next((t for t in types if t["id"] == str(emergency_id)), None)

    def _is_unsure(em: dict[str, Any] | None) -> bool:
        if not em:
            return False
        eid = str(em.get("id") or "").lower()
        title = str(em.get("title") or em.get("name") or "").lower()
        return eid in {"unsure", "7"} or "not sure" in title

    # "I'm not sure" must surface every nearby hospital, not a facility subset.
    if _is_unsure(emergency):
        needed_facility = None
    elif required_facility:
        needed_facility = required_facility
    else:
        needed_facility = (emergency or {}).get("requiredFacility")

    ranked = rank_hospitals(
        hospitals=hospitals,
        origin={"lat": lat, "lng": lng},
        # Keep emergency metadata so facility-set matching works; unsure skips MUST inside logic.
        emergency=emergency,
        insurer_id=str(insurer_id) if insurer_id is not None else None,
        require_insurance=require_insurance,
        require_24x7=require_24x7,
        required_facility=None if _is_unsure(emergency) else needed_facility,
        max_distance_km=max_distance_km,
    )

    # Haversine first → Routes API travel times → Places phone/open-now → priority sort.
    origin = {"lat": lat, "lng": lng}
    pool = list(ranked["matched"] or []) + list(ranked["others"] or [])
    route_meta = google_maps.enrich_with_driving_times(
        origin, pool, travel_mode=mode
    )

    places_meta: dict[str, Any] = {"enrichedCount": 0}
    if enrich_places:
        places_meta = google_maps.enrich_hospital_places(
            pool,
            limit=5,
            origin=origin,
            travel_mode=mode,
        )
    else:
        google_maps.attach_navigate_urls(pool, origin=origin, travel_mode=mode)
    google_maps.attach_navigate_urls(pool, origin=origin, travel_mode=mode)

    require_facilities = not _is_unsure(emergency) and bool(needed_facility)
    matched, overflow, priority_meta = ai_rank.prioritize_hospitals(
        pool,
        emergency=emergency,
        insurer_id=str(insurer_id) if insurer_id is not None else None,
        required_facility=needed_facility,
        require_facilities=require_facilities,
    )

    # Prefer ≤20 min + required facilities. If that pool is empty in an
    # emergency, still surface facility-capable hospitals outside the window.
    if matched:
        ranked["matched"] = matched
        ranked["others"] = overflow
        ranked["travelWindowNote"] = None
    else:
        ranked["matched"] = overflow
        ranked["others"] = []
        ranked["travelWindowNote"] = (
            "No hospitals with the needed care were under 20 minutes. "
            "Showing the next-closest capable options."
            if overflow
            else None
        )

    display = ranked["matched"] or []
    top3 = display[:3]
    compare_map = google_maps.static_compare_url(lat=lat, lng=lng, markers=top3)
    ranked["topCompare"] = [
        {
            "id": h.get("id"),
            "name": h.get("name"),
            "dist": h.get("dist"),
            "eta": h.get("eta"),
            "insuranceAccepted": h.get("insuranceAccepted"),
            "insuranceStatus": h.get("insuranceStatus"),
            "hasRequired": h.get("hasRequired"),
            "bestMatch": h.get("bestMatch"),
            "priorityRank": h.get("priorityRank"),
            "facilities": (h.get("facilities") or [])[:3],
            "phone": h.get("phone"),
            "openNow": h.get("openNow"),
            "navigateUrl": h.get("navigateUrl"),
            "lat": h.get("lat"),
            "lng": h.get("lng"),
        }
        for h in top3
    ]
    ranked["compareMapUrl"] = compare_map
    ranked["source"] = "supabase"
    ranked["candidateCount"] = len(hospitals)
    ranked["travelMode"] = mode
    ranked["priority"] = priority_meta
    ranked["googleMaps"] = {**route_meta, "places": places_meta}
    return ranked


def _compose_health_card(profile: dict[str, Any]) -> dict[str, Any]:
    pid = profile["id"]
    client = require_supabase()
    contacts = (
        client.table(schema_map.ACTIVE_MAP["emergencyContacts"])
        .select("*")
        .eq("health_profile_id", pid)
        .order("priority")
        .execute()
        .data
        or []
    )
    allergies = (
        client.table(schema_map.ACTIVE_MAP["allergies"])
        .select("*")
        .eq("health_profile_id", pid)
        .execute()
        .data
        or []
    )
    conditions = (
        client.table(schema_map.ACTIVE_MAP["medicalConditions"])
        .select("*")
        .eq("health_profile_id", pid)
        .execute()
        .data
        or []
    )
    meds = (
        client.table(schema_map.ACTIVE_MAP["medications"])
        .select("*")
        .eq("health_profile_id", pid)
        .execute()
        .data
        or []
    )
    surgeries = (
        client.table(schema_map.ACTIVE_MAP["surgeries"])
        .select("*")
        .eq("health_profile_id", pid)
        .execute()
        .data
        or []
    )
    policies = (
        client.table(schema_map.ACTIVE_MAP["insurancePolicies"])
        .select("*")
        .eq("health_profile_id", pid)
        .execute()
        .data
        or []
    )
    primary_policy = next((p for p in policies if p.get("is_primary")), policies[0] if policies else None)

    return {
        "id": pid,
        "created": True,
        "name": profile.get("full_name") or "",
        "dateOfBirth": profile.get("date_of_birth") or "",
        "sex": profile.get("sex") or "",
        "blood": profile.get("blood_group") or "",
        "bloodGroup": profile.get("blood_group") or "",
        "abha": profile.get("abha_number") or "",
        "allergies": ", ".join(a.get("allergy_name") or "" for a in allergies if a.get("allergy_name")),
        "conditions": ", ".join(c.get("condition_name") or "" for c in conditions if c.get("condition_name")),
        "medicines": ", ".join(
            (m.get("medication_name") or "")
            + (f" — {m['dosage']}" if m.get("dosage") else "")
            for m in meds
            if m.get("medication_name")
        ),
        "meds": ", ".join(m.get("medication_name") or "" for m in meds if m.get("medication_name")),
        "surgeries": ", ".join(s.get("procedure_name") or "" for s in surgeries if s.get("procedure_name")),
        "organDonor": bool(profile.get("organ_donor")),
        "insurerId": str(primary_policy["insurer_id"]) if primary_policy and primary_policy.get("insurer_id") else "",
        "policyNumber": (primary_policy or {}).get("policy_number") or "",
        "policy": (primary_policy or {}).get("policy_number") or "",
        "coverageAmount": "",
        "doctor": profile.get("primary_doctor_name") or "",
        "doctorPhone": profile.get("primary_doctor_phone") or "",
        "contacts": [
            {
                "name": c.get("full_name") or "",
                "relation": c.get("relationship") or "",
                "phone": c.get("phone") or "",
            }
            for c in contacts
        ],
        "source": "supabase",
    }


# Temporary single-device demo owner until Supabase Auth is added.
# Must be a UUID because health_profiles.owner_user_id is uuid-typed
# and FK-references auth.users.
DEMO_OWNER_USER_ID = "00000000-0000-4000-8000-000000000001"
DEMO_OWNER_EMAIL = "demo@trayam.local"


def ensure_demo_owner(client: Any | None = None) -> str:
    """Ensure the demo auth.users row exists so health_profiles FK inserts work."""
    sb = client or require_supabase()
    try:
        users = sb.auth.admin.list_users()
        for user in users or []:
            if getattr(user, "id", None) == DEMO_OWNER_USER_ID:
                return DEMO_OWNER_USER_ID
            if getattr(user, "email", None) == DEMO_OWNER_EMAIL:
                return str(user.id)
    except Exception:  # noqa: BLE001
        # Fall through to create; create_user will surface a real error if needed.
        pass

    try:
        created = sb.auth.admin.create_user(
            {
                "id": DEMO_OWNER_USER_ID,
                "email": DEMO_OWNER_EMAIL,
                "password": "TrayamDemo!2026",
                "email_confirm": True,
                "user_metadata": {"full_name": "Trayam Demo"},
            }
        )
        user = getattr(created, "user", created)
        return str(getattr(user, "id", DEMO_OWNER_USER_ID))
    except Exception as exc:  # noqa: BLE001
        # If the user already exists under another code path, keep the fixed id.
        message = str(exc).lower()
        if "already" in message or "exists" in message:
            return DEMO_OWNER_USER_ID
        raise HTTPException(
            status_code=500, detail=f"Failed ensuring demo auth user: {exc}"
        ) from exc


def get_health_card(owner_user_id: str | None = None) -> dict[str, Any]:
    client = require_supabase()
    owner_user_id = owner_user_id or ensure_demo_owner(client)
    try:
        rows = (
            client.table(schema_map.ACTIVE_MAP["healthCard"])
            .select("*")
            .eq("owner_user_id", owner_user_id)
            .limit(1)
            .execute()
            .data
            or []
        )
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=f"Failed reading health profile: {exc}") from exc
    if not rows:
        return {"created": False, "source": "supabase"}
    return _compose_health_card(rows[0])


def save_health_card(card: dict[str, Any], owner_user_id: str | None = None) -> dict[str, Any]:
    client = require_supabase()
    owner_user_id = owner_user_id or ensure_demo_owner(client)
    table = schema_map.ACTIVE_MAP["healthCard"]

    existing = (
        client.table(table)
        .select("id")
        .eq("owner_user_id", owner_user_id)
        .limit(1)
        .execute()
        .data
        or []
    )

    profile_payload = {
        "owner_user_id": owner_user_id,
        "full_name": card.get("name") or "",
        "date_of_birth": card.get("dateOfBirth") or None,
        "sex": card.get("sex") or None,
        "blood_group": card.get("blood") or card.get("bloodGroup") or None,
        "organ_donor": bool(card.get("organDonor")),
        "abha_number": card.get("abha") or None,
        "primary_doctor_name": card.get("doctor") or None,
        "primary_doctor_phone": card.get("doctorPhone") or None,
        "relationship_to_owner": "self",
    }

    try:
        if existing:
            pid = existing[0]["id"]
            client.table(table).update(profile_payload).eq("id", pid).execute()
        else:
            inserted = client.table(table).insert(profile_payload).execute().data
            if not inserted:
                raise HTTPException(status_code=500, detail="Health profile insert returned no row")
            pid = inserted[0]["id"]
    except HTTPException:
        raise
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=f"Failed saving health profile: {exc}") from exc

    # Replace child records simply (delete + insert)
    def _replace(child_table: str, rows: list[dict[str, Any]]):
        client.table(child_table).delete().eq("health_profile_id", pid).execute()
        if rows:
            client.table(child_table).insert(rows).execute()

    allergy_text = (card.get("allergies") or "").strip()
    condition_text = (card.get("conditions") or "").strip()
    meds_text = (card.get("medicines") or card.get("meds") or "").strip()
    surgery_text = (card.get("surgeries") or "").strip()

    try:
        _replace(
            schema_map.ACTIVE_MAP["allergies"],
            [
                {"health_profile_id": pid, "allergy_name": part.strip(), "severity": None, "notes": None}
                for part in allergy_text.split(",")
                if part.strip() and part.strip().lower() != "none"
            ],
        )
        _replace(
            schema_map.ACTIVE_MAP["medicalConditions"],
            [
                {"health_profile_id": pid, "condition_name": part.strip(), "notes": None}
                for part in condition_text.split(",")
                if part.strip() and part.strip().lower() != "none"
            ],
        )
        _replace(
            schema_map.ACTIVE_MAP["medications"],
            [
                {
                    "health_profile_id": pid,
                    "medication_name": part.strip(),
                    "dosage": None,
                    "frequency": None,
                    "notes": None,
                }
                for part in meds_text.split(",")
                if part.strip() and part.strip().lower() != "none"
            ],
        )
        _replace(
            schema_map.ACTIVE_MAP["surgeries"],
            [
                {
                    "health_profile_id": pid,
                    "procedure_name": part.strip(),
                    "surgery_date": None,
                    "notes": None,
                }
                for part in surgery_text.split(",")
                if part.strip() and part.strip().lower() not in {"none", "n/a"}
            ],
        )

        contact_rows = []
        for i, c in enumerate(card.get("contacts") or []):
            if not (c.get("name") or "").strip():
                continue
            contact_rows.append(
                {
                    "health_profile_id": pid,
                    "full_name": c.get("name") or "",
                    "relationship": c.get("relation") or "",
                    "phone": c.get("phone") or "",
                    "priority": i + 1,
                }
            )
        _replace(schema_map.ACTIVE_MAP["emergencyContacts"], contact_rows)

        insurer_id = card.get("insurerId")
        policy_number = card.get("policyNumber") or card.get("policy") or ""
        policy_rows = []
        if insurer_id:
            policy_rows.append(
                {
                    "health_profile_id": pid,
                    "insurer_id": int(insurer_id) if str(insurer_id).isdigit() else insurer_id,
                    "custom_provider_name": None,
                    "policy_number": policy_number or None,
                    "coverage_method": None,
                    "valid_until": None,
                    "is_primary": True,
                    "notes": None,
                }
            )
        _replace(schema_map.ACTIVE_MAP["insurancePolicies"], policy_rows)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=f"Failed saving health card details: {exc}") from exc

    saved = get_health_card(owner_user_id)
    return {"card": saved, "qrPayload": health_payload(saved)}
