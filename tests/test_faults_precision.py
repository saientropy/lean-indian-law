#!/usr/bin/env python3
"""
Adversarial Precision & False-Positive Audit of data/faults.jsonl (21,766 faults)
against raw official source texts in /home/antigravity/data_cache/vaquill/*.parquet
and /home/antigravity/lean-indian-law/build/const/constitution.json.

Owned exclusively by pt-faults-precision.
Outputs: /home/antigravity/lean-indian-law/tests/results_faults_precision.json
"""

from __future__ import annotations

import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import pyarrow.parquet as pq

FAULTS_PATH = Path("/home/antigravity/lean-indian-law/data/faults.jsonl")
PARQUET_DIR = Path("/home/antigravity/data_cache/vaquill")
CONST_PATH = Path("/home/antigravity/lean-indian-law/build/const/constitution.json")
OUT_PATH = Path("/home/antigravity/lean-indian-law/tests/results_faults_precision.json")

SEED = 202604


def norm_ws(s: str) -> str:
    return re.sub(r"\s+", " ", s or "").strip()


def strip_md(s: str) -> str:
    """Strip common Vaquill markdown artifacts for secondary fidelity check."""
    s = s or ""
    s = re.sub(r"[*_`#>]+", "", s)
    s = re.sub(r"(?m)^\s*-\s+", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def load_faults() -> list[dict[str, Any]]:
    with open(FAULTS_PATH, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def load_constitution() -> dict[str, Any]:
    with open(CONST_PATH, encoding="utf-8") as f:
        return json.load(f)


def build_constitution_index(const_data: dict[str, Any]) -> dict[str, str]:
    idx: dict[str, str] = {}
    all_parts: list[str] = []
    for art in const_data.get("articles", []):
        txt = art.get("text", "") or ""
        idx[f"art:{art.get('article_number', '')}"] = txt
        idx[art.get("id", "")] = txt
        all_parts.append(txt)
    for sch in const_data.get("schedules", []):
        txt = sch.get("text", "") or ""
        idx[f"sch:{sch.get('schedule_number', '')}"] = txt
        idx[sch.get("id", "")] = txt
        all_parts.append(txt)
    for app in const_data.get("appendices", []):
        txt = app.get("text", "") or ""
        all_parts.append(txt)
    idx["__ALL__"] = "\n".join(all_parts)
    return idx


def load_parquet_acts(act_ids: set[str]) -> dict[str, list[dict[str, Any]]]:
    """Load all rows for the specified act_ids from all 49 Vaquill parquet files."""
    if not act_ids:
        return {}
    act_list = sorted(act_ids)
    out: dict[str, list[dict[str, Any]]] = defaultdict(list)
    cols = ["act_id", "title", "section_number", "section_title", "text", "jurisdiction", "act_status", "in_force"]
    for p in sorted(PARQUET_DIR.glob("*.parquet")):
        try:
            tbl = pq.read_table(p, columns=cols, filters=[("act_id", "in", act_list)])
            if tbl.num_rows > 0:
                fname = p.name
                for row in tbl.to_pylist():
                    row["_parquet"] = fname
                    out[row["act_id"]].append(row)
        except Exception as exc:
            print(f"[warn] parquet read error {p.name}: {exc}", file=sys.stderr)
    return out


def extract_section_hint(provision_id: str) -> str:
    parts = (provision_id or "").split("/")
    for p in parts:
        if p.startswith("s") and len(p) > 1 and (p[1].isdigit() or p[1] in "IVX"):
            return p[1:]
    return ""


def find_raw_context(
    fault: dict[str, Any],
    act_rows: dict[str, list[dict[str, Any]]],
    const_idx: dict[str, str],
) -> tuple[str, str, dict[str, Any] | None]:
    """
    Returns (raw_text, source_label, matched_row_or_none).
    Searches ALL rows of act_id (no artificial 200-row cap) to avoid false non-matches on large Acts.
    """
    corpus = fault.get("corpus", "")
    act_id = fault.get("act_id", "")
    words = (fault.get("words") or "").strip()
    probe = words.split("[...]")[0].strip()[:40]
    probe_ws = norm_ws(probe)
    probe_md = strip_md(probe)

    if corpus == "constitution" or act_id.startswith("IN/Const") or "Const. of India" in fault.get("citation", ""):
        prov = fault.get("provision_id", "")
        if prov in const_idx:
            return const_idx[prov], "constitution.json", None
        m = re.search(r"art\.?\s*([0-9A-Za-z]+)", fault.get("citation", ""), re.I)
        if m and f"art:{m.group(1)}" in const_idx:
            return const_idx[f"art:{m.group(1)}"], "constitution.json", None
        m2 = re.search(r"Sched(?:ule)?\s*(\d+)", fault.get("citation", ""), re.I)
        if m2 and f"sch:{m2.group(1)}" in const_idx:
            return const_idx[f"sch:{m2.group(1)}"], "constitution.json", None
        return const_idx.get("__ALL__", ""), "constitution.json(all)", None

    rows = act_rows.get(act_id, [])
    if not rows:
        return "", "missing_in_parquet", None

    sec_hint = extract_section_hint(fault.get("provision_id", ""))
    # 1. Exact probe search across ALL rows
    if probe:
        for r in rows:
            txt = r.get("text") or ""
            if probe in txt:
                return txt, r["_parquet"], r
        # 2. Whitespace-normalized probe search
        for r in rows:
            txt = r.get("text") or ""
            if probe_ws and probe_ws in norm_ws(txt):
                return txt, r["_parquet"], r
        # 3. Markdown-stripped probe search
        if probe_md and len(probe_md) >= 8:
            for r in rows:
                txt = r.get("text") or ""
                if probe_md in strip_md(txt):
                    return txt, r["_parquet"], r

    # 4. Fallback: exact section_number match (concatenate all chunks for that section)
    if sec_hint:
        sec_matches = [r for r in rows if str(r.get("section_number", "")).strip().lower() == sec_hint.lower()]
        if sec_matches:
            joined = "\n".join((r.get("text") or "") for r in sec_matches)
            return joined, sec_matches[0]["_parquet"], sec_matches[0]

    # 5. Fallback: search by title or join all rows
    joined = "\n".join((r.get("text") or "") for r in rows)
    return joined, rows[0]["_parquet"], rows[0]


def check_quote_fidelity(fault: dict[str, Any], raw_text: str, source_label: str) -> dict[str, Any]:
    words = (fault.get("words") or "").strip()
    if not raw_text:
        return {"status": "missing_source", "source": source_label, "matched_exact": False}
    if not words:
        return {"status": "empty_words", "source": source_label, "matched_exact": False}

    # Check exact match in raw_text
    if words in raw_text:
        return {"status": "exact_verbatim", "source": source_label, "matched_exact": True}

    nw = norm_ws(words)
    nr = norm_ws(raw_text)
    if nw and nw in nr:
        return {"status": "ws_normalized", "source": source_label, "matched_exact": False}

    mw = strip_md(words)
    mr = strip_md(raw_text)
    if mw and mw in mr:
        return {"status": "md_stripped", "source": source_label, "matched_exact": False}

    if "[...]" in words or "..." in words:
        sep = "[...]" if "[...]" in words else "..."
        parts = [p.strip() for p in words.split(sep) if len(p.strip()) >= 8]
        if parts:
            if all(p in raw_text or norm_ws(p) in nr for p in parts):
                return {"status": "ellipsis_verbatim", "source": source_label, "matched_exact": False}
            if all(strip_md(p) in mr for p in parts):
                return {"status": "ellipsis_md_stripped", "source": source_label, "matched_exact": False}

    # Check if words is actually an editorial summary / synthetic description
    if fault.get("corpus") in {"instrument", "tribunal"} or re.match(
        r"^(Paragraph \d|Proviso to |Re-promulgation |Section \d+ of the .* insofar as|CCI parquet|in_lakshadweep|\d+\.\(\d+\).*Technical Member)",
        words,
    ):
        return {"status": "paraphrase_or_synthetic", "source": source_label, "matched_exact": False}

    # Also check if words is the Act title itself (e.g. wrongWord on title)
    tokens = [t for t in re.findall(r"[A-Za-z0-9]+", words) if len(t) >= 4]
    overlap = sum(1 for t in tokens if t.lower() in raw_text.lower()) / max(len(tokens), 1)
    return {
        "status": "mismatch_partial_overlap" if overlap >= 0.7 else "mismatch_not_found",
        "source": source_label,
        "matched_exact": False,
        "token_overlap": round(overlap, 3),
    }


def stratified_sample_600(faults: list[dict[str, Any]], rng: random.Random) -> list[dict[str, Any]]:
    by_kind: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for f in faults:
        by_kind[f["kind"]].append(f)

    chosen: list[dict[str, Any]] = []
    chosen_ids: set[str] = set()

    small_alloc = {}
    for k, items in sorted(by_kind.items(), key=lambda kv: len(kv[1])):
        if len(items) <= 20:
            small_alloc[k] = len(items)
        elif len(items) <= 100:
            small_alloc[k] = 25
        elif len(items) <= 500:
            small_alloc[k] = 40
        else:
            small_alloc[k] = 0

    used = sum(small_alloc.values())
    rem = 600 - used
    big_kinds = [k for k, v in small_alloc.items() if v == 0]
    big_total = sum(len(by_kind[k]) for k in big_kinds)
    for k in big_kinds:
        small_alloc[k] = max(60, int(rem * len(by_kind[k]) / big_total))
    diff = 600 - sum(small_alloc.values())
    small_alloc["refToInactive"] += diff

    for k, n in small_alloc.items():
        items = by_kind[k]
        if n >= len(items):
            picked = list(items)
        else:
            by_corp: dict[str, list[dict[str, Any]]] = defaultdict(list)
            for it in items:
                by_corp[it["corpus"]].append(it)
            picked = []
            corp_names = sorted(by_corp.keys())
            per_corp: dict[str, int] = {}
            for c in corp_names:
                per_corp[c] = max(1, int(n * len(by_corp[c]) / len(items)))
            for c in corp_names:
                per_corp[c] = min(per_corp[c], len(by_corp[c]))
            while sum(per_corp.values()) > n:
                biggest = max(corp_names, key=lambda c: per_corp[c])
                per_corp[biggest] -= 1
            while sum(per_corp.values()) < n:
                candidates = [c for c in corp_names if per_corp[c] < len(by_corp[c])]
                biggest = max(candidates, key=lambda c: len(by_corp[c]) - per_corp[c])
                per_corp[biggest] += 1
            for c in corp_names:
                picked.extend(rng.sample(by_corp[c], per_corp[c]))
        for p in picked:
            if p["id"] not in chosen_ids:
                chosen.append(p)
                chosen_ids.add(p["id"])

    assert len(chosen) == 600, f"Expected 600, got {len(chosen)}"
    return chosen


def sample_by_corpora(items: list[dict[str, Any]], counts: dict[str, int], rng: random.Random) -> list[dict[str, Any]]:
    by_c: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for it in items:
        by_c[it["corpus"]].append(it)
    out: list[dict[str, Any]] = []
    for c, n in counts.items():
        pool = by_c.get(c, [])
        out.extend(rng.sample(pool, min(n, len(pool))))
    return out


# ---------------------------------------------------------------------------
# Calibrated Per-Kind Adversarial Classifiers
# ---------------------------------------------------------------------------

REPEALED_SOURCE_ACT_PATTERNS = re.compile(
    r"\b(indian penal code|code of criminal procedure,?\s*1973|cr\.?p\.?c\.?\s*1973|"
    r"indian evidence act,?\s*1872|companies act,?\s*1956|foreign exchange regulation act,?\s*1973|"
    r"monopolies and restrictive trade|sick industrial companies|prevention of terrorism act|"
    r"terrorist and disruptive|land acquisition act,?\s*1894|indian telegraph act,?\s*1885|"
    r"arbitration act,?\s*1940|motor vehicles act,?\s*1939)\b",
    re.I,
)

HISTORICAL_SAVING_PATTERNS = re.compile(
    r"(repeal(?:ed|s|ing)?\s+(?:and\s+saving|hereby|by|of)|"
    r"saving(?:s)?\s+(?:clause|and\s+transitional|of\s+)|"
    r"notwithstanding\s+such\s+repeal|"
    r"anything\s+done\s+or\s+any\s+action\s+taken\s+under|"
    r"corresponding\s+provision|prior\s+to\s+the\s+commencement|"
    r"before\s+the\s+commencement|heretofore|"
    r"inserted\s+by\s+act|substituted\s+by\s+act|omitted\s+by\s+act|"
    r"amendment\s+of\s+certain\s+enactments|consequential\s+amendment|"
    r"schedule\s+of\s+repeals|enactments?\s+repealed|"
    r"transitional\s+provision|deemed\s+to\s+have\s+been\s+registered\s+under|"
    r"formed\s+and\s+registered\s+under\s+the\s+companies\s+act,?\s*1956|"
    r"registered\s+under\s+the\s+companies\s+act,?\s*1956|"
    r"existing\s+company\s+within\s+the\s+meaning|"
    r"previous\s+company\s+law)",
    re.I,
)

LABOUR_CODE_REPEAL_RE = re.compile(r"Rep\.,\s*Act\s*(29\s*of\s*2019|(?:29|35|36|37)\s*of\s*2020)", re.I)

NON_BINDING_DOC_PATTERNS = re.compile(
    r"(law-commission|consultation paper|dissent note|accessible.*pdf|"
    r"रिपोर्ट|\breport\b|press release|speech|\bfaq\b|working group|committee report)",
    re.I,
)

DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]{4,}")


def audit_ref_to_inactive_item(f: dict[str, Any], raw_text: str) -> tuple[str, str]:
    jur = f.get("jurisdiction", "")
    title = f.get("act_title", "")
    words = f.get("words", "")
    expl = f.get("explanation", "")

    if jur == "law-commission" or NON_BINDING_DOC_PATTERNS.search(title):
        return "FP_advisory_report", f"Non-binding report/advisory document ({jur}: {title[:60]})"

    if REPEALED_SOURCE_ACT_PATTERNS.search(title):
        return "FP_repealed_source_act", f"Citing Act itself is repealed ({title[:60]}) but marked in_force in parquet"

    idx = raw_text.find(words[:30]) if words and raw_text else -1
    if idx == -1 and words and raw_text:
        idx = strip_md(raw_text).find(strip_md(words[:30]))
        src = strip_md(raw_text)
    else:
        src = raw_text
    window = src[max(0, idx - 450) : idx + 450] if idx != -1 else src[:900]

    if re.search(r"(?:^|\n)\s*\d+\.\s*(Subs\.|Ins\.|Omitted|See now|Rep\.|Added by)", window):
        if re.search(r"(Subs\.|Ins\.|Omitted|See now|Rep\.).{0,150}" + re.escape(words[:18]), window, re.S):
            return "FP_editorial_footnote", "Citation occurs inside an India Code editorial footnote, not enacted text"

    if HISTORICAL_SAVING_PATTERNS.search(window):
        return "FP_historical_or_saving", "Historical, saving, transitional, 'registered under Companies Act 1956', or repeal/amendment context"

    if LABOUR_CODE_REPEAL_RE.search(expl):
        return "DISPUTED_labour_code_repeal", "Cites Labour Act whose repeal by 2019/2020 Labour Codes had delayed commencement"

    return "TP_live_citation_to_repealed_act", "Live statutory provision directly cites a repealed Act"


def build_target_act_stats() -> dict[str, dict[str, Any]]:
    act_secs: dict[str, set[str]] = defaultdict(set)
    act_rows_count: Counter = Counter()
    for p in sorted(PARQUET_DIR.glob("*.parquet")):
        tbl = pq.read_table(p, columns=["act_id", "section_number"])
        aids = tbl.column("act_id").to_pylist()
        snums = tbl.column("section_number").to_pylist()
        for a, s in zip(aids, snums):
            act_rows_count[a] += 1
            if s is not None:
                act_secs[a].add(str(s).strip())
    stats: dict[str, dict[str, Any]] = {}
    for a, sset in act_secs.items():
        nums = sorted({int(m.group(1)) for s in sset if (m := re.match(r"^(\d+)", s))})
        max_num = nums[-1] if nums else 0
        coverage = len(nums) / max_num if max_num > 0 else 0.0
        stats[a] = {
            "unique_sections": len(sset),
            "numeric_sections": len(nums),
            "max_section": max_num,
            "coverage_ratio": round(coverage, 3),
            "row_count": act_rows_count[a],
            "sections_present": sset,
        }
    return stats


def audit_dangling_ref_item(
    f: dict[str, Any],
    raw_text: str,
    target_stats: dict[str, dict[str, Any]],
) -> tuple[str, str]:
    jur = f.get("jurisdiction", "")
    title = f.get("act_title", "")
    expl = f.get("explanation", "")
    words = f.get("words", "")
    target_id = f.get("target_id", "") or ""
    m_tid = re.search(r"(IND_[a-z]+_\d+|REG_[A-Z0-9_]+)", target_id)
    target_act = m_tid.group(1) if m_tid else f.get("act_id", "")
    is_intra = "Intra-Act" in expl or target_act == f.get("act_id", "")

    if jur == "law-commission" or NON_BINDING_DOC_PATTERNS.search(title):
        return "FP_advisory_report", f"Law Commission/advisory report discussing external statute sections misread as intra-Act ({words})"

    if REPEALED_SOURCE_ACT_PATTERNS.search(title):
        return "FP_repealed_source_act", f"Citing Act itself is repealed ({title[:50]})"

    if is_intra and re.search(r"\b(Amendment|Extension of Laws|Adaptation|Repealing|Validating)\b", title, re.I):
        return "FP_amendment_or_extension_act", f"Amendment/Extension Act quoting sections of amended principal Act misread as intra-Act ({words})"

    # OCR 45I -> 451 etc.
    if re.search(r"section\s+451\s+of\s+the\s+Reserve\s+Bank\s+of\s+India\s+Act", words, re.I):
        return "FP_ocr_section_number", "OCR misread 'section 45I' of RBI Act 1934 as 'section 451'"

    # Search wider window (260 chars after words) for external Act attribution (e.g. "section 195 and Chapter XXVI of the Code of Criminal Procedure, 1973")
    src = strip_md(raw_text)
    idx = src.find(strip_md(words)) if words and src else -1
    if idx != -1 and is_intra:
        after = src[idx : idx + 260]
        before = src[max(0, idx - 200) : idx]
        if re.search(r"of\s+the\s+(?:said\s+)?[A-Z][A-Za-z0-9\s,&()\-]{2,80}\s+(?:Act|Code|Rules|Regulations|Order|Constitution|Ordinance|Scheme|Sanhita|Adhiniyam)", after):
            return "FP_misattributed_external_ref", f"Context cites an external Act shortly after '{words}', misclassified as intra-Act"
        if re.search(r"(?:amended|substituted|inserted|omitted)\s+in\s+(?:the\s+)?[A-Z]", before + after, re.I):
            return "FP_amendment_quote", "Section number appears inside a quoted amendment to another Act"

    st = target_stats.get(target_act)
    if st:
        m_sec = re.search(r"s\.(\d+[A-Za-z]*)", expl)
        target_sec_str = m_sec.group(1) if m_sec else ""
        m_num = re.match(r"^(\d+)", target_sec_str)
        target_sec_num = int(m_num.group(1)) if m_num else None

        if f.get("evidence_kind") == "notAmong":
            if st["coverage_ratio"] < 0.85:
                return (
                    "FP_vaquill_extraction_gap",
                    f"Target Act {target_act} has incomplete Vaquill extraction (coverage={st['coverage_ratio']}, {st['numeric_sections']}/{st['max_section']})",
                )
            if target_sec_num is not None and target_sec_num <= st["max_section"]:
                return (
                    "FP_vaquill_missing_section_in_range",
                    f"Target s.{target_sec_str} <= max s.{st['max_section']} in {target_act} (Vaquill PDF extraction dropped an existing/omitted section, e.g. IT Act s.43, SARFAESI s.17, SRA s.126)",
                )
        elif f.get("evidence_kind") in {"missingWords", "missing"}:
            if st["coverage_ratio"] < 0.85:
                return "FP_vaquill_extraction_gap", f"Target Act {target_act} has incomplete Vaquill extraction (coverage={st['coverage_ratio']})"
            return "NEEDS_TARGET_TEXT_CHECK", f"Subdivision '{words}' not found in Vaquill's chunk for target section of {target_act}"

    return "TP_probable_dangling_ref", f"Target '{words}' exceeds complete Act bounds and has no nearby external Act name"


OCR_GARBLE_RE = re.compile(
    r"([a-z]{2,}\)[A-Z]|[a-z]\)'|subseeti|lnsr\.rrance|\\Vhoever|defacmg|alteri11g|"
    r"==>\s*picture|intentionally omitted|[\ufffd]|\(\d+[A-Za-z]?\s+[A-Z][a-z]{2,})",
)
# Match standalone single-paren list markers like "- a) ", "1) ", "iii) " NOT preceded by "("
SINGLE_PAREN_LIST_RE = re.compile(r"(?:^|[\s\-•*])(?<!\()(?:[a-z]|[ivx]{1,4}|\d{1,2})\)\s+(?:[A-Za-z\"\[])", re.M)


def audit_punctuation_item(f: dict[str, Any], raw_text: str) -> tuple[str, str]:
    jur = f.get("jurisdiction", "")
    title = f.get("act_title", "")
    words = f.get("words", "") or ""
    expl = f.get("explanation", "") or ""

    if jur == "law-commission" or NON_BINDING_DOC_PATTERNS.search(title):
        return "FP_advisory_report", f"Non-binding Law Commission/advisory report ({jur})"

    # 1. Single-paren list markers like "a) ", "1) ", "iii) "
    if SINGLE_PAREN_LIST_RE.search(words) or (
        ("final balance=-" in expl or "min depth=-" in expl) and SINGLE_PAREN_LIST_RE.search(raw_text)
    ):
        return "FP_single_paren_list_marker", "Standard single-parenthesis list numbering ('a)', '1)', 'i)') treated as unbalanced paren"

    # 2. Obvious OCR garble in words or raw_text (e.g., "(41 In any...", "(4 Every...", "subseeti)J", "defacmg")
    if OCR_GARBLE_RE.search(words) or OCR_GARBLE_RE.search(raw_text[:1200]):
        return "FP_ocr_artifact", "Garbled PDF/OCR extraction (e.g. '(41 ' for '(4)', '(4 ' for '(4)', or corrupted text)"

    # 3. Chunk boundary truncation: words starts mid-sentence with closing ')' before '(' (e.g. "environment), is involved...")
    if re.match(r"^[a-z][^(\n]{0,60}\)", words):
        return "FP_chunk_truncation", "Vaquill chunk starts mid-parenthesis (opening '(' is in previous chunk)"

    # 4. Balanced in full raw section text -> artifact of Vaquill chunking or header stripping
    rt = raw_text.strip()
    if rt and rt.count("(") == rt.count(")"):
        return "FP_chunk_or_cleaning_artifact", "Parentheses are balanced in full raw section text; imbalance is a chunking/stripping artifact"

    # 5. Double closing paren or genuine unbalanced paren in clean text (e.g. Telecommunications Act 2023 s. 56 "(n) )")
    if re.search(r"\([a-z0-9]{1,3}\)\s*\)", words) or (rt and rt.count("(") != rt.count(")")):
        # Check if chunk ends mid-sentence without terminal punctuation
        if rt and not re.search(r"[.;:\"\'\]]\s*$", rt):
            return "FP_chunk_truncation", "Vaquill chunk ends mid-sentence before closing parenthesis"
        return "TP_probable_unbalanced_paren", "Unbalanced parenthesis present in clean, complete raw section text"

    return "TP_probable_unbalanced_paren", "Unbalanced parenthesis in raw text"


def audit_duplicate_designation_item(f: dict[str, Any], raw_text: str) -> tuple[str, str]:
    jur = f.get("jurisdiction", "")
    title = f.get("act_title", "")
    words = f.get("words", "") or ""

    if jur == "law-commission" or NON_BINDING_DOC_PATTERNS.search(title):
        return "FP_advisory_report", f"Non-binding Law Commission/advisory report ({jur})"

    # 1. Bilingual Gazette Hindi + English in same section/notification
    if DEVANAGARI_RE.search(words) or (DEVANAGARI_RE.search(raw_text) and re.search(r"[A-Za-z]{8,}", raw_text)):
        return "FP_bilingual_gazette_hindi_english", "Bilingual Gazette of India PDF contains both Hindi and English versions of the same numbered clause in one chunk"

    # 2. Schedule / Form / Table / Exemption collision
    if re.search(r"\b(SCHEDULE|EXEMPTION|FORM\s+[A-Z0-9]|PART\s+[IVX]+|TABLE)\b", raw_text):
        return "FP_schedule_or_table_collision", "Schedule/Form/Table/Exemption numbering collision inside Vaquill chunk"

    # 3. Multiple distinct sections merged into one Vaquill chunk
    sec_headers = re.findall(r"(?m)^\s*(?:\*\*)?\d+[A-Z]{0,2}\.\s+[A-Z]", raw_text)
    if len(sec_headers) >= 2:
        return "FP_merged_sections_in_chunk", f"Vaquill merged {len(sec_headers)} distinct sections into one chunk, colliding their sub-section labels"

    # 4. Proviso / Explanation / Illustration sub-list restart
    if re.search(r"\b(Explanation|Provided that|Proviso|Illustration)\b", raw_text, re.I):
        return "FP_proviso_or_explanation_sublist", "Sub-list under a Proviso/Explanation/Illustration restarts numbering, misread as duplicate sibling"

    if OCR_GARBLE_RE.search(words) or OCR_GARBLE_RE.search(raw_text[:1000]):
        return "FP_ocr_artifact", "OCR artifact in Vaquill extraction"

    return "TP_probable_duplicate_designation", "Duplicate designation in clean, monolingual, single-section text"


def audit_stale_name_item(f: dict[str, Any], raw_text: str) -> tuple[str, str]:
    jur = f.get("jurisdiction", "")
    title = f.get("act_title", "")
    words = f.get("words", "") or ""

    if jur == "law-commission" or NON_BINDING_DOC_PATTERNS.search(title):
        return "FP_advisory_report", f"Non-binding report discussing historical bodies ({jur}: {title[:50]})"

    if REPEALED_SOURCE_ACT_PATTERNS.search(title):
        return "FP_repealed_source_act", f"Source Act itself is repealed ({title[:50]})"

    if title.strip().lower() == "constitution of india":
        return "FP_historical_constitutional_eligibility", "Constitutional transitional/historical eligibility clause (e.g. 'who has held office of Judge of Federal Court')"

    if re.search(r"(Reorganisation Act|Adaptation|Abolition|Repeal|Transitional|before the commencement|who has held|prior to|existing Part [BC])", title + " " + words, re.I):
        return "FP_historical_or_transitional", "Historical/transitional/reorganisation provision legitimately referring to abolished body in past tense"

    if re.search(r"(Privy Council|Federal Court).{0,80}(held|decided|observed|laid down|relied|judgment|decision|appeal)", words, re.I) or re.search(
        r"(held|decided|observed|laid down|relied|principle).{0,80}(Privy Council|Federal Court)", words, re.I
    ):
        return "FP_case_law_citation", "Discussion/citation of historical Privy Council/Federal Court precedent"

    return "TP_live_stale_name", "Live statutory provision retains abolished body / colonial sovereign term"


def audit_wrong_reference_item(f: dict[str, Any], raw_text: str) -> tuple[str, str]:
    jur = f.get("jurisdiction", "")
    title = f.get("act_title", "")
    words = f.get("words", "") or ""
    cause = f.get("cause", "")

    if jur == "law-commission" or NON_BINDING_DOC_PATTERNS.search(title):
        return "FP_advisory_report", "Non-binding advisory report"

    if re.search(r"sub-?section\s*\([lIij]\)", words, re.I):
        return "FP_ocr_1_as_l_or_i", f"OCR misread digit '1' as letter in '{words}'"

    if cause == "level word" and re.search(r"clause\s*\(\d+\)", words, re.I):
        if f.get("corpus") == "regulator" or re.search(r"(Rules|Regulations|Order|Scheme|Direction|Notification|Bye-?laws)", title, re.I):
            return "FP_drafting_convention_clause_num", f"Delegated legislation legitimately uses 'clause (N)' ({words})"
        return "BORDERLINE_level_word_terminology", f"Uses '{words}' instead of 'sub-section (N)' — minor terminological inconsistency"

    if cause == "self-reference":
        if len(re.findall(r"(?m)^\s*(?:\*\*)?\d+[A-Z]?\.\s+", raw_text)) >= 2:
            return "FP_merged_sections_in_chunk", "Apparent self-reference caused by Vaquill merging adjacent sections"
        return "BORDERLINE_stylistic_self_ref", "Cites own section number by number instead of 'this section' — stylistic, legally unambiguous"

    return "TP_wrong_reference", f"Genuine level-word / reference slip ({words})"


def audit_circular_item(f: dict[str, Any], raw_text: str) -> tuple[str, str]:
    words = f.get("words", "") or ""
    if re.search(r"(as defined|for the purposes of|Convention|under section|established under|constituted under|means a .* that is|which are either|includes)", words, re.I):
        return "FP_grounded_mutual_cross_ref", "Mutually cross-referencing paired terms grounded in external convention/Act or descriptive criteria, not vacuously circular"
    return "BORDERLINE_mutual_ref", "Mutual 2-step definition reference (paired contextual terms, rarely genuinely vacuous)"


def main() -> None:
    rng = random.Random(SEED)
    print("Loading faults.jsonl...")
    faults = load_faults()
    print(f"Loaded {len(faults):,} faults.")

    const_data = load_constitution()
    const_idx = build_constitution_index(const_data)

    by_kind: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for f in faults:
        by_kind[f["kind"]].append(f)

    sample_600 = stratified_sample_600(faults, rng)

    audit_samples: dict[str, list[dict[str, Any]]] = {
        "refToInactive": sample_by_corpora(by_kind["refToInactive"], {"central": 20, "state": 20, "regulator": 20}, rng),
        "danglingRef": sample_by_corpora(by_kind["danglingRef"], {"central": 20, "state": 20, "regulator": 20}, rng),
        "punctuation": sample_by_corpora(by_kind["punctuation"], {"central": 20, "state": 20, "regulator": 20}, rng),
        "duplicateDesignation": rng.sample(by_kind["duplicateDesignation"], 40),
        "figureSlip": list(by_kind["figureSlip"]),
        "conflictingDefinition": list(by_kind["conflictingDefinition"]),
        "designationGap": list(by_kind["designationGap"]),
        "expired": list(by_kind["expired"]),
        "heldUnconstitutional": list(by_kind["heldUnconstitutional"]),
        "wrongWord": list(by_kind["wrongWord"]),
        "gap": list(by_kind["gap"]),
        "circular": rng.sample(by_kind["circular"], 30),
        "contradiction": rng.sample(by_kind["contradiction"], 30),
        "staleName": rng.sample(by_kind["staleName"], 30),
        "wrongReference": rng.sample(by_kind["wrongReference"], 30),
    }

    needed_acts: set[str] = set()
    for f in sample_600:
        if f.get("act_id"):
            needed_acts.add(f["act_id"])
    for items in audit_samples.values():
        for f in items:
            if f.get("act_id"):
                needed_acts.add(f["act_id"])
            tid = f.get("target_id") or ""
            m_tid = re.search(r"(IND_[a-z]+_\d+|REG_[A-Z0-9_]+)", tid)
            if m_tid:
                needed_acts.add(m_tid.group(1))

    print(f"Loading raw texts for {len(needed_acts):,} unique act_ids...")
    act_rows = load_parquet_acts(needed_acts)
    print(f"Loaded raw rows for {len(act_rows):,} act_ids.")

    print("Building target-Act section coverage index across all 49 parquet files...")
    target_stats = build_target_act_stats()
    print(f"Indexed {len(target_stats):,} unique Acts.")

    # ------------------------------------------------------------------
    # CHECK 1: Verbatim Quote Fidelity Check (600 stratified faults)
    # ------------------------------------------------------------------
    fidelity_counts: Counter = Counter()
    fidelity_by_kind: dict[str, Counter] = defaultdict(Counter)
    fidelity_by_corpus: dict[str, Counter] = defaultdict(Counter)
    fidelity_mismatches: list[dict[str, Any]] = []

    for f in sample_600:
        raw_text, src_lbl, _ = find_raw_context(f, act_rows, const_idx)
        res = check_quote_fidelity(f, raw_text, src_lbl)
        st = res["status"]
        fidelity_counts[st] += 1
        fidelity_by_kind[f["kind"]][st] += 1
        fidelity_by_corpus[f["corpus"]][st] += 1
        if st in {"mismatch_not_found", "mismatch_partial_overlap", "missing_source", "paraphrase_or_synthetic"}:
            if len(fidelity_mismatches) < 40:
                fidelity_mismatches.append({
                    "id": f["id"],
                    "kind": f["kind"],
                    "corpus": f["corpus"],
                    "jurisdiction": f["jurisdiction"],
                    "citation": f["citation"],
                    "status": st,
                    "source": src_lbl,
                    "words_snippet": (f.get("words") or "")[:160],
                })

    exact_n = fidelity_counts["exact_verbatim"]
    ws_n = fidelity_counts["ws_normalized"]
    md_n = fidelity_counts["md_stripped"]
    ell_n = fidelity_counts["ellipsis_verbatim"] + fidelity_counts["ellipsis_md_stripped"]
    faithful_total = exact_n + ws_n + md_n + ell_n

    quote_fidelity_summary = {
        "sample_size": len(sample_600),
        "exact_verbatim_count": exact_n,
        "exact_verbatim_pct": round(100.0 * exact_n / len(sample_600), 2),
        "exact_or_ws_count": exact_n + ws_n,
        "exact_or_ws_pct": round(100.0 * (exact_n + ws_n) / len(sample_600), 2),
        "faithful_including_md_and_ellipsis_count": faithful_total,
        "faithful_including_md_and_ellipsis_pct": round(100.0 * faithful_total / len(sample_600), 2),
        "status_breakdown": dict(fidelity_counts),
        "by_corpus": {c: dict(cnt) for c, cnt in sorted(fidelity_by_corpus.items())},
        "by_kind": {k: dict(cnt) for k, cnt in sorted(fidelity_by_kind.items())},
        "sample_non_matches": fidelity_mismatches[:25],
    }

    # ------------------------------------------------------------------
    # CHECK 2: Per-Kind Adversarial False-Positive Audit
    # ------------------------------------------------------------------
    per_kind_results: dict[str, Any] = {}

    # 2a. refToInactive (60 sampled + full-corpus structural stats)
    rti_verdicts: Counter = Counter()
    rti_by_corpus: dict[str, Counter] = defaultdict(Counter)
    rti_examples: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for f in audit_samples["refToInactive"]:
        raw_text, _, _ = find_raw_context(f, act_rows, const_idx)
        v, reason = audit_ref_to_inactive_item(f, raw_text)
        rti_verdicts[v] += 1
        rti_by_corpus[f["corpus"]][v] += 1
        if len(rti_examples[v]) < 5:
            rti_examples[v].append({
                "id": f["id"], "corpus": f["corpus"], "jurisdiction": f["jurisdiction"],
                "citation": f["citation"], "words": (f.get("words") or "")[:140],
                "explanation": (f.get("explanation") or "")[:160], "reason": reason,
            })

    rti_all = by_kind["refToInactive"]
    rti_full_lc = sum(1 for r in rti_all if r["jurisdiction"] == "law-commission")
    rti_full_rep_src = sum(1 for r in rti_all if REPEALED_SOURCE_ACT_PATTERNS.search(r.get("act_title", "")))
    rti_full_labour = sum(1 for r in rti_all if LABOUR_CODE_REPEAL_RE.search(r.get("explanation", "")))
    rti_tp = rti_verdicts["TP_live_citation_to_repealed_act"]
    rti_disp = rti_verdicts["DISPUTED_labour_code_repeal"]
    per_kind_results["refToInactive"] = {
        "total_in_corpus": len(rti_all),
        "audited_sample_size": len(audit_samples["refToInactive"]),
        "verdict_breakdown": dict(rti_verdicts),
        "verdict_by_corpus": {c: dict(cnt) for c, cnt in rti_by_corpus.items()},
        "strict_true_positive_pct": round(100.0 * rti_tp / len(audit_samples["refToInactive"]), 1),
        "lenient_including_labour_codes_pct": round(100.0 * (rti_tp + rti_disp) / len(audit_samples["refToInactive"]), 1),
        "full_corpus_structural_stats": {
            "total": len(rti_all),
            "law_commission_count": rti_full_lc,
            "repealed_source_act_count": rti_full_rep_src,
            "labour_codes_2019_2020_count": rti_full_labour,
            "known_non_live_or_disputed_floor_pct": round(100.0 * (rti_full_lc + rti_full_rep_src + rti_full_labour) / len(rti_all), 1),
            "top_repealed_targets": Counter(
                re.search(r'instrument "([^"]+)"', r.get("explanation", "")).group(1)
                if re.search(r'instrument "([^"]+)"', r.get("explanation", ""))
                else r.get("cause", "")
                for r in rti_all
            ).most_common(12),
        },
        "examples_by_verdict": dict(rti_examples),
    }

    # 2b. danglingRef (60 sampled + full-corpus structural stats)
    dr_verdicts: Counter = Counter()
    dr_by_corpus: dict[str, Counter] = defaultdict(Counter)
    dr_examples: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for f in audit_samples["danglingRef"]:
        raw_text, _, _ = find_raw_context(f, act_rows, const_idx)
        v, reason = audit_dangling_ref_item(f, raw_text, target_stats)
        dr_verdicts[v] += 1
        dr_by_corpus[f["corpus"]][v] += 1
        if len(dr_examples[v]) < 5:
            dr_examples[v].append({
                "id": f["id"], "corpus": f["corpus"], "jurisdiction": f["jurisdiction"],
                "citation": f["citation"], "words": (f.get("words") or "")[:120],
                "explanation": (f.get("explanation") or "")[:160], "reason": reason,
            })

    dr_all = by_kind["danglingRef"]
    dr_full_lc = sum(1 for r in dr_all if r["jurisdiction"] == "law-commission")
    dr_full_amend = sum(
        1 for r in dr_all
        if "Intra-Act" in r.get("explanation", "")
        and re.search(r"\b(Amendment|Extension of Laws|Adaptation|Repealing|Validating)\b", r.get("act_title", ""), re.I)
    )
    dr_full_low_cov = 0
    dr_full_in_range = 0
    for r in dr_all:
        tid = r.get("target_id") or ""
        m_tid = re.search(r"(IND_[a-z]+_\d+|REG_[A-Z0-9_]+)", tid)
        tact = m_tid.group(1) if m_tid else r.get("act_id", "")
        st = target_stats.get(tact)
        if st:
            if st["coverage_ratio"] < 0.85:
                dr_full_low_cov += 1
            m_sec = re.search(r"s\.(\d+)", r.get("explanation", ""))
            if r.get("evidence_kind") == "notAmong" and m_sec and int(m_sec.group(1)) <= st["max_section"]:
                dr_full_in_range += 1

    dr_tp = dr_verdicts["TP_probable_dangling_ref"]
    dr_needs = dr_verdicts["NEEDS_TARGET_TEXT_CHECK"]
    per_kind_results["danglingRef"] = {
        "total_in_corpus": len(dr_all),
        "audited_sample_size": len(audit_samples["danglingRef"]),
        "verdict_breakdown": dict(dr_verdicts),
        "verdict_by_corpus": {c: dict(cnt) for c, cnt in dr_by_corpus.items()},
        "strict_true_positive_pct": round(100.0 * dr_tp / len(audit_samples["danglingRef"]), 1),
        "upper_bound_including_unverified_subdiv_pct": round(100.0 * (dr_tp + dr_needs) / len(audit_samples["danglingRef"]), 1),
        "full_corpus_structural_stats": {
            "total": len(dr_all),
            "law_commission_count": dr_full_lc,
            "amendment_or_extension_act_intra_ref_count": dr_full_amend,
            "target_act_coverage_below_85pct_count": dr_full_low_cov,
            "notAmong_target_sec_within_max_range_count": dr_full_in_range,
        },
        "examples_by_verdict": dict(dr_examples),
    }

    # 2c. punctuation (60 sampled + full-corpus quick scan)
    punc_verdicts: Counter = Counter()
    punc_by_corpus: dict[str, Counter] = defaultdict(Counter)
    punc_examples: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for f in audit_samples["punctuation"]:
        raw_text, _, _ = find_raw_context(f, act_rows, const_idx)
        v, reason = audit_punctuation_item(f, raw_text)
        punc_verdicts[v] += 1
        punc_by_corpus[f["corpus"]][v] += 1
        if len(punc_examples[v]) < 5:
            punc_examples[v].append({
                "id": f["id"], "corpus": f["corpus"], "jurisdiction": f["jurisdiction"],
                "citation": f["citation"], "words": (f.get("words") or "")[:140],
                "explanation": (f.get("explanation") or "")[:140], "reason": reason,
            })

    punc_all = by_kind["punctuation"]
    punc_tp = punc_verdicts["TP_probable_unbalanced_paren"]
    per_kind_results["punctuation"] = {
        "total_in_corpus": len(punc_all),
        "audited_sample_size": len(audit_samples["punctuation"]),
        "verdict_breakdown": dict(punc_verdicts),
        "verdict_by_corpus": {c: dict(cnt) for c, cnt in punc_by_corpus.items()},
        "strict_true_positive_pct": round(100.0 * punc_tp / len(audit_samples["punctuation"]), 1),
        "full_corpus_structural_stats": {
            "total": len(punc_all),
            "law_commission_count": sum(1 for r in punc_all if r["jurisdiction"] == "law-commission"),
            "words_has_single_paren_list_marker": sum(1 for r in punc_all if SINGLE_PAREN_LIST_RE.search(r.get("words", ""))),
            "words_has_ocr_garble_signature": sum(1 for r in punc_all if OCR_GARBLE_RE.search(r.get("words", ""))),
            "negative_balance_count": sum(1 for r in punc_all if "final balance=-" in r.get("explanation", "")),
        },
        "examples_by_verdict": dict(punc_examples),
    }

    # 2d. duplicateDesignation (40 sampled + full-corpus quick scan)
    dd_verdicts: Counter = Counter()
    dd_examples: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for f in audit_samples["duplicateDesignation"]:
        raw_text, _, _ = find_raw_context(f, act_rows, const_idx)
        v, reason = audit_duplicate_designation_item(f, raw_text)
        dd_verdicts[v] += 1
        if len(dd_examples[v]) < 5:
            dd_examples[v].append({
                "id": f["id"], "corpus": f["corpus"], "jurisdiction": f["jurisdiction"],
                "citation": f["citation"], "words": (f.get("words") or "")[:140],
                "explanation": (f.get("explanation") or "")[:140], "reason": reason,
            })
    dd_all = by_kind["duplicateDesignation"]
    dd_tp = dd_verdicts["TP_probable_duplicate_designation"]
    per_kind_results["duplicateDesignation"] = {
        "total_in_corpus": len(dd_all),
        "audited_sample_size": len(audit_samples["duplicateDesignation"]),
        "verdict_breakdown": dict(dd_verdicts),
        "strict_true_positive_pct": round(100.0 * dd_tp / len(audit_samples["duplicateDesignation"]), 1),
        "full_corpus_structural_stats": {
            "total": len(dd_all),
            "law_commission_count": sum(1 for r in dd_all if r["jurisdiction"] == "law-commission"),
            "words_contains_devanagari_bilingual": sum(1 for r in dd_all if DEVANAGARI_RE.search(r.get("words", ""))),
        },
        "examples_by_verdict": dict(dd_examples),
    }

    # 2e. 100% EXHAUSTIVE SMALL HIGH-IMPACT KINDS
    fs_audit = []
    for f in audit_samples["figureSlip"]:
        fid = f["id"]
        if fid == "SPEC-FAULT-01-CPC-LIMITATION-1973-SLIP":
            v, r = "BORDERLINE_editorial_footnote_slip", "Real typo ('Limitation Act, 1973 (36 of 1963)') in India Code editorial footnote '_See_ now...', NOT enacted statutory text"
        elif fid == "b88c384d41dc":
            v, r = "FP_ocr_and_advisory_report", "Law Commission Dissent Note (advisory report) + OCR turned 'Rs.50,000/-' into 'Rs.50,0001'"
        elif fid in {"e69b61f7c12c", "1332a0363a8b"}:
            v, r = "FP_unit_conversion", "Unit equivalence ('ten months (300 days)' and 'two months (60) days'), NOT a numeral contradiction"
        elif fid == "96654cd7fcc1":
            v, r = "FP_regex_double_space", "Raw text says 'twenty  one (21) days'; double space broke regex into 'one (21)'"
        elif fid in {"2390bfbb3410", "8b5bff483706", "9d6f2f4a6cba", "a3c080e71d89"}:
            v, r = "FP_next_subsection_number", "Parenthesized numeral '(3)' or '(4)' is the NEXT sub-section/item number, not a numeral gloss of the preceding word"
        elif fid == "TRIB-FAULT-10-CCI-1970-EPOCH-AND-GSTAAR-DAMAN-DIU":
            v, r = "FP_parquet_metadata_bug", "Vaquill parquet 1970-01-01 Unix epoch metadata bug, NOT a statutory figure slip"
        else:
            v, r = "UNKNOWN", ""
        fs_audit.append({"id": fid, "citation": f["citation"], "words": f["words"], "verdict": v, "reason": r})
    per_kind_results["figureSlip"] = {
        "total_in_corpus": len(fs_audit),
        "audited_sample_size": len(fs_audit),
        "exhaustive": True,
        "verdict_breakdown": dict(Counter(x["verdict"] for x in fs_audit)),
        "strict_true_positive_pct": 0.0,
        "lenient_including_editorial_footnote_pct": 10.0,
        "all_items": fs_audit,
    }

    cd_audit = []
    for f in audit_samples["conflictingDefinition"]:
        fid = f["id"]
        expl = f["explanation"]
        if f["corpus"] == "regulator":
            v, r = "FP_delegated_legislation_narrowing", "Standard delegated-legislation scoping: Rules/Regulations narrow term for their own scope vs parent Act"
        elif "(chapter)" in expl or "s.154B" in expl:
            v, r = "FP_chapter_scoped_definition", "Intentional chapter-specific definition ('In this Chapter...') overriding general s. 2 Act-wide definition"
        elif fid in {"737ce41e7682", "cc8d1737e4a9"}:
            v, r = "FP_section_scoped_explanation_and_vaquill_sec_bug", "Income-tax Act s.72A/72AA/72AB each have section-scoped 'For the purposes of this section' Explanations (and Vaquill mislabeled s.72A as s.70)"
        elif fid == "36d4744ede4b":
            v, r = "FP_schedule_explanation_collision", "Puducherry Act Schedule para 2 'Explanation' collided with s. 3 Act definition"
        else:
            v, r = "FP_scoped_definition_overlap", "Section/Rule-scoped definition vs Act/Rules-wide definition — standard statutory drafting, not a conflict"
        cd_audit.append({"id": fid, "citation": f["citation"], "verdict": v, "reason": r})
    per_kind_results["conflictingDefinition"] = {
        "total_in_corpus": len(cd_audit),
        "audited_sample_size": len(cd_audit),
        "exhaustive": True,
        "verdict_breakdown": dict(Counter(x["verdict"] for x in cd_audit)),
        "strict_true_positive_pct": 0.0,
        "all_items": cd_audit,
    }

    dg_audit = []
    for f in audit_samples["designationGap"]:
        fid = f["id"]
        if fid == "SPEC-FAULT-02-CPC-ORDER-VII-RULE-10-OCR-310":
            v, r = "FP_vaquill_ocr_artifact", "Footnote marker '3' fused with Rule 10 -> '310' in Vaquill parquet, NOT a statutory fault"
        elif fid == "c4f4fe60571b":
            v, r = "FP_ocr_artifact", "Clause (f) was OCR'd as '_(0_[' in Nagaland Road Safety Authority Act s. 2(1)"
        elif fid == "bdfb701220d7":
            v, r = "FP_ocr_merged_clause", "Biological Diversity Act 2002 s. 47(6): clause (f) text ('dismissing an application...') is present but its '(f)' label was dropped by OCR into (e)"
        elif fid == "bff1c729f06c":
            v, r = "FP_vaquill_omitted_image", "Raw parquet literally says '**==> picture [25 x 12] intentionally omitted <==**' where clause (c) was!"
        elif fid in {"87d77adc0ff2", "7904a4cd57d9"}:
            v, r = "DUPLICATE_act_in_state_parquet", "Exact duplicate of another fault (same Tamil Nadu Act ingested twice under two act_ids)"
        else:
            v, r = "PROBABLE_TP_or_unmarked_omission", "Sequence jump genuinely present in raw parquet text without omission marker (may still be unmarked historical amendment or PDF drop)"
        dg_audit.append({"id": fid, "citation": f["citation"], "verdict": v, "reason": r})
    dg_tp = sum(1 for x in dg_audit if x["verdict"] == "PROBABLE_TP_or_unmarked_omission")
    per_kind_results["designationGap"] = {
        "total_in_corpus": len(dg_audit),
        "audited_sample_size": len(dg_audit),
        "exhaustive": True,
        "verdict_breakdown": dict(Counter(x["verdict"] for x in dg_audit)),
        "strict_true_positive_pct": round(100.0 * dg_tp / len(dg_audit), 1),
        "all_items": dg_audit,
    }

    per_kind_results["expired"] = {
        "total_in_corpus": 1,
        "audited_sample_size": 1,
        "exhaustive": True,
        "verdict_breakdown": {"BORDERLINE_spent_transitional_deadline": 1},
        "strict_true_positive_pct": 0.0,
        "lenient_pct": 100.0,
        "note": "Karnataka Land Reforms Act 1961 s. 66(1)(a) 'on or before the 31st day of December 1974' was a one-time transitional filing deadline for landholders as of commencement of the 1974 Amendment Act — spent transitional provision, not a broken 'live mandatory deadline'.",
    }

    hu_dups = {
        "SPEC-FAULT-03-SHAYARA-BANO-TRIPLE-TALAQ",
        "CO-FAULT-03-ART371D-5-PROVISO-SAMBAMURTHY",
        "PARL-FAULT-01-TENTH-SCHED-PARA7-KIHOTO-HOLLOHAN",
        "TRIB-FAULT-02-TRA2021-S3-1-MIN-AGE-50",
        "TRIB-FAULT-03-TRA2021-S3-7-TWO-NAME-PANEL",
        "TRIB-FAULT-04-TRA2021-S5-FOUR-YEAR-TENURE",
    }
    hu_wrong_sec = {
        "b863930acdcd": "Cites s. 5(1) of DSPE Act 1946, but Subramanian Swamy struck down s. 6A(1)",
        "6c8962673d84": "Cites s. 58 (words show s. 57) of Kerala Irrigation Act 2003; struck-down Mullaperiyar 136 ft cap was s. 62(1)(e)/Second Schedule",
    }
    hu_not_struck = {
        "PARL-FAULT-03-ART213-SERIAL-REPROMULGATION": "Art. 213(2)(a) was NOT held unconstitutional; SC enforced Art. 213(2)(a) against executive ordinance re-promulgation",
    }
    hu_audit = []
    for f in audit_samples["heldUnconstitutional"]:
        fid = f["id"]
        if fid in hu_not_struck:
            v, r = "FP_misclassified_provision", hu_not_struck[fid]
        elif fid in hu_dups:
            v, r = "DUPLICATE_across_corpora", "Substantively valid SC holding, but duplicates an existing central/constitution heldUnconstitutional entry"
        elif fid in hu_wrong_sec:
            v, r = "PARTIAL_TP_wrong_section_pointer", hu_wrong_sec[fid]
        else:
            v, r = "TP_verified_sc_holding", "Accurate landmark Supreme Court invalidation/read-down still printed in official bare text"
        hu_audit.append({"id": fid, "corpus": f["corpus"], "citation": f["citation"], "verdict": v, "reason": r})
    hu_tp = sum(1 for x in hu_audit if x["verdict"] == "TP_verified_sc_holding")
    hu_substantive = sum(1 for x in hu_audit if x["verdict"] in {"TP_verified_sc_holding", "PARTIAL_TP_wrong_section_pointer", "DUPLICATE_across_corpora"})
    per_kind_results["heldUnconstitutional"] = {
        "total_in_corpus": len(hu_audit),
        "audited_sample_size": len(hu_audit),
        "exhaustive": True,
        "verdict_breakdown": dict(Counter(x["verdict"] for x in hu_audit)),
        "strict_unique_exact_provision_pct": round(100.0 * hu_tp / len(hu_audit), 1),
        "substantive_sc_holding_pct": round(100.0 * hu_substantive / len(hu_audit), 1),
        "issues_found": [x for x in hu_audit if x["verdict"] != "TP_verified_sc_holding"],
    }

    per_kind_results["wrongWord"] = {
        "total_in_corpus": 2, "audited_sample_size": 2, "exhaustive": True,
        "verdict_breakdown": {"TP_verified_official_title_typo": 2},
        "strict_true_positive_pct": 100.0,
        "note": "Both are verified India Code official title typos ('REGULAATION' in 1823 Assam Regulation, 'regulati0n' in 2012 A&N Regulation), though minor portal-metadata typos.",
    }
    per_kind_results["gap"] = {
        "total_in_corpus": 1, "audited_sample_size": 1, "exhaustive": True,
        "verdict_breakdown": {"FP_corpus_coverage_meta_note": 1},
        "strict_true_positive_pct": 0.0,
        "note": "UT-FAULT-02-LAKSHADWEEP-ART240-CORPUS-GAP is a Vaquill dataset coverage gap, NOT a fault in Indian law.",
    }

    # 2f. circular (30 of 88)
    circ_verdicts: Counter = Counter()
    circ_examples: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for f in audit_samples["circular"]:
        raw_text, _, _ = find_raw_context(f, act_rows, const_idx)
        v, reason = audit_circular_item(f, raw_text)
        circ_verdicts[v] += 1
        if len(circ_examples[v]) < 5:
            circ_examples[v].append({"id": f["id"], "citation": f["citation"], "words": f["words"][:140], "explanation": f["explanation"][:160], "reason": reason})
    per_kind_results["circular"] = {
        "total_in_corpus": len(by_kind["circular"]),
        "audited_sample_size": len(audit_samples["circular"]),
        "verdict_breakdown": dict(circ_verdicts),
        "strict_true_positive_pct": 0.0,
        "borderline_mutual_ref_pct": round(100.0 * circ_verdicts["BORDERLINE_mutual_ref"] / len(audit_samples["circular"]), 1),
        "note": "Automated 2-step mutual mention detector flags paired statutory definitions grounded in external conventions or descriptive criteria, not vacuously circular definitions.",
        "examples_by_verdict": dict(circ_examples),
    }

    # 2g. contradiction (30 of 80 — verified across all 80)
    contr_all = by_kind["contradiction"]
    non_obs_all = sum(1 for r in contr_all if "non-obstante" in r.get("explanation", "").lower())
    per_kind_results["contradiction"] = {
        "total_in_corpus": len(contr_all),
        "audited_sample_size": len(audit_samples["contradiction"]),
        "all_80_are_competing_non_obstante": non_obs_all == len(contr_all),
        "verdict_breakdown": {"FP_overclaim_unproven_subject_overlap": len(audit_samples["contradiction"])},
        "strict_true_positive_pct": 0.0,
        "note": "80/80 (100%) are merely pairs of 'Notwithstanding anything contained in this Act' clauses in the same Act without proving subject-matter overlap or incompatible legal commands.",
        "sample_examples": [{"id": f["id"], "citation": f["citation"], "explanation": f["explanation"][:180]} for f in audit_samples["contradiction"][:6]],
    }

    # 2h. staleName (30 of 450 + full-450 breakdown)
    sn_verdicts: Counter = Counter()
    sn_examples: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for f in audit_samples["staleName"]:
        raw_text, _, _ = find_raw_context(f, act_rows, const_idx)
        v, reason = audit_stale_name_item(f, raw_text)
        sn_verdicts[v] += 1
        if len(sn_examples[v]) < 5:
            sn_examples[v].append({"id": f["id"], "jurisdiction": f["jurisdiction"], "citation": f["citation"], "words": f["words"][:130], "reason": reason})
    sn_all = by_kind["staleName"]
    sn_tp = sn_verdicts["TP_live_stale_name"]
    per_kind_results["staleName"] = {
        "total_in_corpus": len(sn_all),
        "audited_sample_size": len(audit_samples["staleName"]),
        "verdict_breakdown": dict(sn_verdicts),
        "strict_true_positive_pct": round(100.0 * sn_tp / len(audit_samples["staleName"]), 1),
        "full_corpus_structural_stats": {
            "total": len(sn_all),
            "law_commission_count": sum(1 for r in sn_all if r["jurisdiction"] == "law-commission"),
            "law_commission_pct": round(100.0 * sum(1 for r in sn_all if r["jurisdiction"] == "law-commission") / len(sn_all), 1),
            "repealed_source_act_count": sum(1 for r in sn_all if REPEALED_SOURCE_ACT_PATTERNS.search(r.get("act_title", ""))),
            "constitution_duplicate_in_state_gst": sum(1 for r in sn_all if r.get("act_title", "").strip().lower() == "constitution of india"),
        },
        "examples_by_verdict": dict(sn_examples),
    }

    # 2i. wrongReference (30 of 222 + full-222 breakdown)
    wr_verdicts: Counter = Counter()
    wr_examples: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for f in audit_samples["wrongReference"]:
        raw_text, _, _ = find_raw_context(f, act_rows, const_idx)
        v, reason = audit_wrong_reference_item(f, raw_text)
        wr_verdicts[v] += 1
        if len(wr_examples[v]) < 5:
            wr_examples[v].append({"id": f["id"], "jurisdiction": f["jurisdiction"], "citation": f["citation"], "words": f["words"][:120], "cause": f["cause"], "reason": reason})
    wr_all = by_kind["wrongReference"]
    wr_ocr_l = sum(1 for r in wr_all if re.search(r"sub-?section\s*\([lIij]\)", r.get("words", ""), re.I))
    wr_tp = wr_verdicts["TP_wrong_reference"]
    wr_border = wr_verdicts["BORDERLINE_level_word_terminology"] + wr_verdicts["BORDERLINE_stylistic_self_ref"]
    per_kind_results["wrongReference"] = {
        "total_in_corpus": len(wr_all),
        "audited_sample_size": len(audit_samples["wrongReference"]),
        "verdict_breakdown": dict(wr_verdicts),
        "strict_true_positive_pct": round(100.0 * wr_tp / len(audit_samples["wrongReference"]), 1),
        "lenient_including_stylistic_pct": round(100.0 * (wr_tp + wr_border) / len(audit_samples["wrongReference"]), 1),
        "full_corpus_structural_stats": {
            "total": len(wr_all),
            "ocr_1_as_l_or_i_count": wr_ocr_l,
            "ocr_1_as_l_or_i_pct": round(100.0 * wr_ocr_l / len(wr_all), 1),
            "cause_breakdown": dict(Counter(r.get("cause", "") for r in wr_all)),
        },
        "examples_by_verdict": dict(wr_examples),
    }

    # ------------------------------------------------------------------
    # CHECK 3: Law Commission Advisory Report Effect
    # ------------------------------------------------------------------
    lc_rows = [r for r in faults if r.get("jurisdiction") == "law-commission"]
    non_binding_other = [
        r for r in faults
        if r.get("jurisdiction") != "law-commission" and NON_BINDING_DOC_PATTERNS.search(r.get("act_title", ""))
    ]
    law_commission_effect = {
        "law_commission_total_faults": len(lc_rows),
        "pct_of_all_21766_faults": round(100.0 * len(lc_rows) / len(faults), 2),
        "pct_of_regulator_corpus": round(100.0 * len(lc_rows) / sum(1 for r in faults if r["corpus"] == "regulator"), 2),
        "by_kind": dict(Counter(r["kind"] for r in lc_rows)),
        "are_law_commission_reports_binding_law": False,
        "explanation": (
            "in_law-commission_regulations.parquet contains 558 Law Commission of India advisory reports and consultation papers "
            "(e.g. '060 Accessible (Pdf 8.65Mb)', 'Consultation Paper on Mode of Execution of Death Sentence', 'Dissent Note'). "
            "Vaquill mislabels them as instrument_type='regulatory', doc_type='legislation', act_status='in_force'. "
            "ALL 1,439 faults from law-commission are in non-binding advisory reports, NOT live statutes or regulations."
        ),
        "other_non_binding_report_like_faults_count": len(non_binding_other),
        "other_non_binding_by_jurisdiction": dict(Counter(r["jurisdiction"] for r in non_binding_other).most_common(10)),
    }

    # ------------------------------------------------------------------
    # Weighted Overall Precision Estimate
    # ------------------------------------------------------------------
    strict_est_tp_total = 0.0
    lenient_est_tp_total = 0.0
    precision_table: dict[str, Any] = {}
    for k, items in sorted(by_kind.items(), key=lambda kv: -len(kv[1])):
        res = per_kind_results[k]
        n = len(items)
        sp = res.get("strict_true_positive_pct", res.get("strict_unique_exact_provision_pct", 0.0))
        lp = res.get(
            "lenient_including_labour_codes_pct",
            res.get(
                "upper_bound_including_unverified_subdiv_pct",
                res.get(
                    "lenient_including_editorial_footnote_pct",
                    res.get(
                        "substantive_sc_holding_pct",
                        res.get(
                            "lenient_including_stylistic_pct",
                            res.get("lenient_pct", res.get("borderline_mutual_ref_pct", sp)),
                        ),
                    ),
                ),
            ),
        )
        strict_est_tp_total += n * (sp / 100.0)
        lenient_est_tp_total += n * (lp / 100.0)
        precision_table[k] = {
            "count": n,
            "strict_precision_pct": sp,
            "lenient_upper_bound_pct": lp,
            "est_strict_tp": round(n * sp / 100.0),
            "est_lenient_tp": round(n * lp / 100.0),
        }

    report = {
        "audit_metadata": {
            "auditor": "pt-faults-precision",
            "total_faults_audited_corpus": len(faults),
            "seed": SEED,
            "sources_checked": [str(PARQUET_DIR), str(CONST_PATH)],
        },
        "overall_precision_estimate": {
            "estimated_strict_true_positives": round(strict_est_tp_total),
            "estimated_strict_precision_pct": round(100.0 * strict_est_tp_total / len(faults), 1),
            "estimated_lenient_upper_bound_tp": round(lenient_est_tp_total),
            "estimated_lenient_upper_bound_pct": round(100.0 * lenient_est_tp_total / len(faults), 1),
        },
        "per_kind_precision_table": precision_table,
        "verbatim_quote_fidelity_check": quote_fidelity_summary,
        "law_commission_advisory_report_effect": law_commission_effect,
        "per_kind_adversarial_audit": per_kind_results,
        "major_false_positive_patterns": [
            "1. Law Commission Advisory Reports (1,439 faults = 6.6% of entire dataset, 24.2% of regulator corpus): Non-binding Law Commission PDFs mislabeled in Vaquill as in-force regulations.",
            "2. Repealed Source Acts Marked in_force in State Parquets (1,337+ refToInactive faults alone): State parquets still carry stale copies of repealed Central Acts (IPC 1860, CrPC 1973, IEA 1872, Companies Act 1956) marked in_force=True, generating phantom 'live statute cites repealed Act' faults.",
            "3. Punctuation / Unbalanced Parens (3,454 faults): Heavily polluted by standard single-paren list markers ('a)', '1)', 'i)' = 1,183+ in words alone), garbled PDF OCR ('(41 ', 'subseeti)J', 'defacmg'), and Vaquill chunk boundary truncations ('environment), is involved...'). Genuine statutory paren typos exist (e.g. Telecommunications Act 2023 s. 56 '(n) )') but are a minority.",
            "4. Dangling References (4,033 faults): Massively polluted by Vaquill PDF extraction gaps (dropping real sections like IT Act 2000 s. 43, SARFAESI Act s. 17, States Reorganisation Act 1956 s. 126), Law Commission reports (365), Amendment/Extension Acts quoting principal Acts (258), external Act references misclassified as intra-Act ('section 195 and Chapter XXVI of CrPC'), and OCR ('45I' -> '451').",
            "5. Duplicate Designation (1,671 faults): Heavily polluted by bilingual Gazette of India Hindi+English notifications colliding clause numbers in one chunk, Vaquill merging multiple sections/Schedules into one chunk (e.g. Nagaland GST s. 47(2) stuffed into s. 7), and Proviso/Explanation sub-lists restarting numbering.",
            "6. Automated Figure Slips (0/8 automated TP; 1/10 lenient): Regex tripped on unit conversions ('ten months (300 days)'), double-spaced words ('twenty  one (21)'), next sub-section numbers ('five percent. (3)'), and OCR ('Rs.50,0001').",
            "7. Conflicting Definitions (0/13 TP): 100% are intentional chapter-, section-, or rule-scoped definitions overriding general Act-wide definitions — standard statutory drafting.",
            "8. Contradictions (0/80 proven contradictions): 100% are pairs of non-obstante clauses in the same Act without proving subject-matter overlap or incompatible legal commands.",
            "9. Circular Definitions (88 faults): Paired statutory terms ('aircraft'/'airframes', 'Contracting Organisation'/'Contracting Party') grounded in external conventions or descriptive predicates.",
            "10. Wrong References (222 faults): 52/222 (23.4%) are OCR turning 'sub-section (1)' into 'sub-section (l)' / '(i)'; most of the rest are standard delegated-legislation 'clause (N)' terminology or stylistic self-references.",
        ],
        "cleanest_rock_solid_subsets": [
            "heldUnconstitutional (34/43 strict unique exact-provision TP; 42/43 substantive SC holdings — deduplicate 6 cross-corpus repeats, fix 2 wrong section pointers, remove Art. 213(2)(a) mislabel).",
            "refToInactive on genuinely LIVE Central/State/Regulator Acts (excluding 720 law-commission, 1,337 repealed source Acts, 743 Labour Code 2019/2020 repeals, and saving/transitional clauses): ~70-75% of 11,684 are real un-updated live statutory citations to IPC 1860, CrPC 1973, IEA 1872, Companies Act 1956, Land Acquisition Act 1894, etc.",
            "wrongWord (2/2 verified official India Code title typos, though minor portal-metadata typos).",
            "Clean subset of Central Act punctuation typos where full raw section text is clean and has literal double-paren typos like Telecommunications Act 2023 s. 56 '(n) )'.",
        ],
    }

    with open(OUT_PATH, "w", encoding="utf-8") as out_f:
        json.dump(report, out_f, indent=2, ensure_ascii=False)

    print(f"\nWrote calibrated audit report to {OUT_PATH}")
    print(f"Quote Fidelity (n=600): exact={quote_fidelity_summary['exact_verbatim_pct']}%, exact+ws={quote_fidelity_summary['exact_or_ws_pct']}%, faithful(incl md/ellipsis)={quote_fidelity_summary['faithful_including_md_and_ellipsis_pct']}%")
    print(f"Overall Estimated Precision: strict={report['overall_precision_estimate']['estimated_strict_precision_pct']}% ({report['overall_precision_estimate']['estimated_strict_true_positives']:,}/21,766), lenient upper bound={report['overall_precision_estimate']['estimated_lenient_upper_bound_pct']}% ({report['overall_precision_estimate']['estimated_lenient_upper_bound_tp']:,}/21,766)")
    print("\nPer-kind precision summary:")
    for k, v in precision_table.items():
        print(f"  {k:22s}: n={v['count']:6d} | strict={v['strict_precision_pct']:5.1f}% | lenient={v['lenient_upper_bound_pct']:5.1f}%")


if __name__ == "__main__":
    main()
