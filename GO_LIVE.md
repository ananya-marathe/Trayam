# Trayam — Go Live Guide (Domain → DNS → VPS → HTTPS → Publish)

This document is the full path from **buying a domain** to **publishing the app on a server**.  
Day-to-day local run + redeploy details also live in [`DEPLOYMENT.md`](./DEPLOYMENT.md).

**Current live setup**

| Item | Value |
|------|--------|
| Domain | `trayamcare.in` |
| Domain registrar (DNS) | GoDaddy |
| Server | Hostinger VPS `srv515677` |
| VPS IP | `93.127.194.42` |
| App path on server | `/var/www/trayamcare` |
| Backend port | `8010` |
| Live URL | https://trayamcare.in/ |

---

## Big picture (what each piece does)

1. **Domain** — the name people type (`trayamcare.in`)
2. **DNS** — phone book that maps the name → server IP
3. **VPS** — the computer that runs your app 24/7
4. **SSH** — secure remote login so you can install and manage the server
5. **Nginx** — receives browser traffic on ports 80/443 and serves the React build + proxies `/api`
6. **systemd (`trayam`)** — keeps the FastAPI backend running
7. **HTTPS / SSL** — free certificate from Let’s Encrypt via Certbot
8. **Secrets (`.env`)** — Supabase / Maps / Anthropic keys (never commit to git)

```text
Browser
  → DNS (GoDaddy): trayamcare.in → 93.127.194.42
  → Nginx (443/HTTPS)
       → static files: /var/www/trayamcare/trayam-frontend/dist
       → /api/*     → FastAPI on 127.0.0.1:8010
            → Supabase + Google Maps + Anthropic
```

---

## Step 0 — What you need before starting

- [ ] Hostinger (or similar) **VPS** with Ubuntu and root SSH access
- [ ] A **domain** (bought at GoDaddy, Namecheap, Hostinger Domains, etc.)
- [ ] This project code (GitHub and/or local folder `d:\Trayam`)
- [ ] Supabase project URL + keys
- [ ] Optional: Google Maps API key, Anthropic API key
- [ ] On your PC: PowerShell, OpenSSH client (`ssh`, `scp`)

---

## Step 1 — Buy / own the domain

1. Buy the domain at a registrar (example: GoDaddy).
2. Note **where DNS is managed**.  
   For Trayam, the domain is at **GoDaddy** even though the **server** is at Hostinger.
3. Hostinger **Domains** page can be empty — that is normal if the domain was bought elsewhere.

**Important:** Server hosting and domain registration can be at different companies. That is fine.

---

## Step 2 — Create / open the VPS

1. Hostinger → **VPS** → your server (example: `srv515677`).
2. Copy the **IPv4** address (example: `93.127.194.42`).
3. Confirm status is **Running**.
4. Reset / save the **root password** from Hostinger if needed.

You will use this IP in DNS and in SSH.

---

## Step 3 — Connect with SSH (from Windows PowerShell)

### First login (password)

```powershell
ssh root@93.127.194.42
```

Type `yes` if asked about host authenticity, then enter the root password.

You should see a prompt like:

```text
root@srv515677:~#
```

### Optional: use an SSH key (no password each time)

On your PC (once):

```powershell
# If you already have a key, skip keygen
ssh-keygen -t ed25519 -f $env:USERPROFILE\.ssh\trayam_hostinger_deploy -N '""'

# Show public key, then add it on the server
Get-Content $env:USERPROFILE\.ssh\trayam_hostinger_deploy.pub
```

On the VPS (while logged in with password):

```bash
mkdir -p ~/.ssh
chmod 700 ~/.ssh
nano ~/.ssh/authorized_keys
# paste the .pub line, save, then:
chmod 600 ~/.ssh/authorized_keys
```

Later from PC:

```powershell
ssh -i $env:USERPROFILE\.ssh\trayam_hostinger_deploy root@93.127.194.42
```

(Trayam currently deploys with an existing deploy key on this machine.)

### Useful SSH one-liners from PC

```powershell
# Run one remote command
ssh root@93.127.194.42 "uname -a"

# Upload a file
scp .\somefile.txt root@93.127.194.42:/tmp/somefile.txt

# Download a file
scp root@93.127.194.42:/var/www/trayamcare/DEPLOYMENT.md .\DEPLOYMENT-from-server.md
```

---

## Step 4 — Point DNS to the VPS (publish the name)

Do this at the **domain registrar DNS panel** (GoDaddy for Trayam).

### Records to set

| Type | Name / Host | Value / Points to | Meaning |
|------|-------------|-------------------|---------|
| **A** | `@` | `93.127.194.42` | `trayamcare.in` → VPS |
| **CNAME** | `www` | `trayamcare.in` | `www` follows apex |

Or use **A** for `www` → same IP instead of CNAME.

### GoDaddy clicks

1. GoDaddy → **My Products** → Domains → `trayamcare.in`
2. **DNS** / **Manage DNS**
3. Edit **A** for `@` → paste IP in **Value** (not Name)
4. Keep/set **www** as CNAME → `trayamcare.in` (domain in Value is correct for CNAME)
5. Delete old A records that still point at website-builder IPs

