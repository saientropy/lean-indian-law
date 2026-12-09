#!/usr/bin/env python3
"""Extract verified Hohfeldian `Norm` rules across:
  1. Constitution of India (Preamble + all 473 in-force Articles + all 12 Schedules)
  2. All 12 Central Regulators (11 binding regulators + advisory Law Commission of India)

Reads:
  - /home/antigravity/lean-indian-law/build/const/constitution.json
  - /home/antigravity/lean-indian-law/build/const/const_index.json
  - /home/antigravity/lean-indian-law/IndianLaw/Const/{Text,P0,P1,P2,P3,Schedules}.lean
  - /home/antigravity/lean-indian-law/build/corpus/regulators/*_secs.jsonl
  - /home/antigravity/lean-indian-law/build/lean_meta/regs_index.json

Writes:
  - /home/antigravity/lean-indian-law/build/rules/const_rules.jsonl
  - /home/antigravity/lean-indian-law/build/rules/regulators/<reg_slug>_rules.jsonl (12 files)
  - /home/antigravity/lean-indian-law/build/rules/regs_const_summary.json

Flat schema per JSONL line:
  {id, corpus, jurisdiction, act_id, title, sec_num, path, loc_idx,
   lean_decl, lean_mod, kind, who, what, quote, has_proviso, has_non_obstante, binding}

Every emitted norm is verified against the exact Lean 4 `Sec` definition:
  - `lean_decl` and `lean_mod` exist in `IndianLaw/Const/*.lean` or `regs_index.json`
  - `status == "in-force"`
  - Either `(path == "" and loc_idx is None)` OR `subs[loc_idx] == [path, "in-force"]`
  - `quote` is an exact verbatim substring of the normalized official text
  - `binding` is `False` for `law-commission` (advisory) and `True` for Constitution + 11 binding regulators
"""

from __future__ import annotations

import argparse
import json
import re
import time
from collections import Counter
from pathlib import Path

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

REPO_ROOT = Path("/home/antigravity/lean-indian-law")

REGULATOR_SLUGS = [
    "cbic",
    "cpcb",
    "dfs",
    "dgft",
    "irdai",
    "law-commission",
    "mca",
    "moefcc",
    "rbi",
    "sebi",
    "state-gst",
    "trai",
]

ADVISORY_REGULATORS = {"law-commission"}

CONST_LEAN_FILES = [
    "IndianLaw/Const/Text.lean",
    "IndianLaw/Const/P0.lean",
    "IndianLaw/Const/P1.lean",
    "IndianLaw/Const/P2.lean",
    "IndianLaw/Const/P3.lean",
    "IndianLaw/Const/Schedules.lean",
]

# ---------------------------------------------------------------------------
# Lean Sec Parser for Constitution of India
# ---------------------------------------------------------------------------

RE_LEAN_SEC_DEF = re.compile(
    r'^noncomputable def (?:«([^»]+)»|(\w+)) : Sec := ⟨"([^"]+)", \.(inForce|omitted|repealed), \[(.*)\]⟩$'
)
RE_LEAN_SUB = re.compile(r'\("([^"]+)", \.(inForce|omitted|repealed)\)')
STATUS_MAP = {"inForce": "in-force", "omitted": "omitted", "repealed": "repealed"}


def parse_const_lean_secs(repo_root: Path) -> dict[str, dict]:
    """Parse exact `Sec` definitions from IndianLaw/Const/{Text,P0..P3,Schedules}.lean."""
    secs: dict[str, dict] = {}
    for rel in CONST_LEAN_FILES:
        fp = repo_root / rel
        mod = rel.replace("/", ".").replace(".lean", "")
        for ln in fp.read_text(encoding="utf-8").splitlines():
            m = RE_LEAN_SEC_DEF.match(ln.strip())
            if not m:
                continue
            decl = (
                f"IndianLaw.Const.«{m.group(1)}»"
                if m.group(1)
                else f"IndianLaw.Const.{m.group(2)}"
            )
            sid = m.group(3)
            status = STATUS_MAP[m.group(4)]
            subs = [
                [sm.group(1), STATUS_MAP[sm.group(2)]]
                for sm in RE_LEAN_SUB.finditer(m.group(5))
            ]
            secs[sid] = {
                "lean_decl": decl,
                "lean_mod": mod,
                "status": status,
                "subs": subs,
            }
    return secs


# ---------------------------------------------------------------------------
# Compiled Patterns for Hohfeldian Norm Extraction (adapted from extract_rules.py)
# ---------------------------------------------------------------------------

RE_SUB_LINE = re.compile(
    r"^(?:\s*(?:[-•]\s*)?(?:>\s*)?(?:\d{0,2}\[)?\s*)\(([0-9A-Za-z]{1,4})\)(?:\s|\]|$|-|—)"
)
RE_SUB_AFTER_HEADING = re.compile(
    r"^(?:\s*(?:>\s*)?(?:\d{0,2}\[)?\s*\d{1,4}[A-Z]{0,3}(?:-[A-Z]{1,3})?\.\s+[^\n]{2,160}?(?:\.—|\.-|\.–|—|:))\s*(?:\d{0,2}\[)?\(([0-9A-Za-z]{1,4})\)(?:\s|\]|$)"
)

