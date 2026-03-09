def build_preference_note(profile: dict) -> str:
    notes = []

    prefer_mode = profile.get("prefer_mode")
    avoid_transfers = profile.get("avoid_transfers", False)
    prefer_direct = profile.get("prefer_direct", False)

    if prefer_mode == "bus":
        notes.append("your saved preference for bus")
    elif prefer_mode == "tram":
        notes.append("your saved preference for tram")

    if avoid_transfers:
        notes.append("your preference to avoid transfers")

    if prefer_direct:
        notes.append("your preference for direct routes")

    if not notes:
        return ""

    return "I ranked these options using " + ", ".join(notes) + "."


def format_trip_result_grounded(planner_data: dict, profile: dict | None = None) -> str:
    profile = profile or {}

    status = planner_data.get("status")
    origin = planner_data.get("origin_text")
    destination = planner_data.get("destination_text")
    preference_note = build_preference_note(profile)

    if status == "needs_clarification":
        return (
            "I could not clearly detect both the origin and destination. "
            "Please phrase your request like 'from Ranelagh to Trinity'."
        )

    if status == "stop_not_found":
        return (
            "I could not match one or both places to known stops in the current network."
        )

    if status == "success_direct":
        routes = planner_data.get("routes", [])
        if not routes:
            return "I found no direct routes."

        lines = []
        for route in routes:
            lines.append(f"{route['operator']} {route['name']} ({route['mode']})")

        header = (
            f"I found {len(routes)} direct route option(s) from {origin} to {destination}:"
        )
        body = "\n- " + "\n- ".join(lines)

        if preference_note:
            return header + "\n" + preference_note + body

        return header + body

    if status == "success_transfer":
        options = planner_data.get("transfer_options", [])
        if not options:
            return "I found no one-transfer options."

        lines = []
        for idx, option in enumerate(options, start=1):
            first_route = option["first_route"]
            second_route = option["second_route"]
            interchange = option["interchange_stop"]

            lines.append(
                f"Option {idx}: Take {first_route['operator']} {first_route['name']} "
                f"({first_route['mode']}) to {interchange['name']}, then transfer to "
                f"{second_route['operator']} {second_route['name']} ({second_route['mode']})."
            )

        header = (
            f"I found {len(options)} one-transfer option(s) from {origin} to {destination}:"
        )
        body = "\n- " + "\n- ".join(lines)

        if preference_note:
            return header + "\n" + preference_note + body

        return header + body

    if status == "no_route":
        return (
            f"I found the origin and destination, but no direct or one-transfer route "
            f"between {origin} and {destination} in the current mock network."
        )

    return "The trip planner returned an unknown result."