"""Build enrichment JSON extracts from raw pdfplumber dumps (see _raw/) + hand-transcribed data.
Run: .venv/bin/python data/pdf_extract/enrichment/_scripts/build.py
"""
import glob, json, os, re, sys
import pdfplumber

sys.path.insert(0, os.path.dirname(__file__))
import manual_data as M

BASE = "data/pdf_extract/enrichment/"
RAW = BASE + "_raw/"
ATT = "/Users/ananyamarathe/.cursor/projects/Users-ananyamarathe-Documents-school-MYP5-PP-trayam/attachments/a5e3fe85-92b4-4576-a683-7850304b971b/"
AR = "/Users/ananyamarathe/Downloads/Annual-Report-2024-25_compressed.pdf"


def cl(s):
    """collapse whitespace"""
    return re.sub(r"\s+", " ", (s or "").replace("\x00", "")).strip()


def H(name="", address="", city="", state="", pincode="", phone="", email="", facilities=None, notes="",
      page=None, valid_from=None, valid_until=None, excluded=False, **extra):
    d = {"name": cl(name), "address": cl(address), "city": cl(city), "state": cl(state), "pincode": cl(pincode),
         "phone": cl(phone), "email": cl(email), "facilities_explicit": facilities or [], "notes": cl(notes),
         "page": page, "valid_from": valid_from, "valid_until": valid_until, "excluded": excluded}
    d.update(extra)
    return d


def doc(document, issuer, publication_date, document_type, validity, insurer, hospitals, notes, incomplete=None):
    return {"document": document, "issuer": issuer, "publication_date": publication_date,
            "document_type": document_type, "validity": validity, "insurer_or_scheme": insurer,
            "hospitals": hospitals, "extraction_notes": notes, "incomplete_rows": incomplete or []}


def save(fname, d):
    out = BASE + os.path.splitext(fname)[0] + ".json"
    json.dump(d, open(out, "w"), ensure_ascii=False, indent=1)
    print(f"{out}: hospitals={len(d['hospitals'])} incomplete={len(d['incomplete_rows'])}")
    return out


def load(prefix):
    return json.load(open(glob.glob(RAW + prefix + "*.json")[0]))


def pin_of(s, spaced=True):
    m = re.findall(r"(?<!\d)(\d{3}\s?\d{3})(?!\d)" if spaced else r"(?<!\d)(\d{6})(?!\d)", s or "")
    return m[-1].replace(" ", "") if m else ""


def dmy(s):
    """dd.mm.yyyy / dd-mm-yyyy -> ISO if valid, else raw text"""
    s = cl(s)
    m = re.fullmatch(r"(\d{1,2})[.\-/](\d{1,2})[.\-/](\d{4})", s)
    if m:
        d, mo, y = map(int, m.groups())
        try:
            from datetime import date
            date(y, mo, d)
            return f"{y:04d}-{mo:02d}-{d:02d}"
        except ValueError:
            return s
    return s or None


def split_paren(s, seps=",;"):
    out, depth, cur = [], 0, ""
    for ch in s:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth = max(0, depth - 1)
        if ch in seps and depth == 0:
            out.append(cur)
            cur = ""
        else:
            cur += ch
    out.append(cur)
    return [cl(x).strip(". ") for x in out if cl(x).strip(". ")]


results = []  # for index


def register(fname, d, caveats, out):
    results.append({"document": d["document"], "json": os.path.basename(out), "document_type": d["document_type"],
                    "issuer": d["issuer"], "publication_date": d["publication_date"],
                    "hospital_count": len(d["hospitals"]),
                    "excluded_count": sum(1 for h in d["hospitals"] if h["excluded"]),
                    "incomplete_row_count": len(d["incomplete_rows"]), "key_caveats": caveats})


# ---------------------------------------------------------------- HDFC Pune network
def hdfc_pune():
    f = "62c5aa07e8c7d2a4bf807e88_HDFC_network_hospitals_-_Pune.pdf"
    r = load("62c5aa07")
    hs, inc = [], []
    for pi, tbs in enumerate(r["tables"]):
        for t in tbs:
            for row in t:
                if len(row) != 5 or not re.fullmatch(r"\d{6}", cl(row[4])):
                    continue
                name, addr, city, state, pin = [cl(c) for c in row]
                note = ""
                if not pin.startswith("41"):
                    note = f"Pincode {pin} does not look like a Pune (41xxxx) pincode; copied as printed."
                hs.append(H(name, addr, city, state, pin, notes=note, page=pi + 1))
    notes = ["Table columns: Hospital Name, Address, City, State, Pincode only; no phone, email or facility/specialty information is printed.",
             "Heading: 'HDFC ERGO Group Health Insurance Network Hospitals in Pune'. No publication/validity date printed.",
             "Names such as 'Vasan Eye Care Hospital', 'Dr.Potdar Dental Care Centre', 'Paranjpe Eye Clinic & Eye Surgery Centre', 'Tekawade Eye Clinic' indicate single-specialty facilities in the name only; facilities_explicit left empty."]
    d = doc(f, "HDFC ERGO General Insurance Company Ltd.", None, "network_list",
            {"from": None, "until": None, "notes": "No validity or publication date printed in the document."},
            "HDFC ERGO Group Health Insurance", hs, notes, inc)
    register(f, d, ["No facilities/phone/email in source", "Pincode inconsistencies copied as printed (e.g. 380061, 400012)"], save(f, d))


