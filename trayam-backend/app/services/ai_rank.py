"""
Claude-assisted hospital priority ranking for Trayam emergencies.

Hard rules (applied before / regardless of the model):
  - Required emergency facilities are a MUST (unless emergency is "unsure")
  - Travel time must be under 20 minutes
  - Insurance acceptance is secondary but still ranked

The model only reorders an already-filtered shortlist so results stay fast
even if Anthropic is slow or unavailable.
"""

from __future__ import annotations

import json
import re
from typing import Any

from ..config import get_settings

MAX_TRAVEL_MIN = 20
SHORTLIST_LIMIT = 18
AI_TIMEOUT_S = 4.0


def insurance_status(hospital: dict[str, Any], insurer_id: str | None) -> str:
    """Return yes | no | unknown for cashless / network acceptance."""
    if not insurer_id:
        return "unknown"
    insurers = hospital.get("insurers") or []
    if not insurers:
        return "unknown"
    ids = {str(x) for x in insurers}
    return "yes" if str(insurer_id) in ids else "no"


def annotate_priority_fields(
    hospitals: list[dict[str, Any]],
    *,
    insurer_id: str | None,
    required_facility: str | None,
    emergency: dict[str, Any] | None,
) -> list[dict[str, Any]]:
    needed = required_facility
    if not needed and emergency:
        needed = emergency.get("requiredFacility") or emergency.get("required_facility")

    needed_set: set[str] = set()
    if emergency:
        for item in emergency.get("facilities") or emergency.get("requiredFacilities") or []:
            if item:
                needed_set.add(str(item))
    if needed:
        needed_set.add(str(needed))

    annotated: list[dict[str, Any]] = []
    for h in hospitals:
        row = dict(h)
        status = insurance_status(row, insurer_id)
        facilities = [str(f) for f in (row.get("facilities") or [])]
        if needed_set:
            matched = [f for f in facilities if f in needed_set]
            has_required = bool(matched)
            has_primary = bool(needed) and str(needed) in facilities
        else:
            matched = []
            has_required = True
            has_primary = True

        row["insuranceStatus"] = status
        row["insuranceAccepted"] = status == "yes"
        row["hasRequired"] = has_required
        row["hasPrimaryFacility"] = has_primary
        row["matchedEmergencyFacilities"] = matched
        row["requiredFacility"] = needed
        row["withinTravelWindow"] = (
            row.get("eta") is not None and int(row["eta"]) <= MAX_TRAVEL_MIN
        )
        annotated.append(row)
    return annotated


