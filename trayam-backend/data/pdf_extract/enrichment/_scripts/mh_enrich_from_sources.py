"""
Enrich ALL Maharashtra hospitals in Supabase (insurance links, phones, facilities)
using the official source lists already extracted. Writes only missing data.

Run from trayam-backend:  .venv/bin/python data/pdf_extract/enrichment/_scripts/mh_enrich_from_sources.py [--dry]
"""
from __future__ import annotations

import json
import os
import re
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv
from supabase import create_client

DRY = "--dry" in sys.argv
load_dotenv(".env")
client = create_client(os.environ["SUPABASE_URL"], os.environ["SUPABASE_SERVICE_ROLE_KEY"].strip())
ENR = Path("data/pdf_extract/enrichment")
NOW = datetime.now(timezone.utc).isoformat()

# insurer ids (see `insurers` table)
ICICI, IFFCO, NATIONAL, DIGIT, HDFC = 16, 17, 22, 14, 15
SBI, NEWINDIA, ORIENTAL, UNITED = 27, 30, 31, 32
CGHS, ESI = 44, 45
PSU_COMMON = [SBI, NATIONAL, NEWINDIA, ORIENTAL, UNITED]

# (file, insurer ids, label, cashless flag)
SOURCES = [
    (ENR / "ICICI_Lombard.Updated.json", [ICICI], "ICICI Lombard cashless network list", True),
    (ENR / "list-of-network-hospitals_v3.json", [IFFCO], "ITGI/IFFCO Tokio network hospitals v3", True),
    (ENR / "insurer_networks/iffco_quality_mh.json", [IFFCO], "IFFCO Tokio network hospital quality parameters", True),
    (ENR / "insurer_networks/national_ppn_mh.json", [NATIONAL], "National Insurance PPN network 10.11.2026", True),
    (ENR / "insurer_networks/gi_council_mh.json", PSU_COMMON, "GI Council common empanelled list 08.10.2026", True),
    (ENR / "insurer_networks/gic_mh_hospitals.json", PSU_COMMON, "GIC common hospital list Sep 2026", True),
    (ENR / "62c5aa07e8c7d2a4bf807e88_HDFC_network_hospitals_-_Pune.json", [HDFC], "HDFC ERGO Pune network list", True),
    (ENR / "insurer_networks/godigit_pune_hospitals.json", [DIGIT], "Go Digit Pune cashless network", True),
    (ENR / "13_01_2026_Updated_list_of_SST_tie_up_HCOs_dated_13_01_2026_1768373546.json", [ESI], "ESI SST tie-up 13.01.2026", None),
    (ENR / "List_of_SST_Hospitals_under_SRO_Pune_as_on_31_08_2025_1752061649.json", [ESI], "ESI SST SRO Pune 31.08.2025", None),
    (ENR / "30102026153521_Empanelment-Order-29.6.26_compressed.json", [CGHS], "CGHS Pune empanelment order 29.06.2026", None),
    (ENR / "CGHS_O.M._dated_15.04.2015_-_Consolidated_list_of_Empanelled_Hospitals_under_CGHS_Pune.json", [CGHS], "CGHS Pune list 15.04.2015", None),
]
# phone-only / facility-only sources
EXTRA_PHONE_SOURCES = [ENR / "mh_circle_hosp_list.json"]

F = dict(ER=1, CARDIAC=2, CATH=3, ICU=5, CT=6, MRI=7, NEURO=8, TRAUMA=9, ORTHO=11,
         NEUROSURG=12, BLOOD=13, BURNS=14, NICU=19, DIALYSIS=22, PICU=23)
