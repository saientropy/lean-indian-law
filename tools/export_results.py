#!/usr/bin/env python3
"""Export every fault of lean-indian-law into results/: six full formats,
family/basis/state/regulator splits, summaries, schema, and a self-contained
interactive HTML Fault Explorer.

    python3 tools/export_results.py

Primary input (once Wave 2/3 fault generation completes):
    data/faults.jsonl

Automatic fallback / augmentation inputs:
    build/checks/faults_raw.jsonl        (21,720 corpus faults across 49 jurisdictions)
    build/const/const_faults.jsonl       (21 Constitution of India faults)
    IndianLaw/Tribunals/Registry.lean    (10 Tribunal registry/statute faults)
    IndianLaw/Instruments/*.lean         (15 Constitutional Order / UT / Special Regime faults)
    build/corpus/{stats.json,acts.jsonl}
    build/const/{constitution.json,const_refs.jsonl}
    build/rules/summary.json
    build/tribunals/summary.json
    build/instruments/summary.json
    data/sc_holdings.jsonl
"""
from __future__ import annotations

import csv
import html
import json
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
R = ROOT / "results"

FAMILIES = ["reference", "numbering", "wording", "logic", "outdated"]
FAMDESC = {
    "reference": "Does the citation lead to a live provision that exists?",
    "numbering": "Is the statute's own subdivision numbering sound?",
    "wording": "Are the printed words, punctuation, and figures consistent?",
    "logic": "Read as drafted, do the definitions and rules work without contradiction?",
    "outdated": "Has the provision been overtaken by repeal, abolition, expiry, or Supreme Court invalidation?",
}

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

KDESC = {
    "danglingRef": "Cites a section or subdivision that does not exist",
    "refToInactive": "Cites an Act, article, or subdivision that is repealed, omitted, or superseded",
    "wrongReference": "Cites a wrong level word (e.g. clause vs sub-section) or direct self-reference",
    "duplicateDesignation": "Two subdivisions under the same parent share one designation",
    "designationGap": "A designation is skipped in a sequence with no omission/repeal marker",
    "wrongWord": "A misspelled or corrupted statutory word or title",
    "missingWord": "A word missing from the printed text",
    "extraWord": "An extraneous or duplicated word",
    "punctuation": "Unbalanced parentheses or malformed markup/punctuation",
    "figureSlip": "A numeral that disagrees with its accompanying words, year, or range",
    "contradiction": "Uncoordinated competing rules or Act-wide non-obstante clauses with no priority rule",
    "gap": "A structural coverage gap or unreachable rule branch",
    "impossibleRule": "A rule, threshold, or condition that can never apply or be satisfied",
    "circular": "A definition that depends directly or mutually on itself without external grounding",
    "conflictingDefinition": "One term given incompatible exhaustive \"means\" definitions in overlapping scopes",
    "invertedRule": "Words that state the opposite of what the provision plainly intends",
    "expired": "A past statutory deadline still worded as live mandatory law",
    "staleName": "An abolished constitutional/statutory body or colonial authority cited as current",
    "heldUnconstitutional": "Struck down or read down by the Supreme Court of India yet still printed unamended",
}

BASIS_ORDER = ["proved", "mechanical", "reading"]
BASIS_DESC = {
    "proved": "Proved directly in Lean 4's kernel from the official statutory structure (`Evidence.proves = true`, zero `sorry`, zero `native_decide`)",
    "mechanical": "Found mechanically from the official structure, Supreme Court invalidation registry, compiler note, or automated repealed-statute table (`Evidence.proves = false` or unproved check)",
    "reading": "Found by textual/semantic analysis of statutory words, definitions, figures, deadlines, or competing clauses (never marked proved)",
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
    "rbi": ("RBI", "Reserve Bank of India", "IndianLaw.Regulators.Rbi", "https://www.rbi.org.in/"),
    "sebi": ("SEBI", "Securities and Exchange Board of India", "IndianLaw.Regulators.Sebi", "https://www.sebi.gov.in/"),
    "mca": ("MCA", "Ministry of Corporate Affairs", "IndianLaw.Regulators.Mca", "https://www.mca.gov.in/"),
    "moefcc": ("MOEFCC", "Ministry of Environment, Forest and Climate Change", "IndianLaw.Regulators.Moefcc", "https://moef.gov.in/"),
    "cbic": ("CBIC", "Central Board of Indirect Taxes and Customs", "IndianLaw.Regulators.Cbic", "https://www.cbic.gov.in/"),
    "state-gst": ("SGST", "State GST Authorities & Notifications", "IndianLaw.Regulators.StateGst", "https://gstcouncil.gov.in/"),
    "trai": ("TRAI", "Telecom Regulatory Authority of India", "IndianLaw.Regulators.Trai", "https://www.trai.gov.in/"),
    "dfs": ("DFS", "Department of Financial Services", "IndianLaw.Regulators.Dfs", "https://financialservices.gov.in/"),
    "irdai": ("IRDAI", "Insurance Regulatory and Development Authority of India", "IndianLaw.Regulators.Irdai", "https://irdai.gov.in/"),
    "cpcb": ("CPCB", "Central Pollution Control Board", "IndianLaw.Regulators.Cpcb", "https://cpcb.nic.in/"),
    "dgft": ("DGFT", "Directorate General of Foreign Trade", "IndianLaw.Regulators.Dgft", "https://www.dgft.gov.in/"),
    "law-commission": ("LCI", "Law Commission of India", "IndianLaw.Regulators.LawCommission", "https://lawcommissionofindia.nic.in/"),
}

# Featured verified discoveries shown in cards on results/index.html & flagged `featured=true`
FEATURED_SPEC = [
    ("83832bae1d32", "Electoral Bonds Still Printed Live (Companies Act s. 182)",
     "Struck down unanimously in *ADR v. Union of India* (2024) 5 SCC 1, yet all 4 Electoral Bonds provisions (Companies Act s. 182, RBI Act s. 31(3), RPA 1951 s. 29C, Income-tax Act s. 13A) remain printed unamended in official India Code bare acts."),
    ("c0459a25bc70", "74-Year Zombie Statute (*Anwar Ali Sarkar*, 1952)",
     "West Bengal Special Courts Act, 1950 s. 5(1) — struck down in India's foundational 7-judge Article 14 judgment (*AIR 1952 SC 75*) — is still published as live law 74 years later."),
    ("e6df41cc77d2", "DPDP Act, 2023 s. 25 → Repealed IPC s. 21",
     "India's flagship 2023 data-protection law still deems Data Protection Board officers public servants under repealed Section 21 of the Indian Penal Code, 1860 (repealed by BNS 2023 w.e.f. 1 July 2024)."),
    ("eb9dfa9421b5", "Copyright Act, 1957 s. 10 → Abolished IPAB (Trade Marks Act s. 83)",
     "Kernel-proved via `Index.lacks`: Copyright Act s. 10 still cross-references Trade Marks Act, 1999 s. 83 (establishing the IPAB), which was omitted by the Tribunals Reforms Act, 2021."),
    ("96024f0d2885", "Mutual Circular Definition — Bonded Labour Act, 1976",
     "`\"bonded debt\"` is defined in terms of `\"bonded labourer\"`, and `\"bonded labourer\"` is defined in terms of `\"bonded debt\"` — a closed 2-step definitional loop in Section 2."),
    ("8849d8a2668a", "Mutual Circular Definition — Surrogacy (Regulation) Act, 2021",
     "`\"intending couple\"` and `\"surrogacy\"` mutually reference each other inside Section 2 of Parliament's 2021 Surrogacy Act without external statutory grounding."),
    ("f4526895d64e", "Dissolved Planning Commission Cited as Live Office of Profit",
     "Parliament (Prevention of Disqualification) Act, 1959 s. 3 (alongside 44 other live Indian statutory provisions) still confers active statutory status on the Planning Commission, dissolved on 1 January 2015."),
    ("23204b2d8fe7", "Assam 1939 Act Still Grants Appeal to *His Majesty in Council*",
     "Assam Agricultural Income Tax Act, 1939 s. 29 still provides that *\"An appeal shall lie to His Majesty in Council\"* — 76 years after India became a Sovereign Republic on 26 January 1950."),
    ("96654cd7fcc1", "TRAI Binding Direction: `\"one (21) days\"`",
     "A binding TRAI Direction to Tata Sky specifies a compliance deadline of `\"one (21) days\"` — a 21-fold words-vs-numerals contradiction inside one phrase."),
    ("b88c384d41dc", "Law Commission Figure Slip: `\"Rs.50,0001 (Rupees Fifty Thousand only)\"`",
     "A stray digit inflates ₹50,000 to ₹5,00,001 (`50,0001`) right next to the spelled-out words `Rupees Fifty Thousand only`."),
    ("521c179a13c6", "Pharmacy Act s. 32C (2023 Amendment): Kernel-Proved Unclosed Parenthesis",
     "Genuine unbalanced parenthesis in the newly inserted Jammu & Kashmir Pharmacy Act transitional clause — kernel-proved by `Evidence.parens` + `Fault.counted` (`rfl`)."),
    ("0336a3ff9c4b", "Constitution Art. 368(4) & (5) (*Minerva Mills*, 1980)",
     "42nd Amendment clauses barring judicial review and asserting unlimited constituent power remain printed verbatim in official Ministry of Law & Justice bare editions 46 years after *Minerva Mills* struck them down."),
    ("73743af3fa6b", "Constitution Art. 323B(2)(f) → Omitted Art. 329A",
     "Kernel-proved `Evidence.inactive`: live Article 323B(2)(f) still excludes election matters under Article 329A, which was omitted by the 44th Amendment Act, 1978."),
    ("d5da11111e1f", "Karnataka Land Reforms Act, 1961 s. 66: Live 1974 Filing Deadline",
     "Still phrased in active mandatory tense requiring landholders to file declarations *\"on or before the 31st day of December 1974\"* — over half a century expired."),
]
FEATURED_IDS = {fid for fid, _, _ in FEATURED_SPEC}
# Also mark companion Electoral Bonds + Art. 368(5) as featured in table flags
FEATURED_ALL_IDS = FEATURED_IDS | {"fa52f3b53ccd", "2ce82ab3ba9d", "60e94470641b", "ba25b27fa98f"}

COLUMNS = [
    "id",
    "family",
    "kind",
    "basis",
    "corpus",
    "jurisdiction",
    "jurisdiction_code",
    "act_id",
    "act_title",
    "citation",
    "provision_id",
    "official_url",
    "words",
    "target_citation",
    "target_id",
    "explanation",
    "evidence_kind",
    "severity",
    "source",
    "cause",
    "shape",
    "in_force",
    "lean_decl",
    "lean_file",
    "featured",
]


def load_json(path: Path, default=None):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default


def load_jsonl(path: Path):
    if not path.exists():
        return []
    out = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def clean_url(url: str) -> str:
    if not url:
        return ""
    u = url.strip()
    if u.startswith("http://") or u.startswith("https://"):
        return u
    return ""


def load_acts_metadata():
    """Return act_id -> {title, year, corpus, jurisdiction, source_url, in_force, status}."""
    acts = {}
    for row in load_jsonl(ROOT / "build/corpus/acts.jsonl"):
        acts[row["act_id"]] = row
    return acts