# ---------------------------------------------------------------- CGHS OM 2015
def cghs_om():
    f = "CGHS_O.M._dated_15.04.2015_-_Consolidated_list_of_Empanelled_Hospitals_under_CGHS_Pune.pdf"
    r = load("CGHS_O.M.")
    hs, inc = [], []
    for pi, tbs in enumerate(r["tables"]):
        for t in tbs:
            for row in t:
                if len(row) != 6 or not row[0] or not cl(row[0]).isdigit():
                    continue
                sno = cl(row[0])
                nm_cell = (row[1] or "")
                lines = [cl(x) for x in nm_cell.split("\n") if cl(x)]
                name_lines, wef = [], ""
                for i, ln in enumerate(lines):
                    if re.match(r"(Empanel+ed|w\.e\.f|Empanelled)", ln, re.I) or wef:
                        wef = (wef + " " + ln).strip()
                    else:
                        name_lines.append(ln)
                name = cl(" ".join(name_lines))
                addr = cl(row[2])
                status = cl(row[3])
                phone = "; ".join(cl(x) for x in (row[4] or "").split("\n") if cl(x))
                fac_raw = cl(row[5])
                facs = split_paren(re.sub(r"\.\s+and\b", ", and", fac_raw), ",;")
                facs = [re.sub(r"^and\s+", "", x, flags=re.I) for x in facs]
                notes = f"S.No {sno}. NABH/NABL status: {status}."
                if wef:
                    notes += f" {wef}."
                if int(sno) >= 63:
                    notes += " Diagnostic laboratory/imaging centre (listed in the same OM annexure), not an inpatient hospital."
                city = "Pune" if re.search(r"pune|pimpri|chinchwad|nigdi|aundh|wanowrie|kothrud|dehu", addr + name, re.I) else ""
                if "dehu road" in addr.lower() and "pune" not in addr.lower():
                    city = "Dehu Road"
                h = H(name, addr, city, "Maharashtra", pin_of(addr), phone, "", facs, notes, pi + 1,
                      facilities_raw=fac_raw, nabh_nabl_status=status)
                if not h["pincode"]:
                    inc.append({"page": pi + 1, "sno": sno, "name": name, "issue": "no pincode in address"})
                hs.append(h)
    hs.sort(key=lambda h: int(re.search(r"S\.No (\d+)", h["notes"]).group(1)))
    notes = ["Page 1 is a scanned Office Memorandum (F No: CGHS/PNE/ESTT 4-13/2014-15/2873, dated April 15, 2015, Office of the Additional Director, CGHS Pune); remaining pages are text tables.",
             "OM states fresh empanelment completed vide OM dated 13/11/2014 and continuous empanelment completed 28/02/2015; list shows effective dates (all HCOs empanelled w.e.f. 17/11/2014 unless otherwise specified below their names).",
             "NABH/NABL status as printed per row (several rows 'Non-NABH'); this is a 2015 list and is historic - the 2026 Empanelment Order supersedes/continues for current status.",
             "facilities_explicit are the phrases from the 'FACILITIES EMPANELLED FOR' column split on commas/semicolons (parentheses kept intact); the original text is in facilities_raw. Phrases like 'and other available facilities' are copied as printed.",
             "S.No 52-62 are exclusive eye/dental clinics; S.No 63-66 are diagnostic laboratories/imaging centres.",
             "State 'Maharashtra' filled for all rows because the list is for CGHS Pune; not printed on every address."]
    d = doc(f, "Office of the Additional Director, CGHS Pune (Central Government Health Scheme)", "2015-04-15", "empanelment",
            {"from": "2014-11-17", "until": None, "notes": "Empanelled w.e.f. 17/11/2014 unless otherwise specified; no end date printed."},
            "CGHS (Central Government Health Scheme) Pune", hs, notes, inc)
    register(f, d, ["2015 historic list (HCOs empanelled w.e.f. 17/11/2014)", "Includes 4 diagnostic labs", "NABH status as of 2015"], save(f, d))


# ---------------------------------------------------------------- Empanelment order 2026
def emp_order():
    f = "30102026153521_Empanelment-Order-29.6.26_compressed.pdf"
    hs = []
    for (sec, sr, name, addr, pin, tier, cat, nabh, val, person, phone, email, page) in M.EMP:
        city = "Pune"
        for c in ["Chh. Sambhajinagar", "Chh Sambhajinagar", "Kolhapur", "Miraj", "Solapur"]:
            if c.lower() in addr.lower():
                city = {"Chh Sambhajinagar": "Chhatrapati Sambhajinagar", "Chh. Sambhajinagar": "Chhatrapati Sambhajinagar"}.get(c, c)
        notes = f"{sec} (Annexure sr. no. {sr}). City category (Tier): {tier}. NABH/NABL status: {nabh}. Contact person for CGHS: {person}."
        if val:
            notes += f" Validity upto {val}."
        else:
            notes += " Validity date not printed for this row."
        h = H(name, addr, city, "Maharashtra", pin, phone, email, [cat], notes, page,
              valid_until=dmy(val) if val else None, excluded=False,
              nabh_status=nabh, tier=tier, category_as_printed=cat, cghs_contact_person=person, annexure=sec)
        hs.append(h)
    for (sr, name, addr, pin, contact) in M.EYE:
        ph = re.sub(r"[^\d/]", " ", contact)
        city = "Chhatrapati Sambhajinagar" if "Sambhajinagar" in addr else "Pune"
        notes = (f"Existing Eye Hospitals/Centres continued under CGHS Pune up to 31/12/2026 or until other instructions (annexure sr. no. {sr}, page 10). "
                 f"Contact as printed: {contact}. Address-only annexure: no NABH status, validity, email or facilities listed.")
        hs.append(H(name, addr, city, "Maharashtra", pin, cl(ph), "", ["Eye Hospital/Centre"], notes, 10,
                    valid_until="2026-12-31", excluded=False, annexure="Existing Eye Hospitals continued up to 31/12/2026"))
    notes = ["Source PDF is a scanned image with a poor OCR layer; all rows were transcribed visually from rendered page images (pages 2-10). Re-verify critical values (phones/emails) against the original.",
             "Office Order No. CGHS/PNE/Estt.4-13/2026/3745 (number partly handwritten), dated 29/10/2026 (printed), issued by Additional Director, CGHS Pune (Dr. Sanjeev T. Kendre). The file name says '29.6.26' but the printed date on the order is 29/10/2026.",
             "Order refers to earlier orders dated 05.06.2026, 15.07.2026 and 14.08.2026; empanelment valid 03 years per CGHS Empanelment Guidelines/MoA or till next empanelment scheme, whichever earlier.",
             "Annexure-I sections: OLD Re-empanelled HCOs (Pune region: 48; Chh. Sambhajinagar: 5), NEW empanelled HCOs (Pune: 9; Chh. Sambhajinagar: 5; Kolhapur: 3; Miraj/Sangli: 1; Solapur: 1), plus 20 existing eye hospitals continued up to 31/12/2026.",
             "'Category' column (Hospital / Eye Hospital / Dental Clinic / Chemotherapy Centre / Diagnostic and Imaging Lab) is stored as facilities_explicit; no detailed specialty list is printed in this order.",
             "Row 43 (Ruby Hall Clinic) phone is printed with 11 digits ('77588666191'); copied as printed. Row 10 email printed as 'pawarankush@88966.gmail.com'.",
             "Rows 7, 8 and 48 (Dr Lal Path Lab, Thyrocare, Metropolis) are labs, listed with NABL status. Row 48 is printed category 'Hospital' in the source.",
             "Page 11 is a faded back-side (Hindi version) scan; no additional data."]
    d = doc(f, "Office of the Additional Director, CGHS Pune (Ministry of Health & Family Welfare)", "2026-10-29", "empanelment",
            {"from": None, "until": None, "notes": "Empanelment valid for 03 years (per guidelines/MoA) or till next scheme; per-HCO validity dates stored in valid_until (NABH/NABL validity). Existing eye hospitals continued up to 31/12/2026."},
            "CGHS (Central Government Health Scheme) Pune", hs, notes, [])
    register(f, d, ["Scanned image, manually transcribed", "Per-row 'valid_until' = NABH/NABL validity stated for CGHS", "Eye hospitals list has address+contact only"], save(f, d))


# ---------------------------------------------------------------- SST lists
SST_ADDR_START = re.compile(r"^(Plot|Sr\.?|S\.? ?No|Survey|Gat|Near|Opp|Shop|Flat|Door|D\.? ?No|Behind|At|Post|Kushalnagar|C\.S|CTS|Lower|Ground|Unit|Sector|Gala|\d|[A-Z]-?\d|Dist|Tal|P\.O)", re.I)


