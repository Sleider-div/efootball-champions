def pair(players: list[int], played: set[frozenset]) -> list[tuple[int, int]] | None:
    """Empareja por orden de clasificación sin repetir rivales (backtracking)."""
    if not players:
        return []
    first, *rest = players
    for rival in rest:
        if frozenset((first, rival)) in played:
            continue
        result = pair([p for p in rest if p != rival], played)
        if result is not None:
            return [(first, rival), *result]
    return None
