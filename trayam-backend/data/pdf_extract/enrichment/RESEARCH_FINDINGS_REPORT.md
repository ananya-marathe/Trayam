# Gap research findings (NO database writes)

Scope: Priority Pune multispeciality / well-known gap hospitals from `research_gaps.json`.
Overall gaps in DB: **321** hospitals missing ≥1 of phone / facilities / insurance (104 phone, 307 facilities, 124 insurance). **52** weak/OCR names deferred.

This report covers the researched priority set only. Nothing below has been written to Supabase.

---

## A. Findings by hospital

### 1. Bharati Hospital And Research Centre (id 30719) — missing phone, facilities
Also related rows: 30492 (has phone `9172654573`, missing facilities+insurance), 30523 (OCR name).

| Field | Found | Detail |
|---|---|---|
| Phone / emergency | Yes | Main / enquiry: **020-4055-5555**; mobile **+91 95616 00555**; emergency ext **2418** |
| Facilities | Yes | 24×7 Emergency (trauma/cardiac/stroke); Critical Care ICU (~60 beds, ECMO, ICU dialysis); CT/MRI/PET per ESI SST context |
| Insurance add | Partial | Already has Go Digit. **Care Health** network: Bharati Hospital & Research Center, Pune Satara Rd. **Star Health** network: Bharati Hospital And Research Centre, Katraj Dhankawadi |

Sources:
- https://bharatihospital.com/contact/
- https://bharatihospital.com/center-of-excellence/emergency-medicine/
- https://bharatihospital.com/center-of-excellence/icu-department-of-critical-care/
- Care Health network PDF (Policybazaar-hosted static extract)
- Star Health pan-India network list (third-party dump dated ~Dec 2025; verify on starhealth.in lookup)

---

### 2. Inlaks And Budhrani Hospital (id 30715) — missing phone, facilities

| Field | Found | Detail |
|---|---|---|
| Phone / emergency | Yes | Main **+91-20-6609-9999** / **2612-9080**; Emergency **6609-9719**; Ambulance **6609-9717**; Helpline **8007110055** |
| Facilities | Yes | 24×7 Accident & Emergency; CT & MRI 24×7; Blood bank; Radiology |
| Insurance add | Partial | Already Go Digit. **Star Health**: Inlaks And Budhrani Hospital–Sadhu Vaswani Medical Complex, Koregaon Park. **Care Health**: not found under Inlaks/Budhrani |

Sources:
- https://svmmc.org/index.php/Contacts
- https://inlaksbudhranihospital.com/
- Star Health network list (verify on official lookup)

---

### 3. Sancheti Hospital For Orthopaedics and Rehabilitation (id 30712) — missing phone, facilities
Related: id 30507 has phone `08888808845`, missing facilities+insurance.

| Field | Found | Detail |
|---|---|---|
| Phone / emergency | Yes | Front desk **+91 88888 08845**; Emergency **020-2899-9108** / **105757**; ambulance “ICU on wheels” |
| Facilities | Yes | 24×7 Orthopaedic Emergency & Trauma (Kamalnayan Bajaj Trauma Centre); specialised ortho/rehab (not general multispeciality ICU/cath) |
| Insurance add | Partial | Site says affiliated with leading insurers but **does not publish named list**. Care Health PDF: **not found**. Star secondary blogs claim network — **not confirmed** on Star official Pune page sample / dump search for “Sancheti” |

Sources:
- https://sanchetihospital.org/contact-us/
- https://sanchetihospital.org/services/24x7-emergency-trauma/
- https://sanchetihospital.org/insurance/

---

### 4. Sahyadri Super Speciality Hospital, Hadapsar (id 30711) — missing phone, facilities
### 5. Sahyadri Super Speciality Hospital, Nagar Road (id 30710) — missing phone, facilities

