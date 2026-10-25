#!/usr/bin/env bash
# De pe laptop:
#   ./deploy/publish.sh            # copiază + rebuild container
#   ./deploy/publish.sh --setup    # și blocul Caddy, o singură dată
#
# Pe VPS porturile 80/443 sunt deja ale Caddy din Docker (COC).
# Nu instalăm nginx și nu folosim certbot — Caddy face HTTPS singur.
set -euo pipefail

HOST="${DEPLOY_HOST:-root@46.225.226.107}"
DEST="/opt/roistorie"
SETUP=0

if [[ "${1:-}" == "--setup" ]]; then
  SETUP=1
elif [[ -n "${1:-}" ]]; then
  echo "Argument necunoscut: $1"
  echo "Folosire: ./deploy/publish.sh [--setup]"
  exit 1
fi

if [[ "$DEST" != "/opt/roistorie" ]]; then
  echo "Destinație refuzată: $DEST"
  exit 1
fi

cd "$(dirname "$0")/.."

echo "Verific $HOST …"
ssh "$HOST" "mkdir -p '$DEST' && test \"\$(readlink -f '$DEST')\" = '$DEST'"

if ! ssh "$HOST" "command -v rsync >/dev/null"; then
  echo "Pe VPS lipsește rsync. Instalează-l cu: apt install rsync"
  exit 1
fi

echo "Copiez proiectul în ${HOST}:${DEST}/"
rsync -az --delete \
  --exclude '.venv/' \
  --exclude '__pycache__/' \
  --exclude '.git/' \
  --exclude '.claude/' \
  --exclude '.DS_Store' \
  --exclude '*.pyc' \
  --exclude '.env' \
  ./ "${HOST}:${DEST}/"

echo "Build + start container pe rețeaua proxy…"
ssh "$HOST" "cd '$DEST' && docker compose build && docker compose up -d"

if [[ "$SETUP" -eq 1 ]]; then
  echo "Configurez site-ul Caddy roistorie (celelalte site-uri rămân)."
  ssh "$HOST" "mkdir -p /tmp/roistorie-setup"
  scp deploy/setup-vps.sh deploy/caddy-roistorie.block "$HOST:/tmp/roistorie-setup/"
  ssh "$HOST" "bash /tmp/roistorie-setup/setup-vps.sh"
fi

echo "Gata. Deschide https://roistorie.duckdns.org"
echo "Nu rula certbot pe Mac — Caddy pe VPS emite certificatul automat."
if [[ "$SETUP" -eq 0 ]]; then
  if ! ssh "$HOST" "grep -Fq roistorie.duckdns.org /opt/COC_statistic/Caddyfile"; then
    echo "Site-ul Caddy nu există încă. Rulează o dată: ./deploy/publish.sh --setup"
  fi
fi
