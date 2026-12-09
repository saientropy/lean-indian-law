#!/usr/bin/env python3
"""
Indian Parliamentary Bill Linter & Lean 4 Formal Proof Emitter
==============================================================

Lints a draft Indian Parliamentary Bill (structured JSON, plain Lok Sabha /
Bare-Act text, or an enacted Central Act loaded from corpus/parquet) against
Indian Law in force (Constitution of India + 1,568 Central Acts + Supreme Court
of India constitutional invalidation holdings) and emits a self-contained Lean 4
proof module checked directly by Lean's kernel (`decide +kernel` / `rfl`, ZERO
`sorry`, ZERO `native_decide`).

Usage:
    python3 tools/lint_bill.py <bill.json|bill.txt> \\
        [--corpus-dir build/corpus] \\
        [--lean-out BillLint/Report.lean] \\
        [--json-out report.json] \\
        [--md-out report.md] \\
        [--check-lean]

    python3 tools/lint_bill.py --act-id IND_central_22037 \\
        [--corpus-dir build/corpus] \\
        [--md-out examples/bills/dpdp_2023_lint_report.md]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple


REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_PARQUET = Path("/home/antigravity/data_cache/vaquill/in_central_legislation.parquet")
DEFAULT_CONST_JSON = Path("/home/antigravity/data_cache/constitution/constitution_of_india.json")
DEFAULT_SC_HOLDINGS = REPO_ROOT / "data" / "sc_holdings.jsonl"


# ---------------------------------------------------------------------------
# Authoritative Indian Legal Reference Tables (standalone + corpus-augmented)
# ---------------------------------------------------------------------------

REPEALED_ACTS_REGISTRY: List[Dict[str, Any]] = [
    {
        "act_id": "IND_REP_659_1860",
        "canonical_title": "The Indian Penal Code, 1860",
        "patterns": [
            r"\bIndian\s+Penal\s+Code(?:,?\s*1860|\s*\(45\s+of\s+1860\))?",
            r"\bI\.?\s*P\.?\s*C\.?(?:,?\s*1860)?\b",
        ],
        "repealed_by": "The Bharatiya Nyaya Sanhita, 2023 (45 of 2023), s. 358 (w.e.f. 1 July 2024)",
        "successor_act_id": "IND_central_20062",
        "successor_title": "The Bharatiya Nyaya Sanhita, 2023 (45 of 2023)",
        "section_map": {
            "21": "2(28)",
            "24": "2(7)",
            "25": "2(9)",
            "34": "3(5)",
            "120B": "61",
            "124A": "152",
            "153A": "196",
            "186": "221",
            "188": "223",
            "191": "227",
            "192": "228",
            "193": "229",
            "228": "267",
            "295A": "299",
            "302": "103",
            "304A": "106",
            "307": "109",
            "323": "115(2)",
            "354": "74",
            "375": "63",
            "376": "64",
            "379": "303(2)",
            "405": "316",
            "406": "316(2)",
            "415": "318",
            "420": "318(4)",
            "463": "336",
            "464": "335",
            "468": "336(3)",
            "471": "340(2)",
            "498A": "85",
            "499": "356",
            "500": "356(2)",
            "506": "351",
        },
    },
    {
        "act_id": "IND_REP_CRPC_1973",
        "canonical_title": "The Code of Criminal Procedure, 1973",
        "patterns": [
            r"\bCode\s+of\s+Criminal\s+Procedure(?:,?\s*1973|\s*\(2\s+of\s+1974\))?",
            r"\bCr\.?\s*P\.?\s*C\.?(?:,?\s*1973)?\b",
        ],
        "repealed_by": "The Bharatiya Nagarik Suraksha Sanhita, 2023 (46 of 2023), s. 531 (w.e.f. 1 July 2024)",
        "successor_act_id": "IND_central_20099",
        "successor_title": "The Bharatiya Nagarik Suraksha Sanhita, 2023 (46 of 2023)",
        "section_map": {
            "41": "35",
            "91": "94",
            "125": "144",
            "144": "163",
            "154": "173",
            "156": "175",
            "161": "180",
            "164": "183",
            "167": "187",
            "173": "193",
            "195": "215",
            "197": "218",
            "200": "223",
            "202": "225",
            "227": "250",
            "313": "351",
            "320": "359",
            "340": "379",
            "374": "415",
            "389": "430",
            "397": "438",
            "437": "480",
            "438": "482",
            "439": "483",
            "482": "528",
        },
    },
    {
        "act_id": "IND_REP_971_1872",
        "canonical_title": "The Indian Evidence Act, 1872",
        "patterns": [
            r"\bIndian\s+Evidence\s+Act(?:,?\s*1872|\s*\(1\s+of\s+1872\))?",
        ],
        "repealed_by": "The Bharatiya Sakshya Adhiniyam, 2023 (47 of 2023), s. 170 (w.e.f. 1 July 2024)",
        "successor_act_id": "IND_central_20063",
        "successor_title": "The Bharatiya Sakshya Adhiniyam, 2023 (47 of 2023)",
        "section_map": {
            "3": "2",
            "24": "22",
            "25": "23(1)",
            "27": "23 proviso",
            "32": "26",
            "45": "39(1)",
            "45A": "39(2)",
            "61": "56",
            "62": "57",
            "63": "58",
            "65": "60",
            "65A": "62",
            "65B": "63",
            "67A": "66",
            "73A": "72",
            "74": "74(1)",
            "85A": "85",
            "85B": "86",
            "88A": "90",
            "90A": "93",
            "101": "104",
            "114": "119",
            "123": "129",
            "124": "130",
        },
    },
    {
        "act_id": "IND_REP_2832_1956",
        "canonical_title": "The Companies Act, 1956",
        "patterns": [
            r"\bCompanies\s+Act,?\s*1956\b",
        ],
        "repealed_by": "The Companies Act, 2013 (18 of 2013), s. 465",
        "successor_act_id": "IND_central_2114",
        "successor_title": "The Companies Act, 2013 (18 of 2013)",
        "section_map": {
            "3": "2(20)",
            "4": "2(87)",
            "211": "129",
            "224": "139",
            "297": "188",
            "391": "230",
            "397": "241",
            "433": "271",
            "617": "2(45)",
        },
    },
    {
        "act_id": "IND_REP_2248_1940",
        "canonical_title": "The Arbitration Act, 1940",
        "patterns": [
            r"\bArbitration\s+Act,?\s*1940\b",
        ],
        "repealed_by": "The Arbitration and Conciliation Act, 1996 (26 of 1996), s. 85",
        "successor_act_id": "IND_central_1978",
        "successor_title": "The Arbitration and Conciliation Act, 1996 (26 of 1996)",
        "section_map": {"8": "11", "20": "11", "30": "34", "34": "8"},
    },
    {
        "act_id": "IND_REP_3908_1987",
        "canonical_title": "The Mental Health Act, 1987",
        "patterns": [
            r"\bMental\s+Health\s+Act,?\s*1987\b",
        ],
        "repealed_by": "The Mental Healthcare Act, 2017 (10 of 2017), s. 126",
        "successor_act_id": "IND_central_2249",
        "successor_title": "The Mental Healthcare Act, 2017 (10 of 2017)",
        "section_map": {},
    },
    {
        "act_id": "IND_REP_FERA_1973",
        "canonical_title": "The Foreign Exchange Regulation Act, 1973",
        "patterns": [
            r"\bForeign\s+Exchange\s+Regulation\s+Act,?\s*1973\b",
            r"\bFERA,?\s*1973\b",
        ],
        "repealed_by": "The Foreign Exchange Management Act, 1999 (42 of 1999), s. 49",
        "successor_act_id": "IND_central_1988",
        "successor_title": "The Foreign Exchange Management Act, 1999 (42 of 1999)",
        "section_map": {},
    },
    {
        "act_id": "IND_REP_MRTP_1969",
        "canonical_title": "The Monopolies and Restrictive Trade Practices Act, 1969",
        "patterns": [
            r"\bMonopolies\s+and\s+Restrictive\s+Trade\s+Practices\s+Act,?\s*1969\b",
        ],
        "repealed_by": "The Competition Act, 2002 (12 of 2003), s. 66",
        "successor_act_id": "IND_central_2012",
        "successor_title": "The Competition Act, 2002 (12 of 2003)",
        "section_map": {},
    },
    {
        "act_id": "IND_REP_ITA_1922",
        "canonical_title": "The Indian Income-tax Act, 1922",
        "patterns": [
            r"\b(?:Indian\s+)?Income[\-\s]tax\s+Act,?\s*1922\b",
        ],
        "repealed_by": "The Income-tax Act, 1961 (43 of 1961), s. 297",
        "successor_act_id": "IND_central_1469",
        "successor_title": "The Income-tax Act, 1961 (43 of 1961) / Income-tax Act, 2025",
        "section_map": {},
    },
    {
        "act_id": "IND_REP_PCA_1947",
        "canonical_title": "The Prevention of Corruption Act, 1947",
        "patterns": [
            r"\bPrevention\s+of\s+Corruption\s+Act,?\s*1947\b",
        ],
        "repealed_by": "The Prevention of Corruption Act, 1988 (49 of 1988), s. 30",
        "successor_act_id": "IND_central_1934",
        "successor_title": "The Prevention of Corruption Act, 1988 (49 of 1988)",
        "section_map": {},
    },
    {
        "act_id": "IND_REP_TELEGRAPH_1885",
        "canonical_title": "The Indian Telegraph Act, 1885",
        "patterns": [
            r"\bIndian\s+Telegraph\s+Act,?\s*1885\b",
        ],
        "repealed_by": "The Telecommunications Act, 2023 (44 of 2023), s. 62",
        "successor_act_id": "IND_central_22040",
        "successor_title": "The Telecommunications Act, 2023 (44 of 2023)",
        "section_map": {"4": "3", "5": "20"},
    },
    {
        "act_id": "IND_REP_POST_1898",
        "canonical_title": "The Indian Post Office Act, 1898",
        "patterns": [
            r"\bIndian\s+Post\s+Office\s+Act,?\s*1898\b",
        ],
        "repealed_by": "The Post Office Act, 2023 (43 of 2023), s. 16",
        "successor_act_id": "IND_central_22039",
        "successor_title": "The Post Office Act, 2023 (43 of 2023)",
        "section_map": {},
    },
    {
        "act_id": "IND_REP_CPA_1986",
        "canonical_title": "The Consumer Protection Act, 1986",
        "patterns": [
            r"\bConsumer\s+Protection\s+Act,?\s*1986\b",
        ],
        "repealed_by": "The Consumer Protection Act, 2019 (35 of 2019), s. 107",
        "successor_act_id": "IND_central_11412",
        "successor_title": "The Consumer Protection Act, 2019 (35 of 2019)",
        "section_map": {},
    },
    {
        "act_id": "IND_REP_LA_1894",
        "canonical_title": "The Land Acquisition Act, 1894",
        "patterns": [
            r"\bLand\s+Acquisition\s+Act,?\s*1894\b",
        ],
        "repealed_by": "The RFCTLARR Act, 2013 (30 of 2013), s. 114",
        "successor_act_id": "IND_central_2119",
        "successor_title": "The Right to Fair Compensation and Transparency in Land Acquisition, Rehabilitation and Resettlement Act, 2013",
        "section_map": {"4": "11", "6": "19"},
    },
    {
        "act_id": "IND_REP_SICA_1985",
        "canonical_title": "The Sick Industrial Companies (Special Provisions) Act, 1985",
        "patterns": [
            r"\bSick\s+Industrial\s+Companies\s+\(Special\s+Provisions\)\s+Act,?\s*1985\b",
        ],
        "repealed_by": "The Sick Industrial Companies (Special Provisions) Repeal Act, 2003 / Insolvency and Bankruptcy Code, 2016",
        "successor_act_id": "IND_central_2229",
        "successor_title": "The Insolvency and Bankruptcy Code, 2016 (31 of 2016)",
        "section_map": {},
    },
]

# Supreme Court of India struck-down / unconstitutional statutory & constitutional provisions
SC_STRUCK_DOWN_PROVISIONS: List[Dict[str, Any]] = [
    {
        "act_pattern": r"Information\s+Technology\s+Act(?:,?\s*2000)?",
        "act_id": "IND_central_1999",
        "section": "66A",
        "case": "Shreya Singhal v. Union of India, (2015) 5 SCC 1",
        "holding": "Section 66A of the Information Technology Act, 2000 was struck down in its entirety as violative of Article 19(1)(a) of the Constitution (and subsequently omitted by the Jan Vishwas (Amendment of Provisions) Act, 2023).",
        "suggestion": "Replace with a constitutionally valid offence provision such as section 229 of the Bharatiya Nyaya Sanhita, 2023 (45 of 2023) for false evidence.",
    },
    {
        "act_pattern": r"Indian\s+Penal\s+Code(?:,?\s*1860)?",
        "act_id": "IND_REP_659_1860",
        "section": "303",
        "case": "Mithu v. State of Punjab, (1983) 2 SCC 277",
        "holding": "Section 303 IPC (mandatory death sentence for life-convicts) was struck down as violative of Articles 14 and 21 of the Constitution.",
        "suggestion": "Do not re-enact mandatory death sentences; cite section 104 of the Bharatiya Nyaya Sanhita, 2023.",
    },
    {
        "act_pattern": r"Indian\s+Penal\s+Code(?:,?\s*1860)?",
        "act_id": "IND_REP_659_1860",
        "section": "497",
        "case": "Joseph Shine v. Union of India, (2019) 3 SCC 39",
        "holding": "Section 497 IPC (adultery) was struck down as manifestly arbitrary and violative of Articles 14, 15(1), and 21 of the Constitution.",
        "suggestion": "Remove citation to struck-down section 497 IPC.",
    },
    {
        "act_pattern": r"Delhi\s+Special\s+Police\s+Establishment\s+Act(?:,?\s*1946)?",
        "act_id": "IND_central_1337",
        "section": "6A",
        "case": "Subramanian Swamy v. Director, CBI, (2014) 8 SCC 682",
        "holding": "Section 6A of the Delhi Special Police Establishment Act, 1946 (requiring prior approval for Joint Secretary and above) was struck down as violative of Article 14.",
        "suggestion": "Remove citation to struck-down section 6A of the DSPE Act, 1946.",
    },
    {
        "act_pattern": r"Aadhaar.*Act(?:,?\s*2016)?",
        "act_id": "IND_central_2225",
        "section": "57",
        "case": "Justice K.S. Puttaswamy (Aadhaar-5J) v. Union of India, (2019) 1 SCC 1",
        "holding": "Portion of section 57 of the Aadhaar Act, 2016 enabling private body authentication was struck down as unconstitutional.",
        "suggestion": "Remove reliance on struck-down portion of section 57 of the Aadhaar Act, 2016.",
    },
    {
        "act_pattern": r"National\s+Judicial\s+Appointments\s+Commission\s+Act(?:,?\s*2014)?",
        "act_id": "IND_NJAC_2014",
        "section": "*",
        "case": "Supreme Court Advocates-on-Record Ass'n v. Union of India, (2016) 5 SCC 1",
        "holding": "The 99th Constitutional Amendment (Articles 124A–124C) and the NJAC Act, 2014 were struck down as violating judicial independence (Basic Structure).",
        "suggestion": "Remove reference to the struck-down NJAC Act, 2014.",
    },
    {
        "act_pattern": r"National\s+Tax\s+Tribunal\s+Act(?:,?\s*2005)?",
        "act_id": "IND_central_2005_NTT",
        "section": "*",
        "case": "Madras Bar Association v. Union of India, (2014) 10 SCC 1",
        "holding": "The National Tax Tribunal Act, 2005 was struck down in its entirety as violating the Basic Structure (separation of powers and judicial independence).",
        "suggestion": "Remove reference to the struck-down National Tax Tribunal Act, 2005.",
    },
    {
        "act_pattern": r"Constitution(?:\s+of\s+India)?",
        "act_id": "IND_CONST",
        "section": "368(4)",
        "case": "Minerva Mills Ltd. v. Union of India, (1980) 3 SCC 625",
        "holding": "Clauses (4) and (5) of Article 368 (inserted by the 42nd Amendment) were struck down as destroying the Basic Structure of the Constitution.",
        "suggestion": "Do not rely on struck-down Article 368(4)/(5).",
    },
    {
        "act_pattern": r"Constitution(?:\s+of\s+India)?",
        "act_id": "IND_CONST",
        "section": "368(5)",
        "case": "Minerva Mills Ltd. v. Union of India, (1980) 3 SCC 625",
        "holding": "Clauses (4) and (5) of Article 368 were struck down as violating the Basic Structure of the Constitution.",
        "suggestion": "Do not rely on struck-down Article 368(4)/(5).",
    },
    {
        "act_pattern": r"Constitution(?:\s+of\s+India)?",
        "act_id": "IND_CONST",
        "section": "323A(2)(d)",
        "case": "L. Chandra Kumar v. Union of India, (1997) 3 SCC 261",
        "holding": "Article 323A(2)(d) and Article 323B(3)(d) were struck down to the extent they excluded High Court writ jurisdiction under Articles 226/227.",
        "suggestion": "Preserve High Court judicial review under Articles 226/227.",
    },
    {
        "act_pattern": r"Constitution(?:\s+of\s+India)?",
        "act_id": "IND_CONST",
        "section": "124A",
        "case": "Supreme Court Advocates-on-Record Ass'n v. Union of India, (2016) 5 SCC 1",
        "holding": "Articles 124A, 124B, and 124C (99th Amendment) were struck down as violating judicial independence.",
        "suggestion": "Remove citation to struck-down Article 124A.",
    },
]

OMITTED_CONST_ARTICLES: Set[str] = {
    "2A", "31", "31D", "32A", "131A", "144A", "226A", "228A",
    "238", "257A", "291", "329A", "362", "379", "380", "381",
    "382", "383", "384", "385", "386", "387", "388", "389", "390", "391",
}

HISTORICAL_CONTEXT_PATTERNS = re.compile(
    r"(?:repealed\s+by|prior\s+to\s+(?:the\s+)?repeal|before\s+the\s+commencement|"
    r"formerly\s+known\s+as|as\s+it\s+stood\s+before|corresponding\s+(?:section|provision)|"
    r"repeal\s+and\s+savings?|for\s+the\s+words\b|shall\s+be\s+omitted\b|"
    r"shall\s+be\s+substituted\b|omitted\s+by\b)",
    re.IGNORECASE,
)


# ---------------------------------------------------------------------------
# Data Model
# ---------------------------------------------------------------------------

@dataclass
class Subdivision:
    path: str           # e.g. "1", "2/a", "2/b"
    level: str          # "sub-clause", "clause", "sub-section", "item", "proviso"
    status: str         # "in_force", "omitted", "repealed", ...
    text: str
    idx: int = 0        # 0-based position in clause.subdivisions


@dataclass
class Clause:
    number: str
    heading: str
    status: str
    text: str
    subdivisions: List[Subdivision] = field(default_factory=list)
    amending: Optional[Dict[str, Any]] = None

    def has(self, path: str) -> bool:
        return path == "" or any(s.path == path for s in self.subdivisions)

    def live(self, path: str) -> bool:
        if self.status != "in_force":
            return False
        return path == "" or any(s.path == path and s.status == "in_force" for s in self.subdivisions)

    def count(self, path: str) -> int:
        return sum(1 for s in self.subdivisions if s.path == path)

    def find_idx(self, path: str) -> Optional[int]:
        if path == "":
            return None
        for i, s in enumerate(self.subdivisions):
            if s.path == path:
                return i
        return None


@dataclass
class Bill:
    bill_id: str
    bill_number: str
    title: str
    short_title: str
    house: str
    year: int
    stage: str
    preamble: str
    amends_acts: List[Dict[str, Any]]
    clauses: List[Clause]
    schedules: List[Dict[str, Any]] = field(default_factory=list)
    is_enacted_act: bool = False

    def clause_map(self) -> Dict[str, Clause]:
        return {c.number: c for c in self.clauses}


@dataclass
class VerifiedRef:
    src_clause: str
    src_path: str
    src_idx: Optional[int]
    dst_kind: str        # "internal" | "central" | "constitution"
    dst_act_id: str      # "" for internal
    dst_sec: str         # clause number or section/article number
    dst_path: str
    dst_idx: Optional[int]
    dst_label: str
    matched_text: str


@dataclass
class LintFault:
    id: str
    kind: str            # one of the 19 canonical IndianLaw.FaultKind values
    family: str          # reference | numbering | wording | logic | outdated
    site_clause: str
    site_path: str
    site_idx: Optional[int]
    words: str
    evidence_type: str   # repealedActRef | missing | notAmong | levelSlip | duplicate | gap | parens | reading | overlap | held | inactive
    evidence_data: Dict[str, Any]
    note: str
    suggestion: str = ""
    proves: bool = True

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "kind": self.kind,
            "family": self.family,
            "site": {
                "clause": self.site_clause,
                "path": self.site_path,
                "idx": self.site_idx,
            },
            "words": self.words,
            "evidence_type": self.evidence_type,
            "evidence_data": self.evidence_data,
            "proves": self.proves,
            "note": self.note,
            "suggestion": self.suggestion,
        }


FAULT_FAMILY_MAP: Dict[str, str] = {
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


# ---------------------------------------------------------------------------
# Exact Mirror of IndianLaw/Kernel/Fault.lean: parensUnbalanced
# ---------------------------------------------------------------------------

def parens_unbalanced(text: str) -> bool:
    """Exact Python equivalent of IndianLaw.parensUnbalanced."""
    q: Optional[str] = None
    d = 0
    for ch in text:
        if q is not None:
            if ch == q:
                q = None
        else:
            if ch == "\u201c":  # “
                q = "\u201d"    # ”
            elif ch == '"':
                q = '"'
            elif ch == "(":
                d += 1
            elif ch == ")":
                if d == 0:
                    return True
                d -= 1
    return d != 0


def key_of(is_reg: bool, num: str) -> str:
    """Exact Python equivalent of IndianLaw.keyOf."""
    if is_reg:
        return num.split(".", 1)[0]
    out = []
    for ch in num:
        if ch.isdigit():
            out.append(ch)
        else:
            break
    return "".join(out)


def make_fault_id(kind: str, clause: str, path: str, key: str) -> str:
    h = hashlib.sha256(f"{kind}|{clause}|{path}|{key}".encode("utf-8")).hexdigest()
    return h[:12]


def normalize_act_name(name: str) -> str:
    s = name.lower().strip()
    s = re.sub(r"\(\s*\d+\s+of\s+\d{4}\s*\)", "", s)
    s = re.sub(r"\(\s*rep\.?[^)]*\)", "", s)
    s = re.sub(r"^the\s+", "", s)
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


# ---------------------------------------------------------------------------
# Indian Number Words & Figures Parser
# ---------------------------------------------------------------------------

_SMALL_NUMS = {
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
    "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
    "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15,
    "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19,
    "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50,
    "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90,
}

_SCALE_NUMS = {
    "hundred": 100,
    "thousand": 1_000,
    "lakh": 100_000,
    "lakhs": 100_000,
    "lac": 100_000,
    "lacs": 100_000,
    "million": 1_000_000,
    "crore": 10_000_000,
    "crores": 10_000_000,
}


def parse_indian_number_words(phrase: str) -> Optional[int]:
    """Parse English + Indian number phrases (lakh, crore, thousand, hundred)."""
    tokens = [t for t in re.split(r"[\s\-]+", phrase.lower().strip()) if t and t != "and"]
    if not tokens:
        return None
    total = 0
    current = 0
    seen_any = False
    for tok in tokens:
        if tok in _SMALL_NUMS:
            current += _SMALL_NUMS[tok]
            seen_any = True
        elif tok == "hundred":
            current = (current if current else 1) * 100
            seen_any = True
        elif tok in _SCALE_NUMS:
            scale = _SCALE_NUMS[tok]
            total += (current if current else 1) * scale
            current = 0
            seen_any = True
        else:
            return None
    if not seen_any:
        return None
    return total + current


def parse_indian_amount(raw: str) -> Optional[int]:
    """Parse an Indian rupee amount written in figures or words."""
    s = raw.strip()
    s = re.sub(r"^(?:Rs\.?|INR|₹|rupees)\s*", "", s, flags=re.IGNORECASE)
    s = re.sub(r"\s*rupees?$", "", s, flags=re.IGNORECASE).strip()
    if not s:
        return None
    # Pure digits with commas (e.g. 10,00,000 or 50,000)
    m_num = re.fullmatch(r"(\d[\d,]*(?:\.\d+)?)\s*(lakh|lakhs|lac|lacs|crore|crores|thousand|million)?", s, re.IGNORECASE)
    if m_num:
        val = float(m_num.group(1).replace(",", ""))
        unit = (m_num.group(2) or "").lower()
        if unit in _SCALE_NUMS:
            val *= _SCALE_NUMS[unit]
        return int(round(val))
    return parse_indian_number_words(s)


# ---------------------------------------------------------------------------
# Indian Law Corpus Index (1,568 Central Acts + Constitution + SC Holdings)
# ---------------------------------------------------------------------------

class IndianLawCorpus:
    def __init__(
        self,
        corpus_dir: Optional[Path] = None,
        parquet_path: Optional[Path] = None,
        const_json: Optional[Path] = None,
        sc_holdings_path: Optional[Path] = None,
    ) -> None:
        self.acts: Dict[str, Dict[str, Any]] = {}            # act_id -> metadata
        self.acts_by_norm: Dict[str, str] = {}               # normalized title -> act_id
        self.acts_by_title_no_year: Dict[str, List[str]] = defaultdict(list)
        self.act_sections: Dict[str, Set[str]] = defaultdict(set)
        self.act_sec_status: Dict[Tuple[str, str], str] = {}
        self.act_definitions: Dict[str, Dict[str, Tuple[str, str]]] = defaultdict(dict)
        self.const_articles: Set[str] = set()
        self.const_omitted: Set[str] = set(OMITTED_CONST_ARTICLES)
        self.sc_holdings: List[Dict[str, Any]] = list(SC_STRUCK_DOWN_PROVISIONS)
        self.source_summary: str = "standalone built-in Indian law tables"

        self._load_constitution(const_json)
        self._load_sc_holdings(sc_holdings_path)
        loaded_central = False
        if corpus_dir and (corpus_dir / "acts.jsonl").exists() and (corpus_dir / "central_secs.jsonl").exists():
            loaded_central = self._load_from_corpus_dir(corpus_dir)
        if not loaded_central:
            pq_path = parquet_path or DEFAULT_PARQUET
            if pq_path.exists():
                loaded_central = self._load_from_parquet(pq_path)
        if not loaded_central:
            self._seed_standalone_fallback()

    def _register_act(self, aid: str, title: str, year: Any, status: str, in_force: bool) -> None:
        yr = int(year) if year and str(year).replace(".", "", 1).isdigit() else None
        self.acts[aid] = {
            "act_id": aid,
            "title": title,
            "year": yr,
            "act_status": status,
            "in_force": in_force,
        }
        norm = normalize_act_name(title)
        if norm:
            # Prefer in_force act if same normalized name exists
            if norm not in self.acts_by_norm or in_force:
                self.acts_by_norm[norm] = aid
            no_yr = re.sub(r"\b(?:18|19|20)\d{2}\b", "", norm).strip()
            no_yr = re.sub(r"\s+", " ", no_yr)
            if no_yr and aid not in self.acts_by_title_no_year[no_yr]:
                self.acts_by_title_no_year[no_yr].append(aid)

    def _load_constitution(self, const_json: Optional[Path]) -> None:
        build_const = REPO_ROOT / "build" / "const" / "constitution.json"
        path = const_json or (build_const if build_const.exists() else DEFAULT_CONST_JSON)
        if path.exists():
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                if isinstance(data, list):
                    for item in data:
                        art = str(item.get("article") or item.get("article_number") or "").strip()
                        if art:
                            self.const_articles.add(art)
                elif isinstance(data, dict) and "articles" in data:
                    for item in data["articles"]:
                        art = str(item.get("article_number") or item.get("article") or item.get("number") or "").strip()
                        if art:
                            self.const_articles.add(art)
                            if item.get("status") in ("omitted", "repealed"):
                                self.const_omitted.add(art)
            except Exception:
                pass
        if not self.const_articles:
            # Standard Articles 1..395 + key inserted articles
            self.const_articles.update(str(i) for i in range(1, 396))
            self.const_articles.update([
                "21A", "31A", "31B", "31C", "39A", "43A", "43B", "48A", "51A",
                "124A", "124B", "124C", "134A", "139A", "214", "226", "227",
                "239A", "239AA", "239AB", "243A", "246A", "269A", "279A",
                "300A", "323A", "323B", "330A", "332A", "334A", "338A", "338B",
                "342A", "350A", "350B", "371A", "371B", "371C", "371D", "371E",
                "371F", "371G", "371H", "371I", "371J",
            ])

    def _load_sc_holdings(self, sc_path: Optional[Path]) -> None:
        p = sc_path or DEFAULT_SC_HOLDINGS
        if not p.exists():
            return
        seen = {(h["act_id"], h["section"]) for h in self.sc_holdings}
        try:
            with p.open("r", encoding="utf-8") as fh:
                for line in fh:
                    line = line.strip()
                    if not line:
                        continue
                    obj = json.loads(line)
                    effect = obj.get("effect", "")
                    if effect and effect not in ("struckDownProvision", "struckDownAct", "struckDown"):
                        continue
                    aid = obj.get("act_id") or ""
                    if aid == "CONSTITUTION_OF_INDIA":
                        aid = "IND_CONST"
                    sec_base = str(obj.get("section") or obj.get("section_number") or "").strip()
                    sub_path = str(obj.get("subdivision_path") or "").strip()
                    if effect == "struckDownAct":
                        sec = "*"
                    elif sec_base and sub_path:
                        sec = sec_base + "".join(f"({seg})" for seg in sub_path.split("/") if seg)
                    else:
                        sec = sec_base
                    if aid and sec and (aid, sec) not in seen:
                        act_title = obj.get("act_title") or obj.get("statute") or ""
                        if act_title:
                            seen.add((aid, sec))
                            case_name = obj.get("case") or obj.get("case_name") or "Supreme Court of India"
                            citation = obj.get("citation") or ""
                            case_full = f"{case_name}, {citation}" if (citation and citation not in case_name) else case_name
                            self.sc_holdings.append({
                                "act_pattern": re.escape(re.sub(r"^The\s+", "", act_title, flags=re.I)),
                                "act_id": aid,
                                "section": sec,
                                "case": case_full,
                                "holding": obj.get("holding") or obj.get("summary") or "Held unconstitutional by the Supreme Court of India.",
                                "suggestion": f"Remove or revise citation to unconstitutional provision ({act_title} s. {sec}).",
                            })
        except Exception:
            pass

    def _load_from_corpus_dir(self, corpus_dir: Path) -> bool:
        try:
            central_count = 0
            with (corpus_dir / "acts.jsonl").open("r", encoding="utf-8") as fh:
                for line in fh:
                    obj = json.loads(line)
                    if obj.get("corpus") not in ("central", None) and not str(obj.get("act_id", "")).startswith(("IND_central", "IND_REP")):
                        continue
                    self._register_act(
                        obj["act_id"],
                        obj.get("title", ""),
                        obj.get("year"),
                        obj.get("act_status", "in_force"),
                        bool(obj.get("in_force", True)),
                    )
                    central_count += 1
            sec_count = 0
            with (corpus_dir / "central_secs.jsonl").open("r", encoding="utf-8") as fh:
                for line in fh:
                    obj = json.loads(line)
                    aid = obj.get("act_id", "")
                    sn = str(obj.get("sec_num", "")).strip()
                    if aid and sn:
                        self.act_sections[aid].add(sn)
                        self.act_sec_status[(aid, sn)] = obj.get("status", "in_force")
                        sec_count += 1
            self.source_summary = f"build/corpus ({central_count} Central Acts, {sec_count} sections, {len(self.const_articles)} Constitution articles)"
            return central_count > 0
        except Exception:
            return False

    def _load_from_parquet(self, parquet_path: Path) -> bool:
        try:
            import pyarrow.parquet as pq
        except ImportError:
            return False
        try:
            tbl = pq.read_table(
                parquet_path,
                columns=["act_id", "title", "year", "act_status", "in_force", "section_number"],
            )
            aids = tbl["act_id"].to_pylist()
            titles = tbl["title"].to_pylist()
            years = tbl["year"].to_pylist()
            statuses = tbl["act_status"].to_pylist()
            infs = tbl["in_force"].to_pylist()
            secs = tbl["section_number"].to_pylist()
            seen_acts: Set[str] = set()
            for aid, title, yr, st, inf, sn in zip(aids, titles, years, statuses, infs, secs):
                if not aid:
                    continue
                if aid not in seen_acts:
                    seen_acts.add(aid)
                    self._register_act(aid, title or "", yr, st or ("in_force" if inf else "repealed"), bool(inf))
                if sn:
                    sn_s = str(sn).strip()
                    self.act_sections[aid].add(sn_s)
                    self.act_sec_status[(aid, sn_s)] = st or ("in_force" if inf else "repealed")
            total_secs = sum(len(v) for v in self.act_sections.values())
            self.source_summary = f"in_central_legislation.parquet ({len(seen_acts)} Central Acts, {total_secs} sections, {len(self.const_articles)} Constitution articles)"
            return True
        except Exception:
            return False

    def _seed_standalone_fallback(self) -> None:
        # Minimal live Central Act entries when run completely offline without parquet/corpus
        fallback_acts = [
            ("IND_central_1999", "The Information Technology Act, 2000", 2000, "in_force", True,
             {"1", "2", "43", "46", "48", "65", "66", "66B", "66C", "66D", "66E", "67", "69", "69A", "70B", "79", "79A", "81", "87"}),
            ("IND_central_20063", "The Bharatiya Sakshya Adhiniyam, 2023", 2023, "in_force", True,
             {str(i) for i in range(1, 171)}),
            ("IND_central_20062", "The Bharatiya Nyaya Sanhita, 2023", 2023, "in_force", True,
             {str(i) for i in range(1, 359)}),
            ("IND_central_20099", "The Bharatiya Nagarik Suraksha Sanhita, 2023", 2023, "in_force", True,
             {str(i) for i in range(1, 532)}),
            ("IND_central_22037", "The Digital Personal Data Protection Act, 2023", 2023, "in_force", True,
             {str(i) for i in range(1, 45)}),
            ("IND_central_2013", "The Micro, Small and Medium Enterprises Development Act, 2006", 2006, "in_force", True,
             {str(i) for i in range(1, 33)}),
            ("IND_central_2114", "The Companies Act, 2013", 2013, "in_force", True,
             {str(i) for i in range(1, 471)}),
            ("IND_central_1978", "The Arbitration and Conciliation Act, 1996", 1996, "in_force", True,
             {str(i) for i in range(1, 88)}),
            ("IND_central_1988", "The Foreign Exchange Management Act, 1999", 1999, "in_force", True,
             {str(i) for i in range(1, 50)}),
            ("IND_central_2249", "The Mental Healthcare Act, 2017", 2017, "in_force", True,
             {str(i) for i in range(1, 127)}),
        ]
        for aid, title, yr, st, inf, secs in fallback_acts:
            self._register_act(aid, title, yr, st, inf)
            self.act_sections[aid].update(secs)
            for sn in secs:
                self.act_sec_status[(aid, sn)] = st

    def lookup_act(self, act_name: str) -> Optional[Dict[str, Any]]:
        norm = normalize_act_name(act_name)
        if not norm:
            return None
        if norm in self.acts_by_norm:
            return self.acts[self.acts_by_norm[norm]]
        # Try matching year + core words
        yr_m = re.search(r"\b((?:18|19|20)\d{2})\b", norm)
        no_yr = re.sub(r"\b(?:18|19|20)\d{2}\b", "", norm).strip()
        no_yr = re.sub(r"\s+", " ", no_yr)
        cands = self.acts_by_title_no_year.get(no_yr, [])
        if cands:
            if yr_m:
                yr_int = int(yr_m.group(1))
                for cid in cands:
                    if self.acts[cid].get("year") == yr_int:
                        return self.acts[cid]
            # Prefer in_force if no year disambiguates
            for cid in cands:
                if self.acts[cid].get("in_force"):
                    return self.acts[cid]
            return self.acts[cands[0]]
        return None


# ---------------------------------------------------------------------------
# Bill Input Parsers (JSON, Plain-Text Lok Sabha Bill, Corpus/Parquet Act)
# ---------------------------------------------------------------------------

def parse_bill_json(path: Path) -> Bill:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"Expected a JSON object at root, got {type(data).__name__}")
    clauses: List[Clause] = []
    for c in data.get("clauses", []):
        subs: List[Subdivision] = []
        for idx, sub in enumerate(c.get("subdivisions", [])):
            subs.append(
                Subdivision(
                    path=str(sub["path"]),
                    level=str(sub.get("level", "sub-clause")),
                    status=str(sub.get("status", "in_force")),
                    text=str(sub.get("text", "")),
                    idx=idx,
                )
            )
        clauses.append(
            Clause(
                number=str(c["number"]),
                heading=str(c.get("heading", "")),
                status=str(c.get("status", "in_force")),
                text=str(c.get("text", "")),
                subdivisions=subs,
                amending=c.get("amending"),
            )
        )
    return Bill(
        bill_id=str(data.get("bill_id", path.stem)),
        bill_number=str(data.get("bill_number", "")),
        title=str(data.get("title", path.stem)),
        short_title=str(data.get("short_title", data.get("title", path.stem))),
        house=str(data.get("house", "Lok Sabha")),
        year=int(data.get("year", 2026)),
        stage=str(data.get("stage", "Draft")),
        preamble=str(data.get("preamble", "")),
        amends_acts=list(data.get("amends_acts", [])),
        clauses=clauses,
        schedules=list(data.get("schedules", [])),
        is_enacted_act=bool(data.get("is_enacted_act", False)),
    )


def _clean_markdown_artifacts(text: str) -> str:
    """Normalize Vaquill/PDF markdown artifacts like ( _1_ ), (** _1_ ) -> (1), **46.** -> 46."""
    t = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
    t = re.sub(r"\(\s*_?([0-9A-Za-z]+)_?\s*\)", r"(\1)", t)
    t = re.sub(r"(?<!\w)_([^_\n]+)_(?!\w)", r"\1", t)
    return t


def _detect_status(text: str) -> str:
    stripped = text.strip()
    if re.match(r"^\[?\s*(?:Omitted|Deleted)\b", stripped, re.I):
        return "omitted"
    if re.match(r"^\[?\s*Repealed\b", stripped, re.I):
        return "repealed"
    return "in_force"


def _parse_subdivisions_from_body(body: str) -> Tuple[str, List[Subdivision]]:
    """Parse Indian legislative subdivisions (1), (a), (i) from clause body text."""
    lines = [ln.strip() for ln in body.splitlines() if ln.strip()]
    lead_lines: List[str] = []
    subs: List[Subdivision] = []
    cur_num: Optional[str] = None
    cur_alpha: Optional[str] = None
    cur_roman: Optional[str] = None
    seen_num_in_clause = False

    roman_order = ["i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix", "x", "xi", "xii"]
    roman_set = set(roman_order)

    for ln in lines:
        # Strip leading markdown list bullet "- (b)"
        ln_norm = re.sub(r"^[\-\*•]\s+", "", ln)
        # Skip footnote blockquotes like "> * 1. 13th November, 2025"
        if ln_norm.startswith(">"):
            continue
        m = re.match(r"^\(([0-9]+[A-Za-z]?|[a-z]{1,4}|[A-Z]{1,2})\)\s*(.*)$", ln_norm)
        if m:
            desig, rest = m.group(1), m.group(2).strip()
            if desig[0].isdigit():
                cur_num = desig
                cur_alpha = None
                cur_roman = None
                seen_num_in_clause = True
                path = desig
                level = "sub-clause"
            elif desig.islower():
                # Only enter Roman numeral sub-clause mode on "(i)" (when not immediately after "(h)")
                # OR continue an active Roman sequence (cur_roman is not None and desig follows in roman_order).
                # This ensures alphabetical "(v)" after "(u)" and "(x)" after "(w)" stay alphabetical clauses!
                is_roman = False
                if cur_alpha is not None and desig in roman_set:
                    if desig == "i" and cur_alpha != "h":
                        is_roman = True
                    elif cur_roman is not None and desig in roman_order:
                        if roman_order.index(desig) > roman_order.index(cur_roman):
                            is_roman = True
                if is_roman:
                    cur_roman = desig
                    prefix = f"{cur_num}/{cur_alpha}" if cur_num else cur_alpha
                    path = f"{prefix}/{desig}"
                    level = "item"
                else:
                    cur_alpha = desig
                    cur_roman = None
                    path = f"{cur_num}/{desig}" if (cur_num and seen_num_in_clause) else desig
                    level = "clause"
            else:
                # Uppercase (A), (B)
                cur_roman = None
                prefix = f"{cur_num}/{cur_alpha}" if (cur_num and cur_alpha) else (cur_num or "")
                path = f"{prefix}/{desig}" if prefix else desig
                level = "item"
            subs.append(
                Subdivision(
                    path=path,
                    level=level,
                    status=_detect_status(rest),
                    text=rest,
                    idx=len(subs),
                )
            )
        else:
            if subs:
                # Continuation line (proviso/explanation/tail) belongs to current subdivision
                subs[-1].text = (subs[-1].text + " " + ln_norm).strip()
            else:
                lead_lines.append(ln_norm)

    return " ".join(lead_lines).strip(), subs


def parse_bill_text(path: Path) -> Bill:
    raw = _clean_markdown_artifacts(path.read_text(encoding="utf-8"))
    bill_num_m = re.search(r"(Bill\s+No\.\s*[\w\-]+\s+of\s+\d{4})", raw, re.I)
    bill_number = bill_num_m.group(1) if bill_num_m else ""

    title = path.stem.replace("_", " ").title()
    for ln in raw.splitlines():
        s = ln.strip()
        if re.search(r"\bBILL,\s*\d{4}\b|\bACT,\s*\d{4}\b", s, re.I) and len(s) < 160:
            title = s.title() if s.isupper() else s
            break
    year_m = re.search(r"\b(19\d{2}|20\d{2})\b", title) or re.search(r"\b(19\d{2}|20\d{2})\b", raw[:500])
    year = int(year_m.group(1)) if year_m else 2026

    # Split into clauses matching "^<num>. <Heading>.—<body>" or "^Clause <num>."
    # Allow intra-word hyphens (e.g. "safe-harbour") inside headings; terminate only on ".—", ".–", ".--", "—", or "--".
    clause_re = re.compile(
        r"(?m)^(?:Clause\s+)?(\d+[A-Z]?)\.\s+([^\n—–]{2,140}?)(?:\.—|\.–|\.--|\s*—|\s*--)\s*(.*)$"
    )
    matches = list(clause_re.finditer(raw))
    clauses: List[Clause] = []
    for i, m in enumerate(matches):
        num = m.group(1).strip()
        heading = m.group(2).strip().rstrip(".")
        first_line_body = m.group(3).strip()
        end_pos = matches[i + 1].start() if i + 1 < len(matches) else len(raw)
        rest_body = raw[m.end():end_pos]
        # Stop before THE SCHEDULE / STATEMENT OF OBJECTS
        sched_m = re.search(r"(?m)^(?:THE\s+SCHEDULE|FIRST\s+SCHEDULE|STATEMENT\s+OF\s+OBJECTS)", rest_body)
        if sched_m:
            rest_body = rest_body[:sched_m.start()]
        full_body = (first_line_body + "\n" + rest_body).strip()
        lead_text, subs = _parse_subdivisions_from_body(full_body)
        clauses.append(
            Clause(
                number=num,
                heading=heading,
                status=_detect_status(full_body),
                text=lead_text,
                subdivisions=subs,
            )
        )

    bill_id = re.sub(r"[^a-z0-9_]+", "_", path.stem.lower()).strip("_")
    return Bill(
        bill_id=bill_id,
        bill_number=bill_number,
        title=title,
        short_title=title,
        house="Lok Sabha",
        year=year,
        stage="Draft (Plain Text)",
        preamble="",
        amends_acts=[],
        clauses=clauses,
    )


def load_act_as_bill(act_id: str, parquet_path: Path = DEFAULT_PARQUET) -> Bill:
    """Load a real enacted Indian Central Act from Vaquill Parquet as a Bill for linting."""
    import pyarrow.parquet as pq

    tbl = pq.read_table(
        parquet_path,
        columns=["act_id", "title", "year", "chapter", "section_number", "section_title", "chunk_id", "text"],
    )
    rows: List[Tuple[str, str, str, str, str]] = []
    act_title = act_id
    act_year = 2023
    for aid, title, yr, ch, sn, st, cid, txt in zip(
        tbl["act_id"].to_pylist(),
        tbl["title"].to_pylist(),
        tbl["year"].to_pylist(),
        tbl["chapter"].to_pylist(),
        tbl["section_number"].to_pylist(),
        tbl["section_title"].to_pylist(),
        tbl["chunk_id"].to_pylist(),
        tbl["text"].to_pylist(),
    ):
        if aid != act_id:
            continue
        if title:
            act_title = title.rstrip(".")
        if yr:
            act_year = int(yr)
        if not sn:
            continue
        # Strip synthetic 2-line Vaquill header
        body_lines = (txt or "").splitlines()[2:]
        body = "\n".join(body_lines).strip()
        # Filter out Statement of Objects and Reasons / Table-of-Contents noise chunks
        if re.search(r"Statement of Objects and Reasons|Bill,\s*\d{4}\s+confers|Therefore,\s+there\s+is\s+a\s+need", body, re.I):
            if f"**{sn}." not in body and not re.match(r"^\(\s*_[a-z0-9]+_\s*\)", body):
                continue
        if cid and cid.endswith("_d1"):
            continue
        # Cut off trailing Schedule / Statement of Objects inside last section
        cut_m = re.search(r"(?m)^(?:##\s*STATEMENT\s+OF\s+OBJECTS|THE\s+SCHEDULE|\|\|\|THE\s+SCHEDULE)", body)
        if cut_m:
            body = body[:cut_m.start()].strip()
        rows.append((str(sn).strip(), str(cid or ""), str(st or ""), body, str(ch or "")))

    # Group chunks by section_number in deterministic order
    grouped: Dict[str, List[Tuple[str, str, str]]] = defaultdict(list)
    for sn, cid, st, body, ch in rows:
        grouped[sn].append((cid, st, body))

    def _sec_sort_key(sn: str) -> Tuple[int, str]:
        m = re.match(r"^(\d+)(.*)$", sn)
        return (int(m.group(1)), m.group(2)) if m else (999999, sn)

    clauses: List[Clause] = []
    for sn in sorted(grouped.keys(), key=_sec_sort_key):
        chunks = sorted(grouped[sn], key=lambda x: x[0])
        heading = ""
        cleaned_chunks: List[str] = []
        for cid, st, body in chunks:
            if not body:
                continue
            # Strip markdown # chapter/part headings and ALL-CAPS section-banner lines
            b = re.sub(r"(?m)^#+\s*.*$", "", body)
            b = re.sub(r"(?m)^(?:CHAPTER\s+[IVXLC]+|[A-Z][A-Z\s,&\-]{4,})\s*$", "", b)
            b = _clean_markdown_artifacts(b).strip()
            # Strip section heading prefix "29. Appeal to Appellate Tribunal.— (1) ..."
            m_hdr = re.match(rf"^{re.escape(sn)}\.\s*([^\n—–]{{2,140}}?)\s*(?:\.—|\.–|\.--|—|--)\s*(.*)$", b, re.S)
            if m_hdr:
                heading = m_hdr.group(1).strip().rstrip(".")
                b = m_hdr.group(2).strip()
            elif not heading and st:
                heading = _clean_markdown_artifacts(st).split(".—")[0].split(".--")[0].strip().rstrip(".* ")
            cleaned_chunks.append(b)
        full_body = "\n".join(cleaned_chunks).strip()
        lead_text, subs = _parse_subdivisions_from_body(full_body)
        clauses.append(
            Clause(
                number=sn,
                heading=heading[:120],
                status=_detect_status(full_body),
                text=lead_text,
                subdivisions=subs,
            )
        )

    return Bill(
        bill_id=act_id.lower(),
        bill_number=f"Act ({act_year})",
        title=act_title,
        short_title=act_title,
        house="Parliament of India (Enacted)",
        year=act_year,
        stage="Enacted Central Act",
        preamble="",
        amends_acts=[],
        clauses=clauses,
        is_enacted_act=True,
    )


# ---------------------------------------------------------------------------
# Core Bill Linter Engine
# ---------------------------------------------------------------------------

class BillLinter:
    def __init__(self, bill: Bill, corpus: IndianLawCorpus) -> None:
        self.bill = bill
        self.corpus = corpus
        self.faults: List[LintFault] = []
        self.refs: List[VerifiedRef] = []
        self._seen_fault_keys: Set[Tuple[str, str, str, str]] = set()
        self._seen_ref_keys: Set[Tuple[str, str, str, str, str]] = set()
        self.clause_by_num = bill.clause_map()

    def _add_fault(
        self,
        kind: str,
        site_clause: str,
        site_path: str,
        words: str,
        evidence_type: str,
        evidence_data: Dict[str, Any],
        note: str,
        suggestion: str = "",
        dedup_key: str = "",
    ) -> None:
        dkey = (kind, site_clause, site_path, dedup_key or note[:80])
        if dkey in self._seen_fault_keys:
            return
        self._seen_fault_keys.add(dkey)
        c = self.clause_by_num[site_clause]
        s_idx = c.find_idx(site_path)
        proves = evidence_type not in ("compilerNote", "reading", "overlap", "held")
        fid = make_fault_id(kind, site_clause, site_path, dedup_key or words[:60])
        self.faults.append(
            LintFault(
                id=fid,
                kind=kind,
                family=FAULT_FAMILY_MAP[kind],
                site_clause=site_clause,
                site_path=site_path,
                site_idx=s_idx,
                words=words,
                evidence_type=evidence_type,
                evidence_data=evidence_data,
                note=note,
                suggestion=suggestion,
                proves=proves,
            )
        )

    def _add_ref(
        self,
        src_clause: str,
        src_path: str,
        dst_kind: str,
        dst_act_id: str,
        dst_sec: str,
        dst_path: str,
        dst_idx: Optional[int],
        dst_label: str,
        matched_text: str,
    ) -> None:
        rkey = (src_clause, src_path, dst_kind, dst_act_id, f"{dst_sec}/{dst_path}")
        if rkey in self._seen_ref_keys:
            return
        self._seen_ref_keys.add(rkey)
        c = self.clause_by_num[src_clause]
        self.refs.append(
            VerifiedRef(
                src_clause=src_clause,
                src_path=src_path,
                src_idx=c.find_idx(src_path),
                dst_kind=dst_kind,
                dst_act_id=dst_act_id,
                dst_sec=dst_sec,
                dst_path=dst_path,
                dst_idx=dst_idx,
                dst_label=dst_label,
                matched_text=matched_text,
            )
        )

    def _iter_units(self) -> List[Tuple[Clause, str, str]]:
        """Yield (clause, path, text) for every worded clause body & subdivision."""
        units: List[Tuple[Clause, str, str]] = []
        for c in self.bill.clauses:
            if c.text.strip():
                units.append((c, "", c.text))
            for sub in c.subdivisions:
                if sub.text.strip():
                    units.append((c, sub.path, sub.text))
        return units

    def run_all_checks(self) -> Tuple[List[LintFault], List[VerifiedRef]]:
        self._check_duplicate_designations()
        self._check_designation_gaps()
        self._check_unbalanced_parens()
        self._check_external_citations()
        self._check_internal_citations()
        self._check_definitions()
        self._check_numeric_and_figures()
        self._check_constitutional_red_flags()
        return self.faults, self.refs

    # 1. Duplicate designations
    def _check_duplicate_designations(self) -> None:
        for c in self.bill.clauses:
            counts = Counter(sub.path for sub in c.subdivisions if sub.status == "in_force")
            for path, cnt in counts.items():
                if cnt >= 2:
                    dup_subs = [s for s in c.subdivisions if s.path == path]
                    last_sub = dup_subs[-1]
                    desig = path.split("/")[-1]
                    self._add_fault(
                        kind="duplicateDesignation",
                        site_clause=c.number,
                        site_path=path,
                        words=f"({desig}) {last_sub.text[:220]}",
                        evidence_type="duplicate",
                        evidence_data={"clause": c.number, "path": path, "count": cnt},
                        note=f"Clause {c.number} contains {cnt} subdivisions with identical designation path '{path}' (duplicate '({desig})').",
                        suggestion=f"Re-letter/renumber the duplicate subdivision '({desig})' in clause {c.number} sequentially.",
                        dedup_key=f"dup:{path}",
                    )

    # 2. Designation gaps
    def _check_designation_gaps(self) -> None:
        for c in self.bill.clauses:
            by_parent: Dict[str, List[Tuple[str, str]]] = defaultdict(list)
            for sub in c.subdivisions:
                parts = sub.path.split("/")
                parent = "/".join(parts[:-1])
                leaf = parts[-1]
                by_parent[parent].append((leaf, sub.path))

            clause_full_text = c.text + " " + " ".join(s.text for s in c.subdivisions)

            for parent, items in by_parent.items():
                # Check lowercase single-letter sequences (a, b, d -> skips c)
                alphas = [(leaf, path) for leaf, path in items if len(leaf) == 1 and leaf.islower()]
                seen_letters = [leaf for leaf, _ in alphas]
                if len(set(seen_letters)) >= 2:
                    # Preserve order of first appearance, deduplicating repeated letters
                    ordered_unique = []
                    for leaf, path in alphas:
                        if not ordered_unique or ordered_unique[-1][0] != leaf:
                            ordered_unique.append((leaf, path))
                    for (l1, p1), (l2, p2) in zip(ordered_unique, ordered_unique[1:]):
                        diff = ord(l2) - ord(l1)
                        if diff == 2:
                            skipped_letter = chr(ord(l1) + 1)
                            skipped_path = f"{parent}/{skipped_letter}" if parent else skipped_letter
                            if not c.has(skipped_path) and not re.search(
                                rf"\({skipped_letter}\)\s*\[?\s*(?:Omitted|Repealed)", clause_full_text, re.I
                            ):
                                after_sub = next(s for s in c.subdivisions if s.path == p2)
                                self._add_fault(
                                    kind="designationGap",
                                    site_clause=c.number,
                                    site_path=p2,
                                    words=f"({l2}) {after_sub.text[:220]}",
                                    evidence_type="gap",
                                    evidence_data={
                                        "clause": c.number,
                                        "before": p1,
                                        "skipped": skipped_path,
                                        "after": p2,
                                    },
                                    note=f"Clause {c.number} skips designation '({skipped_letter})' (path '{skipped_path}') between '({l1})' and '({l2})' with no omission/repeal marker.",
                                    suggestion=f"Restore designation '({skipped_letter})' in clause {c.number} so subdivisions run continuously.",
                                    dedup_key=f"gap:{p1}:{skipped_path}:{p2}",
                                )

                # Check pure integer sequences (1, 2, 4 -> skips 3)
                nums = [(int(leaf), leaf, path) for leaf, path in items if leaf.isdigit()]
                if len(nums) >= 2:
                    ordered_nums = []
                    for nval, leaf, path in nums:
                        if not ordered_nums or ordered_nums[-1][0] != nval:
                            ordered_nums.append((nval, leaf, path))
                    for (n1, l1, p1), (n2, l2, p2) in zip(ordered_nums, ordered_nums[1:]):
                        if n2 - n1 == 2:
                            skipped_num = str(n1 + 1)
                            skipped_path = f"{parent}/{skipped_num}" if parent else skipped_num
                            if not c.has(skipped_path) and not re.search(
                                rf"\({skipped_num}\)\s*\[?\s*(?:Omitted|Repealed)", clause_full_text, re.I
                            ):
                                after_sub = next(s for s in c.subdivisions if s.path == p2)
                                self._add_fault(
                                    kind="designationGap",
                                    site_clause=c.number,
                                    site_path=p2,
                                    words=f"({l2}) {after_sub.text[:220]}",
                                    evidence_type="gap",
                                    evidence_data={
                                        "clause": c.number,
                                        "before": p1,
                                        "skipped": skipped_path,
                                        "after": p2,
                                    },
                                    note=f"Clause {c.number} skips numeric designation '({skipped_num})' (path '{skipped_path}') between '({l1})' and '({l2})'.",
                                    suggestion=f"Renumber subdivisions continuously in clause {c.number} without skipping '({skipped_num})'.",
                                    dedup_key=f"gap:{p1}:{skipped_path}:{p2}",
                                )

    # 3. Unbalanced parentheses (exact kernel parensUnbalanced)
    def _check_unbalanced_parens(self) -> None:
        for c, path, text in self._iter_units():
            if parens_unbalanced(text):
                self._add_fault(
                    kind="punctuation",
                    site_clause=c.number,
                    site_path=path,
                    words=text,
                    evidence_type="parens",
                    evidence_data={"chars_len": len(text)},
                    note=f"Unbalanced parentheses in clause {c.number}" + (f"({path})" if path else "") + " (verified by kernel parensUnbalanced).",
                    suggestion="Balance all opening and closing parentheses in this provision.",
                    dedup_key=f"parens:{path}",
                )

    # 4. External statutory & constitutional citations (repealed Acts, struck-down provisions, dangling external refs)
    def _check_external_citations(self) -> None:
        # Pattern: section 65B of the Indian Evidence Act, 1872 / section 154 of the Code of Criminal Procedure, 1973
        sec_act_re = re.compile(
            r"\b(?:section|sections|sec\.)\s+(\d+[A-Z]*(?:\s*\([0-9a-zA-Z]+\))?)\s+of\s+the\s+"
            r"(Code\s+of\s+[A-Z][A-Za-z\s]{2,45}?(?:Procedure|Wages|Social\s+Security)(?:,?\s*(?:18|19|20)\d{2})?|"
            r"[A-Z][A-Za-z0-9,\-\(\)&'\s]{3,110}?(?:Act|Code|Sanhita|Adhiniyam|Regulation|Ordinance)(?:,?\s*(?:18|19|20)\d{2})?)",
        )
        # Pattern: article 226 of the Constitution / articles 226 and 227 of the Constitution
        art_const_re = re.compile(
            r"\barticles?\s+(\d+[A-Z]*(?:\s*\([0-9a-zA-Z]+\))*(?:\s+and\s+\d+[A-Z]*)?)\s+of\s+the\s+Constitution(?:\s+of\s+India)?",
            re.IGNORECASE,
        )

        for c, path, text in self._iter_units():
            if HISTORICAL_CONTEXT_PATTERNS.search(text):
                # Check carefully: only skip repealed-act flagging when the text is actually a repeal/saving clause
                is_saving = bool(re.search(
                    r"(?:repealed\s+by|prior\s+to\s+(?:the\s+)?repeal|before\s+the\s+commencement|"
                    r"repeal\s+and\s+savings?|as\s+it\s+stood\s+before|corresponding\s+provision)",
                    text,
                    re.I,
                ))
            else:
                is_saving = False

            matched_spans: List[Tuple[int, int]] = []

            # A. Section X of the <Act>
            for m in sec_act_re.finditer(text):
                sec_raw = m.group(1).strip()
                sec_base = re.match(r"^(\d+[A-Z]*)", sec_raw).group(1)
                act_name = re.sub(r"\s+", " ", m.group(2)).strip().rstrip(".,;")
                matched_text = m.group(0).strip()
                matched_spans.append((m.start(), m.end()))

                # Skip if citing "this Act" (shouldn't match capitalized pattern, but guard anyway)
                if act_name.lower() in ("this act", "the act"):
                    continue

                # (i) Check Supreme Court struck-down provisions FIRST
                sc_hit = None
                for h in self.corpus.sc_holdings:
                    if re.search(h["act_pattern"], act_name, re.I):
                        if h["section"] == "*" or h["section"].upper() == sec_base.upper() or h["section"].upper() == sec_raw.replace(" ", "").upper():
                            sc_hit = h
                            break
                if sc_hit:
                    self._add_fault(
                        kind="heldUnconstitutional",
                        site_clause=c.number,
                        site_path=path,
                        words=matched_text,
                        evidence_type="held",
                        evidence_data={
                            "act_id": sc_hit["act_id"],
                            "section": sec_raw,
                            "case": sc_hit["case"],
                            "holding": sc_hit["holding"],
                        },
                        note=f"Cites {matched_text}, held unconstitutional in {sc_hit['case']}. {sc_hit['holding']}",
                        suggestion=sc_hit.get("suggestion", "Remove citation to struck-down provision."),
                        dedup_key=f"sc:{sc_hit['act_id']}:{sec_raw}",
                    )
                    continue

                # (ii) Check built-in Repealed Indian Codes & Acts Registry
                rep_hit = None
                if not is_saving:
                    for entry in REPEALED_ACTS_REGISTRY:
                        if any(re.search(pat, act_name, re.I) for pat in entry["patterns"]):
                            rep_hit = entry
                            break
                if rep_hit:
                    succ_sec = rep_hit["section_map"].get(sec_base)
                    succ_text = (
                        f"section {succ_sec} of {rep_hit['successor_title']}"
                        if succ_sec
                        else f"corresponding provision of {rep_hit['successor_title']}"
                    )
                    self._add_fault(
                        kind="refToInactive",
                        site_clause=c.number,
                        site_path=path,
                        words=matched_text,
                        evidence_type="repealedActRef",
                        evidence_data={
                            "act_id": rep_hit["act_id"],
                            "act_title": rep_hit["canonical_title"],
                            "section": sec_base,
                            "repealed_by": rep_hit["repealed_by"],
                            "successor_act_id": rep_hit["successor_act_id"],
                            "successor_title": rep_hit["successor_title"],
                            "successor_section": succ_sec or "",
                        },
                        note=f"Cites repealed statute '{rep_hit['canonical_title']}' (s. {sec_base}), repealed by {rep_hit['repealed_by']}.",
                        suggestion=f"Replace '{matched_text}' with '{succ_text}'.",
                        dedup_key=f"rep:{rep_hit['act_id']}:{sec_base}",
                    )
                    continue

                # (iii) Look up in full 1,568 Central Acts corpus
                act_info = self.corpus.lookup_act(act_name)
                if act_info:
                    aid = act_info["act_id"]
                    if not act_info.get("in_force", True) or act_info.get("act_status") in ("repealed", "spent", "superseded"):
                        if not is_saving:
                            self._add_fault(
                                kind="refToInactive",
                                site_clause=c.number,
                                site_path=path,
                                words=matched_text,
                                evidence_type="repealedActRef",
                                evidence_data={
                                    "act_id": aid,
                                    "act_title": act_info["title"],
                                    "section": sec_base,
                                    "repealed_by": f"Act status is '{act_info.get('act_status')}' in India Code corpus",
                                    "successor_act_id": "",
                                    "successor_title": "",
                                    "successor_section": "",
                                },
                                note=f"Cites inactive/repealed Central Act '{act_info['title']}' ({aid}, status={act_info.get('act_status')}).",
                                suggestion="Update citation to the live successor enactment in force.",
                                dedup_key=f"rep_corpus:{aid}:{sec_base}",
                            )
                    else:
                        secs = self.corpus.act_sections.get(aid, set())
                        # Guard: if an amending clause is inserting a brand-new section (e.g. "after section X, insert"), skip
                        is_insertion = bool(re.search(r"\b(?:shall\s+be\s+inserted|be\s+omitted|shall\s+be\s+substituted)\b", text, re.I))
                        if secs and sec_base in secs:
                            self._add_ref(
                                src_clause=c.number,
                                src_path=path,
                                dst_kind="central",
                                dst_act_id=aid,
                                dst_sec=sec_base,
                                dst_path="",
                                dst_idx=None,
                                dst_label=f"{act_info['title']} s. {sec_base}",
                                matched_text=matched_text,
                            )
                        elif len(secs) >= 15 and not is_insertion:
                            # Verify section genuinely does not exist (avoid false positive on incomplete PDF extractions
                            # when the requested section is strictly larger than max numeric section in a complete Act,
                            # OR clearly absent in a well-parsed Act)
                            numeric_secs = [int(re.match(r"^\d+", s).group(0)) for s in secs if re.match(r"^\d+", s)]
                            req_num = int(re.match(r"^\d+", sec_base).group(0))
                            max_sec = max(numeric_secs) if numeric_secs else 0
                            # Only flag if well outside range OR well-populated Act (density >= 0.75)
                            density = len(set(numeric_secs)) / max(max_sec, 1)
                            if req_num > max_sec or density >= 0.75:
                                self._add_fault(
                                    kind="danglingRef",
                                    site_clause=c.number,
                                    site_path=path,
                                    words=matched_text,
                                    evidence_type="reading",
                                    evidence_data={
                                        "act_id": aid,
                                        "act_title": act_info["title"],
                                        "missing_section": sec_base,
                                        "max_section": max_sec,
                                    },
                                    note=f"Cites non-existent section {sec_base} of '{act_info['title']}' ({aid}; Act contains {len(secs)} sections, max s. {max_sec}).",
                                    suggestion=f"Verify and correct the section number in {act_info['title']}.",
                                    dedup_key=f"dangling_ext:{aid}:{sec_base}",
                                )
                            else:
                                # Corpus PDF might have merged/skipped a section; record valid external ref cautiously
                                self._add_ref(
                                    src_clause=c.number,
                                    src_path=path,
                                    dst_kind="central",
                                    dst_act_id=aid,
                                    dst_sec=sec_base,
                                    dst_path="",
                                    dst_idx=None,
                                    dst_label=f"{act_info['title']} s. {sec_base}",
                                    matched_text=matched_text,
                                )

            # B. Standalone repealed Act mentions without section number
            if not is_saving:
                for entry in REPEALED_ACTS_REGISTRY:
                    for pat in entry["patterns"]:
                        for m in re.finditer(pat, text, re.I):
                            # Skip if already caught in matched_spans
                            if any(s <= m.start() < e or s < m.end() <= e for s, e in matched_spans):
                                continue
                            self._add_fault(
                                kind="refToInactive",
                                site_clause=c.number,
                                site_path=path,
                                words=m.group(0),
                                evidence_type="repealedActRef",
                                evidence_data={
                                    "act_id": entry["act_id"],
                                    "act_title": entry["canonical_title"],
                                    "section": "1",
                                    "repealed_by": entry["repealed_by"],
                                    "successor_act_id": entry["successor_act_id"],
                                    "successor_title": entry["successor_title"],
                                    "successor_section": "",
                                },
                                note=f"Cites repealed statute '{entry['canonical_title']}', repealed by {entry['repealed_by']}.",
                                suggestion=f"Replace with '{entry['successor_title']}'.",
                                dedup_key=f"rep_act:{entry['act_id']}",
                            )

            # C. Constitution of India Articles
            const_matches = list(art_const_re.finditer(text))
            if const_matches or re.search(r"\bof\s+the\s+Constitution\b", text, re.I):
                any_art_re = re.compile(
                    r"\barticles?\s+(\d+[A-Z]*(?:\s*\([0-9a-zA-Z]+\))*(?:\s+(?:and|or)\s+\d+[A-Z]*(?:\s*\([0-9a-zA-Z]+\))*)*)",
                    re.IGNORECASE,
                )
                art_iter = list(any_art_re.finditer(text))
            else:
                art_iter = const_matches
            for m in art_iter:
                raw_arts = m.group(1)
                matched_text = m.group(0).strip()
                art_tokens = re.split(r"\s+(?:and|or)\s+", raw_arts, flags=re.I)
                for art_tok in art_tokens:
                    art_tok = art_tok.strip()
                    art_base = re.match(r"^(\d+[A-Z]*)", art_tok).group(1)
                    # Check struck-down constitutional articles
                    sc_hit = None
                    for h in self.corpus.sc_holdings:
                        if h["act_id"] == "IND_CONST" and (
                            h["section"].upper() == art_tok.replace(" ", "").upper()
                            or h["section"].upper() == art_base.upper()
                        ):
                            sc_hit = h
                            break
                    if sc_hit:
                        self._add_fault(
                            kind="heldUnconstitutional",
                            site_clause=c.number,
                            site_path=path,
                            words=matched_text,
                            evidence_type="held",
                            evidence_data={
                                "act_id": "IND_CONST",
                                "section": art_tok,
                                "case": sc_hit["case"],
                                "holding": sc_hit["holding"],
                            },
                            note=f"Cites Article {art_tok} of the Constitution, struck down in {sc_hit['case']}.",
                            suggestion=sc_hit.get("suggestion", "Remove citation to struck-down constitutional provision."),
                            dedup_key=f"sc_const:{art_tok}",
                        )
                    elif art_base in self.corpus.const_omitted:
                        self._add_fault(
                            kind="refToInactive",
                            site_clause=c.number,
                            site_path=path,
                            words=matched_text,
                            evidence_type="repealedActRef",
                            evidence_data={
                                "act_id": "IND_CONST",
                                "act_title": f"Constitution of India, Article {art_base} (Omitted)",
                                "section": art_base,
                                "repealed_by": "Constitutional Amendment (Article omitted from the Constitution of India)",
                                "successor_act_id": "",
                                "successor_title": "",
                                "successor_section": "",
                            },
                            note=f"Cites omitted Constitutional Article {art_base}.",
                            suggestion=f"Remove citation to omitted Article {art_base} of the Constitution.",
                            dedup_key=f"const_omitted:{art_base}",
                        )
                    elif art_base in self.corpus.const_articles:
                        self._add_ref(
                            src_clause=c.number,
                            src_path=path,
                            dst_kind="constitution",
                            dst_act_id="IND_CONST",
                            dst_sec=art_base,
                            dst_path="",
                            dst_idx=None,
                            dst_label=f"Constitution of India, Article {art_base}",
                            matched_text=matched_text,
                        )
                    else:
                        self._add_fault(
                            kind="danglingRef",
                            site_clause=c.number,
                            site_path=path,
                            words=matched_text,
                            evidence_type="reading",
                            evidence_data={
                                "act_id": "IND_CONST",
                                "act_title": "Constitution of India",
                                "missing_section": art_base,
                            },
                            note=f"Cites non-existent Article {art_base} of the Constitution of India.",
                            suggestion="Verify and correct the Article number of the Constitution.",
                            dedup_key=f"dangling_const:{art_base}",
                        )

    # 5. Internal bill cross-references & level-word slips
    def _check_internal_citations(self) -> None:
        # Compound: "sub-section (9) of clause 4" / "clause (b) of sub-section (2) of section 17" / "sub-clause (1) of clause 4"
        triple_re = re.compile(
            r"\b(clause|sub-clause|paragraph|item)\s*\(([0-9A-Za-z]+)\)\s+of\s+"
            r"(sub-section|sub-clause)\s*\(([0-9A-Za-z]+)\)\s+of\s+(?:clause|section)\s+(\d+[A-Z]*)\b"
            r"(?!\s+of\s+the\s+[A-Z])",
            re.IGNORECASE,
        )
        compound_re = re.compile(
            r"\b(sub-section|subsection|sub-clause|subclause|clause|paragraph)\s*\(([0-9A-Za-z]+)\)\s+of\s+"
            r"(?:clause|section)\s+(\d+[A-Z]*)\b(?!\s+of\s+the\s+[A-Z])",
            re.IGNORECASE,
        )
        local_sub_re = re.compile(
            r"\b(sub-section|subsection|sub-clause|subclause|clause|paragraph)\s*\(([0-9A-Za-z]+)\)"
            r"(?:\s+of\s+this\s+(?:clause|section|sub-clause|sub-section)\b)?",
            re.IGNORECASE,
        )
        plain_clause_re = re.compile(
            r"\b(?:clause|section)\s+(\d+[A-Z]*)\b",
            re.IGNORECASE,
        )

        # Build set of (clause_num, parent_path) that are amending instructions targeting another Act
        amending_parents: Set[Tuple[str, str]] = set()
        for c in self.bill.clauses:
            if re.search(r"amendments?\s+to\s+certain\s+acts", c.heading, re.I):
                amending_parents.add((c.number, ""))
            for sub in c.subdivisions:
                if re.search(r"shall\s+be\s+amended\s+in\s+the\s+following\s+manner|^\s*In\s+section\s+\d+[A-Z]*\s+of\s+the\s+[A-Z]", sub.text, re.I):
                    amending_parents.add((c.number, sub.path))

        for c, path, text in self._iter_units():
            # Skip explicit amending instructions targeting another Act ("In section 14 of the TRAI Act, in clause (c), for sub-clauses (i)...")
            if (c.number, "") in amending_parents or (c.number, path) in amending_parents:
                continue
            parent_p = "/".join(path.split("/")[:-1]) if "/" in path else ""
            if parent_p and (c.number, parent_p) in amending_parents:
                continue
            if re.search(r"^\s*In\s+section\s+\d+[A-Z]*\s+of\s+the\s+[A-Z]", text):
                continue
            if re.search(r"shall\s+be\s+(?:amended\s+in\s+the\s+following\s+manner|omitted|substituted|inserted)", text, re.I):
                continue

            consumed: List[Tuple[int, int]] = []

            def _overlaps(s: int, e: int) -> bool:
                return any(not (e <= cs or s >= ce) for cs, ce in consumed)

            # First mark external "section X of the <Act>" spans as consumed so internal matcher ignores them
            for ext_m in re.finditer(
                r"\b(?:clause\s*\([0-9a-zA-Z]+\)\s+of\s+)?(?:sub-section\s*\([0-9a-zA-Z]+\)\s+of\s+)?"
                r"(?:section|sections)\s+\d+[A-Z]*(?:\s+and\s+section\s+\d+[A-Z]*)?\s+of\s+the\s+[A-Z][A-Za-z0-9,\-\s\(\)&']+?(?:Act|Code|Sanhita|Adhiniyam|Regulation)",
                text,
            ):
                consumed.append((ext_m.start(), ext_m.end()))

            # A0. Coordinated local/cross subdivision references:
            # e.g. "clause (b) or clause (c) of sub-section (1)" or "clause (a) of sub-section (1)"
            coord_local_re = re.compile(
                r"\b(clause|sub-clause)\s*\(([0-9A-Za-z]+)\)\s+(?:or|and)\s+(?:clause|sub-clause)\s*\(([0-9A-Za-z]+)\)\s+of\s+"
                r"(sub-section|sub-clause)\s*\(([0-9A-Za-z]+)\)(?:\s+of\s+(?:clause|section)\s+(\d+[A-Z]*))?",
                re.IGNORECASE,
            )
            for m in coord_local_re.finditer(text):
                if _overlaps(m.start(), m.end()):
                    continue
                consumed.append((m.start(), m.end()))
                sub_a, sub_b, parent_sub = m.group(2), m.group(3), m.group(5)
                target_num = m.group(6) or c.number
                for leaf in (sub_a, sub_b):
                    self._resolve_internal_target(c, path, target_num, f"{parent_sub}/{leaf}", m.group(1).lower(), m.group(0))

            local_pair_re = re.compile(
                r"\b(clause|sub-clause)\s*\(([0-9A-Za-z]+)\)\s+of\s+(sub-section|sub-clause)\s*\(([0-9A-Za-z]+)\)"
                r"(?!\s+of\s+(?:clause|section)\s+\d)",
                re.IGNORECASE,
            )
            for m in local_pair_re.finditer(text):
                if _overlaps(m.start(), m.end()):
                    continue
                consumed.append((m.start(), m.end()))
                leaf, parent_sub = m.group(2), m.group(4)
                self._resolve_internal_target(c, path, c.number, f"{parent_sub}/{leaf}", m.group(1).lower(), m.group(0))

            # A. Triple internal references: clause (a) of sub-section (1) of section X
            for m in triple_re.finditer(text):
                if _overlaps(m.start(), m.end()):
                    continue
                consumed.append((m.start(), m.end()))
                sub2 = m.group(2)
                sub1 = m.group(4)
                target_num = m.group(5)
                target_path = f"{sub1}/{sub2}"
                self._resolve_internal_target(c, path, target_num, target_path, m.group(1).lower(), m.group(0))

            # B. Compound internal references: sub-section (9) of clause 4
            for m in compound_re.finditer(text):
                if _overlaps(m.start(), m.end()):
                    continue
                consumed.append((m.start(), m.end()))
                lvl_word = m.group(1).lower().replace("subsection", "sub-section").replace("subclause", "sub-clause")
                desig = m.group(2)
                target_num = m.group(3)
                self._resolve_internal_target(c, path, target_num, desig, lvl_word, m.group(0))

            # C. Local subdivision references within the same clause: "clause (2) of this clause", "sub-clause (1)"
            for m in local_sub_re.finditer(text):
                if _overlaps(m.start(), m.end()):
                    continue
                # Check if immediately followed by "of section/clause/sub-section" (already handled or external)
                tail = text[m.end():m.end() + 40]
                if re.match(r"\s+of\s+(?:the\s+|section\s+|clause\s+|sub-section\s+|sub-clause\s+)", tail, re.I):
                    continue
                consumed.append((m.start(), m.end()))
                lvl_word = m.group(1).lower().replace("subsection", "sub-section").replace("subclause", "sub-clause")
                desig = m.group(2)
                self._resolve_internal_target(c, path, c.number, desig, lvl_word, m.group(0), is_local=True)

            # D. Plain clause/section references: "clause 3", "section 28"
            for m in plain_clause_re.finditer(text):
                if _overlaps(m.start(), m.end()):
                    continue
                tail = text[m.end():m.end() + 30]
                if re.match(r"\s+of\s+the\s+[A-Z]", tail):
                    continue
                # Skip if followed by "(2)" which was already handled or is a level-word phrase
                if re.match(r"\s*\(", tail):
                    continue
                consumed.append((m.start(), m.end()))
                target_num = m.group(1)
                self._resolve_internal_target(c, path, target_num, "", "clause", m.group(0))

    def _resolve_internal_target(
        self,
        src_clause: Clause,
        src_path: str,
        target_num: str,
        target_sub: str,
        lvl_word: str,
        matched_text: str,
        is_local: bool = False,
    ) -> None:
        # 1. Does target clause exist in the Bill?
        if target_num not in self.clause_by_num:
            self._add_fault(
                kind="danglingRef",
                site_clause=src_clause.number,
                site_path=src_path,
                words=matched_text,
                evidence_type="notAmong",
                evidence_data={"missing_clause": target_num},
                note=f"Dangling reference '{matched_text}': clause {target_num} does not exist in this Bill (proved by verified Index.lacks).",
                suggestion=f"Correct the reference to an existing clause number in the Bill.",
                dedup_key=f"notAmong:{target_num}",
            )
            return

        target_c = self.clause_by_num[target_num]

        # 2. Whole-clause reference
        if target_sub == "":
            if target_c.status == "in_force":
                self._add_ref(
                    src_clause=src_clause.number,
                    src_path=src_path,
                    dst_kind="internal",
                    dst_act_id="",
                    dst_sec=target_c.number,
                    dst_path="",
                    dst_idx=None,
                    dst_label=f"Clause {target_c.number}",
                    matched_text=matched_text,
                )
            else:
                self._add_fault(
                    kind="refToInactive",
                    site_clause=src_clause.number,
                    site_path=src_path,
                    words=matched_text,
                    evidence_type="inactive",
                    evidence_data={"clause": target_c.number, "path": ""},
                    note=f"Cites inactive clause {target_c.number} (status={target_c.status}).",
                    suggestion=f"Remove or update citation to inactive clause {target_c.number}.",
                    dedup_key=f"inactive:{target_c.number}",
                )
            return

        # 3. Level-word slip detection!
        # Case A: "clause (2)" (numeric designation with level word "clause") when (2) is a top-level sub-clause/sub-section
        if lvl_word == "clause" and target_sub.isdigit():
            # Implied path under current numeric parent (if local and inside a sub-clause), else "clause/<num>"
            parent_num = src_path.split("/")[0] if (is_local and src_path and src_path.split("/")[0].isdigit()) else ""
            said_path = f"{parent_num}/{target_sub}" if parent_num else f"clause/{target_sub}"
            if not target_c.has(said_path) and target_c.has(target_sub):
                target_sub_obj = next(s for s in target_c.subdivisions if s.path == target_sub)
                proper_word = "sub-section" if self.bill.is_enacted_act else "sub-clause"
                self._add_fault(
                    kind="wrongReference",
                    site_clause=src_clause.number,
                    site_path=src_path,
                    words=matched_text,
                    evidence_type="levelSlip",
                    evidence_data={
                        "clause": target_c.number,
                        "said": said_path,
                        "fits": target_sub,
                        "said_word": lvl_word,
                        "fits_word": target_sub_obj.level,
                    },
                    note=(
                        f"Level-word slip in '{matched_text}': uses 'clause ({target_sub})' "
                        f"(path '{said_path}' does not exist in clause {target_c.number}), "
                        f"whereas '({target_sub})' is a {proper_word} (path '{target_sub}')."
                    ),
                    suggestion=f"Replace 'clause ({target_sub})' with '{proper_word} ({target_sub})'.",
                    dedup_key=f"levelSlip:{target_c.number}:{said_path}:{target_sub}",
                )
                return

        # Case B: "sub-section (a)" or "sub-clause (a)" (lowercase alpha with numeric-level word) when "a" only exists as a child clause e.g. "1/a"
        if lvl_word in ("sub-section", "sub-clause") and len(target_sub) == 1 and target_sub.islower():
            if not target_c.has(target_sub):
                child_matches = [s.path for s in target_c.subdivisions if s.path.endswith(f"/{target_sub}")]
                if child_matches:
                    fits_path = child_matches[0]
                    self._add_fault(
                        kind="wrongReference",
                        site_clause=src_clause.number,
                        site_path=src_path,
                        words=matched_text,
                        evidence_type="levelSlip",
                        evidence_data={
                            "clause": target_c.number,
                            "said": target_sub,
                            "fits": fits_path,
                            "said_word": lvl_word,
                            "fits_word": "clause",
                        },
                        note=(
                            f"Level-word slip in '{matched_text}': uses '{lvl_word} ({target_sub})' "
                            f"(no top-level path '{target_sub}' in clause {target_c.number}), "
                            f"whereas '({target_sub})' is a clause at path '{fits_path}'."
                        ),
                        suggestion=f"Replace '{lvl_word} ({target_sub})' with 'clause ({target_sub})'.",
                        dedup_key=f"levelSlip:{target_c.number}:{target_sub}:{fits_path}",
                    )
                    return

        # 4. Resolve subdivision path (direct or scoped under current parent for local lettered clauses)
        resolved_path = target_sub
        if not target_c.has(resolved_path) and is_local and src_path:
            parent = src_path.split("/")[0]
            if parent and target_c.has(f"{parent}/{target_sub}"):
                resolved_path = f"{parent}/{target_sub}"

        if not target_c.has(resolved_path):
            self._add_fault(
                kind="danglingRef",
                site_clause=src_clause.number,
                site_path=src_path,
                words=matched_text,
                evidence_type="missing",
                evidence_data={"clause": target_c.number, "path": resolved_path},
                note=f"Dangling cross-reference '{matched_text}': clause {target_c.number} has no subdivision '{resolved_path}' (proved by !Sec.has).",
                suggestion=f"Correct '{matched_text}' to an existing subdivision of clause {target_c.number}.",
                dedup_key=f"missing:{target_c.number}:{resolved_path}",
            )
            return

        if not target_c.live(resolved_path):
            self._add_fault(
                kind="refToInactive",
                site_clause=src_clause.number,
                site_path=src_path,
                words=matched_text,
                evidence_type="inactive",
                evidence_data={"clause": target_c.number, "path": resolved_path},
                note=f"Reference '{matched_text}' points to inactive subdivision '{resolved_path}' of clause {target_c.number}.",
                suggestion=f"Remove or update citation to inactive subdivision '{resolved_path}'.",
                dedup_key=f"inactive:{target_c.number}:{resolved_path}",
            )
            return

        self._add_ref(
            src_clause=src_clause.number,
            src_path=src_path,
            dst_kind="internal",
            dst_act_id="",
            dst_sec=target_c.number,
            dst_path=resolved_path,
            dst_idx=target_c.find_idx(resolved_path),
            dst_label=f"Clause {target_c.number}({resolved_path})",
            matched_text=matched_text,
        )

    # 6. Conflicting & Circular Definitions
    def _check_definitions(self) -> None:
        # Match: "term" means <definiens>
        def_re = re.compile(
            r'["\u201c]([A-Za-z][A-Za-z0-9\s\-]{1,60})["\u201d]\s+(?:in\s+relation\s+to\s+[^,]+,\s+)?means\s+([^;.\n]{3,350})',
            re.IGNORECASE,
        )
        # Grounding anchors common in standard Indian legislative definitions (not circular)
        grounding_re = re.compile(
            r"\b(?:under\s+(?:section|clause|article|this\s+Act)|Act,\s*\d{4}|established\s+under|"
            r"notified\s+under|Official\s+Gazette|rules\s+made\s+under|article\s+\d+[A-Z]?\s+of\s+the\s+Constitution|"
            r"as\s+defined\s+(?:in|under)|of\s+the\s+(?:Board|Tribunal|Authority|Commission|Council)|"
            r"appointed\s+under|constituted\s+under)\b",
            re.IGNORECASE,
        )
        defs_by_term: Dict[str, List[Tuple[str, str, str, str]]] = defaultdict(list)

        for c, path, text in self._iter_units():
            # Skip "for the purposes of this section/clause" narrow-scope definitions for conflict checking
            narrow_scope = bool(re.search(r"for\s+the\s+purposes\s+of\s+this\s+(?:section|clause|sub-section|sub-clause)", text, re.I))
            for m in def_re.finditer(text):
                term_raw = m.group(1).strip()
                term_norm = term_raw.lower()
                definiens = m.group(2).strip()
                matched = m.group(0).strip()
                if not narrow_scope:
                    defs_by_term[term_norm].append((c.number, path, definiens, matched))

                # Direct self-circularity: exact term appears inside its own "means" clause without external grounding
                pat_self = re.compile(rf"\b{re.escape(term_norm)}\b", re.I)
                if pat_self.search(definiens) and not grounding_re.search(definiens):
                    if len(definiens.split()) <= 10 or re.match(rf"^(?:a|an|any|the)\s+{re.escape(term_norm)}\b", definiens, re.I):
                        self._add_fault(
                            kind="circular",
                            site_clause=c.number,
                            site_path=path,
                            words=matched,
                            evidence_type="reading",
                            evidence_data={"term": term_raw, "cycle": [term_raw, term_raw]},
                            note=f"Circular definition: term \"{term_raw}\" is defined directly in terms of itself without external grounding.",
                            suggestion=f"Define \"{term_raw}\" using independent, already-defined statutory terms.",
                            dedup_key=f"circ_self:{term_norm}",
                        )

        # Conflicting definitions within the Bill
        for term_norm, entries in defs_by_term.items():
            if len(entries) >= 2:
                first_c, first_p, first_def, _ = entries[0]
                for other_c, other_p, other_def, other_matched in entries[1:]:
                    if first_def.lower() != other_def.lower():
                        self._add_fault(
                            kind="conflictingDefinition",
                            site_clause=other_c,
                            site_path=other_p,
                            words=other_matched,
                            evidence_type="overlap",
                            evidence_data={
                                "other_clause": first_c,
                                "other_path": first_p,
                                "term": term_norm,
                                "why": f"Term \"{term_norm}\" is defined with 'means' in both clause {first_c}({first_p}) and clause {other_c}({other_p}) with different meanings in overlapping Act-wide scope.",
                            },
                            note=f"Conflicting definition of \"{term_norm}\": already defined in clause {first_c}({first_p}) with a different meaning.",
                            suggestion=f"Consolidate the definition of \"{term_norm}\" into a single definition or scope one explicitly 'for the purposes of this clause'.",
                            dedup_key=f"conflict_def:{term_norm}:{first_c}:{other_c}",
                        )

        # Mutual circularity (2-cycle: A defined solely via B, B defined solely via A)
        term_names = list(defs_by_term.keys())
        graph: Dict[str, Set[str]] = defaultdict(set)
        for t1 in term_names:
            _, _, def1, _ = defs_by_term[t1][0]
            for t2 in term_names:
                if t1 != t2 and re.search(rf"\b{re.escape(t2)}\b", def1, re.I):
                    # Only edge if def1 is short and lacks external grounding
                    if len(def1.split()) <= 15 and not re.search(r"\b(?:Act,\s*\d{4}|section\s+\d+|clause\s+\d+)\b", def1, re.I):
                        graph[t1].add(t2)
        reported_pairs: Set[Tuple[str, str]] = set()
        for t1 in term_names:
            for t2 in graph.get(t1, set()):
                if t1 in graph.get(t2, set()):
                    pair = tuple(sorted((t1, t2)))
                    if pair not in reported_pairs:
                        reported_pairs.add(pair)
                        c1, p1, _, m1 = defs_by_term[t1][0]
                        self._add_fault(
                            kind="circular",
                            site_clause=c1,
                            site_path=p1,
                            words=m1,
                            evidence_type="reading",
                            evidence_data={"term": t1, "cycle": [t1, t2, t1]},
                            note=f"Mutually circular definitions: \"{t1}\" and \"{t2}\" define each other in a closed cycle with no external grounding.",
                            suggestion=f"Ground at least one of \"{t1}\" or \"{t2}\" in independent terms.",
                            dedup_key=f"circ_pair:{pair[0]}:{pair[1]}",
                        )

    # 7. Numeric / Threshold Contradictions & Words-vs-Figures Mismatches
    def _check_numeric_and_figures(self) -> None:
        # Pattern A: Words followed by parenthesized Rs. figures, e.g. "five lakh rupees (Rs. 50,000)"
        words_then_rs_re = re.compile(
            r"\b((?:(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|"
            r"sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|"
            r"hundred|thousand|lakh|lakhs|lac|lacs|crore|crores|and)[\s\-]+)+)rupees\s*\(\s*(?:Rs\.?|₹|INR)\s*([\d,]+)\s*\)",
            re.IGNORECASE,
        )
        # Pattern B: Rs. figures followed by parenthesized words, e.g. "Rs. 10,00,000 (five lakh rupees)"
        rs_then_words_re = re.compile(
            r"(?:Rs\.?|₹|INR)\s*([\d,]+)\s*\(\s*((?:(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|"
            r"thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|"
            r"eighty|ninety|hundred|thousand|lakh|lakhs|lac|lacs|crore|crores|and)[\s\-]+)+)rupees\s*\)",
            re.IGNORECASE,
        )
        # Pattern C: "<words> (<digits>) days/months/years"
        words_then_unit_re = re.compile(
            r"\b((?:(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|"
            r"sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|"
            r"hundred|thousand|and)[\s\-]+)+)\(\s*(\d+)\s*\)\s*(days?|months?|years?)\b",
            re.IGNORECASE,
        )
        # Pattern D: Upper-inclusive bound ("not exceeding X" / "up to X") and lower-inclusive bound ("not less than X" / "at least X")
        upper_incl_re = re.compile(
            r"\b(?:not\s+exceeding|does\s+not\s+exceed|at\s+most|up\s+to)\s+"
            r"((?:Rs\.?|₹|INR)\s*[\d,]+(?:\s*(?:lakh|lakhs|crore|crores))?|"
            r"(?:(?:one|two|three|four|five|six|seven|eight|nine|ten|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|lakh|lakhs|crore|crores|and)\s+)+rupees)",
            re.IGNORECASE,
        )
        lower_incl_re = re.compile(
            r"\b(?:not\s+less\s+than|at\s+least)\s+"
            r"((?:Rs\.?|₹|INR)\s*[\d,]+(?:\s*(?:lakh|lakhs|crore|crores))?|"
            r"(?:(?:one|two|three|four|five|six|seven|eight|nine|ten|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|lakh|lakhs|crore|crores|and)\s+)+rupees)",
            re.IGNORECASE,
        )
        # Pattern E: Impossible single-subject range ("less than A and more than B" where A <= B)
        impossible_range_re = re.compile(
            r"\bless\s+than\s+(?:Rs\.?\s*)?([\d,]+)\s+(?:rupees\s+|days\s+)?and\s+(?:more|greater)\s+than\s+(?:Rs\.?\s*)?([\d,]+)\b",
            re.IGNORECASE,
        )

        for c, path, text in self._iter_units():
            # Words vs Figures checks
            for m in words_then_rs_re.finditer(text):
                w_val = parse_indian_number_words(m.group(1))
                d_val = int(m.group(2).replace(",", ""))
                if w_val is not None and w_val != d_val:
                    self._add_fault(
                        kind="figureSlip",
                        site_clause=c.number,
                        site_path=path,
                        words=m.group(0),
                        evidence_type="reading",
                        evidence_data={"words_value": w_val, "figures_value": d_val},
                        note=f"Words-vs-figures mismatch in '{m.group(0)}': words state {w_val:,} while figures state {d_val:,}.",
                        suggestion="Reconcile the written words and numeric figures so both express the identical amount.",
                        dedup_key=f"fig:{w_val}:{d_val}",
                    )

            for m in rs_then_words_re.finditer(text):
                d_val = int(m.group(1).replace(",", ""))
                w_val = parse_indian_number_words(m.group(2))
                if w_val is not None and w_val != d_val:
                    self._add_fault(
                        kind="figureSlip",
                        site_clause=c.number,
                        site_path=path,
                        words=m.group(0),
                        evidence_type="reading",
                        evidence_data={"words_value": w_val, "figures_value": d_val},
                        note=f"Figures-vs-words mismatch in '{m.group(0)}': figures state {d_val:,} while words state {w_val:,}.",
                        suggestion="Reconcile the numeric figures and written words so both express the identical amount.",
                        dedup_key=f"fig:{d_val}:{w_val}",
                    )

            for m in words_then_unit_re.finditer(text):
                w_val = parse_indian_number_words(m.group(1))
                d_val = int(m.group(2))
                if w_val is not None and w_val != d_val:
                    self._add_fault(
                        kind="figureSlip",
                        site_clause=c.number,
                        site_path=path,
                        words=m.group(0),
                        evidence_type="reading",
                        evidence_data={"words_value": w_val, "figures_value": d_val},
                        note=f"Words-vs-figures mismatch in '{m.group(0)}': words state {w_val} while numeral states {d_val}.",
                        suggestion="Reconcile the written count and parenthesized numeral.",
                        dedup_key=f"fig_unit:{w_val}:{d_val}",
                    )

            # Boundary overlap contradiction: "not exceeding X" (<= X) AND "not less than X" (>= X) at exact X
            uppers = [(m, parse_indian_amount(m.group(1))) for m in upper_incl_re.finditer(text)]
            lowers = [(m, parse_indian_amount(m.group(1))) for m in lower_incl_re.finditer(text)]
            for um, uval in uppers:
                if uval is None:
                    continue
                for lm, lval in lowers:
                    if lval is None:
                        continue
                    if uval == lval:
                        # Exclude benign single-range "not less than X and not exceeding X" (rare) vs competing branches
                        # Check if both apply to different forums/branches/consequences ("exclusively", "and any claim", "shall lie")
                        between = text[min(um.start(), lm.start()):max(um.end(), lm.end()) + 80]
                        if re.search(r"\b(?:exclusively|Appellate\s+Tribunal|High\s+Court|and\s+any\s+|whereas|shall\s+lie|penalty|fine|jurisdiction)\b", text, re.I):
                            quote = text[min(um.start(), lm.start()):min(len(text), max(um.end(), lm.end()) + 70)].strip()
                            self._add_fault(
                                kind="contradiction",
                                site_clause=c.number,
                                site_path=path,
                                words=quote,
                                evidence_type="reading",
                                evidence_data={
                                    "threshold": uval,
                                    "upper_phrase": um.group(0),
                                    "lower_phrase": lm.group(0),
                                },
                                note=(
                                    f"Numeric boundary contradiction at Rs. {uval:,}: "
                                    f"'{um.group(0)}' (<= {uval:,}) and '{lm.group(0)}' (>= {uval:,}) "
                                    f"both include the exact boundary value Rs. {uval:,}, assigning incompatible/exclusive rules simultaneously."
                                ),
                                suggestion=f"Change '{lm.group(0)}' to 'exceeding {lm.group(1)}' (> {uval:,}) so the partition at Rs. {uval:,} is disjoint.",
                                dedup_key=f"boundary:{uval}",
                            )

            # Impossible numeric interval
            for m in impossible_range_re.finditer(text):
                a_val = int(m.group(1).replace(",", ""))
                b_val = int(m.group(2).replace(",", ""))
                if a_val <= b_val:
                    self._add_fault(
                        kind="impossibleRule",
                        site_clause=c.number,
                        site_path=path,
                        words=m.group(0),
                        evidence_type="reading",
                        evidence_data={"upper": a_val, "lower": b_val},
                        note=f"Impossible numeric condition '{m.group(0)}': no value can be simultaneously less than {a_val:,} and greater than {b_val:,}.",
                        suggestion="Fix the reversed interval bounds so the condition is satisfiable.",
                        dedup_key=f"imposs:{a_val}:{b_val}",
                    )

    # 8. Constitutional / Basic Structure Red Flags
    def _check_constitutional_red_flags(self) -> None:
        # A. Judicial-review ouster clauses purporting to bar High Court (Art. 226/227) or Supreme Court (Art. 32) writ jurisdiction
        ouster_re = re.compile(
            r"(?:no\s+court[^.;]{0,160}?(?:High\s+Court|Supreme\s+Court|article\s+(?:32|226|227)|writ\s+(?:petition|jurisdiction))[^.;]{0,120}|"
            r"(?:High\s+Court|Supreme\s+Court)[^.;]{0,100}?shall\s+(?:not\s+have\s+jurisdiction|have\s+no\s+jurisdiction|be\s+barred)[^.;]{0,80}|"
            r"bar\s+(?:the\s+)?writ\s+jurisdiction\s+of\s+(?:any\s+)?(?:High\s+Court|Supreme\s+Court)[^.;]{0,80})",
            re.IGNORECASE,
        )
        savings_re = re.compile(
            r"\b(?:without\s+prejudice\s+to|save\s+as\s+provided\s+under|except\s+under|subject\s+to)\s+(?:the\s+writ\s+jurisdiction|articles?\s+(?:32|226|227))",
            re.IGNORECASE,
        )

        # B. Retrospective criminal penalties violating Art. 20(1)
        retro_crim_re = re.compile(
            r"(?:(?:offence|punishable|imprisonment|prosecution|criminal\s+liability)[^.;]{0,160}?"
            r"(?:with\s+retrospective\s+effect|retrospectively\s+from|prior\s+to\s+the\s+commencement)|"
            r"(?:with\s+retrospective\s+effect|deemed\s+to\s+have\s+been\s+an\s+offence)[^.;]{0,160}?"
            r"(?:offence|punishable|imprisonment|prosecution))",
            re.IGNORECASE,
        )

        for c, path, text in self._iter_units():
            m_ouster = ouster_re.search(text)
            if m_ouster and not savings_re.search(text):
                self._add_fault(
                    kind="heldUnconstitutional",
                    site_clause=c.number,
                    site_path=path,
                    words=m_ouster.group(0).strip(),
                    evidence_type="held",
                    evidence_data={
                        "act_id": "IND_CONST",
                        "section": "226",
                        "case": "L. Chandra Kumar v. Union of India, (1997) 3 SCC 261",
                        "holding": (
                            "Judicial review by the High Courts under Articles 226/227 and the Supreme Court "
                            "under Article 32 is an inviolable part of the Basic Structure of the Constitution; "
                            "statutory ouster clauses excluding writ jurisdiction are unconstitutional."
                        ),
                    },
                    note=(
                        "Constitutional Basic Structure violation (Article 226 / L. Chandra Kumar): "
                        "ouster clause purports to bar High Court/Supreme Court writ jurisdiction."
                    ),
                    suggestion=(
                        "Restrict the bar strictly to 'civil courts' and expressly preserve writ jurisdiction "
                        "of the Supreme Court under Article 32 and High Courts under Articles 226 and 227."
                    ),
                    dedup_key=f"ouster:{path}",
                )

            m_retro = retro_crim_re.search(text)
            if m_retro:
                self._add_fault(
                    kind="heldUnconstitutional",
                    site_clause=c.number,
                    site_path=path,
                    words=m_retro.group(0).strip(),
                    evidence_type="held",
                    evidence_data={
                        "act_id": "IND_CONST",
                        "section": "20(1)",
                        "case": "Rao Shiv Bahadur Singh v. State of Vindhya Pradesh, AIR 1953 SC 394",
                        "holding": (
                            "Article 20(1) of the Constitution prohibits ex post facto criminal laws: "
                            "no person may be convicted of an offence or subjected to a greater penalty "
                            "under a retrospective criminal enactment."
                        ),
                    },
                    note=(
                        "Constitutional violation (Article 20(1)): creates or enhances criminal liability "
                        "with retrospective effect."
                    ),
                    suggestion="Make criminal offences and penalties strictly prospective from the date of commencement.",
                    dedup_key=f"retro_art20:{path}",
                )


# ---------------------------------------------------------------------------
# Lean 4 Proof Module Emitter (ZERO sorry, ZERO native_decide)
# ---------------------------------------------------------------------------

def _lean_str(s: str) -> str:
    escaped = (
        s.replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\n", "\\n")
        .replace("\r", "")
        .replace("\t", "\\t")
    )
    return f'"{escaped}"'


def _lean_char(ch: str) -> str:
    if ch == "'":
        return "'\\''"
    if ch == "\\":
        return "'\\\\'"
    if ch == "\n":
        return "'\\n'"
    if ch == "\r":
        return "'\\r'"
    if ch == "\t":
        return "'\\t'"
    if ord(ch) < 32 or ord(ch) > 126:
        return f"Char.ofNat {ord(ch)}"
    return f"'{ch}'"


def _lean_chars_lit(s: str) -> str:
    return "[" + ", ".join(_lean_char(c) for c in s) + "]"


def _lean_status(st: str) -> str:
    mapping = {
        "in_force": ".inForce",
        "inForce": ".inForce",
        "repealed": ".repealed",
        "omitted": ".omitted",
        "substituted": ".substituted",
        "superseded": ".superseded",
        "spent": ".spent",
        "struckDown": ".struckDown",
        "notYetEnforced": ".notYetEnforced",
        "reserved": ".reserved",
    }
    return mapping.get(st, ".inForce")


def _safe_ident(prefix: str, raw: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_]", "_", raw)
    return f"{prefix}{cleaned}"


def emit_lean_module(
    bill: Bill,
    faults: List[LintFault],
    refs: List[VerifiedRef],
    module_name: str,
) -> str:
    pfx = f"/in/bill/{bill.bill_id}/c"
    lines: List[str] = [
        "import IndianLaw.Kernel.Basic",
        "import IndianLaw.Kernel.Index",
        "import IndianLaw.Kernel.Words",
        "import IndianLaw.Kernel.Fault",
        "",
        "/-!",
        f"# Lean 4 Formal Bill Lint Certificate: {bill.title}",
        "",
        f"* Bill ID: `{bill.bill_id}` ({bill.bill_number})",
        f"* Stage: {bill.stage}",
        f"* Clauses verified: {len(bill.clauses)}",
        f"* Verified live cross-references: {len(refs)}",
        f"* Detected faults: {len(faults)}",
        "",
        "Generated automatically by `tools/lint_bill.py`. Every theorem in this module is checked",
        "directly by Lean 4's kernel (`decide +kernel` / `rfl`) with zero unproven placeholders.",
        "-/",
        "",
        f"namespace {module_name}",
        "open IndianLaw",
        "",
    ]

    # 1. External statutory/constitutional Sec anchors referenced by refs or repealedActRef faults
    ext_defs: Dict[str, Tuple[str, str]] = {}  # ident -> (canonical_id, lean_status)
    for r in refs:
        if r.dst_kind == "central":
            ident = _safe_ident("ext_", f"{r.dst_act_id}_s{r.dst_sec}")
            ext_defs[ident] = (f"/in/central/{r.dst_act_id}/s{r.dst_sec}", ".inForce")
        elif r.dst_kind == "constitution":
            ident = _safe_ident("ext_const_art", r.dst_sec)
            ext_defs[ident] = (f"/in/const/art{r.dst_sec}", ".inForce")

    for f in faults:
        if f.evidence_type == "repealedActRef":
            aid = f.evidence_data["act_id"]
            sec = f.evidence_data.get("section") or "1"
            ident = _safe_ident("ext_rep_", f"{aid}_s{sec}")
            cid = f"/in/const/art{sec}" if aid == "IND_CONST" else f"/in/central/{aid}/s{sec}"
            st = ".omitted" if aid == "IND_CONST" else ".repealed"
            ext_defs[ident] = (cid, st)

    if ext_defs:
        lines.append("-- External Indian Law provisions (Central Acts & Constitution of India) cited by the Bill.")
        for ident, (cid, st) in sorted(ext_defs.items()):
            lines.append(f"noncomputable def {ident} : Sec := ⟨{_lean_str(cid)}, {st}, []⟩")
        lines.append("")

    # 2. Bill Clauses as Sec definitions
    lines.append("-- Formal structure of every clause and subdivision in the Bill.")
    clause_idents: Dict[str, str] = {}
    for c in bill.clauses:
        ident = _safe_ident("c", c.number)
        clause_idents[c.number] = ident
        subs_lit = ", ".join(
            f"({_lean_str(s.path)}, {_lean_status(s.status)})" for s in c.subdivisions
        )
        lines.append(
            f"noncomputable def {ident} : Sec := ⟨{_lean_str(pfx + c.number)}, {_lean_status(c.status)}, [{subs_lit}]⟩"
        )
    lines.append("")

    # Sort clauses by (keyOf false num, num) in strictly ascending lexicographic List Char order for IndexPart!
    sorted_clauses = sorted(bill.clauses, key=lambda c: (key_of(False, c.number), c.number))
    grouped: Dict[str, List[str]] = {}
    for c in sorted_clauses:
        k = key_of(False, c.number)
        grouped.setdefault(k, []).append(c.number)

    sorted_sec_idents = [clause_idents[c.number] for c in sorted_clauses]
    groups_lit = ", ".join(
        f"⟨{_lean_str(k)}, [{', '.join(_lean_str(n) for n in nums)}]⟩"
        for k, nums in grouped.items()
    )
    lines.append("/-- All clauses of the Bill in verified index-key order. -/")
    lines.append(f"noncomputable def clauses : List Sec := [{', '.join(sorted_sec_idents)}]")
    lines.append("")
    lines.append("/-- Kernel-checked `IndexPart` proving every clause is indexed in ascending key order. -/")
    lines.append(
        f"noncomputable def billIndexPart : IndexPart := ⟨false, {_lean_str(pfx)}, \"\", \"\", clauses, [{groups_lit}], by decide +kernel⟩"
    )
    lines.append("")
    lines.append("/-- Complete verified `Index` for the Bill. -/")
    lines.append(
        f"noncomputable def billIndex : Index := ⟨false, {_lean_str(pfx)}, [billIndexPart], by decide +kernel⟩"
    )
    lines.append("")

    # 3. Verified live cross-references (Ref)
    def _loc_lit(clause_num: str, sub_path: str, idx: Optional[int]) -> str:
        ident = clause_idents[clause_num]
        idx_s = "none" if idx is None else f"some {idx}"
        return f"⟨{ident}, {_lean_str(sub_path)}, {idx_s}⟩"

    ref_lits: List[str] = []
    for r in refs:
        src_l = _loc_lit(r.src_clause, r.src_path, r.src_idx)
        if r.dst_kind == "internal":
            dst_l = _loc_lit(r.dst_sec, r.dst_path, r.dst_idx)
        elif r.dst_kind == "central":
            ident = _safe_ident("ext_", f"{r.dst_act_id}_s{r.dst_sec}")
            dst_l = f"⟨{ident}, \"\", none⟩"
        else:
            ident = _safe_ident("ext_const_art", r.dst_sec)
            dst_l = f"⟨{ident}, \"\", none⟩"
        ref_lits.append(f"  ⟨{src_l}, {dst_l}⟩")

    lines.append("/-- All sound internal and external cross-references resolved against Indian law in force. -/")
    if ref_lits:
        lines.append("noncomputable def refs : List Ref := [\n" + ",\n".join(ref_lits) + "\n]")
    else:
        lines.append("noncomputable def refs : List Ref := []")
    lines.append("")

    # 4. Faults vs Clean Bill Certification
    if faults:
        lines.append("-- Kernel-checked drafting, structural, logical, and constitutional faults detected in the Bill.")
        fault_names: List[str] = []
        parens_faults: List[str] = []

        for idx_f, f in enumerate(faults, start=1):
            fname = f"f_{idx_f}"
            fault_names.append(fname)
            site_l = _loc_lit(f.site_clause, f.site_path, f.site_idx)

            ev_str = ""
            if f.evidence_type == "repealedActRef":
                aid = f.evidence_data["act_id"]
                sec = f.evidence_data.get("section") or "1"
                ident = _safe_ident("ext_rep_", f"{aid}_s{sec}")
                ev_str = f".repealedActRef {ident}"
            elif f.evidence_type == "missing":
                tc = clause_idents[f.evidence_data["clause"]]
                ev_str = f".missing {tc} {_lean_str(f.evidence_data['path'])}"
            elif f.evidence_type == "notAmong":
                ev_str = f".notAmong {_lean_str(f.evidence_data['missing_clause'])} {_lean_str(bill.bill_id)} billIndex 0 1"
            elif f.evidence_type == "levelSlip":
                tc = clause_idents[f.evidence_data["clause"]]
                ev_str = f".levelSlip {tc} {_lean_str(f.evidence_data['said'])} {_lean_str(f.evidence_data['fits'])}"
            elif f.evidence_type == "duplicate":
                tc = clause_idents[f.evidence_data["clause"]]
                ev_str = f".duplicate {tc} {_lean_str(f.evidence_data['path'])}"
            elif f.evidence_type == "gap":
                tc = clause_idents[f.evidence_data["clause"]]
                ev_str = (
                    f".gap {tc} {_lean_str(f.evidence_data['before'])} "
                    f"{_lean_str(f.evidence_data['skipped'])} {_lean_str(f.evidence_data['after'])}"
                )
            elif f.evidence_type == "inactive":
                tc = clause_idents[f.evidence_data["clause"]]
                ev_str = f".inactive {tc} {_lean_str(f.evidence_data['path'])}"
            elif f.evidence_type == "parens":
                wname = f"w_{idx_f}"
                lines.append(f"noncomputable def {wname} : List Char := {_lean_chars_lit(f.words)}")
                ev_str = f".parens {wname}"
                parens_faults.append(fname)
            elif f.evidence_type == "overlap":
                oc = f.evidence_data["other_clause"]
                op = f.evidence_data["other_path"]
                oidx = bill.clause_map()[oc].find_idx(op)
                oloc = _loc_lit(oc, op, oidx)
                ev_str = f".overlap {oloc} {_lean_str(f.evidence_data['term'])} {_lean_str(f.evidence_data['why'])}"
            elif f.evidence_type == "held":
                ev_str = f".held {site_l} {_lean_str(f.evidence_data['case'])} {_lean_str(f.evidence_data['holding'])}"
            else:
                ev_str = f".reading {_lean_str(f.words)} {_lean_str(f.note)}"

            doc_note = f.note.replace("/-", "/ -").replace("-/", "- /")
            lines.append(f"/-- Fault #{idx_f} [{f.family}/{f.kind}] at clause {f.site_clause}({f.site_path}): {doc_note} -/")
            lines.append(
                f"noncomputable def {fname} : Fault := {{\n"
                f"  id := {_lean_str(f.id)},\n"
                f"  kind := .{f.kind},\n"
                f"  site := {site_l},\n"
                f"  words := {_lean_str(f.words)},\n"
                f"  evidence := {ev_str},\n"
                f"  note := {_lean_str(f.note)}\n"
                f"}}"
            )
            lines.append("")

        lines.append(f"noncomputable def faults : List Fault := [{', '.join(fault_names)}]")
        lines.append("")
        lines.append("/-- Sound non-faulty cross-references in the draft Bill are still individually verified. -/")
        lines.append("theorem valid_refs_sound : refs.all Ref.ok = true := by decide +kernel")
        lines.append("")
        lines.append(f"/-- Exact number of detected faults in this draft Bill ({len(faults)}). -/")
        lines.append(f"theorem fault_count : faults.length = {len(faults)} := rfl")
        lines.append("")
        lines.append("/-- Every detected fault sits on an existing Bill provision and its evidence passes Lean's kernel checker. -/")
        lines.append("theorem all_faults_ok : faults.all Fault.ok = true := by decide +kernel")
        lines.append("")
        for fname in fault_names:
            lines.append(f"theorem {fname}_ok : {fname}.ok = true := by decide +kernel")
        lines.append("")
        if parens_faults:
            conj = " ∧ ".join(f"{fn}.counted" for fn in parens_faults)
            proof = "rfl" if len(parens_faults) == 1 else "⟨" + ", ".join("rfl" for _ in parens_faults) + "⟩"
            lines.append("set_option maxRecDepth 100000 in")
            lines.append("/-- Every parenthesis fault's character list equals its verbatim statutory text. -/")
            lines.append(f"theorem parens_counted : {conj} := {proof}")
            lines.append("")
        lines.append("/-- Every fault kind belongs to the canonical 19-kind taxonomy. -/")
        lines.append("theorem all_faults_current : faults.all (fun f => f.kind.current) = true := by decide +kernel")
        lines.append("")
        proved_n = sum(1 for f in faults if f.proves)
        lines.append("/-- Number of mechanically kernel-proved structural faults (`Evidence.proves = true`). -/")
        lines.append(f"theorem proved_fault_count : (faults.filter (fun f => f.evidence.proves)).length = {proved_n} := by decide +kernel")
        lines.append("")
        families_present = sorted({f.family for f in faults})
        if len(families_present) == 5:
            lines.append("/-- The draft Bill exhibits defects across all 5 canonical fault families. -/")
            lines.append(
                "theorem covers_all_five_families :\n"
                "    [Family.reference, .numbering, .wording, .logic, .outdated].all\n"
                "      (fun fam => faults.any (fun f => f.kind.family == fam)) = true := by decide +kernel"
            )
            lines.append("")
    else:
        # CLEAN / REVISED BILL CERTIFICATION!
        lines.append("/-- Zero faults detected in the revised Bill. -/")
        lines.append("noncomputable def faults : List Fault := []")
        lines.append("")
        # Collect all worded texts for kernel parenthesis-balance certificate
        all_texts: List[str] = []
        for c in bill.clauses:
            if c.text.strip():
                all_texts.append(c.text)
            for s in c.subdivisions:
                if s.text.strip():
                    all_texts.append(s.text)
        for ti, txt in enumerate(all_texts, start=1):
            lines.append(f"noncomputable def text_{ti} : List Char := {_lean_chars_lit(txt)}")
        lines.append(
            f"noncomputable def allClauseTexts : List (List Char) := [{', '.join(f'text_{i}' for i in range(1, len(all_texts) + 1))}]"
        )
        lines.append("")
        lines.append("/-- Every internal and external cross-reference in the revised Bill exists and is in force. -/")
        lines.append("theorem bill_sound : refs.all Ref.ok = true := by decide +kernel")
        lines.append("")
        lines.append("/-- Semantic soundness corollary: every cited provision exists (`Sec.has`) and is live (`Sec.live`). -/")
        lines.append(
            "theorem bill_refs_live :\n"
            "    ∀ r ∈ refs, r.src.sec.has r.src.path = true ∧ r.dst.sec.live r.dst.path = true :=\n"
            "  Ref.all_sound bill_sound"
        )
        lines.append("")
        lines.append("/-- Zero faults remain in the revised Bill. -/")
        lines.append("theorem bill_no_faults : faults = [] := rfl")
        lines.append("")
        lines.append("/-- Every clause and subdivision of the revised Bill has balanced parentheses (kernel-verified). -/")
        lines.append(
            "theorem bill_parens_balanced :\n"
            "    allClauseTexts.all (fun cs => !parensUnbalanced cs none 0) = true := by decide +kernel"
        )
        lines.append("")
        lines.append("/-- No clause of the revised Bill contains duplicate subdivision designations (kernel-verified). -/")
        lines.append(
            "theorem bill_no_duplicate_designations :\n"
            "    clauses.all (fun s => s.subs.all (fun x => decide (s.count x.1 = 1))) = true := by decide +kernel"
        )
        lines.append("")
        lines.append("/-- Every clause and subdivision of the revised Bill is in force. -/")
        lines.append(
            "theorem bill_all_in_force :\n"
            "    clauses.all (fun s => s.status == .inForce && s.subs.all (fun x => x.2 == .inForce)) = true := by decide +kernel"
        )
        lines.append("")

    lines.append(f"end {module_name}")
    lines.append("")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Human-Readable, Markdown & JSON Report Formatters
# ---------------------------------------------------------------------------

def render_human_report(
    bill: Bill,
    faults: List[LintFault],
    refs: List[VerifiedRef],
    corpus: IndianLawCorpus,
    lean_out: Optional[Path] = None,
    lean_ok: Optional[bool] = None,
) -> str:
    fam_counts = Counter(f.family for f in faults)
    out = [
        "=" * 78,
        f"INDIAN PARLIAMENTARY BILL LINT REPORT",
        "=" * 78,
        f"Title          : {bill.title}",
        f"Bill ID        : {bill.bill_id} ({bill.bill_number})",
        f"House / Stage  : {bill.house} | {bill.stage}",
        f"Corpus Checked : {corpus.source_summary}",
        f"Clauses        : {len(bill.clauses)} clauses, {sum(len(c.subdivisions) for c in bill.clauses)} subdivisions",
        f"Verified Refs  : {len(refs)} live cross-references (internal + Central Acts + Constitution)",
        f"Total Faults   : {len(faults)} "
        + ("(PASS — ZERO DEFECTS)" if not faults else f"(FAIL — {sum(1 for f in faults if f.proves)} kernel-proved structural, {sum(1 for f in faults if not f.proves)} logic/constitutional)"),
    ]
    if fam_counts:
        fam_str = ", ".join(f"{k}={v}" for k, v in sorted(fam_counts.items()))
        out.append(f"By Family      : {fam_str}")
    if lean_out is not None:
        status_str = "VERIFIED BY LEAN 4 KERNEL (0 errors)" if lean_ok else ("NOT CHECKED" if lean_ok is None else "LEAN CHECK FAILED")
        out.append(f"Lean 4 Module  : {lean_out} [{status_str}]")
    out.append("-" * 78)

    if not faults:
        out.append("ALL CHECKS PASSED: Zero repealed-Act citations, zero dangling references,")
        out.append("zero level-word slips, zero numbering errors, balanced parentheses,")
        out.append("consistent thresholds/definitions, and zero Basic Structure violations.")
    else:
        for i, f in enumerate(faults, start=1):
            site_str = f"Clause {f.site_clause}" + (f"({f.site_path})" if f.site_path else "")
            badge = "KERNEL-PROVED" if f.proves else "RECORDED/HELD"
            out.append(f"[{i}] {f.family.upper()} / {f.kind}  [{badge}]  @ {site_str}")
            out.append(f"    Evidence   : {f.evidence_type} ({f.id})")
            out.append(f"    Quote      : {f.words[:160]}")
            out.append(f"    Finding    : {f.note}")
            if f.suggestion:
                out.append(f"    Fix        : {f.suggestion}")
            out.append("")
    out.append("=" * 78)
    return "\n".join(out)


def render_markdown_report(
    bill: Bill,
    faults: List[LintFault],
    refs: List[VerifiedRef],
    corpus: IndianLawCorpus,
) -> str:
    fam_counts = Counter(f.family for f in faults)
    kind_counts = Counter(f.kind for f in faults)
    md = [
        f"# Indian Parliamentary Bill Lint Report: {bill.title}",
        "",
        f"- **Instrument ID**: `{bill.bill_id}` ({bill.bill_number})",
        f"- **Stage**: {bill.stage}",
        f"- **Corpus Checked Against**: {corpus.source_summary}",
        f"- **Total Clauses / Sections Parsed**: {len(bill.clauses)} ({sum(len(c.subdivisions) for c in bill.clauses)} subdivisions)",
        f"- **Verified Live Cross-References**: {len(refs)}",
        f"- **Total Faults Found**: **{len(faults)}**",
        "",
    ]
    if fam_counts:
        md.append("## Fault Summary by Family & Kind")
        md.append("")
        md.append("| Family | Kind | Count |")
        md.append("|---|---|---:|")
        for kind, cnt in sorted(kind_counts.items()):
            md.append(f"| `{FAULT_FAMILY_MAP[kind]}` | `{kind}` | {cnt} |")
        md.append("")

    md.append("## Detailed Findings")
    md.append("")
    if not faults:
        md.append("No faults detected. All cross-references, structure, parentheses, definitions, and constitutional safeguards passed cleanly.")
    else:
        for i, f in enumerate(faults, start=1):
            site_str = f"Section/Clause {f.site_clause}" + (f"({f.site_path})" if f.site_path else "")
            md.append(f"### {i}. `{f.kind}` ({f.family}) — {site_str}")
            md.append(f"- **Fault ID**: `{f.id}`")
            md.append(f"- **Evidence Type**: `{f.evidence_type}` (`proves={str(f.proves).lower()}`)")
            md.append(f"- **Verbatim Quote**: `\"{f.words[:240]}\"`")
            md.append(f"- **Analysis**: {f.note}")
            if f.suggestion:
                md.append(f"- **Recommended Fix**: {f.suggestion}")
            md.append("")

    md.append("## Sample Verified Live Cross-References")
    md.append("")
    md.append("| Source | Target | Verbatim Citation |")
    md.append("|---|---|---|")
    for r in refs[:40]:
        src = f"s.{r.src_clause}" + (f"({r.src_path})" if r.src_path else "")
        md.append(f"| `{src}` | {r.dst_label} | `{r.matched_text}` |")
    if len(refs) > 40:
        md.append(f"\n*...and {len(refs) - 40} additional verified cross-references.*")
    md.append("")
    return "\n".join(md)


# ---------------------------------------------------------------------------
# CLI Entrypoint
# ---------------------------------------------------------------------------

def infer_module_name(lean_out: Path) -> str:
    try:
        rel = lean_out.resolve().relative_to(REPO_ROOT.resolve())
        parts = list(rel.with_suffix("").parts)
        return ".".join(parts)
    except ValueError:
        return "BillLint." + re.sub(r"[^A-Za-z0-9_]", "", lean_out.stem)


def run_lake_check(lean_out: Path) -> Tuple[bool, str]:
    env = os.environ.copy()
    elan_bin = "/home/antigravity/.elan/bin"
    if elan_bin not in env.get("PATH", ""):
        env["PATH"] = f"{elan_bin}:{env.get('PATH', '')}"
    proc = subprocess.run(
        ["lake", "env", "lean", str(lean_out.resolve())],
        cwd=str(REPO_ROOT),
        env=env,
        capture_output=True,
        text=True,
    )
    output = (proc.stdout + "\n" + proc.stderr).strip()
    return proc.returncode == 0, output


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Lint an Indian Parliamentary Bill against Indian Law in force and emit Lean 4 kernel proofs."
    )
    parser.add_argument("bill_file", nargs="?", help="Path to draft/revised Bill (.json or .txt)")
    parser.add_argument("--act-id", help="Lint an enacted Central Act directly from Parquet by act_id (e.g. IND_central_22037)")
    parser.add_argument("--corpus-dir", default=str(REPO_ROOT / "build" / "corpus"), help="Path to build/corpus directory")
    parser.add_argument("--parquet", default=str(DEFAULT_PARQUET), help="Fallback path to in_central_legislation.parquet")
    parser.add_argument("--lean-out", help="Output path for generated Lean 4 proof module (e.g. BillLint/DraftBill2026.lean)")
    parser.add_argument("--json-out", help="Optional path to save machine-readable JSON lint report")
    parser.add_argument("--md-out", help="Optional path to save Markdown lint report")
    parser.add_argument("--check-lean", action="store_true", help="Run `lake env lean` on the emitted Lean module")
    parser.add_argument("--print-json", action="store_true", help="Also print the structured JSON report to stdout")
    args = parser.parse_args(argv)

    if not args.bill_file and not args.act_id:
        parser.error("Specify either <bill.json|bill.txt> or --act-id <ACT_ID>.")

    corpus = IndianLawCorpus(
        corpus_dir=Path(args.corpus_dir),
        parquet_path=Path(args.parquet),
    )

    if args.act_id:
        bill = load_act_as_bill(args.act_id, Path(args.parquet))
    else:
        bpath = Path(args.bill_file)
        if not bpath.exists():
            print(f"ERROR: Bill file not found: {bpath}", file=sys.stderr)
            return 2
        if bpath.suffix.lower() == ".json":
            try:
                bill = parse_bill_json(bpath)
            except (json.JSONDecodeError, UnicodeDecodeError, KeyError, TypeError, ValueError) as exc:
                print(f"ERROR: Failed to parse JSON bill {bpath}: {exc}", file=sys.stderr)
                return 1
        else:
            try:
                bill = parse_bill_text(bpath)
            except UnicodeDecodeError as exc:
                print(f"ERROR: Failed to read bill file {bpath}: {exc}", file=sys.stderr)
                return 1

    linter = BillLinter(bill, corpus)
    faults, refs = linter.run_all_checks()

    lean_out_path: Optional[Path] = None
    lean_ok: Optional[bool] = None
    lean_msg = ""

    if args.lean_out:
        lean_out_path = Path(args.lean_out)
        if not lean_out_path.is_absolute():
            lean_out_path = REPO_ROOT / lean_out_path
        lean_out_path.parent.mkdir(parents=True, exist_ok=True)
        mod_name = infer_module_name(lean_out_path)
        lean_src = emit_lean_module(bill, faults, refs, mod_name)
        lean_out_path.write_text(lean_src, encoding="utf-8")

        if args.check_lean:
            lean_ok, lean_msg = run_lake_check(lean_out_path)
            if not lean_ok:
                print(f"LEAN VERIFICATION FAILED for {lean_out_path}:\n{lean_msg}", file=sys.stderr)
                return 1

    report_payload = {
        "bill_id": bill.bill_id,
        "bill_number": bill.bill_number,
        "title": bill.title,
        "stage": bill.stage,
        "corpus": corpus.source_summary,
        "clauses_count": len(bill.clauses),
        "subdivisions_count": sum(len(c.subdivisions) for c in bill.clauses),
        "verified_refs_count": len(refs),
        "faults_count": len(faults),
        "proved_faults_count": sum(1 for f in faults if f.proves),
        "families": dict(Counter(f.family for f in faults)),
        "lean_module": str(lean_out_path) if lean_out_path else None,
        "lean_verified": lean_ok,
        "faults": [f.to_dict() for f in faults],
        "verified_refs": [
            {
                "src": f"c{r.src_clause}" + (f"/{r.src_path}" if r.src_path else ""),
                "dst_kind": r.dst_kind,
                "dst_act_id": r.dst_act_id,
                "dst_sec": r.dst_sec,
                "dst_path": r.dst_path,
                "dst_label": r.dst_label,
                "matched_text": r.matched_text,
            }
            for r in refs
        ],
    }

    if args.json_out:
        jpath = Path(args.json_out)
        jpath.parent.mkdir(parents=True, exist_ok=True)
        jpath.write_text(json.dumps(report_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    if args.md_out:
        mpath = Path(args.md_out)
        mpath.parent.mkdir(parents=True, exist_ok=True)
        mpath.write_text(render_markdown_report(bill, faults, refs, corpus), encoding="utf-8")

    print(render_human_report(bill, faults, refs, corpus, lean_out_path, lean_ok))
    if args.print_json:
        print(json.dumps(report_payload, indent=2, ensure_ascii=False))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
