"""Geographic and cultural distribution auditor for Knowledge Auction question banks.

Measures representation across the 7 global regions:
- Africa (target: 20%)
- Asia (target: 20%)
- Europe (target: 20%)
- North America (target: 12%)
- South America (target: 12%)
- Middle East and Arab world (target: 10%)
- Oceania (target: 6%)

Uses boundary-safe country/demonym matching without double counting countries.
Flags categories with excessive single-country concentration and saves JSON reports.
"""

from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RC_PATH = Path(__file__).resolve().parent / "cache" / "sources" / "rest_countries.json"

TARGET_SHARES = {
    "Africa": 20.0,
    "Asia": 20.0,
    "Europe": 20.0,
    "North America": 12.0,
    "South America": 12.0,
    "Middle East & Arab World": 10.0,
    "Oceania": 6.0,
}

# Non-overlapping primary region mapping:
# Arab League nations -> Middle East & Arab World; rest of Africa -> Africa;
# Rest of Asia -> Asia; Europe -> Europe; North/Central America + Caribbean -> North America;
# South America -> South America; Oceania -> Oceania.
ARAB_CCA3 = {
    "DZA", "BHR", "COM", "DJI", "EGY", "IRQ", "JOR", "KWT", "LBN", "LBY",
    "MRT", "MAR", "OMN", "PSE", "QAT", "SAU", "SOM", "SDN", "SYR", "TUN",
    "ARE", "YEM",
}

# Categories intentionally scoped to a specific country/region (exempt from single-country concentration flag)
REGION_SCOPED_CATEGORIES = {"tunisia", "arab-world"}


def _clean_short_country_ar(name: str) -> str:
    for prefix in ("جمهورية ", "مملكة ", "دولة ", "سلطنة ", "إمارة ", "اتحاد ", "جزر "):
        if name.startswith(prefix) and len(name) > len(prefix) + 2:
            return name[len(prefix):].strip()
    return name


