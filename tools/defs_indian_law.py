#!/usr/bin/env python3
"""Extract statutory & regulatory definitions across all Indian law corpora and detect
conflicting definitions (`conflictingDefinition`) and circular definitions (`circular`).

Reads:
  <corpus-dir>/central_secs.jsonl
  <corpus-dir>/states/*_secs.jsonl
  <corpus-dir>/regulators/*_secs.jsonl

Writes:
  <out-dir>/definitions.jsonl  : all extracted statutory/regulatory definitions
  <out-dir>/def_faults.jsonl   : high-precision `conflictingDefinition` and `circular` faults

Usage:
  python3 tools/defs_indian_law.py [--corpus-dir build/corpus] [--out-dir build/checks]
"""

from __future__ import annotations

import argparse
import glob
import hashlib
import json
import re
import time
from collections import Counter, defaultdict
from pathlib import Path

# ---------------------------------------------------------------------------
# Compiled Patterns
# ---------------------------------------------------------------------------

RE_DEF = re.compile(
    r'["“‘]([A-Za-z][A-Za-z0-9\s\-/,()]{1,65}?)["”’]'
    r'(?:\s*,\s*in\s+relation\s+to\s+[^,;]{1,70},)?'
    r'\s+(means\s+and\s+includes|shall\s+mean|means|shall\s+include|includes)\b',
    re.I,
)

RE_IN_RELATION_TO = re.compile(r",\s*in\s+relation\s+to\b", re.I)

RE_SCOPE_LOCAL = re.compile(
    r"\b(?:for\s+the\s+purposes?\s+of\s+this\s+(?:section|sub-?section|clause|sub-?clause|rule|regulation|proviso|explanation)|"
    r"in\s+this\s+(?:section|sub-?section|clause|proviso|explanation)|"
    r"for\s+the\s+purpose\s+of\s+clause\s*\(|"
    r"as\s+used\s+in\s+this\s+(?:section|sub-?section|clause))",
    re.I,
)
RE_SCOPE_CHAPTER = re.compile(
    r"\b(?:in\s+this\s+(?:chapter|part)|for\s+the\s+purposes?\s+of\s+this\s+(?:chapter|part))\b",
    re.I,
)
RE_SCOPE_ACT = re.compile(
    r"\b(?:in\s+this\s+(?:Act|Code|Sanhita|Adhiniyam|Ordinance)|"
    r"in\s+these\s+(?:regulations|rules|directions)|"
    r"for\s+the\s+purposes?\s+of\s+this\s+(?:Act|Code|Sanhita|Adhiniyam))\b",
    re.I,
)

RE_DELEGATION = re.compile(
    r"\b(?:same\s+meaning\s+as|meaning\s+(?:respectively\s+)?assigned\s+to|within\s+the\s+meaning\s+of|"
    r"as\s+defined\s+(?:in|under)|defined\s+in\s+(?:section|clause|sub-?section|the\s+[A-Z])|"
    r"has\s+the\s+meaning\s+assigned|shall\s+have\s+the\s+(?:same\s+)?meaning)\b",
    re.I,
)

RE_GROUNDING = re.compile(
    r"\b(?:under\s+(?:section|sub-?section|clause|article|the\s+[A-Z]|this\s+Act|any\s+law)|"
    r"(?:established|constituted|incorporated|registered|appointed|recognised|recognized|"
    r"notified|declared|licensed|approved|authorised|authorized|formed|created|nominated|"
    r"specified|prescribed|mentioned|referred\s+to|listed|set\s+out|defined)\s+(?:by|under|in)|"
    r"Act,\s*\d{4}|Code,\s*\d{4}|Schedule\b|Central\s+Government|State\s+Government|"
    r"Reserve\s+Bank|Securities\s+and\s+Exchange\s+Board|High\s+Court|Supreme\s+Court|"
    r"Parliament|Legislature|Constitution\b)",
    re.I,
)

