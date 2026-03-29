from __future__ import annotations

import json
import logging
from typing import Any

from betterprompt.mcp_client import call_zt_query
from betterprompt.pipeline.merge import merge_user_and_rag
from betterprompt.pipeline.messages import last_user_message_text
from betterprompt.settings import Settings

logger = logging.getLogger(__name__)

_ZT_QUESTION_TEMPLATE = """Tehtävä: datapankista (promptaus- ja koodauskirjat) tee YKSI valmis, liitä-valmis pyyntö isommalle kielimallille.

TÄRKEÄÄ:
- Vastauksesi on suoraan se teksti, jonka kehittäjä kopioi chattiin — eli itse parannettu promptti, sama tehtävä kuin luonnossa.
- Älä selitä miten prompttia muokataan. Älä anna otsikoita tyyliin "näin muotoilet" tai listaa vinkkejä erikseen — vain valmis pyyntö.
- Tee pyynnöstä konkreettisempi: rajoitteet, konteksti, toivottu tulos / formaatti, testaus- tai laatuvaatimukset datapankin hyvien käytäntöjen mukaan.
- Älä ratkaise varsinaista koodiongelmaa loppuun; tarkenna mitä mallilta pyydetään.

Kehittäjän luonnos:
{user_text}
"""


def build_zt_question(user_text: str) -> str:
    return _ZT_QUESTION_TEMPLATE.format(user_text=user_text.strip())


async def enrich_chat_payload(payload: dict[str, Any], settings: Settings) -> dict[str, Any]:
    if not settings.mcp_enrichment_enabled():
        return payload

    messages = payload.get("messages")
    if not isinstance(messages, list):
        return payload

    idx, user_text = last_user_message_text(messages)
    if idx is None or user_text is None or not user_text.strip():
        return payload

    question = build_zt_question(user_text)
    try:
        tool_text = await call_zt_query(question, settings)
    except Exception as e:
        logger.warning("MCP zt_query epäonnistui, läpäisy: %s", e)
        return payload

    merged = merge_user_and_rag(user_text, tool_text)
    if merged is None:
        logger.warning("RAG-vastauksen yhdistäminen epäonnistui, läpäisy")
        return payload

    new_messages: list[Any] = []
    for i, m in enumerate(messages):
        if i != idx:
            new_messages.append(m)
            continue
        if not isinstance(m, dict):
            new_messages.append(m)
            continue
        new_messages.append({**m, "content": merged})

    return {**payload, "messages": new_messages}


def payload_to_body(payload: dict[str, Any]) -> bytes:
    return json.dumps(payload, ensure_ascii=False).encode("utf-8")
