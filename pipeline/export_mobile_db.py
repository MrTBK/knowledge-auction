"""Exports a compact, indexed, gzipped SQLite database for the standalone offline Android app."""

import gzip
import json
import os
import sqlite3
import unicodedata
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BANK_PATH = ROOT / "data" / "question_bank.json"
OUT_GZ = ROOT / "android-app" / "app" / "src" / "main" / "assets" / "ka_mobile.bin"
TMP_DB = ROOT / "android-app" / "app" / "src" / "main" / "assets" / "ka_mobile.db"

ARABIC_DIACRITICS_RE = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06DC\u06DF-\u06E8\u06EA-\u06ED]")
TATWEEL_RE = re.compile(r"\u0640")
PUNCT_RE = re.compile(r"[\u060C\u061B\u061F.,!?;:'\"()\[\]{}\-_/\\|«»<>@#$%^&*+=~`]")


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


def main():
    OUT_GZ.parent.mkdir(parents=True, exist_ok=True)
    if TMP_DB.exists():
        TMP_DB.unlink()

    with open(BANK_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    ans_pool = {}
    ans_rows = []
    q_rows = []

    for q in data["questions"]:
        refs = []
        for a in q["answers"]:
            key = (a["canonicalAr"], a.get("canonicalEn") or "", tuple(a.get("aliases") or []))
            if key not in ans_pool:
                idx = len(ans_rows)
                ans_pool[key] = idx
                ans_rows.append(
                    (
                        idx,
                        a["id"],
                        a["canonicalAr"],
                        a.get("canonicalEn") or "",
                        json.dumps(a.get("aliases") or [], ensure_ascii=False, separators=(",", ":")),
                        a.get("sourceId") or "",
                    )
                )
            refs.append(ans_pool[key])
        q_rows.append(
            (
                q["id"],
                q["categoryId"],
                q["difficulty"],
                q["promptAr"],
                normalize_ar(q["promptAr"]),
                json.dumps(refs, separators=(",", ":")),
                len(refs),
                q.get("explanation") or "",
                q.get("validationNote") or "",
                json.dumps(q.get("sources") or [], ensure_ascii=False) if q.get("sources") else (q.get("source") or "verified"),
                0,
                1,
            )
        )

    db = sqlite3.connect(str(TMP_DB))
    db.executescript(
        """
        PRAGMA page_size = 4096;
        CREATE TABLE categories (
            id TEXT PRIMARY KEY,
            slug TEXT NOT NULL UNIQUE,
            name_en TEXT NOT NULL,
            name_ar TEXT NOT NULL,
            icon TEXT NOT NULL DEFAULT 'HelpCircle',
            sort_order INTEGER NOT NULL DEFAULT 0
        );
        CREATE TABLE ans (
            idx INTEGER PRIMARY KEY,
            aid TEXT NOT NULL,
            ar TEXT NOT NULL,
            en TEXT NOT NULL,
            al TEXT NOT NULL,
            sid TEXT NOT NULL
        );
        CREATE TABLE questions (
            id TEXT PRIMARY KEY,
            category_id TEXT NOT NULL,
            difficulty TEXT NOT NULL,
            prompt_ar TEXT NOT NULL,
            prompt_norm TEXT NOT NULL,
            refs_json TEXT NOT NULL,
            answer_count INTEGER NOT NULL,
            explanation TEXT DEFAULT '',
            validation_note TEXT DEFAULT '',
            source TEXT DEFAULT 'wikidata',
            usage_count INTEGER NOT NULL DEFAULT 0,
            is_active INTEGER NOT NULL DEFAULT 1
        );
        CREATE TABLE games (
            id TEXT PRIMARY KEY,
            status TEXT NOT NULL,
            team1_name TEXT NOT NULL,
            team2_name TEXT NOT NULL,
            team1_score INTEGER NOT NULL DEFAULT 0,
            team2_score INTEGER NOT NULL DEFAULT 0,
            timer_seconds INTEGER NOT NULL,
            rounds_played INTEGER NOT NULL DEFAULT 0,
            winner TEXT,
            state_json TEXT NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            finished_at TEXT
        );
        """
    )
    db.executemany(
        "INSERT INTO categories VALUES (?, ?, ?, ?, ?, ?)",
        [(c["id"], c["slug"], c["nameEn"], c["nameAr"], c.get("icon", "Folder"), c.get("sortOrder", 0)) for c in data["categories"]],
    )
    db.executemany("INSERT INTO ans VALUES (?, ?, ?, ?, ?, ?)", ans_rows)
    db.executemany("INSERT INTO questions VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", q_rows)
    db.executescript(
        """
        CREATE INDEX idx_q_cat_diff ON questions(category_id, difficulty, is_active);
        CREATE INDEX idx_q_norm ON questions(prompt_norm);
        PRAGMA user_version = 4;
        VACUUM;
        """
    )
    db.commit()
    db.close()

    raw_bytes = TMP_DB.read_bytes()
    gz_bytes = gzip.compress(raw_bytes, compresslevel=9)
    OUT_GZ.write_bytes(gz_bytes)
    TMP_DB.unlink()

    print(f"Mobile DB raw: {len(raw_bytes)/1e6:.2f} MB, gzipped: {len(gz_bytes)/1e6:.2f} MB -> {OUT_GZ}")


if __name__ == "__main__":
    main()
