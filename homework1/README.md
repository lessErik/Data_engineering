# Steam Games ETL Pipeline & Data Warehouse (HW1)

Tento projekt implementuje kompletný ETL (Extract, Transform, Load) proces na vybudovanie dátového skladu (Data Warehouse) zameraného na štatistiky videohier na platforme Steam. Zlučuje dáta o hrách, aktivite hráčov a vývojároch do analytickej Snowflake Schémy.

---

## 4.1 System & Setup

### System requirements
* **OS:** Windows / macOS / Linux
* **Python:** 3.8 alebo novší
* **Database:** PostgreSQL (lokálna alebo vzdialená)
* **Internet connection:** Vyžaduje sa pre fázu extrakcie (Kaggle API, REST API, Web Scraping)

### Installation instructions
1. Naklonujte si repozitár z GitLab MFF UK do svojho lokálneho prostredia:
   ```bash
   git clone https://gitlab.mff.cuni.cz/teaching/ndbi046/2025-26/erik-lesso.git
   ```
2. Prejdite do priečinka projektu (podpriečinok HW1):
   ```bash
   cd erik-lesso/homework1
   ```
3. Nainštalujte požadované Python závislosti (odporúča sa použiť virtuálne prostredie):
   ```bash
   pip install -r requirements.txt
   ```
4. Nastavte prístupové údaje k databáze v konfiguračnom súbore `loading/config.json`.
5. Spustite celú ETL pipeline pomocou hlavného orchestrátora:
   ```bash
   python run_pipeline.py
   ```
   *(Alternatívne môžete spustiť samostatne `run_extraction.py`, následne `run_transformation.py` a nakoniec `run_loading.py`)*

### Description of scripts
Projekt je logicky rozdelený do troch hlavných fáz (E, T, L) a obsahuje automatizačné skripty:
* **Orchestrácia:**
  * `run_pipeline.py`: Hlavný spúšťač, ktorý sekvenčne volá všetky ETL kroky a kontroluje ich úspešnosť.
  * `run_extraction.py` / `run_transformation.py` / `run_loading.py`: Pomocné skripty na spustenie iba špecifickej fázy.
* **`extraction/scripts/`**
  * `extract_gameDevelopers_webScrap_xml.py`: Sťahuje zoznam vývojárov a ich lokácií z Wikipédie (Web Scraping / HTML).
  * `extract_gameStatistics_fileDown_csv.py`: Sťahuje hlavný dataset s informáciami o hrách z platformy Kaggle.
  * `extract_playerActivity_api_json.py`: Sťahuje aktuálne dáta o aktivite hráčov zo SteamSpy API (JSON).
* **`transformation/scripts/`**
  * `transform_location.py`: Čistí a deduplikuje údaje o lokáciách do dimenzie.
  * `transform_developers.py`: Prepája vývojárov s lokáciami a extrahuje rok založenia.
  * `transform_genres.py`: Čistí polia žánrov a mapuje ich na zastrešujúce kategórie.
  * `fact_games.py`: Hlavný transformačný skript, ktorý zlučuje všetky zdroje, počíta finančné metriky a prepája fakty s dimenziami cez cudzie kľúče.
* **`loading/`**
  * `bulk_all.py`: Nahráva vyčistené CSV súbory do PostgreSQL databázy pomocou `execute_values` pre maximálny výkon a následne aplikuje integritné obmedzenia (PK/FK).

### Description of inputs and outputs

#### **VSTUPY – 3 externé dátové zdroje:**

