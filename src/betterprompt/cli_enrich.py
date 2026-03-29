"""CLI: rikasta yksi promptti Databank zt_query -kutsulla (stdout = liitä chattiin)."""

from __future__ import annotations

import argparse
import asyncio
import sys

from betterprompt.mcp_client import call_zt_query
from betterprompt.pipeline.enrich import build_zt_question
from betterprompt.pipeline.merge import merge_user_and_rag
from betterprompt.settings import Settings


async def _run(args: argparse.Namespace) -> int:
    settings = Settings()
    if not settings.mcp_enrichment_enabled():
        print(
            "Puuttuu MCP-konfiguraatio. Aseta BETTERPROMPT_MCP_ARGV_JSON (ja ANTHROPIC_API_KEY). "
            "Katso README.",
            file=sys.stderr,
        )
        return 2

    raw_input = args.prompt
    if raw_input is None:
        raw_input = sys.stdin.read()
    text = raw_input.strip()
    if not text:
        print("Tyhjä syöte — anna promptti argumenttina tai stdinistä.", file=sys.stderr)
        return 2

    question = build_zt_question(text)
    try:
        tool_text = await call_zt_query(question, settings)
    except Exception as e:
        print(f"zt_query epäonnistui: {e}", file=sys.stderr)
        return 1

    if args.raw:
        print(tool_text)
        return 0

    merged = merge_user_and_rag(text, tool_text)
    if merged is None:
        print("Vastaus ei kelpaa yhdistämiseen (tarkista datapankki / verification). Raaka JSON:", file=sys.stderr)
        print(tool_text, file=sys.stderr)
        return 1

    print(merged)
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Rikasta promptti Databank AI (zt_query) -työkalulla. Tuloste → liitä chattiin.",
    )
    parser.add_argument(
        "prompt",
        nargs="?",
        help="Luonnos (jos puuttuu, luetaan koko stdin)",
    )
    parser.add_argument(
        "--raw",
        action="store_true",
        help="Tulosta zt_query-vastaus sellaisenaan (JSON-teksti), älä yhdistä",
    )
    args = parser.parse_args()
    code = asyncio.run(_run(args))
    raise SystemExit(code)