RE_DEF_INLINE = re.compile(
    r'["“‘]([A-Za-z][A-Za-z0-9\s\-/,]{1,60}?)["”’]\s+(?:means\s+and\s+includes|shall\s+mean|means|shall\s+include|includes)\b',
    re.I,
)
RE_PENALTY = re.compile(
    r"\b(?:punishable\s+with|punished\s+with|liable\s+to\s+(?:a\s+)?penalty|shall\s+be\s+liable\s+to\s+pay\s+a\s+penalty|"
    r"imprisonment\s+for\s+a\s+term|fine\s+which\s+may\s+extend\s+to|penalty\s+(?:of|which\s+may\s+extend\s+to)|"
    r"disqualified\s+for\s+being)\b",
    re.I,
)
RE_EXEMPTION = re.compile(
    r"\b(?:nothing\s+in\s+this\s+(?:Act|Chapter|section|article|Part|Constitution|Regulation|Rule|Order|Circular|Schedule)\s+shall\s+(?:apply|affect|prevent)|"
    r"shall\s+not\s+apply\s+to|exempt(?:ed|ion)?\s+from|"
    r"no\s+suit,?\s+prosecution\s+or\s+other\s+legal\s+proceeding\s+shall\s+lie|"
    r"immunity\s+from|protected\s+for\s+action\s+taken\s+in\s+good\s+faith|"
    r"not\s+be\s+answerable\s+to\s+any\s+court)\b",
    re.I,
)
RE_PROHIBITION = re.compile(
    r"\b(?:shall\s+not\b|no\s+(?:person|citizen|court|officer|authority|company|member|tax|law|court\s+inferior|bank|insurer|intermediary|registered\s+person)\s+shall\b|"
    r"prohibited\s+from|shall\s+be\s+unlawful|no\s+suit\s+shall\s+be\s+entertained|"
    r"is\s+abolished|is\s+hereby\s+prohibited|shall\s+be\s+void)\b",
    re.I,
)
RE_ESTABLISHMENT = re.compile(
    r"\b(?:there\s+shall\s+be\s+(?:a\s+Supreme\s+Court|a\s+High\s+Court|a\s+Parliament|a\s+President|a\s+Vice-President|a\s+Governor|"
    r"a\s+Council\s+of\s+Ministers|a\s+Legislature|a\s+Comptroller|an\s+Attorney-General|an\s+Advocate-General|"
    r"a\s+Public\s+Service\s+Commission|an\s+Election\s+Commission|a\s+Finance\s+Commission|a\s+National\s+Commission|"
    r"a\s+Goods\s+and\s+Services\s+Tax\s+Council|constituted|established)|"
    r"shall,?\s+by\s+notification,?\s+(?:establish|constitute)|"
    r"shall\s+be\s+a\s+body\s+corporate|constituted\s+under\s+this\s+(?:Act|Constitution|Regulation))\b",
    re.I,
)
RE_APPROPRIATION = re.compile(
    r"\b(?:Consolidated\s+Fund\s+of\s+(?:India|the\s+State)|Contingency\s+Fund\s+of\s+(?:India|the\s+State)|"
    r"Public\s+Account\s+of\s+(?:India|the\s+State)|credited\s+to\s+the\s+Fund|"
    r"appropriated\s+by\s+Parliament|grants\s+made\s+by\s+the\s+Central\s+Government|"
    r"there\s+shall\s+be\s+constituted\s+a\s+Fund|charged\s+on\s+the\s+Consolidated\s+Fund)\b",
    re.I,
)
RE_RIGHT = re.compile(
    r"\b(?:shall\s+be\s+entitled\s+to|shall\s+have\s+(?:a|the)\s+right\s+to|"
    r"right\s+to\s+(?:appeal|information|compensation|receive|freedom|equality|education|life|constitutional\s+remedies|move\s+the\s+Supreme\s+Court|consult)|"
    r"equality\s+before\s+the\s+law|equal\s+protection\s+of\s+the\s+laws|"
    r"any\s+person\s+aggrieved\s+.*?may\s+(?:prefer\s+an\s+appeal|appeal\s+to))\b",
    re.I,
)
RE_POWER = re.compile(
    r"\b(?:(?:Central\s+Government|State\s+Government|Appropriate\s+Government|President|Governor|Parliament|"
    r"Legislature\s+of\s+a\s+State|Board|Authority|Commission|Tribunal|Supreme\s+Court|High\s+Court|Court|"
    r"Magistrate|Officer|Proper\s+Officer|Commissioner|Controller|Registrar|Inspector|Reserve\s+Bank|"
    r"RBI|SEBI|IRDAI|TRAI|DGFT|CBIC|CPCB)\s+may\b|"
    r"power\s+to\s+make\s+(?:rules|regulations|laws|orders|directions)|is\s+empowered\s+to|shall\s+have\s+power\s+to|"
    r"executive\s+power\s+of\s+the\s+(?:Union|State)|by\s+notification\s+in\s+the\s+Official\s+Gazette|"
    r"issue\s+(?:directions|writs|orders|circulars|guidelines))\b",
    re.I,
)
RE_EFFECT = re.compile(
    r"\b(?:repeal(?:ed)?\s+and\s+sav|is\s+hereby\s+repealed|shall\s+have\s+(?:overriding\s+)?effect|"
    r"in\s+addition\s+to\s+and\s+not\s+in\s+derogation|deemed\s+to\s+be|shall\s+be\s+construed\s+as|"
    r"notwithstanding\s+anything\s+inconsistent|shall\s+prevail|supersession\s+of)\b",
    re.I,
)
RE_PURPOSE = re.compile(
    r"\b(?:may\s+be\s+called\s+the|extends?\s+to\s+the\s+whole\s+of\s+India|come\s+into\s+force\s+on|"
    r"short\s+title|WE,?\s+THE\s+PEOPLE\s+OF\s+INDIA|"
    r"an\s+Act\s+to\s+(?:provide|consolidate|amend|regulate)|these\s+(?:rules|regulations)\s+may\s+be\s+called)\b",
    re.I,
)
RE_PROCEDURE = re.compile(
    r"\b(?:in\s+such\s+(?:form\s+and\s+)?manner\s+as\s+may\s+be\s+(?:prescribed|specified)|"
    r"application\s+shall\s+be\s+(?:made|accompanied|filed)|opportunity\s+of\s+being\s+heard|"
    r"notice\s+in\s+writing|register\s+of|returns?\s+shall\s+be\s+(?:filed|furnished)|procedure\s+for|"
    r"form\s+and\s+manner|submit\s+(?:a|an|the)\s+(?:report|return|application|statement))\b",
    re.I,
)
RE_DUTY = re.compile(r"\b(?:shall|must)\b", re.I)
RE_PERMISSION = re.compile(r"\bmay\b", re.I)