### Check DNS from your PC

```powershell
Resolve-DnsName trayamcare.in
Resolve-DnsName www.trayamcare.in
```

You want apex to show **`93.127.194.42`**.

Propagation can take a few minutes to a few hours.

### Common confusion

- **Name** = which hostname (`@` or `www`)
- **Value** = where it goes (IP for A, domain for CNAME)

---

## Step 5 — Prepare the server (packages)

SSH in, then:

```bash
export DEBIAN_FRONTEND=noninteractive
apt-get update -y
apt-get install -y nginx git curl python3 python3-venv python3-pip
# Node 20 if missing:
command -v node >/dev/null || (curl -fsSL https://deb.nodesource.com/setup_20.x | bash - && apt-get install -y nodejs)
nginx -v
node -v
python3 --version
```

**Port note for this VPS:** something else already uses `8000`, so Trayam API uses **`8010`**.

Check free port:

```bash
ss -tlnp | grep -E ':80 |:443 |:8000|:8010' || true
```

---

## Step 6 — Put the project on the server

### Option A — Upload from your PC (what we use)

On PC, from `d:\Trayam`:

```powershell
# Create archive (exclude heavy / local junk)
tar -cf trayam-deploy.tar `
  --exclude=trayam-backend/data `
  --exclude=trayam-backend/.venv `
  --exclude=trayam-frontend/node_modules `
  --exclude=trayam-frontend/dist `
  --exclude=.git `
  --exclude=_figma_refs `
  --exclude=trayati-python `
  trayam-backend trayam-frontend deploy DEPLOYMENT.md GO_LIVE.md

scp -i $env:USERPROFILE\.ssh\skinbb_hostinger_deploy trayam-deploy.tar root@93.127.194.42:/tmp/trayam-deploy.tar
```

On VPS:

```bash
mkdir -p /var/www/trayamcare
# If .env already exists it will be preserved by deploy.sh
bash /var/www/trayamcare/deploy/deploy.sh
# If deploy.sh is not on server yet (first ever upload), extract first:
# tar -xf /tmp/trayam-deploy.tar -C /var/www/trayamcare
# bash /var/www/trayamcare/deploy/deploy.sh
```

### Option B — Git clone on the server

```bash
mkdir -p /var/www
git clone https://github.com/ananya-marathe/Trayam.git /var/www/trayamcare
cd /var/www/trayamcare
bash deploy/deploy.sh
```

### What `deploy/deploy.sh` does

1. Extracts `/tmp/trayam-deploy.tar` if present  
2. Keeps existing `.env` (or creates blank template)  
3. Creates Python venv + installs requirements  
4. Builds frontend (`npm ci` + `npm run build`)  
5. Installs/restarts systemd service `trayam`  
6. Installs nginx site **only if missing**; never overwrites Certbot SSL edits  
7. Prints health smoke checks  

Single command after code is in place:

```bash
bash /var/www/trayamcare/deploy/deploy.sh
```

---

## Step 7 — Put secrets on the server

Edit production env (never commit this file):

```bash
nano /var/www/trayamcare/trayam-backend/.env
```

Example shape:

```env
SUPABASE_URL=https://YOUR_PROJECT.supabase.co
SUPABASE_ANON_KEY=...
SUPABASE_SERVICE_ROLE_KEY=...
SUPABASE_KEY_MODE=service_role
FRONTEND_ORIGIN=https://trayamcare.in
HOST=127.0.0.1
PORT=8010
API_GMAPS=
ANTHROPIC_API_KEY=
ANTHROPIC_MODEL=claude-haiku-5-5
```

Then:

```bash
chmod 600 /var/www/trayamcare/trayam-backend/.env
systemctl restart trayam
curl -s http://127.0.0.1:8010/api/health
```

Healthy response includes `"configured":true`.

---

## Step 8 — Nginx + first HTTP check

Nginx config template: `deploy/nginx-trayamcare.conf`

- Serves React from `trayam-frontend/dist`
- Proxies `/api/` to `127.0.0.1:8010`
- `server_name trayamcare.in www.trayamcare.in`

On VPS:

```bash
nginx -t
systemctl reload nginx
curl -s -o /dev/null -w "%{http_code}\n" -H "Host: trayamcare.in" http://127.0.0.1/
curl -s -H "Host: trayamcare.in" http://127.0.0.1/api/health
```

Expect HTML `200` and JSON health.

---

## Step 9 — Turn on HTTPS (SSL)

Only after DNS already points to this VPS.

```bash
apt-get install -y certbot python3-certbot-nginx
certbot --nginx -d trayamcare.in -d www.trayamcare.in --non-interactive --agree-tos --register-unsafely-without-email --redirect
```

Verify from your PC:

```powershell
curl.exe -I https://trayamcare.in/
curl.exe -I https://www.trayamcare.in/
curl.exe https://trayamcare.in/api/health
```

Certbot renews automatically. Check timer:

