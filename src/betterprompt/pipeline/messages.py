from __future__ import annotations

from typing import Any


def last_user_message_text(messages: list[Any]) -> tuple[int | None, str | None]:
    """
    Palauttaa (indeksi, teksti) viimeiselle user-viestille.
    OpenAI-muoto: content merkkijono tai multimodal-lista (type=text).
    """
    for i in range(len(messages) - 1, -1, -1):
        m = messages[i]
        if not isinstance(m, dict) or m.get("role") != "user":
            continue
        content = m.get("content")
        if isinstance(content, str):
            return i, content
        if isinstance(content, list):
            parts: list[str] = []
            for part in content:
                if not isinstance(part, dict):
                    continue
                if part.get("type") == "text":
                    t = part.get("text")
                    if isinstance(t, str):
                        parts.append(t)
            if parts:
                return i, "\n".join(parts)
            return i, None
        return i, None
    return None, None