RE_ACTOR = re.compile(
    r"\b(WE,?\s+THE\s+PEOPLE\s+OF\s+INDIA|"
    r"the\s+(?:Central\s+Government|State\s+Government|Appropriate\s+Government|Government\s+of\s+India|"
    r"President|Vice-President|Governor|Prime\s+Minister|Chief\s+Minister|Council\s+of\s+Ministers|"
    r"Speaker|Deputy\s+Speaker|Chairman|Chief\s+Justice\s+of\s+India|Supreme\s+Court|High\s+Court|"
    r"Election\s+Commission|Comptroller\s+and\s+Auditor-General|Attorney-General|Advocate-General|"
    r"Public\s+Service\s+Commission|Finance\s+Commission|Goods\s+and\s+Services\s+Tax\s+Council|"
    r"Legislature\s+of\s+a\s+State|State|Union|Board|Authority|Commission|Tribunal|Appellate\s+Tribunal|"
    r"Appellate\s+Authority|Adjudicating\s+Authority|Court|Magistrate|Collector|Registrar|Controller|"
    r"Inspector|Commissioner|Proper\s+Officer|Adjudicating\s+Officer|Reserve\s+Bank|"
    r"Securities\s+and\s+Exchange\s+Board\s+of\s+India|Insurance\s+Regulatory\s+and\s+Development\s+Authority|"
    r"Telecom\s+Regulatory\s+Authority|Director\s+General\s+of\s+Foreign\s+Trade|"
    r"Chairperson|Director|Officer|Employer|Occupier|Owner|Licensee|Company|Corporation|Council|"
    r"Committee|University|Bank|Insurer|Intermediary|Issuer|Service\s+Provider|Taxable\s+Person|Registered\s+Person)|"
    r"Parliament|RBI|SEBI|IRDAI|TRAI|DGFT|CBIC|CPCB|MCA|"
    r"(?:All|Every|Any|No)\s+(?:citizens?|persons?|banks?|insurers?|intermediaries|companies|registered\s+persons?|taxable\s+persons?|service\s+providers?|[a-z][a-z\s\-]{2,28}?)|"
    r"Whoever|A\s+person|An\s+aggrieved\s+person)\b"
)


def classify_norm_kind(txt: str, sec_type: str, prov_type: str, sec_heading: str) -> str:
    """Classify a statutory/constitutional/regulatory subdivision into one of the 14 `NKind` categories."""
    if sec_type in ("definitions", "definition_clause") or RE_DEF_INLINE.search(txt):
        return "definition"
    if sec_type in ("short_title", "preamble") or RE_PURPOSE.search(txt[:240]):
        return "purpose"
    if RE_PENALTY.search(txt):
        return "penalty"
    if RE_EXEMPTION.search(txt):
        return "exemption"
    if RE_ESTABLISHMENT.search(txt):
        return "establishment"
    if RE_APPROPRIATION.search(txt):
        return "appropriation"
    if RE_EFFECT.search(txt) or "repeal" in sec_heading.lower() or "overriding" in sec_heading.lower():
        return "effect"
    if RE_PROHIBITION.search(txt):
        return "prohibition"
    if RE_RIGHT.search(txt):
        return "right"
    if RE_POWER.search(txt):
        return "power"
    if RE_PROCEDURE.search(txt) and not RE_DUTY.search(txt[:160]):
        return "procedure"
    if RE_DUTY.search(txt) or prov_type == "mandatory":
        return "duty"
    if RE_PERMISSION.search(txt) or prov_type == "discretionary":
        return "permission"
    if RE_PROCEDURE.search(txt):
        return "procedure"
    return "other"


def extract_verbatim_quote(norm_text: str, anchor_pos: int = 0) -> str:
    """Return an exact verbatim substring of `norm_text` (already whitespace-normalized)."""
    if len(norm_text) <= 220:
        return norm_text
    start = max(0, min(anchor_pos, max(0, len(norm_text) - 180)))
    if start > 0:
        sp = norm_text.find(" ", start)
        if 0 < sp < start + 25:
            start = sp + 1
    window = norm_text[start : start + 220]
    m_cut = re.search(r"[.;:]\s", window[70:])
    if m_cut:
        q = window[: 70 + m_cut.start() + 1]
    else:
        sp = window.rfind(" ", 100)
        q = window[:sp] if sp > 80 else window
    q = q.strip()
    assert q in norm_text, "Verbatim quote check failed!"
    return q


def build_norm_fields(
    sub_text: str,
    full_norm_text: str,
    sec_type: str,
    prov_type: str,
    sec_heading: str,
    defined_terms: list[str],
) -> dict:
    """Build the core Hohfeldian norm fields (`kind`, `who`, `what`, `quote`, `has_proviso`, `has_non_obstante`)."""
    norm_txt = re.sub(r"\s+", " ", sub_text).strip()
    kind = classify_norm_kind(norm_txt, sec_type, prov_type, sec_heading)

    who = ""
    if kind == "definition":
        md = RE_DEF_INLINE.search(norm_txt)
        if md:
            who = md.group(1).strip()
        elif defined_terms:
            who = defined_terms[0]
    if not who:
        ma = RE_ACTOR.search(norm_txt[:240])
        who = ma.group(1).strip() if ma else "person / authority"

    what = norm_txt
    what = re.sub(r"^\([0-9A-Za-z]{1,4}\)\s*", "", what)
    what = re.sub(r"^\d{1,4}[A-Z]{0,3}\.\s+[^.—\-]{2,80}[.—\-]+\s*", "", what)
    if len(what) > 180:
        sp = what.rfind(" ", 80, 180)
        what = what[:sp] if sp > 60 else what[:180]
    what = what.strip()

    has_proviso = bool(re.search(r"\bProvided\s+(?:further\s+|also\s+)?that\b", norm_txt))
    has_non_obstante = bool(re.search(r"\bNotwithstanding\s+anything\s+contained\b", norm_txt, re.I))
    quote = extract_verbatim_quote(norm_txt)
    if quote not in full_norm_text:
        quote = extract_verbatim_quote(full_norm_text)

    return {
        "kind": kind,
        "who": who[:160],
        "what": what[:200],
        "quote": quote,
        "has_proviso": has_proviso,
        "has_non_obstante": has_non_obstante,
    }


