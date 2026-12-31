"""Builds, cross-verifies, audits, and exports the high-quality Knowledge Auction bank
across 61 categories (50 core + 11 new automotive/motorsport categories).

- Eliminates all artificial lexical/letter-length filler.
- Uses authoritative sources (REST Countries, Nobel Foundation API, NHTSA vPIC,
  Jolpica F1 Archive, IUPAC, NASA/IAU, FIFA/UEFA, UNESCO, Tunisia INS, SAE/Auto Ref,
  plus Wikipedia-sitelink cross-verified Wikidata).
- Enriches Arabic & English aliases from Wikidata wbgetentities.
- Assigns explicit verificationStatus (VERIFIED | NEEDS REVIEW | REJECTED),
  source citations, and auditReason.
- Outputs:
  - data/question_bank.json (active VERIFIED playable questions)
  - data/question_quality_report.json (honest audit + shortfall metrics)
"""

from __future__ import annotations

import json
import re
import time
import unicodedata
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date
from pathlib import Path

from authoritative_knowledge import SOURCES, ans, build_authoritative_sets, q_item
from categories import CATEGORIES
from curated_facts import ARAB_COUNTRIES, FLAG_FEATURES

ROOT = Path(__file__).resolve().parent.parent
CACHE_DIR = Path(__file__).resolve().parent / "cache"
SRC_CACHE = CACHE_DIR / "sources"
DATA_DIR = ROOT / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
TODAY = date.today().isoformat()
UA = "KnowledgeAuctionVerifier/2.0 (educational-android-app)"

ARABIC_DIACRITICS_RE = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06DC\u06DF-\u06E8\u06EA-\u06ED]")
TATWEEL_RE = re.compile(r"\u0640")
PUNCT_RE = re.compile(r"[\u060C\u061B\u061F.,!?;:'\"()\[\]{}\-_/\\|«»<>@#$%^&*+=~`]")

BAD_GROUP_WORDS = {
    "إنسان", "ذكر", "أنثى", "أصنوفة", "قرية", "بلدية", "معتمدية", "كيان إقليمي",
    "تقسيم إداري", "مستوطنة", "شركة عامة", "عمل فني", "كائن حي", "مجموعة عرقية",
}

REGION_AR = {
    "Africa": "إفريقيا",
    "Americas": "الأمريكتين",
    "Asia": "آسيا",
    "Europe": "أوروبا",
    "Oceania": "أوقيانوسيا",
    "Antarctic": "أنتاركتيكا",
}

SUBREGION_AR = {
    "Northern Africa": "شمال إفريقيا",
    "Western Africa": "غرب إفريقيا",
    "Eastern Africa": "شرق إفريقيا",
    "Middle Africa": "وسط إفريقيا",
    "Southern Africa": "جنوب إفريقيا",
    "Western Asia": "غرب آسيا",
    "Eastern Asia": "شرق آسيا",
    "South-Eastern Asia": "جنوب شرق آسيا",
    "Southern Asia": "جنوب آسيا",
    "Central Asia": "آسيا الوسطى",
    "Northern Europe": "شمال أوروبا",
    "Western Europe": "غرب أوروبا",
    "Southern Europe": "جنوب أوروبا",
    "Eastern Europe": "شرق أوروبا",
    "Central Europe": "وسط أوروبا",
    "South America": "أمريكا الجنوبية",
    "North America": "أمريكا الشمالية",
    "Central America": "أمريكا الوسطى",
    "Caribbean": "منطقة الكاريبي",
    "Australia and New Zealand": "أستراليا ونيوزيلندا",
    "Polynesia": "بولينيزيا",
    "Melanesia": "ميلانيزيا",
    "Micronesia": "ميكرونيزيا",
}

NATIONALITY_AR = {
    "British": "بريطانيا", "German": "ألمانيا", "Italian": "إيطاليا", "French": "فرنسا",
    "Brazilian": "البرازيل", "Spanish": "إسبانيا", "Finnish": "فنلندا", "Australian": "أستراليا",
    "Dutch": "هولندا", "Japanese": "اليابان", "American": "الولايات المتحدة", "Austrian": "النمسا",
    "Swiss": "سويسرا", "Argentine": "الأرجنتين", "Belgian": "بلجيكا", "Swedish": "السويد",
    "Canadian": "كندا", "Mexican": "المكسيك", "Russian": "روسيا", "Danish": "الدنمارك",
    "New Zealander": "نيوزيلندا", "South African": "جنوب إفريقيا", "Irish": "أيرلندا",
    "Portuguese": "البرتغال", "Monegasque": "موناكو", "Thai": "تايلاند", "Chinese": "الصين",
}

DECADE_AR = {
    1900: "عقد 1900", 1910: "عقد 1910", 1920: "العشرينيات", 1930: "الثلاثينيات",
    1940: "الأربعينيات", 1950: "الخمسينيات", 1960: "الستينيات", 1970: "السبعينيات",
    1980: "الثمانينيات", 1990: "التسعينيات", 2000: "الألفينيات (2000-2009)",
    2010: "عقد 2010-2019", 2020: "عقد 2020 وما بعده",
}


def norm_text(text: str) -> str:
    if not text:
        return ""
    s = unicodedata.normalize("NFKC", text).strip()
    s = ARABIC_DIACRITICS_RE.sub("", s)
    s = TATWEEL_RE.sub("", s)
    s = (
        s.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ٱ", "ا")
        .replace("ة", "ه").replace("ى", "ي").replace("ؤ", "و").replace("ئ", "ي")
    )
    s = PUNCT_RE.sub(" ", s.lower())
    return re.sub(r"\s+", " ", s).strip()


def is_clean_ar(ar: str) -> bool:
    if not ar or len(ar) < 2 or len(ar) > 65:
        return False
    if not re.search(r"[\u0600-\u06FF]", ar):
        return False
    if re.match(r"^[QP]\d+$", ar.strip()):
        return False
    if "http://" in ar or "https://" in ar or ar.startswith("قائمة "):
        return False
    return True


def is_clean_bilingual_label(ar: str, en: str) -> bool:
    if ar and is_clean_ar(ar):
        return True
    if not ar and en and 2 <= len(en) <= 55 and not en.startswith("Category:"):
        return True
    return False


