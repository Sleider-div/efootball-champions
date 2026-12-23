#!/usr/bin/env bash
# Carga resultados.txt (ID GOLES_LOCAL GOLES_VISITANTE) y publica
set -euo pipefail

while read -r id home away; do
  [ -n "$id" ] && ./scripts/result.sh "$id" "$home" "$away" < /dev/null
done < resultados.txt

./scripts/publish.sh