# ---------------------------------------------------------------------------
# Subdivision Splitters
# ---------------------------------------------------------------------------

def split_regulator_section(text_clean: str, subs: list[list[str]]) -> list[tuple[str, str]]:
    """Return ordered list of `(path, text)` pairs matching a regulator section's `subs` list."""
    if not text_clean:
        return []
    if not subs:
        return [("", text_clean.strip())]

    lines = text_clean.splitlines()
    result: list[tuple[str, str]] = []
    cur_path = ""
    cur_lines: list[str] = []
    sub_idx = 0

    for idx, ln in enumerate(lines):
        s = ln.strip()
        if not s:
            continue
        desig = None
        if idx <= 2:
            m_h = RE_SUB_AFTER_HEADING.match(ln)
            if m_h:
                desig = m_h.group(1)
        if desig is None:
            m_l = RE_SUB_LINE.match(ln)
            if m_l:
                desig = m_l.group(1)

        if desig is not None and sub_idx < len(subs):
            expected_last = subs[sub_idx][0].rsplit("/", 1)[-1]
            if desig == expected_last:
                prev_txt = " ".join(cur_lines).strip()
                if prev_txt:
                    result.append((cur_path, prev_txt))
                cur_path = subs[sub_idx][0]
                cur_lines = [s]
                sub_idx += 1
                continue

        cur_lines.append(s)

    tail = " ".join(cur_lines).strip()
    if tail:
        result.append((cur_path, tail))

    dedup: list[tuple[str, str]] = []
    seen_p: set[str] = set()
    for p, t in result:
        if p not in seen_p:
            seen_p.add(p)
            dedup.append((p, t))
    return dedup


# Negative lookbehind words that indicate a cross-reference like "clause (1)" rather than a new clause start
RE_REF_PREFIX = re.compile(
    r"(?:clause|sub-clause|clauses|article|articles|paragraph|sub-paragraph|section|sub-section|item|part|schedule|rule|sub-rule|entry|entries|of|and|or|to|under|in)\s+$",
    re.I,
)


def _find_const_marker(norm_txt: str, path: str, cursor: int, is_schedule: bool) -> int | None:
    """Find the start offset of subdivision `path` in `norm_txt` at or after `cursor`."""
    last = path.rsplit("/", 1)[-1]
    low = last.lower()

    if low.startswith("proviso"):
        m = re.search(r"\bProvided\s+(?:further\s+|also\s+)?that\b", norm_txt[cursor:])
        return cursor + m.start() if m else None

    if low.startswith("explanation"):
        m = re.search(r"\bExplanation\b", norm_txt[cursor:])
        return cursor + m.start() if m else None

    if is_schedule:
        if low.startswith("list"):
            num = low[4:]
            rom = {"1": "I", "2": "II", "3": "III"}.get(num, num)
            m = re.search(rf"\bList\s+{rom}\b", norm_txt[cursor:], re.I)
            return cursor + m.start() if m else None
        if low.startswith("part"):
            suffix = last[4:]
            rom_map = {"1": "I", "2": "II", "3": "III", "4": "IV"}
            pat = rom_map.get(suffix, re.escape(suffix))
            m = re.search(rf"(?:^|\s)(?:PART\s+)?{pat}\s*[.\—\-:]", norm_txt[cursor:], re.I)
            return cursor + m.start() if m else None
        # Roman numerals for Schedule 3 (I, II, III/A, etc.)
        if re.fullmatch(r"[IVX]+", last):
            m = re.search(rf"(?:^|\s){re.escape(last)}(?:\s*[.\—\-]|\s+[A-Z])", norm_txt[cursor:])
            if m:
                return cursor + m.start()
        # Numbered entry or paragraph in Schedule: e.g. "1. " or "2A. " or "(1)" or "(a)"
        if "/" in path:
            # Nested sub-item inside schedule
            if re.fullmatch(r"[0-9]+[A-Z]*", last):
                # Could be "(1)" or "1. "
                for pat in (
                    rf"(?:^|\s)\({re.escape(last)}\)(?:\s|—|-|$)",
                    rf"(?:^|\s){re.escape(last)}\.\s",
                ):
                    m = re.search(pat, norm_txt[cursor:])
                    if m:
                        pos = cursor + m.start()
                        if not RE_REF_PREFIX.search(norm_txt[max(0, pos - 24) : pos + 1]):
                            return pos
            else:
                # Letter / roman sub-clause "(a)" or "A."
                for pat in (
                    rf"(?:^|\s)\({re.escape(last)}\)(?:\s|—|-|$)",
                    rf"(?:^|\s){re.escape(last)}\s*[.\—\-]",
                ):
                    m = re.search(pat, norm_txt[cursor:])
                    if m:
                        pos = cursor + m.start()
                        if not RE_REF_PREFIX.search(norm_txt[max(0, pos - 24) : pos + 1]):
                            return pos
            return None
        else:
            # Top-level schedule item: "1. " or "2A. "
            m = re.search(rf"(?:^|\s){re.escape(last)}\.\s", norm_txt[cursor:])
            if m:
                return cursor + m.start()
            return None

    # Constitution Article subdivision: "(1)", "(2A)", "(a)", "(i)", etc.
    pat = re.compile(rf"(?:^|\s|\d\[)\({re.escape(last)}\)(?:\s|—|-|\]|$)")
    search_pos = cursor
    while search_pos < len(norm_txt):
        m = pat.search(norm_txt, search_pos)
        if not m:
            return None
        # Exact index of "("
        paren_pos = norm_txt.find("(", m.start())
        prefix = norm_txt[max(0, paren_pos - 28) : paren_pos]
        if RE_REF_PREFIX.search(prefix):
            search_pos = m.end()
            continue
        return paren_pos
    return None


