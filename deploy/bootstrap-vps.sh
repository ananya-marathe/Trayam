#!/usr/bin/env bash
set -euo pipefail

APP_DIR=/var/www/trayamcare

echo "== Backend venv + deps =="
cd "$APP_DIR/trayam-backend"
if [ ! -f .env ]; then
  cat > .env <<'EOF'
SUPABASE_URL=
SUPABASE_ANON_KEY=
SUPABASE_SERVICE_ROLE_KEY=
SUPABASE_KEY_MODE=service_role
FRONTEND_ORIGIN=https://trayamcare.in
HOST=127.0.0.1
PORT=8010
API_GMAPS=
EOF
  chmod 600 .env
  echo "Created placeholder .env — add Supabase keys next"
else
  echo "Keeping existing .env"
fi

if [ ! -f .venv/bin/activate ]; then
  python3 -m venv .venv
fi
# shellcheck disable=SC1091
source .venv/bin/activate
python -m pip install --upgrade "pip<25"
pip install -r requirements.txt
deactivate

echo "== Frontend build =="
cd "$APP_DIR/trayam-frontend"
npm ci
VITE_API_URL= npm run build

echo "== systemd =="
cp "$APP_DIR/deploy/trayam.service" /etc/systemd/system/trayam.service
systemctl daemon-reload
systemctl enable trayam
systemctl restart trayam
sleep 3
systemctl --no-pager --full status trayam || true

echo "== nginx =="
cp "$APP_DIR/deploy/nginx-trayamcare.conf" /etc/nginx/sites-available/trayamcare
ln -sfn /etc/nginx/sites-available/trayamcare /etc/nginx/sites-enabled/trayamcare
nginx -t
systemctl reload nginx

echo "== smoke =="
curl -sS "http://127.0.0.1:8010/api/health" || true
echo
curl -sS -o /dev/null -w "nginx_host_header:%{http_code}\n" -H "Host: trayamcare.in" "http://127.0.0.1/"
echo "BOOTSTRAP_DONE"
