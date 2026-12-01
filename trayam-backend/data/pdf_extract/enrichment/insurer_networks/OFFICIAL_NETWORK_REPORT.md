# Official Insurer Network Enrichment Report

Generated: 2026-11-24T13:59:00.762369+00:00

## Objective
Populate `hospital_insurers` from official insurer network sources so Trayam can filter/rank by insurance acceptance, not only distance/time.

## Final table counts
- `hospitals`: 445
- `facilities`: 23
- `hospital_facilities`: 510
- `insurers`: 40
- `hospital_insurers`: 916
- Hospitals with ≥1 insurer link: **321 / 445**

## Sources successfully ingested
| Source | Type | Result |
|---|---|---|
| Go Digit Pune city page | HTML table + Rohini IDs | 25 Pune hospitals; links + Rohini stored; new inserts where unmatched |
| IFFCO Tokio Quality Parameters | HTML table 7380 rows + Rohini | 710 MH rows matched/linked; Rohini IDs stored |
| IFFCO Tokio network PDF v3 | Prior enrichment | Already linked |
| SBI General / GIC Common Hospital List Sep 2026 | PDF | 186 MH rows → SBI + PSU insurers |
| National Insurance PPN sheet 10.11.2026 | XLSX + Rohini | 1329 MH rows; National links + Rohini |
| GI Council Empanelled list 08.10.2026 | XLSX + Rohini | 936 MH rows → SBI + PSU insurers |
| HDFC ERGO Pune PDF / ICICI MH extracts | Prior | Already linked |

## Insurer link distribution
- ICICI Lombard General Insurance Company Limited: 152
- IFFCO Tokio General Insurance Company Limited: 144
- National Insurance Company Limited: 137
- Employees State Insurance (ESI): 108
- HDFC ERGO General Insurance Company Limited: 73
- Central Government Health Scheme (CGHS): 67
- SBI General Insurance Company Limited: 52
- The New India Assurance Company Limited: 52
- The Oriental Insurance Company Limited: 52
- United India Insurance Company Limited: 52
- Go Digit General Insurance Limited: 27

## Portals not fully bulk-extractable this pass
Interactive/search-only or blocked: Star Health, Niva Bupa, Care Health, Aditya Birla Health, ManipalCigna, Tata AIG, Bajaj General, HDFC locator UI, Zurich Kotak locator, Royal Sundaram (403), Chola MS locator, Oriental (thin page), United India (404), IndusInd (image/SSL API issues).

These remain candidates for a follow-up using authenticated APIs or manual Pune exports.

## Matching method
1. Rohini ID exact match (preferred; stored in `hospitals.source_record.rohini_id` — no schema change)
2. Normalized hospital name
3. Name + pincode / city disambiguation
4. Ambiguous matches skipped (not force-linked)

## Caveats
- Network membership ≠ guaranteed cashless approval for every policy/treatment
- GIC Common / GI Council lists attributed to SBI General + PSU insurers (National, New India, Oriental, United India) as industry common networks — not to private standalone insurers
- No unrelated tables / schema / app logic modified

## ABDM health-facilities documents (reviewed)

Source: https://abdm.gov.in/resources/documents/health-facilities

**Finding:** This page is ABDM outreach material for facilities (brochures, lab HFR flyers, ABHA/HPR standees, overview slide deck). It does **not** publish a bulk hospital directory (CSV/XLSX/JSON) suitable for Trayam enrichment.

Related registry: Health Facility Registry via NHPR (`https://facility.abdm.gov.in` → `https://nhpr.abdm.gov.in/nhpr/v4/home`). Facility search/export requires Login/Registration and authenticated ABDM APIs (bearer token). No unauthenticated bulk MH hospital dump was available.

Inventory saved at `abdm/document_inventory.json`.

**DB impact from this source:** none (no factual hospital/facility/insurer rows extractable without inventing data).