FAC_RX = [
    (r"\bcath(eteri[sz]ation)?\s*lab|\bcath\s*lab", F["CATH"]),
    (r"cardiolog|cardiac|cardio\s*thoracic|cardiothoracic|heart", F["CARDIAC"]),
    (r"neurosurg", F["NEUROSURG"]),
    (r"neurolog|stroke", F["NEURO"]),
    (r"dialysis", F["DIALYSIS"]),
    (r"\bnicu\b|neonatal intensive|neonatology", F["NICU"]),
    (r"\bpicu\b|paediatric intensive|pediatric intensive", F["PICU"]),
    (r"\bicu\b|\biccu\b|critical care|intensive care", F["ICU"]),
    (r"orthop", F["ORTHO"]),
    (r"trauma|accident", F["TRAUMA"]),
    (r"\bburns?\b", F["BURNS"]),
    (r"blood\s*bank", F["BLOOD"]),
    (r"\bct\s*scan|\bct\b(?!\w)", F["CT"]),
    (r"\bmri\b", F["MRI"]),
]
# conservative name-derived tags
NAME_RX = [
    (r"\btrauma\b|\baccident\b", F["TRAUMA"]),
    (r"\bortho|\bbone\b|\bjoint\b", F["ORTHO"]),
    (r"\bheart\b|\bcardiac\b|\bcardio", F["CARDIAC"]),
    (r"\bneuro", F["NEURO"]),
    (r"\bdialysis\b|\bkidney\b|\bnephro", F["DIALYSIS"]),
    (r"\bburns?\b", F["BURNS"]),
    (r"\bicu\b", F["ICU"]),
]