def sst_parse(cellname):
    lines = [cl(x) for x in (cellname or "").split("\n") if cl(x)]
    name_parts = []
    rest = []
    done = False
    for i, ln in enumerate(lines):
        if done:
            rest.append(ln)
            continue
        if i > 0 and SST_ADDR_START.match(ln):
            done = True
            rest.append(ln)
            continue
        if "," in ln:
            before, after = ln.split(",", 1)
            name_parts.append(before)
            if after.strip():
                rest.append(after.strip())
            done = True
        else:
            name_parts.append(ln)
    return cl(" ".join(name_parts)), cl(" ".join(rest))



def sst_facilities(spec):
    txt = (spec or "").strip()
    # collapse letter-spaced words ("C a r d i o t h o r a c ic")
    txt = re.sub(r"((?:\b[A-Za-z]\b ){5,}[A-Za-z]{1,2}\b)", lambda m: m.group(0).replace(" ", ""), txt)
    txt = txt.replace("CardiothoracicVascular", "Cardiothoracic Vascular")
    lines = [cl(x) for x in txt.split("\n") if cl(x)]
    if not lines:
        return []
    if txt.count(",") >= 2:
        items = split_paren(" ".join(lines), ",;")
    else:
        merged = []
        for l in lines:
            if merged and (l[0].islower() or l.startswith("(") or re.search(r"(\band|&|\bof|Cardiothoracic|\(excluding)$", merged[-1])):
                merged[-1] += " " + l
            else:
                merged.append(l)
        items = []
        for m_ in merged:
            items += split_paren(m_, ",;")
    out = []
    for it in items:
        it = cl(it).strip(". ")
        if not it or it.lower() == "nil":
            continue
        if it.startswith("(") and out:
            out[-1] += " " + it
        else:
            out.append(it)
    return out


def sst_phone(contact):
    t = cl(contact)
    nums = []
    for part in re.split(r"[,/;]|\bMs\b|\bMr\b|\bDr\b|\bSmt\b", t):
        for mm in re.findall(r"\d[\d \-]{5,}\d", part):
            n = re.sub(r"\s+", "", mm).replace("- ", "-")
            n = re.sub(r"-+$", "", n)
            if n not in nums:
                nums.append(n)
    return "; ".join(nums)


def sst_doc(fname, prefix, title, pub, notes_extra, caveats, pubdate_note):
    r = load(prefix)
    hs, inc = [], []
    for pi, tbs in enumerate(r["tables"]):
        for t in tbs:
            for row in t:
                if len(row) != 9 or not row[0] or not re.fullmatch(r"\d+", cl(row[0])):
                    continue
                sr, region, nm, spec, inv, contact, email, vf, vu = row
                name, addr = sst_parse(nm)
                facs = sst_facilities(spec)
                invs = cl(inv)
                email_c = cl(re.sub(r"\s*\n\s*", "", email or "")).strip(",; ")
                email_c = re.sub(r"\s+", " ", email_c)
                phone_raw = cl(contact)
                phone = sst_phone(contact)
                region_c = cl(region)
                notes = f"Sr. {cl(sr)}. SST region: {region_c}. SST investigations: {invs or 'not stated'}."
                try:
                    vu_iso = dmy(vu)
                except Exception:
                    vu_iso = cl(vu)
                h = H(name, addr, region_c, "Maharashtra" if True else "", pin_of(addr), phone, email_c, facs, notes, pi + 1,
                      valid_from=dmy(vf), valid_until=vu_iso, excluded=False,
                      sst_investigations=invs, region=region_c, name_address_raw=cl(nm), contact_raw=phone_raw)
                if not h["pincode"]:
                    inc.append({"page": pi + 1, "sr": cl(sr), "name": name, "issue": "no pincode parsed from address"})
                hs.append(h)
    d = doc(fname, "SRO Pune (organisation expansion not printed; hospital emails reference ESIC)", pub, "empanelment",
            {"from": None, "until": None, "notes": "Validity is per hospital (valid_from / valid_until)."}, "SST (Super Speciality Treatment) tie-up", hs,
            ["'SST tie-up' list of Health Care Organisations: columns Region, Name & Address, Specialty, SST Investigation, Contact, Email id, Valid from, Valid upto.",
             "city = SST Region column value (e.g. Pune, Kolhapur, Ahilyanagar (Ahmednagar)); the actual town is inside the address text. state 'Maharashtra' filled because all regions listed are in Maharashtra.",
             "name/address were split heuristically (name = text up to first comma); original cell kept in name_address_raw. Verify names for rows where the name has no comma.",
             "facilities_explicit = Specialty column items only; SST investigations (CT/MRI etc.) kept separately in sst_investigations."] + notes_extra, inc)
    register(fname, d, caveats, save(fname, d))
    return d


