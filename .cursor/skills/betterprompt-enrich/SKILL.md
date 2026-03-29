---
name: betterprompt-enrich
description: Tuottaa valmiin parannetun promptin (liitä-valmis) kutsumalla Databank AI -MCP:n zt_query; ei tarkoitus antaa metaohjeita miten prompttia muokataan. Käytä kun käyttäjä pyytää tarkempaa tai rakenteisempaa pyyntöä LLM:lle. Ei vaadi CLI:ta kun Databank AI on päällä Cursorissa.
---

# BetterPrompt — promptin rikastus (Databank AI MCP)

Projektiskilli (mukana repossa). **Globaaliksi:** kopioi koko `.cursor/skills/betterprompt-enrich/` polkuun `~/.cursor/skills/betterprompt-enrich/` — tarkemmin README.

## Tarkoitus

Käyttää **suoraan** Cursorissa käytössä olevaa **Databank AI** -MCP-palvelinta ja sen työkalua **`zt_query`**. Tavoite: datapankki tuottaa **valmiin parannetun promptin** (liitä-valmis), ei ohjeita “miten prompttia muokataan”. Tulos: alkuperäinen luonnos + parannettu promptti yhdessä blokissa.

## Edellytykset

- **Databank AI** -MCP on käytössä Cursorissa (vihreä / työkalut näkyvissä). Jos ei: kerro käyttäjälle ja tarvittaessa ohjaa `betterprompt-enrich` CLI:hin (katso README).

## Vaiheet

### 1. Ota luonnos

Tallenna käyttäjän antama teksti sellaisenaan muuttujaan `user_draft` (yksi blokki riittää).

### 2. Rakenna `question` zt_querylle

Korvaa `{user_draft}` alla olevassa mallissa — lähetä **koko tämä teksti** argumenttina `question`:

```text
Tehtävä: datapankista (promptaus- ja koodauskirjat) tee YKSI valmis, liitä-valmis pyyntö isommalle kielimallille.

TÄRKEÄÄ:
- Vastauksesi on suoraan se teksti, jonka kehittäjä kopioi chattiin — eli itse parannettu promptti, sama tehtävä kuin luonnossa.
- Älä selitä miten prompttia muokataan. Älä anna otsikoita tyyliin "näin muotoilet" tai listaa vinkkejä erikseen — vain valmis pyyntö.
- Tee pyynnöstä konkreettisempi: rajoitteet, konteksti, toivottu tulos / formaatti, testaus- tai laatuvaatimukset datapankin hyvien käytäntöjen mukaan.
- Älä ratkaise varsinaista koodiongelmaa loppuun; tarkenna mitä mallilta pyydetään.

Kehittäjän luonnos:
{user_draft}
```

### 3. Kutsu MCP

- **Palvelin:** `Databank AI` (Cursorin MCP-listan nimi).
- **Työkalu:** `zt_query`
- **Argumentit:** `{"question": "<yllä oleva teksti>"}`  
  Valinnainen: `model` vain jos käyttäjä pyytää tiettyä Anthropic-mallia.

Käytä Cursorin MCP-työkalukutsua (esim. `call_mcp_tool`). Vastaus on **tekstinä**, sisältönä **JSON** (kuten datapankki-mcp palauttaa).

### 4. Parsi ja yhdistä (sama logiikka kuin koodissa)

1. Poista whitespace; jos vastaus alkaa `Virhe:` → kerro virhe, älä väitä onnistuneen.
2. `json.loads` vastauksesta. Jos ei JSON → kerro että parsinta epäonnistui, näytä lyhyt ote.
3. Jos juuridictissä on totuusarvoinen `error` → hylkää.
4. Jos `verification_ok` on **eksplisiittisesti** `false` → hylkää (älä muodosta alla olevaa lopputulosta).
5. Ota `answer`-kenttä:
   - jos **objekti**: `rag_text = answer.answer` (merkkijono).
   - jos `rag_text == "Ei löydy lähteistäni."` → hylkää, kerro että lähteitä ei löytynyt.
   - jos **merkkijono** suoraan: käytä sitä.
6. Jos `rag_text` puuttuu tai on tyhjä → hylkää.

**Onnistuessa** palauta käyttäjälle täsmälleen tämä rakenne (`rag_text` = vain parannettu promptti, ei metaohjeita):

```markdown
### Alkuperäinen luonnos
<user_draft sellaisenaan, trim>

### Parannettu promptti (Databank AI)
<rag_text trim>
```

Jos `rag_text` on selvästi “miten muotoilet promptin” -tyyppinen eikä itse promptti, kerro käyttäjälle ja kutsu `zt_query` uudelleen tiukemmalla lisäohjeella: “Vastaa vain valmiina prompttina, ei neuvoilla.”

### 5. Kerro käyttäjälle

Sano että **parannettu promptti** -osion voi kopioida suoraan seuraavaan malliviestiin.

## Varasuunnitelma (ei MCP:tä)

Jos **Databank AI** ei ole käytettävissä, voit ehdottaa [BetterPrompt](https://github.com/Kiiskil/BetterPrompt-cursor-skill)-reposta:

`betterprompt-enrich "luonnos"` (vaatii `BETTERPROMPT_MCP_ARGV_JSON` + `ANTHROPIC_API_KEY` shellissä — katso repun README).

## Viitteet

- Koodi: [BetterPrompt-cursor-skill](https://github.com/Kiiskil/BetterPrompt-cursor-skill) — `src/betterprompt/pipeline/enrich.py` (kysymämalli), `merge.py` (parsintasäännöt).
- Datapankki: `zt_query` palauttaa JSON-tekstin; rakenne kuten DataBank-MCP / `zt_rag`.
