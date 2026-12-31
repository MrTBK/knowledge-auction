"""Fetches targeted regional Wikipedia-cross-checked entities from Wikidata SPARQL
to fill underrepresented regions (Africa, South America, Oceania, non-US North America,
South/SE Asia) without redundant slow permutations.
"""

from __future__ import annotations

import csv
import io
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

SRC_CACHE = Path(__file__).resolve().parent / "cache" / "sources"
SRC_CACHE.mkdir(parents=True, exist_ok=True)
OUT_PATH = SRC_CACHE / "global_wikidata.json"
ENDPOINT = "https://query.wikidata.org/sparql"
UA = "KnowledgeAuctionGlobal/2.4 (educational-android-app)"

COUNTRY_AR = {
    "Q1033": "نيجيريا", "Q114": "كينيا", "Q258": "جنوب إفريقيا", "Q115": "إثيوبيا",
    "Q117": "غانا", "Q1041": "السنغال", "Q1008": "ساحل العاج", "Q1009": "الكاميرون",
    "Q924": "تنزانيا", "Q912": "مالي", "Q954": "زيمبابوي", "Q1036": "أوغندا",
    "Q916": "أنغولا", "Q1030": "ناميبيا", "Q963": "بوتسوانا", "Q1019": "مدغشقر",
    "Q1029": "موزمبيق", "Q953": "زامبيا", "Q1037": "رواندا", "Q974": "الكونغو الديمقراطية",
    "Q155": "البرازيل", "Q414": "الأرجنتين", "Q739": "كولومبيا", "Q298": "تشيلي",
    "Q419": "بيرو", "Q717": "فنزويلا", "Q736": "الإكوادور", "Q77": "أوروغواي",
    "Q733": "باراغواي", "Q750": "بوليفيا",
    "Q408": "أستراليا", "Q664": "نيوزيلندا", "Q691": "بابوا غينيا الجديدة",
    "Q712": "فيجي", "Q683": "ساموا", "Q678": "تونغا", "Q686": "فانواتو",
    "Q16": "كندا", "Q96": "المكسيك", "Q241": "كوبا", "Q766": "جامايكا",
    "Q786": "جمهورية الدومينيكان", "Q800": "كوستاريكا", "Q804": "بنما",
    "Q668": "الهند", "Q252": "إندونيسيا", "Q869": "تايلاند", "Q881": "فيتنام",
    "Q833": "ماليزيا", "Q928": "الفلبين", "Q843": "باكستان", "Q902": "بنغلاديش",
}

AFR_VALS = "wd:Q1033 wd:Q114 wd:Q258 wd:Q115 wd:Q117 wd:Q1041 wd:Q1008 wd:Q1009 wd:Q924 wd:Q912 wd:Q954 wd:Q1036 wd:Q916 wd:Q974 wd:Q1019"
SAM_VALS = "wd:Q155 wd:Q414 wd:Q739 wd:Q298 wd:Q419 wd:Q717 wd:Q736 wd:Q77 wd:Q733 wd:Q750"
OCE_VALS = "wd:Q408 wd:Q664 wd:Q691 wd:Q712 wd:Q683 wd:Q678 wd:Q686"
NA_EX_US = "wd:Q16 wd:Q96 wd:Q241 wd:Q766 wd:Q786 wd:Q800 wd:Q804"
SASIA_VALS = "wd:Q668 wd:Q252 wd:Q869 wd:Q881 wd:Q833 wd:Q928 wd:Q843 wd:Q902"

