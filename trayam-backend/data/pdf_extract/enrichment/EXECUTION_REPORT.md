# Trayam Data Enrichment — Execution Report

Executed: 2026-11-24T13:28:19.851676+00:00

## Before → After
- `hospitals`: 291 → 429 (Δ 138)
- `facilities`: 21 → 23 (Δ 2)
- `hospital_facilities`: 0 → 510 (Δ 510)
- `insurers`: 40 → 40 (Δ 0)
- `hospital_insurers`: 0 → 224 (Δ 224)

## Stats
{
  "hospital_updates_ok": 39,
  "hospital_updates_fail": 0,
  "hf_ok": 242,
  "hf_skip": 0,
  "hf_fail": 0,
  "hi_ok": 88,
  "hi_skip": 0,
  "hi_fail": 0,
  "inserts_ok": 138,
  "inserts_skip": 2,
  "inserts_fail": 0,
  "inserted_ids_sample": [
    30570,
    30571,
    30572,
    30573,
    30574,
    30575,
    30576,
    30577,
    30578,
    30579,
    30580,
    30581,
    30582,
    30583,
    30584,
    30585,
    30586,
    30587,
    30588,
    30589
  ],
  "error_count": 0
}

## Untouched tables (counts after run)
{
  "allergies": 0,
  "emergency_contacts": 1,
  "emergency_types": 7,
  "health_profiles": 1,
  "insurance_policies": 1,
  "medications": 1,
  "emergency_facilities": 35,
  "surgeries": 0,
  "medical_conditions": 0,
  "emergency_share_tokens": 0
}

## Confirmation
- No schema changes
- No frontend/backend logic changes
- No deletes/truncates
- Personal/user tables not modified
- Source audit retained in PROPOSED_UPDATES.json + EXECUTION_LOG.json


## Deferred ICICI / ITGI batch (also executed)
- ICICI Lombard (`insurer_id=16`): +10 links (757 MH candidates; 711 unmatched/ambiguous skipped)
- IFFCO Tokio / ITGI (`insurer_id=17`): +103 links (1917 MH candidates; 1443 unmatched/ambiguous skipped)
- Final `hospital_insurers`: 337

## Supplemental pass (PDF extract agent outputs)
- Used richer ICICI/ITGI/CGHS Empanelment JSON from [PDF extract](3194a15c-3dbb-4760-a195-a1a63c998f32)
- `hospital_insurers`: 337 → 536 (+199; ICICI +142, ITGI +33, CGHS +24)
- Empanelment: 36 hospital field updates, 9 name repairs
- NABH facility links already present (17 skips)
- HDFC exclusion list: 113 matched existing hospitals — **no links removed**
- PMC truncated directory: **not inserted**
- Log: `data/pdf_extract/enrichment/SUPPLEMENTAL_PASS_LOG.json`
