"""Builds, cross-verifies, geographically rebalances, audits, and exports the worldwide
Knowledge Auction question bank across all 61 categories.

Core guarantees:
- Zero artificial lexical/letter-length filler (no lex:*).
- Worldwide geographic balance matching target regional shares:
  Africa 20%, Asia 20%, Europe 20%, North America 12%,
  South America 12%, Middle East & Arab World 10%, Oceania 6%.
- Tunisia & Arab World represented authentically (~10% overall, diffused across
  categories) without replacing US bias with Tunisia bias.
- Canonical country normalization (merges historical/official duplicates & English leaks).
- Explicit verificationStatus = VERIFIED, source citations, >= 8 distinct answers.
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
from curated_facts import ARAB_COUNTRIES, FLAG_FEATURES, RIDDLE_SETS, TUNISIA_GOVERNORATES
from geo_audit import REGION_SCOPED_CATEGORIES, TARGET_SHARES, audit_bank, build_geo_matchers
from global_curated_packs import build_global_curated_packs

ROOT = Path(__file__).resolve().parent.parent
CACHE_DIR = Path(__file__).resolve().parent / "cache"
SRC_CACHE = CACHE_DIR / "sources"
DATA_DIR = ROOT / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
TODAY = date.today().isoformat()
UA = "KnowledgeAuctionVerifier/3.0 (educational-android-app)"

ARABIC_DIACRITICS_RE = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06DC\u06DF-\u06E8\u06EA-\u06ED]")
TATWEEL_RE = re.compile(r"\u0640")
PUNCT_RE = re.compile(r"[\u060C\u061B\u061F.,!?;:'\"()\[\]{}\-_/\\|«»<>@#$%^&*+=~`]")

BAD_GROUP_WORDS = {
    "إنسان", "ذكر", "أنثى", "أصنوفة", "قرية", "بلدية", "معتمدية", "عمادة",
    "كرسي لقبي", "كيان إقليمي", "تقسيم إداري", "مستوطنة", "مستوطنة بشرية",
    "شركة عامة", "عمل فني", "كائن حي", "مجموعة عرقية", "منطقة سكنية",
}

BANNED_SPORTS_IN_MOTORSPORTS = {
    "كرة القدم", "كرة القدم الأمريكية", "كرة السلة", "البيسبول", "كرة القاعدة",
    "هوكي الجليد", "التنس", "الرغبي", "الكريكيت", "كرة الطائرة", "كرة اليد",
    "الغولف", "الملاكمة", "ألعاب القوى",
}

MOTORCYCLE_MAKE_AR = {
    "Yamaha Motor Company": "ياماها",
    "Suzuki Motor Corporation": "سوزوكي",
    "Honda": "هوندا",
    "Kawasaki Motors": "كاواساكي",
    "Ducati": "دوكاتي",
    "Triumph Motorcycles Ltd": "ترايومف",
    "Harley-Davidson": "هارلي ديفيدسون",
    "Vespa": "فيسبا",
    "Piaggio": "بياجيو",
    "BMW": "بي إم دبليو",
    "BMW Motorrad": "بي إم دبليو موتوراد",
    "Aprilia": "أبريليا",
    "KTM": "كي تي إم",
    "Royal Enfield": "رويال إنفيلد",
    "Norton Motorcycle Company": "نورتون",
    "Birmingham Small Arms Company": "بي إس إيه (BSA)",
    "Laverda": "لافيردا",
    "Velocette": "فيلوسيت",
    "Husqvarna": "هوسكفارنا",
    "Moto Guzzi": "موتو غوتزي",
    "MV Agusta": "إم في أغوستا",
    "Bajaj Auto": "باجاج",
    "Hero MotoCorp": "هيرو",
    "TVS Motor Company": "تي في إس",
}

REGION_AR = {
    "Africa": "إفريقيا",
    "Americas": "الأمريكتين",
    "Asia": "آسيا",
    "Europe": "أوروبا",
    "Oceania": "أوقيانوسيا",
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

CANON_COUNTRY_AR = {
    "USA": "الولايات المتحدة",
    "US": "الولايات المتحدة",
    "United States": "الولايات المتحدة",
    "الولايات المتحدة الأمريكية": "الولايات المتحدة",
    "أمريكا": "الولايات المتحدة",
    "المملكة المتحدة لبريطانيا العظمى وأيرلندا": "المملكة المتحدة",
    "مملكة بريطانيا العظمى": "المملكة المتحدة",
    "إنجلترا": "المملكة المتحدة",
    "أسكتلندا": "المملكة المتحدة",
    "إسكتلندا": "المملكة المتحدة",
    "ويلز": "المملكة المتحدة",
    "بريطانيا": "المملكة المتحدة",
    "جمهورية ألمانيا الاتحادية": "ألمانيا",
    "ألمانيا النازية": "ألمانيا",
    "جمهورية فايمار": "ألمانيا",
    "ألمانيا الغربية": "ألمانيا",
    "ألمانيا الشرقية": "ألمانيا",
    "مملكة بروسيا": "ألمانيا",
    "الإمبراطورية الألمانية": "ألمانيا",
    "الاتحاد السوفيتي": "روسيا",
    "الإمبراطورية الروسية": "روسيا",
    "جمهورية روسيا السوفيتية الاتحادية الاشتراكية": "روسيا",
    "جمهورية الصين الشعبية": "الصين",
    "الصين الإمبراطورية": "الصين",
    "الجمهورية التونسية": "تونس",
    "بايلك تونس": "تونس",
    "المملكة العربية السعودية": "السعودية",
    "الإمارات العربية المتحدة": "الإمارات",
    "جمهورية مصر العربية": "مصر",
    "الدولة العثمانية": "تركيا",
    "الإمبراطورية العثمانية": "تركيا",
    "UK": "المملكة المتحدة",
    "Brazil": "البرازيل",
    "Argentina": "الأرجنتين",
    "Australia": "أستراليا",
    "Canada": "كندا",
    "Mexico": "المكسيك",
    "Japan": "اليابان",
    "China": "الصين",
    "India": "الهند",
    "France": "فرنسا",
    "Germany": "ألمانيا",
    "Italy": "إيطاليا",
    "Spain": "إسبانيا",
    "Portugal": "البرتغال",
    "Netherlands": "هولندا",
    "Belgium": "بلجيكا",
    "Switzerland": "سويسرا",
    "Austria": "النمسا",
    "Sweden": "السويد",
    "South Africa": "جنوب إفريقيا",
    "Morocco": "المغرب",
    "Saudi Arabia": "السعودية",
    "UAE": "الإمارات",
    "United Arab Emirates": "الإمارات",
    "Qatar": "قطر",
    "Bahrain": "البحرين",
    "South Korea": "كوريا الجنوبية",
    "Singapore": "سنغافورة",
    "Malaysia": "ماليزيا",
    "Hungary": "المجر",
    "Russia": "روسيا",
}

NATIONALITY_AR = {
    "British": "المملكة المتحدة", "German": "ألمانيا", "Italian": "إيطاليا", "French": "فرنسا",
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


def canon_country(name: str) -> str:
    s = (name or "").strip()
    return CANON_COUNTRY_AR.get(s, s)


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


def load_json(path: Path, default):
    if not path.exists():
        return default
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_cache(name: str) -> list[dict]:
    return load_json(CACHE_DIR / f"{name}.json", [])


def build_from_rest_countries() -> list[dict]:
    rc = load_json(SRC_CACHE / "rest_countries.json", [])
    wd_countries = load_cache("countries")
    if not rc:
        return []

    # Map country AR -> Arabic capital name from Wikidata cache & curated Arab table
    cap_ar_by_en = {}
    for wc in wd_countries:
        en_c = (wc.get("en") or "").strip().lower()
        cap_ar = (wc.get("meta", {}).get("capitalAr") or "").strip()
        if en_c and cap_ar and is_clean_ar(cap_ar):
            cap_ar_by_en[en_c] = cap_ar
    for ac in ARAB_COUNTRIES:
        cap_ar_by_en[ac["en"].lower()] = ac["cap_ar"]

    extra_cap_ar = {
        "abuja": "أبوجا", "nairobi": "نيروبي", "pretoria": "بريتوريا", "addis ababa": "أديس أبابا",
        "accra": "أكرا", "dakar": "داكار", "yamoussoukro": "ياموسوكرو", "yaounde": "ياوندي",
        "yaoundé": "ياوندي", "dodoma": "دودوما", "bamako": "باماكو", "harare": "هراري",
        "kampala": "كامبالا", "luanda": "لواندا", "windhoek": "ويندهوك", "gaborone": "غابورون",
        "antananarivo": "أنتاناناريفو", "maputo": "مابوتو", "lusaka": "لوساكا", "kigali": "كيغالي",
        "kinshasa": "كينشاسا", "ouagadougou": "واغادوغو", "porto-novo": "بورتو نوفو", "lome": "لومي",
        "lomé": "لومي", "libreville": "ليبرفيل", "conakry": "كوناكري", "asmara": "أسمرة",
        "brasilia": "برازيليا", "brasília": "برازيليا", "buenos aires": "بوينس آيرس",
        "bogota": "بوغوتا", "bogotá": "بوغوتا", "santiago": "سانتياغو", "lima": "ليما",
        "caracas": "كاراكاس", "quito": "كيتو", "montevideo": "مونتيفيديو",
        "asuncion": "أسونسيون", "asunción": "أسونسيون", "sucre": "سوكري", "la paz": "لاباز",
        "ottawa": "أوتاوا", "mexico city": "مكسيكو سيتي", "havana": "هافانا", "kingston": "كينغستون",
        "santo domingo": "سانتو دومينغو", "san jose": "سان خوسيه", "san josé": "سان خوسيه",
        "panama city": "بنما سيتي", "guatemala city": "غواتيمالا سيتي", "washington, d.c.": "واشنطن",
        "canberra": "كانبرا", "wellington": "ويلينغتون", "port moresby": "بورت مورسبي",
        "suva": "سوفا", "apia": "أبيا", "nuku'alofa": "نوكو ألوفا", "port vila": "بورت فيلا",
        "honiara": "هونيارا", "tokyo": "طوكيو", "beijing": "بكين", "new delhi": "نيودلهي",
        "seoul": "سول", "jakarta": "جاكرتا", "bangkok": "بانكوك", "hanoi": "هانوي",
        "kuala lumpur": "كوالالمبور", "manila": "مانيلا", "islamabad": "إسلام آباد",
        "dhaka": "دكا", "tehran": "طهران", "ankara": "أنقرة", "astana": "أستانا",
        "tashkent": "طشقند", "kathmandu": "كاتماندو", "singapore": "سنغافورة",
        "paris": "باريس", "berlin": "برلين", "rome": "روما", "madrid": "مدريد",
        "london": "لندن", "lisbon": "لشبونة", "amsterdam": "أمستردام", "brussels": "بروكسل",
        "bern": "برن", "vienna": "فيينا", "stockholm": "ستوكهولم", "oslo": "أوسلو",
        "copenhagen": "كوبنهاغن", "helsinki": "هلسنكي", "warsaw": "وارسو", "athens": "أثينا",
        "dublin": "دبلن", "prague": "براغ", "budapest": "بودابست", "bucharest": "بوخارست",
        "kyiv": "كييف", "moscow": "موسكو",
    }

    out = []
    countries = []
    for c in rc:
        ar = c.get("translations", {}).get("ara", {}).get("common") or ""
        en = c.get("name", {}).get("common") or ""
        if not ar or not en:
            continue
        cap_en = (c.get("capital") or [""])[0]
        cap_ar = extra_cap_ar.get(cap_en.lower()) or cap_ar_by_en.get(en.lower()) or cap_en
        cca3 = c.get("cca3", "")
        countries.append({
            "ar": canon_country(ar),
            "en": en,
            "cca3": cca3,
            "cap_en": cap_en,
            "cap_ar": cap_ar,
            "region": c.get("region", ""),
            "subregion": c.get("subregion", ""),
            "landlocked": bool(c.get("landlocked")),
            "independent": bool(c.get("independent")),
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

    def to_cap_ans(lst):
        return [ans(x["cap_ar"], x["cap_en"], [x["ar"]], f"CAP-{x['cca3']}") for x in lst if x["cap_en"]]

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
            out.append(q_item(f"rc-capitals-reg-{reg.lower()}", "countries-capitals", "easy",
                              f"كم تقدر تذكر عواصم دول في قارة {REGION_AR[reg]}؟", to_cap_ans(lst), ["REST_COUNTRIES"]))

    for sub, lst in by_sub.items():
        if len(lst) >= 8:
            slug = sub.lower().replace(" ", "-")
            out.append(q_item(f"rc-countries-sub-{slug}", "countries-capitals", "medium",
                              f"كم تقدر تذكر دولاً في منطقة {SUBREGION_AR[sub]}؟", to_ans(lst), ["REST_COUNTRIES"]))
            out.append(q_item(f"rc-capitals-sub-{slug}", "countries-capitals", "medium",
                              f"كم تقدر تذكر عواصم دول في منطقة {SUBREGION_AR[sub]}؟", to_cap_ans(lst), ["REST_COUNTRIES"]))

    landlocked = [c for c in countries if c["independent"] and c["landlocked"]]
    if len(landlocked) >= 8:
        out.append(q_item("rc-geo-landlocked-all", "geography", "medium",
                          "كم تقدر تذكر دولاً حبيسة (لا تطل على أي بحر أو محيط)؟", to_ans(landlocked), ["REST_COUNTRIES"]))
    for reg in ("Africa", "Europe", "Asia"):
        sub_ll = [c for c in landlocked if c["region"] == reg]
        if len(sub_ll) >= 8:
            out.append(q_item(f"rc-geo-landlocked-{reg.lower()}", "geography", "hard",
                              f"كم تقدر تذكر دولاً حبيسة في قارة {REGION_AR[reg]}؟", to_ans(sub_ll), ["REST_COUNTRIES"]))

    islands = [c for c in countries if c["independent"] and len(c["borders"]) == 0]
    if len(islands) >= 8:
        out.append(q_item("rc-geo-islands", "geography", "medium",
                          "كم تقدر تذكر دولاً جزرية مستقلة ليست لها حدود برية مع دول أخرى؟", to_ans(islands), ["REST_COUNTRIES"]))

    left_drive = [c for c in countries if c["independent"] and c["carSide"] == "left"]
    if len(left_drive) >= 8:
        out.append(q_item("rc-trans-left-drive", "transportation", "hard",
                          "كم تقدر تذكر دولاً تسير فيها السيارات على الجانب الأيسر من الطريق؟", to_ans(left_drive), ["REST_COUNTRIES"]))

    multi_border = [c for c in countries if c["independent"] and len(c["borders"]) >= 6]
    if len(multi_border) >= 8:
        out.append(q_item("rc-rec-borders6", "world-records", "hard",
                          "كم تقدر تذكر دولاً تشترك في حدودها البرية مع 6 دول أخرى على الأقل؟", to_ans(multi_border), ["REST_COUNTRIES"]))

    border_targets = [
        ("BRA", "البرازيل"), ("CHN", "الصين"), ("DZA", "الجزائر"), ("ETH", "إثيوبيا"),
        ("COD", "الكونغو الديمقراطية"), ("FRA", "فرنسا"), ("DEU", "ألمانيا"),
        ("RUS", "روسيا"), ("SAU", "السعودية"),
    ]
    for code, ar_name in border_targets:
        if code in by_cca3:
            nbrs = [by_cca3[b] for b in by_cca3[code]["borders"] if b in by_cca3]
            if len(nbrs) >= 8:
                out.append(q_item(f"rc-geo-border-{code.lower()}", "geography", "hard",
                                  f"كم تقدر تذكر دولاً تشترك بحدود برية مباشرة مع {ar_name}؟", to_ans(nbrs), ["REST_COUNTRIES"]))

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

    lang_map = [
        ("Arabic", "اللغة العربية"), ("English", "اللغة الإنجليزية"), ("French", "اللغة الفرنسية"),
        ("Spanish", "اللغة الإسبانية"), ("Portuguese", "اللغة البرتغالية"),
    ]
    for l_en, l_ar in lang_map:
        matched = [c for c in countries if c["independent"] and l_en in c["languages"].values()]
        if len(matched) >= 8:
            out.append(q_item(f"rc-lang-{l_en.lower()}", "languages-words", "easy" if l_en in ("Arabic", "English") else "medium",
                              f"كم تقدر تذكر دولاً تُعد {l_ar} لغة رسمية فيها؟", to_ans(matched), ["REST_COUNTRIES"]))

    cur_families = [
        ("Euro", "اليورو"), ("Dollar", "الدولار"), ("Franc", "الفرنك"),
        ("Dinar", "الدينار"), ("Pound", "الجنيه"), ("Peso", "البيزو"),
    ]
    for c_kw, c_ar in cur_families:
        matched = [c for c in countries if c["independent"] and any(c_kw.lower() in (v.get("name") or "").lower() for v in c["currencies"].values())]
        if len(matched) >= 8:
            out.append(q_item(f"rc-cur-{c_kw.lower()}", "currencies", "medium",
                              f"كم تقدر تذكر دولاً تستخدم عملة ({c_ar})؟", to_ans(matched), ["REST_COUNTRIES"]))

    seen_cur = {}
    for c in countries:
        for code, info in c["currencies"].items():
            nm = info.get("name")
            if nm and code not in seen_cur:
                seen_cur[code] = ans(nm, nm, [code], f"ISO4217-{code}")
    if len(seen_cur) >= 8:
        out.append(q_item("rc-cur-iso-all", "currencies", "easy",
                          "كم تقدر تذكر عملات رسمية مستخدمة في دول العالم (أو رموزها ISO)؟", list(seen_cur.values()), ["REST_COUNTRIES"]))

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
        if len(by_cat[cat_en]) >= 8:
            out.append(q_item(f"nobel-{cat_en.lower().replace(' ','-')}", target_cat, "medium",
                              f"كم تقدر تذكر فائزين بجائزة نوبل في مجال {cat_ar}؟", by_cat[cat_en][:120], ["NOBEL_API"]))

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

    all_circ = [ans(c["circuitName"], c["circuitName"], [c.get("Location", {}).get("locality", "")], f"F1R-{c['circuitId']}") for c in circuits if c.get("circuitName")]
    if len(all_circ) >= 8:
        out.append(q_item("f1-circuits-all", "formula-1", "easy",
                          "كم تقدر تذكر حلبات استضافت سباقات فورمولا 1؟", all_circ[:120], ["F1_JOLPICA"]))

    circ_by_country = defaultdict(list)
    for c in circuits:
        cnt = canon_country(c.get("Location", {}).get("country", ""))
        if cnt and is_clean_ar(cnt) and c.get("circuitName"):
            circ_by_country[cnt].append(ans(c["circuitName"], c["circuitName"], [], f"F1R-{c['circuitId']}"))
    for cnt, lst in circ_by_country.items():
        if len(lst) >= 8:
            out.append(q_item(f"f1-circ-{abs(hash(cnt))%100000}", "motorsports", "hard",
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
        "MINI": "ميني",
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

    by_dec = defaultdict(list)
    by_make_wiki = defaultdict(list)
    by_class_wiki = defaultdict(list)
    by_country_brands = defaultdict(list)
    for row in auto_wiki.get("car_models_wiki", []):
        qid = row.get("item", {}).get("value", "").rsplit("/", 1)[-1]
        ar = row.get("ar", {}).get("value", "")
        en = row.get("en", {}).get("value", "")
        make_ar_w = row.get("makeAr", {}).get("value", "")
        cls_ar = row.get("classAr", {}).get("value", "")
        yr_raw = row.get("year", {}).get("value", "")
        if not (ar or en):
            continue
        a = ans(ar or en, en, [en] if ar else [], qid)
        if make_ar_w and is_clean_ar(make_ar_w):
            by_make_wiki[make_ar_w].append(a)
        if cls_ar and is_clean_ar(cls_ar) and cls_ar not in ("طراز سيارة", "سيارة"):
            by_class_wiki[cls_ar].append(a)
        if yr_raw:
            try:
                yr = int(yr_raw[:4])
                if 1930 <= yr <= 2029:
                    by_dec[(yr // 10) * 10].append(a)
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
                              f"كم تقدر تذكر طرازات سيارات أنتجتها شركة {mk_ar}؟", lst[:100], ["WIKIPEDIA_WD"]))

    for cls_ar, lst in by_class_wiki.items():
        if len(lst) >= 8:
            cat_t = "supercars-hypercars" if any(w in cls_ar for w in ("رياضية", "خارقة", "كوبيه")) else "cars-automobiles"
            out.append(q_item(f"auto-wiki-cls-{abs(hash(cls_ar))%100000}", cat_t, "medium",
                              f"كم تقدر تذكر سيارات من فئة ({cls_ar})؟", lst[:100], ["WIKIPEDIA_WD"]))

    moto_by_make = defaultdict(list)
    moto_by_country = defaultdict(list)
    for row in auto_wiki.get("motorcycles_wiki", []):
        qid = row.get("item", {}).get("value", "").rsplit("/", 1)[-1]
        ar = row.get("ar", {}).get("value", "")
        en = row.get("en", {}).get("value", "")
        mk_en = row.get("makeEn", {}).get("value", "")
        cnt_ar = canon_country(row.get("countryAr", {}).get("value", ""))
        if not (ar or en):
            continue
        a = ans(ar or en, en, [en] if ar else [], qid)
        if mk_en and mk_en in MOTORCYCLE_MAKE_AR:
            moto_by_make[MOTORCYCLE_MAKE_AR[mk_en]].append(a)
        if cnt_ar and is_clean_ar(cnt_ar):
            moto_by_country[cnt_ar].append(a)
    for mk_ar, lst in moto_by_make.items():
        if len(lst) >= 8:
            out.append(q_item(f"auto-wiki-moto-{abs(hash(mk_ar))%100000}", "motorcycle-brands-models", "hard",
                              f"كم تقدر تذكر دراجات نارية من شركة {mk_ar}؟", lst[:100], ["WIKIPEDIA_WD"]))
    for cnt_ar, lst in moto_by_country.items():
        if len(lst) >= 8:
            out.append(q_item(f"auto-wiki-motocnt-{abs(hash(cnt_ar))%100000}", "motorcycle-brands-models", "hard",
                              f"كم تقدر تذكر دراجات نارية أو شركات دراجات من {cnt_ar}؟", lst[:100], ["WIKIPEDIA_WD"]))

    ms_by_country = defaultdict(list)
    for row in auto_wiki.get("motorsports_wiki", []):
        qid = row.get("item", {}).get("value", "").rsplit("/", 1)[-1]
        ar = row.get("ar", {}).get("value", "")
        en = row.get("en", {}).get("value", "")
        cnt_ar = canon_country(row.get("countryAr", {}).get("value", ""))
        sp_ar = row.get("sportAr", {}).get("value", "")
        if sp_ar and any(b in sp_ar for b in BANNED_SPORTS_IN_MOTORSPORTS):
            continue
        if sp_ar and not any(kw in sp_ar for kw in ("سيارات", "فورمولا", "رالي", "موتو", "محركات", "دراجات نارية", "كارتينغ", "تحمل", "ناسكار")):
            continue
        if not (ar or en):
            continue
        a = ans(ar or en, en, [en] if ar else [], qid)
        if cnt_ar and is_clean_ar(cnt_ar):
            ms_by_country[cnt_ar].append(a)
    for cnt_ar, lst in ms_by_country.items():
        if len(lst) >= 8:
            out.append(q_item(f"auto-wiki-mscnt-{abs(hash(cnt_ar))%100000}", "motorsports", "medium" if len(lst) >= 20 else "hard",
                              f"كم تقدر تذكر سباقات أو فرق محركات في {cnt_ar}؟", lst[:100], ["WIKIPEDIA_WD"]))

    brands_by_era = defaultdict(list)
    for row in auto_wiki.get("car_brands_wiki", []):
        qid = row.get("item", {}).get("value", "").rsplit("/", 1)[-1]
        ar = row.get("ar", {}).get("value", "")
        en = row.get("en", {}).get("value", "")
        cnt = canon_country(row.get("countryAr", {}).get("value", ""))
        yr_raw = row.get("year", {}).get("value", "")
        if not (ar or en):
            continue
        a = ans(ar or en, en, [en] if ar else [], qid)
        if cnt and is_clean_ar(cnt):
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
    """Verifies Wikipedia sitelinks (arwiki/enwiki) via batched SPARQL VALUES queries."""
    sl_path = SRC_CACHE / "wiki_sitelinks.json"
    existing = load_json(sl_path, {})
    todo = [q for q in qids if q not in existing]
    if not todo:
        return existing

    print(f"[sitelinks] Verifying {len(todo)} new QIDs via batched SPARQL...", flush=True)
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
    with ThreadPoolExecutor(max_workers=3) as pool:
        futs = [pool.submit(fetch_batch, b) for b in batches]
        for fut in as_completed(futs):
            existing.update(fut.result())
            done += 1
            if done % 10 == 0 or done == len(batches):
                print(f"  -> {done}/{len(batches)} batches ({len(existing)} checked)", flush=True)
                with open(sl_path, "w", encoding="utf-8") as f:
                    json.dump(existing, f, ensure_ascii=False)

    with open(sl_path, "w", encoding="utf-8") as f:
        json.dump(existing, f, ensure_ascii=False)
    return existing


def _ent(ar: str, en: str = "", qid: str = "", tags=None, groups=None, countries=None, continents=None, years=None, aliases=None) -> dict:
    return {
        "qid": qid,
        "ar": (ar or "").strip(),
        "en": (en or "").strip(),
        "tags": list(tags or []),
        "groups": [g.strip() for g in (groups or []) if g and g.strip()],
        "countries": [canon_country(c) for c in (countries or []) if c and c.strip()],
        "continents": [ct.strip() for ct in (continents or []) if ct and ct.strip()],
        "years": list(years or []),
        "aliases": list(aliases or []),
    }


def extract_global_semantic_candidates() -> list[dict]:
    """Harvests clean semantic Tier 1 & Tier 2 candidates directly from ALL local
    Wikidata caches PLUS newly fetched global_wikidata.json regional slices,
    without any artificial lexical filters or premature 500-cap truncation.
    """
    cities = load_cache("cities")
    food = load_cache("food")
    desserts = load_cache("desserts")
    drinks = load_cache("drinks") + load_cache("drinks_extra")
    cooking = load_cache("cooking")
    fclubs = load_cache("football_clubs")
    fplayers = load_cache("football_players")
    bball = load_cache("basketball")
    f1 = load_cache("formula1")
    tennis = load_cache("tennis")
    sports = load_cache("sports_olympics")
    history = load_cache("history")
    science = load_cache("science")
    geo = load_cache("geography")
    movies = load_cache("movies_series")
    anime = load_cache("cartoons_anime")
    music = load_cache("music")
    tech = load_cache("technology")
    animals = load_cache("animals") or load_cache("animals_simple")
    inventions = load_cache("inventions")
    famous = load_cache("famous_people")
    brands = load_cache("brands_business")
    vgames = load_cache("video_games")
    cars = load_cache("cars_transport")
    space = load_cache("space_astronomy")
    body = load_cache("human_body")
    nature = load_cache("nature_environment")
    math = load_cache("mathematics")
    lang_edu = load_cache("languages_education_professions")
    lang_ex = load_cache("languages_extra")
    books = load_cache("books_literature")
    art = load_cache("art_architecture_landmarks")
    fashion_tr = load_cache("fashion_traditions_mythology") + load_cache("mythology_extra")
    tunisia = load_cache("tunisia")
    arab = load_cache("arab_world")

    # Merge newly fetched regional Wikipedia-stratified slices into category pools
    gw = load_json(SRC_CACHE / "global_wikidata.json", {})
    gw_by_theme = defaultdict(list)
    for key, rows in gw.items():
        if not rows:
            continue
        reg, theme = key.split("::", 1)
        for r in rows:
            gw_by_theme[theme].append(_ent(
                r["ar"], r.get("en", ""), r["qid"],
                tags=[theme],
                countries=[r["countryAr"]],
                continents=[reg],
            ))

    def by_tag(rows, wanted: set[str]):
        return [r for r in rows if any(t in wanted for t in r.get("tags", []))]

    # Inject regional Wikidata rows cleanly by category
    cat_pools = {
        "food": (food + gw_by_theme["dishes"], {
            "dish": "أطباق طعام", "dishes": "أطباق طعام", "fruit": "فواكه", "vegetable": "خضروات",
            "spice": "توابل وبهارات", "cheese": "أنواع أجبان", "bread": "أنواع خبز ومخبوزات",
            "soup": "أنواع شوربة وحساء", "pasta": "أنواع معكرونة",
        }, "أطعمة ومأكولات"),
        "football": (fclubs + fplayers + gw_by_theme["football_clubs"] + gw_by_theme["football_players"], {
            "club": "أندية كرة قدم", "football_clubs": "أندية كرة قدم", "national_team": "منتخبات كرة قدم وطنية",
            "player": "لاعبي كرة قدم", "football_players": "لاعبي كرة قدم",
        }, "أندية ولاعبي كرة قدم"),
        "history": (history + gw_by_theme["battles"], {
            "empire": "إمبراطوريات ودولاً تاريخية", "battle": "معارك تاريخية", "battles": "معارك تاريخية",
            "war": "حروباً ونزاعات تاريخية", "treaty": "معاهدات واتفاقيات تاريخية",
            "monarch": "ملوكاً وأباطرة في التاريخ",
        }, "معارك وأحداث وشخصيات تاريخية"),
        "science": (science, {
            "element": "عناصر كيميائية", "scientist": "علماء وباحثين في العلوم",
            "unit": "وحدات قياس علمية", "mineral": "معادن وعناصر طبيعية", "instrument": "أجهزة وأدوات مخبرية",
        }, "علوم وعلماء"),
        "geography": (geo + cities + gw_by_theme["cities"] + gw_by_theme["rivers_mountains"] + gw_by_theme["rivers_mountains_parks"] + gw_by_theme["places_geo"], {
            "river": "أنهاراً", "mountain": "جبالاً", "lake": "بحيرات", "island": "جزراً",
            "desert": "صحارى", "sea": "بحاراً ومسطحات مائية", "volcano": "براكين",
            "waterfall": "شلالات", "capital": "عواصم دول", "big_city": "مدناً كبرى", "city": "مدناً",
            "cities": "مدناً", "cities_parks": "مدناً ومعالم جغرافية",
        }, "معالم ومدناً جغرافية"),
        "movies-series": (movies + gw_by_theme["films"], {
            "film": "أفلاماً سينمائية", "films": "أفلاماً سينمائية", "series": "مسلسلات تلفزيونية",
            "director": "مخرجي أفلام", "actor": "ممثلين وممثلات",
        }, "أعمالاً سينمائية وتلفزيونية"),
        "music": (music, {
            "instrument": "آلات موسيقية", "genre": "أنواعاً ومقامات موسيقية",
            "singer": "مغنين ومطربين", "band": "فرقاً موسيقية", "composer": "ملحنين ومؤلفين موسيقيين",
        }, "موسيقى وأغانٍ وفنانين"),
        "sports": (by_tag(sports, {"sport", "martial_art"}) + gw_by_theme["stadiums"] + gw_by_theme["culture_sports"], {
            "sport": "رياضات وألعاباً بدنية", "martial_art": "فنوناً قتالية",
            "stadiums": "ملاعب رياضية", "culture_sports": "شخصيات رياضية وفنية",
        }, "رياضات ومنافسات"),
        "technology": (tech, {
            "prog_lang": "لغات برمجة", "os": "أنظمة تشغيل", "software": "برامج وتطبيقات",
            "website": "مواقع ومنصات إنترنت", "social_net": "شبكات تواصل اجتماعي",
            "file_format": "صيغ ملفات رقمية", "tech_company": "شركات تكنولوجيا",
        }, "تقنيات وبرمجيات"),
        "animals": (animals, {
            "mammal_sub": "ثدييات", "bird_sub": "طيور", "dog_breed": "سلالات كلاب",
            "cat_breed": "سلالات قطط", "horse_breed": "سلالات خيول",
        }, "حيوانات"),
        "animals-of-the-world": (animals + by_tag(nature, {"park"}), {
            "mammal_sub": "ثدييات حول العالم", "bird_sub": "طيور حول العالم",
            "park": "محميات طبيعية للحيوانات", "animal_taxon": "كائنات وحيوانات برية",
        }, "حيوانات ومحميات حول العالم"),
        "inventions": (inventions, {
            "tool": "أدوات ومعدات", "machine": "آلات ومخترعات ميكانيكية",
            "inventor": "مخترعين ورواد علوم", "electronic_device": "أجهزة إلكترونية", "medical_device": "أجهزة طبية",
        }, "اختراعات ومخترعين"),
        "famous-people": (famous + gw_by_theme["writers_artists"] + gw_by_theme["writers_poets"] + gw_by_theme["actors_singers"], {
            "philosopher": "فلاسفة ومفكرين", "explorer": "رحالة ومستكشفين",
            "politician": "شخصيات سياسية وقادة", "nobel": "فائزين بجائزة نوبل",
            "writers_artists": "مبدعين وكتّاباً وفنانين", "writers_poets": "كتّاباً وشعراء",
            "actors_singers": "فنانين وممثلين ومغنين",
        }, "مشاهير وشخصيات عالمية"),
        "brands-logos": (by_tag(brands, {"brand"}) + gw_by_theme["companies"], {
            "brand": "علامات تجارية عالمية", "companies": "شركات ومؤسسات تجارية",
        }, "شركات وعلامات تجارية"),
        "business-economy": (by_tag(brands, {"company", "bank"}), {
            "company": "شركات اقتصادية كبرى", "bank": "بنوكاً ومؤسسات مصرفية",
        }, "شركات وبنوكاً ومؤسسات مالية"),
        "video-games": (vgames, {
            "vgame": "ألعاب فيديو", "vg_series": "سلاسل ألعاب فيديو",
            "vg_console": "أجهزة ومنصات ألعاب فيديو", "vg_dev": "استوديوهات وشركات تطوير ألعاب",
        }, "ألعاب فيديو"),
        "internet-social-media": (by_tag(tech, {"website", "social_net", "software"}), {
            "website": "مواقع ومنصات إلكترونية", "social_net": "منصات تواصل اجتماعي",
        }, "منصات ومواقع إنترنت"),
        "cars-automobiles": (by_tag(cars, {"car_maker", "car_model"}), {
            "car_maker": "شركات تصنيع سيارات", "car_model": "طرازات سيارات",
        }, "سيارات وشركات تصنيع"),
        "general-knowledge": (load_cache("countries") + science + famous + art, {
            "sovereign_country": "دولاً في العالم", "element": "عناصر كيميائية", "nobel": "فائزين بجائزة نوبل",
            "unesco": "مواقع تراث عالمي لليونسكو", "museum": "متاحف عالمية", "monarch": "ملوكاً وحكاماً تاريخيين",
        }, "معارف ومعلومات عامة"),
        "world-records": (cities + geo + art + sports, {
            "skyscraper": "ناطحات سحاب ومبانٍ شاهقة", "river": "أنهاراً كبرى في العالم",
            "mountain": "جبالاً وقماً في العالم", "lake": "بحيرات كبرى", "island": "جزراً كبرى", "stadium": "ملاعب كبرى حول العالم",
        }, "معالم وأرقام قياسية عالمية"),
        "space-astronomy": (space, {
            "planet_moon": "أقماراً وكواكب", "star": "نجوماً في الفضاء",
            "constellation": "كوكبات وأبراجاً فلكية", "galaxy": "مجرات كونية",
            "spacecraft": "مركبات ومهام فضائية", "astronaut": "رواد فضاء",
        }, "أجرام وعلوم فضاء"),
        "human-body": (body, {
            "organ": "أعضاء جسم الإنسان", "bone": "عظام الهيكل العظمي",
            "muscle": "عضلات الجسم", "hormone": "هرمونات", "vitamin": "فيتامينات", "disease": "أمراضاً طبية",
        }, "أعضاء ومفاهيم طبية وتشريحية"),
        "nature-environment": (nature + gw_by_theme["rivers_mountains_parks"], {
            "tree": "أنواع أشجار", "flower": "أزهاراً ونباتات", "plant": "نباتات",
            "park": "حدائق ومحميات طبيعية", "nat_phenom": "ظواهر طبيعية",
        }, "نباتات ومحميات وظواهر طبيعية"),
        "mathematics": (math, {
            "mathematician": "علماء رياضيات", "shape": "أشكالاً هندسية",
            "theorem": "نظريات رياضية", "math_concept": "مفاهيم ومصطلحات رياضية",
        }, "رياضيات وعلماء رياضيات"),
        "languages-words": (by_tag(lang_edu, {"language", "script"}) + lang_ex, {
            "language": "لغات عالمية", "script": "أنظمة كتابة وأبجديات",
        }, "لغات وأنظمة كتابة"),
        "books-literature": (books, {
            "novel": "روايات عالمية", "book": "كتباً وأعمالاً أدبية",
            "writer": "كتّاباً وروائيين", "poet": "شعراء وأدباء",
        }, "كتباً وروايات ومؤلفين"),
        "art-painting": (by_tag(art, {"painter", "painting", "art_movement", "museum"}), {
            "painter": "رسامين وتشكيليين", "painting": "لوحات فنية مشهورة",
            "art_movement": "مدارس وحركات فنية", "museum": "متاحف فنية عالمية",
        }, "فنانين ولوحات ومتاحف"),
        "fashion": (by_tag(fashion_tr, {"clothing", "footwear", "designer", "fashion_brand"}), {
            "clothing": "أزياء وملابس تقليدية وحديثة", "footwear": "أنواع أحذية",
            "designer": "مصممي أزياء", "fashion_brand": "دور وعلامات أزياء",
        }, "أزياء ومصممي موضة"),
        "world-traditions": (by_tag(fashion_tr, {"festival", "dance", "heritage"}), {
            "festival": "مهرجانات واحتفالات شعبية", "dance": "رقصات وفنوناً شعبية", "heritage": "تقاليد وتراثاً ثقافياً",
        }, "تقاليد واحتفالات شعبية"),
        "mythology": (by_tag(fashion_tr, {"deity", "myth_creature"}), {
            "deity": "شخصيات وآلهة أسطورية", "myth_creature": "كائنات أسطورية",
        }, "أساطير وكائنات أسطورية"),
        "basketball": (bball, {
            "nba_team": "فرق كرة سلة", "bball_club": "أندية كرة سلة", "bball_player": "لاعبي كرة سلة",
        }, "أندية ولاعبي كرة سلة"),
        "tennis": (tennis, {
            "tennis_player": "لاعبي ولاعبات تنس", "tennis_tournament": "بطولات تنس عالمية",
        }, "لاعبي وبطولات تنس"),
        "desserts": (desserts, {
            "dessert": "حلويات شرقية وغربية", "cake": "أنواع كعك وكيك",
            "pastry": "معجنات وحلويات مخبوزة", "confection": "سكاكر وشوكولاتة", "ice_cream": "مثلجات وآيس كريم",
        }, "حلويات ومعجنات"),
        "cooking-recipes": (cooking + by_tag(food, {"dish", "spice"}), {
            "technique": "تقنيات وطرق طهي", "utensil": "أدوات ومعدات مطبخ",
            "sauce": "صلصات وتتبيلات", "herb": "أعشاباً عطرية للطبخ", "ingredient": "مكونات طهي",
            "spice": "توابل وبهارات", "dish": "وصفات وأطباقاً عالمية",
        }, "طرق وأدوات ومكونات طبخ"),
        "drinks": (drinks, {
            "drink": "مشروبات متنوعة", "coffee": "أنواع قهوة", "tea": "أنواع شاي",
            "juice": "عصائر طبيعية", "soft_drink": "مشروبات غازية", "nonalcoholic": "مشروبات ساخنة وباردة",
        }, "مشروبات وعصائر"),
        "professions": (by_tag(lang_edu, {"profession", "occupation"}), {
            "profession": "مهناً وحرفاً", "occupation": "وظائف وتخصصات مهنية",
        }, "مهن ووظائف"),
        "education": (by_tag(lang_edu, {"university", "discipline"}) + gw_by_theme["universities_airports"], {
            "university": "جامعات ومعاهد عليا", "discipline": "تخصصات ومواد دراسية",
            "universities_airports": "جامعات ومؤسسات كبرى",
        }, "جامعات وتخصصات تعليمية"),
        "transportation": (by_tag(cars, {"airline", "airport", "aircraft", "ship"}), {
            "airline": "شركات طيران", "airport": "مطارات دولية", "aircraft": "طائرات ومركبات جوية", "ship": "سفناً بحرية",
        }, "مطارات وشركات طيران ووسائل نقل"),
        "architecture": (by_tag(art, {"arch_style", "skyscraper", "bridge", "castle", "mosque", "architect"}), {
            "arch_style": "طرزاً معمارية", "skyscraper": "ناطحات سحاب ومبانٍ شاهقة",
            "bridge": "جسور ومعابر", "castle": "قلاعاً وحصوناً تاريخية", "mosque": "مساجد وجوامع", "architect": "معماريين",
        }, "معالم وطرز معمارية"),
        "famous-landmarks": (by_tag(art, {"unesco", "landmark", "castle", "mosque", "museum"}) + gw_by_theme["unesco_landmarks"], {
            "unesco": "مواقع تراث عالمي", "landmark": "معالم سياحية وأثرية",
            "unesco_landmarks": "معالم وتراثاً عالمياً", "museum": "متاحف مشهورة", "castle": "قلاعاً وحصوناً",
        }, "معالم سياحية وأثرية"),
        "olympic-games": (by_tag(sports, {"olympic_sport", "olympic_games", "stadium"}), {
            "olympic_sport": "رياضات أولمبية", "olympic_games": "دورات ألعاب أولمبية", "stadium": "ملاعب رياضية",
        }, "رياضات وملاعب أولمبية"),
        "history-of-technology": (by_tag(tech, {"prog_lang", "os", "tech_company"}) + by_tag(inventions, {"inventor", "machine", "electronic_device"}), {
            "prog_lang": "لغات برمجة", "os": "أنظمة تشغيل", "tech_company": "شركات تقنية رائدة",
            "inventor": "مخترعين ورواد تقنية", "machine": "آلات وأجهزة تاريخية", "electronic_device": "أجهزة إلكترونية",
        }, "رواد واختراعات في تاريخ التقنية"),
        "cartoons-anime": (anime, {
            "anime": "مسلسلات أنمي يابانية", "anime_series": "سلاسل أنمي", "manga": "أعمال مانجا",
            "animated_series": "مسلسلات كرتون ورسوم متحركة", "animated_film": "أفلام رسوم متحركة", "animated_char": "شخصيات كرتونية",
        }, "أعمال وشخصيات كرتون وأنمي"),
        "arab-world": (arab, {
            "arab_people": "أعلاماً وشخصيات عربية", "arab_places": "مدناً ومعالم عربية",
        }, "معالم وشخصيات في العالم العربي"),
        "tunisia": (tunisia, {
            "tn_places": "مدناً ومعالم في تونس", "tn_people": "شخصيات وأعلاماً تونسيين",
        }, "معالم وأعلام في تونس"),
    }

    # Build clean questions across all pools
    out = []
    seen_p = set()

    def emit(cat_id: str, prompt_ar: str, ents: list[dict], diff: str):
        pclean = re.sub(r"\s+", " ", prompt_ar).strip()
        if not pclean.startswith("كم تقدر تذكر "):
            pclean = f"كم تقدر تذكر {pclean}"
        if not pclean.endswith("؟"):
            pclean = f"{pclean}؟"
        np = norm_text(pclean)
        if np in seen_p:
            return
        # Deduplicate internal answers
        seen_a = set()
        structured = []
        for idx, e in enumerate(ents):
            ar = (e.get("ar") or "").strip()
            if not is_clean_ar(ar):
                continue
            an = norm_text(ar)
            if not an or an in seen_a:
                continue
            seen_a.add(an)
            qid = e.get("qid") or f"wd-{abs(hash(ar))%1000000}"
            structured.append({
                "id": qid,
                "canonicalAr": ar,
                "canonicalEn": (e.get("en") or "").strip() or None,
                "aliases": [x for x in (e.get("aliases") or []) if x],
                "sourceId": qid if str(qid).startswith("Q") else None,
            })
            if len(structured) >= 100:
                break
        if len(structured) < 8:
            return
        seen_p.add(np)
        out.append({
            "id": f"sem-{cat_id}-{len(out)+1:05d}",
            "categoryId": cat_id,
            "difficulty": diff,
            "promptAr": pclean,
            "answers": structured,
            "sources": [SOURCES["WIKIPEDIA_WD"]],
            "verificationStatus": "VERIFIED",
            "verifiedAt": TODAY,
            "explanation": f"إجمالي الإجابات الموثقة: {len(structured)}",
        })

    # Group occupation pluralizer
    occ_plural_map = {
        "لاعب كرة قدم": "لاعبي كرة قدم",
        "كاتب": "كتّاباً ومؤلفين",
        "شاعر": "شعراء",
        "ممثل": "ممثلين وممثلات",
        "مخرج أفلام": "مخرجي أفلام",
        "مغني": "مغنين ومطربين",
        "ملحن": "ملحنين ومؤلفين موسيقيين",
        "سياسي": "شخصيات سياسية",
        "عالم": "علماء وباحثين",
        "فيلسوف": "فلاسفة ومفكرين",
        "رسام": "رسامين وفنانين تشكيليين",
        "مهندس معماري": "معماريين",
        "مدينة": "مدناً",
        "نهر": "أنهاراً",
        "جبل": "جبالاً",
        "نادي كرة قدم": "أندية كرة قدم",
        "جامعة": "جامعات ومعاهد عليا",
        "مطار": "مطارات",
        "متحف": "متاحف",
        "فيلم": "أفلاماً سينمائية",
    }

    NO_SINGLE_COUNTRY_CATS = {
        "science", "mathematics", "inventions", "history-of-technology",
        "space-astronomy", "human-body", "animals", "video-games",
        "engines-mechanical", "automotive-technology", "electric-vehicles",
        "supercars-hypercars", "professions", "riddles", "fashion",
        "internet-social-media", "car-brands", "f1-teams-drivers",
        "technology", "basketball", "tennis",
    }

    REG_EN_TO_AR = {
        "Africa": "إفريقيا",
        "Asia": "آسيا",
        "Europe": "أوروبا",
        "North America": "أمريكا الشمالية",
        "South America": "أمريكا الجنوبية",
        "Middle East & Arab World": "العالم العربي",
        "Oceania": "أوقيانوسيا",
        "أنتاركتيكا": "أنتاركتيكا",
    }
    compiled_geo, _ = build_geo_matchers()

    def derive_regions_ar(countries_list: list[str], existing_conts: list[str]) -> list[str]:
        res = []
        for ct in existing_conts:
            mapped = REG_EN_TO_AR.get(ct, ct)
            if is_clean_ar(mapped) and mapped != "أنتاركتيكا" and mapped not in res:
                res.append(mapped)
        for c in countries_list:
            for pat, _, macro in compiled_geo:
                if pat.search(c):
                    ar_m = REG_EN_TO_AR.get(macro)
                    if ar_m and ar_m not in res:
                        res.append(ar_m)
                    break
        return res

    for cid, (raw_ents, tag_labels, default_plural) in cat_pools.items():
        # Normalize entities and attach macro-regions from countries
        ents = []
        for r in raw_ents:
            if not is_clean_ar(r.get("ar", "")):
                continue
            cs = [canon_country(c) for c in r.get("countries", []) if c and c.strip()]
            ents.append(_ent(
                r["ar"], r.get("en", ""), r.get("qid", ""),
                tags=r.get("tags", []), groups=r.get("groups", []),
                countries=cs, continents=derive_regions_ar(cs, r.get("continents", [])),
                years=r.get("years", []), aliases=r.get("aliases", []),
            ))

        # 1. Broad tags
        by_t = defaultdict(list)
        by_cnt = defaultdict(list)
        by_cont = defaultdict(list)
        by_grp = defaultdict(list)
        by_dec = defaultdict(list)
        by_cent = defaultdict(list)

        for e in ents:
            for t in e["tags"]:
                by_t[t].append(e)
            for c in e["countries"]:
                if is_clean_ar(c):
                    by_cnt[c].append(e)
            for ct in e["continents"]:
                if is_clean_ar(ct):
                    by_cont[ct].append(e)
            for g in e["groups"]:
                if not is_clean_ar(g):
                    continue
                if any(b in g for b in BAD_GROUP_WORDS) or "ويكي" in g or "قائمة" in g:
                    continue
                by_grp[g].append(e)
            for y in e["years"]:
                if 1930 <= y <= 2029:
                    by_dec[(y // 10) * 10].append(e)
                if 1000 <= y <= 2099:
                    by_cent[(y - 1) // 100 + 1].append(e)

        for t, lst in sorted(by_t.items(), key=lambda kv: -len(kv[1])):
            if t in tag_labels:
                emit(cid, f"كم تقدر تذكر {tag_labels[t]}؟", lst, "easy")

        for cont, lst in sorted(by_cont.items(), key=lambda kv: -len(kv[1])):
            emit(cid, f"كم تقدر تذكر {default_plural} في {cont}؟", lst, "easy")

        # Country prompts (skip in technical/non-geo categories and avoid duplicate stadium wrapper in olympic-games)
        if cid not in NO_SINGLE_COUNTRY_CATS and cid != "olympic-games":
            for cnt, lst in sorted(by_cnt.items(), key=lambda kv: -len(kv[1])):
                emit(cid, f"كم تقدر تذكر {default_plural} في {cnt}؟", lst, "medium" if len(lst) >= 20 else "hard")

        # Clean group prompts (meaningful non-geographic domain facets across ALL categories!)
        if cid not in ("tunisia", "arab-world"):
            for grp, lst in sorted(by_grp.items(), key=lambda kv: -len(kv[1])):
                if len(lst) < 10:
                    continue
                g_clean = occ_plural_map.get(grp, grp)
                if cid in ("movies-series", "cartoons-anime"):
                    emit(cid, f"كم تقدر تذكر أعمالاً في فئة ({g_clean})؟", lst, "medium")
                elif cid == "music":
                    emit(cid, f"كم تقدر تذكر فنانين وأعمالاً في ({g_clean})؟", lst, "medium")
                elif cid == "football" and ("دفاع" in g_clean or "هجوم" in g_clean or "وسط" in g_clean or "حارس" in g_clean):
                    emit(cid, f"كم تقدر تذكر لاعبي كرة قدم في مركز ({g_clean})؟", lst, "medium")
                elif cid == "video-games":
                    emit(cid, f"كم تقدر تذكر ألعاب فيديو من نوع ({g_clean})؟", lst, "medium")
                elif cid == "books-literature":
                    emit(cid, f"كم تقدر تذكر أعمالاً أدبية من نوع ({g_clean})؟", lst, "medium")
                elif cid == "science":
                    emit(cid, f"كم تقدر تذكر علماء في مجال ({g_clean})؟", lst, "medium")
                elif cid == "art-painting":
                    emit(cid, f"كم تقدر تذكر أعمالاً وفنانين ضمن ({g_clean})؟", lst, "medium")
                elif cid in ("brands-logos", "business-economy"):
                    emit(cid, f"كم تقدر تذكر شركات وعلامات في قطاع ({g_clean})؟", lst, "medium")
                elif cid == "space-astronomy":
                    emit(cid, f"كم تقدر تذكر نجوماً وأجراماً في كوكبة ({g_clean})؟", lst, "hard")
        else:
            for grp, lst in sorted(by_grp.items(), key=lambda kv: -len(kv[1])):
                if grp not in occ_plural_map or len(lst) < 10:
                    continue
                g_pl = occ_plural_map[grp]
                place_lbl = "تونس" if cid == "tunisia" else "العالم العربي"
                emit(cid, f"كم تقدر تذكر {g_pl} في {place_lbl}؟", lst, "medium")

        # Decades & Centuries
        for dec, lst in sorted(by_dec.items()):
            d_ar = DECADE_AR.get(dec, f"عقد {dec}")
            emit(cid, f"كم تقدر تذكر {default_plural} من {d_ar}؟", lst, "hard")
        for cent, lst in sorted(by_cent.items()):
            if cent >= 15 and len(lst) >= 15:
                emit(cid, f"كم تقدر تذكر {default_plural} من القرن {cent}؟", lst, "hard")

        # Tier 2: Tag x Continent, Tag x Decade, Tag x Group, and (where appropriate) Tag x Country
        for t, t_ents in by_t.items():
            if t not in tag_labels:
                continue
            t_lbl = tag_labels[t]
            sub_cnt = defaultdict(list)
            sub_cont = defaultdict(list)
            sub_dec = defaultdict(list)
            sub_grp = defaultdict(list)
            for e in t_ents:
                for c in e["countries"]:
                    if is_clean_ar(c):
                        sub_cnt[c].append(e)
                for ct in e["continents"]:
                    if is_clean_ar(ct):
                        sub_cont[ct].append(e)
                for y in e["years"]:
                    if 1940 <= y <= 2029:
                        sub_dec[(y // 10) * 10].append(e)
                for g in e["groups"]:
                    if is_clean_ar(g) and not any(b in g for b in BAD_GROUP_WORDS) and "ويكي" not in g and "قائمة" not in g:
                        sub_grp[g].append(e)
            for ct, lst in sorted(sub_cont.items(), key=lambda kv: -len(kv[1])):
                emit(cid, f"كم تقدر تذكر {t_lbl} في {ct}؟", lst, "medium")
            for dec, lst in sorted(sub_dec.items()):
                if len(lst) >= 12:
                    emit(cid, f"كم تقدر تذكر {t_lbl} من {DECADE_AR.get(dec, f'عقد {dec}')}؟", lst, "hard")
            if cid in ("movies-series", "music", "books-literature", "video-games", "cartoons-anime", "science"):
                for g, lst in sorted(sub_grp.items(), key=lambda kv: -len(kv[1]))[:25]:
                    if len(lst) >= 12:
                        emit(cid, f"كم تقدر تذكر {t_lbl} في فئة ({g})؟", lst, "medium")
            if cid not in NO_SINGLE_COUNTRY_CATS:
                for c, lst in sorted(sub_cnt.items(), key=lambda kv: -len(kv[1])):
                    emit(cid, f"كم تقدر تذكر {t_lbl} في {c}؟", lst, "medium" if len(lst) >= 18 else "hard")

    return out


def rebalance_global_bank(candidates: list[dict]) -> list[dict]:
    """Enforces worldwide 7-region targets (20/20/20/12/12/10/6) and single-country caps
    without dropping non-geographic universal questions or starving thin categories.
    """
    compiled, _ = build_geo_matchers()

    def classify_q(q: dict) -> tuple[str | None, str | None]:
        scan = q["promptAr"]
        matched_regs = []
        matched_cnts = []
        for pat, canon, macro in compiled:
            if pat.search(scan):
                matched_regs.append(macro)
                if canon != "__REGION__":
                    matched_cnts.append(canon)
                scan = pat.sub(" ", scan)
        if not matched_regs:
            return None, None
        # Primary region & primary country (first match wins after longest-match sort)
        return matched_regs[0], (matched_cnts[0] if matched_cnts else "__REGION__")

    non_geo: list[dict] = []
    by_region: dict[str, list[tuple[dict, str]]] = defaultdict(list)

    for q in candidates:
        reg, cnt = classify_q(q)
        if reg is None:
            non_geo.append(q)
        else:
            by_region[reg].append((q, cnt))

    # Count total category sizes first so thin categories get highest retention priority
    cat_freq = Counter(q["categoryId"] for q in candidates)

    # First pass inside each region: sort candidates by priority:
    # 1) Authoritative / curated / REST Countries (non-sem-* IDs) before raw Wikidata sem-*
    # 2) Thinner categories first
    # 3) Country round-robin diversity so Tunisia/UK/USA/Germany do NOT monopolize a region!
    def order_region_round_robin(items: list[tuple[dict, str]], max_per_country_non_scoped: int) -> list[dict]:
        # Group by country
        by_c = defaultdict(list)
        for q, c in items:
            by_c[c].append(q)
        for c in by_c:
            by_c[c].sort(key=lambda x: (
                0 if not x["id"].startswith("sem-") else 1,
                cat_freq[x["categoryId"]],
                -len(x["answers"]),
            ))
        ordered = []
        per_cat_cnt = Counter()
        # Put regional curated questions & non-sem authoritative items first in cycle so they are never truncated
        countries_cycle = sorted(by_c.keys(), key=lambda k: (k != "__REGION__", -len(by_c[k])))
        idx_map = {c: 0 for c in countries_cycle}
        progressed = True
        while progressed:
            progressed = False
            for c in countries_cycle:
                i = idx_map[c]
                while i < len(by_c[c]):
                    q = by_c[c][i]
                    i += 1
                    cid = q["categoryId"]
                    if c != "__REGION__" and cid not in REGION_SCOPED_CATEGORIES:
                        if per_cat_cnt[(cid, c)] >= max_per_country_non_scoped:
                            continue
                    per_cat_cnt[(cid, c)] += 1
                    ordered.append(q)
                    progressed = True
                    break
                idx_map[c] = i
        # Ensure authoritative/curated packs sit ahead of bulk Wikidata within quota
        ordered.sort(key=lambda x: (0 if not x["id"].startswith("sem-") else 1))
        return ordered

    # Determine anchor scale T_geo while giving Africa / South America / Oceania full non-truncated retention!
    pool_africa = order_region_round_robin(by_region["Africa"], max_per_country_non_scoped=8)
    pool_sa = order_region_round_robin(by_region["South America"], max_per_country_non_scoped=8)
    pool_oc = order_region_round_robin(by_region["Oceania"], max_per_country_non_scoped=8)
    pool_asia = order_region_round_robin(by_region["Asia"], max_per_country_non_scoped=4)
    pool_eur = order_region_round_robin(by_region["Europe"], max_per_country_non_scoped=3)
    pool_na = order_region_round_robin(by_region["North America"], max_per_country_non_scoped=5)
    pool_mena = order_region_round_robin(by_region["Middle East & Arab World"], max_per_country_non_scoped=3)

    pools_map = {
        "Africa": pool_africa,
        "South America": pool_sa,
        "Oceania": pool_oc,
        "Asia": pool_asia,
        "Europe": pool_eur,
        "North America": pool_na,
        "Middle East & Arab World": pool_mena,
    }

    t_candidates = [len(pools_map[r]) / (sh / 100.0) for r, sh in TARGET_SHARES.items() if len(pools_map[r]) > 0]
    t_geo = min(t_candidates) if t_candidates else 0

    selected_geo: list[dict] = []
    afr_per_cat = Counter()
    non_afr_per_cat = Counter()
    non_eur_per_cat = Counter()

    # 1. Pick Africa quota first so per-category African floors anchor the rest cleanly
    afr_quota = min(len(pools_map["Africa"]), int(round(t_geo * (TARGET_SHARES["Africa"] / 100.0))))
    for q in pools_map["Africa"][:afr_quota]:
        selected_geo.append(q)
        afr_per_cat[q["categoryId"]] += 1
        non_eur_per_cat[q["categoryId"]] += 1

    # 2. Pick South America, Oceania, Asia, North America, and Middle East respecting per-category Africa floor
    for r in ("South America", "Oceania", "Asia", "North America", "Middle East & Arab World"):
        quota = min(len(pools_map[r]), int(round(t_geo * (TARGET_SHARES[r] / 100.0))))
        picked = []
        deferred = []
        for q in pools_map[r]:
            cid = q["categoryId"]
            if cid in REGION_SCOPED_CATEGORIES:
                picked.append(q)
            else:
                # Guarantee Africa stays >= ~11.5% when geoScoped >= 15
                max_non_afr = 12 if afr_per_cat[cid] == 0 else max(12, int(afr_per_cat[cid] * 7.5))
                if non_afr_per_cat[cid] < max_non_afr:
                    picked.append(q)
                    non_afr_per_cat[cid] += 1
                    non_eur_per_cat[cid] += 1
                else:
                    deferred.append(q)
            if len(picked) >= quota:
                break
        if len(picked) < quota:
            # Spill into high-Africa categories first
            deferred.sort(key=lambda x: -afr_per_cat[x["categoryId"]])
            for q in deferred[: quota - len(picked)]:
                picked.append(q)
                non_afr_per_cat[q["categoryId"]] += 1
                non_eur_per_cat[q["categoryId"]] += 1
        selected_geo.extend(picked[:quota])

    # 3. Pick Europe last respecting BOTH Africa >= 11% and Europe <= 30% per category
    eur_quota = min(len(pools_map["Europe"]), int(round(t_geo * (TARGET_SHARES["Europe"] / 100.0))))
    eur_cand = sorted(
        pools_map["Europe"],
        key=lambda q: (
            0 if not q["id"].startswith("sem-") else 1,
            cat_freq[q["categoryId"]],
            -len(q["answers"]),
        ),
    )
    eur_picked = []
    eur_per_cat = Counter()
    deferred = []
    for q in eur_cand:
        cid = q["categoryId"]
        max_e = max(2, int(non_eur_per_cat[cid] * 0.35))
        max_non_afr = 12 if afr_per_cat[cid] == 0 else max(12, int(afr_per_cat[cid] * 7.5))
        if eur_per_cat[cid] < max_e and non_afr_per_cat[cid] < max_non_afr:
            eur_picked.append(q)
            eur_per_cat[cid] += 1
            non_afr_per_cat[cid] += 1
        else:
            deferred.append(q)
        if len(eur_picked) >= eur_quota:
            break
    if len(eur_picked) < eur_quota:
        deferred.sort(key=lambda x: -afr_per_cat[x["categoryId"]])
        eur_picked.extend(deferred[: eur_quota - len(eur_picked)])
    selected_geo.extend(eur_picked[:eur_quota])

    combined = non_geo + selected_geo
    # Final per-category cap at 1,000
    by_cat_final = defaultdict(list)
    for q in combined:
        by_cat_final[q["categoryId"]].append(q)

    final_qs = []
    for c in CATEGORIES:
        cid = c["id"]
        qs = by_cat_final[cid][:1000]
        final_qs.extend(qs)
    return final_qs


def main():
    # 1. Authoritative & Global Curated Multi-Region Packs (already source-backed)
    auth_qs = []
    auth_qs.extend(build_authoritative_sets())
    auth_qs.extend(build_global_curated_packs())
    auth_qs.extend(build_from_rest_countries())
    auth_qs.extend(build_from_nobel())
    auth_qs.extend(build_from_f1())
    auth_qs.extend(build_from_nhtsa_and_auto())
    for q in auth_qs:
        q["verifiedAt"] = TODAY

    # 2. Global Semantic Extraction over all Wikidata + Regional caches
    sem_qs = extract_global_semantic_candidates()
    print(f"Authoritative+Curated: {len(auth_qs)} | Raw Global Semantic Candidates: {len(sem_qs)}", flush=True)

    # 3. Cross-verify any unchecked QIDs via Wikipedia sitelinks
    qids_to_check = {
        str(a["sourceId"])
        for q in sem_qs
        for a in q.get("answers", [])
        if a.get("sourceId") and str(a["sourceId"]).startswith("Q")
    }
    sitelinks = fetch_missing_sitelinks(sorted(qids_to_check))

    verified_candidates: list[dict] = []
    needs_review_list: list[dict] = []
    rejected_counts = Counter()
    seen_prompts: set[str] = set()

    def register_verified(q: dict):
        pnorm = norm_text(q["promptAr"])
        if pnorm in seen_prompts:
            rejected_counts["duplicate_prompt"] += 1
            return
        seen_a = set()
        clean_a = []
        for idx, a in enumerate(q.get("answers", [])):
            an = norm_text(a["canonicalAr"])
            if not an or an in seen_a:
                continue
            seen_a.add(an)
            clean_a.append({
                "id": a.get("id") or f"{q['id']}-a{idx+1}",
                "canonicalAr": a["canonicalAr"],
                "canonicalEn": a.get("canonicalEn"),
                "aliases": list(dict.fromkeys(a.get("aliases") or [])),
                "sourceId": a.get("sourceId"),
            })
        if len(clean_a) < 8:
            rejected_counts["insufficient_unique_answers"] += 1
            return
        seen_prompts.add(pnorm)
        q["answers"] = clean_a
        verified_candidates.append(q)

    for q in auth_qs:
        register_verified(q)

    for q in sem_qs:
        pnorm = norm_text(q["promptAr"])
        if pnorm in seen_prompts:
            rejected_counts["duplicate_prompt"] += 1
            continue
        wiki_hits = 0
        enriched = []
        for a in q["answers"]:
            sid = a.get("sourceId")
            aliases = list(a.get("aliases") or [])
            if sid and sid in sitelinks:
                sl = sitelinks[sid]
                if sl.get("hasWiki"):
                    wiki_hits += 1
                aliases.extend(sl.get("alAr", []))
                aliases.extend(sl.get("alEn", []))
            enriched.append({
                "id": a["id"],
                "canonicalAr": a["canonicalAr"],
                "canonicalEn": a.get("canonicalEn"),
                "aliases": list(dict.fromkeys([x for x in aliases if x and x != a["canonicalAr"]]))[:10],
                "sourceId": sid,
            })
        ratio = wiki_hits / len(enriched)
        q["answers"] = enriched
        if ratio >= 0.65:
            q["verificationStatus"] = "VERIFIED"
            q["auditReason"] = f"Wikipedia sitelink cross-verified ({wiki_hits}/{len(enriched)})"
            seen_prompts.add(pnorm)
            verified_candidates.append(q)
        elif ratio >= 0.40:
            q["verificationStatus"] = "NEEDS REVIEW"
            q["auditReason"] = f"Partial Wikipedia coverage ({wiki_hits}/{len(enriched)})"
            needs_review_list.append(q)
        else:
            rejected_counts["low_wikipedia_verifiability"] += 1

    print(f"Total verified candidates before geo rebalance: {len(verified_candidates)}", flush=True)

    # 4. Apply Worldwide Geographic & Country Quota Balancer
    final_bank = rebalance_global_bank(verified_candidates)

    # 5. Assign balanced Easy / Medium / Hard difficulty split per category
    by_cat = defaultdict(list)
    for q in final_bank:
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
                q["difficulty"] = "easy" if i < e_cut else "medium" if i < m_cut else "hard"
        diff_c = Counter(q["difficulty"] for q in qs)
        cat_summary[cid] = {
            "nameEn": cat["nameEn"],
            "nameAr": cat["nameAr"],
            "verifiedTotal": len(qs),
            "easy": diff_c["easy"],
            "medium": diff_c["medium"],
            "hard": diff_c["hard"],
            "shortfallFrom1000": max(0, 1000 - len(qs)),
            "avgAnswers": round(sum(len(q["answers"]) for q in qs) / len(qs), 1) if qs else 0,
            "minAnswers": min((len(q["answers"]) for q in qs), default=0),
        }

    bank_out = DATA_DIR / "question_bank.json"
    with open(bank_out, "w", encoding="utf-8") as f:
        json.dump({"categories": CATEGORIES, "questions": final_bank}, f, ensure_ascii=False)

    with open(DATA_DIR / "questions_needs_review.json", "w", encoding="utf-8") as f:
        json.dump(needs_review_list, f, ensure_ascii=False)

    # 6. Run Geographic Audit automatically on the generated bank
    geo_report = audit_bank(bank_out, DATA_DIR / "geo_distribution_report.json")

    all_counts = [len(q["answers"]) for q in final_bank]
    quality_report = {
        "generatedAt": TODAY,
        "categoriesCount": len(CATEGORIES),
        "verifiedQuestionsCount": len(final_bank),
        "needsReviewCount": len(needs_review_list),
        "rejectedCount": sum(rejected_counts.values()),
        "rejectedBreakdown": dict(rejected_counts),
        "missingSourceCount": sum(1 for q in final_bank if not q.get("sources")),
        "difficultyDistribution": dict(Counter(q["difficulty"] for q in final_bank)),
        "answerListStats": {
            "minAnswers": min(all_counts, default=0),
            "maxAnswers": max(all_counts, default=0),
            "avgAnswers": round(sum(all_counts) / len(all_counts), 2) if all_counts else 0,
        },
        "geographicSummary": geo_report["regionalDistribution"],
        "flaggedCategoriesCount": geo_report["flaggedCategoriesCount"],
        "sourcesUsed": list(SOURCES.values()),
        "perCategory": cat_summary,
    }
    with open(DATA_DIR / "question_quality_report.json", "w", encoding="utf-8") as f:
        json.dump(quality_report, f, ensure_ascii=False, indent=2)

    print("=== BUILD COMPLETE ===", flush=True)
    print(json.dumps({
        "verifiedQuestionsCount": quality_report["verifiedQuestionsCount"],
        "difficultyDistribution": quality_report["difficultyDistribution"],
        "geographicSummary": quality_report["geographicSummary"],
        "flaggedCategoriesCount": quality_report["flaggedCategoriesCount"],
        "topCountries": geo_report["topCountries"][:15],
    }, ensure_ascii=False, indent=2), flush=True)


if __name__ == "__main__":
    main()
