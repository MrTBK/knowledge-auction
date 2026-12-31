"""Fetches reputable institutional, government, sports, and Wikipedia-cross-checked sources.
Caches outputs locally in pipeline/cache/sources/.
"""

import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

SRC_CACHE = Path(__file__).resolve().parent / "cache" / "sources"
SRC_CACHE.mkdir(parents=True, exist_ok=True)
UA = "KnowledgeAuctionResearch/2.0 (educational-android-app)"


def fetch_json(url: str, timeout: int = 30) -> dict | list:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def save_cache(name: str, data) -> None:
    p = SRC_CACHE / f"{name}.json"
    with open(p, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)
    print(f"[saved] {name} -> {p.stat().st_size // 1024} KB", flush=True)


def fetch_rest_countries():
    data = fetch_json("https://raw.githubusercontent.com/mledoze/countries/master/countries.json")
    save_cache("rest_countries", data)


def fetch_nobel():
    prizes = fetch_json("https://api.nobelprize.org/2.1/nobelPrizes?limit=1000")
    laureates = fetch_json("https://api.nobelprize.org/2.1/laureates?limit=1000")
    save_cache("nobel_prizes", {"prizes": prizes.get("nobelPrizes", []), "laureates": laureates.get("laureates", [])})


def fetch_f1_jolpica():
    drivers = []
    for offset in (0, 100, 200, 300, 400, 500, 600, 700, 800):
        res = fetch_json(f"https://api.jolpi.ca/ergast/f1/drivers.json?limit=100&offset={offset}")
        batch = res.get("MRData", {}).get("DriverTable", {}).get("Drivers", [])
        if not batch:
            break
        drivers.extend(batch)
        time.sleep(0.25)

    constructors = []
    for offset in (0, 100, 200):
        res = fetch_json(f"https://api.jolpi.ca/ergast/f1/constructors.json?limit=100&offset={offset}")
        batch = res.get("MRData", {}).get("ConstructorTable", {}).get("Constructors", [])
        if not batch:
            break
        constructors.extend(batch)
        time.sleep(0.25)

    circuits = fetch_json("https://api.jolpi.ca/ergast/f1/circuits.json?limit=200").get("MRData", {}).get("CircuitTable", {}).get("Circuits", [])
    champions = []
    try:
        champions = fetch_json("https://api.jolpi.ca/ergast/f1/driverStandings/1.json?limit=100").get("MRData", {}).get("StandingsTable", {}).get("StandingsLists", [])
    except Exception as e:
        print(f"  F1 champions warn: {e}", flush=True)
    save_cache("f1_jolpica", {
        "drivers": drivers,
        "constructors": constructors,
        "circuits": circuits,
        "champions": champions,
    })


def fetch_nhtsa_vehicles():
    car_makes = fetch_json("https://vpic.nhtsa.dot.gov/api/vehicles/GetMakesForVehicleType/car?format=json").get("Results", [])
    moto_makes = fetch_json("https://vpic.nhtsa.dot.gov/api/vehicles/GetMakesForVehicleType/motorcycle?format=json").get("Results", [])
    major_makes = [
        "TOYOTA", "HONDA", "FORD", "CHEVROLET", "MERCEDES-BENZ", "BMW", "AUDI",
        "VOLKSWAGEN", "PORSCHE", "FERRARI", "LAMBORGHINI", "MASERATI", "MCLAREN",
        "BUGATTI", "ASTON MARTIN", "BENTLEY", "ROLLS-ROYCE", "NISSAN", "HYUNDAI",
        "KIA", "TESLA", "VOLVO", "PEUGEOT", "RENAULT", "JAGUAR", "LAND ROVER",
        "JEEP", "DODGE", "SUBARU", "MAZDA", "LEXUS", "SUZUKI", "MITSUBISHI",
        "ALFA ROMEO", "FIAT", "CADILLAC", "GMC", "CHRYSLER", "ACURA", "INFINITI",
        "GENESIS", "RIVIAN", "LUCID", "MINI", "LOTUS", "KOENIGSEGG", "PAGANI",
        "YAMAHA", "KAWASAKI", "DUCATI", "HARLEY-DAVIDSON", "TRIUMPH", "APRILIA", "KTM",
    ]
    models_by_make = {}
    for mk in major_makes:
        try:
            q = urllib.parse.quote(mk)
            res = fetch_json(f"https://vpic.nhtsa.dot.gov/api/vehicles/GetModelsForMake/{q}?format=json", timeout=15)
            models_by_make[mk] = [r["Model_Name"] for r in res.get("Results", []) if r.get("Model_Name")]
            time.sleep(0.1)
        except Exception as e:
            print(f"  NHTSA warn {mk}: {e}", flush=True)
    save_cache("nhtsa_vehicles", {
        "carMakes": car_makes,
        "motoMakes": moto_makes,
        "modelsByMake": models_by_make,
    })


