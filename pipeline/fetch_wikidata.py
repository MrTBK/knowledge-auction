"""Fetches verified bilingual (Arabic + English) entities and metadata from Wikidata SPARQL.
Caches every dataset locally in pipeline/cache/ for deterministic, offline-reproducible builds.
"""

import json
import os
import time
import urllib.parse
import urllib.request
import urllib.error
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

CACHE_DIR = Path(__file__).parent / "cache"
CACHE_DIR.mkdir(parents=True, exist_ok=True)

USER_AGENT = "KnowledgeAuctionPipeline/1.0 (https://localhost; educational-game-builder)"
ENDPOINT = "https://query.wikidata.org/sparql"


def run_sparql(query: str, retries: int = 4) -> list[dict]:
    data = urllib.parse.urlencode({"query": query, "format": "json"}).encode("utf-8")
    for attempt in range(retries):
        try:
            req = urllib.request.Request(
                ENDPOINT,
                data=data,
                headers={
                    "User-Agent": USER_AGENT,
                    "Accept": "application/sparql-results+json",
                },
            )
            with urllib.request.urlopen(req, timeout=45) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
                return payload.get("results", {}).get("bindings", [])
        except Exception as err:
            wait_s = 3 * (attempt + 1)
            print(f"  [retry {attempt+1}/{retries}] SPARQL error: {err}; sleeping {wait_s}s", flush=True)
            time.sleep(wait_s)
    return []


def binding_val(row: dict, key: str) -> str:
    return row.get(key, {}).get("value", "").strip()


def extract_qid(uri: str) -> str:
    if "/entity/" in uri:
        return uri.rsplit("/entity/", 1)[-1]
    return uri


def fetch_dataset(name: str, queries: list[tuple[str, str]], force: bool = False) -> list[dict]:
    cache_path = CACHE_DIR / f"{name}.json"
    if cache_path.exists() and not force:
        with open(cache_path, "r", encoding="utf-8") as f:
            existing = json.load(f)
        if len(existing) > 0:
            print(f"[cache] {name}: {len(existing)} records")
            return existing

    records_by_qid: dict[str, dict] = {}
    for tag, sparql in queries:
        print(f"[fetch] {name} ({tag})...")
        rows = run_sparql(sparql)
        print(f"  -> got {len(rows)} rows")
        for row in rows:
            qid = extract_qid(binding_val(row, "item"))
            ar = binding_val(row, "ar")
            if not qid or not ar:
                continue
            # Skip raw Q-IDs as labels
            if ar.startswith("Q") and ar[1:].isdigit():
                continue
            en = binding_val(row, "en")
            group_ar = binding_val(row, "groupAr")
            group_en = binding_val(row, "groupEn")
            country_ar = binding_val(row, "countryAr")
            country_en = binding_val(row, "countryEn")
            continent_ar = binding_val(row, "continentAr")
            year_raw = binding_val(row, "year")
            year = None
            if year_raw:
                try:
                    year = int(year_raw[:4])
                except ValueError:
                    year = None

            rec = records_by_qid.setdefault(
                qid,
                {
                    "qid": qid,
                    "ar": ar,
                    "en": en,
                    "tags": [],
                    "groups": [],
                    "countries": [],
                    "continents": [],
                    "years": [],
                    "meta": {},
                },
            )
            if not rec["en"] and en:
                rec["en"] = en
            if tag and tag not in rec["tags"]:
                rec["tags"].append(tag)
            if group_ar and group_ar not in rec["groups"]:
                rec["groups"].append(group_ar)
            if country_ar and country_ar not in rec["countries"]:
                rec["countries"].append(country_ar)
            if continent_ar and continent_ar not in rec["continents"]:
                rec["continents"].append(continent_ar)
            if year is not None and year not in rec["years"]:
                rec["years"].append(year)
            for extra_key in ("capitalAr", "capitalEn", "currencyAr", "currencyEn", "langAr", "pop", "area", "height"):
                val = binding_val(row, extra_key)
                if val and extra_key not in rec["meta"]:
                    rec["meta"][extra_key] = val
        time.sleep(0.5)

    result = list(records_by_qid.values())
    with open(cache_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False)
    print(f"[saved] {name}: {len(result)} unique entities")
    return result