def split_const_text(
    raw_text: str,
    lean_subs: list[list[str]],
    is_schedule: bool = False,
) -> list[tuple[str, int | None, str]]:
    """Split Constitution Article or Schedule text into `(path, loc_idx, sub_text)` chunks.

    Every returned `(path, loc_idx)` is guaranteed to be either:
      - `("", None)` (root / section-level)
      - `(p, idx)` where `lean_subs[idx] == [p, "in-force"]`
    """
    norm_txt = re.sub(r"\s+", " ", raw_text).strip()
    if not norm_txt:
        return []
    if not lean_subs:
        return [("", None, norm_txt)]

    # Locate marker offsets in order
    anchors: list[tuple[int, str, int, str]] = []  # (offset, path, loc_idx, status)
    cursor = 0
    for idx, (path, status) in enumerate(lean_subs):
        pos = _find_const_marker(norm_txt, path, cursor, is_schedule=is_schedule)
        if pos is not None:
            anchors.append((pos, path, idx, status))
            cursor = pos + 1

    if not anchors:
        return [("", None, norm_txt)]

    chunks: list[tuple[str, int | None, str]] = []
    # Check if there is substantial intro text before the first anchor (non-schedule only)
    if not is_schedule and anchors[0][0] >= 25:
        intro = norm_txt[: anchors[0][0]].strip()
        if len(intro) >= 20:
            chunks.append(("", None, intro))

    for i, (pos, path, idx, status) in enumerate(anchors):
        end = anchors[i + 1][0] if i + 1 < len(anchors) else len(norm_txt)
        if status != "in-force":
            continue
        sub_txt = norm_txt[pos:end].strip()
        if not sub_txt:
            continue
        chunks.append((path, idx, sub_txt))

    if not chunks:
        return [("", None, norm_txt)]
    return chunks


# ---------------------------------------------------------------------------
# Main Extraction Pipeline
# ---------------------------------------------------------------------------

