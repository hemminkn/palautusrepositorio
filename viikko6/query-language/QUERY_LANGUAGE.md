# Kyselykieli NHL-tilastoille

Kyselykielen avulla pelaajia voi suodattaa merkkijonolla Pythonissa rakennettujen matcher-ketjujen sijaan. `parse` jäsentää kyselyn ja palauttaa `QueryBuilder`-luokan tuottaman matcher-olion, jota voi käyttää esimerkiksi `Statistics.matches`-metodin kanssa.

## Käyttö

```python
from query_parser import parse

matcher = parse("team = NYR and goals >= 10 and goals < 20")
matching_players = stats.matches(matcher)
```

Kysely valitsee NYR-joukkueen pelaajat, joilla on vähintään 10 mutta alle 20 maalia. Matcher arvioi ehdot pelaajaa vasten; se ei itse hae tilastoja.

## Syntaksi

Kysely koostuu yhdestä tai useammasta ehdosta. Ehtoja voi yhdistää pienillä kirjaimilla kirjoitetuilla `and`- ja `or`-operaattoreilla.

| Ehto | Merkitys | Esimerkki |
| --- | --- | --- |
| `team = <joukkue>` | Pelaajan joukkue vastaa annettua tunnistetta. | `team = NYR` |
| `<attribuutti> >= <kokonaisluku>` | Attribuutin arvo on vähintään annettu luku. | `goals >= 10` |
| `<attribuutti> < <kokonaisluku>` | Attribuutin arvo on pienempi kuin annettu luku. | `points < 50` |

Tunniste alkaa kirjaimella tai alaviivalla, ja sen jälkeen voi olla kirjaimia, numeroita tai alaviivoja. Kokonaisluku voi olla etumerkillinen. Nykyisen `Player`-mallin numeeriset attribuutit ovat `goals`, `assists` ja `points`; `team`-ehto käyttää joukkueen tunnistetta.

Välilyöntejä voi käyttää luettavuuden vuoksi, mutta niitä ei vaadita operaattorien ympärille. Esimerkiksi `team=NYR` on kelvollinen. Kyselykielessä ei ole sulkeita.

### Operaattorien etusijajärjestys

`and` sitoo vahvemmin kuin `or`. Esimerkiksi:

```text
team = NYR or goals >= 10 and goals < 20
```

tarkoittaa seuraavaa:

```text
team = NYR or (goals >= 10 and goals < 20)
```

Jäsennyspuun rakenne:

```mermaid
flowchart TD
    OR["or"] --> NYR["team = NYR"]
    OR --> AND["and"]
    AND --> MIN["goals >= 10"]
    AND --> MAX["goals < 20"]
```

## Miten toteutus toimii

Parseri on toteutettu tiedostossa `src/query_parser.py`. `parse(query)` tokenisoi merkkijonon ja delegoi jäsentämisen sisäiselle `_Parser`-luokalle. Parseri käsittelee ensin `or`-ryhmät ja muodostaa niiden sisältä `and`-ryhmät, mikä toteuttaa operaattorien etusijajärjestyksen. Yksittäiset ehdot muunnetaan `QueryBuilder`-kutsuiksi:

- `team = NYR` → `QueryBuilder.plays_in("NYR")`
- `goals >= 10` → `QueryBuilder.has_at_least(10, "goals")`
- `goals < 20` → `QueryBuilder.has_fewer_than(20, "goals")`

Saman `and`-ryhmän ehdot ketjutetaan samaan builderiin. Jos kyselyssä on useita `or`-ryhmiä, ne yhdistetään `QueryBuilder.one_of(...)`-metodilla. Lopuksi `build()` palauttaa matcherin. Ehtojen vertailu tehdään olemassa olevissa matcher-luokissa, ei parserissa.

```mermaid
flowchart LR
    QUERY["Kyselymerkkijono"] --> TOKENS["Tokenisointi"]
    TOKENS --> ORGROUPS["or-ryhmien jäsennys"]
    ORGROUPS --> ANDGROUPS["and-ryhmien jäsennys"]
    ANDGROUPS --> CONDITIONS["Ehtojen muunto QueryBuilder-kutsuiksi"]
    CONDITIONS --> BUILDER["Builderien ketjutus ja one_of"]
    BUILDER --> BUILD["build()"]
    BUILD --> MATCHER["Matcher-olio"]
```

Tyhjä, virheellinen tai keskeneräinen kysely hylätään `ValueError`-poikkeuksella. Jos `parse`-funktiolle annetaan merkkijonon sijaan muu arvo, se nostaa `TypeError`-poikkeuksen. Parseri ei tarkista, että attribuutti löytyy pelaajamallista; attribuutin on oltava käytettävissä matcherien arvioidessa pelaajaa.

Parserin yksikkötestit ovat hakemistossa `src/tests/`. Testit voi suorittaa projektihakemistosta komennolla:

```bash
uv run pytest
```