STOP_TERMS = {
    "a", "b", "c", "an", "the", "act", "code", "rule", "rules", "regulation", "regulations",
    "section", "sub-section", "clause", "sub-clause", "part", "chapter", "schedule", "table",
    "form", "item", "note", "prescribed", "notification", "notified", "date", "year", "month",
    "day", "period", "time", "order", "notice", "explanation", "proviso", "government",
    "central government", "state government", "state", "union", "india", "indian", "local",
    "public", "private", "general", "special", "other", "such", "said", "same", "any",
    "all", "every", "person", "persons", "body", "authority", "board", "committee", "council",
    "commission", "court", "tribunal", "officer", "member", "members", "chairman", "chairperson",
    "president", "secretary", "director", "fund", "account", "register", "record", "document",
    "fee", "fees", "tax", "duty", "rate", "rent", "fine", "penalty", "offence", "service",
    "services", "goods", "property", "land", "building", "premises", "area", "place", "district",
    "village", "town", "city", "zone", "region", "scheme", "plan", "project", "programme",
    "work", "works", "business", "trade", "company", "corporation", "society", "trust", "bank",
    "institution", "institute", "university", "college", "school", "hospital", "factory",
    "owner", "occupier", "holder", "dealer", "seller", "buyer", "employer", "employee", "worker",
    "license", "licence", "permit", "certificate", "application", "appeal", "suit", "case",
}

CONTENT_STOPWORDS = {
    "a", "an", "the", "of", "in", "to", "for", "by", "or", "and", "with", "under", "on", "at",
    "as", "be", "is", "are", "was", "were", "been", "being", "any", "such", "that", "this",
    "which", "who", "whom", "whose", "from", "into", "over", "upon", "shall", "may", "not",
    "means", "mean", "includes", "include", "including", "other", "than", "whether", "having",
    "made", "act", "section", "clause", "subsection", "sub", "time", "force",
}

# Parent Central Act -> Regulator slug pairs for cross-tier conflictingDefinition audit
STATUTE_TO_REGULATOR: dict[str, str] = {
    "IND_central_1890": "sebi",   # SEBI Act, 1992 (verified dynamically by title too)
    "IND_central_2114": "mca",    # Companies Act, 2013
    "IND_central_1988": "rbi",    # FEMA, 1999
}

RE_SUB_ANCHOR = re.compile(r"^\s*(?:[-•]\s*)?(?:\d{0,2}\[)?\(([0-9A-Za-z]{1,4})\)(?:\s|\]|-|—)")


def norm_term(t: str) -> str:
    t = re.sub(r"\s+", " ", t.strip().strip(".,;:-()")).lower()
    return t


def content_tokens(s: str) -> set[str]:
    toks = re.findall(r"[a-z]{3,}", s.lower())
    return {w for w in toks if w not in CONTENT_STOPWORDS}


def jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def make_fid(kind: str, site: str, target: str, phrase: str) -> str:
    return hashlib.sha1(f"{kind}|{site}|{target}|{phrase}".encode("utf-8")).hexdigest()[:12]


def find_sub_path_for_offset(text_clean: str, subs: list[list[str]], offset: int) -> str:
    """Best-effort mapping of character offset inside text_clean to a verified path in subs."""
    if not subs:
        return ""
    valid_paths = {p for p, _ in subs}
    # Scan backwards from offset for a line starting with (desig)
    prefix = text_clean[:offset]
    lines = prefix.splitlines()
    for ln in reversed(lines[-8:]):
        m = RE_SUB_ANCHOR.match(ln)
        if m:
            tok = m.group(1)
            if tok in valid_paths:
                return tok
            for p, _ in subs:
                if p.endswith("/" + tok):
                    return p
    return ""


def infer_scope(text_clean: str, match_start: int, sec_num: str, sec_type: str) -> str:
    """Classify definition scope as 'section', 'chapter', 'act', or 'unknown'."""
    local_win = text_clean[max(0, match_start - 320) : match_start]
    head_win = text_clean[: min(match_start, 500)]
    if RE_SCOPE_LOCAL.search(local_win):
        return "section"
    if RE_SCOPE_CHAPTER.search(local_win):
        return "chapter"
    if RE_SCOPE_ACT.search(local_win):
        return "act"
    if RE_SCOPE_LOCAL.search(head_win):
        return "section"
    if RE_SCOPE_CHAPTER.search(head_win):
        return "chapter"
    if RE_SCOPE_ACT.search(head_win):
        return "act"
    if sec_num in ("2", "3") and sec_type in ("definitions", "definition_clause"):
        return "act"
    return "unknown"