# Reusable SPARQL query builder for clean, fast queries
def simple_class_query(
    class_qid: str,
    prop: str = "wdt:P31",
    group_prop: str | None = None,
    country_prop: str | None = "wdt:P17",
    continent_prop: str | None = None,
    year_prop: str | None = None,
    limit: int = 2500,
) -> str:
    select_vars = "?item ?ar ?en"
    where_clauses = [
        f"?item {prop} wd:{class_qid}.",
        '?item rdfs:label ?ar. FILTER(LANG(?ar)="ar")',
        'OPTIONAL { ?item rdfs:label ?en. FILTER(LANG(?en)="en") }',
    ]
    if group_prop:
        select_vars += " ?groupAr"
        where_clauses.append(
            f'OPTIONAL {{ ?item {group_prop} ?g. ?g rdfs:label ?groupAr. FILTER(LANG(?groupAr)="ar") }}'
        )
    if country_prop:
        select_vars += " ?countryAr"
        where_clauses.append(
            f'OPTIONAL {{ ?item {country_prop} ?c. ?c rdfs:label ?countryAr. FILTER(LANG(?countryAr)="ar") }}'
        )
    if continent_prop:
        select_vars += " ?continentAr"
        where_clauses.append(
            f'OPTIONAL {{ ?item {continent_prop} ?cont. ?cont rdfs:label ?continentAr. FILTER(LANG(?continentAr)="ar") }}'
        )
    if year_prop:
        select_vars += " ?year"
        where_clauses.append(f"OPTIONAL {{ ?item {year_prop} ?year. }}")

    body = "\n  ".join(where_clauses)
    return f"SELECT DISTINCT {select_vars} WHERE {{\n  {body}\n}} LIMIT {limit}"


