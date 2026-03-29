# BetterPrompt — Implementation Plan (toteutussuunnitelma)

> **For agentic workers (@writing-plans):** REQUIRED SUB-SKILL: `superpowers:subagent-driven-development` (suositus) tai `superpowers:executing-plans`. Toteuta tehtävä kerrallaan; seuraa `- [ ]` -checkboxeja.
>
> **Spec-viite:** `Docs/concept.md` (v0.3).

**Goal:** Paikallinen OpenAI-yhteensopiva proxy, joka ennen ylävirran LLM-kutsua rikastaa viimeisen käyttäjäviestin **Databank AI MCP** -kutsulla (`zt_query` tms.) ja välittää mallin vastauksen **muokkaamattomana** takaisin Cursoriin, streamauksen kunnioittaen.

**Architecture:** FastAPI vastaanottaa `POST /v1/chat/completions`, muokkaa vain pyynnön `messages`-osiota (viimeinen `user`), kutsuu MCP:tä timeoutilla, välittää pyynnön `httpx`-streamilla ylävirtaan ja streamaa vastauksen läpi. Vastaus ei analysoida eikä muokata.

**Tech Stack:** Python 3.12+, FastAPI, Uvicorn, httpx (async), pydantic-settings, MCP Python -asiakas (stdio tai streamable HTTP — selvitä Databank-kontista), pytest + httpx ASGI -testit.

**Tavoite / Arkkitehtuuri / Pino** (suomeksi): sama kuin Goal / Architecture / Tech Stack yllä.

---

## 0. Esiselvitys (ennen koodia)

| Tehtävä | Tulos |
|--------|--------|
| Tallenna yksi oikea Cursor-pyyntö (anonymisoitu) | Golden-testi tai manuaalinen referenssi |
| Varmista ylävirta: URL, auth-header, tukeeko OpenAI-muotoa | Env-muuttujat nimettynä |
| `podman ps` / dokumentaatio: Databank AI MCP, **transport** (stdio vs HTTP/SSE), komennot | `MCP_*` -asetukset dokumentoitu |
| Lue MCP-työkalun skeema: `zt_query` (`question` pakollinen, `model` valinnainen) | Päätös: miten `question` rakennetaan käyttäjäviestistä |

**Hyväksyntä:** kirjoitettu lyhyt “Connection checklist” samaan tiedostoon tai README:hen (kohdat täytetty).

---

## 1. Tiedostorakenne (ehdotus)

```
BetterPrompt/
  pyproject.toml
  README.md
  src/betterprompt/
    __init__.py
    main.py                 # app = FastAPI(), lifespan, routerit
    settings.py             # pydantic-settings
    routes/
      chat_completions.py   # POST /v1/chat/completions
    pipeline/
      messages.py           # viimeinen user-viesti, string / content-parts
      enrich.py             # MCP-kutsu + yhdistäminen tai fallback
    mcp_client.py           # yksi paikka: kutsu zt_query, timeout
    upstream.py             # httpx forward, stream + ei-stream
    merge.py                # käyttäjäteksti + MCP JSON → uusi string (yksinkertainen)
  tests/
    conftest.py
    test_passthrough.py
    test_enrich_fallback.py
    test_streaming.py
```

**Periaate:** yksi vastuu per tiedosto; voi yhdistää aluksi `enrich` + `merge` jos halutaan vähemmän tiedostoja.

---

## 2. Vaiheet ja hyväksyntä

### Vaihe A — Tyhjä proxy (ei MCP)

- [ ] `pyproject.toml`: riippuvuudet (fastapi, uvicorn, httpx, pydantic-settings).
- [ ] `POST /v1/chat/completions`: lue body JSON, välitä **identtinen** pyyntö ylävirtaan (paitsi Host/URL).
- [ ] Stream (`stream: true`): lue ylävirran SSE/rivivirta ja kirjoita sama asiakkaalle ilman muutosta.
- [ ] Ei-stream: vastauksen body läpi.
- [ ] `GET /health` (tai `/v1/models` stub jos Cursor sitä vaatii — **selvitä esiselvityksessä**).
- [ ] Env: `UPSTREAM_BASE_URL`, `UPSTREAM_API_KEY` (tai `OPENAI_API_KEY`), `LISTEN_HOST`, `LISTEN_PORT`.

