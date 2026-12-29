#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

echo "================================"
echo "       JSYL - RESULTADOS"
echo "================================"
echo

read -rp "¿Qué jornada quieres actualizar? (1 o 2): " JORNADA

if [[ ! "$JORNADA" =~ ^[12]$ ]]; then
    echo "Solo puedes seleccionar jornada 1 o 2."
    exit 1
fi

echo
echo "Cargando partidos de la jornada $JORNADA..."

mapfile -t PARTIDOS < <(
    docker compose exec -T db psql \
        -U champions_admin -d efootball_champions \
        -At -F $'\t' -c "
        SELECT m.id, h.nickname, a.nickname,
               COALESCE(m.home_goals::text, '-'),
               COALESCE(m.away_goals::text, '-'),
               m.status
        FROM matches m
        JOIN matchdays d ON d.id = m.matchday_id
        JOIN players h ON h.id = m.home_player_id
        JOIN players a ON a.id = m.away_player_id
        WHERE d.tournament_id = 1
          AND d.round_number = $JORNADA
        ORDER BY m.id;
        "
)

if [[ ${#PARTIDOS[@]} -eq 0 ]]; then
    echo "No hay partidos registrados para esta jornada."
    exit 1
fi

echo
echo "JORNADA $JORNADA"
echo "--------------------------------"

for i in "${!PARTIDOS[@]}"; do
    IFS=$'\t' read -r id local visitante gl gv estado <<< "${PARTIDOS[$i]}"

    if [[ "$estado" == "confirmed" ]]; then
        estado_txt="JUGADO"
    else
        estado_txt="PENDIENTE"
    fi

    printf "%2d) %-20s vs %-20s [%s]\n" \
        "$((i+1))" "$local" "$visitante" "$estado_txt"
done

echo "--------------------------------"
echo

read -rp "Selecciona el número del partido: " OPCION

if [[ ! "$OPCION" =~ ^[0-9]+$ ]] ||
   (( OPCION < 1 || OPCION > ${#PARTIDOS[@]} )); then
    echo "Selección inválida."
    exit 1
fi

IFS=$'\t' read -r ID LOCAL VISITANTE GL GV ESTADO \
    <<< "${PARTIDOS[$((OPCION-1))]}"

echo
echo "Partido seleccionado:"
echo "$LOCAL vs $VISITANTE"

if [[ "$ESTADO" == "confirmed" ]]; then
    echo "Marcador actual: $GL - $GV"
    echo "Este partido ya tiene resultado. Puedes corregirlo."
fi

echo
read -rp "Goles de $LOCAL: " GOLES_LOCAL
read -rp "Goles de $VISITANTE: " GOLES_VISITANTE

if [[ ! "$GOLES_LOCAL" =~ ^[0-9]{1,2}$ ]] ||
   [[ ! "$GOLES_VISITANTE" =~ ^[0-9]{1,2}$ ]] ||
   (( GOLES_LOCAL > 99 || GOLES_VISITANTE > 99 )); then
    echo "Marcador inválido. Usa números entre 0 y 99."
    exit 1
fi

echo
echo "================================"
echo "$LOCAL $GOLES_LOCAL - $GOLES_VISITANTE $VISITANTE"
echo "================================"

read -rp "¿Confirmar resultado? (s/n): " CONFIRMAR

if [[ "$CONFIRMAR" != "s" && "$CONFIRMAR" != "S" ]]; then
    echo "Operación cancelada."
    exit 0
fi

echo
echo "Guardando resultado..."

./scripts/result.sh "$ID" "$GOLES_LOCAL" "$GOLES_VISITANTE"

echo
read -rp "¿Actualizar y publicar la web en GitHub? (s/n): " PUBLICAR

if [[ "$PUBLICAR" == "s" || "$PUBLICAR" == "S" ]]; then
    ./scripts/publish.sh
else
    echo "Resultado guardado en la base de datos."
    echo "La web todavía no se ha actualizado."
fi

echo
echo "¡Proceso terminado!"