| Zdroj | Formát | Extraction metóda | Konfigurák. súbor | Skript | Popis |
|-------|--------|------------------|------------------|--------|-------|
| **Wikipedia** | HTML | Web Scraping (lxml) | `extraction/urls.json`<br/>key: `"gameDevelopers"` | [extract_gameDevelopers_webScrap_xml.py](extraction/scripts/extract_gameDevelopers_webScrap_xml.py) | Zoznam vývojárov videohier s lokáciami, rokom založenia a poznamenaním. Dáta sú extrahované z HTML tabuľky (index 4 na stránke). |
| **Kaggle Dataset** | CSV | File Download (kagglehub API) | `extraction/urls.json`<br/>key: `"gameStatistics"` | [extract_gameStatistics_fileDown_csv.py](extraction/scripts/extract_gameStatistics_fileDown_csv.py) | Komplexný dataset o hrách dostupných na Steame (steam-games-dataset-2025). Obsahuje metadáta hier, vývojárov, vydavateľov, kategórií, žánrov, cien a ďalších atribútov. |
| **SteamSpy API** | JSON | REST API call (requests) | `extraction/urls.json`<br/>key: `"playerActivity"` | [extract_playerActivity_api_json.py](extraction/scripts/extract_playerActivity_api_json.py) | Aktuálne dáta o aktivite hráčov na Steame z verejného API. Vracia JSON s najpopulárnejšími hrami a štatistikami o počte hráčov, recenziách a popularity. |

**Konfiguračný súbor:** [extraction/urls.json](extraction/urls.json) – Centrálne miesto pre definovanie všetkých URL adries a odkazov na datasety. Umožňuje jednoduché zmeny bez modifikácie skriptov:
```json
{
    "gameDevelopers": "https://en.wikipedia.org/wiki/List_of_video_game_developers",
    "gameStatistics": "srgiomanhes/steam-games-dataset-2025/steam_games.csv",
    "playerActivity": "https://steamspy.com/api.php?request=all"
}
```

---

#### **VÝSTUPY**

**1. Transformované CSV súbory** → priečinok `transformation/data/`:

| Súbor | Typ | Riadky | Stĺpce | Popis | Zdrojové dáta |
|-------|------|--------|--------|-------|---------------|
| `dim_locations.csv` | Dimension | 325 | 4 | Zastrešujúca dimenzia miest/krajín s `location_id` ako surrogate key. Obsahuje jedinečné mestá, administratívne regióny a krajiny. | `extracted_gameDevelopers.csv` |
| `dim_developers.csv` | Dimension | 730 | 4 | Dimenzia vývojárov s mapovaním do miest. Každý vývojár má `developer_id`, meno, rok založenia a odkaz na `location_id`. | `extracted_gameDevelopers.csv` + `dim_locations` |
| `dim_genres.csv` | Dimension | 34 | 3 | Dimenzia žánrov s kategorizáciou. Desiatky Steam žánrov sú mapované na 5 kategórií (Core Gaming, Casual & Family, Independent, Specialty, Online/MMO, Meta/Tags). | `extracted_gameStatistics.csv` |
| `fact_games.csv` | Fact Table | 567 | 17 | Faktová tabuľka s metrami o hrách. Každý riadok = 1 hra s linkovanými `developer_id` a `genre_id`. Obsahuje finančné metriky (ceny v EUR), štatistiky o hráčoch (počty, recenzie) a odvodené metriky (revenue estimate, positive ratio). | `extracted_gameStatistics.csv` + `extracted_playerActivity.json` |

---

## 4.2 ETL Workflow Documentation

### Graphical illustration of the entire ETL workflow (DAG)

```mermaid
graph TD
    subgraph EXTRACTION
        A[Wikipedia HTML] -->|Web Scraping| D(extracted_gameDevelopers.csv)
        B[Kaggle API] -->|kagglehub Download| E(extracted_gameStatistics.csv)
        C[SteamSpy API] -->|JSON Request| F(extracted_playerActivity.json)
    end

    subgraph TRANSFORMATION
        D --> G[dim_locations.csv]
        D --> H[dim_developers.csv]
        G --> H
        E --> I[dim_genres.csv]
        
        E --> J[fact_games.csv]
        F --> J
        H -.->|Developer ID| J
        I -.->|Genre ID| J
    end

    subgraph LOADING
        G -->|1. Load & Create PK| K[(PostgreSQL: dim_locations)]
        H -->|2. Load & Create PK/FK| L[(PostgreSQL: dim_developers)]
        I -->|3. Load & Create PK| M[(PostgreSQL: dim_genres)]
        J -->|4. Load & Create PK/FK| N[(PostgreSQL: fact_games)]
    end
```

