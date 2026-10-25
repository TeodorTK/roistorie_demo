#!/usr/bin/env bash
# O singură dată, pe VPS. Adaugă roistorie.duckdns.org în Caddy-ul Docker
# din /opt/COC_statistic — același model ca oraraia (reverse_proxy).
# Nu instalează nginx, nu deschide porturi noi, nu atinge containerele
# coc_statistic-web-1, orar-app sau site-urile statice.
set -euo pipefail

COC="/opt/COC_statistic"
CADDYFILE="${COC}/Caddyfile"
MARKER="roistorie.duckdns.org"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BLOCK_FILE="${SCRIPT_DIR}/caddy-roistorie.block"
STAMP="$(date +%Y%m%d-%H%M%S)"

if [[ ! -f "$BLOCK_FILE" ]]; then
  echo "Lipsește $BLOCK_FILE"
  exit 1
fi

if [[ ! -f "$CADDYFILE" ]]; then
  echo "Nu găsesc Caddyfile în $COC. Mă opresc, fără modificări."
  exit 1
fi

if ! command -v docker >/dev/null 2>&1; then
  echo "docker lipsește. Mă opresc."
  exit 1
fi

if ! docker network inspect proxy >/dev/null 2>&1; then
  echo "Rețeaua Docker 'proxy' lipsește. Mă opresc."
  exit 1
fi

caddy_changed=0

if grep -Fq "$MARKER" "$CADDYFILE"; then
  echo "Caddyfile are deja $MARKER — nu îl rescriu."
else
  cp -a "$CADDYFILE" "${CADDYFILE}.bak-roistorie-${STAMP}"
  {
    echo ""
    echo ""
    cat "$BLOCK_FILE"
  } >> "$CADDYFILE"
  caddy_changed=1
  echo "Am adăugat blocul $MARKER în Caddyfile (backup: ${CADDYFILE}.bak-roistorie-${STAMP})"
fi

if ! docker run --rm -v "${CADDYFILE}:/etc/caddy/Caddyfile:ro" caddy:2 caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile; then
  echo "Caddyfile invalid. Restaurez backup-ul și nu recreez containerul."
  if [[ "$caddy_changed" -eq 1 ]]; then
    mv "${CADDYFILE}.bak-roistorie-${STAMP}" "$CADDYFILE"
  fi
  exit 1
fi

if [[ "$caddy_changed" -eq 1 ]]; then
  echo "Recreez doar serviciul caddy (web + orar + celelalte rămân sus)…"
  (cd "$COC" && docker compose up -d caddy)
else
  echo "Nicio schimbare de config — reîncarc Caddy."
  docker exec coc_statistic-caddy-1 caddy reload --config /etc/caddy/Caddyfile --adapter caddyfile
fi

echo "Gata. Caddy reverse_proxy → roistorie-app:8000"
echo "COC (web), orar-app, portal și quertydemo nu au fost recreate."
