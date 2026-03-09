import json
import re
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DISRUPTIONS_FILE = PROJECT_ROOT / "data" / "raw" / "mock_transit" / "disruptions.json"
STOPS_FILE = PROJECT_ROOT / "data" / "raw" / "mock_transit" / "stops.json"
ROUTES_FILE = PROJECT_ROOT / "data" / "raw" / "mock_transit" / "routes.json"

STOPWORDS = {
    "any",
    "the",
    "is",
    "are",
    "there",
    "today",
    "now",
    "right",
    "current",
    "currently",
    "on",
    "in",
    "at",
    "for",
    "of",
    "a",
    "an",
    "do",
    "does",
    "show",
    "me",
    "check",
    "what",
}

GENERIC_ALERT_WORDS = {
    "delay",
    "delays",
    "disruption",
    "disruptions",
    "issue",
    "issues",
    "late",
    "status",
    "problem",
    "problems",
}

MODE_KEYWORDS = {
    "bus",
    "luas",
    "tram",
    "train",
    "dart",
    "rail",
}


def load_json(path: Path) -> dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def normalize_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text

def normalize_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


TEMPORAL_SUFFIXES = [
    "tomorrow morning",
    "tomorrow evening",
    "tomorrow",
    "today",
    "this morning",
    "this evening",
    "morning",
    "evening",
]


def strip_temporal_suffix(text: str) -> str:
    cleaned = text.strip()
    for suffix in TEMPORAL_SUFFIXES:
        if cleaned.endswith(suffix):
            cleaned = cleaned[: -len(suffix)].strip()
    return cleaned


# --------------------
# Disruption functions
# --------------------

def load_disruptions_data() -> dict[str, Any]:
    return load_json(DISRUPTIONS_FILE)


def get_active_disruptions() -> dict[str, Any]:
    raw = load_disruptions_data()
    alerts = raw.get("alerts", [])
    active_alerts = [alert for alert in alerts if alert.get("active") is True]

    return {
        "generated_at": raw.get("generated_at"),
        "source": raw.get("source", "unknown"),
        "alerts": active_alerts,
        "total_active": len(active_alerts),
    }


def extract_query_tokens(query: str) -> list[str]:
    normalized = normalize_text(query)
    tokens = normalized.split()
    return [token for token in tokens if token not in STOPWORDS and len(token) > 1]


def build_searchable_text(alert: dict[str, Any]) -> str:
    return normalize_text(
        " ".join(
            [
                str(alert.get("mode", "")),
                str(alert.get("route", "")),
                str(alert.get("operator", "")),
                str(alert.get("title", "")),
                str(alert.get("message", "")),
                str(alert.get("severity", "")),
            ]
        )
    )


def split_query_tokens(tokens: list[str]) -> tuple[list[str], list[str], list[str]]:
    specific_tokens = [token for token in tokens if token in MODE_KEYWORDS]
    generic_tokens = [token for token in tokens if token in GENERIC_ALERT_WORDS]
    other_tokens = [
        token for token in tokens if token not in MODE_KEYWORDS and token not in GENERIC_ALERT_WORDS
    ]
    return specific_tokens, generic_tokens, other_tokens


def alert_matches_tokens(alert: dict[str, Any], tokens: list[str]) -> bool:
    searchable_text = build_searchable_text(alert)

    if not tokens:
        return True

    specific_tokens, generic_tokens, other_tokens = split_query_tokens(tokens)

    if specific_tokens:
        return any(token in searchable_text for token in specific_tokens)

    if other_tokens:
        return any(token in searchable_text for token in other_tokens)

    if generic_tokens and not specific_tokens and not other_tokens:
        return True

    return False


def search_disruptions(query: str) -> dict[str, Any]:
    raw = get_active_disruptions()
    alerts = raw.get("alerts", [])
    tokens = extract_query_tokens(query)
    matched = [alert for alert in alerts if alert_matches_tokens(alert, tokens)]

    return {
        "generated_at": raw.get("generated_at"),
        "source": raw.get("source"),
        "alerts": matched,
        "total_matched": len(matched),
        "query": query,
        "query_tokens": tokens,
    }


# --------------------
# Trip planning functions
# --------------------

def load_stops_data() -> dict[str, Any]:
    return load_json(STOPS_FILE)


def load_routes_data() -> dict[str, Any]:
    return load_json(ROUTES_FILE)


def get_all_stops() -> list[dict[str, Any]]:
    return load_stops_data().get("stops", [])


def get_all_routes() -> list[dict[str, Any]]:
    return load_routes_data().get("routes", [])


def stop_matches_text(stop: dict[str, Any], text: str) -> bool:
    normalized_text = normalize_text(text)
    names = [stop.get("name", "")] + stop.get("aliases", [])
    normalized_names = [normalize_text(name) for name in names]
    return any(name in normalized_text for name in normalized_names)


