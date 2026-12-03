#!/usr/bin/env bash
# Publica la ficha de un vídeo ya público y despliega el sitio en Cloudflare Pages.
#
# Uso: scripts/publicar-y-desplegar.sh <youtube_id> <slug>
#
# Pensado para los estrenos programados: espera hasta 10 minutos a que YouTube
# devuelva privacy=public, promueve la ficha (publicar-ficha), reconstruye y
# despliega. Falla con código 1 si la página no responde 200 al final.
set -euo pipefail

ID="${1:?falta el youtube_id}"
SLUG="${2:?falta el slug}"

REPO="/home/hermesiarco/Escritorio/Proyectos/4sotas"
PY="/home/hermesiarco/venvs/yt-manager/bin/python"
VERIFY="/home/hermesiarco/.hermes/profiles/orchestrator/scripts/yt_verify.py"
export PATH="/home/hermesiarco/.local/bin:/home/hermesiarco/venvs/yt-manager/bin:/usr/local/bin:/usr/bin:/bin"

cd "$REPO"
echo "== Estreno $ID · $(date '+%Y-%m-%d %H:%M %Z') =="

PRIV=""
for i in $(seq 1 10); do
  PRIV="$("$PY" "$VERIFY" "$ID" 2>/dev/null | awk '/^privacy:/{print $2; exit}')" || PRIV=""
  if [ "$PRIV" = "public" ]; then break; fi
  echo "privacidad=${PRIV:-desconocida}; esperando 60 s ($i/10)"
  sleep 60
done
if [ "$PRIV" != "public" ]; then
  echo "FALLO: el vídeo $ID sigue sin ser público (privacy=${PRIV:-desconocida})"
  exit 1
fi

node scripts/publicar-ficha.mjs --youtube-id "$ID" --commit

set -a
# shellcheck disable=SC1090
source /home/hermesiarco/.hermes/secrets/cloudflare.env
set +a
export CLOUDFLARE_API_TOKEN="${CLOUDFLARE_API_TOKEN:-${CF_API_TOKEN:-}}"

SITE_ORIGIN=https://4sotas.com npm run build >"/tmp/build-$ID.log" 2>&1
npx wrangler pages deploy dist --project-name=4sotas --branch=main --commit-dirty=true 2>&1 | tail -4

CODE="$(curl -s -A 'Mozilla/5.0' -o /dev/null -w '%{http_code}' "https://4sotas.com/oros/videos/$SLUG/?v=$(date +%s)")"
echo "https://4sotas.com/oros/videos/$SLUG/ -> $CODE"
if [ "$CODE" != "200" ]; then
  echo "FALLO: la ficha no responde 200 (código $CODE)"
  exit 1
fi
echo "OK: ficha pública y desplegada"
