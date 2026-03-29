from __future__ import annotations

import asyncio
import logging

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import get_default_environment, stdio_client
from mcp.types import TextContent

from betterprompt.settings import Settings

logger = logging.getLogger(__name__)


def _tool_result_text(result) -> str:
    parts: list[str] = []
    for block in result.content:
        if isinstance(block, TextContent):
            parts.append(block.text)
    return "".join(parts)


async def call_zt_query(question: str, settings: Settings) -> str:
    """
    Käynnistää MCP-palvelimen (stdio), kutsuu zt_query ja palauttaa työkalun tekstivastauksen.
    """
    argv = settings.parsed_mcp_argv()
    if argv is None:
        raise RuntimeError("MCP-argv ei ole konfiguroitu")

    env = dict(get_default_environment())
    if settings.anthropic_api_key:
        env["ANTHROPIC_API_KEY"] = settings.anthropic_api_key

    params = StdioServerParameters(
        command=settings.mcp_command,
        args=argv,
        env=env,
    )
    tool_args: dict = {"question": question}
    if settings.zt_query_model:
        tool_args["model"] = settings.zt_query_model

    async def _call() -> str:
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                result = await session.call_tool("zt_query", tool_args)
                return _tool_result_text(result)

    try:
        async with asyncio.timeout(settings.mcp_timeout_seconds):
            return await _call()
    except TimeoutError:
        logger.warning("MCP zt_query timeout (%.1fs)", settings.mcp_timeout_seconds)
        raise