def extract_constitution(
    repo_root: Path,
    out_path: Path,
    lean_secs: dict[str, dict],
) -> dict:
    """Extract all Hohfeldian norms from Constitution of India (Preamble + 473 Articles + 12 Schedules)."""
    const_data = json.loads((repo_root / "build/const/constitution.json").read_text(encoding="utf-8"))

    kind_counts: Counter = Counter()
    stats: Counter = Counter()

    with out_path.open("w", encoding="utf-8") as fo:
        # 1. Preamble
        pre = const_data["preamble"]
        pre_sid = pre["id"]
        pre_lean = lean_secs[pre_sid]
        assert pre_lean["status"] == "in-force"
        pre_norm_full = re.sub(r"\s+", " ", pre["text"]).strip()
        fields = build_norm_fields(
            sub_text=pre_norm_full,
            full_norm_text=pre_norm_full,
            sec_type="preamble",
            prov_type="general",
            sec_heading="Preamble",
            defined_terms=[],
        )
        rec = {
            "id": "const/preamble",
            "corpus": "const",
            "jurisdiction": "india",
            "act_id": "CONST_INDIA",
            "title": "Constitution of India — Preamble",
            "sec_num": "preamble",
            "path": "",
            "loc_idx": None,
            "lean_decl": pre_lean["lean_decl"],
            "lean_mod": pre_lean["lean_mod"],
            **fields,
            "binding": True,
        }
        fo.write(json.dumps(rec, ensure_ascii=False) + "\n")
        stats["preamble_norms"] += 1
        stats["sections_covered"] += 1
        stats["norms_extracted"] += 1
        stats["binding_norms"] += 1
        kind_counts[rec["kind"]] += 1
        if rec["has_proviso"]:
            stats["norms_with_proviso"] += 1
        if rec["has_non_obstante"]:
            stats["norms_with_non_obstante"] += 1

        # 2. All 473 in-force Articles
        for art in const_data["articles"]:
            sid = art["id"]
            if art.get("status") != "in-force":
                continue
            lean_sec = lean_secs.get(sid)
            if not lean_sec or lean_sec["status"] != "in-force":
                continue
            raw_txt = (art.get("text") or "").strip()
            if not raw_txt:
                continue

            full_norm = re.sub(r"\s+", " ", raw_txt).strip()
            art_num = str(art["article_number"])
            art_title = art.get("title") or f"Article {art_num}"
            chunks = split_const_text(raw_txt, lean_sec["subs"], is_schedule=False)

            emitted_any = False
            for path, loc_idx, sub_txt in chunks:
                if len(sub_txt) < 10 and len(chunks) > 1:
                    continue
                if loc_idx is not None:
                    assert lean_sec["subs"][loc_idx] == [path, "in-force"], (
                        f"Loc mismatch for {sid}: {loc_idx} -> {lean_sec['subs'][loc_idx]} vs {path}"
                    )
                else:
                    assert path == ""

                fields = build_norm_fields(
                    sub_text=sub_txt,
                    full_norm_text=full_norm,
                    sec_type="section",
                    prov_type="general",
                    sec_heading=art_title,
                    defined_terms=[],
                )
                norm_id = f"const/art{art_num}" if not path else f"const/art{art_num}/{path}"
                rec = {
                    "id": norm_id,
                    "corpus": "const",
                    "jurisdiction": "india",
                    "act_id": "CONST_INDIA",
                    "title": f"Constitution of India — Art. {art_num}: {art_title}",
                    "sec_num": art_num,
                    "path": path,
                    "loc_idx": loc_idx,
                    "lean_decl": lean_sec["lean_decl"],
                    "lean_mod": lean_sec["lean_mod"],
                    **fields,
                    "binding": True,
                }
                fo.write(json.dumps(rec, ensure_ascii=False) + "\n")
                emitted_any = True
                stats["article_norms"] += 1
                stats["norms_extracted"] += 1
                stats["binding_norms"] += 1
                kind_counts[rec["kind"]] += 1
                if rec["has_proviso"]:
                    stats["norms_with_proviso"] += 1
                if rec["has_non_obstante"]:
                    stats["norms_with_non_obstante"] += 1

            if emitted_any:
                stats["articles_covered"] += 1
                stats["sections_covered"] += 1

        # 3. All 12 Schedules
        for sch in const_data["schedules"]:
            sid = sch["id"]
            if sch.get("status") != "in-force":
                continue
            lean_sec = lean_secs.get(sid)
            if not lean_sec or lean_sec["status"] != "in-force":
                continue
            raw_txt = (sch.get("text") or "").strip()
            if not raw_txt:
                continue

            full_norm = re.sub(r"\s+", " ", raw_txt).strip()
            sch_num = sch["schedule_number"]
            sch_title = sch.get("title") or f"Schedule {sch_num}"
            chunks = split_const_text(raw_txt, lean_sec["subs"], is_schedule=True)

            emitted_any = False
            for path, loc_idx, sub_txt in chunks:
                if len(sub_txt) < 6 and len(chunks) > 1:
                    continue
                if loc_idx is not None:
                    assert lean_sec["subs"][loc_idx] == [path, "in-force"], (
                        f"Loc mismatch for {sid}: {loc_idx} -> {lean_sec['subs'][loc_idx]} vs {path}"
                    )
                else:
                    assert path == ""

                fields = build_norm_fields(
                    sub_text=sub_txt,
                    full_norm_text=full_norm,
                    sec_type="schedule",
                    prov_type="general",
                    sec_heading=sch_title,
                    defined_terms=[],
                )
                norm_id = f"const/sch{sch_num}" if not path else f"const/sch{sch_num}/{path}"
                rec = {
                    "id": norm_id,
                    "corpus": "const",
                    "jurisdiction": "india",
                    "act_id": "CONST_INDIA",
                    "title": f"Constitution of India — {sch.get('ordinal', sch_num)} Schedule: {sch_title}",
                    "sec_num": f"sch{sch_num}",
                    "path": path,
                    "loc_idx": loc_idx,
                    "lean_decl": lean_sec["lean_decl"],
                    "lean_mod": lean_sec["lean_mod"],
                    **fields,
                    "binding": True,
                }
                fo.write(json.dumps(rec, ensure_ascii=False) + "\n")
                emitted_any = True
                stats["schedule_norms"] += 1
                stats["norms_extracted"] += 1
                stats["binding_norms"] += 1
                kind_counts[rec["kind"]] += 1
                if rec["has_proviso"]:
                    stats["norms_with_proviso"] += 1
                if rec["has_non_obstante"]:
                    stats["norms_with_non_obstante"] += 1

            if emitted_any:
                stats["schedules_covered"] += 1
                stats["sections_covered"] += 1

    return {
        "binding": True,
        "sections_covered": stats["sections_covered"],
        "preamble_norms": stats["preamble_norms"],
        "articles_covered": stats["articles_covered"],
        "article_norms": stats["article_norms"],
        "schedules_covered": stats["schedules_covered"],
        "schedule_norms": stats["schedule_norms"],
        "norms_extracted": stats["norms_extracted"],
        "binding_norms": stats["binding_norms"],
        "advisory_norms": 0,
        "norms_with_proviso": stats["norms_with_proviso"],
        "norms_with_non_obstante": stats["norms_with_non_obstante"],
        "by_nkind": dict(kind_counts.most_common()),
    }


