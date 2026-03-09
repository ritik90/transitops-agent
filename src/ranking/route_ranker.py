from typing import Any


def score_direct_route(route: dict[str, Any], profile: dict[str, Any]) -> int:
    score = 100

    prefer_mode = profile.get("prefer_mode")
    prefer_direct = profile.get("prefer_direct", False)

    if prefer_direct:
        score += 20

    if prefer_mode and route.get("mode") == prefer_mode:
        score += 15

    return score


def score_transfer_option(option: dict[str, Any], profile: dict[str, Any]) -> int:
    score = 60

    prefer_mode = profile.get("prefer_mode")
    avoid_transfers = profile.get("avoid_transfers", False)
    prefer_direct = profile.get("prefer_direct", False)

    if avoid_transfers:
        score -= 20

    if prefer_direct:
        score -= 15

    first_route = option.get("first_route", {})
    second_route = option.get("second_route", {})

    mode_matches = 0
    if prefer_mode and first_route.get("mode") == prefer_mode:
        mode_matches += 1
    if prefer_mode and second_route.get("mode") == prefer_mode:
        mode_matches += 1

    score += mode_matches * 10

    return score


def rank_trip_result(planner_data: dict[str, Any], profile: dict[str, Any]) -> dict[str, Any]:
    status = planner_data.get("status")

    if status == "success_direct":
        routes = planner_data.get("routes", [])
        ranked_routes = sorted(
            routes,
            key=lambda route: score_direct_route(route, profile),
            reverse=True,
        )

        updated = dict(planner_data)
        updated["routes"] = ranked_routes
        return updated

    if status == "success_transfer":
        options = planner_data.get("transfer_options", [])
        ranked_options = sorted(
            options,
            key=lambda option: score_transfer_option(option, profile),
            reverse=True,
        )

        updated = dict(planner_data)
        updated["transfer_options"] = ranked_options
        return updated

    return planner_data