FOCUSED_QUERIES = [
    ("Africa::rivers_mountains", "Africa", "rivers_mountains_parks", f"""SELECT DISTINCT ?item ?ar ?c WHERE {{
      VALUES ?c {{ {AFR_VALS} }}
      {{ ?item wdt:P31 wd:Q4022 }} UNION {{ ?item wdt:P31 wd:Q8502 }} UNION {{ ?item wdt:P31 wd:Q23397 }} UNION {{ ?item wdt:P31 wd:Q46169 }}
      ?item wdt:P17 ?c .
      ?item rdfs:label ?ar. FILTER(LANG(?ar)="ar")
    }} LIMIT 1200"""),
    ("Africa::writers_artists", "Africa", "writers_artists", f"""SELECT DISTINCT ?item ?ar ?c WHERE {{
      VALUES ?c {{ {AFR_VALS} }}
      {{ ?item wdt:P106 wd:Q36180 }} UNION {{ ?item wdt:P106 wd:Q49757 }} UNION {{ ?item wdt:P106 wd:Q177220 }} UNION {{ ?item wdt:P106 wd:Q33999 }}
      ?item wdt:P27 ?c .
      ?item rdfs:label ?ar. FILTER(LANG(?ar)="ar")
    }} LIMIT 1200"""),
    ("South America::football_clubs", "South America", "football_clubs", f"""SELECT DISTINCT ?item ?ar ?c WHERE {{
      VALUES ?c {{ {SAM_VALS} }}
      ?item wdt:P17 ?c ; wdt:P31 wd:Q476028 .
      ?item rdfs:label ?ar. FILTER(LANG(?ar)="ar")
    }} LIMIT 1200"""),
    ("South America::football_players", "South America", "football_players", f"""SELECT DISTINCT ?item ?ar ?c WHERE {{
      VALUES ?c {{ {SAM_VALS} }}
      ?item wdt:P27 ?c ; wdt:P106 wd:Q937857 .
      ?item rdfs:label ?ar. FILTER(LANG(?ar)="ar")
    }} LIMIT 1500"""),
    ("South America::rivers_mountains", "South America", "rivers_mountains_parks", f"""SELECT DISTINCT ?item ?ar ?c WHERE {{
      VALUES ?c {{ {SAM_VALS} }}
      {{ ?item wdt:P31 wd:Q4022 }} UNION {{ ?item wdt:P31 wd:Q8502 }} UNION {{ ?item wdt:P31 wd:Q46169 }}
      ?item wdt:P17 ?c .
      ?item rdfs:label ?ar. FILTER(LANG(?ar)="ar")
    }} LIMIT 1200"""),
    ("South America::writers_artists", "South America", "writers_artists", f"""SELECT DISTINCT ?item ?ar ?c WHERE {{
      VALUES ?c {{ {SAM_VALS} }}
      {{ ?item wdt:P106 wd:Q36180 }} UNION {{ ?item wdt:P106 wd:Q49757 }} UNION {{ ?item wdt:P106 wd:Q177220 }} UNION {{ ?item wdt:P106 wd:Q33999 }}
      ?item wdt:P27 ?c .
      ?item rdfs:label ?ar. FILTER(LANG(?ar)="ar")
    }} LIMIT 1200"""),
    ("Oceania::places_geo", "Oceania", "places_geo", f"""SELECT DISTINCT ?item ?ar ?c WHERE {{
      VALUES ?c {{ {OCE_VALS} }}
      {{ ?item wdt:P31/wdt:P279? wd:Q515 }} UNION {{ ?item wdt:P31 wd:Q4022 }} UNION {{ ?item wdt:P31 wd:Q8502 }} UNION {{ ?item wdt:P31 wd:Q23442 }} UNION {{ ?item wdt:P31 wd:Q46169 }}
      ?item wdt:P17 ?c .
      ?item rdfs:label ?ar. FILTER(LANG(?ar)="ar")
    }} LIMIT 1200"""),
    ("Oceania::culture_sports", "Oceania", "culture_sports", f"""SELECT DISTINCT ?item ?ar ?c WHERE {{
      VALUES ?c {{ {OCE_VALS} }}
      {{ ?item wdt:P106 wd:Q33999 }} UNION {{ ?item wdt:P106 wd:Q177220 }} UNION {{ ?item wdt:P106 wd:Q36180 }} UNION {{ ?item wdt:P106 wd:Q937857 }} UNION {{ ?item wdt:P106 wd:Q10833314 }}
      ?item wdt:P27 ?c .
      ?item rdfs:label ?ar. FILTER(LANG(?ar)="ar")
    }} LIMIT 1200"""),
    ("North America::canada_mexico_places", "North America", "cities_parks", f"""SELECT DISTINCT ?item ?ar ?c WHERE {{
      VALUES ?c {{ {NA_EX_US} }}
      {{ ?item wdt:P31 wd:Q515 }} UNION {{ ?item wdt:P31 wd:Q4022 }} UNION {{ ?item wdt:P31 wd:Q8502 }} UNION {{ ?item wdt:P31 wd:Q46169 }}
      ?item wdt:P17 ?c .
      ?item rdfs:label ?ar. FILTER(LANG(?ar)="ar")
    }} LIMIT 1200"""),
    ("North America::canada_mexico_culture", "North America", "culture_sports", f"""SELECT DISTINCT ?item ?ar ?c WHERE {{
      VALUES ?c {{ {NA_EX_US} }}
      {{ ?item wdt:P106 wd:Q33999 }} UNION {{ ?item wdt:P106 wd:Q177220 }} UNION {{ ?item wdt:P106 wd:Q36180 }} UNION {{ ?item wdt:P106 wd:Q937857 }}
      ?item wdt:P27 ?c .
      ?item rdfs:label ?ar. FILTER(LANG(?ar)="ar")
    }} LIMIT 1200"""),
    ("Asia::south_se_places", "Asia", "cities_parks", f"""SELECT DISTINCT ?item ?ar ?c WHERE {{
      VALUES ?c {{ {SASIA_VALS} }}
      {{ ?item wdt:P31 wd:Q515 }} UNION {{ ?item wdt:P31 wd:Q4022 }} UNION {{ ?item wdt:P31 wd:Q8502 }} UNION {{ ?item wdt:P31 wd:Q23442 }}
      ?item wdt:P17 ?c .
      ?item rdfs:label ?ar. FILTER(LANG(?ar)="ar")
    }} LIMIT 1200"""),
    ("Asia::south_se_culture", "Asia", "writers_artists", f"""SELECT DISTINCT ?item ?ar ?c WHERE {{
      VALUES ?c {{ {SASIA_VALS} }}
      {{ ?item wdt:P106 wd:Q33999 }} UNION {{ ?item wdt:P106 wd:Q177220 }} UNION {{ ?item wdt:P106 wd:Q36180 }} UNION {{ ?item wdt:P106 wd:Q901 }}
      ?item wdt:P27 ?c .
      ?item rdfs:label ?ar. FILTER(LANG(?ar)="ar")
    }} LIMIT 1200"""),
]