# ---------------------------------------------------------------- mh_circle
def mh_circle():
    f = "mh_circle_hosp_list.pdf"
    r = load("mh_circle")
    hs, inc = [], []
    ba, ssa_last = "", ""
    for pi, tbs in enumerate(r["tables"]):
        for t in tbs:
            for row in t:
                if len(row) != 8 or cl(row[0]).startswith(("SN", "14 SN")) or "LIST OF" in cl(row[0]):
                    continue
                sn, b, ssa, nm, contact, valid, rate, mode = [cl(c) for c in row]
                if b:
                    ba = b
                if not nm:
                    continue
                if nm.upper() == "NIL":
                    inc.append({"page": pi + 1, "ba": ba, "ssa": ssa, "issue": "NIL - no hospital listed for this SSA"})
                    continue
                nm_clean = re.sub(r"^\d+\s*\.?\s*", "", nm)
                # name vs address: name up to first comma else whole text
                name, _, addr = nm_clean.partition(",")
                if not addr:
                    mk = re.search(r"\s(?=(PLOT|S\.? ?NO|SR\.? ?NO|SECTOR|SURVEY|NEAR|NR|OPP|BEHIND|GROUND|CTS|SHOP|OFFICE)\b)", nm_clean) if nm_clean.isupper() or re.search(r"[A-Z]{4,} [A-Z]{3,}", nm_clean) else None
                    if mk and mk.start() > 8:
                        name, addr = nm_clean[:mk.start()], nm_clean[mk.start():]
                    else:
                        name, addr = nm_clean, ""
                vf, vu = None, None
                m = re.match(r"(\d{2}-\d{2}-\d{4})\s*to\s*(\d{2}-\d{2}-\d{4})", valid)
                if m:
                    vf, vu = dmy(m.group(1)), dmy(m.group(2))
                else:
                    vu = dmy(valid) if valid else None
                notes = f"BSNL SSA: {ssa}. Rate of payment: {rate}. Mode of payment: {mode}. Agreement valid till (as printed): {valid or 'not printed'}."
                h = H(name, addr, ssa, "Maharashtra", pin_of(nm_clean, spaced=False), contact, "", [], notes, pi + 1, valid_from=vf, valid_until=vu,
                      name_address_raw=nm, rate_of_payment=rate, mode_of_payment=mode, bsnl_ssa=ssa)
                if not contact:
                    inc.append({"page": pi + 1, "name": name, "issue": "no contact number printed"})
                if not valid:
                    inc.append({"page": pi + 1, "name": name, "issue": "no agreement validity printed"})
                hs.append(h)
    notes = ["Heading: 'LIST OF HOSPITALS EMPANELLED IN BSNL MH TELECOM CIRCLE (BA WISE) (as on 18/02/2026)'. Empanelment for BSNL (Maharashtra Telecom Circle) beneficiaries; rate of payment mostly CGHS/NABH-CGHS rates; mode cashless or cash.",
             "No facilities/specialties are printed (some names imply eye/dental/ortho clinics - not copied into facilities_explicit).",
             "city = SSA column (BSNL telecom SSA, e.g. Pune, Nagpur, Nasik, Kalyan); actual town may differ. The BA (business area) column is NOT recorded: BA labels are vertically-merged cells whose text lands mid-block, so row-wise BA assignment was unreliable. Address is whatever follows the name in the 'Name of Hospital and Address' cell (often missing).",
             "Many agreement validity dates are already past as of the list date or the current date (e.g. 31-08-2025, 15-06-2025, 31-03-2026); stored as printed.",
             "Rows with 'NIL' (no hospital for that SSA) are recorded in incomplete_rows, not in hospitals.",
             "Some validity cells hold 'dd-mm-yyyy to dd-mm-yyyy' ranges - split into valid_from/valid_until. Invalid date '30/02/2026' (Bharati Hospital) kept as printed."]
    d = doc(f, "BSNL (Bharat Sanchar Nigam Ltd.) Maharashtra Telecom Circle", "2026-02-18", "empanelment",
            {"from": None, "until": None, "notes": "'as on 18/02/2026'; per-hospital 'Agreement Valid Till' in valid_until."},
            "BSNL MH Telecom Circle medical empanelment (CGHS rates)", hs, notes, inc)
    register(f, d, ["No facilities listed", "Many agreements expired by validity date", "city = SSA column"], save(f, d))


# ---------------------------------------------------------------- PMC facilities
def pmc():
    f = "117354a8-7bea-4ebe-9aa4-560fcb877aa6.pdf"
    r = load("117354a8")
    hs, inc = [], []
    seen = set()
    for pi, tbs in enumerate(r["tables"]):
        for t in tbs:
            for row in t:
                row = [cl(c) for c in row]
                if not row or row[0] in ("City Name",):
                    continue
                if row[0] == "Pune" and len(row) >= 18:
                    # public facility table (page 1-2): fix 1-char overflow between cells
                    nm_cell, type_cell = row[5], row[6]
                    m = re.match(r"^(.?)(Hospital|Dispensary|Maternity|Health)(.*)$", type_cell)
                    lead, rest = (m.group(1), m.group(2) + m.group(3)) if m else ("", type_cell)
                    name = nm_cell + lead
                    typ = rest
                    if typ.lower().startswith("dispensary"):
                        continue
                    cls_c = row[7]
                    cls_c = re.sub(r"^.", "", cls_c, count=0) if False else cls_c
                    ward = row[2]
                    vals = row[9:18]
                    hs.append(H(name, "", "Pune", "Maharashtra", "", "", "", [], "", pi + 1,
                                facility_type_as_printed=typ + (row[7][:0]),
                                facility_class="Public" if "Public" in row[7] else row[7],
                                level=row[8], zone_ward=f"Zone: {row[1]}; Ward: {row[2]}", pharmacy_available=row[9],
                                numeric_columns_raw=row[10:16], ambulance_service=row[16], ambulance_count=row[17],
                                beds_inferred=row[11]))
                    hs[-1]["notes"] = ("Public (PMC) facility. Source cells are truncated at ~11 characters, so name/type/ward are truncated as printed (leading overflow letter re-attached). "
                                       f"Level: {row[8]}. Pharmacy available: {row[9]}. Ambulance service: {row[16]}; count of ambulances: {row[17]}. "
                                       f"Numeric columns (headers truncated in PDF: 'Number of B..', 'Number of B..', 'Number of D..', 'Number of N..', 'Number of M..'): {row[10:15]}; average monthly value column: {row[15]}. "
                                       f"Second numeric column ({row[11]}) is treated as bed count (matches hospital sizes) - header truncated, inferred.")
                elif row[0].isdigit() and len(row) >= 12 and row[1] == "Pune":
                    sno = row[0]
                    if sno in seen:
                        continue
                    seen.add(sno)
                    nm_cell, type_cell = row[5], row[6]
                    m = re.match(r"^(.?)(MAT\+GEN|MATERNITY|GENERAL|GENRAL|GEN|ortho\.|OPTHLM|OPTHALM|specialit|speciality|pediatric|[A-Za-z\+\.]+)$", type_cell)
                    # leading overflow letter is the char before the type keyword (only when keyword starts with an uppercase token)
                    lead = ""
                    typ = type_cell
                    KNOWN = {"mat+gen", "mat+ gen", "maternity", "general", "genral", "gen", "ortho.", "opthlm", "opthalm", "opthalmo", "opthal", "opth.",
                             "optahlm", "opthom", "ent", "speciality", "specility bo", "pediatric", "aurvedic", "urology", "cardiolog", "canser", "mat+ent",
                             "mat+orth", "homeopat", "civf", "gen+ o", "general+ o", "sergical", "ayurved & p", "cardiologist"}
                    for k in range(0, 3):
                        if type_cell[k:].lower() in KNOWN:
                            lead, typ = type_cell[:k], type_cell[k:]
                            break
                    name = nm_cell + lead
                    beds = row[11]
                    hs.append(H(name, "", "Pune", "Maharashtra", "", "", "", [],
                                "", pi + 1, facility_class="private", facility_type_as_printed=typ,
                                zone_ward=f"Zone No: {row[2]}; Ward: {row[3]}", beds_inferred=beds,
                                numeric_columns_raw=row[8:18]))
                    hs[-1]["notes"] = (f"Private facility sr. {sno} (type as printed: {typ}; names are truncated at ~11 characters in the source). "
                                       f"Unlabelled numeric column value {beds} (treated as bed count - header absent on these pages, inferred). Other columns: {row[8:18]}.")
    notes = ["PDF is a PMC (Pune Municipal Corporation) spreadsheet print-out; cell text is clipped by column width, so facility names (and types/headers) are truncated (~11 characters). Names are NOT complete.",
             "Pages 1-2 list public facilities (Type 'Hospital (...)' or 'Dispensary (...)'); dispensaries were skipped per instruction. Only the 'Hospital (...)' public rows are included.",
             "Pages 2-15 list private nursing homes/hospitals (type codes such as MAT+GEN, GENERAL/GENRAL, ortho., OPTHLM, MATERNITY, speciality, pediatric). All are included as hospital-type facilities; these are small nursing homes in many cases (see beds).",
             "No address, phone or pincode is printed; only zone/ward. State 'Maharashtra' filled because city is Pune (PMC).",
             "'beds_inferred' is the numeric column that matches bed counts (public: second numeric column; private: the column after the three 'N.A.' columns). Headers are truncated or absent - treat as approximate and verify.",
             "facilities_explicit intentionally empty: no facility lists are printed (type code only, in facility_type_as_printed)."]
    d = doc(f, "Pune Municipal Corporation (PMC) - health facility listing (issuer inferred from content: City Name/Zone/Ward columns for Pune)", None, "directory",
            {"from": None, "until": None, "notes": "No date printed."}, "PMC/Pune public health facilities (not an insurer list)", hs, notes, inc)
    register(f, d, ["Names truncated in source", "No address/phone", "Bed counts inferred from unlabelled columns", "Dispensaries skipped"], save(f, d))


