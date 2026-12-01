/**
 * Latin → Devanagari helpers for hospital / place names.
 * ALL-CAPS abbreviations (ICU, MRI, CT, ESI, …) stay English.
 */

const KEEP_EN = new Set(
  [
    "ICU",
    "PICU",
    "NICU",
    "CT",
    "MRI",
    "ECG",
    "EKG",
    "ENT",
    "ER",
    "OR",
    "OPD",
    "IPD",
    "ESI",
    "CGHS",
    "ECHS",
    "PPN",
    "GIC",
    "SBI",
    "HDFC",
    "ICICI",
    "IFFCO",
    "NABH",
    "NABL",
    "AIIMS",
    "SMS",
    "GPS",
    "ETA",
    "ABHA",
    "PMJAY",
    "MJPJAY",
    "PVT",
    "LTD",
    "LLP",
    "DR",
    "MD",
    "MS",
    "PHD",
    "EN",
    "AND",
    "OF",
    "THE",
  ].map((s) => s.toUpperCase())
);

const WORD_HI = {
  hospital: "अस्पताल",
  hospitals: "अस्पताल",
  clinic: "क्लिनिक",
  clinics: "क्लिनिक",
  centre: "केंद्र",
  center: "केंद्र",
  medical: "मेडिकल",
  multispeciality: "मल्टीस्पेशलिटी",
  "multi-speciality": "मल्टीस्पेशलिटी",
  "multi speciality": "मल्टीस्पेशलिटी",
  speciality: "स्पेशलिटी",
  specialty: "स्पेशलिटी",
  superspeciality: "सुपरस्पेशलिटी",
  "super speciality": "सुपरस्पेशलिटी",
  "super-speciality": "सुपरस्पेशलिटी",
  nursing: "नर्सिंग",
  home: "होम",
  maternity: "मैटरनिटी",
  research: "रिसर्च",
  foundation: "फाउंडेशन",
  trust: "ट्रस्ट",
  institute: "इंस्टीट्यूट",
  institution: "संस्थान",
  college: "कॉलेज",
  university: "विश्वविद्यालय",
  general: "जनरल",
  government: "सरकारी",
  govt: "सरकारी",
  private: "प्राइवेट",
  road: "रोड",
  rd: "रोड",
  near: "के पास",
  opposite: "सामने",
  nagar: "नगर",
  colony: "कॉलोनी",
  society: "सोसाइटी",
  east: "ईस्ट",
  west: "वेस्ट",
  north: "नॉर्थ",
  south: "साउथ",
  pune: "पुणे",
  mumbai: "मुंबई",
  thane: "ठाणे",
  nashik: "नाशिक",
  nagpur: "नागपुर",
  maharashtra: "महाराष्ट्र",
  india: "भारत",
  cardiac: "कार्डियक",
  heart: "हार्ट",
  trauma: "ट्रॉमा",
  accident: "एक्सीडेंट",
  emergency: "इमरजेंसी",
  blood: "ब्लड",
  bank: "बैंक",
  eye: "आई",
  dental: "डेंटल",
  orthopaedic: "ऑर्थोपेडिक",
  orthopedic: "ऑर्थोपेडिक",
  neuro: "न्यूरो",
  cancer: "कैंसर",
  children: "चिल्ड्रन",
  child: "चाइल्ड",
  women: "वुमेन",
  mother: "मदर",
  care: "केयर",
  health: "हेल्थ",
  city: "सिटी",
  life: "लाइफ",
  plus: "प्लस",
  apollo: "अपोलो",
  trayam: "त्रयम्",
  manipal: "मणिपाल",
  rubi: "रूबी",
  ruby: "रूबी",
  sahyadri: "सह्याद्री",
  jehangir: "जहांगीर",
  deenanath: "दीनानाथ",
  mangeshkar: "मंगेशकर",
  baner: "बाणेर",
  kharadi: "खरादी",
  hadapsar: "हडपसर",
  wakad: "वाकड",
  hinjewadi: "हिंजवडी",
  kothrud: "कोथरूड",
  aundh: "औंध",
  pimpri: "पिंपरी",
  chinchwad: "चिंचवड",
  formerly: "पूर्व नाम",
  known: "ज्ञात",
  as: "के रूप में",
  columbia: "कोलंबिया",
  asia: "एशिया",
};

const VOWELS = {
  a: "ा",
  aa: "ा",
  i: "ि",
  ee: "ी",
  ii: "ी",
  u: "ु",
  oo: "ू",
  uu: "ू",
  e: "े",
  ai: "ै",
  o: "ो",
  au: "ौ",
  ri: "ृ",
};

const INDEP = {
  a: "अ",
  aa: "आ",
  i: "इ",
  ee: "ई",
  ii: "ई",
  u: "उ",
  oo: "ऊ",
  uu: "ऊ",
  e: "ए",
  ai: "ऐ",
  o: "ओ",
  au: "औ",
};

const CONS = {
  kh: "ख",
  gh: "घ",
  ch: "च",
  chh: "छ",
  jh: "झ",
  th: "थ",
  dh: "ध",
  ph: "फ",
  bh: "भ",
  sh: "श",
  ss: "ष",
  ng: "ङ",
  ny: "ञ",
  k: "क",
  g: "ग",
  c: "क",
  j: "ज",
  t: "ट",
  d: "ड",
  n: "न",
  p: "प",
  b: "ब",
  m: "म",
  y: "य",
  r: "र",
  l: "ल",
  v: "व",
  w: "व",
  s: "स",
  h: "ह",
  f: "फ",
  z: "ज़",
  q: "क़",
  x: "क्स",
};