def extract_def_sentence(text_clean: str, end_pos: int) -> str:
    """Extract the defining clause from right after 'means'/'includes' up to the terminating ; or ."""
    tail = text_clean[end_pos : end_pos + 450]
    # Stop at semicolon or paragraph break or period followed by newline / new clause
    m_end = re.search(r";(?:\s*(?:and|or)\b)?|\n\n|\.\s*(?:\n|\([a-z0-9]{1,3}\))", tail)
    if m_end:
        body = tail[: m_end.start() + 1]
    else:
        body = tail[:260]
    return re.sub(r"\s+", " ", body).strip()


def iter_corpus_files(corpus_dir: Path) -> list[tuple[str, str, Path]]:
    files: list[tuple[str, str, Path]] = []
    c_file = corpus_dir / "central_secs.jsonl"
    if c_file.exists():
        files.append(("central", "central", c_file))
    for p in sorted((corpus_dir / "states").glob("*_secs.jsonl")):
        jur = p.name[: -len("_secs.jsonl")]
        files.append(("state", jur, p))
    for p in sorted((corpus_dir / "regulators").glob("*_secs.jsonl")):
        jur = p.name[: -len("_secs.jsonl")]
        files.append(("regulator", jur, p))
    return files


def main() -> None:
    ap = argparse.ArgumentParser(description="Extract statutory definitions and detect conflicts/cycles.")
    ap.add_argument("--corpus-dir", default="/home/antigravity/lean-indian-law/build/corpus")
    ap.add_argument("--out-dir", default="/home/antigravity/lean-indian-law/build/checks")
    args = ap.parse_args()

    t0 = time.time()
    corpus_dir = Path(args.corpus_dir)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    # Identify major Central regulator parent acts dynamically from acts.jsonl
    parent_act_to_reg: dict[str, str] = {}
    acts_file = corpus_dir / "acts.jsonl"
    if acts_file.exists():
        for ln in open(acts_file, encoding="utf-8"):
            a = json.loads(ln)
            if a["corpus"] != "central" or not a["in_force"]:
                continue
            tl = a["title"].lower()
            aid = a["act_id"]
            if "securities and exchange board of india act, 1992" in tl:
                parent_act_to_reg[aid] = "sebi"
            elif "reserve bank of india act, 1934" in tl or "banking regulation act, 1949" in tl:
                parent_act_to_reg[aid] = "rbi"
            elif "telecom regulatory authority of india act, 1997" in tl:
                parent_act_to_reg[aid] = "trai"
            elif "insurance regulatory and development authority act, 1999" in tl:
                parent_act_to_reg[aid] = "irdai"
            elif "companies act, 2013" in tl:
                parent_act_to_reg[aid] = "mca"
            elif "central goods and services tax act, 2017" in tl:
                parent_act_to_reg[aid] = "cbic"

    defs_by_act: dict[tuple[str, str, str], list[dict]] = defaultdict(list)
    central_parent_defs: dict[tuple[str, str], list[dict]] = defaultdict(list)  # (reg_slug, term) -> [def]
    reg_defs: dict[tuple[str, str], list[dict]] = defaultdict(list)             # (reg_slug, term) -> [def]

    total_defs = 0
    exhaustive_defs = 0
    def_out = open(out_dir / "definitions.jsonl", "w", encoding="utf-8")

    for corpus, jur, fpath in iter_corpus_files(corpus_dir):
        for ln in open(fpath, encoding="utf-8"):
            sec = json.loads(ln)
            if sec["status"] != "in-force":
                continue
            meta = sec.get("meta") or {}
            if meta.get("is_footnote_only") or meta.get("is_table_heavy") or meta.get("had_collision"):
                continue
            text = sec.get("text_clean") or ""
            if '"' not in text and "“" not in text and "‘" not in text:
                continue
            text_low = text.lower()
            if "mean" not in text_low and "include" not in text_low:
                continue

            sid = sec["sid"]
            act_id = sec["act_id"]
            sec_num = sec["sec_num"]
            subs = sec.get("subs") or []
            sec_type = sec.get("section_type") or ""
            title = sec.get("title") or ""
            chapter = sec.get("chapter") or ""

            for m in RE_DEF.finditer(text):
                raw_term = m.group(1)
                verb = re.sub(r"\s+", " ", m.group(2).lower()).strip()
                term = norm_term(raw_term)
                if len(term) < 3 or len(term) > 60:
                    continue
                # Reject obvious OCR noise or sentence fragments posing as terms
                if any(ch in term for ch in "|~[]{}<>\\") or len(term.split()) > 6:
                    continue
                if RE_IN_RELATION_TO.search(m.group(0)):
                    continue

                body = extract_def_sentence(text, m.end())
                if len(body) < 12:
                    continue
                scope = infer_scope(text, m.start(), sec_num, sec_type)
                is_exhaustive = verb in ("means", "shall mean", "means and includes")
                is_delegation = bool(RE_DELEGATION.search(body[:180]))
                path = find_sub_path_for_offset(text, subs, m.start())

                # Exact verbatim quote directly from text_clean
                q_start = max(0, m.start())
                q_end = min(len(text), m.end() + min(len(body) + 5, 240))
                quote = re.sub(r"\s+", " ", text[q_start:q_end]).strip()

                drec = {
                    "sid": sid,
                    "path": path,
                    "corpus": corpus,
                    "jurisdiction": jur,
                    "act_id": act_id,
                    "sec_num": sec_num,
                    "title": title,
                    "chapter": chapter,
                    "term": term,
                    "raw_term": raw_term.strip(),
                    "verb": verb,
                    "exhaustive": is_exhaustive,
                    "delegation": is_delegation,
                    "scope": scope,
                    "body": body,
                    "quote": quote,
                }
                def_out.write(json.dumps(drec, ensure_ascii=False) + "\n")
                total_defs += 1
                if is_exhaustive:
                    exhaustive_defs += 1
                    defs_by_act[(corpus, jur, act_id)].append(drec)
                    if corpus == "central" and act_id in parent_act_to_reg and scope in ("act", "unknown") and not is_delegation:
                        central_parent_defs[(parent_act_to_reg[act_id], term)].append(drec)
                    elif corpus == "regulator" and scope in ("act", "unknown") and not is_delegation:
                        reg_defs[(jur, term)].append(drec)

    def_out.close()

    # -----------------------------------------------------------------------
    # Fault Detection: 1. Conflicting Definitions & 2. Circular Definitions
    # -----------------------------------------------------------------------
    faults: list[dict] = []
    seen_fault_ids: set[str] = set()
    counts = Counter()

    def emit_fault(f: dict):
        if f["id"] not in seen_fault_ids:
            seen_fault_ids.add(f["id"])
            faults.append(f)
            counts[(f["corpus"], f["kind"])] += 1

    # 1A. Intra-Act Conflicting Exhaustive Definitions (same Act, 2 distinct sections, overlapping scopes)
    for (corpus, jur, act_id), dlist in defs_by_act.items():
        by_term: dict[str, list[dict]] = defaultdict(list)
        for d in dlist:
            if d["scope"] != "section" and not d["delegation"] and d["term"] not in STOP_TERMS:
                by_term[d["term"]].append(d)

        for term, ds in by_term.items():
            by_sec: dict[str, dict] = {}
            for d in ds:
                if d["sid"] not in by_sec:
                    by_sec[d["sid"]] = d
            uniq = list(by_sec.values())
            if len(uniq) < 2 or len(uniq) > 8:
                continue
            for i in range(len(uniq)):
                for j in range(i + 1, len(uniq)):
                    a, b = uniq[i], uniq[j]
                    sa, sb = a["scope"], b["scope"]
                    # Scopes overlap if: both act, one is act and other is chapter/unknown,
                    # or both chapter in the same chapter
                    overlaps = (
                        (sa == "act" and sb in ("act", "chapter", "unknown"))
                        or (sb == "act" and sa in ("chapter", "unknown"))
                        or (sa == "chapter" and sb == "chapter" and a["chapter"] and a["chapter"] == b["chapter"])
                    )
                    if not overlaps:
                        continue
                    if f"section {a['sec_num']}" in b["body"].lower() or f"section {b['sec_num']}" in a["body"].lower():
                        continue
                    ta, tb = content_tokens(a["body"]), content_tokens(b["body"])
                    if len(ta) < 3 or len(tb) < 3:
                        continue
                    sim = jaccard(ta, tb)
                    if sim >= 0.30:
                        continue
                    fid = make_fid("conflictingDefinition", a["sid"], b["sid"], term)
                    emit_fault({
                        "id": fid,
                        "family": "logic",
                        "kind": "conflictingDefinition",
                        "corpus": corpus,
                        "jurisdiction": jur,
                        "act_id": act_id,
                        "title": a["title"],
                        "site_sid": a["sid"],
                        "site_path": a["path"],
                        "target_sid": b["sid"],
                        "target_path": b["path"],
                        "evidence_kind": "overlap",
                        "words": a["quote"][:350],
                        "note": (
                            f'Term "{a["raw_term"]}" given incompatible exhaustive "means" definitions '
                            f'in overlapping scopes: s.{a["sec_num"]} ({sa}) vs s.{b["sec_num"]} ({sb}) (token overlap {sim:.2f}).'
                        ),
                        "detail": {
                            "term": a["raw_term"],
                            "other_sid": b["sid"],
                            "other_path": b["path"],
                            "other_quote": b["quote"][:350],
                            "jaccard": round(sim, 3),
                            "scope": f"{sa}_vs_{sb}",
                        },
                    })

    # 1B. Central Parent Act vs Regulator Conflicting Definitions (same term, incompatible exhaustive means)
    for (reg_slug, term), p_defs in central_parent_defs.items():
        if term in STOP_TERMS or len(term) < 6:
            continue
        r_defs = reg_defs.get((reg_slug, term))
        if not r_defs:
            continue
        p = p_defs[0]
        tp = content_tokens(p["body"])
        if len(tp) < 4:
            continue
        emitted_for_term = 0
        for r in r_defs:
            if emitted_for_term >= 2:
                break
            tr = content_tokens(r["body"])
            if len(tr) < 4:
                continue
            sim = jaccard(tp, tr)
            if sim >= 0.15:
                continue
            if re.search(r"for\s+the\s+purposes?\s+of\s+(?:this\s+chapter|this\s+regulation)", r["quote"], re.I):
                continue
            fid = make_fid("conflictingDefinition", r["sid"], p["sid"], term)
            emit_fault({
                "id": fid,
                "family": "logic",
                "kind": "conflictingDefinition",
                "corpus": "regulator",
                "jurisdiction": reg_slug,
                "act_id": r["act_id"],
                "title": r["title"],
                "site_sid": r["sid"],
                "site_path": r["path"],
                "target_sid": p["sid"],
                "target_path": p["path"],
                "evidence_kind": "overlap",
                "words": r["quote"][:350],
                "note": (
                    f'Regulator term "{r["raw_term"]}" ({reg_slug.upper()}) diverges from parent '
                    f'Central Act ({p["title"]} s.{p["sec_num"]}) exhaustive definition (overlap {sim:.2f}).'
                ),
                "detail": {
                    "term": r["raw_term"],
                    "other_sid": p["sid"],
                    "other_path": p["path"],
                    "other_title": p["title"],
                    "other_quote": p["quote"][:350],
                    "jaccard": round(sim, 3),
                    "scope": "statute_vs_regulator",
                },
            })
            emitted_for_term += 1

    # 2A. Direct Circular Definitions (strict: excludes institutional disambiguations like "the X of the University")
    re_disambig_ground = re.compile(
        r"\b(?:of\s+(?:the|a|an|any|that|such|Union|State|Central|corresponding)|"
        r"established|maintained|constituted|appointed|declared|recognised|recognized|"
        r"registered|affiliated|attached|belonging|situated|located|owned|managed|"
        r"administered|controlled|issued|granted|approved|created|formed|for\s+any|"
        r"designated|awarded|ordinances?|statutes?|public\s+purpose|loans?\s+and\s+advances?)\b",
        re.I,
    )
    re_ocr_bad = re.compile(r"[~|■<>«»·\uFFFD]|''|[a-z]\d[a-z]")
    for (corpus, jur, act_id), dlist in defs_by_act.items():
        act_term_map: dict[str, dict] = {}
        for d in dlist:
            if d["delegation"] or d["term"] in STOP_TERMS or re_ocr_bad.search(d["body"]):
                continue
            term = d["term"]
            means_core = re.split(r"\band\s+includes\b|\bincludes\b", d["body"], maxsplit=1, flags=re.I)[0].strip()
            if len(term) >= 6 and term not in act_term_map:
                act_term_map[term] = {**d, "means_core": means_core}

            if (
                (len(term) >= 7 or " " in term)
                and 10 <= len(means_core) <= 85
                and not d["raw_term"][0].isupper()
                and not RE_GROUNDING.search(means_core)
                and not re_disambig_ground.search(means_core)
            ):
                pat = re.compile(r"\b" + re.escape(term) + r"\b", re.I)
                if pat.search(means_core):
                    rem = content_tokens(pat.sub(" ", means_core)) - content_tokens(term)
                    if len(rem) <= 1:
                        fid = make_fid("circular", d["sid"], d["sid"], term)
                        emit_fault({
                            "id": fid,
                            "family": "logic",
                            "kind": "circular",
                            "corpus": corpus,
                            "jurisdiction": jur,
                            "act_id": act_id,
                            "title": d["title"],
                            "site_sid": d["sid"],
                            "site_path": d["path"],
                            "target_sid": d["sid"],
                            "target_path": d["path"],
                            "evidence_kind": "reading",
                            "words": d["quote"][:350],
                            "note": f'Direct circular definition: "{d["raw_term"]}" defines itself tautologically via "{d["raw_term"]}" without external statutory grounding.',
                            "detail": {"term": d["raw_term"], "cycle": [term, term], "body": means_core[:200]},
                        })

        # 2B. 2-Step Mutual Circularity (A <-> B inside the same Act, ungrounded)
        terms_sorted = sorted(act_term_map.keys())
        if 2 <= len(terms_sorted) <= 250:
            ungrounded = {
                t: d for t, d in act_term_map.items()
                if len(t) >= 6 and not RE_GROUNDING.search(d["means_core"]) and 12 <= len(d["means_core"]) <= 220
            }
            u_terms = sorted(ungrounded.keys())
            u_pats = {t: re.compile(r"\b" + re.escape(t) + r"\b", re.I) for t in u_terms}
            for i in range(len(u_terms)):
                ta = u_terms[i]
                da = ungrounded[ta]
                for j in range(i + 1, len(u_terms)):
                    tb = u_terms[j]
                    if ta in tb or tb in ta:
                        continue
                    db = ungrounded[tb]
                    if u_pats[tb].search(da["means_core"]) and u_pats[ta].search(db["means_core"]):
                        fid = make_fid("circular", da["sid"], db["sid"], f"{ta}<->{tb}")
                        emit_fault({
                            "id": fid,
                            "family": "logic",
                            "kind": "circular",
                            "corpus": corpus,
                            "jurisdiction": jur,
                            "act_id": act_id,
                            "title": da["title"],
                            "site_sid": da["sid"],
                            "site_path": da["path"],
                            "target_sid": db["sid"],
                            "target_path": db["path"],
                            "evidence_kind": "reading",
                            "words": da["quote"][:350],
                            "note": f'Mutual 2-step circular definition: "{da["raw_term"]}" and "{db["raw_term"]}" each define the other without external statutory grounding.',
                            "detail": {
                                "term_a": da["raw_term"],
                                "term_b": db["raw_term"],
                                "other_sid": db["sid"],
                                "other_quote": db["quote"][:350],
                                "cycle": [ta, tb, ta],
                            },
                        })

    with open(out_dir / "def_faults.jsonl", "w", encoding="utf-8") as fo:
        for f in faults:
            fo.write(json.dumps(f, ensure_ascii=False) + "\n")

    print(
        f"[defs_indian_law] Done in {time.time() - t0:.1f}s: "
        f"{total_defs} definitions ({exhaustive_defs} exhaustive); "
        f"{len(faults)} definition faults emitted: {dict(counts)}",
        flush=True,
    )


if __name__ == "__main__":
    main()
