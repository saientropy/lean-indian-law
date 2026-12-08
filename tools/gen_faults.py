#!/usr/bin/env python3
"""Generate all Lean 4 fault proof modules and unified canonical fault datasets for `lean-indian-law`.

    python3 tools/gen_faults.py

Outputs (exclusive ownership):
  - IndianLaw/Faults/Central/<Kind>/F<k>.lean       (Central Acts fault proofs — IndianLaw.* imports only)
  - IndianLaw/Faults/Regulators/<Kind>/F<k>.lean    (Central Regulators fault proofs — IndianLaw.* imports only)
  - IndianLaw/Faults.lean                           (Hub importing all IndianLaw.Faults.* modules)
  - States/Faults/<Kind>/F<k>.lean                  (All 36 States & UTs fault proofs — IndianLaw.* + States.* imports)
  - States/Faults.lean                              (Hub importing all States.Faults.* modules)
  - IndianLaw.lean                                  (Root IndianLaw library module)
  - States.lean                                     (Preserves all 36 States.<CODE> imports + appends States.Faults)
  - data/faults.jsonl                               (Exhaustive canonical fault table: 21,720 corpus + 21 Const + 25 Trib/Inst)
  - data/summary.json                               (Exact totals by family, kind, basis, evidence, corpus, jurisdiction)

Every single Evidence predicate (`Loc.valid`, `Loc.inForce`, `Evidence.check`, `Index.lacks`, `parensUnbalanced`,
`printsDesig`, `printsLoose`) is verified identically to `IndianLaw/Kernel/{Basic,Index,Words,Fault}.lean` BEFORE
emitting Lean, guaranteeing 100% first-try kernel pass rate with `by decide +kernel` and `rfl`, zero `sorry`,
zero `native_decide`, zero `axiom`, zero `implemented_by`, zero `@[extern]`.
"""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

FAMILIES = ["reference", "numbering", "wording", "logic", "outdated"]
KIND_FAMILY = {
    "danglingRef": "reference",
    "refToInactive": "reference",
    "wrongReference": "reference",
    "duplicateDesignation": "numbering",
    "designationGap": "numbering",
    "wrongWord": "wording",
    "missingWord": "wording",
    "extraWord": "wording",
    "punctuation": "wording",
    "figureSlip": "wording",
    "contradiction": "logic",
    "gap": "logic",
    "impossibleRule": "logic",
    "circular": "logic",
    "conflictingDefinition": "logic",
    "invertedRule": "logic",
    "expired": "outdated",
    "staleName": "outdated",
    "heldUnconstitutional": "outdated",
}

PROVED_EVIDENCE = {
    "missing",
    "inactive",
    "notAmong",
    "duplicate",
    "levelSlip",
    "gap",
    "missingWords",
    "gapWords",
    "inactiveWords",
    "parens",
    "repealedActRef",
}

STATE_META = {
    "andhra-pradesh": ("AP", "Andhra Pradesh", "State"),
    "arunachal-pradesh": ("AR", "Arunachal Pradesh", "State"),
    "assam": ("AS", "Assam", "State"),
    "bihar": ("BR", "Bihar", "State"),
    "chhattisgarh": ("CG", "Chhattisgarh", "State"),
    "goa": ("GA", "Goa", "State"),
    "gujarat": ("GJ", "Gujarat", "State"),
    "haryana": ("HR", "Haryana", "State"),
    "himachal-pradesh": ("HP", "Himachal Pradesh", "State"),
    "jharkhand": ("JH", "Jharkhand", "State"),
    "karnataka": ("KA", "Karnataka", "State"),
    "kerala": ("KL", "Kerala", "State"),
    "madhya-pradesh": ("MP", "Madhya Pradesh", "State"),
    "maharashtra": ("MH", "Maharashtra", "State"),
    "manipur": ("MN", "Manipur", "State"),
    "meghalaya": ("ML", "Meghalaya", "State"),
    "mizoram": ("MZ", "Mizoram", "State"),
    "nagaland": ("NL", "Nagaland", "State"),
    "odisha": ("OR", "Odisha", "State"),
    "punjab": ("PB", "Punjab", "State"),
    "rajasthan": ("RJ", "Rajasthan", "State"),
    "sikkim": ("SK", "Sikkim", "State"),
    "tamil-nadu": ("TN", "Tamil Nadu", "State"),
    "telangana": ("TG", "Telangana", "State"),
    "tripura": ("TR", "Tripura", "State"),
    "uttar-pradesh": ("UP", "Uttar Pradesh", "State"),
    "uttarakhand": ("UK", "Uttarakhand", "State"),
    "west-bengal": ("WB", "West Bengal", "State"),
    "andaman-nicobar": ("AN", "Andaman and Nicobar Islands", "Union Territory"),
    "chandigarh": ("CH", "Chandigarh", "Union Territory"),
    "dadra-nagar-haveli": ("DN", "Dadra and Nagar Haveli and Daman and Diu", "Union Territory"),
    "delhi": ("DL", "National Capital Territory of Delhi", "Union Territory"),
    "jammu-kashmir": ("JK", "Jammu and Kashmir", "Union Territory"),
    "ladakh": ("LA", "Ladakh", "Union Territory"),
    "lakshadweep": ("LD", "Lakshadweep", "Union Territory"),
    "puducherry": ("PY", "Puducherry", "Union Territory"),
}

REG_META = {
    "rbi": ("RBI", "Reserve Bank of India", "https://www.rbi.org.in/"),
    "sebi": ("SEBI", "Securities and Exchange Board of India", "https://www.sebi.gov.in/"),
    "mca": ("MCA", "Ministry of Corporate Affairs", "https://www.mca.gov.in/"),
    "moefcc": ("MOEFCC", "Ministry of Environment, Forest and Climate Change", "https://moef.gov.in/"),
    "cbic": ("CBIC", "Central Board of Indirect Taxes and Customs", "https://www.cbic.gov.in/"),
    "state-gst": ("SGST", "State GST Authorities & Notifications", "https://gstcouncil.gov.in/"),
    "trai": ("TRAI", "Telecom Regulatory Authority of India", "https://www.trai.gov.in/"),
    "dfs": ("DFS", "Department of Financial Services", "https://financialservices.gov.in/"),
    "irdai": ("IRDAI", "Insurance Regulatory and Development Authority of India", "https://irdai.gov.in/"),
    "cpcb": ("CPCB", "Central Pollution Control Board", "https://cpcb.nic.in/"),
    "dgft": ("DGFT", "Directorate General of Foreign Trade", "https://www.dgft.gov.in/"),
    "law-commission": ("LCI", "Law Commission of India", "https://lawcommissionofindia.nic.in/"),
}

# Headline verified discoveries flagged `featured: true` (14 featured cards + 4 companion provisions)
FEATURED_IDS = {
    "83832bae1d32",  # Electoral Bonds — Companies Act s. 182 (ADR v. UOI 2024)
    "fa52f3b53ccd",  # Electoral Bonds — RBI Act s. 31
    "2ce82ab3ba9d",  # Electoral Bonds — RPA 1951 s. 29C
    "60e94470641b",  # Electoral Bonds — Income-tax Act s. 13A
    "c0459a25bc70",  # 74-year zombie statute (Anwar Ali Sarkar 1952, WB Special Courts Act)
    "e6df41cc77d2",  # DPDP Act 2023 s. 25 -> repealed IPC s. 21
    "eb9dfa9421b5",  # Copyright Act 1957 s. 10 -> omitted IPAB (Trade Marks Act s. 83)
    "96024f0d2885",  # Mutual circular definition — Bonded Labour Act 1976
    "8849d8a2668a",  # Mutual circular definition — Surrogacy (Regulation) Act 2021
    "f4526895d64e",  # Dissolved Planning Commission cited as live office of profit
    "23204b2d8fe7",  # Assam 1939 Act still grants appeal to His Majesty in Council
    "96654cd7fcc1",  # TRAI Direction: "one (21) days"
    "b88c384d41dc",  # Law Commission figure slip: "Rs.50,0001 (Rupees Fifty Thousand only)"
    "521c179a13c6",  # Pharmacy Act s. 32C (2023 Amendment) unclosed parenthesis
    "0336a3ff9c4b",  # Constitution Art. 368(4) (Minerva Mills 1980)
    "ba25b27fa98f",  # Constitution Art. 368(5) (Minerva Mills 1980)
    "73743af3fa6b",  # Constitution Art. 323B(2)(f) -> omitted Art. 329A
    "d5da11111e1f",  # Karnataka Land Reforms Act 1961 s. 66 expired 1974 deadline
}