### Description of each ETL step

1. **Extraction:** Tri nezávislé skripty sťahujú dáta z rôznych zdrojov:
   - **Wikipedia Web Scraping** – extrahovanie HTML tabuľky s vývojármi a ich lokáciami
   - **Kaggle File Download** – stiahnutie komplexného CSV datasetu hier cez kagglehub API
   - **SteamSpy REST API** – zavolanie JSON API endpointu s aktuálnou aktivitou hráčov
   
   Kód je "data-driven" a čerpá URL adresy z [extraction/urls.json](extraction/urls.json). Výsledky sú uložené v pôvodnom formáte (CSV/JSON) do [extraction/data/](extraction/data/) priečinka.

2. **Transformation:** Štyri sekvenčne spustené skripty transformujú surové dáta:
   - [transform_location.py](transformation/scripts/transform_location.py) – Vyčistenie a deduplikácia mestá/krajín → `dim_locations`
   - [transform_developers.py](transformation/scripts/transform_developers.py) – Spojenie vývojárov s lokáciami, extrakcia rokov → `dim_developers`
   - [transform_genres.py](transformation/scripts/transform_genres.py) – Ekspanzia a kategorizácia desiatky žánrov na 5 kategórií → `dim_genres`
   - [fact_games.py](transformation/scripts/fact_games.py) – Zlúčenie GameStatistics a PlayerActivity, výpočet metrík, mapovanie na dimenzie → `fact_games`
   
   Výsledné transformované CSV súbory sa ukladajú do [transformation/data/](transformation/data/) priečinka.

3. **Load:** [loading/bulk_all.py](loading/bulk_all.py) nahráva vyčistené dáta do PostgreSQL databázy:
   - DROP existujúcich tabuliek (aby sa zabezpečila čistosť pri re-nahratí)
   - CREATE nových štruktúr bez constraints (rýchlejší bulk insert)
   - Hromadný INSERT pomocou `execute_values()` – performance optimization
   - ALTER TABLE – Pridanie primárnych a cudzích kľúčov (poradie je kritické)
   
   Finálny výstup: Naplnené a prepojené tabuľky v `ndbi046` databáze s referenčnou integritou.

### Clear justification for each transformation

V projekte bolo aplikovaných 9 transformácií v 4 transformačných skriptoch:

#### **[transform_location.py](transformation/scripts/transform_location.py)** → `dim_locations.csv`

**Transformácie:**
1. **Column selection** – Výber stĺpcov ["City", "Administrative division", "Country"] z `extracted_gameDevelopers.csv`
2. **Deduplication** – Odstránenie duplikátov mestá-región-krajina kombinácií pomocou `drop_duplicates()`
3. **Missing value handling** – Vyplnenie prázdnych buniek "Unknown" pomocou `fill_missing_values()`
4. **Adding surrogate key** – Generovanie `location_id` (1, 2, 3...) pre každú unikátnu lokáciu
5. **Column renaming** – Premenovanie City → city, Administrative division → admin_region
6. **Adding special record** – Vloženie riadku ID=0 s "Unknown, Unknown, Unknown" na koniec pre referencovanie chýbajúcich lokácií

**Výsledok:** 324 unikátnych miest (+ 1 Unknown record)

---

#### **[transform_developers.py](transformation/scripts/transform_developers.py)** → `dim_developers.csv`