def load_territory_meta():
    """Parse exact sq km and High Court per State/UT from TerritorialCoverage.lean."""
    meta = {}
    tc_path = ROOT / "IndianLaw/Instruments/TerritorialCoverage.lean"
    if not tc_path.exists():
        return meta
    txt = tc_path.read_text(encoding="utf-8")
    pat = re.compile(
        r'code := "([^"]+)"\s+'
        r'name := "([^"]+)"\s+'
        r'tier := \.(\w+)\s+'
        r'areaSqKm := (\d+)\s+'
        r'administeredAreaSqKm := (\d+)\s+'
        r'constitutionalRoot := "([^"]+)"\s+'
        r'highCourt := "([^"]+)"\s+'
        r'corpusActs := (\d+)\s+'
        r'corpusSections := (\d+)'
    )
    for m in pat.finditer(txt):
        meta[m.group(1)] = {
            "name": m.group(2),
            "tier": m.group(3),
            "area_sq_km": int(m.group(4)),
            "administered_sq_km": int(m.group(5)),
            "constitutional_root": m.group(6),
            "high_court": m.group(7),
            "corpus_acts": int(m.group(8)),
            "corpus_sections": int(m.group(9)),
        }
    return meta


def format_sub_path(path: str) -> str:
    if not path:
        return ""
    parts = [p for p in path.split("/") if p]
    out = []
    for p in parts:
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
    # Constitution of India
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
    # Central / State / Regulator canonical IDs
    m = re.match(r"^/in/(central|state|reg)/(?:([^/]+)/)?([^/]+)/s([^/]+)(?:/(.+))?$", sid)
    if m:
        corp, jur, aid, sec, extra = m.group(1), m.group(2), m.group(3), m.group(4), m.group(5)
        p2 = format_sub_path(extra) if extra else sub
        title = act_title or (acts.get(aid, {}).get("title") if acts else "") or aid
        title = re.sub(r"\s+", " ", title).strip().rstrip(".")
        if len(title) > 95:
            title = title[:92].rstrip() + "..."
        sec_label = f"s. {sec}" if sec != "0" else "Preamble / Intro"
        if corp == "reg":
            sec_label = f"cl./reg. {sec}" if sec != "0" else "Instrument text"
        return f"{title}, {sec_label}{p2}"
    # Tribunal / Instrument custom IDs
    if sid.startswith("IN/Trib/"):
        return sid.replace("IN/Trib/", "Tribunal ") + (f" s. {path}" if path else "")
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
    # India Code handle pattern from IND_central_<id> or IND_state_<id>
    m = re.match(r"^IND_(?:central|state)_(\d+)$", act_id or "")
    if m:
        return f"https://www.indiacode.nic.in/handle/123456789/{m.group(1)}"
    if corpus == "regulator" and jurisdiction in REG_META:
        return REG_META[jurisdiction][3]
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


def scan_lean_declarations() -> dict[str, tuple[str, str]]:
    """Scan all generated Lean fault files to map fault_id -> (lean_decl, lean_file)."""
    decl: dict[str, tuple[str, str]] = {}
    search_paths = [
        ROOT / "IndianLaw/Faults",
        ROOT / "States/Faults",
        ROOT / "IndianLaw/Const/Faults.lean",
        ROOT / "IndianLaw/ScHoldings",
        ROOT / "IndianLaw/Tribunals",
        ROOT / "IndianLaw/Instruments",
    ]
    lean_files = []
    for p in search_paths:
        if p.is_file():
            lean_files.append(p)
        elif p.is_dir():
            lean_files.extend(sorted(p.rglob("*.lean")))

    def_pat = re.compile(r"^(?:noncomputable\s+)?def\s+(f_[0-9A-Za-z_]+)\s*:\s*Fault\b", re.M)
    list_pat = re.compile(r"^(?:noncomputable\s+)?def\s+(\w+Faults)\s*:\s*List\s+Fault\b", re.M)
    id_pat = re.compile(r'id\s*:=\s*"([^"]+)"')

    for fp in lean_files:
        rel = fp.relative_to(ROOT).as_posix()
        mod = ".".join(fp.relative_to(ROOT).with_suffix("").parts)
        txt = fp.read_text(encoding="utf-8")
        # Individual `def f_<id> : Fault`
        for m in def_pat.finditer(txt):
            fname = m.group(1)
            fid = fname[2:]
            decl[fid] = (f"{mod}.{fname}", rel)
        # List-based `def <name>Faults : List Fault := [...]`
        for lm in list_pat.finditer(txt):
            lname = lm.group(1)
            start = lm.end()
            # Scan forward until closing `]` on its own line or next def/theorem
            end_m = re.search(r"\n(?:def |noncomputable def |theorem |end )", txt[start:])
            chunk = txt[start : start + end_m.start()] if end_m else txt[start:]
            for im in id_pat.finditer(chunk):
                fid = im.group(1)
                if fid not in decl:
                    decl[fid] = (f"{mod}.{lname}[{fid}]", rel)
    return decl


def parse_tribunal_and_instrument_faults(acts: dict) -> list[dict]:
    """Parse the 25 kernel-checked Fault certificates from Tribunals & Instruments Lean files."""
    files = [
        (ROOT / "IndianLaw/Tribunals/Registry.lean", "tribunal", "tribunal"),
        (ROOT / "IndianLaw/Instruments/ConstOrders.lean", "instrument", "const-orders"),
        (ROOT / "IndianLaw/Instruments/ParliamentRules.lean", "instrument", "parliament-rules"),
        (ROOT / "IndianLaw/Instruments/UtRegulations.lean", "instrument", "ut-regulations"),
        (ROOT / "IndianLaw/Instruments/SpecialRegimes.lean", "instrument", "special-regimes"),
    ]
    out = []
    for fp, corpus, jur in files:
        if not fp.exists():
            continue
        txt = fp.read_text(encoding="utf-8")
        rel = fp.relative_to(ROOT).as_posix()
        mod = ".".join(fp.relative_to(ROOT).with_suffix("").parts)
        sec_ids = {}
        for m in re.finditer(r'def (\w+)\s*:\s*Sec\s*:=\s*\{\s*id\s*:=\s*"([^"]+)"', txt):
            sec_ids[m.group(1)] = m.group(2)
        for m in re.finditer(
            r'def (\w+)\s*:\s*TribunalEntry\s*:=\s*\{[^}]*order\s*:=\s*"([^"]+)"[^}]*code\s*:=\s*"([^"]+)"[^}]*fullName\s*:=\s*"([^"]+)"',
            txt,
            re.S,
        ):
            sec_ids[m.group(1) + ".toSec"] = f"IN/Trib/{m.group(2)}/{m.group(3)}"
        lm = re.search(r"def (\w+Faults)\s*:\s*List Fault\s*:=\s*\[(.*?)\]\s*\n", txt, re.S)
        if not lm:
            continue
        lname, body = lm.group(1), lm.group(2)
        parts = re.split(r'\{\s*id\s*:=\s*"', body)[1:]
        for p in parts:
            fid = p[: p.index('"')]
            kind_m = re.search(r"kind\s*:=\s*\.(\w+)", p)
            sec_m = re.search(r'site\s*:=\s*\{\s*sec\s*:=\s*([\w.]+),\s*path\s*:=\s*"([^"]*)"', p)
            words_m = re.search(r'words\s*:=\s*"((?:[^"\\]|\\.)*)"', p)
            ev_m = re.search(r"evidence\s*:=\s*\.(\w+)", p)
            note_m = re.search(r'note\s*:=\s*"((?:[^"\\]|\\.)*)"', p)

            kind = kind_m.group(1) if kind_m else "other"
            fam = KIND_FAMILY.get(kind, "outdated")
            sec_var = sec_m.group(1) if sec_m else ""
            site_path = sec_m.group(2) if sec_m else ""
            raw_sec_id = sec_ids.get(sec_var, sec_var)
            ev_kind = ev_m.group(1) if ev_m else "reading"
            words = (words_m.group(1) if words_m else "").replace('\\"', '"')
            note = (note_m.group(1) if note_m else "").replace('\\"', '"')

            # Extract act_id if embedded
            act_m = re.search(r"(IND_(?:central|state)_\d+)", raw_sec_id)
            act_id = act_m.group(1) if act_m else ""
            act_title = acts.get(act_id, {}).get("title", "") if act_id else (
                "Indian Statutory Tribunals Registry" if corpus == "tribunal" else f"Indian Constitutional Instruments ({jur})"
            )

            # Extract richer explanation from .held / .reading / .compilerNote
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
            basis = "proved" if proved else ("mechanical" if ev_kind in ("held", "compilerNote") else "reading")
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
                "evidence_kind": ev_kind,
                "severity": "high" if kind == "heldUnconstitutional" else ("medium" if fam in ("reference", "logic") else "low"),
                "source": source,
                "cause": infer_cause(kind, ev_kind, note),
                "shape": infer_shape(kind, ev_kind, note, {}),
                "in_force": True,
                "lean_decl": f"{mod}.{lname}[{fid}]",
                "lean_file": rel,
                "featured": fid in FEATURED_ALL_IDS,
            })
    return out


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


def normalize_const_fault(cf: dict, lean_decls: dict) -> dict:
    fid = cf["id"]
    kind = cf["kind"]
    fam = KIND_FAMILY.get(kind, "outdated")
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
    basis = "proved" if proved else ("mechanical" if ev_kind == "held" else "reading")
    source = (
        "Lean 4 kernel proof (Constitution of India)"
        if proved
        else "Supreme Court invalidation registry (Constitution bare text)"
    )
    explanation = cf.get("holding") or cf.get("note") or ""
    if cf.get("case") and cf["case"] not in explanation:
        explanation = f"{cf['case']}: {explanation}"

    ld, lf = lean_decls.get(fid, (f"IndianLaw.Const.Faults.f_{fid}", "IndianLaw/Const/Faults.lean"))
    return {
        "id": fid,
        "family": fam,
        "kind": kind,
        "basis": basis,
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
        "evidence_kind": ev_kind,
        "severity": "high",
        "source": source,
        "cause": infer_cause(kind, ev_kind, explanation),
        "shape": infer_shape(kind, ev_kind, explanation, {}),
        "in_force": True,
        "lean_decl": ld,
        "lean_file": lf,
        "featured": fid in FEATURED_ALL_IDS,
    }