# ---------------------------------------------------------------- ITGI
def itgi():
    f = "list-of-network-hospitals_v3.pdf"
    rows = []
    for fn in sorted(glob.glob(RAW + "itgi_*.json"), key=lambda x: int(re.findall(r"\d+", os.path.basename(x))[0])):
        for p in json.load(open(fn)):
            for t in p["tables"]:
                for r in t:
                    if len(r) == 10 and r[0] and cl(r[0]).isdigit():
                        rows.append((p["page"], [cl(c) for c in r]))
    total = len(rows)
    hs, inc = [], []
    for page, r in rows:
        sr, name, addr, city, pin, std, tel, rohini, state, zone = r
        if state.strip().lower() != "maharashtra":
            continue
        pref = name.endswith("**") or "**" in name
        name_c = name.replace("**", "").strip()
        phone = (std + " " + tel).strip() if tel else std
        rm = re.search(r"(8900\d{9})", rohini)
        rohini_n = rm.group(1) if rm else rohini
        pin_raw = pin
        if not re.fullmatch(r"\d{6}", pin):
            pin = ""
        notes = f"List Sr. No {sr}; ROHINI code {rohini_n}; Zone: {zone}."
        if rohini_n != rohini:
            notes += f" (printed ROHINI text: '{rohini}', stray characters removed)"
        if pin_raw != pin:
            notes += f" Pincode as printed (garbled): '{pin_raw}'."
        if pref:
            notes += " Marked ** = Preferred Provider Network (ITGI has negotiated package rates)."
        h = H(name_c, addr, city, state, pin, phone, "", [], notes, page, rohini_code=rohini_n, preferred_provider=pref, list_sr_no=sr)
        if pin_raw != pin:
            inc.append({"page": page, "sr": sr, "name": name_c, "issue": f"pincode '{pin_raw}' not 6 digits (garbled in source); pincode left blank"})
        hs.append(h)
    notes = [f"List Published on 15/11/2026 per page header. Total rows parsed in the whole PDF: {total} (sequence 1..{total} complete across 778 pages); Maharashtra rows extracted: {len(hs)}.",
             "ALL Maharashtra rows extracted (state column == 'Maharashtra'); other states skipped. No facility/specialty information is printed.",
             "Hospitals marked '**' are Preferred Provider Network hospitals with ITGI-negotiated package rates (flag preferred_provider).",
             "Insurer name is not spelled out in the PDF; header refers to 'ITGI' only. Policyholders using non-network hospitals claim under reimbursement.",
             "Phone = STD code + telephone as printed (some telephones are truncated/combined in the PDF)."]
    d = doc(f, "ITGI (insurer name not expanded in document)", "2026-11-15", "network_list",
            {"from": "2026-11-15", "until": None, "notes": "'List Published on 15/11/2026'; no expiry printed."},
            "ITGI (cashless network / 'anywhere cashless')", hs, notes, inc)
    register(f, d, [f"Maharashtra-only subset of {total} national rows", "No facilities listed", "** = preferred provider flag"], save(f, d))


# ---------------------------------------------------------------- ICICI
def icici():
    f = "ICICI_Lombard.Updated.pdf"
    rows = []
    for fn in glob.glob(RAW + "icici_*.json"):
        rows += json.load(open(fn))
    rows.sort(key=lambda r: r["page"])
    pat = re.compile(r"^(.*?)\(\s*City\s*-\s*(.*?)\s*\)\s*,\s*(.*?)\s*,\s*([A-Za-z &\.]+?)\s*,\s*(\d{6})\s*$")
    hs, inc = [], []
    total = len(rows)
    seen = set()
    for r in rows:
        raw = r["raw"]
        m = pat.match(raw)
        if not m:
            if "Maharashtra" in raw.replace("MMaahhaarraasshhttrraa", "Maharashtra") or "aahhaarraassh" in raw:
                inc.append({"page": r["page"], "name": r["name"], "raw": raw, "issue": "address text garbled (doubled characters) in PDF; could not parse"})
            continue
        addr, cityb, city, state, pin = m.groups()
        if state.strip() != "Maharashtra":
            continue
        key = (r["name"], cl(addr), pin)
        dup = key in seen
        seen.add(key)
        hs.append(H(r["name"], addr, city, state, pin, "", "", [],
                    f"Source address text: '{cl(addr)} (City - {cityb})'." + (" Duplicate of an earlier identical row." if dup else ""), r["page"]))
    notes = [f"Heading: 'List of hospitals', 'Last updated on 06/07/2025', Supplier Name 'ICICI Lombard General Insurance Company Ltd.'. Disclaimer: network lists are subject to change at the discretion of the insurer.",
             f"Two-column page layout; hospital name = larger 9.3pt line(s); address = following 8.1pt lines ending '( City - X ) ,City,State ,PIN'. Total hospital blocks parsed (all states): {total}; Maharashtra blocks extracted: {len(hs)} (ALL Maharashtra rows).",
             "No phone numbers, emails or facilities/specialties are printed. facilities_explicit empty. Names like 'Eye'/'Dental' in the name are not copied as facilities.",
             "A few blocks have doubled-character garbled text in the PDF and could not be parsed; they are listed in incomplete_rows (if Maharashtra).",
             "'City' = value in the structured part of the address ('...,City,State ,PIN'), which may be a district/region name rather than the postal locality."]
    d = doc(f, "ICICI Lombard General Insurance Company Ltd.", "2025-07-06", "network_list",
            {"from": None, "until": None, "notes": "'Last updated on 06/07/2025'; no expiry printed; subject to change."},
            "ICICI Lombard General Insurance (cashless network)", hs, notes, inc)
    register(f, d, [f"Maharashtra-only subset of ~{total} national hospital blocks", "No phone/facilities in source", "Last updated 06/07/2025"], save(f, d))


