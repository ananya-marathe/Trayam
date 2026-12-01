# Trayam Backend

FastAPI backend for Trayam. It reuses core logic from `trayati-python/` and connects to your **existing** Supabase project.

## Setup

```bash
cd trayam-backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# edit .env with YOUR Supabase URL / keys and API_GMAPS
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

API docs: http://127.0.0.1:8000/docs

## Google Maps (optional but recommended)

Set `API_GMAPS` in `trayam-backend/.env` (backend only).

Enable these APIs on that key in Google Cloud:
- **Places API (New)** — autocomplete, nearby pharmacies/blood banks/landmarks, hospital phone/open-now
- **Routes API** — driving / two-wheeler travel time
- **Maps Embed API** + **Maps Static API** — map preview + top-3 compare map
- **Address Validation API** — health-card home address check
- **Geocoding API** (optional) — readable GPS labels

Hospital ranking still uses your Supabase data for facilities + insurance. Google improves location, travel time, phones, and helper places.

## Important endpoints

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/api/health` | Backend + config status |
| GET | `/api/db/inspect` | Discover existing Supabase tables |
| GET | `/api/bootstrap` | Reference data for the app |
| GET/POST | `/api/rank` | Rank hospitals near a location |
| GET | `/api/places/autocomplete` | Google Places location search |
| GET | `/api/places/details` | Resolve a place to lat/lng |
| GET | `/api/geo/reverse` | Readable GPS address |
| GET | `/api/places/nearby` | Pharmacies / blood banks / landmarks |
| POST | `/api/address/validate` | Validate health-card home address |
| GET | `/api/maps/embed` | Map preview embed URL |
| GET/PUT | `/api/health-card` | Read / save health card |
| GET | `/api/first-aid` | First-aid topics |
| GET | `/api/helplines` | Helplines |

## Security

- Put credentials only in `.env` (never in the React app)
- Prefer RLS on health-card tables
- Service-role key and `API_GMAPS` stay on the server only

## Reused from trayati-python

- `haversine_km`, `eta_min`, `rank_hospitals`, `health_payload`
- Same emergency→facility matching idea (`req[0]` / required facility)