def sparql_wiki_verified(query: str) -> list[dict]:
    url = "https://query.wikidata.org/sparql"
    data = urllib.parse.urlencode({"query": query, "format": "json"}).encode("utf-8")
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, data=data, headers={"User-Agent": UA, "Accept": "application/sparql-results+json"})
            with urllib.request.urlopen(req, timeout=45) as resp:
                return json.loads(resp.read().decode("utf-8")).get("results", {}).get("bindings", [])
        except Exception as e:
            print(f"  SPARQL retry {attempt+1}: {e}", flush=True)
            time.sleep(3 * (attempt + 1))
    return []


def fetch_wikidata_wikipedia_verified_auto():
    """Fetches automotive/motorsport/EV/motorcycle/engine entities that have verified Wikipedia sitelinks."""
    queries = {
        "car_models_wiki": """SELECT DISTINCT ?item ?ar ?en ?makeAr ?makeEn ?classAr ?year ?article WHERE {
  ?item wdt:P31 wd:Q3231690.
  ?article schema:about ?item ; schema:isPartOf <https://en.wikipedia.org/> .
  OPTIONAL { ?item rdfs:label ?ar. FILTER(LANG(?ar)="ar") }
  ?item rdfs:label ?en. FILTER(LANG(?en)="en")
  OPTIONAL { ?item wdt:P176 ?m. OPTIONAL { ?m rdfs:label ?makeAr. FILTER(LANG(?makeAr)="ar") } ?m rdfs:label ?makeEn. FILTER(LANG(?makeEn)="en") }
  OPTIONAL { ?item wdt:P279 ?cls. ?cls rdfs:label ?classAr. FILTER(LANG(?classAr)="ar") }
  OPTIONAL { ?item wdt:P571 ?year. }
} LIMIT 4000""",
        "car_brands_wiki": """SELECT DISTINCT ?item ?ar ?en ?countryAr ?year ?article WHERE {
  ?item wdt:P31 wd:Q786820.
  ?article schema:about ?item ; schema:isPartOf <https://en.wikipedia.org/> .
  OPTIONAL { ?item rdfs:label ?ar. FILTER(LANG(?ar)="ar") }
  ?item rdfs:label ?en. FILTER(LANG(?en)="en")
  OPTIONAL { ?item wdt:P17 ?c. ?c rdfs:label ?countryAr. FILTER(LANG(?countryAr)="ar") }
  OPTIONAL { ?item wdt:P571 ?year. }
} LIMIT 2000""",
        "ev_wiki": """SELECT DISTINCT ?item ?ar ?en ?makeEn ?year ?article WHERE {
  { ?item wdt:P31/wdt:P279* wd:Q193692. } UNION { ?item wdt:P31 wd:Q13629441. }
  ?article schema:about ?item ; schema:isPartOf <https://en.wikipedia.org/> .
  OPTIONAL { ?item rdfs:label ?ar. FILTER(LANG(?ar)="ar") }
  ?item rdfs:label ?en. FILTER(LANG(?en)="en")
  OPTIONAL { ?item wdt:P176 ?m. ?m rdfs:label ?makeEn. FILTER(LANG(?makeEn)="en") }
  OPTIONAL { ?item wdt:P571 ?year. }
} LIMIT 1500""",
        "supercars_wiki": """SELECT DISTINCT ?item ?ar ?en ?makeEn ?year ?article WHERE {
  { ?item wdt:P31 wd:Q815674. } UNION { ?item wdt:P279 wd:Q815674. } UNION { ?item wdt:P31 wd:Q274586. }
  ?article schema:about ?item ; schema:isPartOf <https://en.wikipedia.org/> .
  OPTIONAL { ?item rdfs:label ?ar. FILTER(LANG(?ar)="ar") }
  ?item rdfs:label ?en. FILTER(LANG(?en)="en")
  OPTIONAL { ?item wdt:P176 ?m. ?m rdfs:label ?makeEn. FILTER(LANG(?makeEn)="en") }
  OPTIONAL { ?item wdt:P571 ?year. }
} LIMIT 1500""",
        "motorcycles_wiki": """SELECT DISTINCT ?item ?ar ?en ?makeEn ?countryAr ?article WHERE {
  { ?item wdt:P31 wd:Q34493. } UNION { ?item wdt:P31 wd:Q23866334. } UNION { ?item wdt:P31 wd:Q11940414. }
  ?article schema:about ?item ; schema:isPartOf <https://en.wikipedia.org/> .
  OPTIONAL { ?item rdfs:label ?ar. FILTER(LANG(?ar)="ar") }
  ?item rdfs:label ?en. FILTER(LANG(?en)="en")
  OPTIONAL { ?item wdt:P176 ?m. ?m rdfs:label ?makeEn. FILTER(LANG(?makeEn)="en") }
  OPTIONAL { ?item wdt:P17 ?c. ?c rdfs:label ?countryAr. FILTER(LANG(?countryAr)="ar") }
} LIMIT 2500""",
        "auto_parts_wiki": """SELECT DISTINCT ?item ?ar ?en ?article WHERE {
  { ?item wdt:P31/wdt:P279? wd:Q175263. } UNION { ?item wdt:P361 wd:Q1420. } UNION { ?item wdt:P279 wd:Q44167. }
  ?article schema:about ?item ; schema:isPartOf <https://ar.wikipedia.org/> .
  ?item rdfs:label ?ar. FILTER(LANG(?ar)="ar")
  OPTIONAL { ?item rdfs:label ?en. FILTER(LANG(?en)="en") }
} LIMIT 1500""",
        "motorsports_wiki": """SELECT DISTINCT ?item ?ar ?en ?countryAr ?sportAr ?article WHERE {
  { ?item wdt:P31 wd:Q18608583. } UNION { ?item wdt:P31 wd:Q5367. } UNION { ?item wdt:P31 wd:Q10497835. }
  ?article schema:about ?item ; schema:isPartOf <https://en.wikipedia.org/> .
  OPTIONAL { ?item rdfs:label ?ar. FILTER(LANG(?ar)="ar") }
  ?item rdfs:label ?en. FILTER(LANG(?en)="en")
  OPTIONAL { ?item wdt:P17 ?c. ?c rdfs:label ?countryAr. FILTER(LANG(?countryAr)="ar") }
  OPTIONAL { ?item wdt:P641 ?s. ?s rdfs:label ?sportAr. FILTER(LANG(?sportAr)="ar") }
} LIMIT 2000""",
    }
    out = {}
    for k, q in queries.items():
        print(f"[sparql-wiki] {k}...", flush=True)
        rows = sparql_wiki_verified(q)
        print(f"  -> {len(rows)} rows", flush=True)
        out[k] = rows
        time.sleep(0.5)
    save_cache("auto_wiki", out)


def main():
    fetch_rest_countries()
    fetch_nobel()
    fetch_f1_jolpica()
    fetch_nhtsa_vehicles()
    fetch_wikidata_wikipedia_verified_auto()


if __name__ == "__main__":
    main()
