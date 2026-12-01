# Trayam Frontend

Mobile-first React frontend for the Trayam personal project, based on the Figma prototype screens.

## Run locally

```bash
cd trayam-frontend
npm install
npm run dev
```

Then open the local URL shown in the terminal (usually `http://localhost:5173`).

Tip: use Chrome DevTools device mode at about **360 × 640**.

## What’s included

- Splash, Home, Emergency type, Location, Enter location
- Hospital results, filters, hospital detail, no-insurance alert
- Health Card intro, 4-step setup, card view, QR share
- First Aid list + detail pages for all 6 topics
- Helplines, More, Settings

## Sample data

Temporary demo data lives in `src/data/sampleData.js`.

Hospital and location information is **sample data for demonstration only**, not live verified information.

## Future database connection

Do **not** create a new database.

When the existing database URL is provided:

1. Inspect the real tables/fields
2. Update only `src/api/dataService.js`
3. Keep screens/components the same

### Information needed later

- Database URL / project URL
- Whether it is Supabase or another service
- Which tables hold hospitals, facilities, insurance, health cards
- Safe public keys only (never put secret service-role keys in the frontend)
