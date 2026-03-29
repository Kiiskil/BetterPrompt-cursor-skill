# BetterPrompt

Proxy, CLI ja Cursor-skill **promptin rikastukseen** — sama logiikka kuin [DataBank-MCP](https://github.com/Kiiskil/DataBank-MCP) (ZT-RAG) -pinon työkalussa **`zt_query`**.

## Riippuvuus datapankista (pakollinen rikastukseen)

**Ilman datapankkia tämä repo ei tee älykästä rikastusta.**

1. **Indeksoitu RAG / MCP** — tarvitset toimivan **Databank AI** -asetuksen: Podman-image (`datapankki-mcp`), volyymi (`zt-rag-data-…`), hakemisto `Databank/AI/` (tai vastaava pankki) ja julkaistu indeksi. Katso DataBank-MCP:n [README](https://github.com/Kiiskil/DataBank-MCP/blob/main/README.md) ja oman koneesi `~/.cursor/mcp.json`.
2. **`ANTHROPIC_API_KEY`** — `zt_query` käyttää Anthropicia kontissa (sama käytäntö kuin datapankki-repossa).

**Käyttötavat datapankkiin:**

| Tapa | Miten |
|------|--------|
| **Cursor-skill** | `.cursor/skills/betterprompt-enrich/` — agentti kutsuu MCP-työkalua **`zt_query`** (palvelin **Databank AI**). Ei vaadi `BETTERPROMPT_MCP_ARGV_JSON`. |
| **CLI** | `betterprompt-enrich` käynnistää MCP:n stdion kautta — vaatii `BETTERPROMPT_MCP_ARGV_JSON` + avaimen (ks. alla). |
| **Proxy** (valinnainen) | `betterprompt-serve` + Cursor OpenAI Base URL; sama MCP-konffi kuin CLI. |

Lisäksi datapankissa voi käyttää suoraan **`zt_cli query`** (ks. DataBank-MCP README) — sama korpus, eri sisäänkäynti.

---

## Avaimet ja proxy

| Mihin | Mitä |
|-------|------|
| **Cursor → proxy** | Ei pakollinen API-avain proxylle (ei sisääntulotarkistusta). |
| **zt_query / datapankki** | `ANTHROPIC_API_KEY` prosessiin (CLI/proxy/MCP-kontti). |
| **Ylävirta (vain proxy)** | `UPSTREAM_API_KEY` tai avaimeton ylävirta. Oletus: **ei** välitetä asiakkaan `Authorization`-headeria; `BETTERPROMPT_FORWARD_CLIENT_AUTHORIZATION=1` sallii välityksen. |

## Asennus

```bash
git clone https://github.com/Kiiskil/BetterPrompt-cursor-skill.git
cd BetterPrompt-cursor-skill   # tai paikallinen kansionimi
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

### Proxy (valinnainen)

```bash
export UPSTREAM_BASE_URL="https://api.openai.com"
export UPSTREAM_API_KEY="sk-..."   # jos ylävirta vaatii Bearerin
betterprompt-serve
```

## Databank AI — CLI / proxy (Podman-args)

Kopioi `args` Cursorin `mcp.json`:sta (ilman sanaa `podman`):

```bash
export ANTHROPIC_API_KEY="sk-ant-..."
export BETTERPROMPT_MCP_ARGV_JSON='["run","--rm","-i","-e","ANTHROPIC_API_KEY","-e","ZT_DATA_DIR=/data","-v","/polku/datapankki-mcp/Databank/AI:/zt/bank:ro,Z","-v","zt-rag-data-databank-ai:/data","localhost/datapankki-mcp:latest"]'
```

- `BETTERPROMPT_MCP_COMMAND` — oletus `podman`
- `BETTERPROMPT_MCP_TIMEOUT` — sekunteina (oletus `120`)

Ilman `BETTERPROMPT_MCP_ARGV_JSON`:ia proxy on vain läpivirtaaja (ei `zt_query`).

## CLI — rikasta ennen chattia

```bash
betterprompt-enrich "luonnos tähän"
echo "luonnos" | betterprompt-enrich
betterprompt-enrich --raw "debug"
```

## Cursor-skill

Skill nojaa **Databank AI** -MCP:hen Cursorissa (`zt_query`).

- **Projektissa:** jätä `.cursor/skills/betterprompt-enrich/` repoon tai kopioi se työprojektiin.
- **Globaalisti (kaikki workspacet):** kopioi sama hakemisto polkuun `~/.cursor/skills/betterprompt-enrich/` (Cursor lukee henkilökohtaiset skillit sieltä). Voit myös tehdä symlinkin reposta tuohon polkuun, jolloin päivitykset näkyvät molemmissa.

## Dokumentaatio

- `Docs/concept.md` — tausta
- `Docs/implementation-plan.md` — toteutussuunnitelma

## Testit

```bash
pytest
```

## Lisenssi

[MIT](LICENSE).
