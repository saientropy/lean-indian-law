#!/usr/bin/env python3
"""
Merge and deduplicate all 18 mined Indian Reddit complaint slices
(`build/reddit_complaints/slice_01.json` .. `slice_18.json`) into the
permanent corpus `results/reddit_complaints_corpus.json`.

Deduplicates by canonical Reddit URL (and Reddit post ID `/comments/<id>`),
preserving slice provenance (`source_slices`), and computes corpus-wide
summary statistics (`total_unique_threads`, `subreddits_covered`,
`by_category`, `by_state_or_city`, `top_gap_patterns`, `complaints`).
"""

from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
SLICES_DIR = ROOT / "build" / "reddit_complaints"
OUT_PATH = ROOT / "results" / "reddit_complaints_corpus.json"


def canonical_url(url: str) -> str:
    """Normalize a Reddit URL by stripping query/fragment and trailing slash."""
    raw = (url or "").strip()
    if not raw:
        return ""
    parsed = urlparse(raw)
    path = parsed.path.rstrip("/")
    return f"https://www.reddit.com{path}" if "reddit.com" in parsed.netloc.lower() else raw.rstrip("/")


def dedup_key(url: str) -> str:
    """Return canonical deduplication key (Reddit post ID if present, else canonical URL)."""
    norm = canonical_url(url)
    m = re.search(r"/comments/([a-z0-9]+)", norm, re.IGNORECASE)
    if m:
        return f"reddit:{m.group(1).lower()}"
    return norm.lower()


def normalize_subreddit(sub: str) -> str:
    """Canonicalize subreddit string to `r/<Name>` preserving first-seen casing via lookup."""
    s = (sub or "").strip()
    if not s:
        return "r/unknown"
    if not s.lower().startswith("r/"):
        s = "r/" + s.lstrip("/")
    return "r/" + s[2:]


def merge_slices() -> dict[str, Any]:
    slice_files = sorted(SLICES_DIR.glob("slice_*.json"))
    if not slice_files:
        raise FileNotFoundError(f"No slice_*.json files found in {SLICES_DIR}")

    total_raw_threads = 0
    seen: dict[str, dict[str, Any]] = {}
    canonical_sub_casing: dict[str, str] = {}
    slice_summaries: list[dict[str, Any]] = []
    all_gap_patterns: list[dict[str, Any]] = []

    for sf in slice_files:
        data = json.loads(sf.read_text(encoding="utf-8"))
        slice_id = data.get("slice_id") or sf.stem
        slice_subs = [normalize_subreddit(s) for s in data.get("subreddits", [])]
        raw_complaints = data.get("complaints", [])
        total_raw_threads += len(raw_complaints)

        slice_summaries.append({
            "slice_id": slice_id,
            "subreddits": slice_subs,
            "threads_in_slice": len(raw_complaints),
            "method": data.get("method", ""),
        })

        for g in data.get("top_gap_patterns", []):
            gap_entry = dict(g)
            gap_entry["source_slice"] = slice_id
            all_gap_patterns.append(gap_entry)

        for item in raw_complaints:
            url = (item.get("url") or "").strip()
            key = dedup_key(url)
            sub_raw = normalize_subreddit(item.get("subreddit", ""))
            sub_lower = sub_raw.lower()
            if sub_lower not in canonical_sub_casing:
                canonical_sub_casing[sub_lower] = sub_raw
            sub_clean = canonical_sub_casing[sub_lower]

            if key in seen:
                existing = seen[key]
                if slice_id not in existing["source_slices"]:
                    existing["source_slices"].append(slice_id)
                # Keep richer issue description if newly encountered copy is longer
                if len(str(item.get("illegal_demand_or_issue", ""))) > len(
                    str(existing.get("illegal_demand_or_issue", ""))
                ):
                    existing["illegal_demand_or_issue"] = item["illegal_demand_or_issue"]
                continue

            rec = {
                "subreddit": sub_clean,
                "title": (item.get("title") or "").strip(),
                "url": canonical_url(url) + "/" if "reddit.com" in url.lower() else url,
                "category": (item.get("category") or "other").strip().lower(),
                "state_or_city": (item.get("state_or_city") or "All India").strip(),
                "authority_or_entity": (item.get("authority_or_entity") or "").strip(),
                "illegal_demand_or_issue": (item.get("illegal_demand_or_issue") or "").strip(),
                "frequency_signal": (item.get("frequency_signal") or "medium").strip().lower(),
                "applicable_indian_law": (item.get("applicable_indian_law") or "").strip(),
                "covered_in_existing_58": bool(item.get("covered_in_existing_58", False)),
                "suggested_new_trap_title": (item.get("suggested_new_trap_title") or "").strip(),
                "source_slices": [slice_id],
            }
            seen[key] = rec

    complaints = list(seen.values())
    sub_counter = Counter(c["subreddit"] for c in complaints)
    cat_counter = Counter(c["category"] for c in complaints)
    loc_counter = Counter(c["state_or_city"] for c in complaints)
    freq_counter = Counter(c["frequency_signal"] for c in complaints)
    covered_count = sum(1 for c in complaints if c["covered_in_existing_58"])
    uncovered_count = len(complaints) - covered_count

    # Sort gap patterns by reddit_evidence_count descending, then pattern_id
    all_gap_patterns.sort(
        key=lambda g: (-int(g.get("reddit_evidence_count", 0)), str(g.get("pattern_id", "")))
    )

    corpus = {
        "schema_version": "1.0",
        "slices_merged": len(slice_files),
        "total_raw_threads": total_raw_threads,
        "duplicates_removed": total_raw_threads - len(complaints),
        "total_unique_threads": len(complaints),
        "subreddits_count": len(sub_counter),
        "subreddits_covered": [sub for sub, _ in sub_counter.most_common()],
        "by_subreddit": dict(sub_counter.most_common()),
        "by_category": dict(cat_counter.most_common()),
        "by_state_or_city": dict(loc_counter.most_common()),
        "by_frequency_signal": dict(freq_counter.most_common()),
        "existing_58_coverage": {
            "covered": covered_count,
            "uncovered_gaps": uncovered_count,
            "uncovered_pct": round(100.0 * uncovered_count / max(len(complaints), 1), 1),
        },
        "slices": slice_summaries,
        "top_gap_patterns_count": len(all_gap_patterns),
        "top_gap_patterns": all_gap_patterns,
        "complaints": complaints,
    }
    return corpus


def main() -> None:
    corpus = merge_slices()
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(corpus, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(
        f"Wrote {OUT_PATH}: {corpus['total_unique_threads']} unique threads "
        f"(deduped from {corpus['total_raw_threads']}, removed {corpus['duplicates_removed']}) "
        f"across {corpus['subreddits_count']} subreddits and {corpus['slices_merged']} slices; "
        f"{corpus['existing_58_coverage']['uncovered_gaps']} uncovered gaps "
        f"({corpus['existing_58_coverage']['uncovered_pct']}%)."
    )


if __name__ == "__main__":
    main()