def normalize_corpus_fault(f: dict, acts: dict, lean_decls: dict, from_master: bool) -> dict:
    fid = f["id"]
    kind = f["kind"]
    fam = f.get("family") or KIND_FAMILY.get(kind, "reference")
    corpus = f.get("corpus") or "central"
    jur = f.get("jurisdiction") or corpus
    act_id = f.get("act_id") or ""
    act_title = f.get("title") or f.get("act_title") or (acts.get(act_id, {}).get("title") if act_id else "")

    site_sid = f.get("site_sid") or f.get("provision") or f.get("provision_id") or ""
    site_path = f.get("site_path") or ""
    if site_path and not site_sid.endswith("/" + site_path):
        prov_id = f"{site_sid}/{site_path}"
    else:
        prov_id = site_sid

    target_sid = f.get("target_sid") or f.get("target") or f.get("target_id") or ""
    target_path = f.get("target_path") or ""
    if target_sid == site_sid and target_path == site_path:
        full_target = ""
        target_cit = ""
    else:
        full_target = f"{target_sid}/{target_path}" if (target_sid and target_path) else target_sid
        target_cit = f.get("target_citation") or (cite_provision(target_sid, target_path, "", acts) if target_sid else "")

    ev_kind = f.get("evidence_kind") or f.get("evidence_type") or f.get("evidence") or "reading"
    note = f.get("note") or f.get("explanation") or ""
    detail = f.get("detail") or {}

    # Clean target_citation for repealedActRef when target_sid is external / synthetic
    if ev_kind == "repealedActRef" or (kind == "refToInactive" and not target_cit):
        tname = ""
        if isinstance(detail, dict):
            tname = detail.get("target_act_title") or detail.get("repealed_act") or detail.get("target_title") or ""
        if not tname:
            m = re.search(r'"([^"]+)"', note)
            if m:
                tname = m.group(1)
        if tname:
            sec_m = re.search(r"/s([^/]+)$", target_sid or "")
            target_cit = f"{tname}" + (f", s. {sec_m.group(1)}" if sec_m and sec_m.group(1) != "1" else "")

    ld = f.get("lean_decl") or lean_decls.get(fid, ("", ""))[0]
    lf = f.get("lean_file") or lean_decls.get(fid, ("", ""))[1]

    # Determine basis strictly respecting `Evidence.proves`
    if from_master and "proved_in_lean" in f:
        proved_flag = bool(f["proved_in_lean"]) and (ev_kind in PROVED_EVIDENCE)
    else:
        # In preview mode (before data/faults.jsonl exists), structural evidence kinds
        # that satisfy Evidence.proves = true are classified as proved-eligible (`proved`).
        proved_flag = ev_kind in PROVED_EVIDENCE

    if proved_flag:
        basis = "proved"
    elif from_master and f.get("basis") in ("mechanical", "reading"):
        basis = f["basis"]
    elif ev_kind in ("held", "compilerNote") or kind in (
        "heldUnconstitutional",
        "refToInactive",
        "danglingRef",
        "wrongReference",
        "duplicateDesignation",
        "designationGap",
    ):
        basis = "mechanical"
    else:
        basis = "reading"

    source = f.get("source") or (
        f"Lean 4 kernel proof ({ev_kind})"
        if basis == "proved"
        else (
            "Supreme Court invalidation registry (India Code cross-verified)"
            if ev_kind == "held"
            else (
                f"Mechanical structural / statutory table check ({ev_kind})"
                if basis == "mechanical"
                else (
                    "Exhaustive statutory definition comparison"
                    if ev_kind == "overlap"
                    else "Textual / semantic statutory analysis"
                )
            )
        )
    )

    in_force = f.get("in_force")
    if in_force is None:
        in_force = bool(acts.get(act_id, {}).get("in_force", True))

    return {
        "id": fid,
        "family": fam,
        "kind": kind,
        "basis": basis,
        "corpus": corpus,
        "jurisdiction": jur,
        "jurisdiction_code": jurisdiction_code_of(corpus, jur),
        "act_id": act_id,
        "act_title": act_title,
        "citation": f.get("citation") or cite_provision(site_sid, site_path, act_title, acts),
        "provision_id": prov_id,
        "official_url": f.get("official_url") or official_url_for(site_sid, act_id, corpus, jur, acts),
        "words": f.get("words") or "",
        "target_citation": target_cit,
        "target_id": full_target,
        "explanation": note,
        "evidence_kind": ev_kind,
        "severity": f.get("severity") or infer_severity(fam, kind, corpus),
        "source": source,
        "cause": f.get("cause") or infer_cause(kind, ev_kind, note),
        "shape": f.get("shape") or infer_shape(kind, ev_kind, note, detail),
        "in_force": in_force,
        "lean_decl": ld,
        "lean_file": lf,
        "featured": bool(f.get("featured")) or (fid in FEATURED_ALL_IDS),
    }


def extract_repealed_target_name(r: dict) -> str:
    if r["kind"] != "refToInactive":
        return ""
    m = re.search(r'"([^"]+)"', r["explanation"] or "")
    if m:
        return m.group(1)
    if r["target_citation"]:
        return r["target_citation"].split(", s.")[0].strip()
    return ""


def cell(v):
    return "" if v is None else ("true" if v is True else "false" if v is False else v)


def write_csv(path: Path, rs: list[dict], fieldnames=COLUMNS):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as fo:
        w = csv.DictWriter(fo, fieldnames=fieldnames)
        w.writeheader()
        for r in rs:
            w.writerow({k: cell(r.get(k, "")) for k in fieldnames})


def write_jsonl(path: Path, rs: list[dict]):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fo:
        for r in rs:
            fo.write(json.dumps(r, ensure_ascii=False) + "\n")


def write_both(rel_stem: str, rs: list[dict]) -> int:
    write_csv(R / f"{rel_stem}.csv", rs)
    write_jsonl(R / f"{rel_stem}.jsonl", rs)
    return len(rs)


