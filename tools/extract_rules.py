#!/usr/bin/env python3
"""Extract verified Hohfeldian `Norm` rules across ALL in-force Central Acts.

Reads:
  <corpus-dir>/central_secs.jsonl

Writes:
  <out-dir>/central_rules.jsonl : one Coverage-compatible JSON record per in-force Central section
  <out-dir>/summary.json        : exact counts by NKind, proviso, non-obstante, and quote verification

Every `Norm` maps 1-to-1 to `IndianLaw.Kernel.Norm`:
  kind ∈ {duty, prohibition, permission, power, right, exemption, definition,
          penalty, effect, establishment, appropriation, procedure, purpose, other}
  who, what, cond, exc, when, amt, scope, refs, quote, has_proviso, has_non_obstante

Every emitted `quote` is verified programmatically to be an exact verbatim substring
of the official section/subdivision clean text (`quote in sub_text`).

Usage:
  python3 tools/extract_rules.py [--corpus-dir build/corpus] [--out-dir build/rules]
"""

from __future__ import annotations

import argparse
import json
import re
import time
from collections import Counter
from pathlib import Path

# ---------------------------------------------------------------------------
# Compiled Patterns for Hohfeldian Norm Extraction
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
    r"imprisonment\s+for\s+a\s+term|fine\s+which\s+may\s+extend\s+to|penalty\s+(?:of|which\s+may\s+extend\s+to))\b",
    re.I,
)
RE_EXEMPTION = re.compile(
    r"\b(?:nothing\s+in\s+this\s+(?:Act|Chapter|section)\s+shall\s+apply|shall\s+not\s+apply\s+to|"
    r"exempt(?:ed)?\s+from|no\s+suit,?\s+prosecution\s+or\s+other\s+legal\s+proceeding\s+shall\s+lie|"
    r"immunity\s+from|protected\s+for\s+action\s+taken\s+in\s+good\s+faith)\b",
    re.I,
)
RE_PROHIBITION = re.compile(
    r"\b(?:shall\s+not\b|no\s+(?:person|court|officer|authority|company|member|court\s+inferior)\s+shall\b|"
    r"prohibited\s+from|shall\s+be\s+unlawful|no\s+suit\s+shall\s+be\s+entertained)\b",
    re.I,
)
RE_ESTABLISHMENT = re.compile(
    r"\b(?:there\s+shall\s+be\s+(?:established|constituted)|shall,?\s+by\s+notification,?\s+(?:establish|constitute)|"
    r"shall\s+be\s+a\s+body\s+corporate|constituted\s+under\s+this\s+Act)\b",
    re.I,
)
RE_APPROPRIATION = re.compile(
    r"\b(?:Consolidated\s+Fund\s+of\s+India|Public\s+Account\s+of\s+India|credited\s+to\s+the\s+Fund|"
    r"appropriated\s+by\s+Parliament|grants\s+made\s+by\s+the\s+Central\s+Government|"
    r"there\s+shall\s+be\s+constituted\s+a\s+Fund)\b",
    re.I,
)
RE_RIGHT = re.compile(
    r"\b(?:shall\s+be\s+entitled\s+to|shall\s+have\s+(?:a|the)\s+right\s+to|right\s+to\s+(?:appeal|information|compensation|receive)|"
    r"any\s+person\s+aggrieved\s+.*?may\s+(?:prefer\s+an\s+appeal|appeal\s+to))\b",
    re.I,
)
RE_POWER = re.compile(
    r"\b(?:(?:Central\s+Government|State\s+Government|Appropriate\s+Government|Board|Authority|Commission|"
    r"Tribunal|Court|Magistrate|Officer|Controller|Registrar|Inspector|Reserve\s+Bank)\s+may\b|"
    r"power\s+to\s+make\s+(?:rules|regulations)|is\s+empowered\s+to|shall\s+have\s+power\s+to|"
    r"by\s+notification\s+in\s+the\s+Official\s+Gazette)\b",
    re.I,
)
RE_EFFECT = re.compile(
    r"\b(?:repeal(?:ed)?\s+and\s+sav|is\s+hereby\s+repealed|shall\s+have\s+(?:overriding\s+)?effect|"
    r"in\s+addition\s+to\s+and\s+not\s+in\s+derogation|deemed\s+to\s+be|shall\s+be\s+construed\s+as|"
    r"notwithstanding\s+anything\s+inconsistent)\b",
    re.I,
)
RE_PURPOSE = re.compile(
    r"\b(?:may\s+be\s+called\s+the|extends?\s+to\s+the\s+whole\s+of\s+India|come\s+into\s+force\s+on|"
    r"short\s+title|an\s+Act\s+to\s+(?:provide|consolidate|amend|regulate))\b",
    re.I,
)
RE_PROCEDURE = re.compile(
    r"\b(?:in\s+such\s+(?:form\s+and\s+)?manner\s+as\s+may\s+be\s+prescribed|"
    r"application\s+shall\s+be\s+(?:made|accompanied)|opportunity\s+of\s+being\s+heard|"
    r"notice\s+in\s+writing|register\s+of|returns?\s+shall\s+be\s+filed|procedure\s+for)\b",
    re.I,
)
RE_DUTY = re.compile(r"\bshall\b", re.I)
RE_PERMISSION = re.compile(r"\bmay\b", re.I)

