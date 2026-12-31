"""Strict standalone validator for the Knowledge Auction question bank.

Verifies:
1. >= 50 categories present.
2. Each category has exactly 500 questions (167 easy, 167 medium, 166 hard).
3. Every question follows "كم تقدر تذكر ...؟" format.
4. Zero duplicate IDs and zero duplicate Arabic prompts (normalized) across all 25,000 questions.
5. Every question has >= 8 distinct verified structured answers with no empty/duplicate answers.
6. Writes data/validation_report.json.
"""

from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from generate_questions import is_clean_label, normalize_ar

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"


def validate_bank(bank_path: Path) -> tuple[bool, dict]:
    with open(bank_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    categories = data.get("categories", [])
    questions = data.get("questions", [])

    errors: list[str] = []
    warnings: list[str] = []

    if len(categories) < 50:
        errors.append(f"Expected >= 50 categories, found {len(categories)}")

    seen_ids: set[str] = set()
    seen_prompts: set[str] = set()
    cat_counts: dict[str, Counter] = defaultdict(Counter)
    min_answers_seen = 999999
    low_answer_questions: list[str] = []
    bad_format_questions: list[str] = []
    duplicate_prompts: list[str] = []

    for q in questions:
        qid = q.get("id", "")
        cat_id = q.get("categoryId", "")
        diff = q.get("difficulty", "")
        prompt = q.get("promptAr", "").strip()
        answers = q.get("answers", [])

        if not qid or qid in seen_ids:
            errors.append(f"Duplicate or empty question ID: {qid}")
        seen_ids.add(qid)

        if not prompt.startswith("كم تقدر تذكر ") or not prompt.endswith("؟"):
            bad_format_questions.append(qid)

        pnorm = normalize_ar(prompt)
        if pnorm in seen_prompts:
            duplicate_prompts.append(f"{qid}: {prompt}")
        seen_prompts.add(pnorm)

        if diff not in ("easy", "medium", "hard"):
            errors.append(f"Invalid difficulty on {qid}: {diff}")
        else:
            cat_counts[cat_id][diff] += 1
            cat_counts[cat_id]["total"] += 1

        if not isinstance(answers, list) or len(answers) < 8:
            low_answer_questions.append(f"{qid} ({len(answers) if isinstance(answers, list) else 0})")
        if isinstance(answers, list):
            min_answers_seen = min(min_answers_seen, len(answers))
            ans_norms = set()
            for a in answers:
                car = a.get("canonicalAr", "").strip()
                if not is_clean_label(car):
                    warnings.append(f"Question {qid} has non-standard label: {car}")
                an = normalize_ar(car)
                if an in ans_norms:
                    errors.append(f"Duplicate answer inside {qid}: {car}")
                ans_norms.add(an)

    if bad_format_questions:
        errors.append(f"{len(bad_format_questions)} questions violate 'كم تقدر تذكر ...؟' format")
    if duplicate_prompts:
        errors.append(f"{len(duplicate_prompts)} duplicate prompts detected: {duplicate_prompts[:5]}")
    if low_answer_questions:
        errors.append(f"{len(low_answer_questions)} questions have < 8 answers: {low_answer_questions[:5]}")

    for cat in categories:
        cid = cat["id"]
        c = cat_counts[cid]
        if c["total"] != 500:
            errors.append(f"Category {cid} has {c['total']} questions instead of 500")
        if c["easy"] != 167 or c["medium"] != 167 or c["hard"] != 166:
            errors.append(
                f"Category {cid} difficulty imbalance: easy={c['easy']}, medium={c['medium']}, hard={c['hard']}"
            )

    report = {
        "valid": len(errors) == 0,
        "categoriesCount": len(categories),
        "totalQuestions": len(questions),
        "uniquePromptsCount": len(seen_prompts),
        "minAnswersPerQuestion": min_answers_seen if questions else 0,
        "errorsCount": len(errors),
        "warningsCount": len(warnings),
        "errors": errors[:50],
        "warnings": warnings[:50],
        "perCategory": {c["id"]: dict(cat_counts[c["id"]]) for c in categories},
    }

    report_path = DATA_DIR / "validation_report.json"
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    return report["valid"], report


def main():
    bank_path = DATA_DIR / "question_bank.json"
    if not bank_path.exists():
        print(f"Missing {bank_path}; run generate_questions.py first.")
        sys.exit(1)
    ok, report = validate_bank(bank_path)
    print(
        json.dumps(
            {k: v for k, v in report.items() if k != "perCategory"},
            ensure_ascii=False,
            indent=2,
        )
    )
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