def extract_regulator(
    slug: str,
    corpus_path: Path,
    out_path: Path,
    regs_index: dict[str, dict],
) -> dict:
    """Extract all Hohfeldian norms from one regulator corpus file."""
    is_binding = slug not in ADVISORY_REGULATORS
    kind_counts: Counter = Counter()
    stats: Counter = Counter()

    with out_path.open("w", encoding="utf-8") as fo, corpus_path.open("r", encoding="utf-8") as fi:
        for ln in fi:
            s = json.loads(ln)
            if s.get("status") != "in-force":
                stats["skipped_not_in_force"] += 1
                continue
            meta = s.get("meta") or {}
            text_clean = s.get("text_clean") or ""
            if meta.get("is_footnote_only") or not text_clean.strip():
                stats["skipped_empty_or_footnote"] += 1
                continue

            sid = s["sid"]
            idx_entry = regs_index.get(sid)
            if not idx_entry or idx_entry.get("status") != "in-force":
                stats["skipped_missing_or_inactive_index"] += 1
                continue

            lean_decl = idx_entry["name"]
            lean_mod = idx_entry["mod"]
            idx_subs: list[list[str]] = idx_entry["subs"]

            # Build path -> loc_idx map ONLY for in-force subdivisions
            inforce_path_to_idx: dict[str, int] = {}
            for i, pair in enumerate(idx_subs):
                if pair[1] == "in-force" and pair[0] not in inforce_path_to_idx:
                    inforce_path_to_idx[pair[0]] = i

            full_norm = re.sub(r"\s+", " ", text_clean).strip()
            if len(full_norm) < 12:
                stats["skipped_too_short"] += 1
                continue

            sub_chunks = split_regulator_section(text_clean, idx_subs)
            sec_emitted = 0
            seen_out_paths: set[str] = set()

            for p, sub_txt in sub_chunks:
                if len(sub_txt) < 12:
                    continue
                if p == "":
                    out_path_str = ""
                    loc_idx = None
                elif p in inforce_path_to_idx:
                    out_path_str = p
                    loc_idx = inforce_path_to_idx[p]
                else:
                    # Subdivision is omitted/repealed in Lean Sec: skip it
                    continue

                if out_path_str in seen_out_paths:
                    continue
                seen_out_paths.add(out_path_str)

                fields = build_norm_fields(
                    sub_text=sub_txt,
                    full_norm_text=full_norm,
                    sec_type=s.get("section_type") or "section",
                    prov_type=s.get("provision_type") or "general",
                    sec_heading=s.get("sec_heading") or "",
                    defined_terms=s.get("defined_terms") or [],
                )
                norm_id = sid if out_path_str == "" else f"{sid}/{out_path_str}"
                rec = {
                    "id": norm_id,
                    "corpus": "regulator",
                    "jurisdiction": slug,
                    "act_id": s["act_id"],
                    "title": s.get("title") or "",
                    "sec_num": str(s.get("sec_num") or ""),
                    "path": out_path_str,
                    "loc_idx": loc_idx,
                    "lean_decl": lean_decl,
                    "lean_mod": lean_mod,
                    **fields,
                    "binding": is_binding,
                }
                fo.write(json.dumps(rec, ensure_ascii=False) + "\n")
                sec_emitted += 1
                stats["norms_extracted"] += 1
                if is_binding:
                    stats["binding_norms"] += 1
                else:
                    stats["advisory_norms"] += 1
                kind_counts[rec["kind"]] += 1
                if rec["has_proviso"]:
                    stats["norms_with_proviso"] += 1
                if rec["has_non_obstante"]:
                    stats["norms_with_non_obstante"] += 1

            # Fallback to section root ("", None) if section is in-force & non-empty
            # but all subdivision chunks were skipped (e.g. short or non-in-force subs)
            if sec_emitted == 0:
                fields = build_norm_fields(
                    sub_text=full_norm,
                    full_norm_text=full_norm,
                    sec_type=s.get("section_type") or "section",
                    prov_type=s.get("provision_type") or "general",
                    sec_heading=s.get("sec_heading") or "",
                    defined_terms=s.get("defined_terms") or [],
                )
                rec = {
                    "id": sid,
                    "corpus": "regulator",
                    "jurisdiction": slug,
                    "act_id": s["act_id"],
                    "title": s.get("title") or "",
                    "sec_num": str(s.get("sec_num") or ""),
                    "path": "",
                    "loc_idx": None,
                    "lean_decl": lean_decl,
                    "lean_mod": lean_mod,
                    **fields,
                    "binding": is_binding,
                }
                fo.write(json.dumps(rec, ensure_ascii=False) + "\n")
                sec_emitted = 1
                stats["norms_extracted"] += 1
                stats["fallback_root_norms"] += 1
                if is_binding:
                    stats["binding_norms"] += 1
                else:
                    stats["advisory_norms"] += 1
                kind_counts[rec["kind"]] += 1
                if rec["has_proviso"]:
                    stats["norms_with_proviso"] += 1
                if rec["has_non_obstante"]:
                    stats["norms_with_non_obstante"] += 1

            stats["sections_covered"] += 1

    return {
        "binding": is_binding,
        "sections_covered": stats["sections_covered"],
        "norms_extracted": stats["norms_extracted"],
        "binding_norms": stats["binding_norms"],
        "advisory_norms": stats["advisory_norms"],
        "fallback_root_norms": stats["fallback_root_norms"],
        "skipped_not_in_force": stats["skipped_not_in_force"],
        "skipped_empty_or_footnote": stats["skipped_empty_or_footnote"],
        "skipped_too_short": stats["skipped_too_short"],
        "norms_with_proviso": stats["norms_with_proviso"],
        "norms_with_non_obstante": stats["norms_with_non_obstante"],
        "by_nkind": dict(kind_counts.most_common()),
    }


