from src.storage.db import get_connection


def default_profile():
    return {
        "prefer_mode": None,
        "avoid_transfers": False,
        "prefer_direct": False,
    }


def get_session_profile(session_id: str):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT prefer_mode, avoid_transfers, prefer_direct FROM user_profiles WHERE session_id=?",
        (session_id,),
    )

    row = cursor.fetchone()

    if not row:
        profile = default_profile()

        cursor.execute(
            """
            INSERT INTO user_profiles(session_id,prefer_mode,avoid_transfers,prefer_direct)
            VALUES(?,?,?,?)
            """,
            (
                session_id,
                profile["prefer_mode"],
                int(profile["avoid_transfers"]),
                int(profile["prefer_direct"]),
            ),
        )

        conn.commit()
        conn.close()
        return profile

    conn.close()

    return {
        "prefer_mode": row[0],
        "avoid_transfers": bool(row[1]),
        "prefer_direct": bool(row[2]),
    }


def update_session_profile(session_id: str, updates: dict):

    profile = get_session_profile(session_id)
    profile.update(updates)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        UPDATE user_profiles
        SET prefer_mode=?, avoid_transfers=?, prefer_direct=?
        WHERE session_id=?
        """,
        (
            profile["prefer_mode"],
            int(profile["avoid_transfers"]),
            int(profile["prefer_direct"]),
            session_id,
        ),
    )

    conn.commit()
    conn.close()

    return profile


def reset_session_profile(session_id: str):

    profile = default_profile()

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        UPDATE user_profiles
        SET prefer_mode=?, avoid_transfers=?, prefer_direct=?
        WHERE session_id=?
        """,
        (
            None,
            0,
            0,
            session_id,
        ),
    )

    conn.commit()
    conn.close()

    return profile