**Transformácie:**
1. **Column renaming** – Premenovanie mestám City, Administrative division na štandardizované names
2. **Joining with location dimension** – LEFT JOIN `extracted_gameDevelopers` s `dim_locations` na [city, admin_region, country] kľúčoch
3. **Column selection** – Výber [Developer, location_id, Est.] - zachovanie len relevantných stĺpcov
4. **Column renaming again** – Developer → developer_name, Est. → est_year
5. **Adding surrogate key** – Generovanie `developer_id` (1, 2, 3...) pre každého vývojára
6. **Type conversion & regex extraction** – Extrakcia 4-miestneho roku z textových polí (napr. "1997" z "Founded 1997 in Tokyo")
7. **Adding special record** – Vloženie developer_id=0 s "Unknown, 0, 0" pre FK referencovanie

**Výsledok:** 729 unikátnych vývojárov (+ 1 Unknown record), ktorí sú prepojení s lokáciami

---

#### **[transform_genres.py](transformation/scripts/transform_genres.py)** → `dim_genres.csv`

**Transformácie:**
1. **Column selection** – Výber len stĺpca [genres] z `extracted_gameStatistics.csv`
2. **Parsing stringified lists** – Konverzia textového formátu "['Action', 'Adventure']" na Python list
3. **Exploding rows** – Rozpletenie jedného riadku s viacerými žánrami na viacero riadkov (jeden žáner per riadok)
4. **Categorical encoding** – Mapovanie dostupných Steam žánrov na 5 kategórií:
   - Action, Adventure, RPG, Strategy → Core Gaming
   - Free To Play, Early Access → Meta / Tags
   - Simulation, Racing, Sports → Specialty
   - Violent, Gore, Sexual Content → Mature Content
   - Movie, Documentary, Tutorial → Video & Media
5. **Deduplication** – Odstránenie duplikátov žánrov `drop_duplicates()`
6. **Adding surrogate key** – Generovanie `genre_id` pre každý unikátny žáner
7. **Adding special record** – Vloženie genre_id=0 s "Unknown, Unknown"

**Výsledok:** 33 unikátnych žánrov (+ 1 Unknown), kategorizovaných do 5 skupín

---

#### **[fact_games.py](transformation/scripts/fact_games.py)** → `fact_games.csv` (FAKTOVÁ TABUĽKA)

**Transformácie:**
1. **Loading múltipľ sources** – Načítanie `extracted_gameStatistics.csv`, `extracted_playerActivity.json`, `dim_developers`, `dim_genres`
2. **Column renaming & type conversion** – Konverzia steam_appid → appid (numeric), name_x → videogame_name
3. **Extracting first genre** – Extrakcia prvého žánru z listov pre mapovanie na dim_genres
4. **Joining fact sources** – INNER JOIN gameStatistics s playerActivity na `appid` → filtrácia len na Top 1000 najaktívnejších hier (567 výsledkov po innerJoin)
5. **Creating owner ranges** – Konverzia ranged ownership stringa "10000..50000" na owners_min, owners_max
6. **Price conversion** – Konverzia amerických centov na EUR: `(price_cent / 100) * 0.92`
7. **Deriving boolean flags** – Výpočet `is_free` (cena == 0)
8. **Calculating metrics**:
   - `total_reviews` = positive + negative
   - `positive_ratio` = positive / total_reviews
   - `revenue_estimate_min_eur` = owners_min × price_eur
9. **Left joining with dimensions** – Mapovanie developer_id a genre_id cez LEFT JOIN na dim_developers a dim_genres
10. **Final column projection** – Výber a reordenutie 17 finálnych stĺpcov

**Výsledok:** 567 hier s kompletným finančným a populačným profílom, prepojenými s vývojármi a žánrami

---

## 4.3 Data Warehouse Documentation

### Schema diagram (ER Diagram)