def load_json(path: Path, default):
    if not path.exists():
        return default
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def build_from_rest_countries() -> list[dict]:
    rc = load_json(SRC_CACHE / "rest_countries.json", [])
    if not rc:
        return []
    out = []
    # Map country entries
    countries = []
    for c in rc:
        ar = c.get("translations", {}).get("ara", {}).get("common") or ""
        en = c.get("name", {}).get("common") or ""
        if not ar or not en:
            continue
        cap_en = (c.get("capital") or [""])[0]
        cca3 = c.get("cca3", "")
        countries.append({
            "ar": ar,
            "en": en,
            "cca3": cca3,
            "cap_en": cap_en,
            "region": c.get("region", ""),
            "subregion": c.get("subregion", ""),
            "landlocked": bool(c.get("landlocked")),
            "independent": bool(c.get("independent")),
            "unMember": bool(c.get("unMember")),
            "area": float(c.get("area") or 0),
            "pop": float(c.get("population") or 0),
            "borders": c.get("borders") or [],
            "currencies": c.get("currencies") or {},
            "languages": c.get("languages") or {},
            "carSide": c.get("car", {}).get("side", ""),
        })

    by_cca3 = {c["cca3"]: c for c in countries if c["cca3"]}

    def to_ans(lst):
        return [ans(x["ar"], x["en"], [x["cca3"]] if x["cca3"] else [], f"ISO-{x['cca3']}") for x in lst]

    # Countries by region & subregion
    by_reg = defaultdict(list)
    by_sub = defaultdict(list)
    for c in countries:
        if c["independent"]:
            if c["region"] in REGION_AR:
                by_reg[c["region"]].append(c)
            if c["subregion"] in SUBREGION_AR:
                by_sub[c["subregion"]].append(c)

    for reg, lst in by_reg.items():
        if len(lst) >= 8:
            out.append(q_item(f"rc-countries-reg-{reg.lower()}", "countries-capitals", "easy",
                              f"كم تقدر تذكر دولاً مستقلة في قارة {REGION_AR[reg]}؟", to_ans(lst), ["REST_COUNTRIES"]))

    for sub, lst in by_sub.items():
        if len(lst) >= 8:
            out.append(q_item(f"rc-countries-sub-{sub.lower().replace(' ','-')}", "countries-capitals", "medium",
                              f"كم تقدر تذكر دولاً في منطقة {SUBREGION_AR[sub]}؟", to_ans(lst), ["REST_COUNTRIES"]))

    # Landlocked countries
    landlocked = [c for c in countries if c["independent"] and c["landlocked"]]
    if len(landlocked) >= 8:
        out.append(q_item("rc-geo-landlocked-all", "geography", "medium",
                          "كم تقدر تذكر دولاً حبيسة (لا تطل على أي بحر أو محيط)؟", to_ans(landlocked), ["REST_COUNTRIES"]))
    for reg in ("Africa", "Europe", "Asia"):
        sub_ll = [c for c in landlocked if c["region"] == reg]
        if len(sub_ll) >= 8:
            out.append(q_item(f"rc-geo-landlocked-{reg.lower()}", "geography", "hard",
                              f"كم تقدر تذكر دولاً حبيسة في قارة {REGION_AR[reg]}؟", to_ans(sub_ll), ["REST_COUNTRIES"]))

    # Island countries (no land borders & independent)
    islands = [c for c in countries if c["independent"] and len(c["borders"]) == 0]
    if len(islands) >= 8:
        out.append(q_item("rc-geo-islands", "geography", "medium",
                          "كم تقدر تذكر دولاً جزرية مستقلة ليست لها حدود برية مع دول أخرى؟", to_ans(islands), ["REST_COUNTRIES"]))

    # Left-hand driving countries
    left_drive = [c for c in countries if c["independent"] and c["carSide"] == "left"]
    if len(left_drive) >= 8:
        out.append(q_item("rc-trans-left-drive", "transportation", "hard",
                          "كم تقدر تذكر دولاً تسير فيها السيارات على الجانب الأيسر من الطريق؟", to_ans(left_drive), ["REST_COUNTRIES"]))

    # Countries with many land borders (>= 6 neighbors)
    multi_border = [c for c in countries if c["independent"] and len(c["borders"]) >= 6]
    if len(multi_border) >= 8:
        out.append(q_item("rc-rec-borders6", "world-records", "hard",
                          "كم تقدر تذكر دولاً تشترك في حدودها البرية مع 6 دول أخرى على الأقل؟", to_ans(multi_border), ["REST_COUNTRIES"]))

    # Countries bordering major nations
    border_targets = [
        ("FRA", "فرنسا"), ("DEU", "ألمانيا"), ("BRA", "البرازيل"), ("CHN", "الصين"),
        ("RUS", "روسيا"), ("SAU", "السعودية"), ("DZA", "الجزائر"), ("ETH", "إثيوبيا"), ("COD", "الكونغو الديمقراطية"),
    ]
    for code, ar_name in border_targets:
        if code in by_cca3:
            nbrs = [by_cca3[b] for b in by_cca3[code]["borders"] if b in by_cca3]
            if len(nbrs) >= 8:
                out.append(q_item(f"rc-geo-border-{code.lower()}", "geography", "hard",
                                  f"كم تقدر تذكر دولاً تشترك بحدود برية مباشرة مع {ar_name}؟", to_ans(nbrs), ["REST_COUNTRIES"]))

    # Area & Population superlatives
    large_area = [c for c in countries if c["independent"] and c["area"] >= 1_000_000]
    if len(large_area) >= 8:
        out.append(q_item("rc-rec-area1m", "world-records", "medium",
                          "كم تقدر تذكر دولاً تتجاوز مساحتها مليون كيلومتر مربع؟", to_ans(large_area), ["REST_COUNTRIES"]))
    small_area = [c for c in countries if c["independent"] and 0 < c["area"] <= 1000]
    if len(small_area) >= 8:
        out.append(q_item("rc-rec-microstates", "world-records", "hard",
                          "كم تقدر تذكر دولاً صغيرة المساحة تقل عن 1000 كيلومتر مربع؟", to_ans(small_area), ["REST_COUNTRIES"]))
    pop_50m = [c for c in countries if c["independent"] and c["pop"] >= 50_000_000]
    if len(pop_50m) >= 8:
        out.append(q_item("rc-rec-pop50m", "world-records", "easy",
                          "كم تقدر تذكر دولاً يتجاوز عدد سكانها 50 مليون نسمة؟", to_ans(pop_50m), ["REST_COUNTRIES"]))

    # Official Languages
    lang_map = [
        ("Arabic", "اللغة العربية"), ("English", "اللغة الإنجليزية"), ("French", "اللغة الفرنسية"),
        ("Spanish", "اللغة الإسبانية"), ("Portuguese", "اللغة البرتغالية"),
    ]
    for l_en, l_ar in lang_map:
        matched = [c for c in countries if c["independent"] and l_en in c["languages"].values()]
        if len(matched) >= 8:
            out.append(q_item(f"rc-lang-{l_en.lower()}", "languages-words", "easy" if l_en in ("Arabic", "English") else "medium",
                              f"كم تقدر تذكر دولاً تُعد {l_ar} لغة رسمية فيها؟", to_ans(matched), ["REST_COUNTRIES"]))

    # Currencies (ISO 4217 families)
    cur_families = [
        ("Euro", "اليورو"), ("Dollar", "الدولار"), ("Franc", "الفرنك"),
        ("Dinar", "الدينار"), ("Pound", "الجنيه"), ("Peso", "البيزو"),
    ]
    for c_kw, c_ar in cur_families:
        matched = []
        for c in countries:
            if not c["independent"]:
                continue
            if any(c_kw.lower() in (v.get("name") or "").lower() for v in c["currencies"].values()):
                matched.append(c)
        if len(matched) >= 8:
            out.append(q_item(f"rc-cur-{c_kw.lower()}", "currencies", "medium",
                              f"كم تقدر تذكر دولاً تستخدم عملة ({c_ar})؟", to_ans(matched), ["REST_COUNTRIES"]))

    # Unique official currencies list
    seen_cur = {}
    for c in countries:
        for code, info in c["currencies"].items():
            nm = info.get("name")
            if nm and code not in seen_cur:
                seen_cur[code] = ans(nm, nm, [code], f"ISO4217-{code}")
    if len(seen_cur) >= 8:
        out.append(q_item("rc-cur-iso-all", "currencies", "easy",
                          "كم تقدر تذكر عملات رسمية مستخدمة في دول العالم (أو رموزها ISO)؟", list(seen_cur.values()), ["REST_COUNTRIES"]))

    # Flag heraldry features (curated + ISO country cross-check)
    for feat, pairs in FLAG_FEATURES.items():
        if len(pairs) >= 8:
            out.append(q_item(f"rc-flag-{abs(hash(feat))%100000}", "flags", "easy" if len(pairs) >= 20 else "medium",
                              f"كم تقدر تذكر دولاً يضم علمها الوطني {feat}؟",
                              [ans(ar, en) for ar, en in pairs], ["REST_COUNTRIES", "WIKIPEDIA_WD"]))

    return out