| Field | Found | Detail |
|---|---|---|
| Phone / emergency | Yes (chain) | Shared emergency & appointment: **+91 88888 22222**; support **020-4713-8734** |
| Facilities (Hadapsar) | Yes | 201 beds; 24×7 Emergency & Critical Care; ICU; Ambulance; Radiology; Pharmacy; Radiation / TomoTherapy |
| Facilities (Nagar Road) | Partial | Address confirmed; detailed ICU/cath inventory not separately published on contact page |
| Insurance add | Partial | Already Go Digit. **Star Health** official Pune page lists **Sahyadri Hospital**, Hadapsar (Sr.No.163, Bhosale Garden / Solapur Rd). Care PDF: no clean “Sahyadri Super” Pune hit in extract |

Sources:
- https://sahyadrihospital.com/contact/
- https://sahyadrihospital.com/hadapsar/
- https://sahyadrihospital.com/about-us/
- https://www.starhealth.in/network-hospitals/star-health-network-hospitals-in-pune-maharashtra/

---

### 6. Lmmfs Deenanath Mangeshkar Hospital Pune (id 30708) — missing phone, facilities

| Field | Found | Detail |
|---|---|---|
| Phone / emergency | Yes | Main **020-4015-1000** / **4915-3000**; Emergency **4015-1024 / 1027 / 1065**; Ambulance **4015-1540** |
| Facilities | Yes | ICU (main + SS building); PICU; NICU; Blood bank; **2 Cath Labs**; Heart hotline / cardiac centre |
| Insurance add | Yes (candidates) | Already Go Digit. **Care Health**: listed. **Star Health** official Pune page: “Deenanth Mangeshkar Hospital and Research Centre”, Erandwane |

Sources:
- https://dmhospital.org/contact-us
- https://www.dmhospital.org/inpatientguide
- https://www.dmhospital.org/specialty-details/CARDIOLOGY
- Care Health network PDF
- https://www.starhealth.in/network-hospitals/star-health-network-hospitals-in-pune-maharashtra/

---

### 7. Healing Hands Clinic (id 30713) — missing phone, facilities

| Field | Found | Detail |
|---|---|---|
| Phone | Yes | Central / Dhole Patil: **+91 88882 88884**, also **74119 51943**; many branch numbers |
| Facilities | Clarified | **Proctology / piles-fistula specialty clinics**, NOT trauma/ICU multispeciality. Do **not** map as Trauma/ICU |
| Insurance add | Partial | Already Go Digit. **Star Health** lists Healing Hands Clinic (Dhole Patil / Chinchwad / Alandi Rd). Care: not checked as priority trauma fill |

Sources:
- https://www.healinghandsclinic.co.in/contact-us/
- Star Health network dump

---

### 8. Crescent India Medical Education Trust Inamdar Hospital (id 30717) — missing phone, facilities

| Field | Found | Detail |
|---|---|---|
| Phone / emergency | Yes | Emergency / ambulance **020-6681-2333** / **93726 19219**; 24×7 support **+91 90909 02222** |
| Facilities | Yes | 24×7 Emergency; Trauma & Accident; Cardiac emergency; CT; Dialysis; Lab; Pharmacy; OT |
| Insurance add | Partial | Already Go Digit. **Star Health**: “Cimet S Inamdar Hospital”, Fatima Nagar. Care PDF Inamdar hit was Kedgaon (different) |

Sources:
- https://inamdarhospital.com/
- https://inamdarhospital.com/contact-us/
- https://inamdarhospital.com/ambulance-services-in-pune/
- Star Health network dump

---

### 9. Lokmanya Hospital (id 30720) — missing phone, facilities
Note: ambiguous which branch (Chinchwad / Nigdi / SB Road).

| Field | Found | Detail |
|---|---|---|
| Phone | Partial | Chain helpline **93 0707 6767**; Emergency **1066**. Chinchwad (lmrc.in): **020-4660-1680** series, mobile **98819 85453** |
| Facilities | Partial | Trauma & Critical Care; ICU & HDU; cardiac/neuro emergency (chain pages). Branch-level mapping unclear for single DB row |
| Insurance add | Partial | Already Go Digit. **Care Health**: Lokmanya Hospital Chinchwad + Nigdi listed. **Star Health**: Lokmanya Hospital For Special Surgeries (Gokhale Nagar / SB Road area) |