DATASETS: dict[str, list[tuple[str, str]]] = {
    "countries": [
        (
            "sovereign_country",
            """SELECT DISTINCT ?item ?ar ?en ?continentAr ?capitalAr ?capitalEn ?currencyAr ?langAr ?pop ?area WHERE {
  ?item wdt:P31 wd:Q6256.
  ?item rdfs:label ?ar. FILTER(LANG(?ar)="ar")
  OPTIONAL { ?item rdfs:label ?en. FILTER(LANG(?en)="en") }
  OPTIONAL { ?item wdt:P30 ?cont. ?cont rdfs:label ?continentAr. FILTER(LANG(?continentAr)="ar") }
  OPTIONAL { ?item wdt:P36 ?cap. ?cap rdfs:label ?capitalAr. FILTER(LANG(?capitalAr)="ar")
             OPTIONAL { ?cap rdfs:label ?capitalEn. FILTER(LANG(?capitalEn)="en") } }
  OPTIONAL { ?item wdt:P38 ?cur. ?cur rdfs:label ?currencyAr. FILTER(LANG(?currencyAr)="ar") }
  OPTIONAL { ?item wdt:P37 ?lng. ?lng rdfs:label ?langAr. FILTER(LANG(?langAr)="ar") }
  OPTIONAL { ?item wdt:P1082 ?pop. }
  OPTIONAL { ?item wdt:P2046 ?area. }
} LIMIT 1000""",
        ),
    ],
    "cities": [
        ("capital", simple_class_query("Q5119", country_prop="wdt:P17", continent_prop="wdt:P30", limit=1000)),
        ("big_city", simple_class_query("Q1549591", country_prop="wdt:P17", limit=2500)),
        ("city", simple_class_query("Q515", country_prop="wdt:P17", limit=2500)),
    ],
    "food": [
        ("dish", simple_class_query("Q746549", country_prop="wdt:P495", limit=2000)),
        ("fruit", simple_class_query("Q3314483", country_prop=None, limit=800)),
        ("vegetable", simple_class_query("Q11004", country_prop=None, limit=800)),
        ("spice", simple_class_query("Q42527", country_prop=None, limit=600)),
        ("cheese", simple_class_query("Q10943", country_prop="wdt:P495", limit=800)),
        ("bread", simple_class_query("Q7802", country_prop="wdt:P495", limit=600)),
        ("soup", simple_class_query("Q41415", country_prop="wdt:P495", limit=500)),
        ("pasta", simple_class_query("Q178", country_prop="wdt:P495", limit=400)),
    ],
    "desserts": [
        ("dessert", simple_class_query("Q182940", country_prop="wdt:P495", limit=1200)),
        ("dessert_sub", simple_class_query("Q182940", prop="wdt:P279", country_prop="wdt:P495", limit=1200)),
        ("cake", simple_class_query("Q13276", country_prop="wdt:P495", limit=800)),
        ("cake_sub", simple_class_query("Q13276", prop="wdt:P279", country_prop="wdt:P495", limit=800)),
        ("pastry", simple_class_query("Q477248", country_prop="wdt:P495", limit=800)),
        ("pastry_sub", simple_class_query("Q477248", prop="wdt:P279", country_prop="wdt:P495", limit=800)),
        ("confection", simple_class_query("Q185583", country_prop="wdt:P495", limit=600)),
        ("ice_cream", simple_class_query("Q13233", country_prop="wdt:P495", limit=400)),
    ],
    "drinks": [
        ("drink", simple_class_query("Q40050", country_prop="wdt:P495", limit=1000)),
        ("drink_sub", simple_class_query("Q40050", prop="wdt:P279", country_prop="wdt:P495", limit=1200)),
        ("coffee", simple_class_query("Q8486", prop="wdt:P279", country_prop=None, limit=400)),
        ("tea", simple_class_query("Q6097", prop="wdt:P279", country_prop="wdt:P495", limit=400)),
        ("juice", simple_class_query("Q8492", prop="wdt:P279", country_prop=None, limit=400)),
        ("soft_drink", simple_class_query("Q147538", country_prop="wdt:P495", limit=500)),
        ("nonalcoholic", simple_class_query("Q2647467", prop="wdt:P279", country_prop="wdt:P495", limit=600)),
    ],
    "cooking": [
        ("technique", simple_class_query("Q1039303", country_prop=None, limit=500)),
        ("technique_sub", simple_class_query("Q1039303", prop="wdt:P279", country_prop=None, limit=500)),
        ("utensil", simple_class_query("Q1521410", country_prop=None, limit=600)),
        ("utensil_sub", simple_class_query("Q1521410", prop="wdt:P279", country_prop=None, limit=600)),
        ("cookware", simple_class_query("Q154038", prop="wdt:P279", country_prop=None, limit=600)),
        ("sauce", simple_class_query("Q178359", country_prop="wdt:P495", limit=600)),
        ("dairy", simple_class_query("Q185217", prop="wdt:P279", country_prop="wdt:P495", limit=600)),
        ("herb", simple_class_query("Q207123", country_prop=None, limit=500)),
        ("ingredient", simple_class_query("Q25403900", prop="wdt:P279", country_prop=None, limit=800)),
    ],
    "football_clubs": [
        ("club", simple_class_query("Q476028", country_prop="wdt:P17", year_prop="wdt:P571", limit=3500)),
        ("national_team", simple_class_query("Q6979593", country_prop="wdt:P17", limit=600)),
    ],
    "football_players": [
        (
            "player",
            """SELECT DISTINCT ?item ?ar ?en ?countryAr ?groupAr ?year WHERE {
  ?item wdt:P106 wd:Q937857.
  ?item wdt:P27 ?c. ?c rdfs:label ?countryAr. FILTER(LANG(?countryAr)="ar")
  ?item rdfs:label ?ar. FILTER(LANG(?ar)="ar")
  OPTIONAL { ?item rdfs:label ?en. FILTER(LANG(?en)="en") }
  OPTIONAL { ?item wdt:P413 ?pos. ?pos rdfs:label ?groupAr. FILTER(LANG(?groupAr)="ar") }
  OPTIONAL { ?item wdt:P569 ?year. }
} LIMIT 3500""",
        ),
    ],
    "basketball": [
        ("nba_team", simple_class_query("Q13393265", country_prop="wdt:P17", limit=500)),
        ("bball_club", simple_class_query("Q13393265", country_prop="wdt:P17", limit=1000)),
        (
            "bball_player",
            """SELECT DISTINCT ?item ?ar ?en ?countryAr ?year WHERE {
  ?item wdt:P106 wd:Q3665646.
  ?item rdfs:label ?ar. FILTER(LANG(?ar)="ar")
  OPTIONAL { ?item rdfs:label ?en. FILTER(LANG(?en)="en") }
  OPTIONAL { ?item wdt:P27 ?c. ?c rdfs:label ?countryAr. FILTER(LANG(?countryAr)="ar") }
  OPTIONAL { ?item wdt:P569 ?year. }
} LIMIT 2500""",
        ),
    ],
    "formula1": [
        ("f1_driver", simple_class_query("Q10841764", prop="wdt:P106", country_prop="wdt:P27", year_prop="wdt:P569", limit=1200)),
        ("f1_team", simple_class_query("Q10497835", country_prop="wdt:P17", limit=400)),
        ("f1_circuit", simple_class_query("Q1778260", country_prop="wdt:P17", limit=400)),
        ("f1_gp", simple_class_query("Q1968", country_prop="wdt:P17", year_prop="wdt:P585", limit=1200)),
    ],
    "tennis": [
        ("tennis_player", simple_class_query("Q10833314", prop="wdt:P106", country_prop="wdt:P27", year_prop="wdt:P569", limit=2500)),
        ("tennis_tournament", simple_class_query("Q13219666", country_prop="wdt:P17", limit=1000)),
    ],
    "sports_olympics": [
        ("sport", simple_class_query("Q31629", country_prop=None, limit=1000)),
        ("olympic_sport", simple_class_query("Q212434", country_prop=None, limit=500)),
        ("stadium", simple_class_query("Q483110", country_prop="wdt:P17", limit=2000)),
        ("olympic_games", simple_class_query("Q159821", country_prop="wdt:P17", year_prop="wdt:P585", limit=300)),
        ("martial_art", simple_class_query("Q11417", country_prop="wdt:P495", limit=500)),
    ],
    "history": [
        ("empire", simple_class_query("Q3024240", continent_prop="wdt:P30", year_prop="wdt:P571", country_prop=None, limit=1500)),
        ("battle", simple_class_query("Q178561", country_prop="wdt:P17", year_prop="wdt:P585", limit=2000)),
        ("war", simple_class_query("Q198", country_prop="wdt:P17", year_prop="wdt:P580", limit=1500)),
        ("treaty", simple_class_query("Q131569", country_prop=None, year_prop="wdt:P585", limit=800)),
        ("monarch", simple_class_query("Q116", prop="wdt:P106", country_prop="wdt:P27", year_prop="wdt:P569", limit=1500)),
    ],
    "science": [
        ("element", simple_class_query("Q11344", country_prop=None, limit=200)),
        ("scientist", simple_class_query("Q901", prop="wdt:P106", group_prop="wdt:P101", country_prop="wdt:P27", year_prop="wdt:P569", limit=2500)),
        ("unit", simple_class_query("Q47574", country_prop=None, limit=1000)),
        ("mineral", simple_class_query("Q7946", country_prop=None, limit=1000)),
        ("instrument", simple_class_query("Q3099911", country_prop=None, limit=500)),
    ],
    "geography": [
        ("river", simple_class_query("Q4022", country_prop="wdt:P17", continent_prop="wdt:P30", limit=2500)),
        ("mountain", simple_class_query("Q8502", country_prop="wdt:P17", continent_prop="wdt:P30", limit=2000)),
        ("lake", simple_class_query("Q23397", country_prop="wdt:P17", continent_prop="wdt:P30", limit=1500)),
        ("island", simple_class_query("Q23442", country_prop="wdt:P17", continent_prop="wdt:P30", limit=2000)),
        ("desert", simple_class_query("Q8514", country_prop="wdt:P17", continent_prop="wdt:P30", limit=500)),
        ("sea", simple_class_query("Q165", country_prop=None, continent_prop="wdt:P30", limit=500)),
        ("volcano", simple_class_query("Q8072", country_prop="wdt:P17", limit=800)),
        ("waterfall", simple_class_query("Q34038", country_prop="wdt:P17", limit=500)),
    ],
    "movies_series": [
        ("film", simple_class_query("Q11424", group_prop="wdt:P136", country_prop="wdt:P495", year_prop="wdt:P577", limit=3500)),
        ("series", simple_class_query("Q5398426", group_prop="wdt:P136", country_prop="wdt:P495", year_prop="wdt:P580", limit=2500)),
        ("director", simple_class_query("Q2526255", prop="wdt:P106", country_prop="wdt:P27", year_prop="wdt:P569", limit=1500)),
        ("actor", simple_class_query("Q33999", prop="wdt:P106", country_prop="wdt:P27", year_prop="wdt:P569", limit=2500)),
    ],
    "cartoons_anime": [
        ("anime", simple_class_query("Q1107", group_prop="wdt:P136", country_prop=None, year_prop="wdt:P580", limit=2000)),
        ("anime_series", simple_class_query("Q63952888", group_prop="wdt:P136", country_prop=None, year_prop="wdt:P580", limit=2000)),
        ("manga", simple_class_query("Q8274", group_prop="wdt:P136", country_prop=None, year_prop="wdt:P580", limit=1500)),
        ("manga_series", simple_class_query("Q21198342", group_prop="wdt:P136", country_prop=None, year_prop="wdt:P580", limit=1500)),
        ("animated_series", simple_class_query("Q581714", group_prop="wdt:P136", country_prop="wdt:P495", year_prop="wdt:P580", limit=1500)),
        ("animated_film", simple_class_query("Q202866", group_prop="wdt:P136", country_prop="wdt:P495", year_prop="wdt:P577", limit=1500)),
        ("animated_char", simple_class_query("Q15711870", country_prop=None, limit=1500)),
    ],
    "music": [
        ("instrument", simple_class_query("Q34379", country_prop="wdt:P495", limit=1000)),
        ("genre", simple_class_query("Q188451", country_prop="wdt:P495", limit=1000)),
        ("singer", simple_class_query("Q177220", prop="wdt:P106", group_prop="wdt:P136", country_prop="wdt:P27", year_prop="wdt:P569", limit=2500)),
        ("band", simple_class_query("Q215380", group_prop="wdt:P136", country_prop="wdt:P495", year_prop="wdt:P571", limit=2000)),
        ("composer", simple_class_query("Q36834", prop="wdt:P106", country_prop="wdt:P27", year_prop="wdt:P569", limit=1500)),
    ],
    "technology": [
        ("prog_lang", simple_class_query("Q9143", country_prop=None, year_prop="wdt:P571", limit=800)),
        ("os", simple_class_query("Q9135", country_prop=None, year_prop="wdt:P571", limit=600)),
        ("software", simple_class_query("Q7397", country_prop="wdt:P17", year_prop="wdt:P571", limit=2000)),
        ("website", simple_class_query("Q35127", country_prop="wdt:P17", year_prop="wdt:P571", limit=1500)),
        ("social_net", simple_class_query("Q3220391", country_prop="wdt:P17", year_prop="wdt:P571", limit=500)),
        ("file_format", simple_class_query("Q235557", country_prop=None, limit=800)),
        ("tech_company", simple_class_query("Q18388277", country_prop="wdt:P17", year_prop="wdt:P571", limit=1000)),
    ],
    "animals": [
        ("mammal_sub", simple_class_query("Q7377", prop="wdt:P171", country_prop=None, limit=1500)),
        ("bird_sub", simple_class_query("Q5113", prop="wdt:P171", country_prop=None, limit=1500)),
        ("animal_taxon", simple_class_query("Q16521", group_prop="wdt:P171", country_prop=None, limit=3000)),
        ("dog_breed", simple_class_query("Q39367", country_prop="wdt:P495", limit=600)),
        ("cat_breed", simple_class_query("Q43577", country_prop="wdt:P495", limit=300)),
        ("horse_breed", simple_class_query("Q1160573", country_prop="wdt:P495", limit=400)),
    ],
    "animals_simple": [
        ("animal_taxon", simple_class_query("Q16521", group_prop="wdt:P171", country_prop=None, limit=4000)),
        ("dog_breed", simple_class_query("Q39367", country_prop="wdt:P495", limit=600)),
        ("cat_breed", simple_class_query("Q43577", country_prop="wdt:P495", limit=300)),
    ],
    "inventions": [
        ("tool", simple_class_query("Q39546", country_prop=None, limit=1000)),
        ("machine", simple_class_query("Q11019", country_prop=None, limit=800)),
        ("inventor", simple_class_query("Q205375", prop="wdt:P106", country_prop="wdt:P27", year_prop="wdt:P569", limit=2000)),
        ("electronic_device", simple_class_query("Q2858615", country_prop=None, limit=600)),
        ("medical_device", simple_class_query("Q6554101", country_prop=None, limit=400)),
    ],
    "famous_people": [
        ("philosopher", simple_class_query("Q4964182", prop="wdt:P106", country_prop="wdt:P27", year_prop="wdt:P569", limit=2000)),
        ("explorer", simple_class_query("Q11900058", prop="wdt:P106", country_prop="wdt:P27", year_prop="wdt:P569", limit=1000)),
        ("politician", simple_class_query("Q82955", prop="wdt:P106", country_prop="wdt:P27", year_prop="wdt:P569", limit=2500)),
        ("nobel", """SELECT DISTINCT ?item ?ar ?en ?countryAr ?groupAr ?year WHERE {
  ?item wdt:P166 ?aw.
  ?aw wdt:P31 wd:Q7191.
  ?aw rdfs:label ?groupAr. FILTER(LANG(?groupAr)="ar")
  ?item rdfs:label ?ar. FILTER(LANG(?ar)="ar")
  OPTIONAL { ?item rdfs:label ?en. FILTER(LANG(?en)="en") }
  OPTIONAL { ?item wdt:P27 ?c. ?c rdfs:label ?countryAr. FILTER(LANG(?countryAr)="ar") }
  OPTIONAL { ?item wdt:P569 ?year. }
} LIMIT 1500"""),
    ],
    "brands_business": [
        ("brand", simple_class_query("Q431289", group_prop="wdt:P452", country_prop="wdt:P17", year_prop="wdt:P571", limit=2000)),
        ("company", simple_class_query("Q4830453", group_prop="wdt:P452", country_prop="wdt:P17", year_prop="wdt:P571", limit=2500)),
        ("bank", simple_class_query("Q22687", country_prop="wdt:P17", year_prop="wdt:P571", limit=1200)),
        ("currency", simple_class_query("Q8142", country_prop="wdt:P17", limit=800)),
        ("crypto", simple_class_query("Q13479982", country_prop=None, year_prop="wdt:P571", limit=400)),
    ],
    "video_games": [
        ("vgame", simple_class_query("Q7889", group_prop="wdt:P136", country_prop="wdt:P495", year_prop="wdt:P577", limit=3500)),
        ("vg_series", simple_class_query("Q7058673", group_prop="wdt:P136", country_prop=None, year_prop="wdt:P571", limit=800)),
        ("vg_console", simple_class_query("Q8076", country_prop=None, year_prop="wdt:P571", limit=500)),
        ("vg_dev", simple_class_query("Q210167", country_prop="wdt:P17", year_prop="wdt:P571", limit=1000)),
    ],
    "cars_transport": [
        ("car_maker", simple_class_query("Q786820", country_prop="wdt:P17", year_prop="wdt:P571", limit=1000)),
        ("car_model", simple_class_query("Q3231690", group_prop="wdt:P176", country_prop="wdt:P495", year_prop="wdt:P571", limit=2500)),
        ("airline", simple_class_query("Q46970", country_prop="wdt:P17", year_prop="wdt:P571", limit=1500)),
        ("airport", simple_class_query("Q1248784", country_prop="wdt:P17", limit=2000)),
        ("aircraft", simple_class_query("Q11436", group_prop="wdt:P176", country_prop="wdt:P495", limit=1000)),
        ("ship", simple_class_query("Q11446", country_prop="wdt:P17", limit=800)),
    ],
    "space_astronomy": [
        ("planet_moon", simple_class_query("Q2537", country_prop=None, limit=500)),
        ("star", simple_class_query("Q523", group_prop="wdt:P59", country_prop=None, limit=2000)),
        ("constellation", simple_class_query("Q8928", country_prop=None, limit=200)),
        ("galaxy", simple_class_query("Q318", country_prop=None, limit=1500)),
        ("spacecraft", simple_class_query("Q40218", country_prop="wdt:P17", year_prop="wdt:P619", limit=1000)),
        ("astronaut", simple_class_query("Q11631", prop="wdt:P106", country_prop="wdt:P27", year_prop="wdt:P569", limit=1200)),
        ("asteroid", simple_class_query("Q3863", country_prop=None, limit=1200)),
    ],
    "human_body": [
        ("organ", simple_class_query("Q712378", country_prop=None, limit=600)),
        ("bone", simple_class_query("Q265868", country_prop=None, limit=500)),
        ("muscle", simple_class_query("Q7365", country_prop=None, limit=600)),
        ("hormone", simple_class_query("Q11364", country_prop=None, limit=400)),
        ("vitamin", simple_class_query("Q34956", country_prop=None, limit=200)),
        ("disease", simple_class_query("Q12136", country_prop=None, limit=2000)),
        ("anatomical", simple_class_query("Q4936952", country_prop=None, limit=1500)),
    ],
    "nature_environment": [
        ("tree", simple_class_query("Q10884", country_prop=None, limit=800)),
        ("flower", simple_class_query("Q506", country_prop=None, limit=600)),
        ("plant", simple_class_query("Q756", country_prop=None, limit=1500)),
        ("park", simple_class_query("Q46169", country_prop="wdt:P17", continent_prop="wdt:P30", limit=1500)),
        ("nat_phenom", simple_class_query("Q1322005", country_prop=None, limit=600)),
        ("weather", simple_class_query("Q16332653", country_prop=None, limit=500)),
    ],
    "mathematics": [
        ("mathematician", simple_class_query("Q170790", prop="wdt:P106", country_prop="wdt:P27", year_prop="wdt:P569", limit=2000)),
        ("shape", simple_class_query("Q815741", country_prop=None, limit=500)),
        ("theorem", simple_class_query("Q65943", country_prop=None, limit=800)),
        ("math_concept", simple_class_query("Q151885", country_prop=None, limit=1000)),
    ],
    "languages_education_professions": [
        ("language", simple_class_query("Q34770", country_prop="wdt:P17", continent_prop="wdt:P30", limit=2000)),
        ("script", simple_class_query("Q8192", country_prop=None, limit=500)),
        ("university", simple_class_query("Q3918", country_prop="wdt:P17", year_prop="wdt:P571", limit=2500)),
        ("discipline", simple_class_query("Q11862829", country_prop=None, limit=1200)),
        ("profession", simple_class_query("Q28640", country_prop=None, limit=1500)),
        ("occupation", simple_class_query("Q12737077", country_prop=None, limit=1500)),
    ],
    "books_literature": [
        ("novel", simple_class_query("Q8261", group_prop="wdt:P136", country_prop="wdt:P495", year_prop="wdt:P577", limit=2500)),
        ("book", simple_class_query("Q7725634", group_prop="wdt:P136", country_prop="wdt:P495", year_prop="wdt:P577", limit=2500)),
        ("writer", simple_class_query("Q36180", prop="wdt:P106", country_prop="wdt:P27", year_prop="wdt:P569", limit=2500)),
        ("poet", simple_class_query("Q49757", prop="wdt:P106", country_prop="wdt:P27", year_prop="wdt:P569", limit=2000)),
    ],
    "art_architecture_landmarks": [
        ("painter", simple_class_query("Q1028181", prop="wdt:P106", country_prop="wdt:P27", year_prop="wdt:P569", limit=2000)),
        ("painting", simple_class_query("Q3305213", group_prop="wdt:P170", country_prop="wdt:P17", year_prop="wdt:P571", limit=2000)),
        ("art_movement", simple_class_query("Q968159", country_prop=None, limit=600)),
        ("museum", simple_class_query("Q33506", country_prop="wdt:P17", limit=2000)),
        ("arch_style", simple_class_query("Q32880", country_prop=None, limit=600)),
        ("skyscraper", simple_class_query("Q11303", country_prop="wdt:P17", limit=1000)),
        ("bridge", simple_class_query("Q12280", country_prop="wdt:P17", limit=1500)),
        ("castle", simple_class_query("Q23413", country_prop="wdt:P17", limit=1500)),
        ("mosque", simple_class_query("Q32815", country_prop="wdt:P17", limit=1500)),
        ("unesco", simple_class_query("Q9259", country_prop="wdt:P17", limit=1500)),
        ("landmark", simple_class_query("Q570116", country_prop="wdt:P17", limit=2000)),
        ("architect", simple_class_query("Q42973", prop="wdt:P106", country_prop="wdt:P27", limit=1200)),
    ],
    "fashion_traditions_mythology": [
        ("clothing", simple_class_query("Q11460", country_prop="wdt:P495", limit=800)),
        ("footwear", simple_class_query("Q161928", country_prop=None, limit=400)),
        ("designer", simple_class_query("Q3501317", prop="wdt:P106", country_prop="wdt:P27", limit=1000)),
        ("fashion_brand", simple_class_query("Q1618899", country_prop="wdt:P17", limit=600)),
        ("festival", simple_class_query("Q132241", country_prop="wdt:P17", limit=1200)),
        ("dance", simple_class_query("Q11639", country_prop="wdt:P495", limit=800)),
        ("heritage", simple_class_query("Q19595382", country_prop="wdt:P17", limit=1000)),
        ("deity", simple_class_query("Q178885", group_prop="wdt:P361", country_prop=None, limit=1500)),
        ("myth_creature", simple_class_query("Q2239243", country_prop=None, limit=800)),
    ],
    "tunisia": [
        (
            "tn_places",
            """SELECT DISTINCT ?item ?ar ?en ?groupAr WHERE {
  ?item wdt:P17 wd:Q948.
  ?item wdt:P31 ?g. ?g rdfs:label ?groupAr. FILTER(LANG(?groupAr)="ar")
  ?item rdfs:label ?ar. FILTER(LANG(?ar)="ar")
  OPTIONAL { ?item rdfs:label ?en. FILTER(LANG(?en)="en") }
} LIMIT 3000""",
        ),
        (
            "tn_people",
            """SELECT DISTINCT ?item ?ar ?en ?groupAr ?year WHERE {
  ?item wdt:P27 wd:Q948.
  ?item wdt:P106 ?occ. ?occ rdfs:label ?groupAr. FILTER(LANG(?groupAr)="ar")
  ?item rdfs:label ?ar. FILTER(LANG(?ar)="ar")
  OPTIONAL { ?item rdfs:label ?en. FILTER(LANG(?en)="en") }
  OPTIONAL { ?item wdt:P569 ?year. }
} LIMIT 2500""",
        ),
    ],
    "arab_world": [
        (
            "arab_people",
            """SELECT DISTINCT ?item ?ar ?en ?countryAr ?groupAr ?year WHERE {
  VALUES ?c { wd:Q948 wd:Q79 wd:Q262 wd:Q1028 wd:Q1025 wd:Q1016 wd:Q851 wd:Q878 wd:Q817 wd:Q846 wd:Q842 wd:Q805 wd:Q796 wd:Q858 wd:Q822 wd:Q810 wd:Q219060 wd:Q1049 wd:Q977 wd:Q1045 wd:Q970 }
  ?item wdt:P27 ?c.
  ?c rdfs:label ?countryAr. FILTER(LANG(?countryAr)="ar")
  ?item wdt:P106 ?occ. ?occ rdfs:label ?groupAr. FILTER(LANG(?groupAr)="ar")
  ?item rdfs:label ?ar. FILTER(LANG(?ar)="ar")
  OPTIONAL { ?item rdfs:label ?en. FILTER(LANG(?en)="en") }
  OPTIONAL { ?item wdt:P569 ?year. }
} LIMIT 4000""",
        ),
        (
            "arab_places",
            """SELECT DISTINCT ?item ?ar ?en ?countryAr ?groupAr WHERE {
  VALUES ?c { wd:Q948 wd:Q79 wd:Q262 wd:Q1028 wd:Q1025 wd:Q1016 wd:Q851 wd:Q878 wd:Q817 wd:Q846 wd:Q842 wd:Q805 wd:Q796 wd:Q858 wd:Q822 wd:Q810 wd:Q219060 wd:Q1049 wd:Q977 wd:Q1045 wd:Q970 }
  ?item wdt:P17 ?c.
  ?c rdfs:label ?countryAr. FILTER(LANG(?countryAr)="ar")
  ?item wdt:P31 ?g. ?g rdfs:label ?groupAr. FILTER(LANG(?groupAr)="ar")
  ?item rdfs:label ?ar. FILTER(LANG(?ar)="ar")
  OPTIONAL { ?item rdfs:label ?en. FILTER(LANG(?en)="en") }
} LIMIT 4000""",
        ),
    ],
}


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--only", nargs="*", help="Only fetch named datasets")
    args = parser.parse_args()

    targets = args.only if args.only else list(DATASETS.keys())
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = {
            pool.submit(fetch_dataset, name, DATASETS[name], args.force): name
            for name in targets
            if name in DATASETS
        }
        for fut in as_completed(futures):
            name = futures[fut]
            try:
                fut.result()
            except Exception as exc:
                print(f"[ERROR] {name}: {exc}", flush=True)


if __name__ == "__main__":
    main()