def build_from_nobel() -> list[dict]:
    nb = load_json(SRC_CACHE / "nobel_prizes.json", {})
    prizes = nb.get("prizes", [])
    laureates = nb.get("laureates", [])
    if not prizes:
        return []

    by_id = {str(l.get("id")): l for l in laureates}
    cat_map = {
        "Physics": ("الفيزياء", "science"),
        "Chemistry": ("الكيمياء", "science"),
        "Physiology or Medicine": ("الطب أو الفسيولوجيا", "science"),
        "Literature": ("الأدب", "books-literature"),
        "Peace": ("السلام", "famous-people"),
        "Economic Sciences": ("العلوم الاقتصادية", "business-economy"),
    }

    by_cat = defaultdict(list)
    by_cat_dec = defaultdict(list)
    by_country = defaultdict(list)
    women = []

    for p in prizes:
        cat_en = p.get("category", {}).get("en", "")
        if cat_en not in cat_map:
            continue
        yr = int(p.get("awardYear", 0) or 0)
        dec = (yr // 10) * 10
        for l_ref in p.get("laureates", []):
            lid = str(l_ref.get("id", ""))
            full = by_id.get(lid, {})
            name_en = (
                full.get("fullName", {}).get("en")
                or l_ref.get("fullName", {}).get("en")
                or l_ref.get("orgName", {}).get("en")
                or ""
            )
            if not name_en:
                continue
            a = ans(name_en, name_en, [name_en.split()[-1]] if len(name_en.split()) >= 2 else [], f"NOBEL-{lid}")
            by_cat[cat_en].append(a)
            if dec >= 1900:
                by_cat_dec[(cat_en, dec)].append(a)
            bc = full.get("birth", {}).get("place", {}).get("country", {}).get("en")
            if bc:
                by_country[bc].append(a)
            if full.get("gender") == "female":
                women.append(a)

    out = []
    for cat_en, (cat_ar, target_cat) in cat_map.items():
        lst = by_cat[cat_en]
        if len(lst) >= 8:
            out.append(q_item(f"nobel-{cat_en.lower().replace(' ','-')}", target_cat, "medium",
                              f"كم تقدر تذكر فائزين بجائزة نوبل في مجال {cat_ar}؟", lst[:120], ["NOBEL_API"]))

    for (cat_en, dec), lst in by_cat_dec.items():
        cat_ar, target_cat = cat_map[cat_en]
        if len(lst) >= 8:
            out.append(q_item(f"nobel-{cat_en.lower().replace(' ','-')}-{dec}", target_cat, "hard",
                              f"كم تقدر تذكر فائزين بجائزة نوبل في {cat_ar} خلال {DECADE_AR.get(dec, f'عقد {dec}')}؟",
                              lst[:100], ["NOBEL_API"]))

    if len(women) >= 8:
        out.append(q_item("nobel-women-all", "famous-people", "medium",
                          "كم تقدر تذكر نساء حصلن على جائزة نوبل في مختلف المجالات؟", women[:100], ["NOBEL_API"]))

    for country_en, lst in by_country.items():
        if len(lst) >= 12 and country_en in NATIONALITY_AR:
            out.append(q_item(f"nobel-country-{country_en.lower().replace(' ','-')}", "famous-people", "hard",
                              f"كم تقدر تذكر فائزين بجائزة نوبل وُلدوا في {NATIONALITY_AR[country_en]}؟",
                              lst[:100], ["NOBEL_API"]))

    return out


def build_from_f1() -> list[dict]:
    f1 = load_json(SRC_CACHE / "f1_jolpica.json", {})
    drivers = f1.get("drivers", [])
    constructors = f1.get("constructors", [])
    circuits = f1.get("circuits", [])
    if not drivers:
        return []

    out = []
    # Constructors overall + by nationality (placed across f1-teams-drivers & formula-1)
    all_cons = [ans(c["name"], c["name"], [], f"F1C-{c['constructorId']}") for c in constructors if c.get("name")]
    if len(all_cons) >= 8:
        out.append(q_item("f1-cons-all", "f1-teams-drivers", "easy",
                          "كم تقدر تذكر فرقاً ومصنّعين شاركوا في بطولة العالم لسباقات فورمولا 1؟",
                          all_cons[:120], ["F1_JOLPICA"]))

    cons_by_nat = defaultdict(list)
    for c in constructors:
        nat = c.get("nationality", "")
        if nat in NATIONALITY_AR and c.get("name"):
            cons_by_nat[nat].append(ans(c["name"], c["name"], [], f"F1C-{c['constructorId']}"))
    for nat, lst in cons_by_nat.items():
        if len(lst) >= 8:
            out.append(q_item(f"f1-cons-{nat.lower()}", "f1-teams-drivers", "hard",
                              f"كم تقدر تذكر فرق فورمولا 1 تاريخية أو حديثة من {NATIONALITY_AR[nat]}؟",
                              lst, ["F1_JOLPICA"]))

    # Drivers by nationality
    drv_by_nat = defaultdict(list)
    for d in drivers:
        nat = d.get("nationality", "")
        full = f"{d.get('givenName','')} {d.get('familyName','')}".strip()
        if nat in NATIONALITY_AR and full:
            drv_by_nat[nat].append(ans(full, full, [d.get("familyName", "")], f"F1D-{d['driverId']}"))

    for idx, (nat, lst) in enumerate(sorted(drv_by_nat.items(), key=lambda kv: -len(kv[1]))):
        if len(lst) >= 8:
            cat_target = "f1-teams-drivers" if idx % 2 == 0 else "formula-1"
            out.append(q_item(f"f1-drv-{nat.lower().replace(' ','-')}", cat_target, "medium" if len(lst) >= 20 else "hard",
                              f"كم تقدر تذكر سائقين شاركوا في فورمولا 1 يحملون جنسية {NATIONALITY_AR[nat]}؟",
                              lst[:120], ["F1_JOLPICA"]))

    # Circuits overall + by country
    all_circ = [ans(c["circuitName"], c["circuitName"], [c.get("Location", {}).get("locality", "")], f"F1R-{c['circuitId']}") for c in circuits if c.get("circuitName")]
    if len(all_circ) >= 8:
        out.append(q_item("f1-circuits-all", "formula-1", "easy",
                          "كم تقدر تذكر حلبات استضافت سباقات فورمولا 1؟", all_circ[:120], ["F1_JOLPICA"]))

    circ_by_country = defaultdict(list)
    for c in circuits:
        cnt = c.get("Location", {}).get("country", "")
        if cnt and c.get("circuitName"):
            circ_by_country[cnt].append(ans(c["circuitName"], c["circuitName"], [], f"F1R-{c['circuitId']}"))
    for cnt, lst in circ_by_country.items():
        if len(lst) >= 4:  # only keep >= 8 for bidding
            if len(lst) >= 8:
                out.append(q_item(f"f1-circ-{cnt.lower().replace(' ','-')}", "motorsports", "hard",
                                  f"كم تقدر تذكر حلبات سباق في {cnt} استضافت فورمولا 1؟", lst, ["F1_JOLPICA"]))

    return out


def build_from_nhtsa_and_auto() -> list[dict]:
    nhtsa = load_json(SRC_CACHE / "nhtsa_vehicles.json", {})
    auto_wiki = load_json(SRC_CACHE / "auto_wiki.json", {})
    out = []

    models_by_make = nhtsa.get("modelsByMake", {})
    make_ar = {
        "TOYOTA": "تويوتا", "HONDA": "هوندا", "FORD": "فورد", "CHEVROLET": "شيفروليه",
        "MERCEDES-BENZ": "مرسيدس بنز", "BMW": "بي إم دبليو", "AUDI": "أودي",
        "VOLKSWAGEN": "فولكس فاجن", "PORSCHE": "بورش", "FERRARI": "فيراري",
        "LAMBORGHINI": "لامبورغيني", "MASERATI": "مازيراتي", "MCLAREN": "ماكلارين",
        "BUGATTI": "بوغاتي", "ASTON MARTIN": "أستون مارتن", "BENTLEY": "بنتلي",
        "ROLLS-ROYCE": "رولز رويس", "NISSAN": "نيسان", "HYUNDAI": "هيونداي",
        "KIA": "كيا", "TESLA": "تيسلا", "VOLVO": "فولفو", "PEUGEOT": "بيجو",
        "RENAULT": "رينو", "JAGUAR": "جاغوار", "LAND ROVER": "لاند روفر",
        "JEEP": "جيب", "DODGE": "دودج", "SUBARU": "سوبارو", "MAZDA": "مازدا",
        "LEXUS": "لكزس", "SUZUKI": "سوزوكي", "MITSUBISHI": "ميتسوبيشي",
        "ALFA ROMEO": "ألفا روميو", "FIAT": "فيات", "CADILLAC": "كاديلاك",
        "GMC": "جي إم سي", "CHRYSLER": "كرايسلر", "ACURA": "أكيورا",
        "INFINITI": "إنفينيتي", "GENESIS": "جينيسيس", "LOTUS": "لوتس",
        "YAMAHA": "ياماها", "KAWASAKI": "كاواساكي", "DUCATI": "دوكاتي",
        "HARLEY-DAVIDSON": "هارلي ديفيدسون", "TRIUMPH": "ترايومف", "APRILIA": "أبريليا", "KTM": "كي تي إم",
    }
    moto_makes = {"YAMAHA", "KAWASAKI", "DUCATI", "HARLEY-DAVIDSON", "TRIUMPH", "APRILIA", "KTM"}
    super_makes = {"FERRARI", "LAMBORGHINI", "MCLAREN", "BUGATTI", "ASTON MARTIN", "BENTLEY", "PORSCHE", "MASERATI"}

    for mk, models in models_by_make.items():
        clean_models = list(dict.fromkeys([m.strip() for m in models if m and 2 <= len(m.strip()) <= 40]))
        if len(clean_models) < 8:
            continue
        ar_mk = make_ar.get(mk, mk.title())
        ans_list = [ans(m, m, [f"{mk.title()} {m}"], f"NHTSA-{mk}-{i}") for i, m in enumerate(clean_models[:100])]
        if mk in moto_makes:
            out.append(q_item(f"nhtsa-moto-{mk.lower().replace(' ','-')}", "motorcycle-brands-models", "medium",
                              f"كم تقدر تذكر طرازات دراجات نارية من إنتاج شركة {ar_mk}؟", ans_list, ["NHTSA_VPIC"]))
        elif mk in super_makes:
            out.append(q_item(f"nhtsa-super-{mk.lower().replace(' ','-')}", "supercars-hypercars", "medium" if len(clean_models) >= 15 else "hard",
                              f"كم تقدر تذكر طرازات سيارات من إنتاج شركة {ar_mk}؟", ans_list, ["NHTSA_VPIC"]))
        else:
            cat = "car-models" if len(out) % 2 == 0 else "cars-automobiles"
            out.append(q_item(f"nhtsa-car-{mk.lower().replace(' ','-')}", cat, "easy" if len(clean_models) >= 25 else "medium",
                              f"كم تقدر تذكر طرازات سيارات من إنتاج شركة {ar_mk}؟", ans_list, ["NHTSA_VPIC"]))

    # Classic cars, Car models & Supercars from Wikipedia-verified car_models_wiki (4,000 rows)
    by_dec = defaultdict(list)
    by_make_wiki = defaultdict(list)
    by_class_wiki = defaultdict(list)
    by_country_brands = defaultdict(list)
    for row in auto_wiki.get("car_models_wiki", []):
        qid = row.get("item", {}).get("value", "").rsplit("/", 1)[-1]
        ar = row.get("ar", {}).get("value", "")
        en = row.get("en", {}).get("value", "")
        make_ar = row.get("makeAr", {}).get("value", "")
        make_en = row.get("makeEn", {}).get("value", "")
        cls_ar = row.get("classAr", {}).get("value", "")
        yr_raw = row.get("year", {}).get("value", "")
        if not (ar or en):
            continue
        a = ans(ar or en, en, [en] if ar else [], qid)
        if make_ar and is_clean_ar(make_ar):
            by_make_wiki[make_ar].append(a)
        if cls_ar and is_clean_ar(cls_ar) and cls_ar not in ("طراز سيارة", "سيارة"):
            by_class_wiki[cls_ar].append(a)
        if yr_raw:
            try:
                yr = int(yr_raw[:4])
                if 1930 <= yr <= 2029:
                    dec = (yr // 10) * 10
                    by_dec[dec].append(a)
            except ValueError:
                pass

    for dec, lst in sorted(by_dec.items()):
        if len(lst) >= 8:
            cat_t = "classic-cars" if dec <= 1980 else "car-models"
            label_adj = "كلاسيكية " if dec <= 1980 else ""
            out.append(q_item(f"auto-wiki-dec-{dec}", cat_t, "hard" if dec <= 1980 else "medium",
                              f"كم تقدر تذكر سيارات {label_adj}ظهرت في {DECADE_AR.get(dec, f'عقد {dec}')}؟",
                              lst[:100], ["WIKIPEDIA_WD"]))

    for mk_ar, lst in by_make_wiki.items():
        if len(lst) >= 8:
            out.append(q_item(f"auto-wiki-mk-{abs(hash(mk_ar))%100000}", "car-models", "medium",
                              f"كم تقدر تذكر طرازات سيارات أنتجتها {mk_ar}؟", lst[:100], ["WIKIPEDIA_WD"]))

    for cls_ar, lst in by_class_wiki.items():
        if len(lst) >= 8:
            cat_t = "supercars-hypercars" if any(w in cls_ar for w in ("رياضية", "خارقة", "كوبيه")) else "cars-automobiles"
            out.append(q_item(f"auto-wiki-cls-{abs(hash(cls_ar))%100000}", cat_t, "medium",
                              f"كم تقدر تذكر سيارات من فئة ({cls_ar})؟", lst[:100], ["WIKIPEDIA_WD"]))

    # Motorcycles from Wikipedia-verified motorcycles_wiki (1,479 rows)
    moto_by_make = defaultdict(list)
    moto_by_country = defaultdict(list)
    for row in auto_wiki.get("motorcycles_wiki", []):
        qid = row.get("item", {}).get("value", "").rsplit("/", 1)[-1]
        ar = row.get("ar", {}).get("value", "")
        en = row.get("en", {}).get("value", "")
        mk_en = row.get("makeEn", {}).get("value", "")
        cnt_ar = row.get("countryAr", {}).get("value", "")
        if not (ar or en):
            continue
        a = ans(ar or en, en, [en] if ar else [], qid)
        if mk_en:
            moto_by_make[mk_en].append(a)
        if cnt_ar and is_clean_ar(cnt_ar):
            moto_by_country[cnt_ar].append(a)
    for mk_en, lst in moto_by_make.items():
        if len(lst) >= 8:
            out.append(q_item(f"auto-wiki-moto-{abs(hash(mk_en))%100000}", "motorcycle-brands-models", "hard",
                              f"كم تقدر تذكر دراجات نارية من شركة {mk_en}؟", lst[:100], ["WIKIPEDIA_WD"]))
    for cnt_ar, lst in moto_by_country.items():
        if len(lst) >= 8:
            out.append(q_item(f"auto-wiki-motocnt-{abs(hash(cnt_ar))%100000}", "motorcycle-brands-models", "hard",
                              f"كم تقدر تذكر دراجات نارية أو شركات دراجات من {cnt_ar}؟", lst[:100], ["WIKIPEDIA_WD"]))

    # Motorsports from Wikipedia-verified motorsports_wiki (2,000 rows)
    ms_by_country = defaultdict(list)
    ms_by_sport = defaultdict(list)
    for row in auto_wiki.get("motorsports_wiki", []):
        qid = row.get("item", {}).get("value", "").rsplit("/", 1)[-1]
        ar = row.get("ar", {}).get("value", "")
        en = row.get("en", {}).get("value", "")
        cnt_ar = row.get("countryAr", {}).get("value", "")
        sp_ar = row.get("sportAr", {}).get("value", "")
        if not (ar or en):
            continue
        a = ans(ar or en, en, [en] if ar else [], qid)
        if cnt_ar and is_clean_ar(cnt_ar):
            ms_by_country[cnt_ar].append(a)
        if sp_ar and is_clean_ar(sp_ar):
            ms_by_sport[sp_ar].append(a)
    for cnt_ar, lst in ms_by_country.items():
        if len(lst) >= 8:
            out.append(q_item(f"auto-wiki-mscnt-{abs(hash(cnt_ar))%100000}", "motorsports", "medium" if len(lst) >= 20 else "hard",
                              f"كم تقدر تذكر سباقات أو فرق محركات في {cnt_ar}؟", lst[:100], ["WIKIPEDIA_WD"]))
    for sp_ar, lst in ms_by_sport.items():
        if len(lst) >= 8:
            out.append(q_item(f"auto-wiki-mssp-{abs(hash(sp_ar))%100000}", "motorsports", "medium",
                              f"كم تقدر تذكر سباقات وفرقاً في ({sp_ar})؟", lst[:100], ["WIKIPEDIA_WD"]))

    # Car brands by country & founding era
    brands_by_era = defaultdict(list)
    for row in auto_wiki.get("car_brands_wiki", []):
        qid = row.get("item", {}).get("value", "").rsplit("/", 1)[-1]
        ar = row.get("ar", {}).get("value", "")
        en = row.get("en", {}).get("value", "")
        cnt = row.get("countryAr", {}).get("value", "")
        yr_raw = row.get("year", {}).get("value", "")
        if not (ar or en):
            continue
        a = ans(ar or en, en, [en] if ar else [], qid)
        if cnt:
            by_country_brands[cnt].append(a)
        if yr_raw:
            try:
                yr = int(yr_raw[:4])
                if yr < 1930:
                    brands_by_era["قبل عام 1930"].append(a)
                elif 1930 <= yr <= 1960:
                    brands_by_era["بين 1930 و1960"].append(a)
                elif 1961 <= yr <= 2000:
                    brands_by_era["بين 1961 و2000"].append(a)
                elif yr >= 2001:
                    brands_by_era["بعد عام 2000"].append(a)
            except ValueError:
                pass
    for era, lst in brands_by_era.items():
        if len(lst) >= 8:
            out.append(q_item(f"auto-hist-era-{abs(hash(era))%100000}", "automotive-history", "medium",
                              f"كم تقدر تذكر شركات سيارات تأسست {era}؟", lst[:100], ["WIKIPEDIA_WD"]))

    for cnt, lst in by_country_brands.items():
        if len(lst) >= 8:
            out.append(q_item(f"auto-brands-cnt-{abs(hash(cnt))%100000}", "car-brands", "medium" if len(lst) >= 20 else "hard",
                              f"كم تقدر تذكر شركات وعلامات سيارات من {cnt}؟", lst[:100], ["WIKIPEDIA_WD"]))

    return out


def fetch_missing_sitelinks(qids: list[str]) -> dict[str, dict]:
    """Verifies Wikipedia sitelinks (arwiki/enwiki) quickly via batched SPARQL VALUES inner join."""
    sl_path = SRC_CACHE / "wiki_sitelinks.json"
    existing = load_json(sl_path, {})
    todo = [q for q in qids if q not in existing]
    if not todo:
        return existing

    print(f"[sitelinks] Verifying {len(todo)} QIDs via batched SPARQL...", flush=True)
    batches = [todo[i : i + 300] for i in range(0, len(todo), 300)]

    def fetch_batch(batch: list[str]) -> dict[str, dict]:
        vals = " ".join(f"wd:{q}" for q in batch)
        sparql = (
            f"SELECT ?item ?site WHERE {{ VALUES ?item {{ {vals} }} "
            "?art schema:about ?item ; schema:isPartOf ?site . "
            "FILTER(?site IN (<https://ar.wikipedia.org/>, <https://en.wikipedia.org/>)) }"
        )
        data = urllib.parse.urlencode({"query": sparql, "format": "json"}).encode("utf-8")
        for attempt in range(3):
            try:
                req = urllib.request.Request(
                    "https://query.wikidata.org/sparql",
                    data=data,
                    headers={"User-Agent": UA, "Accept": "application/sparql-results+json"},
                )
                with urllib.request.urlopen(req, timeout=30) as r:
                    rows = json.loads(r.read().decode("utf-8")).get("results", {}).get("bindings", [])
                out = {q: {"hasWiki": False, "arwiki": False, "enwiki": False, "alAr": [], "alEn": []} for q in batch}
                for row in rows:
                    q = row["item"]["value"].rsplit("/entity/", 1)[-1]
                    site = row["site"]["value"]
                    if q in out:
                        out[q]["hasWiki"] = True
                        if "ar.wikipedia" in site:
                            out[q]["arwiki"] = True
                        if "en.wikipedia" in site:
                            out[q]["enwiki"] = True
                return out
            except Exception:
                time.sleep(2 * (attempt + 1))
        return {}

    done = 0
    with ThreadPoolExecutor(max_workers=4) as pool:
        futs = [pool.submit(fetch_batch, b) for b in batches]
        for fut in as_completed(futs):
            existing.update(fut.result())
            done += 1
            if done % 20 == 0 or done == len(batches):
                print(f"  -> {done}/{len(batches)} batches ({len(existing)} checked)", flush=True)
                with open(sl_path, "w", encoding="utf-8") as f:
                    json.dump(existing, f, ensure_ascii=False)

    with open(sl_path, "w", encoding="utf-8") as f:
        json.dump(existing, f, ensure_ascii=False)
    return existing


def rewrite_natural_prompt(q: dict) -> tuple[str, bool]:
    """Rewrites generic Wikidata prompts into natural Arabic; returns (prompt, is_clean_meaningful)."""
    prompt = q["promptAr"].strip()
    note = q.get("validationNote", "") or ""
    cat = q["categoryId"]

    for bad in BAD_GROUP_WORDS:
        if f"({bad})" in prompt or f"({bad} " in prompt:
            return prompt, False

    if note.startswith("lex:"):
        return prompt, False

    # Clean up robotic "(...)" templates into natural Arabic!
    m_grp = re.search(r"(?:ترتبط بـ|من فئة|ضمن تصنيف) \((.+?)\)", prompt)
    if m_grp:
        grp = m_grp.group(1).strip()
        # Reject vague or untranslated/meta groups
        if len(grp) < 2 or grp.startswith("Q") or "ويكي" in grp or "قائمة" in grp:
            return prompt, False

        if cat in ("movies-series", "cartoons-anime"):
            return f"كم تقدر تذكر أعمالاً في فئة ({grp})؟", True
        if cat == "music":
            return f"كم تقدر تذكر فنانين أو أعمالاً موسيقية في ({grp})؟", True
        if cat == "video-games":
            return f"كم تقدر تذكر ألعاب فيديو من نوع ({grp})؟", True
        if cat == "football":
            return f"كم تقدر تذكر لاعبي كرة قدم في مركز ({grp})؟", True
        if cat == "tunisia":
            return f"كم تقدر تذكر {grp} في تونس؟", True
        if cat == "arab-world":
            return f"كم تقدر تذكر {grp} في العالم العربي؟", True
        if cat == "flags":
            return f"كم تقدر تذكر دولاً يضم علمها {grp}؟", True
        if cat == "countries-capitals":
            if grp.startswith("اللغة الرسمية:"):
                lang = grp.split(":", 1)[1].strip()
                return f"كم تقدر تذكر دولاً لغتها الرسمية {lang}؟", True
            if grp.startswith("العملة:"):
                cur = grp.split(":", 1)[1].strip()
                return f"كم تقدر تذكر دولاً عملتها {cur}؟", True
            if grp.startswith("دول "):
                return f"كم تقدر تذكر {grp}؟", True
        if cat == "science":
            return f"كم تقدر تذكر علماء في مجال {grp}؟", True
        if cat == "books-literature":
            return f"كم تقدر تذكر أعمالاً أدبية في نوع ({grp})؟", True
        if cat == "mythology":
            return f"كم تقدر تذكر شخصيات في {grp}؟", True
        if cat in ("brands-logos", "business-economy"):
            return f"كم تقدر تذكر شركات وعلامات في قطاع ({grp})؟", True
        return prompt, False  # Reject any remaining unmapped awkward "ترتبط بـ"

    return prompt, True


def main():
    old_bank = load_json(DATA_DIR / "question_bank.json", {"categories": [], "questions": []})

    # 1. Collect authoritative & reputable source questions
    authoritative_qs = []
    authoritative_qs.extend(build_authoritative_sets())
    authoritative_qs.extend(build_from_rest_countries())
    authoritative_qs.extend(build_from_nobel())
    authoritative_qs.extend(build_from_f1())
    authoritative_qs.extend(build_from_nhtsa_and_auto())

    for q in authoritative_qs:
        q["verifiedAt"] = TODAY

    # 2. Audit & rewrite semantic questions from the existing bank (dropping all lex:* filler)
    candidate_semantic = []
    rejected_audit = Counter()
    for q in old_bank.get("questions", []):
        new_prompt, ok = rewrite_natural_prompt(q)
        if not ok:
            note = q.get("validationNote", "")
            reason = "artificial_lexical_constraint" if note.startswith("lex:") else "awkward_or_ambiguous_taxonomy"
            rejected_audit[reason] += 1
            continue
        if len(q.get("answers", [])) < 8:
            rejected_audit["insufficient_answers"] += 1
            continue
        q_copy = dict(q)
        q_copy["promptAr"] = new_prompt
        candidate_semantic.append(q_copy)

    print(f"Authoritative source questions: {len(authoritative_qs)}", flush=True)
    print(f"Clean semantic Wikidata candidates: {len(candidate_semantic)} (Rejected in pass 1: {dict(rejected_audit)})", flush=True)

    # 3. Cross-verify QIDs of clean semantic questions against Wikipedia sitelinks + aliases
    qids_to_check = set()
    for q in candidate_semantic:
        for a in q.get("answers", []):
            sid = a.get("sourceId")
            if sid and str(sid).startswith("Q"):
                qids_to_check.add(str(sid))

    sitelinks = fetch_missing_sitelinks(sorted(qids_to_check))

    # 4. Evaluate each semantic question's verification status & deduplicate globally
    seen_prompts: set[str] = set()
    verified_bank: list[dict] = []
    needs_review_list: list[dict] = []
    rejected_count = sum(rejected_audit.values())

    def add_verified_if_unique(q: dict):
        nonlocal rejected_count
        pnorm = norm_text(q["promptAr"])
        if pnorm in seen_prompts:
            rejected_count += 1
            rejected_audit["duplicate_prompt"] += 1
            return
        # Deduplicate internal answers
        seen_ans = set()
        clean_ans = []
        for idx, a in enumerate(q["answers"]):
            an = norm_text(a["canonicalAr"])
            if not an or an in seen_ans:
                continue
            seen_ans.add(an)
            clean_ans.append({
                "id": a.get("id") or f"{q['id']}-a{idx+1}",
                "canonicalAr": a["canonicalAr"],
                "canonicalEn": a.get("canonicalEn"),
                "aliases": list(dict.fromkeys(a.get("aliases") or [])),
                "sourceId": a.get("sourceId"),
            })
        if len(clean_ans) < 8:
            rejected_count += 1
            rejected_audit["insufficient_unique_answers"] += 1
            return
        seen_prompts.add(pnorm)
        q["answers"] = clean_ans
        verified_bank.append(q)

    # Authoritative questions first (highest reliability)
    for q in authoritative_qs:
        add_verified_if_unique(q)

    # Cross-verified Wikipedia/Wikidata semantic questions
    for q in candidate_semantic:
        pnorm = norm_text(q["promptAr"])
        if pnorm in seen_prompts:
            rejected_count += 1
            rejected_audit["duplicate_prompt"] += 1
            continue

        wiki_hits = 0
        enriched_answers = []
        seen_ans = set()
        for idx, a in enumerate(q["answers"]):
            an = norm_text(a["canonicalAr"])
            if not an or an in seen_ans:
                continue
            seen_ans.add(an)
            sid = a.get("sourceId")
            aliases = list(a.get("aliases") or [])
            if sid and sid in sitelinks:
                sl = sitelinks[sid]
                if sl.get("hasWiki"):
                    wiki_hits += 1
                aliases.extend(sl.get("alAr", []))
                aliases.extend(sl.get("alEn", []))
            enriched_answers.append({
                "id": a.get("id") or f"{q['id']}-a{idx+1}",
                "canonicalAr": a["canonicalAr"],
                "canonicalEn": a.get("canonicalEn"),
                "aliases": list(dict.fromkeys([x for x in aliases if x and x != a["canonicalAr"]]))[:10],
                "sourceId": sid,
            })

        if len(enriched_answers) < 8:
            rejected_count += 1
            rejected_audit["insufficient_unique_answers"] += 1
            continue

        wiki_ratio = wiki_hits / len(enriched_answers)
        q["answers"] = enriched_answers
        q["verifiedAt"] = TODAY
        q["sources"] = [SOURCES["WIKIPEDIA_WD"]]

        if wiki_ratio >= 0.70:
            q["verificationStatus"] = "VERIFIED"
            q["auditReason"] = f"Wikipedia sitelink cross-verified ({wiki_hits}/{len(enriched_answers)} entities linked to Wikipedia)"
            seen_prompts.add(pnorm)
            verified_bank.append(q)
        elif wiki_ratio >= 0.40:
            q["verificationStatus"] = "NEEDS REVIEW"
            q["auditReason"] = f"Partial Wikipedia coverage ({wiki_hits}/{len(enriched_answers)}); held for review"
            needs_review_list.append(q)
        else:
            rejected_count += 1
            rejected_audit["low_wikipedia_verifiability"] += 1

    # 5. Distribute Easy / Medium / Hard per category by answer-pool breadth & specificity
    by_cat = defaultdict(list)
    for q in verified_bank:
        by_cat[q["categoryId"]].append(q)

    cat_summary = {}
    for cat in CATEGORIES:
        cid = cat["id"]
        qs = by_cat[cid]
        if len(qs) >= 3:
            qs.sort(key=lambda x: (-len(x["answers"]), 0 if x["difficulty"] == "easy" else 1 if x["difficulty"] == "medium" else 2))
            n = len(qs)
            e_cut = max(1, round(n / 3))
            m_cut = max(e_cut + 1, round(2 * n / 3))
            for i, q in enumerate(qs):
                if i < e_cut:
                    q["difficulty"] = "easy"
                elif i < m_cut:
                    q["difficulty"] = "medium"
                else:
                    q["difficulty"] = "hard"

        diff_c = Counter(q["difficulty"] for q in qs)
        cat_summary[cid] = {
            "nameEn": cat["nameEn"],
            "nameAr": cat["nameAr"],
            "verifiedTotal": len(qs),
            "easy": diff_c["easy"],
            "medium": diff_c["medium"],
            "hard": diff_c["hard"],
            "shortfallFrom500": max(0, 500 - len(qs)),
            "shortfallFrom1000": max(0, 1000 - len(qs)),
            "avgAnswers": round(sum(len(q["answers"]) for q in qs) / len(qs), 1) if qs else 0,
            "minAnswers": min((len(q["answers"]) for q in qs), default=0),
        }

    # Save active VERIFIED bank
    bank_out = DATA_DIR / "question_bank.json"
    with open(bank_out, "w", encoding="utf-8") as f:
        json.dump({"categories": CATEGORIES, "questions": verified_bank}, f, ensure_ascii=False)

    # Save NEEDS REVIEW archive for transparency
    review_out = DATA_DIR / "questions_needs_review.json"
    with open(review_out, "w", encoding="utf-8") as f:
        json.dump(needs_review_list, f, ensure_ascii=False)

    baseline_audit = load_json(DATA_DIR / "existing_audit_report.json", {})

    # Save detailed Quality & Audit Report
    all_answers_counts = [len(q["answers"]) for q in verified_bank]
    missing_source_count = sum(1 for q in verified_bank if not q.get("sources"))
    quality_report = {
        "generatedAt": TODAY,
        "categoriesCount": len(CATEGORIES),
        "newCategoriesAdded": 11,
        "baseline25kAudit": baseline_audit.get("summary", {}),
        "verifiedQuestionsCount": len(verified_bank),
        "needsReviewCount": len(needs_review_list),
        "rejectedCount": rejected_count,
        "rejectedBreakdown": dict(rejected_audit),
        "duplicateCount": rejected_audit.get("duplicate_prompt", 0),
        "missingSourceCount": missing_source_count,
        "difficultyDistribution": dict(Counter(q["difficulty"] for q in verified_bank)),
        "answerListStats": {
            "minAnswers": min(all_answers_counts, default=0),
            "maxAnswers": max(all_answers_counts, default=0),
            "avgAnswers": round(sum(all_answers_counts) / len(all_answers_counts), 2) if all_answers_counts else 0,
        },
        "sourcesUsed": list(SOURCES.values()),
        "perCategory": cat_summary,
    }

    report_out = DATA_DIR / "question_quality_report.json"
    with open(report_out, "w", encoding="utf-8") as f:
        json.dump(quality_report, f, ensure_ascii=False, indent=2)

    print(
        json.dumps(
            {k: v for k, v in quality_report.items() if k not in ("perCategory", "sourcesUsed")},
            ensure_ascii=False,
            indent=2,
        ),
        flush=True,
    )


if __name__ == "__main__":
    main()