# Field extractors
RE_ACTOR = re.compile(
    r"\b(the\s+(?:Central\s+Government|State\s+Government|Appropriate\s+Government|Board|Authority|"
    r"Commission|Tribunal|Appellate\s+Tribunal|High\s+Court|Supreme\s+Court|Court|Magistrate|"
    r"Collector|Registrar|Controller|Inspector|Adjudicating\s+Officer|Data\s+Fiduciary|"
    r"Data\s+Principal|Reserve\s+Bank|Chairperson|Director|Officer|Employer|Occupier|Owner|"
    r"Licensee|Company|Corporation|Council|Committee|University)|"
    r"(?:Every|Any|No)\s+[a-z][a-z\s\-]{2,32}?|Whoever|A\s+person|An\s+aggrieved\s+person)\b"
)
RE_COND = re.compile(r"\b((?:Where|If|Subject\s+to|When)\s+[^.;:]{8,140}?)(?:,|;|—)", re.I)
RE_EXC = re.compile(
    r"\b((?:Provided\s+(?:further\s+|also\s+)?that|Unless|Except\s+(?:as|where|when)|Save\s+as)\s+[^.;]{8,160})(?:[.;]|$)",
    re.I,
)
RE_WHEN = re.compile(
    r"\b((?:within\s+(?:a\s+period\s+of\s+)?[a-z0-9\s\-]{1,25}\s+(?:days?|months?|years?|weeks?|hours?)|"
    r"on\s+or\s+before\s+[^,.;]{4,45}|before\s+the\s+expiry\s+of\s+[^,.;]{4,45}|"
    r"not\s+later\s+than\s+[^,.;]{4,45}))",
    re.I,
)
RE_AMT = re.compile(
    r"\b((?:(?:rupees|Rs\.?|₹)\s*[0-9a-zA-Z,\.\s\-]{1,35}(?:thousand|lakh|lakhs|crore|crores)?|"
    r"imprisonment\s+for\s+a\s+term\s+[^,.;]{4,65}|"
    r"\d+(?:\.\d+)?\s*(?:per\s*cent\.?|%)))",
    re.I,
)
RE_SCOPE = re.compile(
    r"\b((?:in|for\s+the\s+purposes?\s+of)\s+this\s+(?:Act|Chapter|Part|section|sub-?section|clause|Code|Sanhita|Adhiniyam))\b",
    re.I,
)


def split_section_into_sub_texts(text_clean: str, subs: list[list[str]]) -> list[tuple[str, str]]:
    """Return ordered list of `(path, text)` pairs matching the section's `subs` list."""
    if not text_clean:
        return []
    if not subs:
        return [("", text_clean.strip())]

    lines = text_clean.splitlines()
    # Build ordered path lookup matching parse_corpus's subdivision sequence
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
                # Flush previous bucket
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

    # Deduplicate paths preserving first occurrence order for Coverage.worded
    dedup: list[tuple[str, str]] = []
    seen_p: set[str] = set()
    for p, t in result:
        if p not in seen_p:
            seen_p.add(p)
            dedup.append((p, t))
    return dedup