```mermaid
erDiagram
    FACT_GAMES {
        o steam_id
        o videogame_name
        o developer_id
        o genre_id
        o is_free
        o price_eur
        o initialprice_eur
        o revenue_estimate_min_eur
        o owners_min
        o owners_max
        o ccu
        o positive
        o negative
        o total_reviews
        o positive_ratio
        o average_forever
        o median_forever
    }

    DIM_DEVELOPERS {
        o developer_id
        o developer_name
        o est_year
        o location_id
    }

    DIM_GENRES {
        o genre_id
        o genre_name
        o genre_category
    }

    DIM_LOCATIONS {
        o location_id
        o city
        o admin_region
        o country
    }

    FACT_GAMES ||--o{ DIM_DEVELOPERS : ""
    FACT_GAMES ||--o{ DIM_GENRES : ""
    DIM_DEVELOPERS ||--o{ DIM_LOCATIONS : ""
```

### Table descriptions

#### Fact table

**`fact_games`** — centrálna faktová tabuľka, každý riadok reprezentuje jednu hru na platforme Steam.

| Column | Type | Constraint | Description |
|---|---|---|---|
| `steam_id` | INTEGER | PK | Unikátny Steam App ID hry |
| `videogame_name` | VARCHAR | — | Názov hry |
| `developer_id` | INTEGER | FK → `dim_developers` | Odkaz na vývojára |
| `genre_id` | INTEGER | FK → `dim_genres` | Odkaz na žáner |
| `is_free` | BOOLEAN | — | **Measure** — príznak bezplatnej hry |
| `price_eur` | NUMERIC | — | **Measure** — aktuálna cena v EUR |
| `initialprice_eur` | NUMERIC | — | **Measure** — pôvodná cena v EUR |
| `revenue_estimate_min_eur` | NUMERIC | — | **Measure** — odhadovaný minimálny príjem v EUR |
| `owners_min` | INTEGER | — | **Measure** — odhadovaný minimálny počet vlastníkov |
| `owners_max` | INTEGER | — | **Measure** — odhadovaný maximálny počet vlastníkov |
| `ccu` | INTEGER | — | **Measure** — maximálny počet súčasných používateľov |
| `positive` | INTEGER | — | **Measure** — počet pozitívnych recenzií |
| `negative` | INTEGER | — | **Measure** — počet negatívnych recenzií |
| `total_reviews` | INTEGER | — | **Measure** — celkový počet recenzií (odvodený) |
| `positive_ratio` | NUMERIC | — | **Measure** — pomer pozitívnych recenzií (odvodený) |
| `average_forever` | INTEGER | — | **Measure** — priemerný čas v hre (minúty) |
| `median_forever` | INTEGER | — | **Measure** — mediánový čas v hre (minúty) |

#### Dimension tables

**`dim_developers`** — dimenzia vývojárov hier.

| Column | Type | Constraint |
|---|---|---|
| `developer_id` | INTEGER | PK |
| `developer_name` | VARCHAR | — |
| `est_year` | INTEGER | — |
| `location_id` | INTEGER | FK → `dim_locations` |

---

**`dim_genres`** — dimenzia žánrov hier.

| Column | Type | Constraint |
|---|---|---|
| `genre_id` | INTEGER | PK |
| `genre_name` | VARCHAR | — |
| `genre_category` | VARCHAR | — |

---

**`dim_locations`** — dimenzia geografických lokalít vývojárov (Snowflake arm).

| Column | Type | Constraint |
|---|---|---|
| `location_id` | INTEGER | PK |
| `city` | VARCHAR | — |
| `admin_region` | VARCHAR | — |
| `country` | VARCHAR | — |

### Explanation of schema design decisions

Zvolená bola **Snowflake schema**. Faktová tabuľka (`fact_games`) predstavuje centrálny prvok modelu. Dimenzie `dim_genres` a `dim_developers` sú priamo napojené na faktovú tabuľku, pričom `dim_developers` je ďalej normalizovaná cez `dim_locations` (`fact_games` → `dim_developers` → `dim_locations`). Ide teda o čiastočne normalizovaný model v rámci Snowflake schémy.

Toto rozhodnutie je pragmatické:

