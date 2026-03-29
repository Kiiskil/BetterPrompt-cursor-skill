# BetterPrompt

**Lyhyesti:** annat lyhyen tai sekavan pyynnön — saat takaisin **selkeämmän, valmiin tekstin**, jonka voit kopioida suoraan tekoälychattiin.

Tämä ei ole itsenäinen “äly”: se hyödyntää **omaasi tietopankkia** ([DataBank-MCP](https://github.com/Kiiskil/DataBank-MCP)), jossa dokumentit on jo indeksoitu hakua varten. **Ilman tietopankkia** Python-paketti ja proxy eivät rikasta mitään; Cursor-skill puolestaan olettaa, että **Databank AI** on jo kytketty Cursoriin.

## Kenelle tämä on?

- **Cursor-käyttäjä:** haluat, että agentti parantaa prompttisi käyttämällä samaa tietopankkia kuin muutenkin — asenna **skill** (katso alla).
- **Komentorivi / oma setup:** haluat ajaa parannuksen terminaalista tai proxyn kautta — asenna **Python-paketti** ja noudata tietopankin asennusohjeita linkin takaa.

## Asennus (Python)

```bash
git clone https://github.com/Kiiskil/BetterPrompt-cursor-skill.git
cd BetterPrompt-cursor-skill
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

## Kolme tapaa käyttää

| Tapa | Idea |
|------|------|
| **Cursor-skill** | Kopioi kansio `.cursor/skills/betterprompt-enrich/` joko projektiin tai henkilökohtaiseen `~/.cursor/skills/betterprompt-enrich/`, jolloin skill on käytössä kaikissa projekteissa. Tarvitset Cursorissa **Databank AI** -yhteyden (sama kuin muutenkin tietopankin kanssa). |
| **Komento** | `betterprompt-enrich "oma luonnos"` — vaatii, että tietopankki ja sen avaimet on konfiguroitu koneellesi kuten [DataBank-MCP](https://github.com/Kiiskil/DataBank-MCP) -ohjeessa. |
| **Proxy** (valinnainen) | `betterprompt-serve` — välipalvelin chat-sovelluksille; sama tietopankki-/ympäristövaatimus kuin komennossa. Tarkemmat muuttujat ja esimerkit: `Docs/concept.md`. |

## Mistä apua, jos en tunne datapankkia?

Kaikki mitä tarvitset indeksoinnista, konteista ja avaimista on kuvattu **DataBank-MCP-repon** ohjeissa:  
[https://github.com/Kiiskil/DataBank-MCP](https://github.com/Kiiskil/DataBank-MCP)

Tämä repo on vain **ohituskaista** siihen samaan tietoon: sama idea kuin tietopankin omassa kyselytyökalussa, eri käyttöliittymä (skill / CLI / proxy).

## Muuta

- **Tausta ja suunnitelma:** `Docs/concept.md`, `Docs/implementation-plan.md`
- **Testit:** `pytest`
- **Lisenssi:** [MIT](LICENSE)