def build_geo_matchers() -> tuple[list[tuple[re.Pattern[str], str, str]], dict[str, str]]:
    with open(RC_PATH, "r", encoding="utf-8") as f:
        rc = json.load(f)

    # canonical_country -> region
    country_region: dict[str, str] = {}
    # phrase -> (canonical_country, region)
    phrase_map: dict[str, tuple[str, str]] = {}

    for c in rc:
        cca3 = c.get("cca3", "")
        en = (c.get("name", {}).get("common") or "").strip()
        ar = (c.get("translations", {}).get("ara", {}).get("common") or "").strip()
        reg = c.get("region", "")
        sub = c.get("subregion", "")

        if cca3 in ARAB_CCA3:
            macro = "Middle East & Arab World"
        elif reg == "Africa":
            macro = "Africa"
        elif reg == "Asia":
            macro = "Asia"
        elif reg == "Europe":
            macro = "Europe"
        elif sub == "South America":
            macro = "South America"
        elif reg == "Americas":
            macro = "North America"
        elif reg == "Oceania":
            macro = "Oceania"
        else:
            continue

        canon = en or ar
        if not canon:
            continue
        country_region[canon] = macro

        variants = {en, ar, _clean_short_country_ar(ar)}
        for v in variants:
            v = v.strip()
            if len(v) >= 3:
                phrase_map[v] = (canon, macro)

    # Add curated Arabic demonyms, short names, and common aliases
    alias_entries = [
        ("الولايات المتحدة", "United States", "North America"),
        ("الولايات المتحدة الأمريكية", "United States", "North America"),
        ("أمريكا", "United States", "North America"),
        ("أمريكية", "United States", "North America"),
        ("أمريكي", "United States", "North America"),
        ("أميركا", "United States", "North America"),
        ("USA", "United States", "North America"),
        ("US", "United States", "North America"),
        ("بريطانيا", "United Kingdom", "Europe"),
        ("بريطانية", "United Kingdom", "Europe"),
        ("بريطاني", "United Kingdom", "Europe"),
        ("إنجلترا", "United Kingdom", "Europe"),
        ("إنجليزية", "United Kingdom", "Europe"),
        ("إنجليزي", "United Kingdom", "Europe"),
        ("اسكتلندا", "United Kingdom", "Europe"),
        ("ألمانيا", "Germany", "Europe"),
        ("ألمانية", "Germany", "Europe"),
        ("ألماني", "Germany", "Europe"),
        ("فرنسا", "France", "Europe"),
        ("فرنسية", "France", "Europe"),
        ("فرنسي", "France", "Europe"),
        ("إيطاليا", "Italy", "Europe"),
        ("إيطالية", "Italy", "Europe"),
        ("إيطالي", "Italy", "Europe"),
        ("إسبانيا", "Spain", "Europe"),
        ("إسبانية", "Spain", "Europe"),
        ("إسباني", "Spain", "Europe"),
        ("روسيا", "Russia", "Europe"),
        ("روسية", "Russia", "Europe"),
        ("روسي", "Russia", "Europe"),
        ("الاتحاد السوفيتي", "Russia", "Europe"),
        ("اليابان", "Japan", "Asia"),
        ("يابانية", "Japan", "Asia"),
        ("ياباني", "Japan", "Asia"),
        ("الصين", "China", "Asia"),
        ("صينية", "China", "Asia"),
        ("صيني", "China", "Asia"),
        ("الهند", "India", "Asia"),
        ("هندية", "India", "Asia"),
        ("هندي", "India", "Asia"),
        ("كوريا الجنوبية", "South Korea", "Asia"),
        ("كوريا", "South Korea", "Asia"),
        ("كورية", "South Korea", "Asia"),
        ("تونس", "Tunisia", "Middle East & Arab World"),
        ("التونسية", "Tunisia", "Middle East & Arab World"),
        ("التونسي", "Tunisia", "Middle East & Arab World"),
        ("تونسية", "Tunisia", "Middle East & Arab World"),
        ("تونسي", "Tunisia", "Middle East & Arab World"),
        ("مصر", "Egypt", "Middle East & Arab World"),
        ("مصرية", "Egypt", "Middle East & Arab World"),
        ("مصري", "Egypt", "Middle East & Arab World"),
        ("المغرب", "Morocco", "Middle East & Arab World"),
        ("مغربية", "Morocco", "Middle East & Arab World"),
        ("مغربي", "Morocco", "Middle East & Arab World"),
        ("الجزائر", "Algeria", "Middle East & Arab World"),
        ("جزائرية", "Algeria", "Middle East & Arab World"),
        ("جزائري", "Algeria", "Middle East & Arab World"),
        ("السعودية", "Saudi Arabia", "Middle East & Arab World"),
        ("سعودية", "Saudi Arabia", "Middle East & Arab World"),
        ("سعودي", "Saudi Arabia", "Middle East & Arab World"),
        ("الإمارات", "United Arab Emirates", "Middle East & Arab World"),
        ("إماراتية", "United Arab Emirates", "Middle East & Arab World"),
        ("العراق", "Iraq", "Middle East & Arab World"),
        ("عراقية", "Iraq", "Middle East & Arab World"),
        ("سوريا", "Syria", "Middle East & Arab World"),
        ("سورية", "Syria", "Middle East & Arab World"),
        ("لبنان", "Lebanon", "Middle East & Arab World"),
        ("لبنانية", "Lebanon", "Middle East & Arab World"),
        ("الأردن", "Jordan", "Middle East & Arab World"),
        ("أردنية", "Jordan", "Middle East & Arab World"),
        ("فلسطين", "Palestine", "Middle East & Arab World"),
        ("فلسطينية", "Palestine", "Middle East & Arab World"),
        ("السودان", "Sudan", "Middle East & Arab World"),
        ("سودانية", "Sudan", "Middle East & Arab World"),
        ("ليبيا", "Libya", "Middle East & Arab World"),
        ("ليبية", "Libya", "Middle East & Arab World"),
        ("البرازيل", "Brazil", "South America"),
        ("برازيلية", "Brazil", "South America"),
        ("برازيلي", "Brazil", "South America"),
        ("الأرجنتين", "Argentina", "South America"),
        ("أرجنتينية", "Argentina", "South America"),
        ("أرجنتيني", "Argentina", "South America"),
        ("كولومبيا", "Colombia", "South America"),
        ("كولومبية", "Colombia", "South America"),
        ("تشيلي", "Chile", "South America"),
        ("بيرو", "Peru", "South America"),
        ("فنزويلا", "Venezuela", "South America"),
        ("أوروغواي", "Uruguay", "South America"),
        ("الإكوادور", "Ecuador", "South America"),
        ("نيجيريا", "Nigeria", "Africa"),
        ("نيجيرية", "Nigeria", "Africa"),
        ("كيني", "Kenya", "Africa"),
        ("كينيا", "Kenya", "Africa"),
        ("كينية", "Kenya", "Africa"),
        ("إثيوبيا", "Ethiopia", "Africa"),
        ("إثيوبية", "Ethiopia", "Africa"),
        ("جنوب إفريقيا", "South Africa", "Africa"),
        ("جنوب أفريقيا", "South Africa", "Africa"),
        ("غانا", "Ghana", "Africa"),
        ("غانية", "Ghana", "Africa"),
        ("السنغال", "Senegal", "Africa"),
        ("سنغالية", "Senegal", "Africa"),
        ("الكاميرون", "Cameroon", "Africa"),
        ("ساحل العاج", "Ivory Coast", "Africa"),
        ("كوت ديفوار", "Ivory Coast", "Africa"),
        ("تنزانيا", "Tanzania", "Africa"),
        ("أوغندا", "Uganda", "Africa"),
        ("أستراليا", "Australia", "Oceania"),
        ("أسترالية", "Australia", "Oceania"),
        ("أسترالي", "Australia", "Oceania"),
        ("نيوزيلندا", "New Zealand", "Oceania"),
        ("نيوزيلندية", "New Zealand", "Oceania"),
        ("كندا", "Canada", "North America"),
        ("كندية", "Canada", "North America"),
        ("كندي", "Canada", "North America"),
        ("المكسيك", "Mexico", "North America"),
        ("مكسيكية", "Mexico", "North America"),
        ("مكسيكي", "Mexico", "North America"),
        ("كوبا", "Cuba", "North America"),
        ("كوبية", "Cuba", "North America"),
        ("تركيا", "Turkey", "Asia"),
        ("تركية", "Turkey", "Asia"),
        ("إيران", "Iran", "Asia"),
        ("إيرانية", "Iran", "Asia"),
        ("فارسية", "Iran", "Asia"),
        ("إندونيسيا", "Indonesia", "Asia"),
        ("إندونيسية", "Indonesia", "Asia"),
        ("تايلاند", "Thailand", "Asia"),
        ("فيتنام", "Vietnam", "Asia"),
        ("ماليزيا", "Malaysia", "Asia"),
        ("باكستان", "Pakistan", "Asia"),
        ("بنغلاديش", "Bangladesh", "Asia"),
        ("الفلبين", "Philippines", "Asia"),
        ("كازاخستان", "Kazakhstan", "Asia"),
        ("هولندا", "Netherlands", "Europe"),
        ("هولندية", "Netherlands", "Europe"),
        ("السويد", "Sweden", "Europe"),
        ("سويدية", "Sweden", "Europe"),
        ("سويسرا", "Switzerland", "Europe"),
        ("سويسرية", "Switzerland", "Europe"),
        ("بلجيكا", "Belgium", "Europe"),
        ("بلجيكية", "Belgium", "Europe"),
        ("البرتغال", "Portugal", "Europe"),
        ("برتغالية", "Portugal", "Europe"),
        ("بولندا", "Poland", "Europe"),
        ("بولندية", "Poland", "Europe"),
        ("النمسا", "Austria", "Europe"),
        ("نمساوية", "Austria", "Europe"),
        ("أيرلندا", "Ireland", "Europe"),
        ("اليونان", "Greece", "Europe"),
        ("يونانية", "Greece", "Europe"),
        ("النرويج", "Norway", "Europe"),
        ("نرويجية", "Norway", "Europe"),
        ("الدنمارك", "Denmark", "Europe"),
        ("فنلندا", "Finland", "Europe"),
        ("أوكرانيا", "Ukraine", "Europe"),
        ("التشيك", "Czechia", "Europe"),
        ("رومانيا", "Romania", "Europe"),
        ("المجر", "Hungary", "Europe"),
    ]
    for phrase, canon, macro in alias_entries:
        country_region[canon] = macro
        phrase_map[phrase] = (canon, macro)

    # Region-level phrases (when prompt asks about a whole continent/region without naming a country)
    region_phrases = [
        ("أمريكا الجنوبية", "__REGION__", "South America"),
        ("أمريكا الشمالية", "__REGION__", "North America"),
        ("أمريكا اللاتينية", "__REGION__", "South America"),
        ("أمريكا الوسطى", "__REGION__", "North America"),
        ("منطقة الكاريبي", "__REGION__", "North America"),
        ("جنوب شرق آسيا", "__REGION__", "Asia"),
        ("شرق آسيا", "__REGION__", "Asia"),
        ("جنوب آسيا", "__REGION__", "Asia"),
        ("غرب آسيا", "__REGION__", "Asia"),
        ("آسيا الوسطى", "__REGION__", "Asia"),
        ("العالم العربي", "__REGION__", "Middle East & Arab World"),
        ("الوطن العربي", "__REGION__", "Middle East & Arab World"),
        ("الشرق الأوسط", "__REGION__", "Middle East & Arab World"),
        ("الخليج العربي", "__REGION__", "Middle East & Arab World"),
        ("شمال إفريقيا", "__REGION__", "Middle East & Arab World"),
        ("إفريقيا جنوب الصحراء", "__REGION__", "Africa"),
        ("غرب إفريقيا", "__REGION__", "Africa"),
        ("شرق إفريقيا", "__REGION__", "Africa"),
        ("جنوب إفريقيا", "__REGION__", "Africa"),
        ("وسط إفريقيا", "__REGION__", "Africa"),
        ("إفريقيا", "__REGION__", "Africa"),
        ("أفريقيا", "__REGION__", "Africa"),
        ("إفريقية", "__REGION__", "Africa"),
        ("أفريقية", "__REGION__", "Africa"),
        ("إفريقي", "__REGION__", "Africa"),
        ("أفريقي", "__REGION__", "Africa"),
        ("إفريقيين", "__REGION__", "Africa"),
        ("أفريقيين", "__REGION__", "Africa"),
        ("آسيا", "__REGION__", "Asia"),
        ("آسيوية", "__REGION__", "Asia"),
        ("أوروبا", "__REGION__", "Europe"),
        ("أوروبية", "__REGION__", "Europe"),
        ("أوروبي", "__REGION__", "Europe"),
        ("أوقيانوسيا", "__REGION__", "Oceania"),
        ("المحيط الهادئ", "__REGION__", "Oceania"),
        ("جزر المحيط الهادئ", "__REGION__", "Oceania"),
    ]
    for phrase, canon, macro in region_phrases:
        phrase_map[phrase] = (canon, macro)

    # Historical & regional aliases + long country titles
    extra_titles = [
        ("المملكة المتحدة لبريطانيا العظمى وأيرلندا", "United Kingdom", "Europe"),
        ("مملكة بريطانيا العظمى", "United Kingdom", "Europe"),
        ("جمهورية ألمانيا الاتحادية", "Germany", "Europe"),
        ("ألمانيا النازية", "Germany", "Europe"),
        ("جمهورية فايمار", "Germany", "Europe"),
        ("ألمانيا الغربية", "Germany", "Europe"),
        ("ألمانيا الشرقية", "Germany", "Europe"),
        ("جمهورية الصين الشعبية", "China", "Asia"),
        ("الإمبراطورية الروسية", "Russia", "Europe"),
        ("روسيا القيصرية", "Russia", "Europe"),
        ("الجمهورية الفرنسية الثالثة", "France", "Europe"),
        ("الجمهورية التونسية", "Tunisia", "Middle East & Arab World"),
        ("بايلك تونس", "Tunisia", "Middle East & Arab World"),
        ("الدولة العثمانية", "Turkey", "Asia"),
        ("الإمبراطورية العثمانية", "Turkey", "Asia"),
        ("الدولة العباسية", "__REGION__", "Middle East & Arab World"),
        ("الدولة الأموية", "__REGION__", "Middle East & Arab World"),
        ("الأندلس", "__REGION__", "Middle East & Arab World"),
        ("بابوا غينيا الجديدة", "Papua New Guinea", "Oceania"),
        ("كوريا الجنوبية", "South Korea", "Asia"),
        ("كوريا الشمالية", "North Korea", "Asia"),
        ("جمهورية الكونغو الديمقراطية", "DR Congo", "Africa"),
        ("الكونغو الديمقراطية", "DR Congo", "Africa"),
        ("جمهورية الكونغو", "Republic of the Congo", "Africa"),
        ("جزر القمر", "Comoros", "Middle East & Arab World"),
    ]
    for phrase, canon, macro in extra_titles:
        if canon != "__REGION__":
            country_region[canon] = macro
        phrase_map[phrase] = (canon, macro)

    # Sort longest phrases first so longer compound names win before shorter substrings
    compiled: list[tuple[re.Pattern[str], str, str]] = []
    for phrase in sorted(phrase_map.keys(), key=len, reverse=True):
        canon, macro = phrase_map[phrase]
        pat = re.compile(rf"(?<![\u0621-\u064A\u0671-\u06D3a-zA-Z]){re.escape(phrase)}(?![\u0621-\u064A\u0671-\u06D3a-zA-Z])")
        compiled.append((pat, canon, macro))
    return compiled, country_region