def verify_outputs(
    repo_root: Path,
    out_dir: Path,
    const_lean_secs: dict[str, dict],
    regs_index: dict[str, dict],
) -> dict:
    """Independently verify 100% Lean Sec & Loc validity across all emitted JSONL files."""
    # Map lean_decl -> Sec metadata for Constitution
    const_by_decl = {v["lean_decl"]: v for v in const_lean_secs.values()}
    # Map lean_decl -> Sec metadata for Regulators
    regs_by_decl = {v["name"]: v for v in regs_index.values()}

    checked = 0
    errors = 0
    required_keys = {
        "id",
        "corpus",
        "jurisdiction",
        "act_id",
        "title",
        "sec_num",
        "path",
        "loc_idx",
        "lean_decl",
        "lean_mod",
        "kind",
        "who",
        "what",
        "quote",
        "has_proviso",
        "has_non_obstante",
        "binding",
    }

    # Verify Constitution
    const_ids: set[str] = set()
    for ln in (out_dir / "const_rules.jsonl").open(encoding="utf-8"):
        r = json.loads(ln)
        checked += 1
        if set(r.keys()) != required_keys:
            errors += 1
            continue
        if r["id"] in const_ids or r["corpus"] != "const" or r["binding"] is not True:
            errors += 1
            continue
        const_ids.add(r["id"])
        sec = const_by_decl.get(r["lean_decl"])
        if not sec or sec["lean_mod"] != r["lean_mod"] or sec["status"] != "in-force":
            errors += 1
            continue
        if r["loc_idx"] is None:
            if r["path"] != "":
                errors += 1
        else:
            subs = sec["subs"]
            idx = r["loc_idx"]
            if not (0 <= idx < len(subs)) or subs[idx] != [r["path"], "in-force"]:
                errors += 1

    # Verify all 12 Regulators
    for slug in REGULATOR_SLUGS:
        expected_binding = slug not in ADVISORY_REGULATORS
        fp = out_dir / "regulators" / f"{slug}_rules.jsonl"
        reg_ids: set[str] = set()
        for ln in fp.open(encoding="utf-8"):
            r = json.loads(ln)
            checked += 1
            if set(r.keys()) != required_keys:
                errors += 1
                continue
            if (
                r["id"] in reg_ids
                or r["corpus"] != "regulator"
                or r["jurisdiction"] != slug
                or r["binding"] is not expected_binding
            ):
                errors += 1
                continue
            reg_ids.add(r["id"])
            sec = regs_by_decl.get(r["lean_decl"])
            if not sec or sec["mod"] != r["lean_mod"] or sec["status"] != "in-force":
                errors += 1
                continue
            if r["loc_idx"] is None:
                if r["path"] != "":
                    errors += 1
            else:
                subs = sec["subs"]
                idx = r["loc_idx"]
                if not (0 <= idx < len(subs)) or subs[idx] != [r["path"], "in-force"]:
                    errors += 1

    return {"records_checked": checked, "verification_errors": errors}


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Extract verified Hohfeldian norms across Constitution of India + all 12 Central Regulators."
    )
    ap.add_argument("--repo-root", default=str(REPO_ROOT))
    ap.add_argument("--out-dir", default=str(REPO_ROOT / "build/rules"))
    args = ap.parse_args()

    t0 = time.time()
    repo_root = Path(args.repo_root)
    out_dir = Path(args.out_dir)
    reg_out_dir = out_dir / "regulators"
    reg_out_dir.mkdir(parents=True, exist_ok=True)

    print("[extract_regs_const_norms] Parsing IndianLaw/Const/*.lean ...", flush=True)
    const_lean_secs = parse_const_lean_secs(repo_root)
    print(f"[extract_regs_const_norms] Parsed {len(const_lean_secs)} Constitution Lean Sec defs.", flush=True)

    print("[extract_regs_const_norms] Extracting Constitution of India ...", flush=True)
    const_summary = extract_constitution(repo_root, out_dir / "const_rules.jsonl", const_lean_secs)
    print(
        f"[extract_regs_const_norms] Constitution: {const_summary['sections_covered']} sections "
        f"(1 preamble + {const_summary['articles_covered']} articles + {const_summary['schedules_covered']} schedules) -> "
        f"{const_summary['norms_extracted']} norms.",
        flush=True,
    )

    print("[extract_regs_const_norms] Loading build/lean_meta/regs_index.json ...", flush=True)
    regs_index = json.loads((repo_root / "build/lean_meta/regs_index.json").read_text(encoding="utf-8"))

    reg_summaries: dict[str, dict] = {}
    total_by_nkind: Counter = Counter(const_summary["by_nkind"])
    binding_by_nkind: Counter = Counter(const_summary["by_nkind"])
    advisory_by_nkind: Counter = Counter()

    for slug in REGULATOR_SLUGS:
        corpus_path = repo_root / "build/corpus/regulators" / f"{slug}_secs.jsonl"
        out_path = reg_out_dir / f"{slug}_rules.jsonl"
        rs = extract_regulator(slug, corpus_path, out_path, regs_index)
        reg_summaries[slug] = rs
        total_by_nkind.update(rs["by_nkind"])
        if rs["binding"]:
            binding_by_nkind.update(rs["by_nkind"])
        else:
            advisory_by_nkind.update(rs["by_nkind"])
        tag = "BINDING " if rs["binding"] else "ADVISORY"
        print(
            f"[extract_regs_const_norms] {slug:15s} [{tag}]: "
            f"{rs['sections_covered']:6d} secs -> {rs['norms_extracted']:7d} norms",
            flush=True,
        )

    print("[extract_regs_const_norms] Verifying 100% Lean Sec & Loc validity ...", flush=True)
    verif = verify_outputs(repo_root, out_dir, const_lean_secs, regs_index)
    print(
        f"[extract_regs_const_norms] Verified {verif['records_checked']} records, "
        f"{verif['verification_errors']} errors.",
        flush=True,
    )
    assert verif["verification_errors"] == 0, f"Verification failed with {verif['verification_errors']} errors!"

    reg_total_secs = sum(r["sections_covered"] for r in reg_summaries.values())
    reg_total_norms = sum(r["norms_extracted"] for r in reg_summaries.values())
    reg_binding_norms = sum(r["binding_norms"] for r in reg_summaries.values())
    reg_advisory_norms = sum(r["advisory_norms"] for r in reg_summaries.values())

    grand_total_norms = const_summary["norms_extracted"] + reg_total_norms
    grand_binding_norms = const_summary["binding_norms"] + reg_binding_norms
    grand_advisory_norms = reg_advisory_norms

    summary = {
        "elapsed_seconds": round(time.time() - t0, 2),
        "totals": {
            "total_sections_covered": const_summary["sections_covered"] + reg_total_secs,
            "total_norms": grand_total_norms,
            "binding_norms": grand_binding_norms,
            "advisory_norms": grand_advisory_norms,
            "constitution_norms": const_summary["norms_extracted"],
            "regulators_total_norms": reg_total_norms,
            "regulators_binding_norms": reg_binding_norms,
            "regulators_advisory_norms": reg_advisory_norms,
        },
        "verification": verif,
        "by_nkind_all": dict(total_by_nkind.most_common()),
        "by_nkind_binding": dict(binding_by_nkind.most_common()),
        "by_nkind_advisory": dict(advisory_by_nkind.most_common()),
        "constitution": const_summary,
        "regulators": reg_summaries,
    }

    summary_path = out_dir / "regs_const_summary.json"
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[extract_regs_const_norms] Wrote {summary_path} in {summary['elapsed_seconds']}s.", flush=True)


if __name__ == "__main__":
    main()