# ---------------------------------------------------------------- HDFC exclude list
def hdfc_excl():
    f = "EXCLUDE_LIST_OF_HDFC_ERGO_AS_DATED_30_09_2026_e5c9e3766c.pdf"
    rows = []
    for fn in glob.glob(RAW + "hdfcx_*.json"):
        rows += json.load(open(fn))
    rows.sort(key=lambda r: int(r["sno"]))
    total = len(rows)
    hs, inc = [], []
    for r in rows:
        if "MAHARASHTRA" not in r["state"].upper():
            continue
        dm = re.search(r"(\d{1,2}-[A-Za-z]{3}-\d{2})", r["date"])
        eff = dm.group(1) if dm else cl(r["date"])
        try:
            from datetime import datetime
            eff_iso = datetime.strptime(eff, "%d-%b-%y").strftime("%Y-%m-%d")
        except Exception:
            eff_iso = eff
        city = cl(r["city"])
        city = {"AHMEDNA GAR": "AHMEDNAGAR", "AURANGA BAD": "AURANGABAD"}.get(city, city)
        notes = (f"EXCLUDED by HDFC ERGO. Remarks: {cl(r['remarks'])}. Effective date: {eff}. S.No {r['sno']}; hospital code {cl(r['code'])}; "
                 f"ROHINI {cl(r['rohini'])}; Vidal Id {cl(r['vidal'])}; Zone {cl(r['zone'])}.")
        h = H(r["name"], r["addr"], city, "Maharashtra", cl(r["pin"]), "", "", [], notes, r["page"], valid_from=eff_iso, valid_until=None, excluded=True,
              exclusion_remarks=cl(r["remarks"]), hospital_code=cl(r["code"]), rohini=cl(r["rohini"]), list_sno=r["sno"])
        if not re.fullmatch(r"\d{6}", h["pincode"]):
            inc.append({"page": r["page"], "sno": r["sno"], "name": h["name"], "issue": "pincode not 6 digits"})
        hs.append(h)
    notes = [f"Heading: 'EXCLUDE LIST OF HDFC ERGO AS DATED 30-09-2026'. Total exclusion rows parsed (all states): {total} (S.No 1..{total} complete); Maharashtra rows extracted: {len(hs)} (ALL Maharashtra rows).",
             "EVERY row is an EXCLUSION (excluded=true): remarks are 'HDFC Exclusion', 'Industry Excluded' or 'Both HDFC / Industry'. These hospitals must NOT be treated as network/accepted.",
             "valid_from = effective date of exclusion (column 'EFFECTIVE DATE'); no end date.",
             "Rows are text-aligned bottom-up in the PDF (multi-line cells extend upward); extraction was done by anchoring words to the S.NO line. Names/addresses spanning wrapped lines were re-joined - spot check recommended.",
             "No phone/email/facilities printed. City values wrapped across lines in source were rejoined (e.g. 'AHMEDNAGAR')."]
    d = doc(f, "HDFC ERGO General Insurance Company Ltd.", "2026-09-30", "exclusion_list",
            {"from": "2026-09-30", "until": None, "notes": "'AS DATED 30-09-2026'; per-row effective dates in valid_from."},
            "HDFC ERGO", hs, notes, inc)
    register(f, d, [f"EXCLUSION list - Maharashtra subset of {total} rows", "excluded=true for all", "bottom-aligned multi-line cells; verify names"], save(f, d))


# ---------------------------------------------------------------- NABH certificates
def nabh(fname, prefix, name, addr_lines, pin, cert, valid_from, valid_until, extra_notes, bullet_xs, crop_top_kw="Clinical"):
    path = ATT + fname
    with pdfplumber.open(path) as pdf:
        p = pdf.pages[0]
        words = p.extract_words()
        # top of the scope table: the "Clinical" word followed by "Services"
        top = next(w["top"] for i, w in enumerate(words) if w["text"] == "Clinical" and words[i + 1]["text"] == "Services") - 3
        bottom = [w["top"] for w in words if w["text"] == cert][-1] - 2
        bounds = [0, bullet_xs[1] - 10, bullet_xs[2] - 9, p.width]
        centers = bullet_xs
        sections = {}
        order = []
        sec = None
        for ci in range(len(centers)):
            c = p.crop((bounds[ci], top, bounds[ci + 1], bottom))
            cur = None
            for ln in [l["text"] for l in c.extract_text_lines()]:
                t = ln.strip()
                if t in M.NABH_SECTIONS:
                    sec = t
                    sections.setdefault(sec, [])
                    if sec not in order:
                        order.append(sec)
                    cur = None
                    continue
                if t.startswith("•"):
                    cur = t.lstrip("• ").strip()
                    sections.setdefault(sec, []).append(cur)
                elif sec and sections.get(sec):
                    prev = sections[sec][-1]
                    sections[sec][-1] = (prev + ("" if prev.endswith("-") else " ") + t).strip()
    return sections, order