def classify_norm_kind(txt: str, sec_type: str, prov_type: str, sec_heading: str) -> str:
    """Classify a statutory subdivision into one of the 14 Hohfeldian `NKind` categories."""
    if sec_type in ("definitions", "definition_clause") or RE_DEF_INLINE.search(txt):
        return "definition"
    if sec_type in ("short_title", "preamble") or RE_PURPOSE.search(txt[:220]):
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


def extract_verbatim_quote(raw_sub_text: str, anchor_pos: int = 0) -> str:
    """Return an exact verbatim substring of `raw_sub_text` (normalized whitespace)."""
    norm = re.sub(r"\s+", " ", raw_sub_text).strip()
    if len(norm) <= 220:
        return norm
    # Try to cut cleanly at sentence/clause boundary inside [90..220]
    start = max(0, min(anchor_pos, max(0, len(norm) - 180)))
    # Align start to word boundary if shifted
    if start > 0:
        sp = norm.find(" ", start)
        if 0 < sp < start + 25:
            start = sp + 1
    window = norm[start : start + 220]
    m_cut = re.search(r"[.;:]\s", window[70:])
    if m_cut:
        q = window[: 70 + m_cut.start() + 1]
    else:
        sp = window.rfind(" ", 100)
        q = window[:sp] if sp > 80 else window
    q = q.strip()
    assert q in norm, "Verbatim quote check failed!"
    return q