def find_matching_stops(text: str) -> list[dict[str, Any]]:
    stops = get_all_stops()
    return [stop for stop in stops if stop_matches_text(stop, text)]


def extract_origin_destination(query: str) -> tuple[str | None, str | None]:
    normalized = normalize_text(query)

    patterns = [
        r"from (.+?) to (.+)",
        r"between (.+?) and (.+)",
    ]

    for pattern in patterns:
        match = re.search(pattern, normalized)
        if match:
            origin = match.group(1).strip()
            destination = match.group(2).strip()

            origin = strip_temporal_suffix(origin)
            destination = strip_temporal_suffix(destination)

            return origin, destination

    return None, None


def find_direct_routes(origin_stop_id: str, destination_stop_id: str) -> list[dict[str, Any]]:
    routes = get_all_routes()
    matched_routes = []

    for route in routes:
        stop_ids = route.get("stops", [])
        if origin_stop_id in stop_ids and destination_stop_id in stop_ids:
            matched_routes.append(route)

    return matched_routes


def get_stop_by_id(stop_id: str) -> dict[str, Any] | None:
    for stop in get_all_stops():
        if stop.get("id") == stop_id:
            return stop
    return None


def find_one_transfer_options(origin_stop_id: str, destination_stop_id: str) -> list[dict[str, Any]]:
    routes = get_all_routes()
    options = []

    origin_routes = [route for route in routes if origin_stop_id in route.get("stops", [])]
    destination_routes = [route for route in routes if destination_stop_id in route.get("stops", [])]

    for first_route in origin_routes:
        first_stops = set(first_route.get("stops", []))

        for second_route in destination_routes:
            if first_route["id"] == second_route["id"]:
                continue

            second_stops = set(second_route.get("stops", []))
            common_stop_ids = list(first_stops.intersection(second_stops))

            for interchange_stop_id in common_stop_ids:
                if interchange_stop_id in {origin_stop_id, destination_stop_id}:
                    continue

                interchange_stop = get_stop_by_id(interchange_stop_id)
                if not interchange_stop:
                    continue

                options.append(
                    {
                        "type": "one_transfer",
                        "first_route": first_route,
                        "second_route": second_route,
                        "interchange_stop": interchange_stop,
                    }
                )

    return options


def deduplicate_transfer_options(options: list[dict[str, Any]]) -> list[dict[str, Any]]:
    seen = set()
    unique = []

    for option in options:
        key = (
            option["first_route"]["id"],
            option["second_route"]["id"],
            option["interchange_stop"]["id"],
        )
        if key not in seen:
            seen.add(key)
            unique.append(option)

    return unique


def plan_simple_trip(query: str) -> dict[str, Any]:
    origin_text, destination_text = extract_origin_destination(query)

    if not origin_text or not destination_text:
        return {
            "status": "needs_clarification",
            "message": "I could not clearly detect both origin and destination.",
            "origin_text": origin_text,
            "destination_text": destination_text,
            "origin_matches": [],
            "destination_matches": [],
            "routes": [],
            "transfer_options": [],
        }

    origin_matches = find_matching_stops(origin_text)
    destination_matches = find_matching_stops(destination_text)

    if not origin_matches or not destination_matches:
        return {
            "status": "stop_not_found",
            "message": "I could not match one or both locations to known stops.",
            "origin_text": origin_text,
            "destination_text": destination_text,
            "origin_matches": origin_matches,
            "destination_matches": destination_matches,
            "routes": [],
            "transfer_options": [],
        }

    origin_stop = origin_matches[0]
    destination_stop = destination_matches[0]

    direct_routes = find_direct_routes(origin_stop["id"], destination_stop["id"])
    if direct_routes:
        return {
            "status": "success_direct",
            "message": "I found direct route options.",
            "origin_text": origin_text,
            "destination_text": destination_text,
            "origin_matches": origin_matches,
            "destination_matches": destination_matches,
            "routes": direct_routes,
            "transfer_options": [],
        }

    transfer_options = deduplicate_transfer_options(
        find_one_transfer_options(origin_stop["id"], destination_stop["id"])
    )

    if transfer_options:
        return {
            "status": "success_transfer",
            "message": "I found one-transfer route options.",
            "origin_text": origin_text,
            "destination_text": destination_text,
            "origin_matches": origin_matches,
            "destination_matches": destination_matches,
            "routes": [],
            "transfer_options": transfer_options,
        }

    return {
        "status": "no_route",
        "message": "I found both stops but no route between them in the current network.",
        "origin_text": origin_text,
        "destination_text": destination_text,
        "origin_matches": origin_matches,
        "destination_matches": destination_matches,
        "routes": [],
        "transfer_options": [],
    }