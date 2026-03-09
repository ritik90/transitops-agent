from typing import Any


def extract_preferences_from_query(query: str) -> dict[str, Any]:
    q = query.lower()
    updates: dict[str, Any] = {}

    # mode preferences
    if "prefer bus" in q or "prefer buses" in q:
        updates["prefer_mode"] = "bus"

    if "prefer tram" in q or "prefer trams" in q or "prefer luas" in q:
        updates["prefer_mode"] = "tram"

    # clearing mode
    if "no bus preference" in q or "no tram preference" in q:
        updates["prefer_mode"] = None

    # transfer preferences
    if "avoid transfers" in q or "no transfers" in q:
        updates["avoid_transfers"] = True

    if "transfers are ok" in q or "transfers are okay" in q or "transfers ok" in q:
        updates["avoid_transfers"] = False

    # direct route preference
    if "prefer direct" in q or "direct routes" in q:
        updates["prefer_direct"] = True

    if "direct routes not necessary" in q or "direct not necessary" in q:
        updates["prefer_direct"] = False

    return updates


def is_preference_update_query(query: str) -> bool:
    q = query.lower()

    patterns = [
        "prefer bus",
        "prefer buses",
        "prefer tram",
        "prefer trams",
        "prefer luas",
        "avoid transfers",
        "no transfers",
        "prefer direct",
        "direct routes",
        "clear my preferences",
        "reset preferences",
        "transfers are ok",
        "transfers are okay",
        "no bus preference",
        "no tram preference",
        "direct routes not necessary",
    ]

    return any(pattern in q for pattern in patterns)


def is_preference_reset_query(query: str) -> bool:
    q = query.lower()

    patterns = [
        "clear my preferences",
        "reset preferences",
        "forget my preferences",
    ]

    return any(pattern in q for pattern in patterns)