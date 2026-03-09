import ast
import numpy as np

from src.storage.db import get_connection
from src.memory.embeddings import embed_text


def cosine_similarity(a, b):
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))


def is_useful_memory_message(message: str) -> bool:
    m = message.lower().strip()

    # Keep route-like or informative queries
    if "from" in m and "to" in m:
        return True

    if any(word in m for word in ["delay", "delays", "disruption", "late", "status"]):
        return True

    if any(word in m for word in ["prefer", "avoid transfers", "direct route"]):
        return True

    return False


def recall_similar_messages(session_id: str, query: str, top_k=5):
    query_vec = embed_text(query)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT message, embedding FROM conversation_vectors WHERE session_id=?",
        (session_id,),
    )

    rows = cursor.fetchall()
    conn.close()

    scored = []

    for message, emb in rows:
        if not is_useful_memory_message(message):
            continue

        emb_vec = np.array(ast.literal_eval(emb))
        sim = cosine_similarity(query_vec, emb_vec)
        scored.append((message, sim))

    scored.sort(key=lambda x: x[1], reverse=True)

    return [msg for msg, _ in scored[:top_k]]