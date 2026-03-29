from __future__ import annotations

import json

from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        populate_by_name=True,
    )

    upstream_base_url: str = "https://api.openai.com"
    """Ylävirran juuri-URL ilman loppuslashia (esim. https://api.openai.com)."""

    upstream_api_key: str | None = None
    """Authorization: Bearer ylävirtaan. Suositeltu: vain tämä, ei avainta Cursorissa."""

    upstream_forward_client_authorization: bool = Field(
        default=False,
        validation_alias=AliasChoices(
            "BETTERPROMPT_FORWARD_CLIENT_AUTHORIZATION",
            "FORWARD_CLIENT_AUTHORIZATION",
        ),
    )
    """
    Jos True ja upstream_api_key puuttuu, käytetään asiakkaan Authorization-headeria ylävirrassa.
    Oletus False: asiakkaan avainta ei käytetä — Cursor voi jättää kentän tyhjäksi.
    """

    listen_host: str = "127.0.0.1"
    listen_port: int = 8080

    mcp_command: str = Field(
        default="podman",
        validation_alias=AliasChoices("BETTERPROMPT_MCP_COMMAND", "MCP_COMMAND"),
    )
    """MCP-palvelinprosessi (Cursorissa tyypillisesti podman)."""

    mcp_argv_json: str | None = Field(
        default=None,
        validation_alias=AliasChoices("BETTERPROMPT_MCP_ARGV_JSON", "MCP_ARGV_JSON"),
    )
    """
    JSON-taulukko argumenteista ilman komentoa, esim.
    ["run","--rm","-i","-e","ANTHROPIC_API_KEY","-e","ZT_DATA_DIR=/data",
     "-v",".../Databank/AI:/zt/bank:ro,Z","-v","zt-rag-data-databank-ai:/data",
     "localhost/datapankki-mcp:latest"]
    """

    anthropic_api_key: str | None = Field(
        default=None,
        validation_alias=AliasChoices("ANTHROPIC_API_KEY", "BETTERPROMPT_ANTHROPIC_API_KEY"),
    )
    """
    Välitetään MCP-prosessin ympäristöön (kuten Cursorin mcp.json).
    zt_query käyttää Anthropicia kontissa — ilman avainta kutsu epäonnistuu.
    """

    mcp_timeout_seconds: float = Field(
        default=120.0,
        validation_alias=AliasChoices("BETTERPROMPT_MCP_TIMEOUT", "MCP_TIMEOUT_SECONDS"),
    )

    zt_query_model: str | None = Field(
        default=None,
        validation_alias=AliasChoices("BETTERPROMPT_ZT_QUERY_MODEL", "ZT_QUERY_MODEL"),
    )
    """Valinnainen zt_query-työkalun model-parametri (Anthropic-malli)."""

    def parsed_mcp_argv(self) -> list[str] | None:
        if not self.mcp_argv_json or not self.mcp_argv_json.strip():
            return None
        try:
            v = json.loads(self.mcp_argv_json)
        except json.JSONDecodeError:
            return None
        if not isinstance(v, list) or not v or not all(isinstance(x, str) for x in v):
            return None
        return v

    def mcp_enrichment_enabled(self) -> bool:
        return self.parsed_mcp_argv() is not None