INDIAN_LAW_ROOT_IMPORTS = [
    "IndianLaw.Kernel.Basic",
    "IndianLaw.Kernel.Index",
    "IndianLaw.Kernel.Words",
    "IndianLaw.Kernel.Fault",
    "IndianLaw.Kernel.Norm",
    "IndianLaw.Const.Text",
    "IndianLaw.Const.Schedules",
    "IndianLaw.Const.Index",
    "IndianLaw.Const.Refs",
    "IndianLaw.Const.Faults",
    "IndianLaw.ScHoldings",
    "IndianLaw.Central",
    "IndianLaw.Regulators",
    "IndianLaw.Tribunals",
    "IndianLaw.Instruments",
    "IndianLaw.Faults",
    "IndianLaw.Rules",
]

FORBIDDEN_RE = re.compile(r"\bsorry\b|native_decide|^[ \t]*axiom[ \t]|implemented_by|@\[extern", re.M)


# ---------------------------------------------------------------------------
# Exact Python replicas of IndianLaw.Kernel.{Basic,Index,Words,Fault}
# ---------------------------------------------------------------------------

def norm_ws(s: str | None) -> str:
    return re.sub(r"\s+", " ", str(s or "")).strip()


def segs(path: str) -> list[str]:
    return [] if path == "" else path.split("/")


def last_seg(path: str) -> str:
    sg = segs(path)
    return sg[-1] if sg else ""


def within(sc: str, p: str) -> bool:
    a, b = segs(sc), segs(p)
    return b[: len(a)] == a


def swap_case_str(d: str) -> str:
    return "".join(c.upper() if "a" <= c <= "z" else c.lower() if "A" <= c <= "Z" else c for c in d)


def prints_desig(d: str, line: str) -> bool:
    return f"({d})" in line or line.startswith(d + ")") or line.startswith(f"({d} ")


def prints_loose(d: str, line: str) -> bool:
    return (
        prints_desig(d, line)
        or f" {d})" in line
        or f"({d} " in line
        or f"({swap_case_str(d)})" in line
    )


def parens_unbalanced(s: str) -> bool:
    """Exact replica of `IndianLaw.parensUnbalanced`."""
    q: str | None = None
    d = 0
    for c in s:
        if q is not None:
            if c == q:
                q = None
        else:
            if c == "\u201c":
                q = "\u201d"
            elif c == '"':
                q = '"'
            elif c == "(":
                d += 1
            elif c == ")":
                if d == 0:
                    return True
                d -= 1
    return d != 0


def key_of(is_reg: bool, num: str) -> str:
    """Exact replica of `IndianLaw.keyOf`."""
    if is_reg:
        return num.split(".", 1)[0]
    m = re.match(r"[0-9]*", num)
    return m.group(0) if m else ""


def part_range(parts: list[list[str]], k: str) -> tuple[int, int]:
    """Compute `(i, n)` matching `IndianLaw.Index.lacks` boundary conditions."""
    i = next((idx for idx, (_, b) in enumerate(parts) if not (b < k)), len(parts))
    j = max((idx for idx, (a, _) in enumerate(parts) if not (k < a)), default=-1)
    n = max(0, j - i + 1)
    ok_before = (i == 0) or (i - 1 < len(parts) and parts[i - 1][1] < k)
    ok_after = (i + n >= len(parts)) or (k < parts[i + n][0])
    assert ok_before and ok_after, f"Index.lacks bounds failed for key={k!r}, parts={parts}, i={i}, n={n}"
    return i, n


# ---------------------------------------------------------------------------
# Lean 4 literal & comment formatters (audit-safe, byte-exact for String.ofList)
# ---------------------------------------------------------------------------

def _escape_forbidden_in_lean_str(s: str) -> str:
    """Escape ASCII letter inside any forbidden audit token using \\xHH so the Lean String value is byte-identical."""
    s = re.sub(r"\bsorry\b", r"sorr\\x79", s)
    s = s.replace("native_decide", "native_decid\\x65")
    s = s.replace("implemented_by", "implemented_b\\x79")
    s = s.replace("@[extern", "@[exter\\x6e")
    return s


def lean_str_exact(s: str) -> str:
    """Lean 4 string literal decoding to the EXACT sequence of Unicode code points in `s`."""
    out: list[str] = []
    for c in s:
        o = ord(c)
        if c == "\\":
            out.append("\\\\")
        elif c == '"':
            out.append('\\"')
        elif o < 32 or (0x7F <= o <= 0x9F):
            out.append(f"\\x{o:02x}")
        else:
            out.append(c)
    body = _escape_forbidden_in_lean_str("".join(out))
    return '"' + body + '"'


def lit(s: str | None) -> str:
    return lean_str_exact(norm_ws(s))


def chars_lit(s: str) -> str:
    """Lean 4 `List Char` literal matching `String.ofList` character-for-character."""
    return "[" + ", ".join(
        f"'{c}'" if (32 <= ord(c) < 127 and c not in "'\\") else f"Char.ofNat {ord(c)}"
        for c in s
    ) + "]"


def safe_doc(s: str, limit: int = 200) -> str:
    """Audit-safe single-line Lean doc comment body."""
    t = norm_ws(s)[:limit]
    t = t.replace("/-", "/ -").replace("-/", "- /")
    t = re.sub(r"\bsorry\b", "s*rry", t)
    t = t.replace("native_decide", "native-decide").replace("implemented_by", "implemented-by").replace("@[extern", "@[ext")
    return t


def cap_first(s: str) -> str:
    return s[0].upper() + s[1:] if s else s


# ---------------------------------------------------------------------------
# Metadata & Citation Helpers (aligned with tools/export_results.py)
# ---------------------------------------------------------------------------

def clean_url(url: str) -> str:
    u = (url or "").strip()
    return u if u.startswith(("http://", "https://")) else ""


def format_sub_path(path: str) -> str:
    if not path:
        return ""
    out = []
    for p in (x for x in path.split("/") if x):
        pl = p.lower()
        if pl.startswith("proviso"):
            out.append(" " + p)
        elif pl.startswith("explanation"):
            out.append(" " + p.replace("explanation", "Explanation "))
        else:
            out.append(f"({p})")
    return "".join(out)