Sources:
- https://lokmanyahospitals.com/contact-us
- https://lokmanyahospitals.com/trauma-and-critical-care
- https://www.lmrc.in/hospital.html
- Care Health PDF; Star Health dump

---

### 10. Oyster And Pearl Hospital Pvt. Ltd. / ONP (id 30716) — missing phone, facilities

| Field | Found | Detail |
|---|---|---|
| Phone / emergency | Yes | ONP Prime Shivajinagar: **020-6721-6600** / **+91 80556 36600**; Ambulance **+91 7777 881 212** |
| Facilities | Partial | Multispeciality; ambulance 24×7; ICU bed counts appear on aggregators (treat cautiously) |
| Insurance add | Yes (candidate) | Already Go Digit. **Care Health**: Oyster & Pearl Hospital, Ganeshkhind Rd, Shivaji Nagar. Star dump: no clean “Oyster/Pearl” hit |

Sources:
- https://onphospitals.com/contact/
- https://onphospitals.com/
- Care Health network PDF

---

### 11. Surya Mother And Child Care / Surya Hospital Wakad
- Gap row **Surya Hospital** id **30701** (has insurers, missing facilities/phone)
- Weak-name row **Surya Mother And Child Care Pvt Ltd** also in weak list

| Field | Found | Detail |
|---|---|---|
| Phone / emergency | Yes | OPD/enquiry **020-6791-5455/66**, **020-2740-5400**; Emergency **020-6791-5426**; central **+91 88288 28100** |
| Facilities | Yes | Mother & child superspeciality; **NICU** (~36 beds cited); **PICU** (~17 beds cited); paediatric emergency |
| Insurance | Already present on 30701 | HDFC ERGO, ICICI Lombard, IFFCO Tokio, National |

Sources:
- https://suryahospitals.com/contact-us
- https://suryahospitals.com/hospital/surya-hospitals-wakad-pune
- https://drsachinshah.com/services/

---

### 12. Ruby Hall Clinic - Wanowarie (id 30714) — missing phone, facilities

| Field | Found | Detail |
|---|---|---|
| Phone / emergency | Yes | Main **020-6649-4949**; Emergency **020-6699-9888**; Ambulance **+91 70577 00700** |
| Facilities | Yes | Fully equipped casualty; Lab; Blood storage; MRI, CT, X-ray, USG; Pharmacy |
| Insurance add | Yes (candidate) | Already Go Digit. **Care Health**: Grant Medical Foundation–Ruby Hall Clinic Wanowarie |

Sources:
- https://wanowrie.rubyhall.com/contact-us
- https://wanowrie.rubyhall.com/facilities
- Care Health network PDF

---

### 13. Jehangir Hospital (id 30485 facilities; id 30311 insurance)
Phones already in DB on some rows (`020-66819999` / `020-66811000`).

| Field | Found | Detail |
|---|---|---|
| Emergency phones | Confirm | **020-6681-1066**, mobile **88888 81066**, easy number **1066** |
| Facilities | Yes | 24×7 Level-1 Emergency & Trauma Centre; cath-lab access; 12-bed ER |
| Insurance add | Partial | Already Digit/ICICI/IFFCO/National/CGHS on 30485. **Care Health**: Jehangir Hospital, Sassoon Rd. **Star Health**: Jehangir Hospital–Apollo Group, Sassoon Rd |

Sources:
- https://www.jehangirhospital.com/emergency-and-trauma-coe/
- Care Health PDF; Star Health dump

---

### 14. Manipal Hospital Baner (id 30707) — missing phone only

| Field | Found | Detail |
|---|---|---|
| Phone / emergency | Yes | Enquiry **020-6813-8888**; Emergency / ambulance **1800 210 9888** |
| Facilities / insurers | Already in DB | Cardiac, ICU, CT, MRI, etc. |

Sources:
- https://www.manipalhospitals.com/baner/contact-us/
- Also Care Health + Star Health list Manipal Baner

---

### 15. Jupiter Lifeline Hospitals Ltd. (id 30706) — missing phone only