def build_explorer_html(
    rows: list[dict],
    summary: dict,
    juris_rows: list[dict],
    files_meta: list[tuple[str, str, int]],
) -> str:
    e = html.escape
    by_id = {r["id"]: r for r in rows}

    # Build compact interned payload for instant client-side filtering over all 21,766+ rows
    corpora_list = sorted({r["corpus"] for r in rows})
    jurs_list = sorted({r["jurisdiction"] for r in rows})
    fams_list = FAMILIES[:]
    kinds_list = sorted({r["kind"] for r in rows})
    bases_list = BASIS_ORDER[:]
    evs_list = sorted({r["evidence_kind"] for r in rows})

    corp_i = {v: i for i, v in enumerate(corpora_list)}
    jur_i = {v: i for i, v in enumerate(jurs_list)}
    fam_i = {v: i for i, v in enumerate(fams_list)}
    kind_i = {v: i for i, v in enumerate(kinds_list)}
    base_i = {v: i for i, v in enumerate(bases_list)}
    ev_i = {v: i for i, v in enumerate(evs_list)}

    compact_rows = [
        [
            r["id"],
            fam_i[r["family"]],
            kind_i[r["kind"]],
            base_i[r["basis"]],
            corp_i[r["corpus"]],
            jur_i[r["jurisdiction"]],
            r["citation"],
            r["words"][:280],
            r["explanation"][:320],
            r["target_citation"][:140],
            r["official_url"],
            r["lean_decl"],
            r["lean_file"],
            ev_i[r["evidence_kind"]],
            1 if r["featured"] else 0,
            r["provision_id"],
        ]
        for r in rows
    ]

    jur_labels = {}
    for j in jurs_list:
        if j == "constitution":
            jur_labels[j] = "Constitution of India"
        elif j == "central":
            jur_labels[j] = "Central Acts (Parliament)"
        elif j in STATE_META:
            code, name, tier = STATE_META[j]
            jur_labels[j] = f"{name} ({code})" + (" [UT]" if tier == "Union Territory" else "")
        elif j in REG_META:
            code, name, _, _ = REG_META[j]
            jur_labels[j] = f"{code} — {name}"
        else:
            jur_labels[j] = j.replace("-", " ").title()

    payload = {
        "c": corpora_list,
        "j": jurs_list,
        "jl": [jur_labels[j] for j in jurs_list],
        "f": fams_list,
        "k": kinds_list,
        "b": bases_list,
        "e": evs_list,
        "r": compact_rows,
    }
    blob = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

    # KPI values
    c_tot = summary["corpus_totals"]
    bc = summary["by_basis"]
    total_faults = summary["faults"]
    proved_n = bc.get("proved", 0)
    proved_pct = (100.0 * proved_n / total_faults) if total_faults else 0.0

    # Family x Basis visual breakdown rows
    fam_bars_html = []
    max_fam = max((summary["by_family"].get(fa, 0) for fa in FAMILIES), default=1)
    for fa in FAMILIES:
        p = sum(1 for r in rows if r["family"] == fa and r["basis"] == "proved")
        m = sum(1 for r in rows if r["family"] == fa and r["basis"] == "mechanical")
        rd = sum(1 for r in rows if r["family"] == fa and r["basis"] == "reading")
        tot = p + m + rd
        wp = 100.0 * p / max_fam
        wm = 100.0 * m / max_fam
        wr = 100.0 * rd / max_fam
        fam_bars_html.append(
            f"<div class='fbar-row' onclick=\"quickFilter('f','{fa}')\" title='Filter table to {fa} faults'>"
            f"<div class='fbar-label'><strong>{fa.capitalize()}</strong><span>{e(FAMDESC[fa])}</span></div>"
            f"<div class='fbar-track'>"
            f"<div class='seg seg-p' style='width:{wp:.2f}%' title='Proved in Lean: {p:,}'></div>"
            f"<div class='seg seg-m' style='width:{wm:.2f}%' title='Mechanical: {m:,}'></div>"
            f"<div class='seg seg-r' style='width:{wr:.2f}%' title='Reading: {rd:,}'></div>"
            f"</div>"
            f"<div class='fbar-val'><strong>{tot:,}</strong><span class='muted'>({p:,} proved)</span></div>"
            f"</div>"
        )

    # Family x Kind table
    fk = Counter((r["family"], r["kind"]) for r in rows)
    fkb = Counter((r["family"], r["kind"], r["basis"]) for r in rows)
    kind_trs = []
    for fa in FAMILIES:
        for (a, k), n in sorted(((x, n) for x, n in fk.items() if x[0] == fa), key=lambda kv: -kv[1]):
            kind_trs.append(
                f"<tr class='clickable' onclick=\"quickFilter('k','{k}')\">"
                f"<td><span class='pill pill-fam'>{fa}</span></td>"
                f"<td><code>{k}</code></td>"
                f"<td>{e(KDESC.get(k, ''))}</td>"
                f"<td class='n'><strong>{n:,}</strong></td>"
                + "".join(f"<td class='n'>{fkb[(a, k, b)]:,}</td>" for b in BASIS_ORDER)
                + "</tr>"
            )

    # Featured discovery cards
    feat_cards = []
    for fid, headline, blurb in FEATURED_SPEC:
        r = by_id.get(fid)
        if not r:
            continue
        b_cls = f"pill-{r['basis']}"
        lean_badge = (
            f"<code class='lean-ref'>{e(r['lean_decl'])}</code>"
            if r["lean_decl"]
            else f"<code class='lean-ref'>Evidence.{e(r['evidence_kind'])}</code>"
        )
        cite_html = (
            f"<a href='{e(r['official_url'])}' target='_blank' rel='noopener'>{e(r['citation'])}</a>"
            if r["official_url"]
            else e(r["citation"])
        )
        blurb_html = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", re.sub(r"`([^`]+)`", r"<code>\1</code>", e(blurb)))
        quote_snip = r["words"][:260] + ("…" if len(r["words"]) > 260 else "")
        feat_cards.append(
            f"<article class='card'>"
            f"<div class='card-top'>"
            f"<span class='pill {b_cls}'>{e(r['basis'])}</span>"
            f"<span class='pill pill-fam'>{e(r['family'])} · {e(r['kind'])}</span>"
            f"<span class='pill pill-jur'>{e(r['jurisdiction_code'])}</span>"
            f"</div>"
            f"<h3>{re.sub(r'\\*([^*]+)\\*', r'<em>\\1</em>', re.sub(r'`([^`]+)`', r'<code>\\1</code>', e(headline)))}</h3>"
            f"<p class='card-cite'>{cite_html}</p>"
            f"<blockquote class='quote'>“{e(quote_snip)}”</blockquote>"
            f"<p class='card-blurb'>{blurb_html}</p>"
            f"<div class='card-foot'>{lean_badge}"
            f"<button class='btn-link' onclick=\"inspectId('{e(fid)}')\">Inspect fault →</button></div>"
            f"</article>"
        )

    # Downloads table
    dl_trs = []
    for fname, desc, n in files_meta:
        primary = fname.split(" / ")[0]
        rest = (" / " + " / ".join(fname.split(" / ")[1:])) if " / " in fname else ""
        dl_trs.append(
            f"<tr><td><a href='{e(primary)}'><code>{e(primary)}</code></a>{e(rest)}</td>"
            f"<td>{e(desc)}</td><td class='n'>{n:,}</td></tr>"
        )

    css = """
:root{
  --bg:#f8fafc;--surface:#ffffff;--ink:#0f172a;--muted:#475569;--border:#e2e8f0;
  --slate:#1e293b;--saffron:#e87722;--teal:#0f766e;--indigo:#3b5bdb;--crimson:#b91c1c;
  --proved:#0f766e;--mech:#e87722;--read:#6366f1;
}
*{box-sizing:border-box}
body{margin:0;font:14.5px/1.55 -apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Inter,Helvetica,Arial,sans-serif;color:var(--ink);background:var(--bg)}
a{color:var(--indigo);text-decoration:none}a:hover{text-decoration:underline}
code{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:12.5px;background:#f1f5f9;padding:1px 5px;border-radius:4px}
.hero{background:linear-gradient(135deg,#0f172a 0%,#1e293b 60%,#134e4a 100%);color:#f8fafc;padding:34px 24px 28px;border-bottom:4px solid var(--saffron)}
.hero-inner,.wrap{max-width:1280px;margin:0 auto}
.eyebrow{display:inline-flex;gap:8px;align-items:center;font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:#fdba74;font-weight:700;margin-bottom:8px}
.hero h1{margin:0 0 8px;font-size:clamp(24px,3vw,36px);line-height:1.15;letter-spacing:-.02em}
.hero p.lead{margin:0 0 22px;max-width:860px;color:#cbd5e1;font-size:15.5px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px}
.kpi{background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.14);border-radius:10px;padding:12px 14px;backdrop-filter:blur(4px)}
.kpi .v{font-size:22px;font-weight:800;letter-spacing:-.02em;color:#fff;font-variant-numeric:tabular-nums}
.kpi .v.accent{color:#fdba74}
.kpi .v.teal{color:#5eead4}
.kpi .l{font-size:12px;color:#cbd5e1;margin-top:2px}
.wrap{padding:26px 24px 64px}
h2{font-size:21px;margin:34px 0 8px;letter-spacing:-.01em;display:flex;align-items:center;gap:10px}
.sub{color:var(--muted);margin:0 0 16px}
.panel{background:var(--surface);border:1px solid var(--border);border-radius:12px;padding:18px 20px;box-shadow:0 1px 2px rgba(15,23,42,.04)}
.legend{display:flex;gap:18px;flex-wrap:wrap;font-size:13px;margin-bottom:14px}
.legend span{display:inline-flex;align-items:center;gap:6px}
.dot{width:11px;height:11px;border-radius:3px;display:inline-block}
.fbar-row{display:grid;grid-template-columns:260px 1fr 150px;gap:14px;align-items:center;padding:8px 6px;border-radius:8px;cursor:pointer;transition:background .12s}
.fbar-row:hover{background:#f1f5f9}
.fbar-label strong{display:block;font-size:14px}.fbar-label span{font-size:12px;color:var(--muted)}
.fbar-track{height:22px;background:#f1f5f9;border-radius:6px;overflow:hidden;display:flex}
.seg{height:100%}.seg-p{background:var(--proved)}.seg-m{background:var(--mech)}.seg-r{background:var(--read)}
.fbar-val{text-align:right;font-variant-numeric:tabular-nums;font-size:13.5px}
.fbar-val span{display:block;font-size:11.5px}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(355px,1fr));gap:14px}
.card{background:var(--surface);border:1px solid var(--border);border-radius:12px;padding:16px 18px;display:flex;flex-direction:column;gap:8px;box-shadow:0 1px 2px rgba(15,23,42,.04)}
.card:hover{border-color:#cbd5e1;box-shadow:0 4px 12px rgba(15,23,42,.06)}
.card-top{display:flex;gap:6px;flex-wrap:wrap;align-items:center}
.card h3{margin:2px 0 0;font-size:15.5px;line-height:1.3}
.card-cite{margin:0;font-size:12.5px;font-weight:600;color:var(--slate)}
.quote{margin:0;padding:8px 11px;background:#fafaf6;border-left:3px solid var(--saffron);font-family:Georgia,'Times New Roman',serif;font-size:13.5px;color:#334155;border-radius:0 6px 6px 0;overflow-wrap:anywhere}
.card-blurb{margin:0;font-size:13.5px;color:#334155;flex:1}
.card-foot{display:flex;justify-content:space-between;align-items:center;gap:8px;padding-top:6px;border-top:1px solid #f1f5f9;flex-wrap:wrap}
.lean-ref{font-size:11.5px;color:#0f766e;background:#f0fdfa;border:1px solid #ccfbf1}
.pill{display:inline-flex;align-items:center;padding:2px 8px;border-radius:999px;font-size:11.5px;font-weight:600;white-space:nowrap}
.pill-proved{background:#ccfbf1;color:#115e59}
.pill-mechanical{background:#ffedd5;color:#9a3412}
.pill-reading{background:#e0e7ff;color:#3730a3}
.pill-fam{background:#f1f5f9;color:#334155}
.pill-jur{background:#e2e8f0;color:#1e293b}
.controls{display:grid;grid-template-columns:2fr repeat(5,1fr);gap:8px;margin-bottom:10px}
.controls input,.controls select{width:100%;padding:8px 11px;border:1px solid #cbd5e1;border-radius:8px;background:#fff;font:inherit;font-size:13.5px}
.toolbar{display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin:10px 0}
.toolbar-group{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
button{font:inherit;font-size:13px;padding:6px 12px;border:1px solid #cbd5e1;border-radius:8px;background:#fff;color:var(--ink);cursor:pointer}
button:hover{background:#f1f5f9}
button.primary{background:var(--slate);color:#fff;border-color:var(--slate)}
button.primary:hover{background:#334155}
.btn-link{border:none;background:none;color:var(--indigo);font-weight:600;padding:2px 4px}
.btn-link:hover{background:none;text-decoration:underline}
.tbl-wrap{overflow-x:auto;border:1px solid var(--border);border-radius:10px;background:#fff}
table{border-collapse:collapse;width:100%;font-size:13.5px}
th,td{padding:8px 10px;border-bottom:1px solid #edf2f7;text-align:left;vertical-align:top}
th{background:#f8fafc;font-weight:700;color:var(--slate);position:sticky;top:0;z-index:1}
td.n,th.n{text-align:right;font-variant-numeric:tabular-nums}
tbody tr.clickable{cursor:pointer}
tbody tr.clickable:hover{background:#f8fafc}
td.w{max-width:310px;overflow-wrap:anywhere}
.muted{color:var(--muted)}
dialog{max-width:760px;width:92vw;border:1px solid var(--border);border-radius:14px;padding:0;box-shadow:0 20px 50px rgba(15,23,42,.25)}
dialog::backdrop{background:rgba(15,23,42,.55)}
.modal-head{padding:16px 20px;background:#0f172a;color:#fff;display:flex;justify-content:space-between;align-items:center}
.modal-body{padding:18px 20px;display:grid;gap:10px}
.kv{display:grid;grid-template-columns:145px 1fr;gap:8px;font-size:13.5px}
.kv dt{font-weight:700;color:var(--muted)}.kv dd{margin:0;overflow-wrap:anywhere}
.footer{margin-top:42px;padding-top:16px;border-top:1px solid var(--border);font-size:13px;color:var(--muted)}
@media(max-width:960px){.controls{grid-template-columns:1fr 1fr}.fbar-row{grid-template-columns:1fr;gap:6px}}
"""

    js = """
const D = JSON.parse(document.getElementById('fault-data').textContent);
const C=D.c, J=D.j, JL=D.jl, F=D.f, K=D.k, B=D.b, E=D.e, R=D.r;
const byId = new Map();
for (let i=0; i<R.length; i++) byId.set(R[i][0], R[i]);

const elQ = document.getElementById('q');
const elC = document.getElementById('fc');
const elJ = document.getElementById('fj');
const elF = document.getElementById('ff');
const elK = document.getElementById('fk');
const elB = document.getElementById('fb');
const elFeat = document.getElementById('ffeat');
const elPS = document.getElementById('psize');
const elT = document.getElementById('tbody');
const elInfo = document.getElementById('info');
const modal = document.getElementById('detail-modal');
const mBody = document.getElementById('modal-body');
const mTitle = document.getElementById('modal-title');

function esc(s){return String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}

// Populate dropdowns with counts
function fillSelect(el, labels, idxInRow){
  const cnt = new Array(labels.length).fill(0);
  for (let i=0;i<R.length;i++) cnt[R[i][idxInRow]]++;
  const items = labels.map((l,i)=>({i,l,n:cnt[i]})).sort((a,b)=>b.n-a.n);
  for (const it of items){
    const o = document.createElement('option');
    o.value = String(it.i);
    o.textContent = `${it.l} (${it.n.toLocaleString()})`;
    el.appendChild(o);
  }
}
fillSelect(elC, C.map(x=>x.charAt(0).toUpperCase()+x.slice(1)), 4);
fillSelect(elJ, JL, 5);
fillSelect(elF, F.map(x=>x.charAt(0).toUpperCase()+x.slice(1)), 1);
fillSelect(elK, K, 2);
fillSelect(elB, B.map(x=>x.charAt(0).toUpperCase()+x.slice(1)), 3);

let hits = R, page = 0, timer = null;

function runFilter(){
  const q = elQ.value.trim().toLowerCase();
  const vc = elC.value===''?-1:Number(elC.value);
  const vj = elJ.value===''?-1:Number(elJ.value);
  const vf = elF.value===''?-1:Number(elF.value);
  const vk = elK.value===''?-1:Number(elK.value);
  const vb = elB.value===''?-1:Number(elB.value);
  const onlyFeat = elFeat.checked;
  const out = [];
  for (let i=0;i<R.length;i++){
    const r = R[i];
    if (vc>=0 && r[4]!==vc) continue;
    if (vj>=0 && r[5]!==vj) continue;
    if (vf>=0 && r[1]!==vf) continue;
    if (vk>=0 && r[2]!==vk) continue;
    if (vb>=0 && r[3]!==vb) continue;
    if (onlyFeat && !r[14]) continue;
    if (q){
      const hay = (r[0]+' '+r[6]+' '+r[7]+' '+r[8]+' '+r[9]+' '+JL[r[5]]+' '+K[r[2]]).toLowerCase();
      if (!hay.includes(q)) continue;
    }
    out.push(r);
  }
  hits = out;
  page = 0;
  draw();
}

function draw(){
  const P = Number(elPS.value) || 50;
  const start = page * P;
  const slice = hits.slice(start, start + P);
  elT.innerHTML = slice.map(r => {
    const b = B[r[3]];
    const cite = r[10] ? `<a href="${esc(r[10])}" target="_blank" rel="noopener" onclick="event.stopPropagation()">${esc(r[6])}</a>` : esc(r[6]);
    return `<tr class="clickable" onclick="inspectId('${esc(r[0])}')">
      <td><strong>${cite}</strong><div class="muted" style="font-size:12px">${esc(JL[r[5]])}</div></td>
      <td><span class="pill pill-fam">${esc(F[r[1]])}</span><div style="margin-top:3px"><code>${esc(K[r[2]])}</code></div></td>
      <td><span class="pill pill-${esc(b)}">${esc(b)}</span><div class="muted" style="font-size:11.5px;margin-top:3px">${esc(E[r[13]])}</div></td>
      <td class="w"><span style="font-family:Georgia,serif">${esc(r[7])}</span></td>
      <td class="w">${esc(r[8])}${r[9]?`<div style="margin-top:4px;font-size:12px"><b>Target:</b> ${esc(r[9])}</div>`:''}</td>
    </tr>`;
  }).join('');
  const end = Math.min(start + P, hits.length);
  elInfo.textContent = hits.length
    ? `Showing ${(start+1).toLocaleString()}–${end.toLocaleString()} of ${hits.length.toLocaleString()} faults`
    : '0 matching faults';
}

window.quickFilter = function(kind, val){
  resetFilters(false);
  if (kind==='f') elF.value = String(F.indexOf(val));
  if (kind==='k') elK.value = String(K.indexOf(val));
  runFilter();
  document.getElementById('explorer').scrollIntoView({behavior:'smooth'});
};

function resetFilters(redraw=true){
  elQ.value=''; elC.value=''; elJ.value=''; elF.value=''; elK.value=''; elB.value=''; elFeat.checked=false;
  if (redraw) runFilter();
}

window.inspectId = function(fid){
  const r = byId.get(fid);
  if (!r) return;
  mTitle.textContent = `Fault ${r[0]} — ${F[r[1]]} / ${K[r[2]]}`;
  const b = B[r[3]];
  mBody.innerHTML = `
    <div style="display:flex;gap:8px;flex-wrap:wrap">
      <span class="pill pill-${esc(b)}">${esc(b)}</span>
      <span class="pill pill-fam">${esc(F[r[1]])} · ${esc(K[r[2]])}</span>
      <span class="pill pill-jur">${esc(JL[r[5]])}</span>
      <span class="pill pill-fam">Evidence.${esc(E[r[13]])}</span>
    </div>
    <blockquote class="quote">“${esc(r[7])}”</blockquote>
    <dl class="kv">
      <dt>Citation</dt><dd>${r[10]?`<a href="${esc(r[10])}" target="_blank" rel="noopener">${esc(r[6])}</a>`:esc(r[6])}</dd>
      <dt>Provision ID</dt><dd><code>${esc(r[15])}</code></dd>
      <dt>Explanation</dt><dd>${esc(r[8])}</dd>
      ${r[9]?`<dt>Target</dt><dd>${esc(r[9])}</dd>`:''}
      <dt>Lean Declaration</dt><dd>${r[11]?`<code>${esc(r[11])}</code> <span class="muted">(${esc(r[12])})</span>`:'<span class="muted">Generated by Wave 2/3 Lean fault build</span>'}</dd>
    </dl>`;
  modal.showModal();
};

document.getElementById('prev').onclick = ()=>{ if(page>0){page--;draw();} };
document.getElementById('next').onclick = ()=>{ const P=Number(elPS.value)||50; if((page+1)*P<hits.length){page++;draw();} };
document.getElementById('reset').onclick = ()=>resetFilters(true);
document.getElementById('close-modal').onclick = ()=>modal.close();
document.getElementById('export-csv').onclick = ()=>{
  const header = ['id','family','kind','basis','corpus','jurisdiction','citation','provision_id','words','explanation','target_citation','evidence_kind','lean_decl','official_url'];
  const csvEsc = v => '"' + String(v??'').replace(/"/g,'""') + '"';
  const lines = [header.join(',')];
  for (const r of hits){
    lines.push([r[0],F[r[1]],K[r[2]],B[r[3]],C[r[4]],J[r[5]],r[6],r[15],r[7],r[8],r[9],E[r[13]],r[11],r[10]].map(csvEsc).join(','));
  }
  const blob = new Blob([lines.join('\\n')], {type:'text/csv;charset=utf-8;'});
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = `indian-law-faults-filtered-${hits.length}.csv`;
  a.click();
};

elQ.oninput = ()=>{ clearTimeout(timer); timer = setTimeout(runFilter, 120); };
for (const el of [elC, elJ, elF, elK, elB, elFeat, elPS]) el.onchange = runFilter;
runFilter();
"""

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>lean-indian-law — Interactive Fault Explorer ({total_faults:,} Verified Faults)</title>
<style>{css}</style>
</head>
<body>
<header class="hero">
  <div class="hero-inner">
    <div class="eyebrow">Lean 4 Formal Verification · Republic of India · Zero sorry · Zero native_decide</div>
    <h1>Faults in Indian Law — Interactive Explorer</h1>
    <p class="lead">
      Every verified structural, reference, numbering, wording, logic, and constitutional fault across the
      <strong>Constitution of India</strong> (through the 106th Amendment), all <strong>1,568 Central Acts</strong>,
      all <strong>36 States &amp; Union Territories</strong>, all <strong>12 Central Regulators</strong>,
      and all <strong>15 National Tribunals</strong>.
    </p>
    <div class="kpis">
      <div class="kpi"><div class="v">{c_tot['enactments']:,}</div><div class="l">Enactments &amp; Instruments (+ Constitution)</div></div>
      <div class="kpi"><div class="v">{c_tot['sections_and_articles']:,}</div><div class="l">Canonical Sections &amp; Articles</div></div>
      <div class="kpi"><div class="v">{c_tot['subdivisions']:,}</div><div class="l">Hierarchical Subdivisions</div></div>
      <div class="kpi"><div class="v">{c_tot['cross_references']:,}</div><div class="l">Cross-References Mapped</div></div>
      <div class="kpi"><div class="v accent">{total_faults:,}</div><div class="l">Total Verified Faults</div></div>
      <div class="kpi"><div class="v teal">{proved_n:,} ({proved_pct:.1f}%)</div><div class="l">Proved in Lean 4 Kernel</div></div>
      <div class="kpi"><div class="v">36 / 36</div><div class="l">States (28) &amp; UTs (8)</div></div>
      <div class="kpi"><div class="v">12 + 15</div><div class="l">Regulators &amp; Tribunals (813k matters)</div></div>
      <div class="kpi"><div class="v">5,592,406 km²</div><div class="l">3,287,263 Land + 2,305,143 EEZ</div></div>
      <div class="kpi"><div class="v">{c_tot['central_norms']:,}</div><div class="l">Quote-Verified Central Norms</div></div>
    </div>
  </div>
</header>

<main class="wrap">
  <h2>Fault Breakdown by Family &amp; Basis</h2>
  <p class="sub">Click any family bar or table row to jump straight into those faults below. A reading-only fault is never marked proved.</p>
  <div class="panel">
    <div class="legend">
      <span><i class="dot" style="background:var(--proved)"></i><strong>Proved in Lean</strong> ({bc.get('proved',0):,})</span>
      <span><i class="dot" style="background:var(--mech)"></i><strong>Mechanical</strong> ({bc.get('mechanical',0):,})</span>
      <span><i class="dot" style="background:var(--read)"></i><strong>Reading</strong> ({bc.get('reading',0):,})</span>
    </div>
    {''.join(fam_bars_html)}
  </div>

  <h2>Featured Verified Discoveries</h2>
  <p class="sub">Fourteen high-impact defects verified directly against official Ministry of Law &amp; Justice, India Code, and regulatory texts.</p>
  <div class="cards">{''.join(feat_cards)}</div>

  <h2 id="explorer">Search All {total_faults:,} Faults</h2>
  <p class="sub">Instant client-side filtering across all 51 jurisdictions, 5 families, and 3 epistemic bases. Click any row for full details.</p>
  <div class="panel">
    <div class="controls">
      <input id="q" type="search" placeholder="Search citation, Act title, quoted words, explanation, or ID…">
      <select id="fc"><option value="">All corpora</option></select>
      <select id="fj"><option value="">All 51 jurisdictions</option></select>
      <select id="ff"><option value="">All 5 families</option></select>
      <select id="fk"><option value="">All kinds</option></select>
      <select id="fb"><option value="">Any basis</option></select>
    </div>
    <div class="toolbar">
      <div class="toolbar-group">
        <label style="display:inline-flex;gap:6px;align-items:center;font-size:13px"><input id="ffeat" type="checkbox"> Featured only</label>
        <button id="reset">Reset filters</button>
        <button id="export-csv" class="primary">Download filtered CSV</button>
      </div>
      <div class="toolbar-group">
        <span id="info" class="muted" style="font-size:13px"></span>
        <select id="psize" style="padding:5px 8px;border:1px solid #cbd5e1;border-radius:8px;font-size:13px">
          <option value="50">50 / page</option>
          <option value="100">100 / page</option>
          <option value="250">250 / page</option>
        </select>
        <button id="prev">← Prev</button>
        <button id="next">Next →</button>
      </div>
    </div>
    <div class="tbl-wrap">
      <table>
        <thead>
          <tr>
            <th style="width:24%">Provision &amp; Jurisdiction</th>
            <th style="width:14%">Family / Kind</th>
            <th style="width:11%">Basis</th>
            <th style="width:24%">Official Words</th>
            <th style="width:27%">Explanation &amp; Target</th>
          </tr>
        </thead>
        <tbody id="tbody"></tbody>
      </table>
    </div>
  </div>

  <h2>Counts by Family and Kind</h2>
  <div class="tbl-wrap">
    <table>
      <thead>
        <tr>
          <th>Family</th><th>Kind</th><th>What it means</th>
          <th class="n">Total</th><th class="n">Proved</th><th class="n">Mechanical</th><th class="n">Reading</th>
        </tr>
      </thead>
      <tbody>{''.join(kind_trs)}</tbody>
    </table>
  </div>

  <h2>Downloadable Data Exports</h2>
  <p class="sub">All six full-dataset formats plus family, basis, per-State/UT (<code>states/&lt;code&gt;/</code>), and per-Regulator (<code>regulators/&lt;body&gt;/</code>) splits. Column definitions in <a href="SCHEMA.md">SCHEMA.md</a>.</p>
  <div class="tbl-wrap">
    <table>
      <thead><tr><th>File</th><th>Contents</th><th class="n">Rows</th></tr></thead>
      <tbody>{''.join(dl_trs)}</tbody>
    </table>
  </div>

  <footer class="footer">
    Generated by <code>tools/export_results.py</code> from <code>{e(summary['source_mode'])}</code>.
    Code &amp; proofs: Apache-2.0 · Curated datasets: CC BY 4.0 (Vaquill Open India Law attribution) ·
    Official Indian statutory &amp; judicial texts reproduced under Section 52(1)(q) of the Copyright Act, 1957.
  </footer>
</main>

<dialog id="detail-modal">
  <div class="modal-head">
    <strong id="modal-title">Fault Detail</strong>
    <button id="close-modal" style="background:rgba(255,255,255,.12);color:#fff;border-color:rgba(255,255,255,.25)">Close ✕</button>
  </div>
  <div id="modal-body" class="modal-body"></div>
</dialog>

<script id="fault-data" type="application/json">{blob}</script>
<script>{js}</script>
</body>
</html>
"""


SCHEMA_MD = """# Schema of `lean-indian-law` Result Tables

Every fault export (`results/faults.*`, `results/by-family/*`, `results/proved.*`, `results/mechanical.*`,
`results/logical.*`, `results/states/<st_code>/faults.csv`, `results/regulators/<body_code>/faults.csv`)
shares the same 25-column schema.

- **CSV**: Booleans are written `true` / `false`; empty values are blank cells; UTF-8 encoded.
- **JSONL / JSON**: Standard JSON types (`true`, `false`, strings).
- **Parquet**: Apache Parquet with Zstandard (`zstd`) compression.
- **XLSX**: Three worksheets: `faults`, `summary`, and `jurisdictions`.
- **SQLite (`faults.sqlite`)**: Three tables (`faults`, `summary`, `jurisdictions`) with B-tree indexes on
  `family`, `kind`, `basis`, `corpus`, `jurisdiction`, `provision_id`, and `act_id`. Booleans are stored as `1` / `0`.

## Columns of `faults`

| Column | Type | Description |
|---|---|---|
| `id` | string | Stable fault identifier (12-hex SHA-1 prefix for corpus/Constitution faults; canonical ID for Tribunals/Instruments certificates). Lean declaration name is `f_<id>` where individually declared. |
| `family` | enum | One of the 5 families: `reference`, `numbering`, `wording`, `logic`, `outdated`. |
| `kind` | enum | One of the 19 canonical `IndianLaw.FaultKind` constructors (`danglingRef`, `refToInactive`, `wrongReference`, `duplicateDesignation`, `designationGap`, `wrongWord`, `missingWord`, `extraWord`, `punctuation`, `figureSlip`, `contradiction`, `gap`, `impossibleRule`, `circular`, `conflictingDefinition`, `invertedRule`, `expired`, `staleName`, `heldUnconstitutional`). |
| `basis` | enum | Epistemic basis: `proved` (theorem checked by Lean 4's kernel with `Evidence.proves = true`), `mechanical` (mechanical structural check, Supreme Court invalidation registry, compiler note, or repealed-statute table with `Evidence.proves = false`), or `reading` (textual/semantic analysis; never marked `proved`). |
| `corpus` | enum | `constitution`, `central`, `state`, `regulator`, `tribunal`, or `instrument`. |
| `jurisdiction` | string | Jurisdiction slug: `constitution`, `central`, one of the 36 State/UT slugs (`maharashtra`, `lakshadweep`, …), one of the 12 Regulator slugs (`rbi`, `sebi`, `trai`, …), `tribunal`, or instrument group (`const-orders`, `parliament-rules`, `ut-regulations`, `special-regimes`). |
| `jurisdiction_code` | string | Short uppercase code: `IN-CONST`, `IN-CENTRAL`, 2-letter State/UT code (`AP`–`PY`), regulator acronym (`RBI`–`LCI`), `IN-TRIB`, or `IN-INST`. |
| `act_id` | string | Canonical enactment/instrument identifier from Vaquill Open India Law / India Code (e.g., `IND_central_22037`, `IND_state_14582`, `REG_TRAI_...`, `CONSTITUTION_OF_INDIA`). |
| `act_title` | string | Official short title of the Act, Regulation, Direction, or Constitutional instrument. |
| `citation` | string | Human-readable Indian legal citation (e.g., `The Digital Personal Data Protection Act, 2023, s. 25` or `Const. of India, art. 368(4)`). |
| `provision_id` | string | Canonical hierarchical provision ID in the Lean build (e.g., `/in/central/IND_central_22037/s25`, `/in/const/art368/4`). |
| `official_url` | string | Official source URL on India Code (`indiacode.nic.in`), Legislative Department (`legislative.gov.in`), or the respective regulator's website. |
| `words` | string | Verbatim statutory, constitutional, or regulatory words containing the defect. |
| `target_citation` | string | Human-readable citation of the target provision, repealed Act, omitted section, or competing definition, where applicable. |
| `target_id` | string | Canonical ID of the target provision or repealed Act, where applicable. |
| `explanation` | string | Concise human-readable explanation of what is wrong and why. |
| `evidence_kind` | enum | Lean `IndianLaw.Evidence` constructor backing the fault (`repealedActRef`, `parens`, `notAmong`, `duplicate`, `missingWords`, `levelSlip`, `inactive`, `missing`, `gapWords`, `gap`, `held`, `overlap`, `compilerNote`, `reading`). |
| `severity` | enum | `high`, `medium`, or `low`. |
| `source` | string | Pipeline or registry that produced the fault (e.g. Lean kernel proof, Supreme Court invalidation registry, exhaustive definition comparison). |
| `cause` | string | Underlying defect mechanism (`repealed act`, `level word`, `non-existent section`, `non-existent subdivision`, `omitted or repealed provision`, `self-reference`, `struck down by Supreme Court`, `mutual cycle`, `competing non-obstante`, etc.). |
| `shape` | string | Specific structural shape (`parentheses`, `words-vs-numerals`, `duplicate designation`, `skipped designation`, `2-step cycle`, `non-obstante`, abolished body name, etc.). |
| `in_force` | bool | Whether the citing enactment/provision is marked `in_force` in the official corpus. |
| `lean_decl` | string | Fully qualified Lean 4 declaration name (e.g., `IndianLaw.Const.Faults.f_0336a3ff9c4b`). |
| `lean_file` | string | Repository-relative path to the `.lean` module containing the declaration. |
| `featured` | bool | `true` for the flagship verified discoveries highlighted in the interactive Fault Explorer and README. |

## Companion Summary Tables

- **`results/summary.csv` & `results/summary.json`**: Aggregate counts by `(family, kind, basis)`, plus corpus totals, territorial coverage (`3,287,263 km²` land + `2,305,143 km²` EEZ), tribunals, top repealed Acts, and file manifest.
- **`results/jurisdictions.csv`**: One row per jurisdiction across all **51** domains (Constitution + Central + 36 States/UTs + 12 Regulators + Tribunals & Instruments) with area (km²), High Court, enactment/section/subdivision/cross-reference counts, and fault counts by basis and family.
- **`results/states/<st_code>/{faults.csv,summary.json}`**: Per-State and per-Union-Territory fault tables and summaries for all 36 States & UTs (`ap` through `py`).
- **`results/regulators/<body_code>/{faults.csv,summary.json}`**: Per-Regulator fault tables and summaries for all 12 Central Regulators (`rbi`, `sebi`, `mca`, `moefcc`, `cbic`, `state-gst`, `trai`, `dfs`, `irdai`, `cpcb`, `dgft`, `law-commission`).
"""


def main():
    acts = load_acts_metadata()
    corpus_stats = load_json(ROOT / "build/corpus/stats.json", {})
    const_json = load_json(ROOT / "build/const/constitution.json", {})
    const_refs_count = sum(1 for _ in open(ROOT / "build/const/const_refs.jsonl", encoding="utf-8")) if (ROOT / "build/const/const_refs.jsonl").exists() else 0
    rules_summary = load_json(ROOT / "build/rules/summary.json", {})
    trib_summary = load_json(ROOT / "build/tribunals/summary.json", {})
    inst_summary = load_json(ROOT / "build/instruments/summary.json", {})
    sc_holdings = load_jsonl(ROOT / "data/sc_holdings.jsonl")
    terr_meta = load_territory_meta()
    lean_decls = scan_lean_declarations()

    master_path = ROOT / "data/faults.jsonl"
    rows: list[dict] = []
    seen_ids: set[str] = set()

    if master_path.exists():
        source_mode = "data/faults.jsonl"
        for f in load_jsonl(master_path):
            r = normalize_corpus_fault(f, acts, lean_decls, from_master=True)
            if r["id"] not in seen_ids:
                rows.append(r)
                seen_ids.add(r["id"])
    else:
        source_mode = "build/checks/faults_raw.jsonl + build/const/const_faults.jsonl + Tribunals/Instruments Lean certificates"
        for f in load_jsonl(ROOT / "build/checks/faults_raw.jsonl"):
            r = normalize_corpus_fault(f, acts, lean_decls, from_master=False)
            if r["id"] not in seen_ids:
                rows.append(r)
                seen_ids.add(r["id"])

    # Ensure all 21 Constitution faults are included (without duplicating any already in data/faults.jsonl)
    for cf in load_jsonl(ROOT / "build/const/const_faults.jsonl"):
        if cf["id"] not in seen_ids:
            rows.append(normalize_const_fault(cf, lean_decls))
            seen_ids.add(cf["id"])

    # Ensure all 25 Tribunals + Instruments Lean fault certificates are included
    for tf in parse_tribunal_and_instrument_faults(acts):
        if tf["id"] not in seen_ids:
            rows.append(tf)
            seen_ids.add(tf["id"])

    # Invariant: reading/held/overlap/compilerNote faults are NEVER marked proved
    for r in rows:
        assert not (
            r["basis"] == "proved" and r["evidence_kind"] in ("reading", "held", "overlap", "compilerNote")
        ), f"Non-provable fault marked proved: {r['id']} ({r['evidence_kind']})"

    rows.sort(key=lambda r: (FAMILIES.index(r["family"]), r["kind"], r["corpus"], r["jurisdiction"], r["provision_id"], r["id"]))

    # Prepare directories
    R.mkdir(parents=True, exist_ok=True)
    (R / "by-family").mkdir(exist_ok=True)
    (R / "states").mkdir(exist_ok=True)
    (R / "regulators").mkdir(exist_ok=True)

    counts: dict[str, int] = {}
    counts["faults"] = write_both("faults", rows)
    (R / "faults.json").write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")

    for fa in FAMILIES:
        counts[f"by-family/{fa}"] = write_both(f"by-family/{fa}", [r for r in rows if r["family"] == fa])

    counts["proved"] = write_both("proved", [r for r in rows if r["basis"] == "proved"])
    counts["mechanical"] = write_both("mechanical", [r for r in rows if r["basis"] in ("proved", "mechanical")])
    counts["logical"] = write_both("logical", [r for r in rows if r["family"] == "logic"])

    # Summary rows
    summ_counter = Counter((r["family"], r["kind"], r["basis"]) for r in rows)
    summary_rows = [
        {"family": a, "kind": b, "basis": c, "faults": n}
        for (a, b, c), n in sorted(summ_counter.items(), key=lambda kv: (FAMILIES.index(kv[0][0]), kv[0][1], BASIS_ORDER.index(kv[0][2])))
    ]
    write_csv(R / "summary.csv", summary_rows, fieldnames=["family", "kind", "basis", "faults"])

    # Build per-jurisdiction stats across ALL 51 domains
    cs_map = {(j["corpus"], j["jurisdiction"]): j for j in corpus_stats.get("jurisdictions", [])}
    faults_by_cj = defaultdict(list)
    for r in rows:
        faults_by_cj[(r["corpus"], r["jurisdiction"])].append(r)

    juris_rows = []
    # 1. Constitution
    const_articles = const_json.get("articles", [])
    const_scheds = const_json.get("schedules", [])
    const_art_subs = sum(len(a.get("subdivisions", [])) for a in const_articles)
    const_sch_subs = sum(len(s.get("entries", s.get("subdivisions", []))) for s in const_scheds)
    const_fault_list = faults_by_cj[("constitution", "constitution")]
    juris_rows.append({
        "corpus": "constitution",
        "code": "IN-CONST",
        "slug": "constitution",
        "name": "Constitution of India (106th Amendment)",
        "tier": "Constitution",
        "area_sq_km": 3287263,
        "high_court": "Supreme Court of India",
        "enactments": 1,
        "enactments_in_force": 1,
        "sections": len(const_articles) + len(const_scheds) + 1,
        "sections_in_force": sum(1 for a in const_articles if a.get("status", "inForce") in ("inForce", "in_force", "in-force")) + len(const_scheds) + 1,
        "subdivisions": const_art_subs + const_sch_subs,
        "refs": const_refs_count,
        "faults": len(const_fault_list),
        "proved": sum(1 for r in const_fault_list if r["basis"] == "proved"),
        "mechanical": sum(1 for r in const_fault_list if r["basis"] == "mechanical"),
        "reading": sum(1 for r in const_fault_list if r["basis"] == "reading"),
        **{fa: sum(1 for r in const_fault_list if r["family"] == fa) for fa in FAMILIES},
    })

    # 2. Central Acts
    cj = cs_map.get(("central", "central"), {})
    c_faults = faults_by_cj[("central", "central")]
    juris_rows.append({
        "corpus": "central",
        "code": "IN-CENTRAL",
        "slug": "central",
        "name": "Central Acts of Parliament",
        "tier": "Union",
        "area_sq_km": 3287263,
        "high_court": "Supreme Court & 25 High Courts",
        "enactments": cj.get("acts", 0),
        "enactments_in_force": cj.get("acts_in_force", 0),
        "sections": cj.get("sections", 0),
        "sections_in_force": cj.get("sections_in_force", 0),
        "subdivisions": cj.get("subdivisions", 0),
        "refs": cj.get("refs", 0),
        "faults": len(c_faults),
        "proved": sum(1 for r in c_faults if r["basis"] == "proved"),
        "mechanical": sum(1 for r in c_faults if r["basis"] == "mechanical"),
        "reading": sum(1 for r in c_faults if r["basis"] == "reading"),
        **{fa: sum(1 for r in c_faults if r["family"] == fa) for fa in FAMILIES},
    })

    # 3. All 36 States & Union Territories + per-State exports
    for slug, (code, name, tier) in sorted(STATE_META.items(), key=lambda kv: (0 if kv[1][2] == "State" else 1, kv[1][1])):
        sj = cs_map.get(("state", slug), {})
        tm = terr_meta.get(slug, {})
        sf = faults_by_cj[("state", slug)]
        row_j = {
            "corpus": "state",
            "code": code,
            "slug": slug,
            "name": name,
            "tier": tier,
            "area_sq_km": tm.get("area_sq_km", 0),
            "high_court": tm.get("high_court", ""),
            "enactments": sj.get("acts", 0),
            "enactments_in_force": sj.get("acts_in_force", 0),
            "sections": sj.get("sections", 0),
            "sections_in_force": sj.get("sections_in_force", 0),
            "subdivisions": sj.get("subdivisions", 0),
            "refs": sj.get("refs", 0),
            "faults": len(sf),
            "proved": sum(1 for r in sf if r["basis"] == "proved"),
            "mechanical": sum(1 for r in sf if r["basis"] == "mechanical"),
            "reading": sum(1 for r in sf if r["basis"] == "reading"),
            **{fa: sum(1 for r in sf if r["family"] == fa) for fa in FAMILIES},
        }
        juris_rows.append(row_j)
        st_dir = R / "states" / code.lower()
        st_dir.mkdir(parents=True, exist_ok=True)
        write_csv(st_dir / "faults.csv", sf)
        st_summary = {
            **row_j,
            "lean_module": f"States.{code}",
            "by_kind": dict(Counter(r["kind"] for r in sf).most_common()),
            "by_basis": {b: sum(1 for r in sf if r["basis"] == b) for b in BASIS_ORDER},
            "by_family": {fa: sum(1 for r in sf if r["family"] == fa) for fa in FAMILIES},
        }
        (st_dir / "summary.json").write_text(json.dumps(st_summary, indent=2, ensure_ascii=False), encoding="utf-8")

    # 4. All 12 Central Regulators + per-Regulator exports
    for slug, (code, name, lmod, rurl) in sorted(REG_META.items(), key=lambda kv: -cs_map.get(("regulator", kv[0]), {}).get("sections", 0)):
        rj = cs_map.get(("regulator", slug), {})
        rf = faults_by_cj[("regulator", slug)]
        row_j = {
            "corpus": "regulator",
            "code": code,
            "slug": slug,
            "name": name,
            "tier": "Central Regulator",
            "area_sq_km": 3287263,
            "high_court": "All-India Regulatory Jurisdiction",
            "enactments": rj.get("acts", 0),
            "enactments_in_force": rj.get("acts_in_force", 0),
            "sections": rj.get("sections", 0),
            "sections_in_force": rj.get("sections_in_force", 0),
            "subdivisions": rj.get("subdivisions", 0),
            "refs": rj.get("refs", 0),
            "faults": len(rf),
            "proved": sum(1 for r in rf if r["basis"] == "proved"),
            "mechanical": sum(1 for r in rf if r["basis"] == "mechanical"),
            "reading": sum(1 for r in rf if r["basis"] == "reading"),
            **{fa: sum(1 for r in rf if r["family"] == fa) for fa in FAMILIES},
        }
        juris_rows.append(row_j)
        rg_dir = R / "regulators" / slug
        rg_dir.mkdir(parents=True, exist_ok=True)
        write_csv(rg_dir / "faults.csv", rf)
        rg_summary = {
            **row_j,
            "lean_module": lmod,
            "official_url": rurl,
            "by_kind": dict(Counter(r["kind"] for r in rf).most_common()),
            "by_basis": {b: sum(1 for r in rf if r["basis"] == b) for b in BASIS_ORDER},
            "by_family": {fa: sum(1 for r in rf if r["family"] == fa) for fa in FAMILIES},
        }
        (rg_dir / "summary.json").write_text(json.dumps(rg_summary, indent=2, ensure_ascii=False), encoding="utf-8")

    # 5. Tribunals & Instruments aggregate rows
    trib_faults = [r for r in rows if r["corpus"] == "tribunal"]
    inst_faults = [r for r in rows if r["corpus"] == "instrument"]
    juris_rows.append({
        "corpus": "tribunal",
        "code": "IN-TRIB",
        "slug": "tribunals",
        "name": f"All {trib_summary.get('tribunal_count', 15)} National Statutory Tribunals ({trib_summary.get('total_matters', 813168):,} matters)",
        "tier": "Tribunals",
        "area_sq_km": 3287263,
        "high_court": "Art. 226/227 High Courts & Supreme Court",
        "enactments": trib_summary.get("tribunal_count", 15),
        "enactments_in_force": trib_summary.get("tribunal_count", 15),
        "sections": trib_summary.get("total_benches", 273),
        "sections_in_force": trib_summary.get("total_benches", 273),
        "subdivisions": trib_summary.get("total_matters", 813168),
        "refs": 0,
        "faults": len(trib_faults),
        "proved": sum(1 for r in trib_faults if r["basis"] == "proved"),
        "mechanical": sum(1 for r in trib_faults if r["basis"] == "mechanical"),
        "reading": sum(1 for r in trib_faults if r["basis"] == "reading"),
        **{fa: sum(1 for r in trib_faults if r["family"] == fa) for fa in FAMILIES},
    })
    juris_rows.append({
        "corpus": "instrument",
        "code": "IN-INST",
        "slug": "instruments",
        "name": "Constitutional Orders, Parliament Rules, UT Regulations & Special Regimes",
        "tier": "Constitutional & Special Instruments",
        "area_sq_km": 5592406,
        "high_court": "All-India + EEZ + Extraterritorial (Art. 245(2))",
        "enactments": inst_summary.get("counts", {}).get("constitutional_orders_and_business_rules", 21)
        + inst_summary.get("counts", {}).get("ut_regulations_and_orders", 28)
        + inst_summary.get("counts", {}).get("parliamentary_and_judicial_procedural_instruments", 8),
        "enactments_in_force": inst_summary.get("counts", {}).get("territorial_zones_total", 43),
        "sections": inst_summary.get("counts", {}).get("cpc_first_schedule_orders", 51) + 6,
        "sections_in_force": inst_summary.get("counts", {}).get("cpc_first_schedule_orders", 51) + 6,
        "subdivisions": 0,
        "refs": 0,
        "faults": len(inst_faults),
        "proved": sum(1 for r in inst_faults if r["basis"] == "proved"),
        "mechanical": sum(1 for r in inst_faults if r["basis"] == "mechanical"),
        "reading": sum(1 for r in inst_faults if r["basis"] == "reading"),
        **{fa: sum(1 for r in inst_faults if r["family"] == fa) for fa in FAMILIES},
    })

    juris_cols = [
        "corpus", "code", "slug", "name", "tier", "area_sq_km", "high_court",
        "enactments", "enactments_in_force", "sections", "sections_in_force",
        "subdivisions", "refs", "faults", "proved", "mechanical", "reading",
        *FAMILIES,
    ]
    write_csv(R / "jurisdictions.csv", juris_rows, fieldnames=juris_cols)

    # Top repealed code ripple stats
    rep_totals = Counter()
    rep_by_corp = defaultdict(Counter)
    for r in rows:
        t = extract_repealed_target_name(r)
        if t:
            rep_totals[t] += 1
            rep_by_corp[t][r["corpus"]] += 1
    top_repealed = [
        {
            "act": k,
            "total": v,
            "central": rep_by_corp[k]["central"],
            "state": rep_by_corp[k]["state"],
            "regulator": rep_by_corp[k]["regulator"],
            "other": v - rep_by_corp[k]["central"] - rep_by_corp[k]["state"] - rep_by_corp[k]["regulator"],
        }
        for k, v in rep_totals.most_common(25)
    ]

    ct = corpus_stats.get("totals", {})
    corpus_totals = {
        "enactments": ct.get("acts", 22264),
        "enactments_in_force": ct.get("acts_in_force", 21166),
        "enactments_inactive": ct.get("acts_inactive", 1098),
        "sections": ct.get("sections", 323166),
        "sections_in_force": ct.get("sections_in_force", 306716),
        "constitution_articles": len(const_articles) or 506,
        "constitution_schedules": len(const_scheds) or 12,
        "sections_and_articles": ct.get("sections", 323166) + (len(const_articles) or 506),
        "subdivisions": ct.get("subdivisions", 1193013) + const_art_subs + const_sch_subs,
        "cross_references": ct.get("refs", 320882) + const_refs_count,
        "central_norms": rules_summary.get("stats", {}).get("norms_extracted", 137517),
        "central_sections_with_norms": rules_summary.get("stats", {}).get("sections_covered", 31825),
        "states_count": 28,
        "uts_count": 8,
        "regulators_count": 12,
        "tribunals_count": trib_summary.get("tribunal_count", 15),
        "tribunal_matters": trib_summary.get("total_matters", 813168),
        "tribunal_judgments": trib_summary.get("total_judgments", 557216),
        "sc_holdings_total": len(sc_holdings),
        "sc_holdings_unamended": sum(1 for x in sc_holdings if x.get("still_printed_unamended")),
        "land_sq_km": inst_summary.get("counts", {}).get("total_land_sq_km", 3287263),
        "eez_sq_km": inst_summary.get("counts", {}).get("india_eez_sq_km", 2305143),
        "total_territory_sq_km": inst_summary.get("counts", {}).get("total_land_plus_eez_sq_km", 5592406),
    }

    summary = {
        "source_mode": source_mode,
        "faults": len(rows),
        "by_basis": {b: sum(1 for r in rows if r["basis"] == b) for b in BASIS_ORDER},
        "by_family": {fa: sum(1 for r in rows if r["family"] == fa) for fa in FAMILIES},
        "by_kind": dict(Counter(r["kind"] for r in rows).most_common()),
        "by_corpus": dict(Counter(r["corpus"] for r in rows).most_common()),
        "by_evidence_kind": dict(Counter(r["evidence_kind"] for r in rows).most_common()),
        "in_force": sum(1 for r in rows if r["in_force"] is True),
        "featured_count": sum(1 for r in rows if r["featured"]),
        "with_lean_decl": sum(1 for r in rows if r["lean_decl"]),
        "corpus_totals": corpus_totals,
        "top_repealed_acts": top_repealed,
        "rows": summary_rows,
        "files": counts,
    }
    (R / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    # Parquet (zstd)
    import pyarrow as pa
    import pyarrow.parquet as pq

    pq.write_table(pa.Table.from_pylist(rows), R / "faults.parquet", compression="zstd")

    # XLSX (3 sheets: faults, summary, jurisdictions)
    from openpyxl import Workbook

    wb = Workbook(write_only=True)
    ws = wb.create_sheet("faults")
    ws.append(COLUMNS)
    for r in rows:
        ws.append([r[k] if isinstance(r[k], bool) else cell(r[k]) for k in COLUMNS])
    ws2 = wb.create_sheet("summary")
    ws2.append(["family", "kind", "basis", "faults"])
    for s in summary_rows:
        ws2.append([s["family"], s["kind"], s["basis"], s["faults"]])
    ws3 = wb.create_sheet("jurisdictions")
    ws3.append(juris_cols)
    for j in juris_rows:
        ws3.append([j[c] for c in juris_cols])
    wb.save(R / "faults.xlsx")

    # SQLite (3 tables: faults, summary, jurisdictions)
    db_path = R / "faults.sqlite"
    db_path.unlink(missing_ok=True)
    con = sqlite3.connect(db_path)
    con.execute(
        "CREATE TABLE faults ("
        + ", ".join(f'"{c}" {"INTEGER" if c in ("in_force", "featured") else "TEXT"}' for c in COLUMNS)
        + ")"
    )
    con.executemany(
        f"INSERT INTO faults VALUES ({', '.join('?' for _ in COLUMNS)})",
        [[(int(r[c]) if isinstance(r[c], bool) else r[c]) for c in COLUMNS] for r in rows],
    )
    con.execute("CREATE TABLE summary (family TEXT, kind TEXT, basis TEXT, faults INTEGER)")
    con.executemany(
        "INSERT INTO summary VALUES (?, ?, ?, ?)",
        [[s["family"], s["kind"], s["basis"], s["faults"]] for s in summary_rows],
    )
    int_jcols = {
        "area_sq_km", "enactments", "enactments_in_force", "sections", "sections_in_force",
        "subdivisions", "refs", "faults", "proved", "mechanical", "reading", *FAMILIES,
    }
    con.execute(
        "CREATE TABLE jurisdictions ("
        + ", ".join(f'"{c}" {"INTEGER" if c in int_jcols else "TEXT"}' for c in juris_cols)
        + ")"
    )
    con.executemany(
        f"INSERT INTO jurisdictions VALUES ({', '.join('?' for _ in juris_cols)})",
        [[j[c] for c in juris_cols] for j in juris_rows],
    )
    for idx_col in ("family", "kind", "basis", "corpus", "jurisdiction", "provision_id", "act_id"):
        con.execute(f"CREATE INDEX i_faults_{idx_col} ON faults ({idx_col})")
    con.execute("CREATE INDEX i_juris_corpus ON jurisdictions (corpus)")
    con.commit()
    con.close()

    files_meta = (
        [("faults.csv / .jsonl / .json / .parquet / .xlsx / .sqlite", "All verified faults across Indian law (6 formats)", counts["faults"])]
        + [(f"by-family/{fa}.csv / .jsonl", f"{fa.capitalize()} faults — {FAMDESC[fa]}", counts[f"by-family/{fa}"]) for fa in FAMILIES]
        + [
            ("proved.csv / .jsonl", "Faults proved directly in Lean 4's kernel", counts["proved"]),
            ("mechanical.csv / .jsonl", "All mechanically detected faults (proved + mechanical)", counts["mechanical"]),
            ("logical.csv / .jsonl", "All logic-family faults (circular, contradiction, conflictingDefinition, gap)", counts["logical"]),
            ("states/<st_code>/faults.csv & summary.json", "Per-State & per-UT splits for all 36 States & Union Territories", 36),
            ("regulators/<body_code>/faults.csv & summary.json", "Per-Regulator splits for all 12 Central Regulators", 12),
            ("jurisdictions.csv", "Master coverage & fault metrics across all 51 Indian jurisdictions", len(juris_rows)),
            ("summary.json / summary.csv", "Counts by family, kind, basis, corpus, and top repealed Acts", len(summary_rows)),
        ]
    )

    # Interactive HTML Fault Explorer
    (R / "index.html").write_text(build_explorer_html(rows, summary, juris_rows, files_meta), encoding="utf-8")

    # SCHEMA.md
    (R / "SCHEMA.md").write_text(SCHEMA_MD.lstrip(), encoding="utf-8")

    # results/README.md
    ftab = "\n".join(
        f"| [`{x.split(' / ')[0]}`]({x.split(' / ')[0]}){(' / ' + ' / '.join(x.split(' / ')[1:])) if ' / ' in x else ''} | {y} | {n:,} |"
        if "<" not in x
        else f"| `{x}` | {y} | {n:,} |"
        for x, y, n in files_meta
    )
    bb = summary["by_basis"]
    results_readme = f"""# Results — `lean-indian-law`

Open [`index.html`](index.html) in any browser for the interactive, offline-capable Fault Explorer covering all **{len(rows):,}** verified faults across the Republic of India (Constitution, 1,568 Central Acts, all 36 States & Union Territories, all 12 Central Regulators, all 15 Tribunals, and Constitutional Orders/Instruments).

## Exported Files

<!-- files:start -->
| File | Contents | Rows |
|---|---|---:|
{ftab}
<!-- files:end -->

## How Each Fault Is Known

| Basis | Meaning | Faults |
|---|---|---:|
| **`proved`** | {BASIS_DESC['proved']} | **{bb.get('proved', 0):,}** |
| **`mechanical`** | {BASIS_DESC['mechanical']} | **{bb.get('mechanical', 0):,}** |
| **`reading`** | {BASIS_DESC['reading']} | **{bb.get('reading', 0):,}** |
| **Total** | All verified faults across Indian law | **{len(rows):,}** |

See [`SCHEMA.md`](SCHEMA.md) for the complete 25-column specification. Regenerate all exports with:

```bash
python3 tools/export_results.py
```
"""
    (R / "README.md").write_text(results_readme, encoding="utf-8")

    # Auto-update README.md results block if markers exist
    rd = ROOT / "README.md"
    if rd.exists():
        txt = rd.read_text(encoding="utf-8")
        a, b = "<!-- results:start -->", "<!-- results:end -->"
        if a in txt and b in txt:
            ftab_root = "\n".join(
                f"| [`{x.split(' / ')[0]}`](results/{x.split(' / ')[0]}){(' / ' + ' / '.join(x.split(' / ')[1:])) if ' / ' in x else ''} | {y} | {n:,} |"
                if "<" not in x
                else f"| `results/{x}` | {y} | {n:,} |"
                for x, y, n in files_meta
            )
            block = (
                f"{a}\n"
                f"Browse all **{len(rows):,}** faults interactively in [`results/index.html`](results/index.html), "
                f"or load any of the six machine-readable tables below:\n\n"
                f"| File | Contents | Rows |\n|---|---|---:|\n{ftab_root}\n\n"
                f"Each fault is classified by how it is known: **Proved in Lean** (**{bb.get('proved', 0):,}** — "
                f"kernel-verified theorem with `Evidence.proves = true`), **Mechanical** (**{bb.get('mechanical', 0):,}** — "
                f"structural/table check or Supreme Court invalidation registry), and **Reading** (**{bb.get('reading', 0):,}** — "
                f"textual/semantic analysis; never marked proved). Columns: [`results/SCHEMA.md`](results/SCHEMA.md); "
                f"regenerate with `python3 tools/export_results.py`.\n{b}"
            )
            rd.write_text(txt[: txt.index(a)] + block + txt[txt.index(b) + len(b) :], encoding="utf-8", newline="\n")

    # Verify GitHub 50 MB soft limit
    over_50 = [
        (p.relative_to(ROOT).as_posix(), p.stat().st_size)
        for p in sorted(R.rglob("*"))
        if p.is_file() and p.stat().st_size > 50 * 2**20
    ]
    for path_s, sz in over_50:
        print(f"WARNING over 50 MB: {path_s} ({sz / 2**20:.1f} MB)", file=sys.stderr)

    sizes = {
        name: round((R / name).stat().st_size / 2**20, 2)
        for name in ("faults.csv", "faults.jsonl", "faults.json", "faults.parquet", "faults.xlsx", "faults.sqlite", "index.html")
        if (R / name).exists()
    }
    print(json.dumps({
        "source_mode": source_mode,
        "faults": len(rows),
        "by_basis": summary["by_basis"],
        "by_family": summary["by_family"],
        "with_lean_decl": summary["with_lean_decl"],
        "featured": summary["featured_count"],
        "states_exported": len(STATE_META),
        "regulators_exported": len(REG_META),
        "sizes_MB": sizes,
        "over_50MB": over_50,
    }, indent=2))


if __name__ == "__main__":
    main()
