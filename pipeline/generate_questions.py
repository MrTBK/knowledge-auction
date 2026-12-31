"""Reliable Question-Generation Pipeline for Knowledge Auction.

Reads verified Wikidata SPARQL caches (pipeline/cache/*.json) and verified
curated factual datasets (pipeline/curated_facts.py), builds structured
bilingual answer lists, enforces global deduplication, balanced difficulty
distribution (167 Easy / 167 Medium / 166 Hard = 500 per category), and
strict prompt formatting ("كم تقدر تذكر ...؟").

Optional AI enrichment is disabled by default and never required for core operation.
"""

from __future__ import annotations

import json
import re
import unicodedata
from collections import defaultdict
from pathlib import Path

from categories import CATEGORIES
from curated_facts import (
    ARAB_COUNTRIES,
    ARABIC_MONTHS_GREGORIAN,
    ARABIC_MONTHS_HIJRI,
    FLAG_FEATURES,
    RIDDLE_SETS,
    TUNISIA_GOVERNORATES,
)

ROOT = Path(__file__).resolve().parent.parent
CACHE_DIR = Path(__file__).resolve().parent / "cache"
DATA_DIR = ROOT / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

ARABIC_DIACRITICS_RE = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06DC\u06DF-\u06E8\u06EA-\u06ED]")
TATWEEL_RE = re.compile(r"\u0640")
PUNCT_RE = re.compile(r"[\u060C\u061B\u061F.,!?;:'\"()\[\]{}\-_/\\|«»<>@#$%^&*+=~`]")

ARABIC_LETTERS = [
    ("أ", "الألف (أ / ا)"),
    ("ب", "الباء (ب)"),
    ("ت", "التاء (ت)"),
    ("ث", "الثاء (ث)"),
    ("ج", "الجيم (ج)"),
    ("ح", "الحاء (ح)"),
    ("خ", "الخاء (خ)"),
    ("د", "الدال (د)"),
    ("ذ", "الذال (ذ)"),
    ("ر", "الراء (ر)"),
    ("ز", "الزاي (ز)"),
    ("س", "السين (س)"),
    ("ش", "الشين (ش)"),
    ("ص", "الصاد (ص)"),
    ("ض", "الضاد (ض)"),
    ("ط", "الطاء (ط)"),
    ("ظ", "الظاء (ظ)"),
    ("ع", "العين (ع)"),
    ("غ", "الغين (غ)"),
    ("ف", "الفاء (ف)"),
    ("ق", "القاف (ق)"),
    ("ك", "الكاف (ك)"),
    ("ل", "اللام (ل)"),
    ("م", "الميم (م)"),
    ("ن", "النون (ن)"),
    ("ه", "الهاء (هـ / ة)"),
    ("و", "الواو (و)"),
    ("ي", "الياء (ي)"),
]

ENGLISH_LETTERS = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")

DECADE_NAMES_AR = {
    1900: "عقد 1900",
    1910: "عقد 1910",
    1920: "العشرينيات من القرن العشرين",
    1930: "الثلاثينيات من القرن العشرين",
    1940: "الأربعينيات من القرن العشرين",
    1950: "الخمسينيات",
    1960: "الستينيات",
    1970: "السبعينيات",
    1980: "الثمانينيات",
    1990: "التسعينيات",
    2000: "الألفينيات (2000-2009)",
    2010: "العقد الثاني من الألفية (2010-2019)",
    2020: "العقد الثالث من الألفية (2020 وما بعده)",
}


def normalize_ar(text: str) -> str:
    if not text:
        return ""
    s = unicodedata.normalize("NFKC", text).strip()
    s = ARABIC_DIACRITICS_RE.sub("", s)
    s = TATWEEL_RE.sub("", s)
    s = (
        s.replace("أ", "ا")
        .replace("إ", "ا")
        .replace("آ", "ا")
        .replace("ٱ", "ا")
        .replace("ة", "ه")
        .replace("ى", "ي")
        .replace("ؤ", "و")
        .replace("ئ", "ي")
    )
    s = PUNCT_RE.sub(" ", s.lower())
    return re.sub(r"\s+", " ", s).strip()


def first_arabic_letter_bucket(ar: str) -> str | None:
    s = normalize_ar(ar)
    if not s:
        return None
    # Strip definite article "ال" when determining semantic initial letter if word >= 4 chars
    words = s.split(" ")
    w = words[0]
    if w.startswith("ال") and len(w) >= 4:
        w = w[2:]
    ch = w[0]
    if ch == "ا":
        return "أ"
    for ltr, _ in ARABIC_LETTERS:
        if ch == ltr:
            return ltr
    return None


def last_arabic_letter_bucket(ar: str) -> str | None:
    s = normalize_ar(ar)
    if not s:
        return None
    ch = s[-1]
    if ch == "ا":
        return "أ"
    for ltr, _ in ARABIC_LETTERS:
        if ch == ltr:
            return ltr
    return None


def first_english_letter(en: str) -> str | None:
    if not en:
        return None
    s = unicodedata.normalize("NFD", en).encode("ascii", "ignore").decode("ascii").strip().upper()
    for ch in s:
        if "A" <= ch <= "Z":
            return ch
    return None


def is_clean_label(ar: str) -> bool:
    if not ar or len(ar) < 2 or len(ar) > 65:
        return False
    # Must contain at least one Arabic character
    if not re.search(r"[\u0600-\u06FF]", ar):
        return False
    # Reject raw Wikidata IDs or technical artifacts
    if re.match(r"^[QP]\d+$", ar.strip()):
        return False
    if "http://" in ar or "https://" in ar or "قائمة " in ar[:7]:
        return False
    return True


def load_cache(name: str) -> list[dict]:
    p = CACHE_DIR / f"{name}.json"
    if not p.exists():
        return []
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


def make_entity(
    ar: str,
    en: str = "",
    qid: str = "",
    tags: list[str] | None = None,
    groups: list[str] | None = None,
    countries: list[str] | None = None,
    continents: list[str] | None = None,
    years: list[int] | None = None,
    aliases: list[str] | None = None,
) -> dict:
    return {
        "qid": qid or f"curated-{abs(hash(ar)) % 10**8}",
        "ar": ar.strip(),
        "en": en.strip(),
        "tags": tags or [],
        "groups": groups or [],
        "countries": countries or [],
        "continents": continents or [],
        "years": years or [],
        "aliases": aliases or [],
    }


def dedupe_entities(entities: list[dict]) -> list[dict]:
    by_norm: dict[str, dict] = {}
    for ent in entities:
        ar = ent.get("ar", "").strip()
        if not is_clean_label(ar):
            continue
        norm = normalize_ar(ar)
        if not norm:
            continue
        if norm not in by_norm:
            by_norm[norm] = {
                "qid": ent.get("qid", ""),
                "ar": ar,
                "en": ent.get("en", ""),
                "tags": list(ent.get("tags", [])),
                "groups": list(ent.get("groups", [])),
                "countries": list(ent.get("countries", [])),
                "continents": list(ent.get("continents", [])),
                "years": list(ent.get("years", [])),
                "aliases": list(ent.get("aliases", [])),
            }
        else:
            cur = by_norm[norm]
            if not cur["en"] and ent.get("en"):
                cur["en"] = ent["en"]
            for k in ("tags", "groups", "countries", "continents", "years", "aliases"):
                for v in ent.get(k, []):
                    if v not in cur[k]:
                        cur[k].append(v)
    return list(by_norm.values())