def audit_bank(bank_path: Path, out_path: Path | None = None) -> dict:
    with open(bank_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    qs = data.get("questions", [])
    compiled, _ = build_geo_matchers()

    reg_counts: Counter[str] = Counter()
    cnt_counts: Counter[str] = Counter()
    cat_stats: dict[str, dict] = {}
    per_cat_raw: dict[str, dict] = defaultdict(lambda: {
        "total": 0, "geoScoped": 0, "globalOrNonGeo": 0,
        "regions": Counter(), "countries": Counter(),
    })

    total_geo = 0
    total_non_geo = 0

    # Compound macro-region phrases to strip after matching so inner parts ("أمريكا" inside "أمريكا الجنوبية") do not double match
    for q in qs:
        p = q["promptAr"]
        cid = q["categoryId"]
        per_cat_raw[cid]["total"] += 1

        # Remove already matched span so longer phrases ("أمريكا الجنوبية", "جنوب إفريقيا", "الإمارات العربية المتحدة") mask sub-phrases
        scan = p
        matched_regs: set[str] = set()
        matched_cnts: set[str] = set()
        for pat, canon, macro in compiled:
            if pat.search(scan):
                matched_regs.add(macro)
                if canon != "__REGION__":
                    matched_cnts.add(canon)
                scan = pat.sub(" ", scan)

        # Assign one primary region per question when multiple countries/regions appear?
        # Requirement: "Avoid double-counting countries or forcing geographic labels where they do not make sense."
        # Each matched country counts once; for regional totals, weight equally so each question contributes 1.0 to geoScoped.
        if not matched_regs:
            total_non_geo += 1
            per_cat_raw[cid]["globalOrNonGeo"] += 1
        else:
            total_geo += 1
            per_cat_raw[cid]["geoScoped"] += 1
            w = 1.0 / len(matched_regs)
            for r in matched_regs:
                reg_counts[r] += w
                per_cat_raw[cid]["regions"][r] += w
            for c in matched_cnts:
                cnt_counts[c] += 1
                per_cat_raw[cid]["countries"][c] += 1

    regional_summary = {}
    for reg, target in TARGET_SHARES.items():
        cnt = reg_counts.get(reg, 0.0)
        share = round((cnt * 100.0 / total_geo), 2) if total_geo else 0.0
        regional_summary[reg] = {
            "count": round(cnt, 1),
            "actualSharePct": share,
            "targetSharePct": target,
            "deltaPct": round(share - target, 2),
        }

    flagged_categories = []
    for c in data.get("categories", []):
        cid = c["id"]
        st = per_cat_raw[cid]
        tot = st["total"]
        gs = st["geoScoped"]
        top_cnt = st["countries"].most_common(5)
        reg_dist = {
            r: round((st["regions"].get(r, 0.0) * 100.0 / gs), 1) if gs else 0.0
            for r in TARGET_SHARES
        }
        flags = []
        if cid not in REGION_SCOPED_CATEGORIES:
            if gs >= 10 and top_cnt:
                top_name, top_val = top_cnt[0]
                share_of_geo = (top_val * 100.0 / gs)
                share_of_all = (top_val * 100.0 / tot) if tot else 0
                if share_of_geo > 25.0 and share_of_all > 15.0:
                    flags.append(f"High concentration in {top_name}: {top_val}/{tot} ({share_of_geo:.1f}% of geo-scoped)")
            if gs >= 15 and reg_dist.get("Europe", 0) > 32.0:
                flags.append(f"Europe over-represented ({reg_dist['Europe']}%)")
            if gs >= 15 and reg_dist.get("Africa", 0) < 10.0:
                flags.append(f"Africa under-represented ({reg_dist['Africa']}%)")
        if flags:
            flagged_categories.append({"categoryId": cid, "flags": flags})

        cat_stats[cid] = {
            "total": tot,
            "geoScoped": gs,
            "globalOrNonGeo": st["globalOrNonGeo"],
            "regionPct": reg_dist,
            "topCountries": [{"country": k, "count": v} for k, v in top_cnt],
            "flags": flags,
        }

    report = {
        "totalQuestions": len(qs),
        "categoriesCount": len(data.get("categories", [])),
        "geoScopedQuestions": total_geo,
        "globalOrNonGeoQuestions": total_non_geo,
        "regionalDistribution": regional_summary,
        "topCountries": [{"country": k, "count": v} for k, v in cnt_counts.most_common(30)],
        "flaggedCategoriesCount": len(flagged_categories),
        "flaggedCategories": flagged_categories,
        "perCategory": cat_stats,
    }

    if out_path:
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
    return report


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--bank", default=str(ROOT / "data" / "question_bank.json"))
    parser.add_argument("--out", default=str(ROOT / "data" / "geo_distribution_report.json"))
    args = parser.parse_args()
    rep = audit_bank(Path(args.bank), Path(args.out))
    print(json.dumps({
        "totalQuestions": rep["totalQuestions"],
        "geoScopedQuestions": rep["geoScopedQuestions"],
        "globalOrNonGeoQuestions": rep["globalOrNonGeoQuestions"],
        "regionalDistribution": rep["regionalDistribution"],
        "topCountries": rep["topCountries"][:15],
        "flaggedCategoriesCount": rep["flaggedCategoriesCount"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