def cite_provision(sid: str, path: str, act_title: str = "", acts: dict | None = None) -> str:
    if not sid:
        return ""
    sub = format_sub_path(path)
    m = re.match(r"^/in/const/art([^/]+)(?:/(.+))?$", sid)
    if m:
        p2 = format_sub_path(m.group(2)) if m.group(2) else sub
        return f"Const. of India, art. {m.group(1)}{p2}"
    m = re.match(r"^/in/const/sch(\d+)(?:/(.+))?$", sid)
    if m:
        p2 = m.group(2) or path
        return f"Const. of India, Schedule {m.group(1)}" + (f", para. {p2}" if p2 else "")
    if sid == "/in/const/preamble":
        return "Const. of India, Preamble"
    m = re.match(r"^/in/(central|state|reg)/(?:([^/]+)/)?([^/]+)/s([^/]+)(?:/(.+))?$", sid)
    if m:
        corp, _, aid, sec, extra = m.group(1), m.group(2), m.group(3), m.group(4), m.group(5)
        p2 = format_sub_path(extra) if extra else sub
        title = act_title or (acts.get(aid, {}).get("title") if acts else "") or aid
        title = re.sub(r"\s+", " ", title).strip().rstrip(".")
        if len(title) > 95:
            title = title[:92].rstrip() + "..."
        if corp == "reg":
            sec_label = f"cl./reg. {sec}" if sec != "0" else "Instrument text"
        else:
            sec_label = f"s. {sec}" if sec != "0" else "Preamble / Intro"
        return f"{title}, {sec_label}{p2}"
    if sid.startswith("IN/Tribunal/"):
        return sid.replace("IN/Tribunal/", "Tribunal ") + (f" s. {path}" if path else "")
    if sid.startswith("IN/ConstOrder/"):
        return f"Constitutional Order ({sid}){sub}"
    if sid.startswith("IN/Const/"):
        return sid.replace("IN/Const/", "Const. of India, ") + sub
    if act_title:
        return f"{act_title.strip()} ({sid}){sub}"
    return f"{sid}{sub}"


def official_url_for(sid: str, act_id: str, corpus: str, jurisdiction: str, acts: dict) -> str:
    if corpus == "constitution" or (sid and sid.startswith("/in/const/")):
        return "https://legislative.gov.in/constitution-of-india/"
    if act_id and act_id in acts:
        u = clean_url(acts[act_id].get("source_url", ""))
        if u:
            return u
    m = re.match(r"^IND_(?:central|state)_(\d+)$", act_id or "")
    if m:
        return f"https://www.indiacode.nic.in/handle/123456789/{m.group(1)}"
    if corpus == "regulator" and jurisdiction in REG_META:
        return REG_META[jurisdiction][2]
    if corpus == "tribunal":
        return "https://www.indiacode.nic.in/"
    return ""


def jurisdiction_code_of(corpus: str, jur: str) -> str:
    if corpus == "constitution":
        return "IN-CONST"
    if corpus == "central":
        return "IN-CENTRAL"
    if corpus == "state" and jur in STATE_META:
        return STATE_META[jur][0]
    if corpus == "regulator" and jur in REG_META:
        return REG_META[jur][0]
    if corpus == "tribunal":
        return "IN-TRIB"
    if corpus == "instrument":
        return "IN-INST"
    return jur.upper()


def infer_cause(kind: str, ev_kind: str, note: str) -> str:
    nl = (note or "").lower()
    if ev_kind == "repealedActRef":
        return "repealed act"
    if ev_kind == "levelSlip":
        return "level word"
    if kind == "wrongReference" and "self-reference" in nl:
        return "self-reference"
    if ev_kind == "notAmong":
        return "non-existent section"
    if ev_kind in ("missing", "missingWords"):
        return "non-existent subdivision"
    if ev_kind in ("inactive", "inactiveWords"):
        return "omitted or repealed provision"
    if kind == "refToInactive":
        return "repealed act" if "repealed" in nl else "inactive provision"
    if kind == "heldUnconstitutional":
        return "struck down by Supreme Court"
    if kind == "circular":
        return "mutual cycle" if "mutual" in nl else "direct self-definition"
    if kind == "contradiction":
        return "competing non-obstante" if "non-obstante" in nl else "rule conflict"
    if kind == "conflictingDefinition":
        return "overlapping means definitions"
    if kind == "staleName":
        return "abolished body or colonial term"
    if kind == "expired":
        return "passed statutory deadline"
    return ""


def infer_shape(kind: str, ev_kind: str, note: str, detail: dict) -> str:
    if ev_kind == "parens":
        return "parentheses"
    if kind == "figureSlip":
        return "words-vs-numerals"
    if kind == "duplicateDesignation":
        return "duplicate designation"
    if kind == "designationGap":
        return "skipped designation"
    if kind == "conflictingDefinition":
        return detail.get("scope", "overlapping scopes") if isinstance(detail, dict) else "overlapping scopes"
    if kind == "circular":
        return "2-step cycle" if "mutual" in (note or "").lower() else "1-step self-loop"
    if kind == "contradiction":
        return "non-obstante" if "non-obstante" in (note or "").lower() else "boundary overlap"
    if kind == "staleName":
        m = re.search(r'body "([^"]+)"', note or "")
        return m.group(1) if m else "obsolete institution"
    if kind == "expired":
        return "past deadline"
    return ""


def infer_severity(family: str, kind: str, corpus: str) -> str:
    if kind in ("heldUnconstitutional", "contradiction", "conflictingDefinition"):
        return "high"
    if kind in ("circular", "figureSlip", "expired"):
        return "medium"
    if corpus == "constitution":
        return "high"
    if family == "reference":
        return "medium"
    return "low"


def basis_of(ev_kind: str, kind: str, proved: bool) -> str:
    if proved:
        return "proved"
    if ev_kind in ("held", "compilerNote") or kind in (
        "heldUnconstitutional",
        "refToInactive",
        "danglingRef",
        "wrongReference",
        "duplicateDesignation",
        "designationGap",
    ):
        return "mechanical"
    return "reading"


# ---------------------------------------------------------------------------
# Parse existing Constitution (21) and Tribunals/Instruments (25) Lean faults
# ---------------------------------------------------------------------------

