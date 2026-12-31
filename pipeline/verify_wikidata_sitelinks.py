"""Batch-verifies Wikipedia sitelinks (arwiki/enwiki) and fetches official Arabic/English
aliases from Wikidata wbgetentities API for QIDs present in our local caches.
Saves results to pipeline/cache/sources/wiki_sitelinks.json.
"""

import json
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

CACHE_DIR = Path(__file__).resolve().parent / "cache"
OUT_PATH = CACHE_DIR / "sources" / "wiki_sitelinks.json"
UA = "KnowledgeAuctionVerifier/2.0 (educational-android-app)"


def collect_qids() -> list[str]:
    qids = set()
    for p in CACHE_DIR.glob("*.json"):
        data = json.load(open(p, encoding="utf-8"))
        if isinstance(data, list):
            for r in data:
                if isinstance(r, dict):
                    q = str(r.get("qid", ""))
                    if q.startswith("Q") and q[1:].isdigit():
                        qids.add(q)
    auto_p = CACHE_DIR / "sources" / "auto_wiki.json"
    if auto_p.exists():
        ad = json.load(open(auto_p, encoding="utf-8"))
        for rows in ad.values():
            for row in rows:
                uri = row.get("item", {}).get("value", "")
                if "/entity/Q" in uri:
                    qids.add(uri.rsplit("/entity/", 1)[-1])
    return sorted(qids)


def fetch_batch(batch: list[str]) -> dict[str, dict]:
    ids = "|".join(batch)
    url = (
        "https://www.wikidata.org/w/api.php?"
        + urllib.parse.urlencode(
            {
                "action": "wbgetentities",
                "ids": ids,
                "props": "sitelinks|aliases",
                "sitefilter": "arwiki|enwiki",
                "languages": "ar|en",
                "format": "json",
            }
        )
    )
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=25) as r:
                payload = json.loads(r.read().decode("utf-8"))
            out = {}
            for qid, ent in payload.get("entities", {}).items():
                sl = ent.get("sitelinks", {})
                ar_title = sl.get("arwiki", {}).get("title")
                en_title = sl.get("enwiki", {}).get("title")
                aliases_ar = [a["value"] for a in ent.get("aliases", {}).get("ar", []) if a.get("value")]
                aliases_en = [a["value"] for a in ent.get("aliases", {}).get("en", []) if a.get("value")]
                if ar_title or en_title or aliases_ar or aliases_en:
                    out[qid] = {
                        "arwiki": ar_title,
                        "enwiki": en_title,
                        "alAr": aliases_ar[:8],
                        "alEn": aliases_en[:8],
                    }
            return out
        except Exception:
            time.sleep(1.5 * (attempt + 1))
    return {}


def main():
    existing = {}
    if OUT_PATH.exists():
        existing = json.load(open(OUT_PATH, encoding="utf-8"))
    all_qids = collect_qids()
    todo = [q for q in all_qids if q not in existing]
    print(f"Total QIDs: {len(all_qids)}, already cached: {len(existing)}, todo: {len(todo)}", flush=True)

    batches = [todo[i : i + 50] for i in range(0, len(todo), 50)]
    done = 0
    with ThreadPoolExecutor(max_workers=10) as pool:
        futs = [pool.submit(fetch_batch, b) for b in batches]
        for fut in as_completed(futs):
            res = fut.result()
            existing.update(res)
            done += 1
            if done % 100 == 0 or done == len(batches):
                print(f"  Verified {done}/{len(batches)} batches ({len(existing)} entities with Wikipedia/aliases)", flush=True)

    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(existing, f, ensure_ascii=False)
    print(f"Saved {len(existing)} verified sitelink/alias records -> {OUT_PATH}", flush=True)


if __name__ == "__main__":
    main()
