#!/usr/bin/env bash
# Single Trayam VPS deploy script (first install + later updates).
# Run on the Hostinger VPS as root from anywhere:
#   bash /var/www/trayamcare/deploy/deploy.sh
#
# Optional: if /tmp/trayam-deploy.tar exists, extract it into APP_DIR first
# (used when uploading a fresh code tarball from a local machine).
set -euo pipefail

APP_DIR=/var/www/trayamcare
TAR=/tmp/trayam-deploy.tar
APP_PORT=8010

echo "== Trayam deploy =="
mkdir -p "$APP_DIR"

# --- Optional code upload via tarball ---
if [ -f "$TAR" ]; then
  echo "== Extract $TAR (preserve .env) =="
  TMP_ENV=
  if [ -f "$APP_DIR/trayam-backend/.env" ]; then
    TMP_ENV=$(mktemp)
    cp "$APP_DIR/trayam-backend/.env" "$TMP_ENV"
  fi

  tar -xf "$TAR" -C "$APP_DIR"
  rm -f "$TAR"

  if [ -n "${TMP_ENV:-}" ]; then
    cp "$TMP_ENV" "$APP_DIR/trayam-backend/.env"
    chmod 600 "$APP_DIR/trayam-backend/.env"
    rm -f "$TMP_ENV"
    echo "Restored existing .env"
  fi
fi

# Normalize CRLF if files were uploaded from Windows
if [ -d "$APP_DIR/deploy" ]; then
  find "$APP_DIR/deploy" -type f \( -name '*.sh' -o -name '*.conf' -o -name '*.service' \) -exec sed -i 's/\r$//' {} +
  chmod +x "$APP_DIR/deploy/"*.sh 2>/dev/null || true
fi

# --- Backend .env ---
cd "$APP_DIR/trayam-backend"
if [ ! -f .env ]; then
  cat > .env <<EOF
SUPABASE_URL=
SUPABASE_ANON_KEY=
SUPABASE_SERVICE_ROLE_KEY=
SUPABASE_KEY_MODE=service_role
FRONTEND_ORIGIN=https://trayamcare.in
HOST=127.0.0.1
PORT=${APP_PORT}
API_GMAPS=
EOF
  chmod 600 .env
  echo "Created placeholder .env — fill Supabase keys, then re-run or restart trayam"
else
  echo "Keeping existing .env"
fi

echo "== Backend deps =="
if [ ! -f .venv/bin/activate ]; then
  python3 -m venv .venv
fi
# shellcheck disable=SC1091
source .venv/bin/activate
python -m pip install --upgrade "pip<25" >/dev/null
pip install -r requirements.txt
deactivate

echo "== Frontend build =="
cd "$APP_DIR/trayam-frontend"
npm ci
VITE_API_URL= npm run build

echo "== systemd =="
cp "$APP_DIR/deploy/trayam.service" /etc/systemd/system/trayam.service
sed -i 's/\r$//' /etc/systemd/system/trayam.service
systemctl daemon-reload
systemctl enable trayam >/dev/null
systemctl restart trayam
sleep 2
systemctl is-active trayam

echo "== nginx =="
# First install: copy HTTP bootstrap config.
# Later: leave Certbot-managed file alone so SSL blocks are not wiped.
if [ ! -f /etc/nginx/sites-available/trayamcare ] || ! grep -q 'managed by Certbot' /etc/nginx/sites-available/trayamcare 2>/dev/null; then
  if [ ! -f /etc/nginx/sites-available/trayamcare ]; then
    cp "$APP_DIR/deploy/nginx-trayamcare.conf" /etc/nginx/sites-available/trayamcare
    sed -i 's/\r$//' /etc/nginx/sites-available/trayamcare
    ln -sfn /etc/nginx/sites-available/trayamcare /etc/nginx/sites-enabled/trayamcare
    echo "Installed nginx site (first time). After DNS points here, run:"
    echo "  certbot --nginx -d trayamcare.in -d www.trayamcare.in"
  else
    echo "nginx site present without Certbot marker — left unchanged to avoid breaking custom edits"
  fi
else
  echo "nginx site already Certbot-managed — left unchanged"
fi
nginx -t
systemctl reload nginx

echo "== smoke =="
curl -sS "http://127.0.0.1:${APP_PORT}/api/health" || true
echo
curl -sS -o /dev/null -w "nginx:%{http_code}\n" -H 'Host: trayamcare.in' http://127.0.0.1/ || true
echo "DEPLOY_DONE"