function takeLongest(map, s, i) {
  let best = null;
  for (const key of Object.keys(map)) {
    if (s.startsWith(key, i) && (!best || key.length > best.length)) best = key;
  }
  return best;
}

function transliterateWord(word) {
  if (!word) return word;
  const upper = word.replace(/[^A-Za-z]/g, "").toUpperCase();
  if (upper && KEEP_EN.has(upper) && /^[A-Za-z.]+$/.test(word.replace(/\./g, ""))) {
    return word;
  }
  if (/^[A-Z0-9]{2,}(?:\/[A-Z0-9]+)*$/.test(word)) return word;
  if (/\d/.test(word) && word === word.toUpperCase()) return word;

  const lower = word.toLowerCase();
  if (WORD_HI[lower]) return WORD_HI[lower];

  let s = lower.normalize("NFKD").replace(/[\u0300-\u036f]/g, "");
  s = s.replace(/[^a-z']/g, "");
  if (!s) return word;

  let out = "";
  let i = 0;
  let pending = null;

  const flush = (vowelKey) => {
    if (!pending) {
      out += INDEP[vowelKey] || "";
      return;
    }
    out += pending + (vowelKey === "a" ? "" : VOWELS[vowelKey] || "");
    pending = null;
  };

  while (i < s.length) {
    const v = takeLongest(VOWELS, s, i) || takeLongest(INDEP, s, i);
    if (v && (s[i] === "a" || s[i] === "e" || s[i] === "i" || s[i] === "o" || s[i] === "u")) {
      // prefer consonant digraphs first when both match length — handled below
    }
    const c = takeLongest(CONS, s, i);
    if (c && (!v || c.length >= (v?.length || 0) || pending === null)) {
      if (pending) out += `${pending}्`;
      pending = CONS[c];
      i += c.length;
      continue;
    }
    if (v) {
      flush(v);
      i += v.length;
      continue;
    }
    i += 1;
  }
  if (pending) out += pending;

  return out || word;
}

export function localizeProperName(text, lang = "hi") {
  if (lang !== "hi" || !text) return text;
  // Already mostly Devanagari
  if (/[\u0900-\u097F]/.test(text) && !/[A-Za-z]{3,}/.test(text)) return text;

  return String(text)
    .split(/(\s+|[,/()\-–—]+)/)
    .map((part) => {
      if (!part || /^\s+$/.test(part) || /^[,/()\-–—]+$/.test(part)) return part;
      if (/^\d+[A-Za-z]?$/.test(part)) return part;
      return transliterateWord(part);
    })
    .join("");
}

export function localizeEmergencyTitle(title, lang = "hi") {
  if (lang !== "hi" || !title) return title;
  const t = String(title).toLowerCase();
  if (t.includes("heart") || t.includes("chest")) return "हृदयघात / सीने में दर्द";
  if (t.includes("stroke")) return "स्ट्रोक";
  if (t.includes("accident") || t.includes("trauma")) return "दुर्घटना / ट्रॉमा";
  if (t.includes("burn")) return "जलन";
  if (t.includes("pregnan") || t.includes("deliver") || t.includes("labour") || t.includes("labor"))
    return "गर्भावस्था / प्रसव";
  if (t.includes("breath") || t.includes("respir")) return "साँस लेने में तकलीफ";
  if (t.includes("not sure") || t.includes("unsure")) return "मुझे निश्चित नहीं है";
  if (t.includes("other") || t.includes("general")) return "अन्य आपातकाल";
  return localizeProperName(title, lang);
}

export function localizeFacilityName(name, lang = "hi") {
  if (lang !== "hi" || !name) return name;
  const map = {
    "24/7 Emergency Department": "24/7 इमरजेंसी विभाग",
    "Cardiac Care": "कार्डियक केयर",
    "Cath Lab": "कैथ लैब",
    "Respiratory Support": "श्वसन सहायता",
    ICU: "ICU",
    "CT Scan": "CT स्कैन",
    MRI: "MRI",
    "Neurology and Stroke Care": "न्यूरोलॉजी और स्ट्रोक केयर",
    "Trauma Centre": "ट्रॉमा केंद्र",
    "Emergency Surgery": "इमरजेंसी सर्जरी",
    Orthopaedics: "ऑर्थोपेडिक्स",
    Neurosurgery: "न्यूरोसर्जरी",
    "Blood Bank": "ब्लड बैंक",
    "Burns Unit": "बर्न्स यूनिट",
    "Poisoning and Toxicology Care": "विषाक्तता देखभाल",
    "Anti-Snake Venom": "एंटी-स्नेक वेनम",
    "24/7 Obstetrics": "24/7 प्रसूति",
    "Emergency Delivery": "इमरजेंसी डिलीवरी",
    NICU: "NICU",
    "General Emergency Medicine": "जनरल इमरजेंसी मेडिसिन",
    "Laboratory and Diagnostic Services": "प्रयोगशाला और डायग्नोस्टिक सेवाएँ",
    Dialysis: "डायलिसिस",
    PICU: "PICU",
  };
  return map[name] || localizeProperName(name, lang);
}
