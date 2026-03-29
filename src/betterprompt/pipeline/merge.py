from __future__ import annotations

import json

# datapankki-mcp devworkflow/zt_rag/schemas.py
_REFUSAL_ANSWER = "Ei löydy lähteistäni."


def merge_user_and_rag(user_text: str, tool_json_text: str) -> str | None:
    """
    Parsii zt_query-työkalun palauttaman JSON-tekstin (datapankki-mcp).
    Onnistuessa palauttaa yhdistetyn käyttäjäviestin; muuten None (fallback).
    """
    raw = tool_json_text.strip()
    if raw.startswith("Virhe:"):
        return None
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return None
    if not isinstance(data, dict):
        return None

    if data.get("error"):
        return None
    if data.get("verification_ok") is False:
        return None

    inner = data.get("answer")
    if isinstance(inner, dict):
        rag_text = inner.get("answer")
        if rag_text == _REFUSAL_ANSWER:
            return None
    elif isinstance(inner, str):
        rag_text = inner
    else:
        return None
    if not isinstance(rag_text, str) or not rag_text.strip():
        return None

    return (
        "### Alkuperäinen luonnos\n"
        f"{user_text.strip()}\n\n"
        "### Parannettu promptti (Databank AI)\n"
        f"{rag_text.strip()}\n"
    )