- **`dim_genres`:** Žáner je jednoduchý atribút bez ďalšej hierarchie, preto jeho priame napojenie na faktovú tabuľku minimalizuje počet joinov a zlepšuje výkonnosť dotazov.

- **`dim_developers` + `dim_locations`:** Geografické údaje (mesto, región, krajina) tvoria prirodzenú hierarchiu a sú vhodné na normalizáciu. Oddelením `dim_locations` sa znižuje redundancia dát a predchádza sa opakovaniu identických lokalít pri viacerých vývojároch.

### Justification of fact/dimension separation
Oddelenie faktov a dimenzií je kľúčové z nasledujúcich dôvodov:
1. **Optimalizácia výkonu (Performance):** Štatistické agregácie (SUM, AVG, MIN, MAX) sa vykonávajú výhradne na faktovej tabuľke, ktorá pozostáva z rýchlo spracovateľných číselných (INTEGER/NUMERIC) a booleovských hodnôt. Relačné databázy dokážu takéto tabuľky prehľadávať zlomkom času oproti masívnym textovým blokom.
2. **Minimalizácia redundancie:** Textové polia (dlhé názvy žánrov, mená štúdií, názvy krajín) sú uložené v databáze len raz vo svojich príslušných dimenziách. Faktová tabuľka sa na ne odkazuje iba pomocou INTEGER kľúča, čím sa šetria obrovské množstvá úložného priestoru pri miliónoch záznamov.
3. **Dátová konzistencia a flexibilita údržby:** Ak vývojárske štúdio zmení názov alebo sa presťahuje do inej krajiny, záznam sa aktualizuje výhradne na jednom mieste v dimenzii vývojárov (`dim_developers`). Táto zmena sa vďaka referenčným prepojeniam automaticky premietne do všetkých ich doteraz vydaných hier.


## 4.4 AI Usage Report

### AI Tools Used
Pri vypracovaní projektu bol použitý model **Gemini 3 Pro**.

### Tasks Assisted
* **Dataset selection:** Po asi 3 hodinách hľadania datasetov na tému videogamingu som sa rozhodol použiť AI, čo mi výrazne pomohlo k nájdeniu posledného datasetu pre tento projekt.
* **Code generation:** AI model bol využitý na refaktorizáciu a konečnú úpravu kódu s cieľom zvýšiť jeho prehľadnosť a čitateľnosť. Celková logika transformácií a funkčné jadrá boli vytvorené mnou, pričom som vychádzal aj zo skriptov poskytnutých Ing. Pavlom Koupilom, Ph.D. Hlavný orchestrátor run_pipeline.py bol vygenerovaný umelou inteligenciou.
* **Debugging:** AI model bol použitý aj pri debugovaní, keď boli zistené problémy s relatívnymi cestami k súborom - AI mi navrhlo riešenie.
* **Documentation:** Využitie taktiež pri generovaní grafických diagramov v jazyku Mermaid (DAG a ER diagram) a niektorých častí dokumentácie.
* **Comment generation** Využitie pri generácii popisu funkcií v podobe komentárov.

### Critical reflection
AI mi pomohlo urychliť prácu na tejto domácej úlohe pri tvorbe README.md dokumentu, avšak nespoľahlivo mi generovalo fakty, aj keď mu boli poskytnúté. Ďalší problém nastal pri hľadaní datasetu, keď ma buď odkazal na neplatný link, alebo odporučil mi dataset, v ktorom jeho navrhované stĺpce koniec koncov neboli.To viedlo k tomu, že táto časť úlohy mi teda v konečnom dôsledku trvala najdlhšie. Pri refaktorizácii nastal problém pri prepisovaní ciest cieľových súborov. Nakoniec som tento problém s cestami vyriešil sám použitím modulu os. Na záver som mal problém pri použití AI v dokumentácii. Problémom bolo, že mi boli generované nesprávne číselné hodnoty počtu riadkov. To som následne musel opraviť manuálne.