def to_structured_answers(entities: list[dict], cap: int = 120) -> list[dict]:
    answers = []
    seen_norm = set()
    for idx, ent in enumerate(entities[:cap]):
        norm = normalize_ar(ent["ar"])
        if norm in seen_norm:
            continue
        seen_norm.add(norm)
        aliases = list(ent.get("aliases", []))
        # Clean parenthetical suffix as an alias if present (e.g., "نادي X (تونس)" -> "نادي X")
        if "(" in ent["ar"]:
            short = ent["ar"].split("(", 1)[0].strip()
            if len(short) >= 3 and short not in aliases:
                aliases.append(short)
        answers.append(
            {
                "id": ent.get("qid") or f"ans-{idx+1}",
                "canonicalAr": ent["ar"],
                "canonicalEn": ent.get("en") or None,
                "aliases": aliases,
                "sourceId": ent.get("qid") if str(ent.get("qid", "")).startswith("Q") else None,
            }
        )
    return answers


def build_category_pools() -> dict[str, dict]:
    """Loads cached Wikidata + verified curated data for all 50 categories."""
    countries_raw = load_cache("countries")
    cities_raw = load_cache("cities")
    food_raw = load_cache("food")
    desserts_raw = load_cache("desserts")
    drinks_raw = load_cache("drinks")
    cooking_raw = load_cache("cooking")
    clubs_raw = load_cache("football_clubs")
    fplayers_raw = load_cache("football_players")
    bball_raw = load_cache("basketball")
    f1_raw = load_cache("formula1")
    tennis_raw = load_cache("tennis")
    sports_raw = load_cache("sports_olympics")
    history_raw = load_cache("history")
    science_raw = load_cache("science")
    geo_raw = load_cache("geography")
    movies_raw = load_cache("movies_series")
    anime_raw = load_cache("cartoons_anime")
    music_raw = load_cache("music")
    tech_raw = load_cache("technology")
    animals_raw = load_cache("animals") or load_cache("animals_simple")
    inventions_raw = load_cache("inventions")
    famous_raw = load_cache("famous_people")
    brands_raw = load_cache("brands_business")
    vgames_raw = load_cache("video_games")
    cars_raw = load_cache("cars_transport")
    space_raw = load_cache("space_astronomy")
    body_raw = load_cache("human_body")
    nature_raw = load_cache("nature_environment")
    math_raw = load_cache("mathematics")
    lang_edu_raw = load_cache("languages_education_professions")
    books_raw = load_cache("books_literature")
    art_arch_raw = load_cache("art_architecture_landmarks")
    fashion_trad_raw = load_cache("fashion_traditions_mythology")
    tunisia_raw = load_cache("tunisia")
    arab_raw = load_cache("arab_world")
    lang_extra_raw = load_cache("languages_extra")
    myth_extra_raw = load_cache("mythology_extra")
    body_nature_extra_raw = load_cache("body_nature_extra")
    drinks_extra_raw = load_cache("drinks_extra")

    # Derived helper pools from countries_raw
    country_entities = []
    capital_entities = []
    currency_entities = []
    for c in countries_raw:
        meta = c.get("meta", {})
        conts = c.get("continents", [])
        c_groups = []
        if meta.get("langAr"):
            c_groups.append(f"اللغة الرسمية: {meta['langAr']}")
        if meta.get("currencyAr"):
            c_groups.append(f"العملة: {meta['currencyAr']}")
        try:
            pop = float(meta.get("pop", 0))
            if pop >= 30_000_000:
                c_groups.append("دول يتجاوز عدد سكانها 30 مليون نسمة")
            elif 0 < pop <= 5_000_000:
                c_groups.append("دول يقل عدد سكانها عن 5 ملايين نسمة")
        except ValueError:
            pass
        try:
            area = float(meta.get("area", 0))
            if area >= 500_000:
                c_groups.append("دول تزيد مساحتها عن 500 ألف كم²")
            elif 0 < area <= 25_000:
                c_groups.append("دول تقل مساحتها عن 25 ألف كم²")
        except ValueError:
            pass

        country_entities.append(
            make_entity(c["ar"], c.get("en", ""), c.get("qid", ""), tags=["country"], continents=conts, groups=c_groups)
        )
        if meta.get("capitalAr"):
            capital_entities.append(
                make_entity(
                    meta["capitalAr"],
                    meta.get("capitalEn", ""),
                    c.get("qid", "") + "-cap",
                    tags=["capital"],
                    countries=[c["ar"]],
                    continents=conts,
                    groups=c_groups,
                )
            )
        if meta.get("currencyAr"):
            currency_entities.append(
                make_entity(
                    meta["currencyAr"],
                    meta.get("currencyEn", ""),
                    c.get("qid", "") + "-cur",
                    tags=["currency"],
                    countries=[c["ar"]],
                    continents=conts,
                )
            )

    # Curated Tunisia & Arab supplements
    tn_gov_entities = [
        make_entity(ar, en, tags=["tn_gov"], groups=[reg], aliases=[f"ولاية {ar}"])
        for ar, en, reg in TUNISIA_GOVERNORATES
    ]
    arab_country_entities = [
        make_entity(
            c["ar"], c["en"], tags=["arab_country"], continents=[c["cont"]], groups=[c["sub"]], aliases=c["aliases"]
        )
        for c in ARAB_COUNTRIES
    ]
    arab_capital_entities = [
        make_entity(
            c["cap_ar"], c["cap_en"], tags=["arab_capital"], continents=[c["cont"]], countries=[c["ar"]]
        )
        for c in ARAB_COUNTRIES
    ]

    # Flag entities (enriched with continents from countries_raw)
    country_cont_map = {normalize_ar(c["ar"]): c.get("continents", []) for c in countries_raw}
    flag_entities = []
    for feature, items in FLAG_FEATURES.items():
        for ar, en in items:
            flag_entities.append(
                make_entity(
                    ar,
                    en,
                    tags=["flag_country"],
                    groups=[feature],
                    continents=country_cont_map.get(normalize_ar(ar), []),
                )
            )

    # Riddle entities (each riddle set as a direct question + pooled objects for sub-facets)
    riddle_direct_questions = []
    riddle_pool = []
    for prompt_body, ans_list in RIDDLE_SETS:
        ents = [make_entity(ar, en, tags=["riddle_item"], groups=[prompt_body]) for ar, en in ans_list]
        riddle_pool.extend(ents)
        riddle_direct_questions.append((f"كم تقدر تذكر {prompt_body}؟", ents, "easy"))

    # Add curated linguistic / calendar sets
    for ar, en in ARABIC_MONTHS_HIJRI:
        riddle_pool.append(make_entity(ar, en, tags=["hijri_month"], groups=["الأشهر الهجرية"]))
    for ar, en, al in ARABIC_MONTHS_GREGORIAN:
        riddle_pool.append(make_entity(ar, en, tags=["greg_month"], groups=["الأشهر الميلادية"], aliases=al))

    def filter_tags(rows: list[dict], wanted: set[str]) -> list[dict]:
        return [r for r in rows if any(t in wanted for t in r.get("tags", []))]

    # Map each of the 50 categories to its dedicated curated/Wikidata entity pool & label dictionary
    configs: dict[str, dict] = {
        "food": {
            "entities": food_raw,
            "tag_labels": {
                "dish": "أطباق طعام",
                "fruit": "فواكه",
                "vegetable": "خضروات",
                "spice": "توابل وبهارات",
                "cheese": "أنواع أجبان",
                "bread": "أنواع خبز ومخبوزات",
                "soup": "أنواع شوربة وحساء",
                "pasta": "أنواع معكرونة",
            },
            "default_plural": "أطعمة ومأكولات",
        },
        "football": {
            "entities": clubs_raw + fplayers_raw,
            "tag_labels": {
                "club": "أندية كرة قدم",
                "national_team": "منتخبات كرة قدم وطنية",
                "player": "لاعبي كرة قدم",
            },
            "default_plural": "أندية ولاعبي كرة قدم",
        },
        "general-knowledge": {
            "entities": country_entities + science_raw + famous_raw + art_arch_raw,
            "tag_labels": {
                "country": "دولاً في العالم",
                "element": "عناصر كيميائية",
                "nobel": "فائزين بجائزة نوبل",
                "unesco": "مواقع تراث عالمي لليونسكو",
                "museum": "متاحف عالمية",
                "monarch": "ملوكاً وحكاماً تاريخيين",
            },
            "default_plural": "معلومات عامة ومعارف",
        },
        "history": {
            "entities": history_raw,
            "tag_labels": {
                "empire": "إمبراطوريات ودولاً تاريخية",
                "battle": "معارك تاريخية",
                "war": "حروباً ونزاعات تاريخية",
                "treaty": "معاهدات واتفاقيات تاريخية",
                "monarch": "ملوكاً وأباطرة في التاريخ",
            },
            "default_plural": "أحداث وشخصيات تاريخية",
        },
        "science": {
            "entities": science_raw,
            "tag_labels": {
                "element": "عناصر كيميائية في الجدول الدوري",
                "scientist": "علماء وباحثين في العلوم",
                "unit": "وحدات قياس علمية",
                "mineral": "معادن وأحجاراً طبيعية",
                "instrument": "أجهزة وأدوات علمية",
            },
            "default_plural": "مفاهيم وعلماء في العلوم",
        },
        "geography": {
            "entities": geo_raw + cities_raw,
            "tag_labels": {
                "river": "أنهاراً في العالم",
                "mountain": "جبالاً وقمماً",
                "lake": "بحيرات عالمية",
                "island": "جزراً في العالم",
                "desert": "صحارى عالمية",
                "sea": "بحاراً ومحيطات",
                "volcano": "براكين في العالم",
                "waterfall": "شلالات طبيعية",
                "big_city": "مدناً كبرى في العالم",
            },
            "default_plural": "معالم جغرافية",
        },
        "movies-series": {
            "entities": movies_raw,
            "tag_labels": {
                "film": "أفلاماً سينمائية",
                "series": "مسلسلات تلفزيونية",
                "director": "مخرجي أفلام",
                "actor": "ممثلين وممثلات",
            },
            "default_plural": "أعمالاً سينمائية وتلفزيونية",
        },
        "music": {
            "entities": music_raw,
            "tag_labels": {
                "instrument": "آلات موسيقية",
                "genre": "أنواعاً ومقامات موسيقية",
                "singer": "مغنين ومطربين",
                "band": "فرقاً موسيقية",
                "composer": "ملحنين ومؤلفين موسيقيين",
            },
            "default_plural": "موسيقى وآلات وفنانين",
        },
        "sports": {
            "entities": sports_raw,
            "tag_labels": {
                "sport": "رياضات وألعاباً رياضية",
                "olympic_sport": "رياضات أولمبية",
                "stadium": "ملاعب رياضية",
                "martial_art": "فنون قتالية",
            },
            "default_plural": "رياضات وملاعب",
        },
        "riddles": {
            "entities": riddle_pool
            + filter_tags(food_raw, {"fruit", "vegetable", "spice"})
            + filter_tags(cooking_raw, {"utensil", "utensil_sub", "cookware"})
            + filter_tags(fashion_trad_raw, {"clothing", "footwear"})
            + filter_tags(music_raw, {"instrument"})
            + filter_tags(inventions_raw, {"tool", "electronic_device"}),
            "direct_questions": riddle_direct_questions,
            "tag_labels": {
                "riddle_item": "أشياء وصفات من الألغاز",
                "fruit": "فواكه تختلف ألوانها وأشكالها",
                "vegetable": "خضروات توجد في المطبخ",
                "spice": "توابل ذات روائح وألوان مميزة",
                "utensil": "أدوات نستخدمها في المطبخ",
                "utensil_sub": "أدوات مطبخية متنوعة",
                "cookware": "أواني طهي",
                "clothing": "ملابس نرتديها يومياً",
                "footwear": "أنواع أحذية",
                "instrument": "آلات موسيقية",
                "tool": "أدوات عملية نستخدمها باليد",
                "hijri_month": "أشهر هجرية",
                "greg_month": "أشهر ميلادية",
            },
            "default_plural": "أشياء ومفاهيم ذكية",
        },
        "technology": {
            "entities": filter_tags(tech_raw, {"prog_lang", "os", "software", "file_format", "tech_company"}),
            "tag_labels": {
                "prog_lang": "لغات برمجة",
                "os": "أنظمة تشغيل",
                "software": "برامج وتطبيقات",
                "file_format": "صيغ ملفات رقمية",
                "tech_company": "شركات تكنولوجيا",
            },
            "default_plural": "تقنيات وبرمجيات",
        },
        "animals": {
            "entities": animals_raw,
            "tag_labels": {
                "mammal_sub": "ثدييات",
                "bird_sub": "طيور",
                "dog_breed": "سلالات كلاب",
                "cat_breed": "سلالات قطط",
                "horse_breed": "سلالات خيول",
                "animal_taxon": "حيوانات وكائنات حية",
            },
            "default_plural": "حيوانات وكائنات",
        },
        "countries-capitals": {
            "entities": country_entities + capital_entities + filter_tags(cities_raw, {"capital"}),
            "tag_labels": {
                "country": "دولاً ذات سيادة",
                "capital": "عواصم دول في العالم",
            },
            "default_plural": "دولاً وعواصم",
        },
        "inventions": {
            "entities": inventions_raw,
            "tag_labels": {
                "tool": "أدوات واختراعات عملية",
                "machine": "آلات ومعدات",
                "inventor": "مخترعين ومبتكرين",
                "electronic_device": "أجهزة إلكترونية",
                "medical_device": "أجهزة طبية",
            },
            "default_plural": "اختراعات ومخترعين",
        },
        "famous-people": {
            "entities": famous_raw,
            "tag_labels": {
                "philosopher": "فلاسفة ومفكرين",
                "explorer": "مستكشفين ورحالة",
                "politician": "شخصيات سياسية وزعماء",
                "nobel": "حائزين على جائزة نوبل",
            },
            "default_plural": "شخصيات مشهورة عالمياً",
        },
        "brands-logos": {
            "entities": filter_tags(brands_raw, {"brand", "company"}),
            "tag_labels": {
                "brand": "علامات تجارية عالمية",
                "company": "شركات ومؤسسات مشهورة",
            },
            "default_plural": "علامات تجارية وشركات",
        },
        "video-games": {
            "entities": vgames_raw,
            "tag_labels": {
                "vgame": "ألعاب فيديو",
                "vg_series": "سلاسل ألعاب فيديو",
                "vg_console": "أجهزة ومنصات ألعاب",
                "vg_dev": "استوديوهات تطوير ألعاب",
            },
            "default_plural": "ألعاب فيديو ومنصات",
        },
        "internet-social-media": {
            "entities": filter_tags(tech_raw, {"website", "social_net", "software"}),
            "tag_labels": {
                "website": "مواقع إلكترونية مشهورة",
                "social_net": "منصات وتطبيقات تواصل اجتماعي",
                "software": "تطبيقات ومنصات رقمية",
            },
            "default_plural": "مواقع ومنصات إنترنت",
        },
        "cars-automobiles": {
            "entities": filter_tags(cars_raw, {"car_maker", "car_model"}),
            "tag_labels": {
                "car_maker": "شركات صناعة السيارات",
                "car_model": "طرازات وموديلات سيارات",
            },
            "default_plural": "سيارات وعلامات سيارات",
        },
        "space-astronomy": {
            "entities": space_raw,
            "tag_labels": {
                "planet_moon": "أقماراً في المجموعة الشمسية",
                "star": "نجوماً معروفة في السماء",
                "constellation": "كوكبات وأبراجاً فلكية",
                "galaxy": "مجرات في الكون",
                "spacecraft": "مركبات ومهام فضائية",
                "astronaut": "رواد فضاء",
                "asteroid": "كويكبات وأجراماً سماوية",
            },
            "default_plural": "أجرام ومهام فضائية",
        },
        "human-body": {
            "entities": body_raw + filter_tags(body_nature_extra_raw, {"anatomy_sub", "med_specialty"}),
            "tag_labels": {
                "organ": "أعضاء في جسم الإنسان",
                "bone": "عظاماً في الهيكل العظمي",
                "muscle": "عضلات في جسم الإنسان",
                "hormone": "هرمونات في الجسم",
                "vitamin": "فيتامينات وعناصر غذائية",
                "disease": "أمراضاً وحالات طبية",
                "anatomical": "أجزاء تشريحية في الجسم",
                "anatomy_sub": "تراكيب وأعضاء تشريحية",
                "med_specialty": "تخصصات طبية مرتبطة بالجسم",
            },
            "default_plural": "أجزاء وأعضاء جسم الإنسان",
        },
        "nature-environment": {
            "entities": nature_raw + filter_tags(body_nature_extra_raw, {"plant_sub", "flower_sub", "tree_sub", "gemstone"}),
            "tag_labels": {
                "tree": "أنواع أشجار",
                "tree_sub": "أشجار ونباتات خشبية",
                "flower": "زهوراً ونباتات مزهرة",
                "flower_sub": "أنواع زهور وورود",
                "plant": "نباتات وأعشاباً",
                "plant_sub": "نباتات برية وزراعية",
                "park": "محميات وحدائق وطنية",
                "nat_phenom": "ظواهر طبيعية",
                "weather": "ظواهر جوية ومناخية",
                "gemstone": "أحجاراً كريمة ومعادن طبيعية",
            },
            "default_plural": "عناصر الطبيعة والبيئة",
        },
        "mathematics": {
            "entities": math_raw + filter_tags(science_raw, {"unit"}),
            "tag_labels": {
                "mathematician": "علماء رياضيات",
                "shape": "أشكالاً هندسية",
                "theorem": "نظريات ومبرهنات رياضية",
                "math_concept": "مفاهيم ومصطلحات رياضية",
                "unit": "وحدات قياس",
            },
            "default_plural": "مفاهيم وعلماء رياضيات",
        },
        "languages-words": {
            "entities": filter_tags(lang_edu_raw, {"language", "script"}) + lang_extra_raw + riddle_pool,
            "tag_labels": {
                "language": "لغات حية وتاريخية",
                "natural_lang": "لغات بشرية طبيعية",
                "modern_lang": "لغات حديثة متداولة",
                "lang_family": "عائلات ومجموعات لغوية",
                "script": "أنظمة كتابة وأبجديات",
                "hijri_month": "أشهر هجرية بالعربية",
                "greg_month": "أشهر ميلادية",
            },
            "default_plural": "لغات ومصطلحات لغوية",
        },
        "books-literature": {
            "entities": books_raw,
            "tag_labels": {
                "novel": "روايات عالمية وعربية",
                "book": "كتباً ومؤلفات أدبية",
                "writer": "كتّاباً ومؤلفين",
                "poet": "شعراء عرباً وعالميين",
            },
            "default_plural": "كتب ومؤلفات وأدباء",
        },
        "art-painting": {
            "entities": filter_tags(art_arch_raw, {"painter", "painting", "art_movement", "museum"}),
            "tag_labels": {
                "painter": "رسامين وفنانين تشكيليين",
                "painting": "لوحات فنية مشهورة",
                "art_movement": "مدارس وحركات فنية",
                "museum": "متاحف فنية وعالمية",
            },
            "default_plural": "فنون ولوحات ورسامين",
        },
        "fashion": {
            "entities": filter_tags(fashion_trad_raw, {"clothing", "footwear", "designer", "fashion_brand"}),
            "tag_labels": {
                "clothing": "قطع ملابس وأزياء",
                "footwear": "أنواع أحذية",
                "designer": "مصممي أزياء",
                "fashion_brand": "دور وعلامات أزياء",
            },
            "default_plural": "أزياء وموضة",
        },
        "world-traditions": {
            "entities": filter_tags(fashion_trad_raw, {"festival", "dance", "heritage"}),
            "tag_labels": {
                "festival": "مهرجانات واحتفالات شعبية",
                "dance": "رقصات وفنوناً شعبية",
                "heritage": "تقاليد وتراثاً ثقافياً غير مادي",
            },
            "default_plural": "عادات وتقاليد شعوب",
        },
        "mythology": {
            "entities": filter_tags(fashion_trad_raw, {"deity", "myth_creature"}) + myth_extra_raw,
            "tag_labels": {
                "deity": "آلهة وأساطير قديمة",
                "myth_deity_sub": "شخصيات وآلهة أسطورية",
                "myth_char": "شخصيات من الأساطير والملاحم",
                "legendary_fig": "شخصيات أسطورية وتاريخية",
                "myth_place": "أماكن ومدن في الأساطير",
                "myth_creature": "كائنات ومخلوقات أسطورية",
            },
            "default_plural": "شخصيات ومخلوقات أسطورية",
        },
        "business-economy": {
            "entities": filter_tags(brands_raw, {"company", "bank", "currency", "crypto"}),
            "tag_labels": {
                "company": "شركات ومؤسسات اقتصادية",
                "bank": "بنوكاً ومصارف عالمية",
                "currency": "عملات نقدية",
                "crypto": "عملات رقمية مشفرة",
            },
            "default_plural": "شركات وبنوك واقتصاد",
        },
        "tunisia": {
            "entities": tn_gov_entities + tunisia_raw,
            "tag_labels": {
                "tn_gov": "ولايات تونسية",
                "tn_places": "مدناً ومعالم وأماكن في تونس",
                "tn_people": "شخصيات وأعلاماً تونسيين",
            },
            "default_plural": "معالم وأعلام من تونس",
        },
        "arab-world": {
            "entities": arab_country_entities + arab_capital_entities + arab_raw,
            "tag_labels": {
                "arab_country": "دولاً عربية",
                "arab_capital": "عواصم دول عربية",
                "arab_people": "شخصيات وأعلاماً من العالم العربي",
                "arab_places": "مدناً ومعالم في العالم العربي",
            },
            "default_plural": "مدن ومعالم وأعلام عربية",
        },
        "world-records": {
            "entities": filter_tags(art_arch_raw, {"skyscraper", "bridge", "unesco"})
            + filter_tags(geo_raw, {"river", "mountain", "lake", "island"})
            + country_entities,
            "tag_labels": {
                "skyscraper": "ناطحات سحاب وأبراجاً شاهقة",
                "bridge": "جسور ومعابر كبرى",
                "river": "أطول وأشهر أنهار العالم",
                "mountain": "أعلى وأشهر جبال العالم",
                "lake": "بحيرات كبرى في العالم",
                "island": "جزراً كبرى في العالم",
                "country": "دولاً بارزة في العالم",
            },
            "default_plural": "أرقام قياسية ومعالم كبرى",
        },
        "basketball": {
            "entities": bball_raw,
            "tag_labels": {
                "nba_team": "فرق كرة سلة في الدوري الأمريكي NBA",
                "bball_club": "أندية كرة سلة",
                "bball_player": "لاعبي كرة سلة",
            },
            "default_plural": "أندية ولاعبي كرة سلة",
        },
        "formula-1": {
            "entities": f1_raw,
            "tag_labels": {
                "f1_driver": "سائقين في سباقات فورمولا 1",
                "f1_team": "فرق ومصنّعي فورمولا 1",
                "f1_circuit": "حلبات سباق فورمولا 1",
                "f1_gp": "سباقات جائزة كبرى في فورمولا 1",
            },
            "default_plural": "سائقين وفرق فورمولا 1",
        },
        "tennis": {
            "entities": tennis_raw,
            "tag_labels": {
                "tennis_player": "لاعبي ولاعبات تنس",
                "tennis_tournament": "بطولات تنس عالمية",
            },
            "default_plural": "لاعبي وبطولات تنس",
        },
        "desserts": {
            "entities": desserts_raw,
            "tag_labels": {
                "dessert": "حلويات شرقية وغربية",
                "dessert_sub": "أنواع حلويات",
                "cake": "أنواع كعك وكيك",
                "cake_sub": "أنواع تورتة وكيك",
                "pastry": "معجنات وحلويات مخبوزة",
                "pastry_sub": "فطائر وحلويات",
                "confection": "سكاكر وشوكولاتة",
                "ice_cream": "أنواع مثلجات وآيس كريم",
            },
            "default_plural": "حلويات ومعجنات",
        },
        "cooking-recipes": {
            "entities": cooking_raw + filter_tags(food_raw, {"dish", "spice", "sauce"}),
            "tag_labels": {
                "technique": "تقنيات وطرق طهي",
                "technique_sub": "أساليب طبخ",
                "utensil": "أدوات ومعدات مطبخ",
                "utensil_sub": "أواني مطبخ",
                "cookware": "أواني طهي",
                "sauce": "صلصات وتتبيلات",
                "dairy": "منتجات ألبان للطبخ",
                "herb": "أعشاباً عطرية للطبخ",
                "ingredient": "مكونات ومواد غذائية للطبخ",
                "dish": "أطباقاً ووصفات طعام",
                "spice": "بهارات وتوابل",
            },
            "default_plural": "مكونات وأدوات وطرق طبخ",
        },
        "drinks": {
            "entities": drinks_raw + drinks_extra_raw,
            "tag_labels": {
                "drink": "مشروبات متنوعة",
                "drink_sub": "أنواع مشروبات",
                "beverage_sub": "أنواع مشروبات وعصائر عالمية",
                "hot_drink": "مشروبات ساخنة",
                "cocktail": "كوكتيلات ومشروبات ممزوجة",
                "tea_drink": "مشروبات شاي وأعشاب",
                "coffee_drink": "مشروبات قهوة وإسبريسو",
                "coffee": "أنواع قهوة",
                "tea": "أنواع شاي",
                "juice": "عصائر طبيعية",
                "soft_drink": "مشروبات غازية",
                "nonalcoholic": "مشروبات ساخنة وباردة",
            },
            "default_plural": "مشروبات وعصائر",
        },
        "professions": {
            "entities": filter_tags(lang_edu_raw, {"profession", "occupation"}),
            "tag_labels": {
                "profession": "مهناً وحرفاً",
                "occupation": "وظائف وتخصصات مهنية",
            },
            "default_plural": "مهن ووظائف",
        },
        "education": {
            "entities": filter_tags(lang_edu_raw, {"university", "discipline"}),
            "tag_labels": {
                "university": "جامعات ومعاهد عليا",
                "discipline": "تخصصات ومواد دراسية",
            },
            "default_plural": "جامعات وتخصصات تعليمية",
        },
        "transportation": {
            "entities": filter_tags(cars_raw, {"airline", "airport", "aircraft", "ship"}),
            "tag_labels": {
                "airline": "شركات طيران",
                "airport": "مطارات دولية",
                "aircraft": "طائرات ومركبات جوية",
                "ship": "سفناً ووسائل نقل بحري",
            },
            "default_plural": "وسائل نقل ومطارات",
        },
        "architecture": {
            "entities": filter_tags(art_arch_raw, {"arch_style", "skyscraper", "bridge", "castle", "mosque", "architect"}),
            "tag_labels": {
                "arch_style": "طرزاً ومدارس معمارية",
                "skyscraper": "ناطحات سحاب ومباني شاهقة",
                "bridge": "جسور ومعابر معمارية",
                "castle": "قلاعاً وحصوناً تاريخية",
                "mosque": "مساجد وجوامع مشهورة",
                "architect": "معماريين ومهندسين",
            },
            "default_plural": "معالم وطرز معمارية",
        },
        "famous-landmarks": {
            "entities": filter_tags(art_arch_raw, {"unesco", "landmark", "castle", "mosque", "museum"}),
            "tag_labels": {
                "unesco": "مواقع تراث عالمي",
                "landmark": "معالم سياحية وأثرية شهيرة",
                "castle": "قصوراً وقلاعاً شهيرة",
                "mosque": "مساجد تاريخية",
                "museum": "متاحف شهيرة",
            },
            "default_plural": "معالم سياحية وأثرية",
        },
        "currencies": {
            "entities": currency_entities + filter_tags(brands_raw, {"currency", "crypto"}),
            "tag_labels": {
                "currency": "عملات رسمية لدول العالم",
                "crypto": "عملات رقمية",
            },
            "default_plural": "عملات عالمية",
        },
        "flags": {
            "entities": flag_entities + country_entities,
            "tag_labels": {
                "flag_country": "دولاً تتميز أعلامها برموز أو ألوان محددة",
                "country": "دولاً في العالم يمكن التعرف على أعلامها",
            },
            "default_plural": "دولاً وأعلاماً وطنية",
        },
        "olympic-games": {
            "entities": filter_tags(sports_raw, {"olympic_sport", "olympic_games", "stadium"}),
            "tag_labels": {
                "olympic_sport": "رياضات أولمبية معتمدة",
                "olympic_games": "دورات ألعاب أولمبية",
                "stadium": "ملاعب ومنشآت رياضية",
            },
            "default_plural": "رياضات ودورات أولمبية",
        },
        "animals-of-the-world": {
            "entities": animals_raw + filter_tags(nature_raw, {"park"}),
            "tag_labels": {
                "mammal_sub": "ثدييات برية وبحرية حول العالم",
                "bird_sub": "طيور حول العالم",
                "dog_breed": "سلالات كلاب عالمية",
                "animal_taxon": "حيوانات من قارات العالم",
                "park": "محميات طبيعية للحيوانات",
            },
            "default_plural": "حيوانات ومحميات حول العالم",
        },
        "history-of-technology": {
            "entities": filter_tags(tech_raw, {"prog_lang", "os", "tech_company"}) + filter_tags(inventions_raw, {"inventor", "machine", "electronic_device"}),
            "tag_labels": {
                "prog_lang": "لغات برمجة في تاريخ الحوسبة",
                "os": "أنظمة تشغيل تاريخية وحديثة",
                "tech_company": "شركات رائدة في تاريخ التقنية",
                "inventor": "مخترعين ورواد تكنولوجيا",
                "machine": "آلات وأجهزة عبر التاريخ",
                "electronic_device": "أجهزة إلكترونية تاريخية",
            },
            "default_plural": "اختراعات ورواد في تاريخ التقنية",
        },
        "cartoons-anime": {
            "entities": anime_raw,
            "tag_labels": {
                "anime": "مسلسلات أنمي يابانية",
                "anime_series": "سلاسل وأفلام أنمي",
                "manga": "أعمال مانجا يابانية",
                "manga_series": "سلاسل مانجا مشهورة",
                "animated_series": "مسلسلات كرتون ورسوم متحركة",
                "animated_film": "أفلام كرتون ورسوم متحركة",
                "animated_char": "شخصيات كرتونية وأنمي شهيرة",
            },
            "default_plural": "أعمال وشخصيات كرتون وأنمي",
        },
    }

    return configs