**Hyväksyntä:** pytest + mock-upstream (respx tai testiserveri) näyttää identtisen outbound-bodyn; stream-testissä vähintään kaksi chunkia kulkee läpi.

### Vaihe B — Viestin poiminta ja MCP-rikastus

- [ ] `messages.py`: etsi viimeinen `role=user` -viesti; normalisoi `content` merkkijonoksi (string tai `type: text` -osiin; multimodal MVP: vain ensimmäinen teksti tai hylkää muokkaus).
- [ ] `mcp_client.py`: yhteys MCP-palvelimeen konfiguraation mukaan; kutsu `zt_query` argumentilla joka sisältää käyttäjän viestin (esim. lyhyt suomenkielinen ohje + käyttäjän teksti — tarkenna esiselvityksessä).
- [ ] `merge.py`: yhdistä alkuperäinen käyttäjäteksti ja MCP-vastaus **deterministisesti** (esim. otsikko + käyttäjän alkuperäinen + tiivistetty RAG-JSON tai lainatut kohdat — vältä toista LLM:ää proxyn puolella).
- [ ] `enrich.py`: jos MCP timeout tai virhe → palauta alkuperäinen viesti; muuten korvaa vain kyseisen user-viestin `messages`-listassa.
- [ ] Timeout konfiguroitavissa (`MCP_TIMEOUT_SECONDS`).

**Hyväksyntä:** yksikkötestit mock-MCP:lle (onnistuminen + virhe); integraatiossa yksi onnistunut kutsu (voi olla `@pytest.mark.integration` ja skip ilman konttia).

### Vaihe C — Kovetus

- [ ] Lokitus: pyyntö-id, kesto (MCP, upstream), virhekoodi; **ei** täyttä API-avainta tai käyttäjän täyttä viestiä oletuksena (opt-in debug).
- [ ] Rajat: max body size / max user-tekstin pituus ennen MCP:tä.
- [ ] Graceful shutdown: kesken olevat streamit sulkeutuvat siististi.

**Hyväksyntä:** manuaalinen Cursor-testi + lokit näyttävät järkevät.

### Vaihe D — Käyttöönotto

- [ ] README: Cursor OpenAI Base URL → `http://127.0.0.1:<port>/v1`, API key -käytäntö (proxy voi hyväksyä minkä tahansa ja korvata ylävirran avaimella, tai sama avain — dokumentoi).
- [ ] Valinnainen: `Containerfile` Podmanille.

---

## 3. Testaus (pakolliset polut)

| Testi | Kuvaus |
|-------|--------|
| Passthrough | Sisään = ulos ylävirtaan (ei MCP) |
| Stream | Chunkit eivät bufferoidu kokonaan muistiin |
| MCP OK | User-viesti muuttuu ennakoidusti |
| MCP fail | User-viesti sama kuin alkuperäinen |
| Viimeinen user | Jos useita user-viestejä, muokataan oikeaa |

---

## 4. Tunnetut riskit (toteutus)

- Cursor käyttää Anthropic-native -polkua → tämä suunnitelma ei riitä; tarvitaan erillinen adapteri tai eri Cursor-asetus.
- `zt_query`-vastauksen muoto muuttuu → `merge.py` kaatuu; käsittele JSON-parsevirhe kuten MCP-virhe (fallback).
- Latenssi: jokainen viesti odottaa MCP:tä; myöhemmin opt-out (esim. ympäristömuuttuja tai etuliite) voidaan lisätä ilman arkkitehtuurin purkamista.

---

## 5. Järjestys lyhyesti

1. Esiselvitys (pyyntöformaatti, MCP transport, ylävirta).
2. Vaihe A (läpäisy + stream).
3. Vaihe B (viesti + MCP + merge + fallback).
4. Vaihe C–D (kovetus + README).
