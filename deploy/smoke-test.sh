#!/usr/bin/env bash
set -euo pipefail
echo "direct api:"
curl -sS http://127.0.0.1:8010/api/health
echo
echo "nginx headers:"
curl -sS -D- -o /dev/null -H 'Host: trayamcare.in' http://127.0.0.1/ | head -n 20
echo "nginx body:"
curl -sS -H 'Host: trayamcare.in' http://127.0.0.1/ | head -c 300
echo
echo "nginx api:"
curl -sS -H 'Host: trayamcare.in' http://127.0.0.1/api/health
echo
echo "server blocks:"
nginx -T 2>/dev/null | grep -n 'server_name trayamcare' -A3 || true
