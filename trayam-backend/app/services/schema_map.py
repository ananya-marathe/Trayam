"""
Maps Trayam features → tables in the existing Supabase project.

Verified against live schema (do not invent tables).
Missing features are listed explicitly and require your approval before CREATE.
"""

from __future__ import annotations

# Confirmed existing tables
ACTIVE_MAP: dict[str, str] = {
    "hospitals": "hospitals",
    "emergencyTypes": "emergency_types",
    "facilities": "facilities",
    "insurers": "insurers",
    "hospitalFacilities": "hospital_facilities",
    "hospitalInsurers": "hospital_insurers",
    "emergencyFacilities": "emergency_facilities",
    "healthCard": "health_profiles",
    "emergencyContacts": "emergency_contacts",
    "allergies": "allergies",
    "medications": "medications",
    "medicalConditions": "medical_conditions",
    "surgeries": "surgeries",
    "insurancePolicies": "insurance_policies",
    "shareTokens": "emergency_share_tokens",
}

# Not present in the current Supabase project
MISSING_TABLES: dict[str, str] = {
    "helplines": "No helplines table found. Needed for Emergency Helplines screen.",
    "firstAid": "No first_aid / first_aid_topics table found. Needed for First Aid guides.",
    "cities": "No cities/areas tables. Location search uses hospital city names + lat/lng instead.",
}
