#!/usr/bin/env python3
"""Exhaustive, high-precision mechanical & logical fault detection across ALL 49 Indian law corpora.

Checks all 5 canonical families matching `IndianLaw/Kernel/Fault.lean`:
  - reference : danglingRef, refToInactive, wrongReference
  - numbering : duplicateDesignation, designationGap
  - wording   : punctuation (exact `parensUnbalanced`), figureSlip
  - logic     : conflictingDefinition, circular (merged from defs_indian_law.py),
                contradiction, impossibleRule
  - outdated  : expired, staleName, heldUnconstitutional (cross-joined with data/sc_holdings.jsonl)

Outputs:
  <out-dir>/faults_raw.jsonl : deduplicated, high-precision candidate faults with kernel-checkable evidence
  <out-dir>/summary.json     : exact counts by corpus, jurisdiction, family, kind, and evidence_kind

Usage:
  python3 tools/check_indian_law.py [--corpus-dir build/corpus] [--out-dir build/checks]
                                    [--sc-holdings data/sc_holdings.jsonl]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import time
from collections import Counter, defaultdict
from pathlib import Path

# ---------------------------------------------------------------------------
# Exact Python Mirrors of `IndianLaw/Kernel/Fault.lean` & `Words.lean`
# ---------------------------------------------------------------------------

def parens_unbalanced(s: str) -> tuple[bool, int, int]:
    """Exact mirror of `IndianLaw.parensUnbalanced` (outside “...” and "...")."""
    q: str | None = None
    d = 0
    low = 0
    for c in s:
        if q is not None:
            if c == q:
                q = None
        else:
            if c == "“":
                q = "”"
            elif c == '"':
                q = '"'
            elif c == "(":
                d += 1
            elif c == ")":
                if d == 0:
                    return True, -1, -1
                d -= 1
                if d < low:
                    low = d
    return (d != 0), d, low


def swap_case(d: str) -> str:
    return "".join(c.upper() if "a" <= c <= "z" else c.lower() if "A" <= c <= "Z" else c for c in d)


def prints_desig(d: str, line: str) -> bool:
    """Exact mirror of `IndianLaw.printsDesig`."""
    return f"({d})" in line or line.startswith(f"{d})") or line.startswith(f"({d} ")


def prints_loose(d: str, line: str) -> bool:
    """Exact mirror of `IndianLaw.printsLoose`."""
    return (
        prints_desig(d, line)
        or f" {d})" in line
        or f"({d} " in line
        or f"({swap_case(d)})" in line
    )


def says_inactive(line: str) -> bool:
    """Exact mirror of `IndianLaw.saysInactive`."""
    return any(w in line for w in ("Omitted", "Repealed", "Substituted", "Deleted", "Reserved", "Removed"))


# ---------------------------------------------------------------------------
# Compiled Filters & Domain Patterns
# ---------------------------------------------------------------------------

RE_OCR_NOISE = re.compile(r"[~|■\uFFFD\x0c]|<br>|==>")
RE_OCR_GARBAGE = re.compile(r"[<>«»·]|::|''|[a-z]\d[a-z]|[A-Za-z]\)[a-z]|[?!][A-Za-z]")
RE_EMBEDDED_NEXT_SEC = re.compile(r"(?:^|\n)\s*(?:\d{1,2}\s*\[)?(\d{1,4}[A-Z]{0,2})\.\s+[A-Z]")
RE_OMIT_BETWEEN = re.compile(
    r"\b(?:omitted|repealed|deleted|substituted|reserved|removed)\b|\*\s*\*\s*\*",
    re.I,
)
RE_BETWEEN_EXPLAN = re.compile(
    r"\b(?:Explanation|Provided\s+(?:further\s+|also\s+)?that|Illustration|CHAPTER\s+[IVX0-9]|PART\s+[IVX0-9]|SCHEDULE)\b",
    re.I,
)
RE_RANGE_END_NUM = re.compile(r"(?:to|through|and|or|-|–|—)\s*(?:sub-?section|clause)?\s*\(([0-9A-Za-z]{1,4})\)", re.I)

# Tail guards eliminating false intra-Act danglingRef & levelSlip matches
RE_INTRA_CROSS_TAIL = re.compile(
    r"^(?:-[A-Za-z0-9]|"
    r"[ \t]*of[ \t]+(?:the[ \t]+(?:said|aforesaid|principal|repealed|earlier|corresponding|parent)[ \t]+(?:Act|Code|Ordinance|Regulation)|"
    r"that[ \t]+(?:Act|Code)|the[ \t]+Code\b|the[ \t]+Constitution\b)|"
    r"[ \t]*thereof\b|"
    r"[ \t]*(?:,|and|or|to)[ \t]+(?:section[ \t]+)?\d{1,4}[A-Za-z\-]*(?:[ \t]*(?:,|and|or)[ \t]+(?:section[ \t]+)?\d{1,4}[A-Za-z\-]*){0,4}[ \t]+of[ \t]+(?:the|that)\b)",
    re.I,
)
RE_LEVELSLIP_EXTERNAL_TAIL = re.compile(
    r"^[ \t]*of[ \t]+(?:article|articles|rule|rules|regulation|regulations|order|schedule|statute|statutes|"
    r"ordinance|ordinances|part|chapter|the[ \t]+Constitution|the[ \t]+Statutes|the[ \t]+said|that)\b",
    re.I,
)

# Direct self-reference pattern (without subdivision/explanation/proviso qualifier)
RE_SELF_REF = re.compile(
    r"(?<!sub-section of )(?<!proviso to )(?<!explanation to )"
    r"\b(subject\s+to|save\s+as\s+provided\s+in|punishable\s+under|contravenes?\s+the\s+provisions\s+of|"
    r"referred\s+to\s+in)\s+section\s+(\d{1,4}[A-Z]{0,3})\b"
    r"(?!\s*\(|\s+of\s+(?:the\s+)?[A-Z]|\s*(?:to|and|or|-|–)\s*\d)",
    re.I,
)

# Words-vs-numerals figureSlip patterns (strictly SAME LINE via [ \t]* so "\n\n(2)" never matches!)
NUM_WORDS = {
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
    "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14,
    "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19,
    "twenty": 20, "thirty": 30, "forty": 40, "fourty": 40, "fifty": 50, "sixty": 60,
    "seventy": 70, "eighty": 80, "ninety": 90,
}
MULT_WORDS = {
    "hundred": 100,
    "thousand": 1000,
    "lakh": 100000,
    "lakhs": 100000,
    "lac": 100000,
    "lacs": 100000,
    "crore": 10000000,
    "crores": 10000000,
    "million": 1000000,
}
ALL_NUM_TOK = "|".join(sorted(list(NUM_WORDS.keys()) + list(MULT_WORDS.keys()), key=len, reverse=True))
RE_WORDS_PAREN_NUM = re.compile(
    rf"\b(?P<words>(?:{ALL_NUM_TOK})(?:[ \t\-]+(?:and[ \t]+)?(?:{ALL_NUM_TOK})){{0,6}})[ \t]+"
    r"(?P<unit>rupees|days|months|years|weeks|hours|per[ \t]*cent\.?|percent|metres|meters|kilometres|kilometers|tonnes|hectares|acres)[ \t]*"
    r"\([ \t]*(?:Rs\.?|₹|INR)?[ \t]*(?P<num>\d[\d,]*)(?:[ \t]*(?:%|per[ \t]*cent\.?|rupees|days|months|years|weeks|hours))?[ \t]*\)",
    re.I,
)
RE_WORDS_PAREN_NUM_BEFORE_UNIT = re.compile(
    rf"\b(?P<words>(?:{ALL_NUM_TOK})(?:[ \t\-]+(?:and[ \t]+)?(?:{ALL_NUM_TOK})){{0,5}})[ \t]*"
    r"\([ \t]*(?P<num>\d[\d,]*)[ \t]*\)[ \t]*"
    r"(?P<unit>rupees|days|months|years|weeks|hours|per[ \t]*cent\.?|percent|lakhs?|crores?|metres|meters|kilometres|tonnes)\b",
    re.I,
)
RE_RS_NUM_PAREN_WORDS = re.compile(
    r"\b(?:Rs\.?|₹|Rupees)[ \t]*(?P<num>\d[\d,]{1,12})[ \t]*"
    rf"\([ \t]*(?:Rupees[ \t]+)?(?P<words>(?:{ALL_NUM_TOK})(?:[ \t\-]+(?:and[ \t]+)?(?:{ALL_NUM_TOK})){{0,6}})(?:[ \t]+(?:rupees|only))*[ \t]*\)",
    re.I,
)

# Numeric contradiction / impossible interval patterns
RE_UPPER_BOUND = re.compile(
    r"\b(?:not\s+exceeding|does\s+not\s+exceed|up\s*to|less\s+than\s+or\s+equal\s+to)\s+"
    r"(?:rupees\s+|Rs\.?\s*|₹\s*)?(\d[\d,]*)\s*(rupees|lakh|lakhs|crore|crores|days|months|years|per\s*cent\.?|%)?",
    re.I,
)
RE_LOWER_BOUND = re.compile(
    r"\b(?:not\s+less\s+than|at\s+least|minimum\s+of)\s+"
    r"(?:rupees\s+|Rs\.?\s*|₹\s*)?(\d[\d,]*)\s*(rupees|lakh|lakhs|crore|crores|days|months|years|per\s*cent\.?|%)?",
    re.I,
)
RE_IMPOSSIBLE_RANGE = re.compile(
    r"\b(?:(?:more|greater)\s+than|exceeding|not\s+less\s+than)\s+"
    r"(?:rupees\s+|Rs\.?\s*|₹\s*)?(\d[\d,]*)\s*(rupees|days|months|years|per\s*cent\.?|%)\s+"
    r"(?:and|but)\s+(?:less\s+than|not\s+exceeding)\s+"
    r"(?:rupees\s+|Rs\.?\s*|₹\s*)?(\d[\d,]*)\s*(rupees|days|months|years|per\s*cent\.?|%)",
    re.I,
)

# Non-obstante Act-wide override (unconditional)
RE_ACT_WIDE_NON_OBSTANTE = re.compile(
    r"\bNotwithstanding\s+anything\s+contained\s+in\s+(?:any\s+other\s+provision\s+of\s+)?this\s+Act\b",
    re.I,
)
RE_QUALIFIED_NON_OBSTANTE = re.compile(
    r"\b(?:subject\s+to|save\s+as\s+(?:otherwise\s+)?provided\s+in|except\s+as\s+provided\s+in)\b",
    re.I,
)

# Mandatory vs Prohibitory clash inside same section
RE_SHALL_ACT = re.compile(
    r"\b(the\s+[A-Z][A-Za-z\s]{2,35}?|every\s+[a-z][a-z\s]{2,30}?|a\s+[a-z][a-z\s]{2,25}?)\s+shall\s+(not\s+)?"
    r"([a-z]{4,20}\s+[a-z][a-z\s]{3,40}?)(?:[.;,]|$)"
)

# Expired hard-coded past statutory deadlines (1950-2020) in live mandatory/future tense
RE_EXPIRED_DEADLINE = re.compile(
    r"\bshall\s*,?\s*(?:within\s+[^.;]{0,30}\s+or\s+)?"
    r"(?:on\s+or\s+before|not\s+later\s+than|before\s+the\s+expiry\s+of|prior\s+to)\s+"
    r"(?:the\s+)?(\d{1,2}(?:st|nd|rd|th)?\s+(?:day\s+of\s+)?(?:January|February|March|April|May|June|July|August|September|October|November|December)\s*,?\s*"
    r"(19[5-9]\d|200\d|201\d|2020))\b",
    re.I,
)
RE_EXPIRED_HISTORICAL_GUARD = re.compile(
    r"\b(?:born\s+before|appointed\s+before|acquired\s+before|commenced\s+before|established\s+(?:on\s+or\s+)?before|"
    r"existing\s+on|registered\s+before|executed\s+before|enrolled\s+before|w\.e\.f\.|with\s+effect\s+from|"
    r"assessment\s+year|financial\s+year\s+commencing|previous\s+year|repealed|omitted|retrospective)\b",
    re.I,
)

# Abolished / colonial stale institutional names still live in current statutes
STALE_NAMES: list[tuple[str, re.Pattern, str]] = [
    (
        "Planning Commission",
        re.compile(r"\bPlanning\s+Commission\b"),
        "Planning Commission was dissolved on 1 January 2015 and replaced by NITI Aayog.",
    ),
    (
        "Company Law Board",
        re.compile(r"\bCompany\s+Law\s+Board\b"),
        "Company Law Board was dissolved on 1 June 2016 and replaced by the National Company Law Tribunal (NCLT).",
    ),
    (
        "Monopolies and Restrictive Trade Practices Commission",
        re.compile(r"\bMonopolies\s+and\s+Restrictive\s+Trade\s+Practices\s+Commission\b"),
        "MRTP Commission was dissolved in 2009 upon repeal of the MRTP Act, 1969 and replaced by the Competition Commission of India (CCI).",
    ),
    (
        "Controller of Capital Issues",
        re.compile(r"\bController\s+of\s+Capital\s+Issues\b"),
        "Office of Controller of Capital Issues was abolished in 1992 upon repeal of the Capital Issues (Control) Act, 1947 (superseded by SEBI).",
    ),
    (
        "Forward Markets Commission",
        re.compile(r"\bForward\s+Markets\s+Commission\b"),
        "Forward Markets Commission was merged into SEBI on 28 September 2015 via Finance Act, 2015.",
    ),
    (
        "Board for Industrial and Financial Reconstruction",
        re.compile(r"\bBoard\s+for\s+Industrial\s+and\s+Financial\s+Reconstruction\b"),
        "BIFR was dissolved on 1 December 2016 upon repeal of SICA 1985 and enactment of the Insolvency and Bankruptcy Code, 2016.",
    ),
    (
        "Governor-General in Council",
        re.compile(r"\bGovernor-?General\s+in\s+Council\b"),
        "Colonial executive office abolished upon India's independence (1947) and adoption of the Constitution (1950).",
    ),
    (
        "His Majesty",
        re.compile(r"\b(?:His|Her)\s+Majesty(?:'s)?\b"),
        "British Crown sovereign reference obsolete since India became a Sovereign Republic on 26 January 1950.",
    ),
    (
        "British India",
        re.compile(r"\bBritish\s+India\b"),
        "Pre-1947 colonial territorial designation obsolete since the Indian Independence Act, 1947 and Constitution of India, 1950.",
    ),
    (
        "Part B State",
        re.compile(r"\bPart\s+[BC]\s+States?\b"),
        "Part B / Part C State constitutional categories were abolished by the Constitution (Seventh Amendment) Act, 1956.",
    ),
    (
        "Federal Court",
        re.compile(r"\bFederal\s+Court\b"),
        "Federal Court of India ceased to exist on 28 January 1950 upon establishment of the Supreme Court of India under Article 124.",
    ),
    (
        "Privy Council",
        re.compile(r"\bPrivy\s+Council\b"),
        "Appellate jurisdiction of the Privy Council over India was abolished by the Abolition of Privy Council Jurisdiction Act, 1949.",
    ),
]

RE_STALE_HISTORICAL_GUARD = re.compile(
    r"\b(?:before\s+the\s+(?:26th\s+(?:day\s+of\s+)?January|15th\s+(?:day\s+of\s+)?August|commencement\s+of\s+the\s+Constitution|"
    r"1st\s+(?:day\s+of\s+)?November,?\s*1956)|prior\s+to\s+the\s+commencement|immediately\s+before|formerly|erstwhile|"
    r"repealed\s+by|omitted\s+by|substituted\s+by|adapted\s+by|adaptation\s+of\s+laws|existing\s+law|saving|transferred\s+from|"
    r"pending\s+before\s+the\s+(?:Company\s+Law\s+Board|BIFR|MRTP|Federal\s+Court|Privy\s+Council)|"
    r"abolition\s+of\s+the|Repeal\s+Act)\b",
    re.I,
)

# Fast pre-filter patterns to skip non-matching sections at C speed
RE_FIGURE_PRE = re.compile(r"\([ \t]*(?:Rs\.?|₹|INR)?[ \t]*\d|(?:Rs\.?|₹|Rupees)[ \t]*\d[\d,]*[ \t]*\(", re.I)
RE_STALE_PRE = re.compile(
    r"Planning\s+Commission|Company\s+Law\s+Board|Restrictive\s+Trade\s+Practices\s+Commission|"
    r"Controller\s+of\s+Capital\s+Issues|Forward\s+Markets\s+Commission|"
    r"Industrial\s+and\s+Financial\s+Reconstruction|Governor-?General\s+in\s+Council|"
    r"(?:His|Her)\s+Majesty|British\s+India|Part\s+[BC]\s+State|Federal\s+Court|Privy\s+Council"
)
RE_EXPIRED_YEAR_HINT = re.compile(r"\b(?:19[5-9]\d|200\d|201\d|2020)\b")


# ---------------------------------------------------------------------------
# Utilities
# ---------------------------------------------------------------------------

def make_fid(kind: str, site: str, target: str, phrase: str) -> str:
    return hashlib.sha1(f"{kind}|{site}|{target}|{phrase}".encode("utf-8")).hexdigest()[:12]


def parse_indian_words_number(phrase: str) -> int | None:
    """Parse English / Indian number words like 'five lakh twenty thousand' -> 520000."""
    toks = [t for t in re.split(r"[\s\-]+", phrase.lower().strip()) if t and t != "and"]
    if not toks:
        return None
    total = 0
    current = 0
    for tok in toks:
        if tok in NUM_WORDS:
            current += NUM_WORDS[tok]
        elif tok in MULT_WORDS:
            mult = MULT_WORDS[tok]
            if mult == 100:
                current = (current if current else 1) * 100
            else:
                total += (current if current else 1) * mult
                current = 0
        else:
            return None
    val = total + current
    return val if val > 0 else None


def parse_digits(num_str: str) -> int | None:
    cleaned = num_str.replace(",", "").strip()
    return int(cleaned) if cleaned.isdigit() else None


def norm_unit(u: str | None) -> str:
    if not u:
        return "rupees"
    u = u.lower().strip().rstrip(".")
    if u in ("%", "per cent", "percent"):
        return "percent"
    if u in ("lakh", "lakhs"):
        return "lakh"
    if u in ("crore", "crores"):
        return "crore"
    return u


def jaccard_words(a: str, b: str) -> float:
    sa = set(re.findall(r"[a-z]{3,}", a.lower()))
    sb = set(re.findall(r"[a-z]{3,}", b.lower()))
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)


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


def extract_paragraph_lines(text_clean: str) -> list[str]:
    """Split section text into clean single-line paragraphs for Words.lean checks."""
    out = []
    for para in text_clean.split("\n\n"):
        p = re.sub(r"\s+", " ", para).strip()
        if p:
            out.append(p)
    return out


def split_sub_texts(text_clean: str, subs: list[list[str]]) -> list[tuple[str, str]]:
    """Map each subdivision occurrence in `subs` to its text slice (in order)."""
    if not subs:
        return []
    lines = [ln.strip() for ln in text_clean.splitlines() if ln.strip()]
    # Match each sub's last designation in order against lines
    out: list[tuple[str, str]] = []
    cur_idx = 0
    for i, (path, _) in enumerate(subs):
        d = path.rsplit("/", 1)[-1]
        found = -1
        for k in range(cur_idx, len(lines)):
            if prints_desig(d, lines[k]):
                found = k
                break
        if found >= 0:
            # Slice up to next sub's line
            next_d = subs[i + 1][0].rsplit("/", 1)[-1] if i + 1 < len(subs) else None
            end = len(lines)
            if next_d is not None:
                for k in range(found + 1, len(lines)):
                    if prints_desig(next_d, lines[k]):
                        end = k
                        break
            out.append((path, " ".join(lines[found:end])))
            cur_idx = found + 1
        else:
            out.append((path, ""))
    return out


# ---------------------------------------------------------------------------
# Main Checker
# ---------------------------------------------------------------------------

def main() -> None:
    ap = argparse.ArgumentParser(description="High-precision Indian law fault detector across all 49 corpora.")
    ap.add_argument("--corpus-dir", default="/home/antigravity/lean-indian-law/build/corpus")
    ap.add_argument("--out-dir", default="/home/antigravity/lean-indian-law/build/checks")
    ap.add_argument("--sc-holdings", default="/home/antigravity/lean-indian-law/data/sc_holdings.jsonl")
    args = ap.parse_args()

    t0 = time.time()
    corpus_dir = Path(args.corpus_dir)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    # Load Act section inventory (for zero-false-positive danglingRef)
    inventory: dict[str, dict] = json.loads((corpus_dir / "act_sec_inventory.json").read_text(encoding="utf-8"))
    # Index Central Act inventories by act_id for fast cross-act lookup
    central_inv: dict[str, dict] = {}
    central_first_sec: dict[str, str] = {}
    sebi_first_sec: dict[str, str] = {}
    for key, inv in inventory.items():
        secs = inv["secs"]
        if inv["corpus"] == "central":
            central_inv[inv["act_id"]] = inv
            if secs:
                central_first_sec[inv["act_id"]] = f"/in/central/{inv['act_id']}/s{secs[0]}"
        elif inv["corpus"] == "regulator" and inv["jurisdiction"] == "sebi":
            if secs:
                sebi_first_sec[inv["act_id"]] = f"/in/reg/sebi/{inv['act_id']}/s{secs[0]}"

    # Pre-index Central section statuses & subs (for cross-act refToInactive / missingWords)
    central_sec_meta: dict[str, tuple[str, set[str], list[str]]] = {}  # sid -> (status, sub_paths, para_lines)
    central_file = corpus_dir / "central_secs.jsonl"
    if central_file.exists():
        for ln in open(central_file, encoding="utf-8"):
            s = json.loads(ln)
            sub_set = {p for p, _ in s["subs"]}
            # Store para_lines only for in-force sections with subs (compact!)
            central_sec_meta[s["sid"]] = (s["status"], sub_set, [])

    # Load Supreme Court constitutional invalidation holdings if available
    sc_holdings_by_sid: dict[str, list[dict]] = defaultdict(list)
    sc_path = Path(args.sc_holdings)
    if sc_path.exists():
        for ln in open(sc_path, encoding="utf-8"):
            ln = ln.strip()
            if not ln:
                continue
            h = json.loads(ln)
            jur_h = h.get("jurisdiction") or ""
            if jur_h == "constitution":
                continue  # Constitution holdings handled by constitution-specialist in IndianLaw/Const/Faults.lean
            if h.get("still_printed_unamended") is False:
                continue  # Already repealed/omitted/amended by Parliament
            sid = h.get("canonical_id") or h.get("sid") or h.get("provision_id") or ""
            if sid:
                sc_holdings_by_sid[sid].append(h)
            # Also index by parquet_section_number fallback when section was bundled inside adjacent chunk
            pq_sn = h.get("parquet_section_number") or ""
            act_h = h.get("act_id") or ""
            sec_h = h.get("section_number") or ""
            if pq_sn and act_h and pq_sn != sec_h:
                if jur_h == "central":
                    alt_sid = f"/in/central/{act_h}/s{pq_sn}"
                elif jur_h == "state" and h.get("state_slug"):
                    alt_sid = f"/in/state/{h['state_slug']}/{act_h}/s{pq_sn}"
                else:
                    alt_sid = ""
                if alt_sid and alt_sid != sid:
                    sc_holdings_by_sid[alt_sid].append(h)
        print(f"[check_indian_law] Loaded {sum(len(v) for v in sc_holdings_by_sid.values())} statutory SC holding mappings from {sc_path}", flush=True)
    else:
        print(f"[check_indian_law] Note: {sc_path} not yet present; will skip heldUnconstitutional join unless re-run.", flush=True)

    faults_out = open(out_dir / "faults_raw.jsonl", "w", encoding="utf-8")
    seen_ids: set[str] = set()
    counts_by_kind = Counter()
    counts_by_family = Counter()
    counts_by_corpus_kind = Counter()
    counts_by_evidence = Counter()
    counts_by_jur = Counter()
    total_faults = 0

    def emit(f: dict):
        nonlocal total_faults
        fid = f["id"]
        if fid in seen_ids:
            return
        seen_ids.add(fid)
        faults_out.write(json.dumps(f, ensure_ascii=False) + "\n")
        total_faults += 1
        counts_by_kind[f["kind"]] += 1
        counts_by_family[f["family"]] += 1
        counts_by_corpus_kind[f"{f['corpus']}:{f['kind']}"] += 1
        counts_by_evidence[f["evidence_kind"]] += 1
        counts_by_jur[f"{f['corpus']}:{f['jurisdiction']}"] += 1

    # Merge definition faults from defs_indian_law.py if present
    def_faults_path = out_dir / "def_faults.jsonl"
    if def_faults_path.exists():
        for ln in open(def_faults_path, encoding="utf-8"):
            f = json.loads(ln)
            emit(f)
        print(f"[check_indian_law] Merged {total_faults} definition faults from {def_faults_path}", flush=True)

    # Track Act-wide unconditional non-obstante clauses for Central Acts
    central_non_obstante: dict[str, list[dict]] = defaultdict(list)

    # Stream through all 49 parsed corpus JSONL files
    corpus_files = iter_corpus_files(corpus_dir)
    for fidx, (corpus, jur, fpath) in enumerate(corpus_files, 1):
        # Load one jurisdiction file's sections grouped by act_id so intra-act checks have full Act visibility
        by_act: dict[str, list[dict]] = defaultdict(list)
        for ln in open(fpath, encoding="utf-8"):
            s = json.loads(ln)
            by_act[s["act_id"]].append(s)

        for act_id, act_secs in by_act.items():
            inv_key = f"{corpus}:{jur}:{act_id}"
            inv = inventory.get(inv_key, {})
            act_complete = bool(inv.get("complete", False))
            act_all_secs = set(inv.get("secs", [])) | set(inv.get("embedded_secs", []))
            sec_by_num = {s["sec_num"]: s for s in act_secs}

            # Concatenate normalized full act text ONLY lazily if needed for danglingRef verification
            act_full_text_cache: str | None = None

            def act_has_header_anywhere(sec_str: str) -> bool:
                nonlocal act_full_text_cache
                if sec_str in act_all_secs:
                    return True
                if act_full_text_cache is None:
                    act_full_text_cache = "\n".join(x["text_clean"] for x in act_secs)
                return bool(
                    re.search(
                        rf"(?:^|[\s\[>\]]){re.escape(sec_str)}\.\s",
                        act_full_text_cache,
                    )
                )

            for s in act_secs:
                sid = s["sid"]
                sec_num = s["sec_num"]
                title = s["title"]
                text = s["text_clean"]
                subs = s["subs"]
                meta = s.get("meta") or {}
                had_collision = bool(meta.get("had_collision"))
                is_fn_only = bool(meta.get("is_footnote_only"))
                is_table = bool(meta.get("is_table_heavy"))
                is_saving = bool(meta.get("is_saving_sec"))

                # 0. Supreme Court heldUnconstitutional cross-join
                if sid in sc_holdings_by_sid and s["status"] == "in-force":
                    for h in sc_holdings_by_sid[sid]:
                        case_name = h.get("case_name") or h.get("case") or ""
                        holding = h.get("holding") or h.get("summary") or ""
                        sub_p = h.get("subdivision_path") or h.get("sub_path") or ""
                        if case_name and holding:
                            valid_p = sub_p if (not sub_p or any(p == sub_p for p, _ in subs)) else ""
                            fid = make_fid("heldUnconstitutional", sid, valid_p, case_name + ":" + (h.get("id") or ""))
                            emit({
                                "id": fid,
                                "family": "outdated",
                                "kind": "heldUnconstitutional",
                                "corpus": corpus,
                                "jurisdiction": jur,
                                "act_id": act_id,
                                "title": title,
                                "site_sid": sid,
                                "site_path": valid_p,
                                "target_sid": sid,
                                "target_path": valid_p,
                                "evidence_kind": "held",
                                "words": re.sub(r"\s+", " ", text[:300]).strip(),
                                "note": f"Struck down / read down in {case_name} ({h.get('citation', '')}): {holding}",
                                "detail": {
                                    "holding_id": h.get("id", ""),
                                    "case": case_name,
                                    "holding": holding,
                                    "citation": h.get("citation", ""),
                                    "year": h.get("year"),
                                    "effect": h.get("effect", ""),
                                },
                            })

                # All other checks run ONLY on live in-force, non-footnote sections
                if s["status"] != "in-force" or is_fn_only or not text:
                    continue

                sub_paths = [p for p, _ in subs]
                sub_path_set = set(sub_paths)
                para_lines = extract_paragraph_lines(text)
                has_ocr_noise = bool(RE_OCR_NOISE.search(text))
                text_low = text.lower()

                # Pre-collect specific cross_act target_act_ids in this section so cross_act_general doesn't duplicate them
                refs_list = s.get("refs") or []
                specific_cross_aids = {
                    r.get("target_act_id")
                    for r in refs_list
                    if r.get("kind") == "cross_act" and not r.get("historical")
                }
                emitted_repealed_pairs: set[tuple[str, str]] = set()

                # ---------------------------------------------------------------
                # 1. REFERENCE FAMILY: danglingRef, refToInactive, wrongReference
                # ---------------------------------------------------------------
                for r in refs_list:
                    if r.get("historical"):
                        continue
                    rkind = r.get("kind")
                    phrase = r.get("phrase") or ""

                    # 1A. Cross-Act citations
                    if rkind in ("cross_act", "cross_act_general"):
                        t_aid = r.get("target_act_id") or ""
                        t_st = r.get("target_act_status") or "in-force"
                        t_sec = r.get("target_sec") or ""
                        t_title = r.get("target_act_title") or t_aid
                        ext_rep = bool(r.get("external_repealed", False))

                        if is_saving:
                            continue

                        # Citing a REPEALED / SPENT Central Act or SUPERSEDED SEBI regulation
                        if t_st != "in-force":
                            if rkind == "cross_act_general" and t_aid in specific_cross_aids:
                                continue  # avoid duplicate general fault when specific section citation exists
                            pair_key = (t_aid, t_sec)
                            if pair_key in emitted_repealed_pairs:
                                continue
                            emitted_repealed_pairs.add(pair_key)

                            if ext_rep:
                                target_sid = r.get("target_sid") or f"/in/central/{t_aid}"
                                ev_kind = "reading"
                                note = (
                                    f'Live in-force provision cites repealed Central Act "{t_title}" '
                                    f'({r.get("repealed_by") or "repealed"}).'
                                )
                            else:
                                if t_aid in central_inv:
                                    c_secs = set(central_inv[t_aid]["secs"])
                                    if t_sec and t_sec in c_secs:
                                        target_sid = f"/in/central/{t_aid}/s{t_sec}"
                                    else:
                                        target_sid = central_first_sec.get(t_aid, f"/in/central/{t_aid}")
                                    ev_kind = "repealedActRef" if "/s" in target_sid else "reading"
                                elif t_aid in sebi_first_sec:
                                    target_sid = sebi_first_sec[t_aid]
                                    ev_kind = "repealedActRef"
                                else:
                                    target_sid = r.get("target_sid") or ""
                                    ev_kind = "reading"
                                note = f'Live in-force provision cites {t_st} instrument "{t_title}".'

                            fid = make_fid("refToInactive", sid, target_sid, f"{t_aid}:{t_sec}")
                            emit({
                                "id": fid,
                                "family": "reference",
                                "kind": "refToInactive",
                                "corpus": corpus,
                                "jurisdiction": jur,
                                "act_id": act_id,
                                "title": title,
                                "site_sid": sid,
                                "site_path": "",
                                "target_sid": target_sid,
                                "target_path": "",
                                "evidence_kind": ev_kind,
                                "words": phrase[:240],
                                "note": note,
                                "detail": {
                                    "target_act_id": t_aid,
                                    "target_act_title": t_title,
                                    "target_status": t_st,
                                    "external_repealed": ext_rep,
                                    "repealed_by": r.get("repealed_by", ""),
                                },
                            })
                            continue

                        # Cross-Act citation to a specific section of an in-force Central Act
                        if rkind == "cross_act" and t_sec and t_aid in central_inv:
                            t_inv = central_inv[t_aid]
                            t_sid = f"/in/central/{t_aid}/s{t_sec}"
                            if t_sid in central_sec_meta:
                                cst, csubs, _ = central_sec_meta[t_sid]
                                if cst != "in-force":
                                    fid = make_fid("refToInactive", sid, t_sid, phrase[:80])
                                    emit({
                                        "id": fid,
                                        "family": "reference",
                                        "kind": "refToInactive",
                                        "corpus": corpus,
                                        "jurisdiction": jur,
                                        "act_id": act_id,
                                        "title": title,
                                        "site_sid": sid,
                                        "site_path": "",
                                        "target_sid": t_sid,
                                        "target_path": "",
                                        "evidence_kind": "inactive",
                                        "words": phrase[:240],
                                        "note": f'Cites {t_title} s.{t_sec}, which is {cst}.',
                                        "detail": {"target_status": cst, "target_act_title": t_title},
                                    })
                            elif (
                                t_inv.get("complete")
                                and t_sec not in set(t_inv["secs"])
                                and t_sec not in set(t_inv["embedded_secs"])
                                and not has_ocr_noise
                                and not RE_OCR_GARBAGE.search(text)
                                and re.fullmatch(r"\d{1,4}[A-Z]{0,2}", t_sec)
                            ):
                                # Also guard against hyphenated target like "section 45-I" cut before "-I"
                                p_idx = text.find(phrase)
                                tail = text[p_idx + len(phrase) : p_idx + len(phrase) + 12] if p_idx >= 0 else ""
                                if not tail.startswith("-"):
                                    fid = make_fid("danglingRef", sid, t_sid, phrase[:80])
                                    emit({
                                        "id": fid,
                                        "family": "reference",
                                        "kind": "danglingRef",
                                        "corpus": corpus,
                                        "jurisdiction": jur,
                                        "act_id": act_id,
                                        "title": title,
                                        "site_sid": sid,
                                        "site_path": "",
                                        "target_sid": t_sid,
                                        "target_path": "",
                                        "evidence_kind": "notAmong",
                                        "words": phrase[:240],
                                        "note": f'Cites non-existent section {t_sec} of {t_title} (complete Act with {len(t_inv["secs"])} sections, max {t_inv["max_int"]}).',
                                        "detail": {
                                            "target_act_id": t_aid,
                                            "target_sec": t_sec,
                                            "target_act_title": t_title,
                                            "target_max_int": t_inv["max_int"],
                                        },
                                    })

                    # 1B. Intra-Act section references
                    elif rkind == "intra_act":
                        t_sec = r.get("target_sec") or ""
                        t_path = r.get("target_path") or ""
                        t_sid = r.get("target_sid") or ""
                        if not t_sec or t_sec == "0":
                            continue
                        if t_sec in sec_by_num:
                            t_obj = sec_by_num[t_sec]
                            if t_obj["status"] != "in-force" and not is_saving:
                                fid = make_fid("refToInactive", sid, t_sid, phrase[:80])
                                emit({
                                    "id": fid,
                                    "family": "reference",
                                    "kind": "refToInactive",
                                    "corpus": corpus,
                                    "jurisdiction": jur,
                                    "act_id": act_id,
                                    "title": title,
                                    "site_sid": sid,
                                    "site_path": "",
                                    "target_sid": t_sid,
                                    "target_path": "",
                                    "evidence_kind": "inactive",
                                    "words": phrase[:240],
                                    "note": f"Cites section {t_sec} of the same Act, which is {t_obj['status']}.",
                                    "detail": {"target_status": t_obj["status"]},
                                })
                            elif t_path and t_obj["status"] == "in-force":
                                t_meta = t_obj.get("meta") or {}
                                t_subs = t_obj.get("subs") or []
                                t_sub_map = {p: st for p, st in t_subs}
                                if t_path in t_sub_map and t_sub_map[t_path] != "in-force" and not is_saving:
                                    fid = make_fid("refToInactive", sid, f"{t_sid}/{t_path}", phrase[:80])
                                    emit({
                                        "id": fid,
                                        "family": "reference",
                                        "kind": "refToInactive",
                                        "corpus": corpus,
                                        "jurisdiction": jur,
                                        "act_id": act_id,
                                        "title": title,
                                        "site_sid": sid,
                                        "site_path": "",
                                        "target_sid": t_sid,
                                        "target_path": t_path,
                                        "evidence_kind": "inactive",
                                        "words": phrase[:240],
                                        "note": f"Cites {phrase} of s.{t_sec}, which is {t_sub_map[t_path]}.",
                                        "detail": {"target_status": t_sub_map[t_path]},
                                    })
                                elif (
                                    t_path not in t_sub_map
                                    and len(t_subs) >= 2
                                    and not t_meta.get("had_collision")
                                    and not t_meta.get("is_table_heavy")
                                    and not RE_OCR_NOISE.search(t_obj["text_clean"])
                                    and not RE_OCR_GARBAGE.search(t_obj["text_clean"])
                                    and "/" not in t_path
                                    and re.fullmatch(r"\d{1,2}|[a-z]", t_path)
                                ):
                                    # Verify phrase is not citing another Act ("of the said Act", "and s.228 of IPC")
                                    p_idx = text.find(phrase)
                                    tail = text[p_idx + len(phrase) : p_idx + len(phrase) + 100] if p_idx >= 0 else ""
                                    if RE_INTRA_CROSS_TAIL.match(tail):
                                        continue
                                    if not any(p.endswith("/" + t_path) for p in t_sub_map):
                                        t_lines = extract_paragraph_lines(t_obj["text_clean"])
                                        if t_lines and not any(prints_desig(t_path, ln) for ln in t_lines):
                                            fid = make_fid("danglingRef", sid, f"{t_sid}/{t_path}", phrase[:80])
                                            emit({
                                                "id": fid,
                                                "family": "reference",
                                                "kind": "danglingRef",
                                                "corpus": corpus,
                                                "jurisdiction": jur,
                                                "act_id": act_id,
                                                "title": title,
                                                "site_sid": sid,
                                                "site_path": "",
                                                "target_sid": t_sid,
                                                "target_path": t_path,
                                                "evidence_kind": "missingWords",
                                                "words": phrase[:240],
                                                "note": f'Cites "{phrase}", but ({t_path}) does not exist and is printed nowhere in s.{t_sec}.',
                                                "detail": {
                                                    "missing_desig": t_path,
                                                    "target_subs": [p for p, _ in t_subs][:40],
                                                    "target_lines": t_lines[:60],
                                                },
                                            })
                        elif act_complete and not has_ocr_noise and not is_table and not had_collision:
                            if re.fullmatch(r"\d{1,4}[A-Z]{0,2}", t_sec):
                                # Guard against multi-section cross-Act citations & "of the said Act" & hyphenated sections!
                                p_idx = text.find(phrase)
                                tail = text[p_idx + len(phrase) : p_idx + len(phrase) + 110] if p_idx >= 0 else ""
                                if RE_INTRA_CROSS_TAIL.match(tail):
                                    continue
                                if "schedule" in s["chapter"].lower() or "order" in s["chapter"].lower():
                                    continue
                                if not act_has_header_anywhere(t_sec):
                                    fid = make_fid("danglingRef", sid, t_sid, phrase[:80])
                                    emit({
                                        "id": fid,
                                        "family": "reference",
                                        "kind": "danglingRef",
                                        "corpus": corpus,
                                        "jurisdiction": jur,
                                        "act_id": act_id,
                                        "title": title,
                                        "site_sid": sid,
                                        "site_path": "",
                                        "target_sid": t_sid,
                                        "target_path": "",
                                        "evidence_kind": "notAmong",
                                        "words": phrase[:240],
                                        "note": f'Intra-Act citation "{phrase}" points to non-existent s.{t_sec} (complete Act with {len(inv["secs"])} sections, max {inv["max_int"]}).',
                                        "detail": {
                                            "target_act_id": act_id,
                                            "target_sec": t_sec,
                                            "act_max_int": inv["max_int"],
                                        },
                                    })

                    # 1C. Intra-Section subdivision references: levelSlip & missing sub-section
                    elif rkind == "intra_sec" and subs and not had_collision and not is_table and not has_ocr_noise:
                        lw = r.get("level_word") or ""
                        d = r.get("target_path") or ""
                        if not d or len(d) > 3:
                            continue

                        # Guard: skip "clause (2) of article 151" / "of rule X" / "of the Statutes"
                        p_idx = text.find(phrase)
                        tail = text[p_idx + len(phrase) : p_idx + len(phrase) + 55] if p_idx >= 0 else ""
                        if RE_LEVELSLIP_EXTERNAL_TAIL.match(tail):
                            continue

                        # Level-word slip 1: "sub-section (a)" where (a) is actually a nested clause "1/a" or "2/a"
                        if lw == "sub-section" and re.fullmatch(r"[a-z]", d):
                            if d not in sub_path_set:
                                nested = [p for p in sub_paths if p.endswith("/" + d)]
                                if nested:
                                    fid = make_fid("wrongReference", sid, f"{sid}/{nested[0]}", phrase)
                                    emit({
                                        "id": fid,
                                        "family": "reference",
                                        "kind": "wrongReference",
                                        "corpus": corpus,
                                        "jurisdiction": jur,
                                        "act_id": act_id,
                                        "title": title,
                                        "site_sid": sid,
                                        "site_path": "",
                                        "target_sid": sid,
                                        "target_path": nested[0],
                                        "evidence_kind": "levelSlip",
                                        "words": phrase[:200],
                                        "note": f'Level-word slip: says "{phrase}", but ({d}) is a nested clause at "{nested[0]}", not a top-level sub-section.',
                                        "detail": {"said": d, "fits": nested[0], "level_word": lw},
                                    })
                                    continue

                        # Level-word slip 2: "clause (2)" in a non-definitions, non-Statutes section using "sub-section"
                        if (
                            lw == "clause"
                            and re.fullmatch(r"\d{1,2}", d)
                            and s["section_type"] not in ("definitions", "definition_clause")
                            and sec_num != "2"
                            and "definition" not in s["sec_heading"].lower()
                            and "statute" not in s["sec_heading"].lower()
                            and "ordinance" not in s["sec_heading"].lower()
                            and "sub-section" in text_low
                            and "the statutes" not in text_low
                            and d in sub_path_set
                        ):
                            top_nums = [p for p in sub_paths if re.fullmatch(r"\d{1,2}", p)]
                            nested_num = [p for p in sub_paths if p.endswith("/" + d)]
                            if len(top_nums) >= 2 and not nested_num:
                                said_path = f"{top_nums[0]}/{d}"
                                if said_path not in sub_path_set:
                                    fid = make_fid("wrongReference", sid, f"{sid}/{d}", phrase)
                                    emit({
                                        "id": fid,
                                        "family": "reference",
                                        "kind": "wrongReference",
                                        "corpus": corpus,
                                        "jurisdiction": jur,
                                        "act_id": act_id,
                                        "title": title,
                                        "site_sid": sid,
                                        "site_path": "",
                                        "target_sid": sid,
                                        "target_path": d,
                                        "evidence_kind": "levelSlip",
                                        "words": phrase[:200],
                                        "note": f'Level-word slip: says "{phrase}", but ({d}) is a top-level sub-section in this section (which uses "sub-section" for numeric units).',
                                        "detail": {"said": said_path, "fits": d, "level_word": lw},
                                    })
                                    continue

                        # Intra-section dangling numeric sub-section reference: "sub-section (5)" when section only has (1)-(3)
                        if lw == "sub-section" and re.fullmatch(r"\d{1,2}", d) and d not in sub_path_set:
                            top_nums = sorted({int(p) for p in sub_paths if p.isdigit()})
                            if len(top_nums) >= 2 and int(d) > max(top_nums) and not RE_RANGE_END_NUM.search(text):
                                if not any(re.match(rf"^\s*(?:\d{{0,2}}\[)?\({re.escape(d)}\)\s", ln) for ln in text.splitlines()):
                                    fid = make_fid("danglingRef", sid, f"{sid}/{d}", phrase)
                                    emit({
                                        "id": fid,
                                        "family": "reference",
                                        "kind": "danglingRef",
                                        "corpus": corpus,
                                        "jurisdiction": jur,
                                        "act_id": act_id,
                                        "title": title,
                                        "site_sid": sid,
                                        "site_path": "",
                                        "target_sid": sid,
                                        "target_path": d,
                                        "evidence_kind": "missing",
                                        "words": phrase[:200],
                                        "note": f'Cites "{phrase}", but this section only has sub-sections (1)–({max(top_nums)}).',
                                        "detail": {"missing_path": d, "existing_top": [str(x) for x in top_nums]},
                                    })

                # Direct self-reference check (fast substring guard: skips 99.7% of sections!)
                if (
                    not is_table
                    and not had_collision
                    and not has_ocr_noise
                    and re.fullmatch(r"\d{1,4}[A-Z]{0,2}", sec_num)
                    and f"section {sec_num.lower()}" in text_low
                ):
                    # Guard against next section N+1 bundled into this chunk
                    next_sec_bundled = False
                    if sec_num.isdigit():
                        nxt_n = str(int(sec_num) + 1)
                        if re.search(rf"(?:^|\s){nxt_n}[.,]\s+[A-Z]", text):
                            next_sec_bundled = True
                    if not next_sec_bundled:
                        for sm in RE_SELF_REF.finditer(text):
                            if sm.group(2) == sec_num:
                                win = text[max(0, sm.start() - 80) : min(len(text), sm.end() + 80)]
                                if not re.search(r"\b(?:Schedule|amendment|substituted|inserted|repealed|of\s+the\s+[A-Z])\b", win, re.I):
                                    fid = make_fid("wrongReference", sid, sid, sm.group(0))
                                    emit({
                                        "id": fid,
                                        "family": "reference",
                                        "kind": "wrongReference",
                                        "corpus": corpus,
                                        "jurisdiction": jur,
                                        "act_id": act_id,
                                        "title": title,
                                        "site_sid": sid,
                                        "site_path": "",
                                        "target_sid": sid,
                                        "target_path": "",
                                        "evidence_kind": "reading",
                                        "words": re.sub(r"\s+", " ", win).strip()[:260],
                                        "note": f'Direct self-reference: section {sec_num} cites "section {sec_num}" directly instead of "this section" or a specific sub-section.',
                                        "detail": {"phrase": sm.group(0)},
                                    })
                                    break

                # ---------------------------------------------------------------
                # 2. NUMBERING FAMILY: duplicateDesignation & designationGap
                # ---------------------------------------------------------------
                if subs and not had_collision and not is_table and not has_ocr_noise:
                    # Group siblings by parent ONCE (fast!)
                    by_parent: dict[str, list[tuple[str, str]]] = defaultdict(list)
                    for p, st in subs:
                        par = p.rsplit("/", 1)[0] if "/" in p else ""
                        tok = p.rsplit("/", 1)[-1]
                        by_parent[par].append((tok, st))

                    # Quick check whether ANY adjacent duplicate or single-step gap exists before running heavier text scans!
                    adj_dups: list[str] = []
                    cand_gaps: list[tuple[str, str, str, str]] = []
                    for par, kids in by_parent.items():
                        # Adjacent in-force duplicate check: (a), (b), (b), (c) — rules out Explanation/Proviso/merged restarts!
                        inforce_kids = [tok for tok, st in kids if st == "in-force"]
                        for t1, t2 in zip(inforce_kids, inforce_kids[1:]):
                            if t1 == t2:
                                dp = f"{par}/{t1}" if par else t1
                                if dp not in adj_dups:
                                    adj_dups.append(dp)
                        if len(kids) >= 3:
                            seen_k: list[str] = []
                            for tok, _ in kids:
                                if tok not in seen_k:
                                    seen_k.append(tok)
                            for a, b in zip(seen_k, seen_k[1:]):
                                skipped = None
                                if re.fullmatch(r"[a-y]", a) and re.fullmatch(r"[a-z]", b) and ord(b) - ord(a) == 2:
                                    skipped = chr(ord(a) + 1)
                                elif re.fullmatch(r"\d{1,2}", a) and re.fullmatch(r"\d{1,2}", b) and int(b) - int(a) == 2:
                                    skipped = str(int(a) + 1)
                                if skipped:
                                    p_skip = f"{par}/{skipped}" if par else skipped
                                    if p_skip not in sub_path_set:
                                        cand_gaps.append((par, a, skipped, b))

                    if adj_dups or cand_gaps:
                        emb_secs = {
                            em.group(1)
                            for em in RE_EMBEDDED_NEXT_SEC.finditer(text)
                            if em.group(1) != sec_num and not (em.group(1).isdigit() and int(em.group(1)) >= 1800)
                        }
                        has_embedded_sec = len(emb_secs) > 0
                        has_schedule_break = bool(re.search(r"\b(?:SCHEDULE|APPENDIX|ANNEXURE|FORM\s+[A-Z0-9])\b", text))
                        clean_for_num = (not has_embedded_sec) and (not has_schedule_break) and (not RE_OCR_GARBAGE.search(text))

                        # 2A. duplicateDesignation (adjacent identical in-force sibling paths, no Explanation/Proviso break)
                        if adj_dups and clean_for_num:
                            inforce_path_counts = Counter(p for p, st in subs if st == "in-force")
                            sub_texts = split_sub_texts(text, subs)
                            for dp in adj_dups:
                                occs = [t for p, t in sub_texts if p == dp and len(t) >= 25]
                                if len(occs) >= 2:
                                    # Reject if Explanation/Proviso/Illustration appears inside occ1 separating the two lists
                                    if RE_BETWEEN_EXPLAN.search(occs[0]):
                                        continue
                                    sim = jaccard_words(occs[0], occs[1])
                                    if sim < 0.65:
                                        fid = make_fid("duplicateDesignation", sid, f"{sid}/{dp}", dp)
                                        emit({
                                            "id": fid,
                                            "family": "numbering",
                                            "kind": "duplicateDesignation",
                                            "corpus": corpus,
                                            "jurisdiction": jur,
                                            "act_id": act_id,
                                            "title": title,
                                            "site_sid": sid,
                                            "site_path": dp,
                                            "target_sid": sid,
                                            "target_path": dp,
                                            "evidence_kind": "duplicate",
                                            "words": f"{occs[0][:160]} [...] {occs[1][:160]}",
                                            "note": f'Duplicate in-force designation "{dp}" appears consecutively under the same parent in s.{sec_num} (distinct texts, similarity {sim:.2f}).',
                                            "detail": {
                                                "path": dp,
                                                "count": inforce_path_counts[dp],
                                                "similarity": round(sim, 3),
                                                "occ1": occs[0][:240],
                                                "occ2": occs[1][:240],
                                            },
                                        })

                        # 2B. designationGap (exact Words.lean `gapWords` + zero OCR noise!)
                        if cand_gaps and clean_for_num:
                            for par, a, skipped, b in cand_gaps:
                                p_a = f"{par}/{a}" if par else a
                                p_skip = f"{par}/{skipped}" if par else skipped
                                p_b = f"{par}/{b}" if par else b

                                ia = next((i for i, ln in enumerate(para_lines) if prints_desig(a, ln)), -1)
                                if ia < 0:
                                    continue
                                ib = next((i for i in range(ia + 1, len(para_lines)) if prints_desig(b, ln)), -1)
                                if ib < 0 or ib - ia > 35:
                                    continue

                                span = para_lines[ia:ib]
                                nxt = para_lines[ib]
                                span_all = [nxt] + span
                                if not (prints_desig(a, span[0]) and prints_desig(b, nxt)):
                                    continue
                                if any(prints_loose(skipped, ln) for ln in span_all):
                                    continue
                                if any(RE_OMIT_BETWEEN.search(ln) for ln in span_all):
                                    continue
                                # Reject OCR-garbled middle designations (e.g. "(4)" misread as "(9)" inside span)
                                if a.isdigit() and any(
                                    int(m.group(1)) > int(b)
                                    for ln in span
                                    for m in re.finditer(r"\((\d{1,2})\)\s+\"", ln)
                                ):
                                    continue
                                if f"({skipped})" in text:
                                    continue

                                fid = make_fid("designationGap", sid, f"{sid}/{p_skip}", f"{p_a}->{p_b}")
                                emit({
                                    "id": fid,
                                    "family": "numbering",
                                    "kind": "designationGap",
                                    "corpus": corpus,
                                    "jurisdiction": jur,
                                    "act_id": act_id,
                                    "title": title,
                                    "site_sid": sid,
                                    "site_path": p_a,
                                    "target_sid": sid,
                                    "target_path": p_skip,
                                    "evidence_kind": "gapWords",
                                    "words": f"{span[0][:160]} [...] {nxt[:160]}",
                                    "note": f'Designation gap: sequence jumps from ({a}) directly to ({b}), skipping ({skipped}) with no omission/repeal marker.',
                                    "detail": {
                                        "before": p_a,
                                        "skipped": p_skip,
                                        "after": p_b,
                                        "span": [ln[:400] for ln in span[:12]],
                                        "next": nxt[:400],
                                    },
                                })

                # ---------------------------------------------------------------
                # 3. WORDING FAMILY: punctuation (exact `parensUnbalanced`) & figureSlip
                # ---------------------------------------------------------------
                if not had_collision and not is_table and not has_ocr_noise:
                    # 3A. Unbalanced parentheses (exact Lean `Evidence.parens` + `Fault.counted`, clean non-OCR only!)
                    sec_unbal, _, _ = parens_unbalanced(text)
                    if sec_unbal:
                        for para in para_lines:
                            if not (45 <= len(para) <= 1000):
                                continue
                            if para[-1] not in '.;:—-”"])':
                                continue
                            if re.match(r"^(?:\d{1,3}|[a-zA-Z]{1,2})\)\s", para):
                                continue
                            if para.count("[") != para.count("]"):
                                continue
                            if para.count('"') % 2 != 0:
                                continue
                            if para.count("“") != para.count("”"):
                                continue
                            if RE_OCR_GARBAGE.search(para):
                                continue
                            unbal, bal, low = parens_unbalanced(para)
                            if unbal:
                                fid = make_fid("punctuation", sid, sid, para[:90])
                                emit({
                                    "id": fid,
                                    "family": "wording",
                                    "kind": "punctuation",
                                    "corpus": corpus,
                                    "jurisdiction": jur,
                                    "act_id": act_id,
                                    "title": title,
                                    "site_sid": sid,
                                    "site_path": "",
                                    "target_sid": sid,
                                    "target_path": "",
                                    "evidence_kind": "parens",
                                    "words": para,
                                    "note": f"Unbalanced parentheses in official statutory text (final balance={bal}, min depth={low}).",
                                    "detail": {"balance": bal, "low": low},
                                })
                                break

                    # 3B. Words-vs-numerals figureSlip (strict zero-FP check, fast-guarded!)
                    if "(" in text and RE_FIGURE_PRE.search(text):
                        for pat, order_mode in (
                            (RE_WORDS_PAREN_NUM, "words_unit_num"),
                            (RE_WORDS_PAREN_NUM_BEFORE_UNIT, "words_num_unit"),
                            (RE_RS_NUM_PAREN_WORDS, "rs_num_words"),
                        ):
                            for fm in pat.finditer(text):
                                w_str = fm.group("words")
                                n_str = fm.group("num")
                                w_val = parse_indian_words_number(w_str)
                                n_val = parse_digits(n_str)
                                if w_val is None or n_val is None or w_val == n_val:
                                    continue
                                after = text[fm.end() : fm.end() + 25].lower()
                                before = text[max(0, fm.start() - 25) : fm.start()].lower()
                                if re.match(r"\s*(?:and\s+a\s+half|point|\.\d|/\d)", after):
                                    continue
                                if re.search(r"(?:clause|sub-?section|section|item|schedule|form|part|note|column|serial|rule)\s*$", before):
                                    continue
                                if order_mode == "words_num_unit":
                                    unit_tok = fm.group("unit").lower()
                                    if unit_tok.startswith("lakh") and w_val == n_val * 100000:
                                        continue
                                    if unit_tok.startswith("crore") and w_val == n_val * 10000000:
                                        continue
                                if "[" in fm.group(0) or "]" in fm.group(0):
                                    continue
                                fid = make_fid("figureSlip", sid, sid, fm.group(0))
                                emit({
                                    "id": fid,
                                    "family": "wording",
                                    "kind": "figureSlip",
                                    "corpus": corpus,
                                    "jurisdiction": jur,
                                    "act_id": act_id,
                                    "title": title,
                                    "site_sid": sid,
                                    "site_path": "",
                                    "target_sid": sid,
                                    "target_path": "",
                                    "evidence_kind": "reading",
                                    "words": fm.group(0)[:240],
                                    "note": f'Words-vs-numerals mismatch: words "{w_str.strip()}" ({w_val:,}) disagree with numeral "{n_str}" ({n_val:,}).',
                                    "detail": {"words_str": w_str.strip(), "words_val": w_val, "num_str": n_str, "num_val": n_val},
                                })

                # ---------------------------------------------------------------
                # 4. LOGIC FAMILY: impossibleRule / contradiction
                # ---------------------------------------------------------------
                text_low = text.lower()
                if not had_collision and not is_table and not has_ocr_noise:
                    # 4A. Impossible single-clause numeric range ("more than B and less than A" where B >= A)
                    if ("less than" in text_low or "not exceeding" in text_low) and (
                        "more than" in text_low or "greater than" in text_low or "exceeding" in text_low or "not less than" in text_low
                    ):
                        for im in RE_IMPOSSIBLE_RANGE.finditer(text):
                            v1 = parse_digits(im.group(1))
                            u1 = norm_unit(im.group(2))
                            v2 = parse_digits(im.group(3))
                            u2 = norm_unit(im.group(4))
                            if v1 is not None and v2 is not None and u1 == u2 and v1 >= v2 and v2 > 0:
                                fid = make_fid("impossibleRule", sid, sid, im.group(0))
                                emit({
                                    "id": fid,
                                    "family": "logic",
                                    "kind": "impossibleRule",
                                    "corpus": corpus,
                                    "jurisdiction": jur,
                                    "act_id": act_id,
                                    "title": title,
                                    "site_sid": sid,
                                    "site_path": "",
                                    "target_sid": sid,
                                    "target_path": "",
                                    "evidence_kind": "reading",
                                    "words": im.group(0)[:260],
                                    "note": f"Impossible numeric interval: requires >={v1:,} {u1} AND <={v2:,} {u2} simultaneously.",
                                    "detail": {"lower": v1, "upper": v2, "unit": u1},
                                })

                    # 4B. Exact-boundary overlap inside same section ("not exceeding X" AND "not less than X" in separate branches)
                    if (
                        "not exceeding" in text_low or "does not exceed" in text_low or "up to" in text_low or "less than or equal" in text_low
                    ) and (
                        "not less than" in text_low or "at least" in text_low or "minimum of" in text_low
                    ):
                        uppers = [
                            (parse_digits(m.group(1)), norm_unit(m.group(2)), m.start(), m.group(0))
                            for m in RE_UPPER_BOUND.finditer(text)
                        ]
                        lowers = [
                            (parse_digits(m.group(1)), norm_unit(m.group(2)), m.start(), m.group(0))
                            for m in RE_LOWER_BOUND.finditer(text)
                        ]
                        if uppers and lowers:
                            found_overlap = False
                            for uv, uu, upos, uphr in uppers:
                                if uv is None or uv < 100:
                                    continue
                                for lv, lu, lpos, lphr in lowers:
                                    if lv == uv and lu == uu and abs(upos - lpos) >= 35:
                                        between = text[min(upos, lpos) : max(upos, lpos)]
                                        if len(between) < 55 and re.search(r"\b(?:but|and|which\s+may\s+extend)\b", between, re.I):
                                            continue
                                        if re.search(r"\b(?:rate|tax|duty|fee|fine|penalty|slab|per\s*cent|%|rupees|Rs\.)\b", text, re.I):
                                            fid = make_fid("contradiction", sid, sid, f"boundary:{uv}:{uu}")
                                            emit({
                                                "id": fid,
                                                "family": "logic",
                                                "kind": "contradiction",
                                                "corpus": corpus,
                                                "jurisdiction": jur,
                                                "act_id": act_id,
                                                "title": title,
                                                "site_sid": sid,
                                                "site_path": "",
                                                "target_sid": sid,
                                                "target_path": "",
                                                "evidence_kind": "reading",
                                                "words": re.sub(r"\s+", " ", text[max(0, min(upos, lpos) - 40) : min(len(text), max(upos, lpos) + 120)]).strip()[:320],
                                                "note": f'Boundary overlap at exact value {uv:,} {uu}: both "{uphr}" and "{lphr}" apply to the boundary point {uv:,}.',
                                                "detail": {"boundary": uv, "unit": uu, "upper": uphr, "lower": lphr},
                                            })
                                            found_overlap = True
                                            break
                                if found_overlap:
                                    break

                    # 4C. Collect unconditional Act-wide non-obstante clauses in Central Acts
                    if corpus == "central" and s.get("has_non_obstante") and not is_saving:
                        nm = RE_ACT_WIDE_NON_OBSTANTE.search(text)
                        if nm:
                            win = text[max(0, nm.start() - 60) : min(len(text), nm.end() + 180)]
                            if not RE_QUALIFIED_NON_OBSTANTE.search(win):
                                central_non_obstante[act_id].append({
                                    "sid": sid,
                                    "sec_num": sec_num,
                                    "title": title,
                                    "heading": s["sec_heading"],
                                    "quote": re.sub(r"\s+", " ", win).strip()[:260],
                                })

                    # 4D. Same-section unguarded mandatory vs prohibitory clash on same subject+action
                    if "shall not" in text_low and "shall " in text_low:
                        pos_acts: dict[tuple[str, str], str] = {}
                        neg_acts: dict[tuple[str, str], str] = {}
                        for sm in RE_SHALL_ACT.finditer(text):
                            pre = text[max(0, sm.start() - 50) : sm.start()].lower()
                            if re.search(r"\b(?:unless|except|provided|if|where|save\s+as|notwithstanding)\b", pre):
                                continue
                            subj = re.sub(r"\s+", " ", sm.group(1).lower()).strip()
                            is_neg = bool(sm.group(2))
                            act_p = re.sub(r"\s+", " ", sm.group(3).lower()).strip()
                            if len(act_p.split()) < 3:
                                continue
                            key = (subj, act_p)
                            if is_neg:
                                neg_acts[key] = sm.group(0)
                            else:
                                pos_acts[key] = sm.group(0)
                        for key in set(pos_acts) & set(neg_acts):
                            fid = make_fid("contradiction", sid, sid, f"deontic:{key[0]}:{key[1]}")
                            emit({
                                "id": fid,
                                "family": "logic",
                                "kind": "contradiction",
                                "corpus": corpus,
                                "jurisdiction": jur,
                                "act_id": act_id,
                                "title": title,
                                "site_sid": sid,
                                "site_path": "",
                                "target_sid": sid,
                                "target_path": "",
                                "evidence_kind": "reading",
                                "words": f"{pos_acts[key][:150]} [...] {neg_acts[key][:150]}",
                                "note": f'Direct deontic clash within s.{sec_num}: simultaneously commands "{pos_acts[key][:90]}" and forbids "{neg_acts[key][:90]}".',
                                "detail": {"positive": pos_acts[key], "negative": neg_acts[key]},
                            })
                            break

                # ---------------------------------------------------------------
                # 5. OUTDATED FAMILY: expired & staleName
                # ---------------------------------------------------------------
                if not is_saving and not is_table and not has_ocr_noise:
                    # 5A. Hard-coded expired deadlines (1950–2020) in live mandatory tense
                    if "shall" in text_low and RE_EXPIRED_YEAR_HINT.search(text):
                        em = RE_EXPIRED_DEADLINE.search(text)
                        if em:
                            win = text[max(0, em.start() - 100) : min(len(text), em.end() + 100)]
                            if not RE_EXPIRED_HISTORICAL_GUARD.search(win):
                                fid = make_fid("expired", sid, sid, em.group(1))
                                emit({
                                    "id": fid,
                                    "family": "outdated",
                                    "kind": "expired",
                                    "corpus": corpus,
                                    "jurisdiction": jur,
                                    "act_id": act_id,
                                    "title": title,
                                    "site_sid": sid,
                                    "site_path": "",
                                    "target_sid": sid,
                                    "target_path": "",
                                    "evidence_kind": "reading",
                                    "words": re.sub(r"\s+", " ", win).strip()[:280],
                                    "note": f'Live mandatory statutory deadline "{em.group(1)}" has long expired (year {em.group(2)}).',
                                    "detail": {"deadline": em.group(1), "year": int(em.group(2))},
                                })

                    # 5B. Stale / abolished institutional or colonial sovereign names
                    if RE_STALE_PRE.search(text):
                        for s_label, s_pat, s_why in STALE_NAMES:
                            sm = s_pat.search(text)
                            if sm:
                                win = text[max(0, sm.start() - 110) : min(len(text), sm.end() + 110)]
                                if not RE_STALE_HISTORICAL_GUARD.search(win):
                                    fid = make_fid("staleName", sid, sid, s_label)
                                    emit({
                                        "id": fid,
                                        "family": "outdated",
                                        "kind": "staleName",
                                        "corpus": corpus,
                                        "jurisdiction": jur,
                                        "act_id": act_id,
                                        "title": title,
                                        "site_sid": sid,
                                        "site_path": "",
                                        "target_sid": sid,
                                        "target_path": "",
                                        "evidence_kind": "reading",
                                        "words": re.sub(r"\s+", " ", win).strip()[:280],
                                        "note": f'Live statute cites abolished/obsolete body "{s_label}": {s_why}',
                                        "detail": {"stale_name": s_label, "reason": s_why},
                                    })
                                    break

        if fidx % 12 == 0 or corpus == "central" or fidx == len(corpus_files):
            print(
                f"  [{fidx:2d}/{len(corpus_files)}] {corpus:9s} {jur:22s} cum_faults={total_faults:6d} ({time.time() - t0:.1f}s)",
                flush=True,
            )

    # Emit competing uncoordinated Act-wide non-obstante clauses in Central Acts
    for aid, entries in central_non_obstante.items():
        if len(entries) < 2:
            continue
        # Only flag pairs where neither section mentions the other section number (uncoordinated!)
        emitted_aid = 0
        for i in range(len(entries)):
            if emitted_aid >= 3:
                break
            a = entries[i]
            for j in range(i + 1, len(entries)):
                b = entries[j]
                if f"section {b['sec_num']}" in a["quote"].lower() or f"section {a['sec_num']}" in b["quote"].lower():
                    continue
                fid = make_fid("contradiction", a["sid"], b["sid"], "non-obstante-clash")
                emit({
                    "id": fid,
                    "family": "logic",
                    "kind": "contradiction",
                    "corpus": "central",
                    "jurisdiction": "central",
                    "act_id": aid,
                    "title": a["title"],
                    "site_sid": a["sid"],
                    "site_path": "",
                    "target_sid": b["sid"],
                    "target_path": "",
                    "evidence_kind": "reading",
                    "words": a["quote"][:280],
                    "note": (
                        f'Uncoordinated competing Act-wide non-obstante clauses: both s.{a["sec_num"]} '
                        f'and s.{b["sec_num"]} unconditionally override "anything contained in this Act" '
                        f'with no statutory priority rule between them.'
                    ),
                    "detail": {
                        "other_sid": b["sid"],
                        "other_sec_num": b["sec_num"],
                        "other_quote": b["quote"][:280],
                        "subtype": "competing_non_obstante",
                    },
                })
                emitted_aid += 1
                break

    faults_out.close()

    summary = {
        "elapsed_seconds": round(time.time() - t0, 2),
        "total_faults": total_faults,
        "by_family": dict(counts_by_family.most_common()),
        "by_kind": dict(counts_by_kind.most_common()),
        "by_evidence_kind": dict(counts_by_evidence.most_common()),
        "by_corpus_and_kind": dict(sorted(counts_by_corpus_kind.items())),
        "by_jurisdiction": dict(counts_by_jur.most_common()),
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    print("\n[check_indian_law] COMPLETE:", flush=True)
    print(json.dumps({k: summary[k] for k in ("total_faults", "by_family", "by_kind", "by_evidence_kind")}, indent=2), flush=True)


if __name__ == "__main__":
    main()