```bash
systemctl list-timers | grep certbot || true
certbot renew --dry-run
```

**Do not** blindly overwrite `/etc/nginx/sites-available/trayamcare` after Certbot — `deploy.sh` leaves Certbot-managed files alone.

---

## Step 10 — Confirm “published”

### From PC

```powershell
Resolve-DnsName trayamcare.in
curl.exe -I https://trayamcare.in/
curl.exe https://trayamcare.in/api/health
```

### On VPS

```bash
systemctl status trayam --no-pager
curl -s http://127.0.0.1:8010/api/health
nginx -t
ls /var/www/trayamcare/trayam-frontend/dist
journalctl -u trayam -n 50 --no-pager
```

Optional:

```bash
bash /var/www/trayamcare/deploy/smoke-test.sh
```

Open the site in a browser: https://trayamcare.in/  
If you still see an old page, hard refresh: `Ctrl+F5`.

---

## Day-to-day: ship updates

### Easiest

Ask Cursor: **“deploy Trayam”**

### Manual on VPS (code already updated)

```bash
bash /var/www/trayamcare/deploy/deploy.sh
```

### Manual quick restart only (no code/build change)

```bash
systemctl restart trayam
```

### Update secrets only

```bash
nano /var/www/trayamcare/trayam-backend/.env
systemctl restart trayam
curl -s http://127.0.0.1:8010/api/health
```

---

## Local development (short)

Full detail: [`DEPLOYMENT.md`](./DEPLOYMENT.md)

```powershell
# Terminal 1 — API
cd d:\Trayam\trayam-backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
# fill .env — PORT=8000, FRONTEND_ORIGIN=http://127.0.0.1:5173
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

# Terminal 2 — UI
cd d:\Trayam\trayam-frontend
npm install
copy .env.example .env
# VITE_API_URL=http://127.0.0.1:8000
npm run dev
```

Local uses port **8000**. Production uses **8010**.

---

## File map on the server

```text
/var/www/trayamcare/
  deploy/
    deploy.sh                 # one script: install + update
    nginx-trayamcare.conf     # HTTP template (before/without wiping Certbot)
    trayam.service            # systemd unit
    smoke-test.sh             # quick checks
  trayam-backend/
    .env                      # SECRETS — chmod 600, never git
    .venv/
    app/
  trayam-frontend/
    dist/                     # built static site Nginx serves
  DEPLOYMENT.md
  GO_LIVE.md
```

systemd unit path: `/etc/systemd/system/trayam.service`  
nginx site: `/etc/nginx/sites-available/trayamcare` → `sites-enabled/trayamcare`

---

## Troubleshooting

| Problem | What to check |
|---------|----------------|
| Domain still shows old Hostinger builder page | DNS A `@` not yet `93.127.194.42` (check GoDaddy) |
| `Connection refused` on SSH | VPS stopped, wrong IP, or firewall |
| Site HTTP works, HTTPS fails | Run Certbot after DNS is correct |
| UI loads but API fails | `systemctl status trayam`, check `.env`, `curl :8010/api/health` |
| `Address already in use` on 8000 | Use 8010 (this VPS already has another app on 8000) |
| Nginx 400 / wrong site | Request Host header / `server_name` mismatch; check `nginx -T \| grep trayamcare` |
| Deploy wiped SSL | Don’t overwrite Certbot nginx file; use `deploy.sh` |
| Secrets in git | Rotate keys; keep only in `.env` |

```bash
# Backend logs
journalctl -u trayam -f --no-pager

# What is listening
ss -tlnp | head -50

# Which site answers for the domain
nginx -T 2>/dev/null | grep -n "server_name trayamcare" -A8
```

---

## Security checklist

- [ ] Root SSH preferably via key, not only password  
- [ ] `.env` is `chmod 600` and **not** in git  
- [ ] Service role / Maps / Anthropic keys only on server  
- [ ] HTTPS enabled with Certbot redirect  
- [ ] Don’t paste production secrets into public chats if avoidable; rotate if exposed  

---

## Checklist — first publish (summary)

1. Buy domain  
2. Buy/open VPS → note IP  
3. SSH: `ssh root@YOUR_IP`  
4. Install nginx / node / python  
5. Upload or clone project to `/var/www/trayamcare`  
6. Fill `/var/www/trayamcare/trayam-backend/.env`  
7. Run `bash /var/www/trayamcare/deploy/deploy.sh`  
8. Point DNS A `@` → VPS IP (and www)  
9. Wait for DNS: `Resolve-DnsName yourdomain`  
10. `certbot --nginx -d yourdomain -d www.yourdomain`  
11. Verify `https://yourdomain/` and `/api/health`  

---

## Related docs

- [`DEPLOYMENT.md`](./DEPLOYMENT.md) — local setup + redeploy reference  
- [`deploy/deploy.sh`](./deploy/deploy.sh) — the server deploy script  
- [`deploy/nginx-trayamcare.conf`](./deploy/nginx-trayamcare.conf) — nginx template  
- [`deploy/trayam.service`](./deploy/trayam.service) — systemd unit  