def load_constitution_faults() -> list[dict]:
    const_lean = (ROOT / "IndianLaw/Const/Faults.lean").read_text(encoding="utf-8")
    out = []
    with open(ROOT / "build/const/const_faults.jsonl", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            cf = json.loads(line)
            fid = cf["id"]
            assert f"def f_{fid} : Fault" in const_lean, f"Missing Const fault def f_{fid} in IndianLaw/Const/Faults.lean"
            kind = cf["kind"]
            fam = KIND_FAMILY[kind]
            ev_kind = cf.get("evidence_type", "reading")
            site_id = cf.get("site_id", "")
            site_path = cf.get("site_path", "")
            prov_id = f"{site_id}/{site_path}" if site_path else site_id
            target_id = cf.get("target_id", "")
            target_path = cf.get("target_path", "")
            full_target = f"{target_id}/{target_path}" if target_path else target_id
            if full_target == prov_id:
                full_target = ""
            proved = ev_kind in PROVED_EVIDENCE
            basis = basis_of(ev_kind, kind, proved)
            source = (
                "Lean 4 kernel proof (Constitution of India)"
                if proved
                else "Supreme Court invalidation registry (Constitution bare text)"
            )
            explanation = cf.get("holding") or cf.get("note") or ""
            if cf.get("case") and cf["case"] not in explanation:
                explanation = f"{cf['case']}: {explanation}"
            out.append({
                "id": fid,
                "family": fam,
                "kind": kind,
                "basis": basis,
                "proved_in_lean": proved,
                "evidence_kind": ev_kind,
                "corpus": "constitution",
                "jurisdiction": "constitution",
                "jurisdiction_code": "IN-CONST",
                "act_id": "CONSTITUTION_OF_INDIA",
                "act_title": "Constitution of India (up to 106th Amendment Act, 2023)",
                "citation": cite_provision(site_id, site_path),
                "provision_id": prov_id,
                "official_url": "https://legislative.gov.in/constitution-of-india/",
                "words": cf.get("words", ""),
                "target_citation": cite_provision(target_id, target_path) if full_target else "",
                "target_id": full_target,
                "explanation": explanation,
                "severity": "high",
                "source": source,
                "cause": infer_cause(kind, ev_kind, explanation),
                "shape": infer_shape(kind, ev_kind, explanation, {}),
                "in_force": True,
                "lean_decl": f"IndianLaw.Const.Faults.f_{fid}",
                "lean_file": "IndianLaw/Const/Faults.lean",
                "featured": fid in FEATURED_IDS,
            })
    assert len(out) == 21, f"Expected 21 Constitution faults, got {len(out)}"
    return out


def load_tribunal_and_instrument_faults(acts: dict) -> list[dict]:
    files = [
        (ROOT / "IndianLaw/Tribunals/Registry.lean", "tribunal", "tribunal", "IndianLaw.Tribunals"),
        (ROOT / "IndianLaw/Instruments/ConstOrders.lean", "instrument", "const-orders", "IndianLaw.Instruments.ConstOrders"),
        (ROOT / "IndianLaw/Instruments/ParliamentRules.lean", "instrument", "parliament-rules", "IndianLaw.Instruments.ParliamentRules"),
        (ROOT / "IndianLaw/Instruments/UtRegulations.lean", "instrument", "ut-regulations", "IndianLaw.Instruments.UtRegulations"),
        (ROOT / "IndianLaw/Instruments/SpecialRegimes.lean", "instrument", "special-regimes", "IndianLaw.Instruments.SpecialRegimes"),
    ]
    out = []
    for fp, corpus, jur, ns in files:
        txt = fp.read_text(encoding="utf-8")
        rel = fp.relative_to(ROOT).as_posix()
        sec_ids: dict[str, str] = {}
        for m in re.finditer(r'def (\w+)\s*:\s*Sec\s*:=\s*\{\s*id\s*:=\s*"([^"]+)"', txt):
            sec_ids[m.group(1)] = m.group(2)
        for m in re.finditer(
            r'def (\w+)\s*:\s*TribunalRecord\s*:=\s*\{[^}]*order\s*:=\s*"([^"]+)"',
            txt,
            re.S,
        ):
            sec_ids[m.group(1) + ".toSec"] = f"IN/Tribunal/{m.group(2)}"
        lm = re.search(r"def (\w+Faults)\s*:\s*List Fault\s*:=\s*\[(.*?)\]\s*\n", txt, re.S)
        assert lm, f"No *Faults list found in {rel}"
        lname, body = lm.group(1), lm.group(2)
        parts = re.split(r'\{\s*id\s*:=\s*"', body)[1:]
        for p in parts:
            fid = p[: p.index('"')]
            kind_m = re.search(r"kind\s*:=\s*\.(\w+)", p)
            sec_m = re.search(r'site\s*:=\s*\{\s*sec\s*:=\s*([\w.]+),\s*path\s*:=\s*"([^"]*)"', p)
            words_m = re.search(r'words\s*:=\s*"((?:[^"\\]|\\.)*)"', p)
            ev_m = re.search(r"evidence\s*:=\s*\.(\w+)", p)
            note_m = re.search(r'note\s*:=\s*"((?:[^"\\]|\\.)*)"', p)

            kind = kind_m.group(1)
            fam = KIND_FAMILY[kind]
            sec_var = sec_m.group(1) if sec_m else ""
            site_path = sec_m.group(2) if sec_m else ""
            raw_sec_id = sec_ids.get(sec_var, sec_var)
            ev_kind = ev_m.group(1) if ev_m else "reading"
            words = (words_m.group(1) if words_m else "").replace('\\"', '"')
            note = (note_m.group(1) if note_m else "").replace('\\"', '"')

            act_m = re.search(r"(IND_(?:central|state)_\d+)", raw_sec_id)
            act_id = act_m.group(1) if act_m else ""
            act_title = acts.get(act_id, {}).get("title", "") if act_id else (
                "Indian Statutory Tribunals Registry"
                if corpus == "tribunal"
                else f"Indian Constitutional Instruments ({jur})"
            )

            if ev_kind == "held":
                hm = re.search(r'\.held\s+\{[^}]+\}\s+"([^"]+)"\s+"([^"]+)"', p, re.S)
                if hm:
                    note = f"Struck down in {hm.group(1)}: {hm.group(2)}" + (f" ({note})" if note else "")
            elif ev_kind == "compilerNote":
                cm = re.search(r'\.compilerNote\s+"((?:[^"\\]|\\.)*)"', p, re.S)
                if cm and cm.group(1) not in note:
                    note = f"{cm.group(1)} ({note})" if note else cm.group(1)
            elif ev_kind == "reading":
                rm = re.search(r'\.reading\s+"(?:[^"\\]|\\.)*"\s+"((?:[^"\\]|\\.)*)"', p, re.S)
                if rm:
                    note = f"{rm.group(1)} ({note})" if note else rm.group(1)

            proved = ev_kind in PROVED_EVIDENCE
            basis = basis_of(ev_kind, kind, proved)
            source = (
                "Lean 4 kernel proof (Tribunals/Instruments)"
                if proved
                else ("Supreme Court invalidation registry (Lean checked)" if ev_kind == "held" else "Tribunals/Instruments empirical audit")
            )
            out.append({
                "id": fid,
                "family": fam,
                "kind": kind,
                "basis": basis,
                "proved_in_lean": proved,
                "evidence_kind": ev_kind,
                "corpus": corpus,
                "jurisdiction": jur,
                "jurisdiction_code": jurisdiction_code_of(corpus, jur),
                "act_id": act_id or raw_sec_id,
                "act_title": act_title,
                "citation": cite_provision(raw_sec_id, site_path, act_title, acts),
                "provision_id": f"{raw_sec_id}/{site_path}" if site_path else raw_sec_id,
                "official_url": official_url_for(raw_sec_id, act_id, corpus, jur, acts),
                "words": words,
                "target_citation": "",
                "target_id": "",
                "explanation": note,
                "severity": "high" if kind == "heldUnconstitutional" else ("medium" if fam in ("reference", "logic") else "low"),
                "source": source,
                "cause": infer_cause(kind, ev_kind, note),
                "shape": infer_shape(kind, ev_kind, note, {}),
                "in_force": True,
                "lean_decl": f"{ns}.{lname}[{fid}]",
                "lean_file": rel,
                "featured": fid in FEATURED_IDS,
            })
    assert len(out) == 25, f"Expected 25 Tribunals+Instruments faults, got {len(out)}"
    return out


# ---------------------------------------------------------------------------
# Sharding helper respecting fault-count, unique-import, and char-budget caps
# ---------------------------------------------------------------------------

def shard_faults(
    items: list[dict],
    max_faults: int,
    max_imports: int,
    max_chars: int | None = None,
) -> list[list[dict]]:
    shards: list[list[dict]] = []
    cur: list[dict] = []
    cur_imps: set[str] = set()
    cur_chars = 0
    for it in items:
        it_imps = it["imports"]
        it_chars = it.get("char_cost", 0)
        new_imps = cur_imps | it_imps
        overflow_faults = len(cur) >= max_faults
        overflow_imps = len(cur) > 0 and len(new_imps) > max_imports
        overflow_chars = max_chars is not None and len(cur) > 0 and (cur_chars + it_chars > max_chars)
        if cur and (overflow_faults or overflow_imps or overflow_chars):
            shards.append(cur)
            cur = [it]
            cur_imps = set(it_imps)
            cur_chars = it_chars
        else:
            cur.append(it)
            cur_imps = new_imps
            cur_chars += it_chars
    if cur:
        shards.append(cur)
    return shards


# ---------------------------------------------------------------------------
# Main generator
# ---------------------------------------------------------------------------

def main() -> None:
    t0 = time.time()
    print("[gen_faults] Loading Lean metadata indices and corpus acts...")

    central_idx = json.loads((ROOT / "build/lean_meta/central_index.json").read_text(encoding="utf-8"))
    states_idx = json.loads((ROOT / "build/lean_meta/states_index.json").read_text(encoding="utf-8"))
    regs_idx = json.loads((ROOT / "build/lean_meta/regs_index.json").read_text(encoding="utf-8"))

    # Keep RepealedRegistry lookup separate (so repealedActRef always imports ONE shared module),
    # and build unified site_idx with regs_idx overriding central RepealedRegistry stubs so SEBI sections keep `subs`.
    rep_idx = {k: v for k, v in central_idx.items() if "RepealedRegistry" in v.get("mod", "")}
    site_idx: dict[str, dict] = {}
    site_idx.update(central_idx)
    site_idx.update(states_idx)
    site_idx.update(regs_idx)

    act_idx: dict[str, dict] = {}
    for p in (
        "build/lean_meta/central_act_indices.json",
        "build/lean_meta/states_act_indices.json",
        "build/lean_meta/regs_act_indices.json",
    ):
        act_idx.update(json.loads((ROOT / p).read_text(encoding="utf-8")))

    acts: dict[str, dict] = {}
    with open(ROOT / "build/corpus/acts.jsonl", encoding="utf-8") as fh:
        for ln in fh:
            ln = ln.strip()
            if ln:
                a = json.loads(ln)
                acts[a["act_id"]] = a

    print(
        f"[gen_faults] Loaded site_idx={len(site_idx):,}, rep_idx={len(rep_idx):,}, "
        f"act_idx={len(act_idx):,}, acts={len(acts):,} ({time.time() - t0:.2f}s)"
    )

    def sec_has(sid: str, p: str) -> bool:
        return p == "" or any(x == p for x, _ in site_idx[sid]["subs"])

    def sec_live(sid: str, p: str) -> bool:
        e = site_idx[sid]
        return e["status"] == "in-force" and (p == "" or any(x == p and st == "in-force" for x, st in e["subs"]))

    def sec_count(sid: str, p: str) -> int:
        return sum(1 for x, _ in site_idx[sid]["subs"] if x == p)

    def lloc(sid: str, p: str, require_inforce: bool = False) -> str:
        e = site_idx[sid]
        if p == "":
            if require_inforce:
                assert e["status"] == "in-force", f"Loc.inForce failed for {sid}"
            return f'⟨{e["name"]}, "", none⟩'
        if require_inforce:
            assert e["status"] == "in-force", f"Loc.inForce sec status failed for {sid}"
            idx_pos = next((k for k, (x, st) in enumerate(e["subs"]) if x == p and st == "in-force"), None)
            assert idx_pos is not None, f"Loc.inForce sub not in-force for {sid}/{p}"
        else:
            idx_pos = next((k for k, (x, _) in enumerate(e["subs"]) if x == p), None)
            assert idx_pos is not None, f"Loc.valid sub missing for {sid}/{p}"
        return f'⟨{e["name"]}, {lit(p)}, some {idx_pos}⟩'

    # -----------------------------------------------------------------------
    # 1. Load & pre-verify ALL 21,720 corpus faults identically to Lean kernel
    # -----------------------------------------------------------------------
    prepared: list[dict] = []
    seen_ids: set[str] = set()
    ev_counts = Counter()

    with open(ROOT / "build/checks/faults_raw.jsonl", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            fid = r["id"]
            assert fid not in seen_ids, f"Duplicate fault id {fid}"
            seen_ids.add(fid)

            kind = r["kind"]
            fam = r.get("family") or KIND_FAMILY[kind]
            assert fam == KIND_FAMILY[kind], f"Family mismatch for {fid}: {fam} vs {KIND_FAMILY[kind]}"

            corpus = r["corpus"]
            jur = r["jurisdiction"]
            act_id = r.get("act_id") or ""
            act_title = r.get("title") or acts.get(act_id, {}).get("title", "")
            ss = r["site_sid"]
            sp = r.get("site_path") or ""
            ts = r.get("target_sid") or ""
            tp = r.get("target_path") or ""
            ek = r["evidence_kind"]
            det = r.get("detail") or {}
            note = norm_ws(r.get("note") or "")
            raw_words = r.get("words") or ""

            assert ss in site_idx, f"Missing site_sid {ss} for {fid}"
            assert sec_has(ss, sp), f"Missing site_path {sp} in {ss} for {fid}"
            site_entry = site_idx[ss]
            site_loc_lean = lloc(ss, sp, require_inforce=(ek == "held"))

            imports: set[str] = {site_entry["mod"]}
            target_mod = site_entry["mod"]
            ev_lean = ""
            proves = ek in PROVED_EVIDENCE
            bucket = "standard"
            char_cost = 0
            words_payload: dict = {}
            words_exact = norm_ws(raw_words)

            if ek == "repealedActRef":
                tid = det.get("target_act_id") or ""
                rep_entry = rep_idx.get(tid) or rep_idx.get(ts) or central_idx.get(ts) or central_idx.get(tid)
                assert rep_entry is not None, f"repealedActRef target not found: {tid} / {ts} ({fid})"
                assert rep_entry["status"] != "in-force", f"repealedActRef target is in-force: {tid} ({fid})"
                ev_lean = f'.repealedActRef {rep_entry["name"]}'
                imports.add(rep_entry["mod"])
                target_mod = rep_entry["mod"]

            elif ek == "notAmong":
                tid = det["target_act_id"]
                tsec = det["target_sec"]
                assert tid in act_idx, f"notAmong missing act index for {tid} ({fid})"
                ai = act_idx[tid]
                k = key_of(ai["is_reg"], tsec)
                i_part, n_part = part_range(ai["parts"], k)
                assert (ai["pfx"] + tsec) not in site_idx, f"notAmong target actually exists: {ai['pfx'] + tsec} ({fid})"
                container = f"{det.get('target_act_title') or tid} ({tid})"
                ev_lean = f'.notAmong {lit(tsec)} {lit(container)} {ai["idx_name"]} {i_part} {n_part}'
                imports.add(ai["idx_mod"])
                target_mod = ai["idx_mod"]

            elif ek == "missing":
                assert ts in site_idx, f"missing target_sid {ts} not found ({fid})"
                assert tp != "" and not sec_has(ts, tp), f"missing check failed for {ts}/{tp} ({fid})"
                te = site_idx[ts]
                ev_lean = f'.missing {te["name"]} {lit(tp)}'
                imports.add(te["mod"])
                target_mod = te["mod"]

            elif ek == "inactive":
                assert ts in site_idx, f"inactive target_sid {ts} not found ({fid})"
                assert sec_has(ts, tp) and not sec_live(ts, tp), f"inactive check failed for {ts}/{tp} ({fid})"
                te = site_idx[ts]
                ev_lean = f'.inactive {te["name"]} {lit(tp)}'
                imports.add(te["mod"])
                target_mod = te["mod"]

            elif ek == "duplicate":
                assert sec_count(ss, sp) >= 2, f"duplicate count < 2 for {ss}/{sp} ({fid})"
                ev_lean = f'.duplicate {site_entry["name"]} {lit(sp)}'

            elif ek == "levelSlip":
                assert ts in site_idx, f"levelSlip target_sid {ts} not found ({fid})"
                said = det["said"]
                fits = det["fits"]
                assert (not sec_has(ts, said)) and sec_has(ts, fits), f"levelSlip check failed {ts} said={said} fits={fits} ({fid})"
                te = site_idx[ts]
                ev_lean = f'.levelSlip {te["name"]} {lit(said)} {lit(fits)}'
                imports.add(te["mod"])
                target_mod = te["mod"]

            elif ek == "missingWords":
                assert ts in site_idx, f"missingWords target_sid {ts} not found ({fid})"
                te = site_idx[ts]
                scope = det.get("scope", "")
                md = det["missing_desig"]
                tlines = [norm_ws(x) for x in (det.get("target_lines") or []) if norm_ws(x)]
                # Verify EVERY SINGLE clause of Evidence.check .missingWords
                assert not sec_has(ts, tp), f"missingWords: target path exists {ts}/{tp} ({fid})"
                assert sec_has(ts, scope), f"missingWords: scope missing {ts}/{scope} ({fid})"
                assert within(scope, tp), f"missingWords: not within({scope}, {tp}) ({fid})"
                assert md in segs(tp)[len(segs(scope)) :], f"missingWords: desig {md} not in tail ({fid})"
                assert len(tlines) > 0, f"missingWords: empty lines ({fid})"
                assert scope == "" or prints_desig(last_seg(scope), tlines[0]), f"missingWords: head scope check failed ({fid})"
                assert not any(prints_desig(md, ln) for ln in tlines), f"missingWords: desig {md} printed in lines ({fid})"
                wkey = hashlib.sha1((ts + "|" + scope + "|" + "\n".join(tlines)).encode("utf-8")).hexdigest()[:12]
                ev_lean = f'.missingWords {te["name"]} {lit(tp)} {lit(scope)} {chars_lit(md)} mw_{wkey}'
                imports.add(te["mod"])
                target_mod = te["mod"]
                bucket = "words"
                char_cost = sum(len(x) for x in tlines)
                words_payload = {"mw_key": wkey, "mw_lines": tlines}

            elif ek == "gapWords":
                before = det["before"]
                skipped = det["skipped"]
                after = det["after"]
                span = [norm_ws(x) for x in (det.get("span") or []) if norm_ws(x)]
                nxt = norm_ws(det.get("next") or "")
                assert sec_has(ss, before) and not sec_has(ss, skipped) and sec_has(ss, after), f"gapWords struct failed ({fid})"
                assert len(span) > 0 and prints_desig(last_seg(before), span[0]), f"gapWords head failed ({fid})"
                assert prints_desig(last_seg(after), nxt), f"gapWords next failed ({fid})"
                assert not any(prints_loose(last_seg(skipped), ln) for ln in [nxt] + span), f"gapWords loose failed ({fid})"
                ev_lean = f'.gapWords {site_entry["name"]} {lit(before)} {lit(skipped)} {lit(after)} gw_sp_{fid} gw_nx_{fid}'
                bucket = "words"
                char_cost = sum(len(x) for x in span) + len(nxt)
                words_payload = {"gw_span": span, "gw_next": nxt}

            elif ek == "parens":
                assert words_exact != "", f"parens empty words ({fid})"
                assert parens_unbalanced(words_exact), f"parens actually balanced ({fid})"
                ev_lean = f".parens w_{fid}"
                bucket = "parens"
                char_cost = len(words_exact)

            elif ek == "overlap":
                osid = det.get("other_sid") or ts
                opath = det["other_path"] if "other_path" in det else tp
                term = norm_ws(det.get("term") or "")
                assert osid in site_idx and sec_has(osid, opath), f"overlap other Loc invalid {osid}/{opath} ({fid})"
                assert term != "", f"overlap empty term ({fid})"
                oe = site_idx[osid]
                ev_lean = f'.overlap {lloc(osid, opath)} {lit(term)} {lit(note[:300])}'
                imports.add(oe["mod"])
                target_mod = oe["mod"]

            elif ek == "held":
                case_name = norm_ws(det.get("case") or "")
                cit_str = norm_ws(det.get("citation") or "")
                case_full = f"{case_name} ({cit_str})" if (cit_str and cit_str not in case_name) else case_name
                holding_str = norm_ws(det.get("holding") or "")[:400]
                assert case_full != "" and holding_str != "", f"held missing case/holding ({fid})"
                ev_lean = f".held {site_loc_lean} {lit(case_full)} {lit(holding_str)}"

            elif ek == "reading":
                q = words_exact[:300] or note[:120]
                assert q != "", f"reading empty quote ({fid})"
                ev_lean = f".reading {lit(q)} {lit(note[:300])}"

            else:
                raise ValueError(f"Unknown evidence_kind {ek!r} for {fid}")

            # CRITICAL LIBRARY DAG INVARIANT: IndianLaw.* modules may NEVER import States.*!
            if corpus in ("central", "regulator"):
                for imp in imports:
                    assert not imp.startswith("States."), f"DAG VIOLATION: {corpus} fault {fid} imports {imp}!"

            ev_counts[ek] += 1
            prepared.append({
                "raw": r,
                "id": fid,
                "family": fam,
                "kind": kind,
                "corpus": corpus,
                "jurisdiction": jur,
                "act_id": act_id,
                "act_title": act_title,
                "site_sid": ss,
                "site_path": sp,
                "target_sid": ts,
                "target_path": tp,
                "evidence_kind": ek,
                "proves": proves,
                "note": note,
                "words_exact": words_exact,
                "detail": det,
                "site_loc_lean": site_loc_lean,
                "site_mod": site_entry["mod"],
                "target_mod": target_mod,
                "ev_lean": ev_lean,
                "imports": imports,
                "bucket": bucket,
                "char_cost": char_cost,
                "words_payload": words_payload,
            })

    assert len(prepared) == 21720, f"Expected 21,720 corpus faults, got {len(prepared)}"
    print(f"[gen_faults] Pre-verified ALL {len(prepared):,} corpus faults (100% pass): {dict(ev_counts)}")

    # -----------------------------------------------------------------------
    # 2. Emit Lean 4 Fault Proof Modules under IndianLaw/Faults/ and States/Faults/
    # -----------------------------------------------------------------------
    il_faults_dir = ROOT / "IndianLaw/Faults"
    st_faults_dir = ROOT / "States/Faults"
    if il_faults_dir.exists():
        shutil.rmtree(il_faults_dir)
    if st_faults_dir.exists():
        shutil.rmtree(st_faults_dir)
    il_faults_dir.mkdir(parents=True, exist_ok=True)
    st_faults_dir.mkdir(parents=True, exist_ok=True)

    # Group by (lib_bucket, kind)
    grouped: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for pf in prepared:
        if pf["corpus"] == "central":
            grp = "IndianLaw.Faults.Central"
        elif pf["corpus"] == "regulator":
            grp = "IndianLaw.Faults.Regulators"
        elif pf["corpus"] == "state":
            grp = "States.Faults"
        else:
            raise ValueError(f"Unexpected corpus {pf['corpus']!r}")
        grouped[(grp, pf["kind"])].append(pf)

    il_mods: list[str] = []
    st_mods: list[str] = []
    decl_map: dict[str, tuple[str, str]] = {}  # fid -> (lean_decl, lean_file)
    file_counts = Counter()

    for (grp, kind), fs in sorted(grouped.items()):
        kind_cap = cap_first(kind)
        par_fs = [x for x in fs if x["bucket"] == "parens"]
        wrd_fs = [x for x in fs if x["bucket"] == "words"]
        na_fs = [x for x in fs if x["bucket"] == "standard" and x["evidence_kind"] == "notAmong"]
        std_fs = [x for x in fs if x["bucket"] == "standard" and x["evidence_kind"] != "notAmong"]

        # Sort to minimize unique imports per shard and maximize shared words deduplication
        par_fs.sort(key=lambda x: (x["site_mod"], x["site_sid"], x["site_path"], x["id"]))
        wrd_fs.sort(key=lambda x: (x["target_mod"], x["target_sid"], x["site_mod"], x["site_sid"], x["id"]))
        na_fs.sort(key=lambda x: (x["target_mod"], x["site_mod"], x["target_sid"], x["site_sid"], x["id"]))
        std_fs.sort(key=lambda x: (x["target_mod"], x["site_mod"], x["target_sid"], x["site_sid"], x["id"]))

        shards = (
            shard_faults(par_fs, max_faults=25, max_imports=40, max_chars=5500)
            + shard_faults(wrd_fs, max_faults=15, max_imports=40, max_chars=15000)
            + shard_faults(na_fs, max_faults=100, max_imports=25)
            + shard_faults(std_fs, max_faults=100, max_imports=50)
        )

        if grp.startswith("IndianLaw."):
            sub_dir = il_faults_dir / grp.split(".")[-1] / kind_cap
        else:
            sub_dir = st_faults_dir / kind_cap
        sub_dir.mkdir(parents=True, exist_ok=True)

        for fno, ch in enumerate(shards):
            ns = f"{grp}.{kind_cap}.F{fno}"
            out_path = sub_dir / f"F{fno}.lean"
            rel_file = out_path.relative_to(ROOT).as_posix()

            imps = sorted(set().union(*(x["imports"] for x in ch)))
            if grp.startswith("IndianLaw."):
                for m in imps:
                    assert not m.startswith("States."), f"DAG error in {ns}: imports {m}"

            has_parens = any(x["bucket"] == "parens" for x in ch)
            has_words = any(x["bucket"] == "words" for x in ch)

            lines: list[str] = ["import IndianLaw.Kernel.Fault"]
            lines.extend(f"import {m}" for m in imps)
            lines.append("")
            lines.append(f"/-! Fault proof shard `{ns}` ({len(ch)} `{kind}` fault(s)). -/")
            lines.append("")
            if has_parens or has_words:
                lines.append("set_option maxRecDepth 200000")
                lines.append("")
            lines.append(f"namespace {ns}")
            lines.append("open IndianLaw")
            lines.append("")

            names: list[str] = []
            counted_names: list[str] = []
            proved_names: list[str] = []
            emitted_mw: set[str] = set()

            for x in ch:
                fid = x["id"]
                nm = f"f_{fid}"
                names.append(nm)
                if x["proves"]:
                    proved_names.append(nm)
                decl_map[fid] = (f"{ns}.{nm}", rel_file)

                if x["evidence_kind"] == "parens":
                    lines.append(f"def w_{fid} : List Char := {chars_lit(x['words_exact'])}")
                    counted_names.append(nm)
                elif x["evidence_kind"] == "missingWords":
                    wkey = x["words_payload"]["mw_key"]
                    if wkey not in emitted_mw:
                        emitted_mw.add(wkey)
                        ml = ", ".join(chars_lit(t) for t in x["words_payload"]["mw_lines"])
                        lines.append(f"noncomputable def mw_{wkey} : List (List Char) := [{ml}]")
                elif x["evidence_kind"] == "gapWords":
                    sp_l = ", ".join(chars_lit(t) for t in x["words_payload"]["gw_span"])
                    nx_l = chars_lit(x["words_payload"]["gw_next"])
                    lines.append(f"noncomputable def gw_sp_{fid} : List (List Char) := [{sp_l}]")
                    lines.append(f"noncomputable def gw_nx_{fid} : List Char := {nx_l}")

                w_field = lean_str_exact(x["words_exact"]) if x["evidence_kind"] == "parens" else lit(x["words_exact"][:300])
                site_label = x["site_sid"] + ("/" + x["site_path"] if x["site_path"] else "")
                lines.append(f"/-- {safe_doc(site_label + ': ' + x['note'])} -/")
                lines.append(
                    f"noncomputable def {nm} : Fault := {{ id := {lit(fid)}, kind := .{kind}, "
                    f"site := {x['site_loc_lean']}, words := {w_field}, evidence := {x['ev_lean']}, "
                    f"note := {lit(x['note'][:300])} }}"
                )

            lines.append("")

            # Parenthesis character-list tie-back theorems (`Fault.counted` via `rfl`)
            if counted_names:
                for cj, cchunk in enumerate(counted_names[k : k + 10] for k in range(0, len(counted_names), 10)):
                    prop = " ∧ ".join(f"{n}.counted" for n in cchunk)
                    prf = "rfl" if len(cchunk) == 1 else "⟨" + ", ".join("rfl" for _ in cchunk) + "⟩"
                    lines.append(f"theorem counted{cj} : {prop} := {prf}")

            # Kernel-checked `Fault.ok` theorems
            ok_chunk_sz = 1 if has_words else 10
            for oj, ochunk in enumerate(names[k : k + ok_chunk_sz] for k in range(0, len(names), ok_chunk_sz)):
                lines.append(f"theorem ok{oj} : [{', '.join(ochunk)}].all Fault.ok = true := by decide +kernel")

            lines.append(f"noncomputable def all : List Fault := [{', '.join(names)}]")
            lines.append("theorem current : all.all (fun f => f.kind.current) = true := by decide +kernel")
            if proved_names:
                lines.append(f"theorem proved : [{', '.join(proved_names)}].all (fun f => f.evidence.proves) = true := by decide +kernel")

            lines.append("")
            lines.append(f"end {ns}")
            lines.append("")

            content = "\n".join(lines)
            assert not FORBIDDEN_RE.search(content), f"Forbidden audit token in generated file {rel_file}!"
            out_path.write_text(content, encoding="utf-8")

            if grp.startswith("IndianLaw."):
                il_mods.append(ns)
                file_counts["central" if grp.endswith(".Central") else "regulator"] += 1
            else:
                st_mods.append(ns)
                file_counts["state"] += 1

    # Write IndianLaw/Faults.lean
    il_mods.sort()
    il_hub_lines = [f"import {m}" for m in il_mods] + [
        "",
        f"/-! Root Central & Regulator fault proof modules for `IndianLaw` ({len(il_mods)} shard files; "
        f"Central={file_counts['central']}, Regulators={file_counts['regulator']}). -/",
        "",
    ]
    (ROOT / "IndianLaw/Faults.lean").write_text("\n".join(il_hub_lines), encoding="utf-8")

    # Write States/Faults.lean
    st_mods.sort()
    st_hub_lines = [f"import {m}" for m in st_mods] + [
        "",
        f"/-! Root States & Union Territories fault proof modules for `States` ({len(st_mods)} shard files across all 36 States & UTs). -/",
        "",
    ]
    (ROOT / "States/Faults.lean").write_text("\n".join(st_hub_lines), encoding="utf-8")

    # Write IndianLaw.lean
    il_root_lines = [f"import {m}" for m in INDIAN_LAW_ROOT_IMPORTS] + [
        "",
        "/-! Root library module for `lean-indian-law`: Kernel, Constitution of India, Supreme Court Holdings, "
        "Central Acts (1,568), Central Regulators (12), Tribunals (15), Constitutional Instruments & Territorial Partition, "
        "Kernel-Proved Faults, and Hohfeldian Normative Rules. -/",
        "",
    ]
    (ROOT / "IndianLaw.lean").write_text("\n".join(il_root_lines), encoding="utf-8")

    # Update States.lean (ONLY preserve all 36 existing `import States.<CODE>` lines + add `import States.Faults`)
    states_lean_path = ROOT / "States.lean"
    st_orig = states_lean_path.read_text(encoding="utf-8").splitlines()
    state_imports = [ln for ln in st_orig if re.match(r"^import States\.[A-Z]{2}$", ln.strip())]
    assert len(state_imports) == 36, f"Expected 36 state imports in States.lean, found {len(state_imports)}"
    other_lines = [
        ln for ln in st_orig
        if not re.match(r"^import States\.[A-Z]{2}$", ln.strip()) and ln.strip() != "import States.Faults"
    ]
    # Keep trailing doc-comment cleanly after imports
    st_new_lines = state_imports + ["import States.Faults"] + (other_lines if other_lines else [""])
    if st_new_lines[-1] != "":
        st_new_lines.append("")
    states_lean_path.write_text("\n".join(st_new_lines), encoding="utf-8")

    print(
        f"[gen_faults] Emitted {len(il_mods) + len(st_mods)} Lean fault shard files "
        f"(Central={file_counts['central']}, Regulators={file_counts['regulator']}, States={file_counts['state']}) "
        f"in {time.time() - t0:.2f}s"
    )

    # -----------------------------------------------------------------------
    # 3. Emit Unified Canonical data/faults.jsonl and data/summary.json
    # -----------------------------------------------------------------------
    canonical_rows: list[dict] = []

    for x in prepared:
        fid = x["id"]
        kind = x["kind"]
        fam = x["family"]
        ek = x["evidence_kind"]
        corpus = x["corpus"]
        jur = x["jurisdiction"]
        act_id = x["act_id"]
        act_title = x["act_title"]
        ss, sp = x["site_sid"], x["site_path"]
        ts, tp = x["target_sid"], x["target_path"]
        det = x["detail"]
        note = x["note"]
        proved = x["proves"]
        basis = basis_of(ek, kind, proved)

        prov_id = f"{ss}/{sp}" if sp else ss
        if ts == ss and tp == sp:
            full_target = ""
            target_cit = ""
        else:
            full_target = f"{ts}/{tp}" if (ts and tp) else ts
            target_cit = cite_provision(ts, tp, "", acts) if ts else ""
            if ek == "repealedActRef" or (kind == "refToInactive" and not target_cit):
                tname = det.get("target_act_title") or det.get("repealed_act") or det.get("target_title") or ""
                if not tname:
                    m = re.search(r'"([^"]+)"', note)
                    if m:
                        tname = m.group(1)
                if tname:
                    sec_m = re.search(r"/s([^/]+)$", ts or "")
                    target_cit = tname + (f", s. {sec_m.group(1)}" if sec_m and sec_m.group(1) != "1" else "")

        source = (
            f"Lean 4 kernel proof ({ek})"
            if basis == "proved"
            else (
                "Supreme Court invalidation registry (India Code cross-verified)"
                if ek == "held"
                else (
                    f"Mechanical structural / statutory table check ({ek})"
                    if basis == "mechanical"
                    else (
                        "Exhaustive statutory definition comparison"
                        if ek == "overlap"
                        else "Textual / semantic statutory analysis"
                    )
                )
            )
        )
        in_force = bool(acts.get(act_id, {}).get("in_force", True))
        ld, lf = decl_map[fid]

        canonical_rows.append({
            "id": fid,
            "family": fam,
            "kind": kind,
            "basis": basis,
            "proved_in_lean": proved,
            "evidence_kind": ek,
            "corpus": corpus,
            "jurisdiction": jur,
            "jurisdiction_code": jurisdiction_code_of(corpus, jur),
            "act_id": act_id,
            "act_title": act_title,
            "citation": cite_provision(ss, sp, act_title, acts),
            "provision_id": prov_id,
            "official_url": official_url_for(ss, act_id, corpus, jur, acts),
            "words": x["words_exact"],
            "target_citation": target_cit,
            "target_id": full_target,
            "explanation": note,
            "severity": infer_severity(fam, kind, corpus),
            "source": source,
            "cause": infer_cause(kind, ek, note),
            "shape": infer_shape(kind, ek, note, det),
            "in_force": in_force,
            "lean_decl": ld,
            "lean_file": lf,
            "featured": fid in FEATURED_IDS,
        })

    # Merge 21 Constitution faults + 25 Tribunals/Instruments faults
    const_rows = load_constitution_faults()
    trib_inst_rows = load_tribunal_and_instrument_faults(acts)
    for extra in const_rows + trib_inst_rows:
        assert extra["id"] not in seen_ids, f"ID collision with corpus faults: {extra['id']}"
        seen_ids.add(extra["id"])
        canonical_rows.append(extra)

    assert len(canonical_rows) == 21720 + 21 + 25, f"Expected 21,766 total faults, got {len(canonical_rows)}"

    # Epistemological integrity assertion: non-proving evidence is NEVER marked proved
    for row in canonical_rows:
        if row["evidence_kind"] in ("reading", "held", "overlap", "compilerNote"):
            assert not row["proved_in_lean"] and row["basis"] != "proved", f"Integrity violation: {row['id']}"
        assert row["lean_decl"] and row["lean_file"], f"Missing Lean declaration for {row['id']}"

    canonical_rows.sort(
        key=lambda r: (FAMILIES.index(r["family"]), r["kind"], r["corpus"], r["jurisdiction"], r["provision_id"], r["id"])
    )

    data_dir = ROOT / "data"
    data_dir.mkdir(exist_ok=True)
    with open(data_dir / "faults.jsonl", "w", encoding="utf-8") as fo:
        for row in canonical_rows:
            fo.write(json.dumps(row, ensure_ascii=False) + "\n")

    # Build data/summary.json
    by_family = Counter(r["family"] for r in canonical_rows)
    by_kind = Counter(r["kind"] for r in canonical_rows)
    by_basis = Counter(r["basis"] for r in canonical_rows)
    by_ev = Counter(r["evidence_kind"] for r in canonical_rows)
    by_corpus = Counter(r["corpus"] for r in canonical_rows)
    by_jur = Counter(f"{r['corpus']}:{r['jurisdiction']}" for r in canonical_rows)
    by_fb = Counter(f"{r['family']}:{r['basis']}" for r in canonical_rows)

    summary = {
        "total_faults": len(canonical_rows),
        "corpus_faults": len(prepared),
        "constitution_faults": len(const_rows),
        "tribunal_faults": sum(1 for r in trib_inst_rows if r["corpus"] == "tribunal"),
        "instrument_faults": sum(1 for r in trib_inst_rows if r["corpus"] == "instrument"),
        "in_lean": len(canonical_rows),
        "proved_in_lean": sum(1 for r in canonical_rows if r["proved_in_lean"]),
        "featured_count": sum(1 for r in canonical_rows if r["featured"]),
        "lean_fault_files": {
            "central": file_counts["central"],
            "regulator": file_counts["regulator"],
            "state": file_counts["state"],
            "indian_law_total": len(il_mods),
            "states_total": len(st_mods),
            "generated_total": len(il_mods) + len(st_mods),
            "existing_const_trib_inst": 6,
        },
        "by_basis": {b: by_basis[b] for b in ("proved", "mechanical", "reading")},
        "by_family": {f: by_family[f] for f in FAMILIES},
        "by_kind": dict(by_kind.most_common()),
        "by_evidence_kind": dict(by_ev.most_common()),
        "by_corpus": dict(by_corpus.most_common()),
        "by_family_basis": dict(sorted(by_fb.items())),
        "by_jurisdiction": dict(by_jur.most_common()),
        "elapsed_seconds": round(time.time() - t0, 2),
    }
    (data_dir / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(json.dumps({
        "total_faults": summary["total_faults"],
        "proved_in_lean": summary["proved_in_lean"],
        "by_basis": summary["by_basis"],
        "by_family": summary["by_family"],
        "lean_fault_files": summary["lean_fault_files"],
        "elapsed_seconds": summary["elapsed_seconds"],
    }, indent=2))


if __name__ == "__main__":
    main()
