# Prompt Transformer
## Konseptidokumentti — Versio 0.3 (yksinkertaistettu) — Maaliskuu 2026

---

## Idea yhdellä lauseella

Käyttäjä kirjoittaa Cursorin chattiin viestin. **Ennen kuin se päätyy varsinaiselle AI-mallille**, paikallinen välityskerros kutsuu **Databank AI -MCP:tä** ja muokkaa käyttäjän promptista **tarkemman** version; vasta sitten pyyntö lähtee eteenpäin.

Cursor ei tarvitse laajennuksia — käytännössä riittää, että API-liikenne ohjataan tähän kerrokseen (esim. OpenAI-yhteensopiva Base URL paikalliseen proxyyn).

---

## Miksi välityskerros

Cursor ei voi itse ajaa MCP-kutsuja *sinun* puolestasi chatin ja mallin välissä. Siksi tarvitaan ohjelma, joka:

1. vastaanottaa saman HTTP-pyynnön jonka Cursor muuten lähettäisi mallille;
2. lukee viimeisen käyttäjäviestin;
3. kysyy **Databank AI MCP** -palvelulta (RAG / hybridihaku, esim. työkalu `zt_query`) ja yhdistää tuloksen käyttäjän tekstiin tavalla joka **säilyttää intentin** mutta lisää täsmällisyyttä;
4. välittää pyynnön eteenpäin ylävirran API:lle ja palauttaa vastauksen (mukaan lukien **streamaus**) takaisin Cursorille.

---

## Tietovirta

```
Cursor  →  localhost (proxy)  →  [MCP: Databank AI]  →  muokattu user-viesti
                │
                └──────────────────────────────────────►  LLM API  →  Cursor
```

**Yksinkertainen sääntö:** yksi selkeä polku — ei erillisiä tiloja kuten `!!`-etuliitettä tässä versiossa. (Myöhemmin voidaan lisätä esim. opt-out, jos latenssi häiritsee.)

---

## Tekninen minimi

| Vaatimus | Perustelu |
|----------|-----------|
| OpenAI-yhteensopiva `POST /v1/chat/completions` sisäänpäin | Cursor odottaa tätä useimmissa asetuksissa |
| Streamauksen läpiveto | Cursor käyttää usein streaming-vastausta |
| MCP-asiakas → Databank AI | RAG / `zt_query` (tms.) datapankista |
| Virhe tai timeout MCP:ssä | **Läpäisy**: alkuperäinen viesti menee eteenpäin muuttumattomana |

Toteutus voi olla esim. **FastAPI + httpx** (stream) + MCP SDK. Ylävirran osoite ja avain konfiguraatiosta.

---

## Rajoitukset ja riskit

- **Latenssi:** jokainen viesti odottaa MCP-vastausta (tai timeoutia). Hyväksyttävä kompromissi tarkkuuden ja nopeuden välillä.
- **Ylävirran formaatti:** jos Cursor käyttää suoraan Anthropic-API:a eikä OpenAI-muotoa, proxyssa tarvitaan erillinen sovitin — selvitä ensin käytössä oleva polku.
- **Yliparannus:** muokkauksen pitää **täydentää**, ei korvata käyttäjän pyyntöä omilla oletuksillaan; tämä ohjataan kevyellä yhdistämissäännöllä + datapankin sisällöllä.

---

## Seuraavat askeleet (lyhyt)

1. Varmista Cursorin pyyntöformaatti ja ylävirran URL.
2. Toteuta proxy: ensin **vain läpäisy + stream**, ilman MCP:tä.
3. Lisää MCP-kutsu viimeiseen user-viestiin ja fallback.
4. Hienosäädä, miten `zt_query`- (tai valitun työkalun) vastaus liitetään viestiin.
