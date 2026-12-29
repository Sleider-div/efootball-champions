#!/usr/bin/env bash
# Exporta los datos y publica la web
set -euo pipefail
API=http://localhost:8000/tournaments/1
OUT=frontend/public/data

curl -fsS "$API/standings" -o "$OUT/standings.json"
for r in $(seq 1 7); do
  curl -fsS "$API/matchdays/$r" -o "$OUT/matchday-$r.json"
done

./scripts/honor.sh
if [ -n "$(git status --porcelain -- "$OUT" ":(exclude)$OUT/updated.txt")" ] || [ ! -f "$OUT/updated.txt" ]; then
  date -Iseconds > "$OUT/updated.txt"
fi
git add "$OUT"
git diff --cached --quiet || git commit -m "data: update results"
git push
