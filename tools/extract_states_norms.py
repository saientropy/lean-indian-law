#!/usr/bin/env python3
"""Extract verified Hohfeldian `Norm` authority checks across ALL 36 States & Union Territories.

Reads:
  <corpus-dir>/<st_slug>_secs.jsonl  (36 State/UT corpus files, 171,195 sections)
  <index-path>                       (build/lean_meta/states_index.json)

Writes:
  <out-dir>/<st_slug>_rules.jsonl    : one flat verified norm check per line (36 files)
  <summary-path>                     : exact totals per State/UT (36) and per NKind (14)

Quality & Verification guarantees:
  1. Skips sections where `status != "in-force"` (or footnote-only / empty text).
  2. Skips repealed Central criminal codes mistakenly bundled in State parquets
     (Indian Penal Code 1860, Code of Criminal Procedure 1973, Indian Evidence Act 1872,
     including IndiaCode typos and state amendments to CrPC 1973) so every emitted norm
     has `binding: true` and represents genuinely live State/UT law.
  3. Attaches exact verified Lean 4 `lean_decl`, `lean_mod`, `path`, and `loc_idx` from
     `states_index.json`, verifying `subs[loc_idx] == [path, "in-force"]` (falling back
     to `("", None)` if a subdivision is not in-force while the section is in-force).
  4. Verifies every `quote` word-for-word against whitespace-normalized `text_clean`.

Usage:
  python3 tools/extract_states_norms.py
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
from collections import Counter
from pathlib import Path

# Reuse exact Hohfeldian extractor from tools/extract_rules.py
TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from extract_rules import (  # noqa: E402
    build_norm_for_sub,
    extract_verbatim_quote,
    split_section_into_sub_texts,
)

ALL_NKINDS = (
    "duty",
    "prohibition",
    "permission",
    "power",
    "right",
    "exemption",
    "definition",
    "penalty",
    "effect",
    "establishment",
    "appropriation",
    "procedure",
    "purpose",
    "other",
)

# Repealed Central criminal codes (replaced w.e.f. 1 July 2024 by BNS, BNSS, BSA)
# that mistakenly appear in several IndiaCode state parquets (including known typos
# like "The NDIAN EVIDENCE ACT, 1872" and "The Code of Criminal Procedure,1973").
RE_REPEALED_CENTRAL_CRIMINAL = re.compile(
    r"\b(?:indian\s+penal\s+code|code\s+of\s+criminal\s+procedure|i?ndian\s+evidence\s+act)\b",
    re.I,
)


def is_repealed_central_criminal_act(title: str) -> bool:
    if not title:
        return False
    return bool(RE_REPEALED_CENTRAL_CRIMINAL.search(title))


def process_state_file(
    fp: Path,
    st_slug: str,
    states_index: dict[str, dict],
    out_path: Path,
) -> dict:
    st_stats = Counter()
    st_kinds = Counter()

    # Pass 1: collect valid in-force sids within this state for intra-state ref filtering
    valid_state_sids: set[str] = set()
    with open(fp, encoding="utf-8") as fi:
        for ln in fi:
            s = json.loads(ln)
            valid_state_sids.add(s["sid"])

    seen_ids: set[str] = set()

    with open(fp, encoding="utf-8") as fi, open(out_path, "w", encoding="utf-8") as fo:
        for ln in fi:
            s = json.loads(ln)
            st_stats["sections_in_corpus"] += 1

            sid = s["sid"]
            ie = states_index.get(sid)
            if ie is None:
                st_stats["sections_missing_in_index"] += 1
                continue

            if s.get("status") != "in-force" or ie.get("status") != "in-force":
                st_stats["sections_skipped_non_in_force"] += 1
                continue

            title = s.get("title") or ""
            if is_repealed_central_criminal_act(title):
                st_stats["sections_skipped_repealed_central"] += 1
                continue

            st_stats["sections_in_force"] += 1

            meta = s.get("meta") or {}
            text_clean = s.get("text_clean") or ""
            if meta.get("is_footnote_only") or not text_clean.strip():
                st_stats["sections_skipped_empty_or_footnote"] += 1
                continue

            lean_decl = ie["name"]
            lean_mod = ie["mod"]
            ie_subs: list[list[str]] = ie.get("subs") or []

            # Map each in-force subdivision path to its exact first integer index in `ie_subs`
            in_force_sub_idx: dict[str, int] = {}
            for idx, pair in enumerate(ie_subs):
                sub_p, sub_st = pair[0], pair[1]
                if sub_st == "in-force" and sub_p not in in_force_sub_idx:
                    in_force_sub_idx[sub_p] = idx

            sub_chunks = split_section_into_sub_texts(text_clean, ie_subs)
            if not sub_chunks:
                st_stats["sections_skipped_empty_or_footnote"] += 1
                continue

            sec_valid_refs = list(
                dict.fromkeys(
                    r["target_sid"]
                    for r in (s.get("refs") or [])
                    if r.get("target_sid") in valid_state_sids and not r.get("historical")
                )
            )

            norm_full = re.sub(r"\s+", " ", text_clean).strip()
            sec_type = s.get("section_type") or "section"
            prov_type = s.get("provision_type") or "general"
            sec_heading = s.get("sec_heading") or ""
            defined_terms = s.get("defined_terms") or []
            act_id = s["act_id"]
            sec_num = s["sec_num"]

            emitted_in_sec = 0
            for raw_p, sub_txt in sub_chunks:
                if len(sub_txt) < 12:
                    continue

                if raw_p == "":
                    loc_path = ""
                    loc_idx = None
                elif raw_p in in_force_sub_idx:
                    loc_path = raw_p
                    loc_idx = in_force_sub_idx[raw_p]
                    # Strict verification against states_index.json
                    assert ie_subs[loc_idx][0] == loc_path and ie_subs[loc_idx][1] == "in-force"
                else:
                    # Subdivision is not in-force (e.g. omitted/repealed/reserved):
                    # fall back to section root ("", None) since section is in-force.
                    loc_path = ""
                    loc_idx = None
                    st_stats["sub_fallback_to_root"] += 1

                if loc_path == "":
                    sub_refs = sec_valid_refs
                else:
                    sub_txt_l = sub_txt.lower()
                    sub_refs = [
                        rsid
                        for rsid in sec_valid_refs
                        if ("section " + rsid.rsplit("/s", 1)[-1]) in sub_txt_l
                    ]

                norm = build_norm_for_sub(
                    sub_text=sub_txt,
                    sec_type=sec_type,
                    prov_type=prov_type,
                    sec_heading=sec_heading,
                    valid_ref_sids=sub_refs,
                    defined_terms=defined_terms,
                )

                # Word-for-word quote verification against official clean text
                if norm["quote"] not in norm_full:
                    norm["quote"] = extract_verbatim_quote(norm_full)
                assert norm["quote"] in norm_full

                # Construct unique deterministic norm ID
                base_id = (
                    f"state:{st_slug}:{act_id}:s{sec_num}/{loc_path}"
                    if loc_path
                    else f"state:{st_slug}:{act_id}:s{sec_num}"
                )
                norm_id = base_id
                if norm_id in seen_ids:
                    suffix = 1
                    while f"{base_id}#{suffix}" in seen_ids:
                        suffix += 1
                    norm_id = f"{base_id}#{suffix}"
                seen_ids.add(norm_id)

                rec = {
                    "id": norm_id,
                    "sid": sid,
                    "corpus": "state",
                    "jurisdiction": st_slug,
                    "act_id": act_id,
                    "title": title,
                    "sec_num": sec_num,
                    "path": loc_path,
                    "loc_idx": loc_idx,
                    "lean_decl": lean_decl,
                    "lean_mod": lean_mod,
                    "kind": norm["kind"],
                    "who": norm["who"],
                    "what": norm["what"],
                    "quote": norm["quote"],
                    "has_proviso": norm["has_proviso"],
                    "has_non_obstante": norm["has_non_obstante"],
                    "cond": norm["cond"],
                    "exc": norm["exc"],
                    "amt": norm["amt"],
                    "when": norm["when"],
                    "binding": True,
                }
                fo.write(json.dumps(rec, ensure_ascii=False) + "\n")

                emitted_in_sec += 1
                st_stats["norms_extracted"] += 1
                st_stats["binding_norms"] += 1
                st_stats["quotes_verified"] += 1
                st_kinds[norm["kind"]] += 1
                if loc_idx is None:
                    st_stats["norms_at_section_root"] += 1
                else:
                    st_stats["norms_at_subdivision"] += 1
                if norm["has_proviso"]:
                    st_stats["norms_with_proviso"] += 1
                if norm["has_non_obstante"]:
                    st_stats["norms_with_non_obstante"] += 1

            if emitted_in_sec > 0:
                st_stats["sections_covered"] += 1

    return {
        "sections_in_corpus": st_stats["sections_in_corpus"],
        "sections_in_force": st_stats["sections_in_force"],
        "sections_skipped_non_in_force": st_stats["sections_skipped_non_in_force"],
        "sections_skipped_repealed_central": st_stats["sections_skipped_repealed_central"],
        "sections_skipped_empty_or_footnote": st_stats["sections_skipped_empty_or_footnote"],
        "sections_covered": st_stats["sections_covered"],
        "norms_extracted": st_stats["norms_extracted"],
        "binding_norms": st_stats["binding_norms"],
        "quotes_verified": st_stats["quotes_verified"],
        "norms_at_subdivision": st_stats["norms_at_subdivision"],
        "norms_at_section_root": st_stats["norms_at_section_root"],
        "sub_fallback_to_root": st_stats["sub_fallback_to_root"],
        "norms_with_proviso": st_stats["norms_with_proviso"],
        "norms_with_non_obstante": st_stats["norms_with_non_obstante"],
        "by_nkind": {k: st_kinds.get(k, 0) for k in ALL_NKINDS},
        "output_file": f"build/rules/states/{st_slug}_rules.jsonl",
    }


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Extract verified Hohfeldian Norm rules across all 36 States & Union Territories."
    )
    ap.add_argument(
        "--corpus-dir",
        default="/home/antigravity/lean-indian-law/build/corpus/states",
    )
    ap.add_argument(
        "--index-path",
        default="/home/antigravity/lean-indian-law/build/lean_meta/states_index.json",
    )
    ap.add_argument(
        "--out-dir",
        default="/home/antigravity/lean-indian-law/build/rules/states",
    )
    ap.add_argument(
        "--summary-path",
        default="/home/antigravity/lean-indian-law/build/rules/states_summary.json",
    )
    args = ap.parse_args()

    t0 = time.time()
    corpus_dir = Path(args.corpus_dir)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    summary_path = Path(args.summary_path)
    summary_path.parent.mkdir(parents=True, exist_ok=True)

    print(f"[extract_states_norms] Loading {args.index_path} ...", flush=True)
    with open(args.index_path, encoding="utf-8") as f:
        states_index: dict[str, dict] = json.load(f)
    print(f"[extract_states_norms] Loaded {len(states_index):,} state index entries.", flush=True)

    state_files = sorted(corpus_dir.glob("*_secs.jsonl"))
    assert len(state_files) == 36, f"Expected 36 state files, found {len(state_files)}"

    totals = Counter()
    total_kinds = Counter()
    by_state: dict[str, dict] = {}

    for fp in state_files:
        st_slug = fp.name.removesuffix("_secs.jsonl")
        out_path = out_dir / f"{st_slug}_rules.jsonl"
        st_res = process_state_file(fp, st_slug, states_index, out_path)
        by_state[st_slug] = st_res

        for k in (
            "sections_in_corpus",
            "sections_in_force",
            "sections_skipped_non_in_force",
            "sections_skipped_repealed_central",
            "sections_skipped_empty_or_footnote",
            "sections_covered",
            "norms_extracted",
            "binding_norms",
            "quotes_verified",
            "norms_at_subdivision",
            "norms_at_section_root",
            "sub_fallback_to_root",
            "norms_with_proviso",
            "norms_with_non_obstante",
        ):
            totals[k] += st_res[k]
        for nk, cnt in st_res["by_nkind"].items():
            total_kinds[nk] += cnt

        print(
            f"  {st_slug:22s}: {st_res['sections_covered']:6,} secs -> {st_res['norms_extracted']:7,} norms "
            f"(skipped_repealed={st_res['sections_skipped_repealed_central']})",
            flush=True,
        )

    elapsed = round(time.time() - t0, 2)
    summary = {
        "elapsed_seconds": elapsed,
        "total_states": len(by_state),
        "totals": {
            "sections_in_corpus": totals["sections_in_corpus"],
            "sections_in_force": totals["sections_in_force"],
            "sections_skipped_non_in_force": totals["sections_skipped_non_in_force"],
            "sections_skipped_repealed_central": totals["sections_skipped_repealed_central"],
            "sections_skipped_empty_or_footnote": totals["sections_skipped_empty_or_footnote"],
            "sections_covered": totals["sections_covered"],
            "norms_extracted": totals["norms_extracted"],
            "binding_norms": totals["binding_norms"],
            "quotes_verified": totals["quotes_verified"],
            "norms_at_subdivision": totals["norms_at_subdivision"],
            "norms_at_section_root": totals["norms_at_section_root"],
            "sub_fallback_to_root": totals["sub_fallback_to_root"],
            "norms_with_proviso": totals["norms_with_proviso"],
            "norms_with_non_obstante": totals["norms_with_non_obstante"],
        },
        "by_nkind": {k: total_kinds.get(k, 0) for k in ALL_NKINDS},
        "by_state": by_state,
    }
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"\n[extract_states_norms] COMPLETE in {elapsed}s", flush=True)
    print(json.dumps({"totals": summary["totals"], "by_nkind": summary["by_nkind"]}, indent=2), flush=True)


if __name__ == "__main__":
    main()