def run_sparql_csv(query: str) -> list[dict]:
    data = urllib.parse.urlencode({"query": query}).encode("utf-8")
    for attempt in range(3):
        try:
            req = urllib.request.Request(
                ENDPOINT,
                data=data,
                headers={"User-Agent": UA, "Accept": "text/csv"},
            )
            with urllib.request.urlopen(req, timeout=38) as resp:
                text = resp.read().decode("utf-8", errors="replace")
                return list(csv.DictReader(io.StringIO(text)))
        except Exception as exc:
            time.sleep(2 * (attempt + 1))
            if attempt == 2:
                print(f"  [warn] {exc}", flush=True)
    return []


def main():
    existing = {}
    if OUT_PATH.exists():
        with open(OUT_PATH, "r", encoding="utf-8") as f:
            existing = json.load(f)

    # Prune empty keys so they get retried cleanly
    existing = {k: v for k, v in existing.items() if v}

    todo = [q for q in FOCUSED_QUERIES if q[0] not in existing]
    print(f"Focused global slices to fetch: {len(todo)} (cached: {len(existing)})", flush=True)

    for idx, (key, reg, theme, sparql) in enumerate(todo, 1):
        rows = run_sparql_csv(sparql)
        parsed = []
        seen = set()
        for r in rows:
            qid = (r.get("item") or "").rsplit("/entity/", 1)[-1].strip()
            ar = (r.get("ar") or "").strip()
            cq = (r.get("c") or "").rsplit("/entity/", 1)[-1].strip()
            if not qid or not ar or qid in seen or cq not in COUNTRY_AR:
                continue
            if ar.startswith("Q") and ar[1:].isdigit():
                continue
            seen.add(qid)
            parsed.append({
                "qid": qid,
                "ar": ar,
                "en": "",
                "countryAr": COUNTRY_AR[cq],
                "groupAr": "",
                "region": reg,
                "theme": theme,
            })
        existing[key] = parsed
        print(f"  [{idx}/{len(todo)}] {key}: {len(parsed)} rows", flush=True)
        with open(OUT_PATH, "w", encoding="utf-8") as f:
            json.dump(existing, f, ensure_ascii=False)
        time.sleep(0.5)

    tot = sum(len(v) for v in existing.values())
    print(f"Done. Total cached regional rows: {tot} -> {OUT_PATH}", flush=True)


if __name__ == "__main__":
    main()
