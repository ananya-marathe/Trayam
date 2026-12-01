# Trayati (त्रायति) — Pure-Python Edition

The complete Trayati emergency-healthcare prototype in **one Python file**,
using **only the Python standard library**. No `pip install`, no `npm`,
no internet connection needed to run it.

Trayati finds the **right** hospital — not just the nearest one — for a
specific emergency, and carries an offline, scannable **QR health card**.
Fully bilingual: English / हिन्दी.

```
trayati-python/
├── trayati.py       the whole app (server + UI + logic + QR encoder)
└── data/            ALL content, as editable JSON:
    ├── hospitals.json        16 hospitals (Pune · Mumbai · Delhi)
    ├── cities.json           cities + area centres (lat/lng)
    ├── emergency_types.json  8 types; req[0] = the critical facility
    ├── facilities.json       bilingual facility vocabulary
    ├── insurers.json · helplines.json · gov_resources.json
    ├── first_aid.json        6 guides with cited sources
    ├── blood_groups.json
    └── health_card.json      the stored (editable) health card
```

## Run it

Any computer with Python 3.8 or newer:

```bash
python trayati.py
```

That's it. It starts a local server and opens **http://localhost:8000**
in your browser (use `--port 8123` for another port, `--no-browser` to
skip auto-opening). Stop with `Ctrl+C`.

## How it works (for the write-up)

| Piece | Where | What it does |
|---|---|---|
| Matching algorithm | `rank_hospitals()` | Splits a city's hospitals into `matched` (have the critical facility this emergency needs, sorted by distance) and `others` (lack it) |
| Distance | `haversine_km()` | Great-circle distance between the chosen area centre and each hospital |
| ETA | `eta_min()` | ~24 km/h urban driving estimate (min 3 min) |
| QR code | `qr_matrix()` / `qr_svg()` | A QR encoder written in Python in this file — byte mode, error-correction level M, versions 1–40, Reed–Solomon over GF(256), automatic mask selection. Round-trip verified with an independent decoder. |
| Health card | `data/health_card.json` | Saved by the edit form (`POST /card/save`); never leaves the device |
| UI | `screen_*()` functions | Server-rendered HTML — every tap is a link or a form, so the app works even with JavaScript disabled |

The app also exposes a small **JSON API** (like the FastAPI version):

- `GET /api/bootstrap` — all reference data in one call
- `GET /api/rank?city_id=pune&area_id=baner&emergency_id=heart` — the ranking
- `GET /api/health-card` — the stored card
- `GET /api/health-card/qr-payload` — the exact text inside the QR

## Making changes (data-only — no code edits)

Add a hospital, a city, an emergency type or a first-aid guide by editing
the matching file in `data/`. Reload the page — the app picks it up
immediately. The matching rule is unchanged: `emergency_types.json →
req[0]` is the critical facility a hospital must have to appear in the
main results list.

## Design criteria this demonstrates

- **Data-driven design** — content is data, behaviour is code; new cities
  are a JSON edit, never a rewrite.
- **Works offline (E1)** — everything, including the QR code, is computed
  locally by Python; no network calls at all.
- **Accessibility** — bilingual UI, large tap targets, works without
  JavaScript.

## Notes

- Demo data — verify hospital details before any real use.
- Prototype for an IB MYP Personal Project. For guidance only —
  in an emergency, always call **108**.