| Field | Found | Detail |
|---|---|---|
| Phone / emergency | Yes | **+91-20-2799-2799**, **+91-20-6637-5555**; email enquiry.pune@jupiterhospital.com |
| Facilities | Already in DB | From NABH H-2020-0723 (ICU, cath, dialysis, etc.) |
| Insurance add | Candidates | Care Health + Star Health list Jupiter Baner |

Sources:
- https://www.jupiterhospital.com/pune/
- https://www.jupiterhospital.com/specialities/pune/cardiology-pune/

---

### 16. KEM HOSPITAL PUNE (id 30541) — missing facilities (phone present but aggregator-looking)

| Field | Found | Detail |
|---|---|---|
| Official phones | Yes (better) | Main **+91 20 2621 7300** / **6603 7300**; Emergency **2621/6603 7305**; Ambulance **94210 18970**, **98509 18420**; ICU lines on patient guide |
| Facilities | Yes | Adult Critical Care (~106-bed critical care complex: ICU/ICCU/HDU); 24×7 pharmacy; blood bank; dialysis in critical care |

Sources:
- https://www.kemhospitalpune.org/contact-us/
- https://www.kemhospitalpune.org/patient-visitor-guide/
- https://www.kemhospitalpune.org/specialities/adult-critical-care/

---

### 17. Ruby Hall Clinic Sassoon Rd (id 30484) — missing facilities only
Phone already `020-66455100`. Emergency/ambulance also on rubyhall.com: **020-66455150**, ambulance **7057700700**. Facilities research deferred beyond main site contact (Wanowrie branch detailed above).

---

## B. Insurer network sources used (hospital ↔ insurer candidates)

| Insurer | Source | Notes |
|---|---|---|
| Care Health Insurance | Static network PDF via Policybazaar CDN (text extract in agent-tools) | Confirmed Pune hits: Deenanath, Oyster & Pearl, Ruby Hall Wanowrie + Sassoon, Jehangir, Lokmanya Chinchwad/Nigdi, Bharati, Manipal Baner, Jupiter Baner |
| Star Health | Official Pune network page (~508) + third-party full dump | Official page explicitly shows Sahyadri Hadapsar + Deenanath. Dump also: Jehangir, Inlaks, Bharati, Inamdar, Manipal Baner, Jupiter, Healing Hands, Lokmanya (SB Road special surgeries). **Always re-verify** on https://www.starhealth.in/lookup/hospital/ before DB write |
| Go Digit | Already linked for many of these rows from prior enrichment | No change proposed here |

---

## C. What could NOT be found / blocked / deferred

1. **Full facility inventories** for every gap hospital (307 missing facilities overall) — only priority multispeciality researched.
2. **Sancheti named insurer list** — hospital site has logos/affiliation claim but no downloadable named insurer roster; Care PDF miss; Star not cleanly confirmed in dump.
3. **Branch disambiguation for Lokmanya Hospital** single DB row — Chinchwad vs Nigdi vs SB Road.
4. **Healing Hands** — not suitable for trauma/ICU facility tags; specialty clinic only.
5. **Star / Care / Niva interactive portals** — full live API dumps incomplete; Care used PDF extract; Star used public page + third-party dump (not Star-signed live export).
6. **ABDM HFR bulk dump** — ABDM “health facilities” URL served brochures, not machine-readable HFR.
7. **52 weak/OCR names** (e.g. `Floor`, `Office No. 1`, `Bharati Hospital and Research : S ;`) — not reliably researchable until names cleaned.
8. **~250 remaining researchable good-name hospitals** (smaller nursing homes / eye clinics / maternity homes) — not web-researched in this pass.
9. **Exact Traumam/Cath/Blood-bank boolean mapping** for ONP, Lokmanya branches, Sahyadri Nagar Road — partial only.
10. **ManipalCigna / Niva Bupa live hospital search** — interactive; not fully scraped for this report.

---

## D. Suggested next step (awaiting your approval)

No DB updates done. If you approve, next pass can draft a `PROPOSED_UPDATES` batch limited to:
- Phone / emergency_phone fills for IDs above
- `hospital_facilities` links for clear official facility claims
- `hospital_insurers` for Care Health + Star Health where name+city+address match is strong

Say which hospitals / fields to apply first.