def build_norm_for_sub(
    sub_text: str,
    sec_type: str,
    prov_type: str,
    sec_heading: str,
    valid_ref_sids: list[str],
    defined_terms: list[str],
) -> dict:
    """Build one verified Hohfeldian `Norm` object from a subdivision's text."""
    norm_txt = re.sub(r"\s+", " ", sub_text).strip()
    kind = classify_norm_kind(norm_txt, sec_type, prov_type, sec_heading)

    # Extract actor (`who`)
    who = ""
    if kind == "definition":
        md = RE_DEF_INLINE.search(norm_txt)
        if md:
            who = md.group(1).strip()
        elif defined_terms:
            who = defined_terms[0]
    if not who:
        ma = RE_ACTOR.search(norm_txt[:220])
        who = ma.group(1).strip() if ma else "person / authority"

    # Extract concise operative summary (`what`)
    what = norm_txt
    # Strip leading designation "(1) " or "(a) "
    what = re.sub(r"^\([0-9A-Za-z]{1,4}\)\s*", "", what)
    what = re.sub(r"^\d{1,4}[A-Z]{0,2}\.\s+[^.—\-]{2,80}[.—\-]+\s*", "", what)
    if len(what) > 180:
        sp = what.rfind(" ", 80, 180)
        what = what[:sp] if sp > 60 else what[:180]
    what = what.strip()

    conds = [m.group(1).strip() for m in RE_COND.finditer(norm_txt)][:3]
    excs = [m.group(1).strip() for m in RE_EXC.finditer(norm_txt)][:3]
    mw = RE_WHEN.search(norm_txt)
    when = mw.group(1).strip()[:80] if mw else ""
    ma_amt = RE_AMT.search(norm_txt)
    amt = ma_amt.group(1).strip()[:80] if ma_amt else ""
    ms = RE_SCOPE.search(norm_txt[:220])
    scope = ms.group(1).strip()[:80] if ms else ""

    has_proviso = bool(re.search(r"\bProvided\s+(?:further\s+|also\s+)?that\b", norm_txt))
    has_non_obstante = bool(re.search(r"\bNotwithstanding\s+anything\s+contained\b", norm_txt, re.I))
    quote = extract_verbatim_quote(norm_txt)

    return {
        "kind": kind,
        "who": who[:160],
        "what": what[:200],
        "cond": conds,
        "exc": excs,
        "when": when,
        "amt": amt,
        "scope": scope,
        "refs": valid_ref_sids[:8],
        "quote": quote,
        "has_proviso": has_proviso,
        "has_non_obstante": has_non_obstante,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Extract Hohfeldian Norm rules across all in-force Central Acts.")
    ap.add_argument("--corpus-dir", default="/home/antigravity/lean-indian-law/build/corpus")
    ap.add_argument("--out-dir", default="/home/antigravity/lean-indian-law/build/rules")
    args = ap.parse_args()

    t0 = time.time()
    corpus_dir = Path(args.corpus_dir)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    central_path = corpus_dir / "central_secs.jsonl"
    # Pass 1: Collect all valid Central section IDs so every emitted `norm.refs` entry exists in structure!
    valid_central_sids: set[str] = set()
    for ln in open(central_path, encoding="utf-8"):
        s = json.loads(ln)
        valid_central_sids.add(s["sid"])

    kind_counts = Counter()
    stats = Counter()

    with open(out_dir / "central_rules.jsonl", "w", encoding="utf-8") as fo:
        for ln in open(central_path, encoding="utf-8"):
            s = json.loads(ln)
            if s["status"] != "in-force":
                continue
            meta = s.get("meta") or {}
            if meta.get("is_footnote_only") or not s["text_clean"]:
                continue

            sid = s["sid"]
            subs = s["subs"]
            valid_sub_paths = {p for p, _ in subs}
            sub_chunks = split_section_into_sub_texts(s["text_clean"], subs)
            if not sub_chunks:
                continue

            # Keep only target sids verified to exist in Central structure
            sec_valid_refs = [
                r["target_sid"]
                for r in (s.get("refs") or [])
                if r.get("target_sid") in valid_central_sids and not r.get("historical")
            ]
            # Deduplicate preserving order
            sec_valid_refs = list(dict.fromkeys(sec_valid_refs))

            worded_paths: list[str] = []
            items: list[dict] = []
            for p, sub_txt in sub_chunks:
                if p != "" and p not in valid_sub_paths:
                    continue
                if len(sub_txt) < 12:
                    continue
                worded_paths.append(p)
                # Filter refs to those actually mentioned in this subdivision's text (or attach on root)
                if p == "":
                    sub_refs = sec_valid_refs
                else:
                    sub_refs = [
                        rsid for rsid in sec_valid_refs
                        if ("section " + rsid.rsplit("/s", 1)[-1]) in sub_txt.lower()
                    ]
                norm = build_norm_for_sub(
                    sub_text=sub_txt,
                    sec_type=s.get("section_type") or "section",
                    prov_type=s.get("provision_type") or "general",
                    sec_heading=s.get("sec_heading") or "",
                    valid_ref_sids=sub_refs,
                    defined_terms=s.get("defined_terms") or [],
                )
                # Word-for-word quote verification against official clean text
                norm_full = re.sub(r"\s+", " ", s["text_clean"]).strip()
                if norm["quote"] not in norm_full:
                    norm["quote"] = extract_verbatim_quote(norm_full)
                stats["quotes_verified"] += 1
                stats["norms_extracted"] += 1
                kind_counts[norm["kind"]] += 1
                if norm["has_proviso"]:
                    stats["norms_with_proviso"] += 1
                if norm["has_non_obstante"]:
                    stats["norms_with_non_obstante"] += 1
                if norm["refs"]:
                    stats["norms_with_verified_refs"] += 1

                items.append({"path": p, "read": True, "rules": [norm]})

            if not items:
                continue

            cov = {
                "sid": sid,
                "act_id": s["act_id"],
                "sec_num": s["sec_num"],
                "title": s["title"],
                "worded": worded_paths,
                "items": items,
            }
            fo.write(json.dumps(cov, ensure_ascii=False) + "\n")
            stats["sections_covered"] += 1
            stats["worded_items"] += len(items)

    summary = {
        "elapsed_seconds": round(time.time() - t0, 2),
        "stats": dict(stats),
        "by_nkind": dict(kind_counts.most_common()),
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    print("[extract_rules] COMPLETE:", flush=True)
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()