def nabh_docs():
    out = []
    # --- Jupiter Baner
    f1 = "H-2020-0723_5th_Edition_Revised.pdf"
    sec1, ord1 = nabh(f1, "H-2020", None, None, None, "H-2020-0723", None, None, None, [90, 325, 559])
    facs1 = [x for s in ord1 for x in sec1[s]]
    h1 = H("Jupiter Lifeline Hospitals Ltd.", "Baner-Pimple Nilakh Road, Near Ambedkar Bridge Baner, Haveli, Pune - 411045, Maharashtra", "Pune", "Maharashtra",
           "411045", "", "", facs1,
           "NABH 5th Edition scope of accreditation. Certificate No. H-2020-0723. Date of first certification: July 02, 2020. Previous cycle: July 02, 2020 to July 01, 2023. Valid from July 20, 2023 to July 01, 2027.",
           1, valid_from="2023-07-20", valid_until="2027-07-01", excluded=False,
           facilities_by_section=sec1, nabh_certificate_no="H-2020-0723", first_certification="2020-07-02",
           accreditation="NABH (National Accreditation Board for Hospitals & Healthcare Providers) 5th Edition standards")
    n1 = ["Document is a single-page NABH 'Scope of Accreditation' certificate (not a clinical guideline or hospital list); it carries the explicit accreditation scope for one hospital: Jupiter Lifeline Hospitals Ltd., Baner, Pune.",
          "facilities_explicit = every bullet in the scope table (Clinical Services, Diagnostic Services, Laboratory Services, Pharmacy, Transfusions Services, Professions Allied to Medicine, Support Services), copied verbatim; grouped copy in facilities_by_section. Some wrapped bullets were re-joined.",
          "Qualifiers are copied as printed, e.g. 'Psychiatry (Only OPD)'. The scope is accreditation scope, not a statement of bed counts.",
          "NABH SI No. 015099. Signed by Dr. Atul Mohan Kochhar, CEO NABH. Phone +91-11-42600600, helpdesk@nabh.co (NABH contact, not hospital contact). No hospital phone/email printed."]
    d1 = doc(f1, "National Accreditation Board for Hospitals & Healthcare Providers (NABH), New Delhi", "2023-07-20", "other",
             {"from": "2023-07-20", "until": "2027-07-01", "notes": "Certificate No. H-2020-0723; first certified July 02, 2020; valid thru July 01, 2027."},
             "NABH accreditation (5th Edition) - Jupiter Lifeline Hospitals Ltd., Baner Pune", [h1], n1, [])
    out.append((f1, d1, ["NABH certificate (single hospital), not a list", "Scope parsed from 3-column layout"]))
    # --- Manipal Baner
    f2 = "H-2023-1260_5th_Edition.pdf"
    sec2, ord2 = nabh(f2, "H-2023", None, None, None, "H-2023-1260", None, None, None, [101, 337, 574])
    facs2 = [x for s in ord2 for x in sec2[s]]
    h2 = H("Manipal Hospital", "Baner, Pune - 411045, Maharashtra", "Pune", "Maharashtra", "411045", "", "", facs2,
           "NABH 5th Edition scope of accreditation. Certificate No. H-2023-1260. Valid from October 26, 2023 to October 25, 2027.",
           1, valid_from="2023-10-26", valid_until="2027-10-25", excluded=False,
           facilities_by_section=sec2, nabh_certificate_no="H-2023-1260",
           accreditation="NABH (National Accreditation Board for Hospitals & Healthcare Providers) 5th Edition standards")
    n2 = ["Document is a single-page NABH 'Scope of Accreditation' certificate (not a clinical guideline or hospital list) for Manipal Hospital, Baner, Pune.",
          "facilities_explicit = every bullet in the scope table, copied verbatim (grouped in facilities_by_section). Wrapped bullets re-joined.",
          "Printed address is only 'Baner, Pune - 411045, Maharashtra' (no street address). NABH SI No. 016017. No hospital phone/email printed."]
    d2 = doc(f2, "National Accreditation Board for Hospitals & Healthcare Providers (NABH), New Delhi", "2023-10-26", "other",
             {"from": "2023-10-26", "until": "2027-10-25", "notes": "Certificate No. H-2023-1260; valid thru October 25, 2027."},
             "NABH accreditation (5th Edition) - Manipal Hospital, Baner Pune", [h2], n2, [])
    out.append((f2, d2, ["NABH certificate (single hospital), not a list"]))
    for f, d, cav in out:
        register(f, d, cav, save(f, d))
    return sec1, sec2


# ---------------------------------------------------------------- Jupiter annual report
def annual():
    f = "Annual-Report-2024-25_compressed.pdf"
    src = "Jupiter Life Line Hospitals Limited Annual Report 2024-25"
    thane = H("Jupiter Hospital, Thane (Jupiter Life Line Hospitals Limited)", "Jupiter Hospital, Eastern Express Highway, Opp. Flower Valley, Thane (W), Thane - 400601, Maharashtra",
              "Thane", "Maharashtra", "400601", "022 6297 6630 (corporate office phone, p.104)", "",
              ["Multi-organ transplant centre (p.5: 'Thane also houses JLHL's ... multi-organ transplant centre')",
               "NABH accreditation (p.23: 'Accreditation for Thane Hospital by the National Accreditation Board')",
               "NABH Digital Health - Gold Standard accreditation (p.4, p.10, p.17)",
               "ISO 15189:2012 accreditation for the department of laboratory medicine (NABL, p.23)",
               "Second MRI machine (p.10)", "Second cardiac cath lab (p.10)", "Two additional operating theatres (p.10)",
               "Daycare and chemotherapy suite expanded from 14 to 22 beds (p.6)", "New OPD cluster (p.10)",
               "Robotic neuro-rehabilitation / neurorehabilitation centres (p.5; report attributes 'regional benchmarks in robotic and computer-assisted neurorehabilitation' to Thane and Indore)",
               "Liver transplant performed (p.9: JLHL Thane executed life-saving liver transplant with organ from Indore)"],
              "Operating hospital. Operating beds 377 (p.4), total bed capacity 377 (p.6 table). Avg occupancy 65.5% (p.4). All hospitals NABH SAFE-I certified for Infection Control Practices (p.4). Registered/corporate office: 'Jupiter Hospital, Eastern Express Highway, Thane (W) 400 061' on p.104 vs '400601' on p.50.",
              4, hospital_status="operating", operating_beds=377, total_beds=377, accreditation_notes="NABH; NABH Digital Health Gold Standard; ISO 15189:2012 (lab)")
    pune = H("Jupiter Hospital, Pune - Baner (Jupiter Life Line Hospitals Limited)", "Baner, Pune, Maharashtra (full street address not printed in the annual report)", "Pune", "Maharashtra", "", "", "",
             ["NABH accreditation (p.23: 'Accreditation for Pune Hospital, Maharashtra by the National Accreditation Board for Hospital & Healthcare Providers')",
              "NABH Gold Accreditation / NABH Digital Health - Gold Standard (p.4, p.10, p.17)",
              "22-bed economy ward / additional 11-bed unit added at Baner (p.6; 22 additional beds in Pune operational from 1st July 2024, p.3)",
              "Zero Liquid Discharge system (p.33)", "Wind turbine / renewable energy (p.23)"],
             "Operating hospital. Operating beds 375, total bed capacity 386 (p.6 table); 11 additional beds expected. Avg occupancy 54.9% (p.4). 'Indo-Swiss Building Energy Efficiency Project (BEEP) implemented at Pune Hospital' (p.4). Pincode 411045 appears only on the separate NABH certificate H-2020-0723, not in the annual report.",
             4, hospital_status="operating", operating_beds=375, total_beds=386, accreditation_notes="NABH; NABH Digital Health Gold Standard")
    indore = H("Vishesh Jupiter Hospital, Indore (Jupiter Life Line Hospitals Limited)", "Vishesh Jupiter Hospital, Scheme No. 94, Sector No. 1, Ring Road, Near Teen Imli Square, Indore - 452020",
               "Indore", "Madhya Pradesh", "452020", "", "",
               ["NABH Gold Accreditation received for Jupiter Hospital, Indore (p.4; NABH Digital Health Gold Standard, p.10, p.17)",
                "Certificate of Accreditation for Breastfeeding Friendly Hospital (p.4)",
                "78-bed expansion completed in January 2025 (p.3, p.6)", "New 11-bed ICU constructed/commissioned (p.3, p.6)"],
               "Operating hospital (Madhya Pradesh - outside Maharashtra). Operating beds 309; total bed capacity 431; 11* + 111 expected beds (p.6 table). Avg occupancy 72.1% (p.4). Address from Secretarial Audit Report (p.53-54), which names 'Vishesh Jupiter Hospital' (subsidiary Jupiter Hospital Projects Pvt Ltd).",
               4, hospital_status="operating", operating_beds=309, total_beds=431)
    dom = H("Jupiter Life Line Hospitals - Dombivli (upcoming)", "Dombivli, Thane (Maharashtra) - located between Thane and Kalyan (p.6)", "Dombivli", "Maharashtra", "", "", "", [],
            "UPCOMING / UNDER CONSTRUCTION - not operating. Designed for 500 beds (p.3, p.6); phase I 200-220 beds expected FY 2026-27; construction began April 2023 (p.3). Do not treat as an operating facility.", 6,
            hospital_status="under_construction", planned_beds=500)
    bib = H("Jupiter Life Line Hospitals - Bibwewadi, Pune (upcoming)", "Bibwewadi, Pune, Maharashtra", "Pune", "Maharashtra", "", "", "", [],
            "UPCOMING / UNDER CONSTRUCTION - not operating. 500-bed tertiary care hospital; phase 1 (200-220 beds) expected to commission by early FY 2027-28; construction began March 2025 (p.6).", 6,
            hospital_status="under_construction", planned_beds=500)
    mira = H("Jupiter Life Line Hospitals - Mira-Bhayandar (upcoming)", "Mira-Bhayandar / Mira Road, Mumbai Metropolitan Region (Thane district), Maharashtra", "Mira-Bhayandar", "Maharashtra", "", "", "", [],
             "PLANNED - land acquired; 300-bed multi-speciality hospital (sixth hospital) expected operational by 2028; investment Rs 400 Crore (p.6, p.10, p.17). Not operating.", 6,
             hospital_status="planned", planned_beds=300)
    notes = ["Source: Jupiter Life Line Hospitals Limited (JLHL) Annual Report 2024-25 (105 pages). Only explicit hospital locations, accreditations and named facilities are recorded; page numbers refer to PDF page index (not the printed folio).",
             "JLHL operates 3 hospitals as of 31 March 2025: Thane (377 operating beds), Pune-Baner (375), Indore (309); total operational beds 1,061; total bed capacity 1,194 stated on p.3/p.17 (2,494 incl. upcoming in p.6 table); 30+ key specialties; 1,275 doctors; occupancy 65.3%.",
             "Company-level (not hospital-specific) technologies listed on p.5: Multi-Slice PET/CT, Stereotactic LINAC, 3 Tesla MRI, Catheterisation Labs, Brachytherapy, Non-Invasive Cardiac Labs, Anti-Gravity Treadmills & Gait Analysing Treadmills, Robotic Gait Trainers, 128 Slice CT Scanners, Sleep Labs, Robotic Neuro Rehabilitation, Endoscopic Ultrasound and Endo-Bronchial Ultrasound, Cognition Training and Rehabilitation, da Vinci Robotic surgery and robotic knee replacement. These are not assigned to a specific hospital in the report, so they are not copied into per-hospital facilities_explicit.",
             "Company-level departments listed on p.5: Cardiology, Oncology, Orthopaedics, Dermatology, Gastroenterology, Infectious Diseases, Nephrology, Nutrition and Dietetics, Neurology and Neurosciences, Paediatrics, Organ Transplant, Haematology, Rheumatology, Urology, Endocrinology and Diabetes, Ophthalmology.",
             "Accreditations (company level): all hospitals NABH SAFE-I certified for Infection Control Practices; NABH Digital Health - Gold Standard accreditation for Thane, Pune and Indore; NABL accreditation (p.4 'NABL Accreditation Granted to Thane and Indore Hospitals'); Indo-Swiss BEEP at Pune hospital. No JCI mentioned.",
             "Registered Office: 1004, 10th floor, 360 Degree Business Park, Maharana Pratap Chowk, LBS Marg, Mulund (W), Mumbai - 400 080. Corporate Office: Jupiter Hospital, Eastern Express Highway, Thane (W) 400 061, Tel +91 22 6297 6630 (p.104). CIN L85100MH2002PLC137908.",
             "Indore hospital is in Madhya Pradesh (state recorded accordingly); Dombivli, Bibwewadi and Mira-Bhayandar are upcoming/planned and flagged via hospital_status.",
             "The annual report does not state per-hospital phone/email/pincode for Pune; the Baner pincode 411045 and full address are on NABH certificate H-2020-0723 (separate extract)."]
    d = doc(f, "Jupiter Life Line Hospitals Limited", "2025-07-11 (AGM date; annual report FY 2024-25 for year ended 31 March 2025)", "annual_report",
            {"from": "2024-04-01", "until": "2025-03-31", "notes": "Financial year 2024-25; AGM 11 July 2025."},
            "Not applicable (hospital operator annual report)", [thane, pune, indore, dom, bib, mira], notes, [])
    register(f, d, ["Only explicit report statements; per-hospital facilities limited", "Includes upcoming hospitals flagged", "Indore is Madhya Pradesh"], save(f, d))


