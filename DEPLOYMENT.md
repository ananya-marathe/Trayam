# Trayam — Local Setup & Deployment

Live site: **https://trayamcare.in/**

Stack:

- Frontend: React (Vite) → `trayam-frontend/`
- Backend: FastAPI → `trayam-backend/`
- Database: existing Supabase project
- Hosting: Hostinger VPS `93.127.194.42`
- Domain DNS: GoDaddy (A record → VPS IP)
- Process manager: systemd (`trayam.service`)
- Reverse proxy: Nginx (UI + `/api` on same domain)

---

## 1. Run locally

### Prerequisites

- Node.js 20+
- Python 3.10+
- Supabase project URL + keys

### Backend

```powershell
cd d:\Trayam\trayam-backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

Edit `trayam-backend/.env` (never commit this file):

```env
SUPABASE_URL=...
SUPABASE_ANON_KEY=...
SUPABASE_SERVICE_ROLE_KEY=...
SUPABASE_KEY_MODE=service_role
FRONTEND_ORIGIN=http://127.0.0.1:5173
HOST=127.0.0.1
PORT=8000
API_GMAPS=
ANTHROPIC_API_KEY=
ANTHROPIC_MODEL=claude-haiku-5-5
```

Start API:

```powershell
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

- Health: http://127.0.0.1:8000/api/health
- Docs: http://127.0.0.1:8000/docs

### Frontend

In a second terminal:

```powershell
cd d:\Trayam\trayam-frontend
npm install
copy .env.example .env
```

Keep local API URL in `trayam-frontend/.env`:

```env
VITE_API_URL=http://127.0.0.1:8000
```

Start UI:

```powershell
npm run dev
```

Open the URL Vite prints (usually http://127.0.0.1:5173).

Tip: Chrome DevTools device mode around **360 × 640**.

---

## 2. Production layout (already set up)

| Item | Value |
|------|--------|
| VPS IP | `93.127.194.42` |
| App directory | `/var/www/trayamcare` |
| Backend port | `8010` (8000 is used by another app on this VPS) |
| Frontend build | `/var/www/trayamcare/trayam-frontend/dist` |
| Backend env | `/var/www/trayamcare/trayam-backend/.env` |
| systemd unit | `trayam.service` |
| Nginx site | `/etc/nginx/sites-enabled/trayamcare` |
| Domain | `trayamcare.in` / `www.trayamcare.in` |
| SSL | Let's Encrypt (Certbot) |

Important:

- Secrets live only in server `.env` (and local `.env`).
- Do **not** put keys in `deploy/bootstrap-vps.sh` or commit them to git.
- Production frontend builds with empty `VITE_API_URL` so the browser calls same-origin `/api`.

---

## 3. DNS (GoDaddy)

Domain is at GoDaddy, not Hostinger Domains.

1. GoDaddy → Domains → `trayamcare.in` → DNS
2. **A** record `@` → `93.127.194.42`
3. **CNAME** `www` → `trayamcare.in` (or A `www` → `93.127.194.42`)

Check from PC:

```powershell
Resolve-DnsName trayamcare.in
```

Expected: `93.127.194.42`

---

## 4. Deploy updates (easiest)

### Option A — Ask Cursor

After code changes, ask:

> Deploy Trayam to Hostinger

The agent uploads/builds on the VPS, restarts `trayam`, and checks health.

### Option B — Manual deploy on VPS

SSH:

```powershell
ssh root@93.127.194.42
```

If code is already updated under `/var/www/trayamcare`:

```bash
# Frontend rebuild
cd /var/www/trayamcare/trayam-frontend
npm ci
VITE_API_URL= npm run build

# Backend deps (if requirements changed)
cd /var/www/trayamcare/trayam-backend
source .venv/bin/activate
pip install -r requirements.txt
deactivate

# Restart API
systemctl restart trayam
```

First-time / full bootstrap (only if app folder needs full reinstall):

```bash
bash /var/www/trayamcare/deploy/bootstrap-vps.sh
```

Note: bootstrap creates a **blank** `.env` only if missing. Existing production `.env` is kept.

### Option C — GitHub Actions

Workflow file: `.github/workflows/deploy-hostinger.yml`

Needs GitHub repo secrets (`VPS_HOST`, `VPS_USER`, `VPS_SSH_KEY`, `SUPABASE_*`, `DOMAIN=trayamcare.in`, etc.).  
Push to `main` (paths under `trayam-frontend/`, `trayam-backend/`, `deploy/`) or run workflow manually.

---

## 5. Verify production

### From your PC

```powershell
curl.exe -I https://trayamcare.in/
curl.exe -I https://www.trayamcare.in/
curl.exe https://trayamcare.in/api/health
```

Healthy API includes:

- `"status":"ok"`
- `"configured":true`
- `"google_maps_configured":true` (if `API_GMAPS` is set)

### On the VPS

```bash
systemctl status trayam --no-pager
curl -s http://127.0.0.1:8010/api/health
curl -s -o /dev/null -w "%{http_code}\n" -H "Host: trayamcare.in" http://127.0.0.1/
nginx -t
ls /var/www/trayamcare/trayam-frontend/dist
```

Optional smoke script:

```bash
bash /var/www/trayamcare/deploy/smoke-test.sh
```

---

## 6. Useful server commands

```bash
# Logs
journalctl -u trayam -f --no-pager

# Restart API only
systemctl restart trayam

# Reload nginx (after config change)
nginx -t && systemctl reload nginx

# Edit production secrets
nano /var/www/trayamcare/trayam-backend/.env
systemctl restart trayam
```

SSL was issued with Certbot for `trayamcare.in` + `www.trayamcare.in`. Renewal is scheduled automatically.

---

## 7. Security reminders

- Never commit `.env` files or real keys.
- Keep `SUPABASE_SERVICE_ROLE_KEY`, `API_GMAPS`, and `ANTHROPIC_API_KEY` on the server only.
- If keys were pasted in chat, rotate them when convenient.
- This VPS also hosts other sites — Trayam uses port **8010** so it does not clash with apps on **8000**.

---

## 8. Quick reference

| Task | Command / place |
|------|------------------|
| Local API | `uvicorn app.main:app --reload --host 127.0.0.1 --port 8000` |
| Local UI | `npm run dev` in `trayam-frontend` |
| Live site | https://trayamcare.in/ |
| Live health | https://trayamcare.in/api/health |
| Server app dir | `/var/www/trayamcare` |
| Server env | `/var/www/trayamcare/trayam-backend/.env` |
| Restart prod API | `systemctl restart trayam` |