def apply_hard_filters(
    hospitals: list[dict[str, Any]],
    *,
    require_facilities: bool,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """
    Keep only hospitals that meet emergency MUST rules.

    Returns (priority_pool, overflow). Overflow are still returned for
    "show nearby anyway" UI when the 20-minute pool is empty.
    """
    priority: list[dict[str, Any]] = []
    overflow: list[dict[str, Any]] = []

    for h in hospitals:
        eta = h.get("eta")
        under_20 = eta is not None and int(eta) <= MAX_TRAVEL_MIN
        ok_facility = (not require_facilities) or bool(h.get("hasRequired"))

        if under_20 and ok_facility:
            priority.append(h)
        elif ok_facility:
            overflow.append(h)
        # Drop hospitals missing required facilities when facilities are a MUST.

    return priority, overflow


def deterministic_sort(hospitals: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Fallback / base order: primary facility → time → insurance → distance."""
    weight = {"yes": 0, "unknown": 1, "no": 2}

    def key(h: dict[str, Any]) -> tuple:
        return (
            0 if h.get("hasPrimaryFacility") else 1,
            h.get("eta") if h.get("eta") is not None else 10**9,
            weight.get(h.get("insuranceStatus") or "unknown", 1),
            h.get("dist") if h.get("dist") is not None else 10**9,
            str(h.get("name") or ""),
        )

    return sorted(hospitals, key=key)


def _compact_candidate(h: dict[str, Any], index: int) -> dict[str, Any]:
    return {
        "rankHint": index + 1,
        "id": str(h.get("id")),
        "name": h.get("name"),
        "etaMin": h.get("eta"),
        "distanceKm": h.get("dist"),
        "insurance": h.get("insuranceStatus"),
        "hasRequiredFacility": bool(h.get("hasRequired")),
        "facilities": (h.get("facilities") or [])[:6],
        "openNow": bool(h.get("openNow", True)),
    }


def _parse_ordered_ids(text: str, valid_ids: set[str]) -> list[str]:
    if not text:
        return []
    cleaned = text.strip()
    # Prefer a JSON array of ids
    try:
        start = cleaned.find("[")
        end = cleaned.rfind("]")
        if start != -1 and end != -1 and end > start:
            payload = json.loads(cleaned[start : end + 1])
            if isinstance(payload, list):
                out: list[str] = []
                for item in payload:
                    if isinstance(item, dict):
                        hid = str(item.get("id") or "")
                    else:
                        hid = str(item)
                    if hid in valid_ids and hid not in out:
                        out.append(hid)
                if out:
                    return out
    except json.JSONDecodeError:
        pass

    # Fallback: pull quoted/unquoted ids in order of appearance
    found: list[str] = []
    for match in re.findall(r"[A-Za-z0-9_-]{1,64}", cleaned):
        if match in valid_ids and match not in found:
            found.append(match)
    return found


def claude_priority_order(
    hospitals: list[dict[str, Any]],
    *,
    emergency: dict[str, Any] | None,
    insurer_id: str | None,
    required_facility: str | None,
) -> tuple[list[str], dict[str, Any]]:
    """
    Ask Claude Haiku for a best-first id order.
    Returns (ordered_ids, meta). On any failure, ordered_ids is empty.
    """
    # Pick up a newly pasted .env key without requiring a full process restart.
    try:
        from dotenv import load_dotenv

        load_dotenv(override=True)
        get_settings.cache_clear()
    except Exception:  # noqa: BLE001
        pass

    settings = get_settings()
    model = settings.anthropic_model_clean
    meta: dict[str, Any] = {
        "used": False,
        "model": model,
        "reason": None,
    }
    if not settings.anthropic_configured:
        meta["reason"] = "anthropic_not_configured"
        return [], meta
    if not hospitals:
        meta["reason"] = "no_candidates"
        return [], meta

    shortlist = hospitals[:SHORTLIST_LIMIT]
    valid_ids = {str(h.get("id")) for h in shortlist if h.get("id") is not None}
    emergency_label = (
        (emergency or {}).get("title")
        or (emergency or {}).get("name")
        or "Unspecified emergency"
    )
    payload = {
        "emergency": emergency_label,
        "requiredFacility": required_facility,
        "insurerId": insurer_id,
        "rules": {
            "maxTravelMinutes": MAX_TRAVEL_MIN,
            "requiredFacilityIsMust": bool(required_facility),
            "insuranceIsSecondary": True,
            "preferCashlessYesOverUnknownOverNo": True,
        },
        "candidates": [_compact_candidate(h, i) for i, h in enumerate(shortlist)],
    }

    system = (
        "You are Trayam's emergency hospital triage ranker. "
        "Return ONLY a JSON array of hospital id strings, best first. "
        "No markdown, no commentary. "
        "Prioritize: (1) required facility already verified, "
        "(2) shortest travel time under 20 minutes, "
        "(3) shorter distance, "
        "(4) insurance yes > unknown > no. "
        "Never invent ids."
    )
    user = (
        "Reorder these emergency hospital candidates for the fastest safe choice.\n"
        + json.dumps(payload, ensure_ascii=False)
    )

    try:
        from anthropic import Anthropic

        client = Anthropic(
            api_key=settings.anthropic_api_key_clean,
            timeout=AI_TIMEOUT_S,
        )
        message = client.messages.create(
            model=model,
            max_tokens=400,
            system=system,
            messages=[{"role": "user", "content": user}],
        )
        text_parts = []
        for block in message.content:
            if getattr(block, "type", None) == "text":
                text_parts.append(block.text)
            elif isinstance(block, dict) and block.get("type") == "text":
                text_parts.append(block.get("text") or "")
        ordered = _parse_ordered_ids("\n".join(text_parts), valid_ids)
        if not ordered:
            meta["reason"] = "unparseable_response"
            return [], meta
        meta["used"] = True
        meta["reason"] = "ok"
        meta["count"] = len(ordered)
        return ordered, meta
    except Exception as exc:  # noqa: BLE001
        meta["reason"] = f"anthropic_error:{exc.__class__.__name__}:{exc}"
        return [], meta


def apply_ai_order(
    hospitals: list[dict[str, Any]], ordered_ids: list[str]
) -> list[dict[str, Any]]:
    by_id = {str(h.get("id")): h for h in hospitals if h.get("id") is not None}
    ordered: list[dict[str, Any]] = []
    seen: set[str] = set()
    for hid in ordered_ids:
        row = by_id.get(str(hid))
        if row and hid not in seen:
            ordered.append(row)
            seen.add(hid)
    for h in hospitals:
        hid = str(h.get("id"))
        if hid not in seen:
            ordered.append(h)
            seen.add(hid)
    return ordered


def prioritize_hospitals(
    hospitals: list[dict[str, Any]],
    *,
    emergency: dict[str, Any] | None,
    insurer_id: str | None,
    required_facility: str | None,
    require_facilities: bool,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    """
    Full priority pipeline used by /api/rank.

    Returns (matched_priority, overflow, ranking_meta).
    """
    annotated = annotate_priority_fields(
        hospitals,
        insurer_id=insurer_id,
        required_facility=required_facility,
        emergency=emergency,
    )
    priority, overflow = apply_hard_filters(
        annotated, require_facilities=require_facilities
    )
    base = deterministic_sort(priority)
    overflow_sorted = deterministic_sort(overflow)

    ordered_ids, ai_meta = claude_priority_order(
        base,
        emergency=emergency,
        insurer_id=insurer_id,
        required_facility=required_facility,
    )
    if ordered_ids:
        matched = apply_ai_order(base, ordered_ids)
        sort_source = "claude"
    else:
        matched = base
        sort_source = "deterministic"

    for index, row in enumerate(matched):
        row["priorityRank"] = index + 1
        row["prioritySource"] = sort_source
        if index == 0:
            row["bestMatch"] = True

    meta = {
        "maxTravelMinutes": MAX_TRAVEL_MIN,
        "requireFacilities": require_facilities,
        "requiredFacility": required_facility,
        "sortSource": sort_source,
        "priorityCount": len(matched),
        "overflowCount": len(overflow_sorted),
        "anthropic": ai_meta,
    }
    return matched, overflow_sorted, meta
