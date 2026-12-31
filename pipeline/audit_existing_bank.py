"""Audits the existing 25,000-question bank against strict factual & playability criteria.
Distinguishes structural validity from genuine factual & gameplay quality.
"""

import json
import re
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BANK_PATH = ROOT / "data" / "question_bank.json"
OUT_PATH = ROOT / "data" / "existing_audit_report.json"

AWKWARD_TOKENS = [
    "ترتبط بـ (إنسان)",
    "ترتبط بـ (ذكر)",
    "ترتبط بـ (أنثى)",
    "ترتبط بـ (أصنوفة)",
    "ترتبط بـ (كيان إقليمي",
    "ترتبط بـ (بلدية",
    "ترتبط بـ (معتمدية",
    "ترتبط بـ (قرية",
    "ضمن تصنيف (قرية",
    "من فئة (إنسان)",
]

TODAY = date.today().isoformat()


def classify_existing_question(q: dict) -> tuple[str, str]:
    note = q.get("validationNote", "") or ""
    prompt = (q.get("promptAr", "") or "").strip()
    answers = q.get("answers", [])

    # 1. Artificial lexical / letter-length filler -> REJECTED
    if note.startswith("lex:"):
        return "REJECTED", "Artificial letter/word-length lexical constraint rather than factual knowledge"

    # 2. Too few answers for realistic auction play -> REJECTED
    if len(answers) < 8:
        return "REJECTED", f"Insufficient verified answers ({len(answers)} < 8)"

    # 3. Awkward or overly generic Wikidata class artifacts -> REJECTED
    for tok in AWKWARD_TOKENS:
        if tok in prompt:
            return "REJECTED", f"Awkward or overly broad Wikidata taxonomy phrasing: {tok}"

    # 4. Curated verified sets -> VERIFIED (after format check)
    if note == "curated-verified-set" or note.startswith("flag:"):
        return "VERIFIED", "Verified against curated reference dataset"

    # 5. Wikidata-only questions without independent institutional cross-check or awkward "ترتبط بـ (...)" phrasing
    if "ترتبط بـ (" in prompt or "ضمن تصنيف (" in prompt or "من فئة (" in prompt:
        return "NEEDS REVIEW", "Generic Wikidata relation template; needs natural Arabic rewording and source cross-verification"

    # 6. Clean geographic/tag/country/decade Wikidata facets -> NEEDS REVIEW until cross-verified with Wikipedia/institutional API
    return "NEEDS REVIEW", "Sourced from Wikidata only; requires independent cross-verification and source citation"


def main():
    with open(BANK_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    status_counts = Counter()
    reason_counts = Counter()
    per_cat = defaultdict(Counter)

    for q in data["questions"]:
        status, reason = classify_existing_question(q)
        status_counts[status] += 1
        reason_counts[reason] += 1
        per_cat[q["categoryId"]][status] += 1

    report = {
        "auditedAt": TODAY,
        "totalQuestionsAudited": len(data["questions"]),
        "categoriesCount": len(data["categories"]),
        "summary": dict(status_counts),
        "topReasons": reason_counts.most_common(20),
        "perCategory": {k: dict(v) for k, v in per_cat.items()},
    }

    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    print(json.dumps({k: v for k, v in report.items() if k != "perCategory"}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