def norm_name(s: str) -> str:
    s = (s or "").lower()
    s = re.sub(r"[^a-z0-9]+", " ", s)
    for w in ["private limited", "pvt ltd", "pvt", "ltd", "hospital", "hospitals", "clinic", "centre", "center",
              "medical", "research", "foundation", "trust", "multispeciality", "multi speciality",
              "super speciality", "superspeciality", "and", "the", "of", "llp", "unit", "nursing home", "maternity"]:
        s = re.sub(rf"\b{re.escape(w)}\b", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def norm_city(s: str) -> str:
    s = re.sub(r"\s+", " ", (s or "").strip())
    aliases = {"nasik": "Nashik", "ahilyanagar": "Ahmednagar", "ahilyanagar (ahmednagar)": "Ahmednagar",
               "chhatrapati sambhaji nagar": "Aurangabad", "chhatrapati sambhajinagar": "Aurangabad",
               "trapati sambhaji n": "Aurangabad", "pimpri chinchwad": "Pimpri-Chinchwad"}
    return aliases.get(s.lower(), s.title() if s else "")


def city_from_address(addr: str) -> str:
    if not addr:
        return ""
    m = re.search(r",\s*([A-Za-z][A-Za-z\s\-]{2,40}?)\s*-\s*\d{6}", addr)
    if m:
        return m.group(1).strip()
    m = re.search(r"\b(Mumbai|Pune|Nagpur|Thane|Nashik|Nasik|Aurangabad|Jalgaon|Kolhapur|Solapur|Amravati|Ahmednagar|"
                  r"Satara|Sangli|Raigad|Palghar|Akola|Latur|Nanded|Dhule|Chandrapur|Wardha|Yavatmal|Beed|Ratnagiri|"
                  r"Bhandara|Gondia|Kalyan|Navi Mumbai|Pimpri|Chinchwad)\b", addr, re.I)
    return m.group(1) if m else ""


def load_rows(path: Path):
    if not path.exists():
        return []
    d = json.loads(path.read_text())
    if isinstance(d, list):
        return d
    for k in ("hospitals", "rows"):
        if isinstance(d.get(k), list):
            return d[k]
    return []


def rec_keys(h: dict) -> tuple[str, str]:
    name = (h.get("name") or h.get("hospital_name") or "").strip()
    pin = re.sub(r"\D", "", str(h.get("pincode") or h.get("postal_code") or ""))[:6]
    city = norm_city(h.get("city") or h.get("region") or "") or norm_city(city_from_address(h.get("address") or ""))
    n = norm_name(name)
    if len(n) < 3:
        return "", ""
    return (f"{n}|{pin}" if pin else ""), f"{n}|{city.lower()}"


def fetch_all(table: str, cols: str):
    out, start = [], 0
    while True:
        chunk = client.table(table).select(cols).range(start, start + 999).execute().data or []
        out.extend(chunk)
        if len(chunk) < 1000:
            break
        start += 1000
    return out


print("loading DB ...", flush=True)
hospitals = fetch_all("hospitals", "id,name,city,postal_code,phone,emergency_phone,telephone,mobile,facilities_text")
by_pin: dict[str, list[int]] = defaultdict(list)
by_city: dict[str, list[int]] = defaultdict(list)
for h in hospitals:
    n = norm_name(h["name"])
    pin = re.sub(r"\D", "", h.get("postal_code") or "")[:6]
    if pin:
        by_pin[f"{n}|{pin}"].append(h["id"])
    by_city[f"{n}|{norm_city(h.get('city') or '').lower()}"].append(h["id"])
hosp_by_id = {h["id"]: h for h in hospitals}


def match(h: dict):
    k_pin, k_city = rec_keys(h)
    if k_pin and by_pin.get(k_pin):
        return by_pin[k_pin][0]
    if k_city and by_city.get(k_city):
        return by_city[k_city][0]
    return None


ins_links: dict[tuple[int, int], dict] = {}   # (hid, insurer) -> info
phones: dict[int, str] = {}
fac_links: dict[tuple[int, int], str] = {}    # (hid, fac) -> source
stats = defaultdict(int)

for path, insurer_ids, label, cashless in SOURCES:
    rows = load_rows(path)
    matched = 0
    for h in rows:
        if h.get("excluded"):
            continue
        hid = match(h)
        if not hid:
            stats[f"unmatched:{path.name[:18]}"] += 1
            continue
        matched += 1
        for iid in insurer_ids:
            ins_links.setdefault((hid, iid), {"src": label, "cashless": cashless})
        ph = (h.get("phone") or "").strip()
        if ph and hid not in phones:
            phones[hid] = re.sub(r"\s+", " ", ph)[:80]
        text = " ".join(
            [" ".join(h.get("facilities_explicit") or []), h.get("sst_investigations") or "", h.get("category_as_printed") or ""]
        )
        for rx, fid in FAC_RX:
            if re.search(rx, text, re.I):
                fac_links.setdefault((hid, fid), label)
    print(f"{path.name[:60]:60} rows={len(rows):5} matched={matched}", flush=True)

for path in EXTRA_PHONE_SOURCES:
    for h in load_rows(path):
        hid = match(h)
        ph = (h.get("phone") or "").strip()
        if hid and ph and hid not in phones:
            phones[hid] = re.sub(r"\s+", " ", ph)[:80]

# name-derived facility tags (conservative)
for h in hospitals:
    for rx, fid in NAME_RX:
        if re.search(rx, h["name"], re.I):
            fac_links.setdefault((h["id"], fid), "name-derived")

# ---- diff against what exists ----
have_ins = {(r["hospital_id"], r["insurer_id"]) for r in fetch_all("hospital_insurers", "hospital_id,insurer_id")}
have_fac = {(r["hospital_id"], r["facility_id"]) for r in fetch_all("hospital_facilities", "hospital_id,facility_id")}

new_ins = [
    {"hospital_id": hid, "insurer_id": iid, "cashless_available": info["cashless"],
     "source_url": info["src"], "verified_at": NOW, "notes": "official network list match"}
    for (hid, iid), info in ins_links.items() if (hid, iid) not in have_ins
]
new_fac = [
    {"hospital_id": hid, "facility_id": fid, "available_24_7": False,
     "source_url": src, "verified_at": NOW}
    for (hid, fid), src in fac_links.items() if (hid, fid) not in have_fac
]
phone_updates = []
for hid, ph in phones.items():
    h = hosp_by_id[hid]
    if not any((h.get(k) or "").strip() for k in ("phone", "telephone", "mobile", "emergency_phone")):
        phone_updates.append((hid, ph))

print(f"\nPLAN  new insurer links={len(new_ins)}  new facility links={len(new_fac)}  phone fills={len(phone_updates)}", flush=True)
print(dict(stats))
if DRY:
    sys.exit(0)

for i in range(0, len(new_ins), 500):
    client.table("hospital_insurers").insert(new_ins[i:i + 500]).execute()
print("insurer links inserted", len(new_ins), flush=True)
for i in range(0, len(new_fac), 500):
    client.table("hospital_facilities").insert(new_fac[i:i + 500]).execute()
print("facility links inserted", len(new_fac), flush=True)


def upd(item):
    hid, ph = item
    try:
        client.table("hospitals").update({"phone": ph}).eq("id", hid).execute()
        return True
    except Exception:
        return False


ok = 0
with ThreadPoolExecutor(max_workers=20) as ex:
    for f in as_completed([ex.submit(upd, it) for it in phone_updates]):
        ok += 1 if f.result() else 0
print("phones updated", ok, flush=True)
Path(ENR / "MH_SOURCE_ENRICH_LOG.json").write_text(json.dumps(
    {"at": NOW, "insurer_links": len(new_ins), "facility_links": len(new_fac), "phones": ok}, indent=2))
print("DONE")