if __name__ == "__main__":
    which = sys.argv[1:] or ["all"]
    jobs = {"hdfc_pune": hdfc_pune, "cghs": cghs_om, "emp": emp_order, "mh": mh_circle, "pmc": pmc, "itgi": itgi,
            "icici": icici, "hdfcx": hdfc_excl, "nabh": nabh_docs, "annual": annual}
    for k, fn in jobs.items():
        if "all" in which or k in which:
            fn()
    if "all" in which or "sst" in which:
        sst_doc("13_01_2026_Updated_list_of_SST_tie_up_HCOs_dated_13_01_2026_1768373546.pdf", "13_01_2026",
                None, "2026-01-13",
                ["Heading: 'Updated list of SST tie up HCOs dated 13.01.2026'. Covers regions across Maharashtra (Ahilyanagar/Ahmednagar, Chhatrapati Sambhajinagar/Aurangabad, Bhandara, Wardha, etc.)."],
                ["Names split heuristically (raw cell kept)", "Specialty and SST investigations separated"], None)
        sst_doc("List_of_SST_Hospitals_under_SRO_Pune_as_on_31_08_2025_1752061649.pdf", "List_of_SST",
                None, "2025-07-01",
                ["Heading: 'SST tie-up hospitals under SRO Pune as on 01.07.2025' (file name says 31_08_2025). Regions: Kolhapur, Pune, Solapur etc.",
                 "Several 'Valid upto' dates (e.g. 31.08.2025) are earlier than the file-name date; stored as printed - treat those as lapsed unless renewed in the newer 13.01.2026 list."],
                ["Heading date 01.07.2025 vs filename 31_08_2025", "Some validity dates already lapsed"], None)
    if "all" in which:
        json.dump({"generated_by": "data/pdf_extract/enrichment/_scripts/build.py",
                   "documents": results,
                   "skipped_duplicates": ["30102026153521_Empanelment-Order-29.6.26_compressed_1.pdf (identical md5)",
                                          "CGHS_O.M._dated_15.04.2015_-_Consolidated_list_of_Empanelled_Hospitals_under_CGHS_Pune_1.pdf (identical md5)"],
                   "general_caveats": ["Facilities are copied only where explicit text exists; most insurer network lists carry no facility info.",
                                       "Exclusion list rows are excluded=true and must not be used as acceptance.",
                                       "Raw pdfplumber dumps in _raw/ can be deleted; they are intermediate files."]},
                  open(BASE + "_index.json", "w"), ensure_ascii=False, indent=1)
