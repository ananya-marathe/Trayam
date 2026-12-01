# Trayam Data Enrichment — Proposed Plan (Awaiting Approval)

Generated: 2026-11-24

## Status
- Schema inspected (read-only)
- Documents analysed
- **No database writes executed**
- Artifacts: `data/pdf_extract/enrichment/PROPOSED_UPDATES.{json,sql}` and this report

## Before counts
- `hospitals`: 291
- `facilities`: 21
- `hospital_facilities`: 0
- `insurers`: 40
- `hospital_insurers`: 0

## Proposed summary
- **hospital_updates_proposed**: 148
- **hospital_inserts_proposed**: 140
- **new_facilities_proposed**: 2
- **hospital_facility_links_proposed**: 242
- **hospital_facility_links_historical_review**: 191
- **hospital_insurer_links_proposed**: 88
- **manual_review_items**: 38
- **expired_insurance_flags**: 70
- **duplicates_prevented**: 156
- **incomplete**: 4
- **sst_rows**: 154
- **hdfc_rows**: 111
- **cghs_rows**: 114

## New facilities
- Dialysis
- PICU

## Key findings
1. `hospital_facilities` and `hospital_insurers` are currently **empty** (0 rows) — enrichment mainly fills relationships.
2. ~15+ hospital **names appear corrupted** from prior CGHS 2026 OCR import — flagged for manual rename (not auto-fixed except where a longer official name clearly replaces an address fragment).
3. `emergency_24_7 = true` for **all 291** hospitals — treated as unverified; **not** mass-updated.
4. CGHS **2015** OM used for facility text only with `needs_review_historical_source`; **not** used for current CGHS insurer acceptance.
5. CGHS **2026** empanelment used for current CGHS (`insurer_id=44`) links where matched.
6. ESI SST list (13.01.2026) → `insurer_id=45` when match confident and validity not expired.
7. HDFC ERGO Pune network → `insurer_id=15` for confident matches only.
8. NABH certs: Jupiter Baner (H-2020-0723, valid thru Jul 2027) and Manipal Baner (H-2023-1260, valid thru Oct 2027).
9. HDFC **exclusion** list: **no** relationship deletes.
10. ICICI + ITGI national lists + PMC directory: **deferred** (too large / poor text) for a second approved batch.
11. BSNL “CGHS RATES” **not** interpreted as CGHS empanelment.
12. No insurers inserted — HDFC ERGO, ICICI, CGHS, ESI, etc. already exist.
13. Schema has **no** source-tracking columns on join tables — source retained in this audit/JSON only.

## Tables that would be touched (after approval only)
- hospitals (updates; optional inserts)
- facilities (Dialysis, PICU)
- hospital_facilities
- hospital_insurers
- insurers: **none** (reuse existing)

## Tables confirmed untouched
allergies, emergency_contacts, emergency_facilities, emergency_share_tokens, emergency_types, health_profiles, insurance_policies, medical_conditions, medications, surgeries

## Approval options
Reply with what to execute, e.g.:
1. Approve Dialysis + PICU facility inserts
2. Approve hospital_facilities (`proposed` only / also historical review)
3. Approve hospital_insurers (ESI + HDFC + CGHS 2026)
4. Approve hospital field updates (phone/email/postal/name repairs)
5. Deny hospital INSERTs until geocoded (recommended) OR approve a subset
6. Approve deferred ICICI/ITGI MH batch next