def generate_candidates_for_category(cat_id: str, cfg: dict, global_seen_prompts: set[str]) -> list[dict]:
    entities = dedupe_entities(cfg["entities"])
    tag_labels: dict[str, str] = cfg.get("tag_labels", {})
    default_plural: str = cfg.get("default_plural", "عناصر")
    candidates: list[dict] = []
    local_seen = set()

    def add_candidate(prompt_ar: str, matched: list[dict], diff_score: int, note: str):
        prompt_clean = re.sub(r"\s+", " ", prompt_ar).strip()
        if not prompt_clean.startswith("كم تقدر تذكر "):
            prompt_clean = f"كم تقدر تذكر {prompt_clean}"
        if not prompt_clean.endswith("؟"):
            prompt_clean = f"{prompt_clean}؟"
        norm_p = normalize_ar(prompt_clean)
        if norm_p in local_seen or norm_p in global_seen_prompts:
            return
        deduped = dedupe_entities(matched)
        if len(deduped) < 8:
            return
        local_seen.add(norm_p)
        candidates.append(
            {
                "categoryId": cat_id,
                "promptAr": prompt_clean,
                "promptNorm": norm_p,
                "diffScore": diff_score,
                "answers": to_structured_answers(deduped, cap=100),
                "validationNote": note,
            }
        )

    # 0. Direct curated questions (e.g. Riddles)
    for prompt_ar, ents, diff_str in cfg.get("direct_questions", []):
        score = 1 if diff_str == "easy" else 2 if diff_str == "medium" else 3
        add_candidate(prompt_ar, ents, score, "curated-verified-set")

    # Group entities by tag
    by_tag: dict[str, list[dict]] = defaultdict(list)
    for ent in entities:
        for t in ent.get("tags", []):
            by_tag[t].append(ent)

    # Tier 1A: Broad tag pools
    for tag, ents in sorted(by_tag.items(), key=lambda kv: -len(kv[1])):
        label = tag_labels.get(tag, default_plural)
        add_candidate(f"كم تقدر تذكر {label}؟", ents, 1, f"wikidata-tag:{tag}")

    # Tier 1B: By Continent
    by_continent: dict[str, list[dict]] = defaultdict(list)
    for ent in entities:
        for cont in ent.get("continents", []):
            if is_clean_label(cont):
                by_continent[cont].append(ent)
    for cont, ents in sorted(by_continent.items(), key=lambda kv: -len(kv[1])):
        add_candidate(f"كم تقدر تذكر {default_plural} في قارة {cont}؟", ents, 1, f"continent:{cont}")

    # Tier 1C: By Country
    by_country: dict[str, list[dict]] = defaultdict(list)
    for ent in entities:
        for c in ent.get("countries", []):
            if is_clean_label(c):
                by_country[c].append(ent)
    for country, ents in sorted(by_country.items(), key=lambda kv: -len(kv[1])):
        add_candidate(f"كم تقدر تذكر {default_plural} من {country}؟", ents, 2 if len(ents) < 35 else 1, f"country:{country}")

    # Tier 1D: By Group/Genre/Feature/Position
    by_group: dict[str, list[dict]] = defaultdict(list)
    for ent in entities:
        for g in ent.get("groups", []):
            if is_clean_label(g):
                by_group[g].append(ent)
    for grp, ents in sorted(by_group.items(), key=lambda kv: -len(kv[1])):
        if cat_id == "flags":
            add_candidate(f"كم تقدر تذكر دولاً يضم علمها {grp}؟", ents, 1 if len(ents) >= 20 else 2, f"flag:{grp}")
        elif cat_id == "tunisia":
            add_candidate(f"كم تقدر تذكر {default_plural} ضمن تصنيف ({grp})؟", ents, 2, f"tn-group:{grp}")
        else:
            add_candidate(f"كم تقدر تذكر {default_plural} ترتبط بـ ({grp})؟", ents, 2, f"group:{grp}")

    # Tier 1E: By Decade / Century
    by_decade: dict[int, list[dict]] = defaultdict(list)
    by_century: dict[int, list[dict]] = defaultdict(list)
    for ent in entities:
        for y in ent.get("years", []):
            if 1900 <= y <= 2029:
                by_decade[(y // 10) * 10].append(ent)
            if 1000 <= y <= 2099:
                by_century[(y - 1) // 100 + 1].append(ent)
    for dec, ents in sorted(by_decade.items()):
        dec_name = DECADE_NAMES_AR.get(dec, f"عقد {dec}")
        add_candidate(f"كم تقدر تذكر {default_plural} من {dec_name}؟", ents, 2, f"decade:{dec}")
    for cent, ents in sorted(by_century.items()):
        add_candidate(f"كم تقدر تذكر {default_plural} من القرن {cent}؟", ents, 3, f"century:{cent}")

    # Tier 2: Semantic Intersections (Tag x Country, Tag x Continent, Tag x Group, Tag x Decade)
    for tag, tag_ents in by_tag.items():
        t_label = tag_labels.get(tag, default_plural)
        # Tag x Continent
        t_cont: dict[str, list[dict]] = defaultdict(list)
        t_cnt: dict[str, list[dict]] = defaultdict(list)
        t_grp: dict[str, list[dict]] = defaultdict(list)
        t_dec: dict[int, list[dict]] = defaultdict(list)
        for ent in tag_ents:
            for cont in ent.get("continents", []):
                if is_clean_label(cont):
                    t_cont[cont].append(ent)
            for c in ent.get("countries", []):
                if is_clean_label(c):
                    t_cnt[c].append(ent)
            for g in ent.get("groups", []):
                if is_clean_label(g):
                    t_grp[g].append(ent)
            for y in ent.get("years", []):
                if 1920 <= y <= 2029:
                    t_dec[(y // 10) * 10].append(ent)

        for cont, ents in sorted(t_cont.items(), key=lambda kv: -len(kv[1])):
            add_candidate(f"كم تقدر تذكر {t_label} في قارة {cont}؟", ents, 1 if len(ents) >= 25 else 2, f"tag-cont:{tag}:{cont}")
        for c, ents in sorted(t_cnt.items(), key=lambda kv: -len(kv[1])):
            add_candidate(f"كم تقدر تذكر {t_label} في {c}؟", ents, 2 if len(ents) >= 18 else 3, f"tag-country:{tag}:{c}")
        for g, ents in sorted(t_grp.items(), key=lambda kv: -len(kv[1])):
            add_candidate(f"كم تقدر تذكر {t_label} من فئة ({g})؟", ents, 2, f"tag-group:{tag}:{g}")
        for dec, ents in sorted(t_dec.items()):
            dec_name = DECADE_NAMES_AR.get(dec, f"عقد {dec}")
            add_candidate(f"كم تقدر تذكر {t_label} من {dec_name}؟", ents, 3, f"tag-decade:{tag}:{dec}")

    # Tier 3: Verified Lexical & Structural Facets (only used to ensure full 500 if semantic < 500)
    if len(candidates) < 520:
        sub_pools: list[tuple[str, list[dict]]] = [(default_plural, entities)]
        for tag, tag_ents in sorted(by_tag.items(), key=lambda kv: -len(kv[1])):
            if len(tag_ents) >= 12:
                sub_pools.append((tag_labels.get(tag, default_plural), tag_ents))
        for cont, cont_ents in sorted(by_continent.items(), key=lambda kv: -len(kv[1])):
            if len(cont_ents) >= 12:
                sub_pools.append((f"{default_plural} في قارة {cont}", cont_ents))
        for grp, grp_ents in sorted(by_group.items(), key=lambda kv: -len(kv[1]))[:12]:
            if len(grp_ents) >= 12:
                sub_pools.append((f"{default_plural} ضمن ({grp})", grp_ents))
        for c, cnt_ents in sorted(by_country.items(), key=lambda kv: -len(kv[1]))[:12]:
            if len(cnt_ents) >= 12:
                sub_pools.append((f"{default_plural} من {c}", cnt_ents))

        # 3A: Word-count structure
        for pool_label, pool_ents in sub_pools:
            one_word = [e for e in pool_ents if len(e["ar"].split()) == 1]
            multi_word = [e for e in pool_ents if len(e["ar"].split()) >= 2]
            add_candidate(f"كم تقدر تذكر {pool_label} يتكون اسمها من كلمة واحدة؟", one_word, 1, "lex:one-word")
            add_candidate(f"كم تقدر تذكر {pool_label} يتكون اسمها من كلمتين فأكثر؟", multi_word, 2, "lex:multi-word")

        # 3B: Arabic starting letter
        for pool_label, pool_ents in sub_pools:
            by_first: dict[str, list[dict]] = defaultdict(list)
            for e in pool_ents:
                b = first_arabic_letter_bucket(e["ar"])
                if b:
                    by_first[b].append(e)
            for ltr, ltr_name in ARABIC_LETTERS:
                if len(by_first[ltr]) >= 8:
                    add_candidate(
                        f"كم تقدر تذكر {pool_label} يبدأ اسمها بحرف {ltr_name}؟",
                        by_first[ltr],
                        2 if len(by_first[ltr]) >= 16 else 3,
                        f"lex:ar-start:{ltr}",
                    )
                if len(candidates) >= 650:
                    break
            if len(candidates) >= 650:
                break

        # 3C: Arabic ending letter (if still < 520)
        if len(candidates) < 520:
            for pool_label, pool_ents in sub_pools:
                by_last: dict[str, list[dict]] = defaultdict(list)
                for e in pool_ents:
                    b = last_arabic_letter_bucket(e["ar"])
                    if b:
                        by_last[b].append(e)
                for ltr, ltr_name in ARABIC_LETTERS:
                    if len(by_last[ltr]) >= 8:
                        add_candidate(
                            f"كم تقدر تذكر {pool_label} ينتهي اسمها بحرف {ltr_name}؟",
                            by_last[ltr],
                            3,
                            f"lex:ar-end:{ltr}",
                        )
                    if len(candidates) >= 650:
                        break
                if len(candidates) >= 650:
                    break

        # 3D: English starting letter (if still < 520)
        if len(candidates) < 520:
            for pool_label, pool_ents in sub_pools:
                by_en: dict[str, list[dict]] = defaultdict(list)
                for e in pool_ents:
                    el = first_english_letter(e.get("en", ""))
                    if el:
                        by_en[el].append(e)
                for ch in ENGLISH_LETTERS:
                    if len(by_en[ch]) >= 8:
                        add_candidate(
                            f"كم تقدر تذكر {pool_label} يبدأ اسمها بالإنجليزية بحرف {ch}؟",
                            by_en[ch],
                            3,
                            f"lex:en-start:{ch}",
                        )
                    if len(candidates) >= 650:
                        break
                if len(candidates) >= 650:
                    break

        # 3E: Arabic contains letter (last resort for ultra-narrow domains while remaining 100% objective)
        if len(candidates) < 520:
            for pool_label, pool_ents in sub_pools:
                for ltr, ltr_name in ARABIC_LETTERS:
                    norm_l = normalize_ar(ltr)
                    matched = [e for e in pool_ents if norm_l in normalize_ar(e["ar"])]
                    if len(matched) >= 8:
                        add_candidate(
                            f"كم تقدر تذكر {pool_label} يحتوي اسمها على حرف {ltr_name}؟",
                            matched,
                            3,
                            f"lex:ar-contains:{ltr}",
                        )
                    if len(candidates) >= 620:
                        break
                if len(candidates) >= 620:
                    break

        # 3F: Disjoint Arabic starting letter pairs (e.g., "بحرف الباء أو التاء") when needed
        if len(candidates) < 520:
            letter_pairs = [
                ("أ", "ب", "الألف أو الباء"),
                ("ت", "ث", "التاء أو الثاء"),
                ("ج", "ح", "الجيم أو الحاء"),
                ("خ", "د", "الخاء أو الدال"),
                ("ذ", "ر", "الذال أو الراء"),
                ("ز", "س", "الزاي أو السين"),
                ("ش", "ص", "الشين أو الصاد"),
                ("ض", "ط", "الضاد أو الطاء"),
                ("ع", "غ", "العين أو الغين"),
                ("ف", "ق", "الفاء أو القاف"),
                ("ك", "ل", "الكاف أو اللام"),
                ("م", "ن", "الميم أو النون"),
                ("ه", "و", "الهاء أو الواو"),
                ("ي", "أ", "الياء أو الألف"),
                ("ب", "ت", "الباء أو التاء"),
                ("ح", "خ", "الحاء أو الخاء"),
                ("د", "ر", "الدال أو الراء"),
                ("س", "ش", "السين أو الشين"),
                ("ص", "ع", "الصاد أو العين"),
                ("ف", "ك", "الفاء أو الكاف"),
                ("ل", "م", "اللام أو الميم"),
                ("ن", "و", "النون أو الواو"),
                ("ج", "س", "الجيم أو السين"),
                ("م", "ب", "الميم أو الباء"),
                ("ع", "ق", "العين أو القاف"),
                ("ت", "ن", "التاء أو النون"),
                ("ر", "م", "الراء أو الميم"),
                ("ك", "ق", "الكاف أو القاف"),
            ]
            for pool_label, pool_ents in sub_pools:
                for l1, l2, pair_name in letter_pairs:
                    matched = [
                        e
                        for e in pool_ents
                        if first_arabic_letter_bucket(e["ar"]) in (l1, l2)
                    ]
                    if len(matched) >= 8:
                        add_candidate(
                            f"كم تقدر تذكر {pool_label} يبدأ اسمها بحرف {pair_name}؟",
                            matched,
                            2,
                            f"lex:ar-pair:{l1}-{l2}",
                        )
                    if len(candidates) >= 600:
                        break
                if len(candidates) >= 600:
                    break

        # 3G: Disjoint Arabic ending letter pairs & English starting letter pairs (when < 520)
        if len(candidates) < 520:
            for pool_label, pool_ents in sub_pools:
                for l1, l2, pair_name in letter_pairs:
                    matched_end = [
                        e for e in pool_ents if last_arabic_letter_bucket(e["ar"]) in (l1, l2)
                    ]
                    if len(matched_end) >= 8:
                        add_candidate(
                            f"كم تقدر تذكر {pool_label} ينتهي اسمها بحرف {pair_name}؟",
                            matched_end,
                            3,
                            f"lex:ar-end-pair:{l1}-{l2}",
                        )
                    if len(candidates) >= 580:
                        break
                if len(candidates) >= 580:
                    break

        if len(candidates) < 520:
            en_pairs = [
                ("A", "B"), ("C", "D"), ("E", "F"), ("G", "H"), ("I", "J"),
                ("K", "L"), ("M", "N"), ("O", "P"), ("Q", "R"), ("S", "T"),
                ("U", "V"), ("W", "X"), ("Y", "Z"), ("A", "C"), ("B", "D"),
                ("M", "S"), ("P", "T"), ("L", "R"), ("G", "K"), ("F", "H"),
            ]
            for pool_label, pool_ents in sub_pools:
                for e1, e2 in en_pairs:
                    matched_en = [
                        e for e in pool_ents if first_english_letter(e.get("en", "")) in (e1, e2)
                    ]
                    if len(matched_en) >= 8:
                        add_candidate(
                            f"كم تقدر تذكر {pool_label} يبدأ اسمها بالإنجليزية بحرف {e1} أو {e2}؟",
                            matched_en,
                            3,
                            f"lex:en-pair:{e1}-{e2}",
                        )
                    if len(candidates) >= 580:
                        break
                if len(candidates) >= 580:
                    break

        # 3H: Combined word-length + starting letter/pair for ultra-compact pools
        if len(candidates) < 520:
            for pool_label, pool_ents in sub_pools:
                for min_len, max_len, len_desc in [
                    (2, 6, "من 6 أحرف فأقل"),
                    (7, 12, "من 7 إلى 12 حرفاً"),
                    (8, 50, "من 8 أحرف فأكثر"),
                    (2, 8, "من 8 أحرف فأقل"),
                    (5, 10, "من 5 إلى 10 أحرف"),
                ]:
                    subset = [e for e in pool_ents if min_len <= len(normalize_ar(e["ar"]).replace(" ", "")) <= max_len]
                    add_candidate(f"كم تقدر تذكر {pool_label} يتكون اسمها {len_desc}؟", subset, 3, f"lex:len:{min_len}-{max_len}")
                    for ltr, ltr_name in ARABIC_LETTERS:
                        sub2 = [e for e in subset if first_arabic_letter_bucket(e["ar"]) == ltr]
                        if len(sub2) >= 8:
                            add_candidate(
                                f"كم تقدر تذكر {pool_label} يبدأ بحرف {ltr_name} ويتكون {len_desc}؟",
                                sub2,
                                3,
                                f"lex:len-start:{min_len}-{ltr}",
                            )
                        if len(candidates) >= 560:
                            break
                    if len(candidates) >= 560:
                        break
                if len(candidates) >= 560:
                    break

    return candidates


def select_balanced_500(cat_id: str, candidates: list[dict], global_seen_prompts: set[str]) -> list[dict]:
    """Selects exact 167 Easy, 167 Medium, 166 Hard = 500 questions per category."""
    if len(candidates) < 500:
        raise RuntimeError(f"Category '{cat_id}' only generated {len(candidates)} valid candidates (< 500)!")

    # Rank candidates: semantic facets before lexical, larger answer pools favored for Easy
    def sort_key(c: dict):
        is_lex = 1 if c["validationNote"].startswith("lex:") else 0
        return (c["diffScore"], is_lex, -len(c["answers"]))

    ordered = sorted(candidates, key=sort_key)

    # First 500 sorted by difficulty score (1 -> 2 -> 3)
    chosen = ordered[:500]
    # Assign exact balanced buckets: 167 easy, 167 medium, 166 hard
    result = []
    for idx, c in enumerate(chosen):
        if idx < 167:
            diff = "easy"
        elif idx < 334:
            diff = "medium"
        else:
            diff = "hard"

        global_seen_prompts.add(c["promptNorm"])
        result.append(
            {
                "id": f"q-{cat_id}-{diff}-{idx+1:03d}",
                "categoryId": cat_id,
                "difficulty": diff,
                "promptAr": c["promptAr"],
                "answers": c["answers"],
                "explanation": f"إجمالي الإجابات الموثقة في السؤال: {len(c['answers'])}",
                "validationNote": c["validationNote"],
                "source": "wikidata+curated",
            }
        )
    return result


def main():
    pools = build_category_pools()
    global_seen_prompts: set[str] = set()
    all_questions: list[dict] = []
    per_cat_stats = {}

    for cat in CATEGORIES:
        cat_id = cat["id"]
        cfg = pools[cat_id]
        candidates = generate_candidates_for_category(cat_id, cfg, global_seen_prompts)
        selected = select_balanced_500(cat_id, candidates, global_seen_prompts)
        all_questions.extend(selected)
        per_cat_stats[cat_id] = {
            "total": len(selected),
            "candidatesGenerated": len(candidates),
            "easy": sum(1 for q in selected if q["difficulty"] == "easy"),
            "medium": sum(1 for q in selected if q["difficulty"] == "medium"),
            "hard": sum(1 for q in selected if q["difficulty"] == "hard"),
            "minAnswers": min(len(q["answers"]) for q in selected),
        }
        print(
            f"[gen] {cat_id:24s} -> 500/500 (pool={len(candidates):4d}, minAns={per_cat_stats[cat_id]['minAnswers']})"
        )

    out_path = DATA_DIR / "question_bank.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump({"categories": CATEGORIES, "questions": all_questions}, f, ensure_ascii=False)

    print(f"\nGenerated {len(all_questions)} total questions across {len(CATEGORIES)} categories -> {out_path}")


if __name__ == "__main__":
    main()
