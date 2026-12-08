#!/usr/bin/env python3
"""Parse all 49 Indian law Vaquill Parquet files into canonical structured JSONL.

Processes:
  - in_central_legislation.parquet (1,568 Central Acts, both in-force and repealed/spent)
  - All 36 State & Union Territory in_<st_slug>_legislation.parquet files (28 States + 8 UTs)
  - All 12 Central Regulator in_<reg_slug>_regulations.parquet files

Outputs under <out_dir> (default: /home/antigravity/lean-indian-law/build/corpus):
  - acts.jsonl                   : metadata for all 22,264 enactments/instruments
  - central_secs.jsonl           : canonical sections for Central Acts
  - states/<st_slug>_secs.jsonl  : canonical sections per State/UT (36 files)
  - regulators/<reg_slug>_secs.jsonl : canonical sections per Regulator (12 files)
  - act_sec_inventory.json       : per-Act section inventory (parsed + embedded headers)
  - central_act_lookup.json      : normalized Central Act + External Repealed Act lookup table
  - stats.json                   : exact totals per corpus and jurisdiction

Usage:
  python3 tools/parse_corpus.py [--data-dir /home/antigravity/data_cache/vaquill]
                                [--out-dir /home/antigravity/lean-indian-law/build/corpus]
"""

from __future__ import annotations

import argparse
import glob
import hashlib
import json
import os
import re
import sys
import time
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

import pyarrow.parquet as pq

# ---------------------------------------------------------------------------
# Constants & Canonical External Repealed Central Acts (not present in Parquet)
# ---------------------------------------------------------------------------

# Authoritative Indian Central Acts repealed by Parliament that are absent from
# the India Code / Vaquill repealed slice (e.g., CrPC 1973, Income-tax Act 1922,
# FERA 1973, MRTP Act 1969, Land Acquisition Act 1894, Consumer Protection Act 1986).
EXTERNAL_REPEALED_ACTS: dict[str, dict] = {
    "code of criminal procedure 1973": {
        "act_id": "EXT_REP_CRPC_1973",
        "title": "The Code of Criminal Procedure, 1973",
        "year": 1973,
        "repealed_by": "The Bharatiya Nagarik Suraksha Sanhita, 2023 (Act 46 of 2023, w.e.f. 1-7-2024)",
        "successor_act_id": "IND_central_20099",
    },
    "code of criminal procedure 1898": {
        "act_id": "EXT_REP_CRPC_1898",
        "title": "The Code of Criminal Procedure, 1898",
        "year": 1898,
        "repealed_by": "The Code of Criminal Procedure, 1973 (Act 2 of 1974)",
        "successor_act_id": "IND_central_20099",
    },
    "indian income tax act 1922": {
        "act_id": "EXT_REP_ITA_1922",
        "title": "The Indian Income-tax Act, 1922",
        "year": 1922,
        "repealed_by": "The Income-tax Act, 1961 (Act 43 of 1961, s. 297)",
        "successor_act_id": "IND_central_2435",
    },
    "income tax act 1922": {
        "act_id": "EXT_REP_ITA_1922",
        "title": "The Indian Income-tax Act, 1922",
        "year": 1922,
        "repealed_by": "The Income-tax Act, 1961 (Act 43 of 1961, s. 297)",
        "successor_act_id": "IND_central_2435",
    },
    "foreign exchange regulation act 1973": {
        "act_id": "EXT_REP_FERA_1973",
        "title": "The Foreign Exchange Regulation Act, 1973",
        "year": 1973,
        "repealed_by": "The Foreign Exchange Management Act, 1999 (Act 42 of 1999, s. 49)",
        "successor_act_id": "IND_central_1988",
    },
    "foreign exchange regulation act 1947": {
        "act_id": "EXT_REP_FERA_1947",
        "title": "The Foreign Exchange Regulation Act, 1947",
        "year": 1947,
        "repealed_by": "The Foreign Exchange Regulation Act, 1973 / FEMA, 1999",
        "successor_act_id": "IND_central_1988",
    },
    "monopolies and restrictive trade practices act 1969": {
        "act_id": "EXT_REP_MRTP_1969",
        "title": "The Monopolies and Restrictive Trade Practices Act, 1969",
        "year": 1969,
        "repealed_by": "The Competition Act, 2002 (Act 12 of 2003, s. 66)",
        "successor_act_id": "IND_central_2010",
    },
    "land acquisition act 1894": {
        "act_id": "EXT_REP_LAA_1894",
        "title": "The Land Acquisition Act, 1894",
        "year": 1894,
        "repealed_by": "The Right to Fair Compensation and Transparency in Land Acquisition, Rehabilitation and Resettlement Act, 2013 (Act 30 of 2013, s. 114)",
        "successor_act_id": "IND_central_2121",
    },
    "specific relief act 1877": {
        "act_id": "EXT_REP_SRA_1877",
        "title": "The Specific Relief Act, 1877",
        "year": 1877,
        "repealed_by": "The Specific Relief Act, 1963 (Act 47 of 1963, s. 44)",
        "successor_act_id": "IND_central_1583",
    },
    "consumer protection act 1986": {
        "act_id": "EXT_REP_CPA_1986",
        "title": "The Consumer Protection Act, 1986",
        "year": 1986,
        "repealed_by": "The Consumer Protection Act, 2019 (Act 35 of 2019, s. 107)",
        "successor_act_id": "IND_central_15256",
    },
    "prevention of corruption act 1947": {
        "act_id": "EXT_REP_PCA_1947",
        "title": "The Prevention of Corruption Act, 1947",
        "year": 1947,
        "repealed_by": "The Prevention of Corruption Act, 1988 (Act 49 of 1988, s. 30)",
        "successor_act_id": "IND_central_1873",
    },
    "indian electricity act 1910": {
        "act_id": "EXT_REP_IEA_1910",
        "title": "The Indian Electricity Act, 1910",
        "year": 1910,
        "repealed_by": "The Electricity Act, 2003 (Act 36 of 2003, s. 185)",
        "successor_act_id": "IND_central_2025",
    },
    "electricity supply act 1948": {
        "act_id": "EXT_REP_ESA_1948",
        "title": "The Electricity (Supply) Act, 1948",
        "year": 1948,
        "repealed_by": "The Electricity Act, 2003 (Act 36 of 2003, s. 185)",
        "successor_act_id": "IND_central_2025",
    },
    "indian telegraph act 1885": {
        "act_id": "EXT_REP_ITA_1885",
        "title": "The Indian Telegraph Act, 1885",
        "year": 1885,
        "repealed_by": "The Telecommunications Act, 2023 (Act 44 of 2023, s. 62)",
        "successor_act_id": "",
    },
    "indian post office act 1898": {
        "act_id": "EXT_REP_IPOA_1898",
        "title": "The Indian Post Office Act, 1898",
        "year": 1898,
        "repealed_by": "The Post Office Act, 2023 (Act 43 of 2023, s. 16)",
        "successor_act_id": "",
    },
    "juvenile justice care and protection of children act 2000": {
        "act_id": "EXT_REP_JJA_2000",
        "title": "The Juvenile Justice (Care and Protection of Children) Act, 2000",
        "year": 2000,
        "repealed_by": "The Juvenile Justice (Care and Protection of Children) Act, 2015 (Act 2 of 2016, s. 111)",
        "successor_act_id": "",
    },
    "capital issues control act 1947": {
        "act_id": "EXT_REP_CICA_1947",
        "title": "The Capital Issues (Control) Act, 1947",
        "year": 1947,
        "repealed_by": "The Capital Issues (Control) Repeal Act, 1992 (Act 26 of 1992)",
        "successor_act_id": "",
    },
    "sick industrial companies special provisions act 1985": {
        "act_id": "EXT_REP_SICA_1985",
        "title": "The Sick Industrial Companies (Special Provisions) Act, 1985",
        "year": 1985,
        "repealed_by": "The Sick Industrial Companies (Special Provisions) Repeal Act, 2003 (w.e.f. 1-12-2016)",
        "successor_act_id": "IND_central_1414",
    },
    "prevention of terrorism act 2002": {
        "act_id": "EXT_REP_POTA_2002",
        "title": "The Prevention of Terrorism Act, 2002",
        "year": 2002,
        "repealed_by": "The Prevention of Terrorism (Repeal) Act, 2004 (Act 26 of 2004)",
        "successor_act_id": "",
    },
}

# Manual aliases for Central Acts in Parquet whose Vaquill title has quirks or common short forms
CENTRAL_ACT_ALIASES: dict[str, str] = {
    "indian penal code": "IND_REP_659_1860",
    "indian penal code 1860": "IND_REP_659_1860",
    "indian evidence act": "IND_REP_971_1872",
    "indian evidence act 1872": "IND_REP_971_1872",
    "companies act 1956": "IND_REP_2832_1956",
    "companies act 2013": "IND_central_2114",
    "arbitration act 1940": "IND_REP_2248_1940",
    "arbitration and conciliation act 1996": "IND_central_1978",
    "mental health act 1987": "IND_REP_3908_1987",
    "indian limitation act 1908": "IND_REP_1526_1908",
    "limitation act 1908": "IND_REP_1526_1908",
    "limitation act 1963": "IND_central_1565",
    "motor vehicles act 1939": "IND_REP_2203_1939",
    "motor vehicles act 1988": "IND_central_1798",
    "payment of bonus act 1965": "IND_REP_3205_1965",
    "payment of wages act 1936": "IND_REP_2130_1936",
    "minimum wages act 1948": "IND_REP_2463_1948",
    "factories act 1948": "IND_REP_2501_1948",
    "maternity benefit act 1961": "IND_REP_3081_1961",
    "juvenile justice act 1986": "IND_REP_3890_1986",
    "wakf act 1954": "IND_REP_2775_1954",
    "wakfs act 1954": "IND_REP_2775_1954",
    "indian companies act 1913": "IND_REP_1585_1913",
    "gold control act 1968": "IND_REP_3277_1968",
    "gold control act 1965": "IND_REP_3203_1965",
    "central excise tariff act 1985": "IND_REP_3861_1986",
    "central excise tariff act 1986": "IND_REP_3861_1986",
    "code of civil procedure": "IND_central_2191",
    "code of civil procedure 1908": "IND_central_2191",
    "indian contract act 1872": "IND_central_2187",
    "transfer of property act 1882": "IND_central_2338",
    "income tax act 1961": "IND_central_2435",
    "information technology act 2000": "IND_central_1999",
    "foreign exchange management act 1999": "IND_central_1988",
    "bharatiya nyaya sanhita 2023": "IND_central_20062",
    "bharatiya nagarik suraksha sanhita 2023": "IND_central_20099",
    "bharatiya sakshya adhiniyam 2023": "IND_central_20063",
    "digital personal data protection act 2023": "IND_central_22037",
}

# ---------------------------------------------------------------------------
# Compiled Regular Expressions
# ---------------------------------------------------------------------------

RE_HDR_LINE2 = re.compile(
    r"^(?:Chapter|Part|Section|Article|Schedule|Rule|Regulation|Sub-section|Clause)\b",
    re.I,
)
RE_PICTURE_OMITTED = re.compile(r"\*\*==> picture \[[^\]]*\] intentionally omitted <==\*\*")
RE_FOOTNOTE_SECTION = re.compile(r"\n+\[Footnotes\]\s*\n.*", re.S)

RE_EDITORIAL_FN_LINE = re.compile(
    r"^\s*(?:>\s*)?(?:\*?\s*\d{1,3}[\.\)]\s*)"
    r"(?:Subs\.|Sub\.|Ins\.|Omitted|Rep\.|Repealed|Added|See\s+now|See\s+s\.|"
    r"Substituted\s+by|Inserted\s+by|Amended\s+by|Renumbered\s+by|Not\s+yet|"
    r"Earlier\s+it\s+was|For\s+[\"“]|Certain\s+words|Act\s+\d+\s+of\s+\d+\s+was\s+rep|"
    r"The\s+(?:word|words|bracket|brackets|figure|figures|letter|letters|clause|sub-section|"
    r"proviso|first\s+proviso|second\s+proviso|third\s+proviso|Explanation|section|entries|"
    r"entry|Act|Schedule)\s+.*?(?:by\s+(?:Act|s\.|the|notification|G\.S\.R|S\.O)|omitted|substituted|repealed|inserted|renumbered|w\.e\.f\.))",
    re.I,
)
RE_SOR_CHUNK = re.compile(
    r"(?:STATEMENT\s+OF\s+OBJECTS\s+AND\s+REASONS|"
    r"\bThe\s+said\s+Bill\b|\bBill,\s*20\d{2}\s+(?:confers|seeks|provides|proposes)|"
    r"\bNow,\s+it\s+is\s+proposed\s+to\s+enact\s+a\s+new\s+law|"
    r"\bNOTES\s+ON\s+CLAUSES\b|\bFINANCIAL\s+MEMORANDUM\b|"
    r"\bMEMORANDUM\s+REGARDING\s+DELEGATED\s+LEGISLATION\b)",
    re.I,
)
RE_TOC_LINE = re.compile(r"^\s*\d+[A-Z]?\.\s+[A-Z][^\n]{3,110}\.\s*$")
RE_TABLE_SEP = re.compile(r"^\|[\s\-:|]+\|$", re.M)
RE_MD_ITALIC_DESIG = re.compile(r"\(\s*_([0-9A-Za-z]{1,4})_\s*\)")
RE_MD_BOLD_DESIG = re.compile(r"\(\s*\*\*([0-9A-Za-z]{1,4})\*\*\s*\)")
RE_EMBEDDED_SEC_HDR = re.compile(
    r"(?:^|\n)\s*(?:>\s*)?(?:\*\*)?(?:\d{1,2}\s*[-–\[]\s*)?(?:\*\*)?"
    r"(\d{1,4}[A-Z]{0,3}(?:-[A-Z]{1,3})?)\.\s+(?:\*\*)?[A-Z\[]",
)

# Section / subdivision inactive status stubs
RE_INACTIVE_STUB = re.compile(
    r"^\s*(?:\[\s*)?(?:(?:\d+[A-Za-z]*\.|\([0-9A-Za-z]+\))\s*)?"
    r"(?:\[?\s*(?:Omitted|Repealed|Deleted|Substituted|Removed|Reserved)\b.*|"
    r"\*\s*\*\s*\*.*)$",
    re.I | re.S,
)
RE_OPERATIVE_VERB = re.compile(
    r"\b(?:shall|may|means|includes|punishable|liable|entitled|provided\s+that|notwithstanding)\b",
    re.I,
)

# Subdivision structural starts:
# Matches designations at start of line (with optional list bullet or amendment bracket)
# OR immediately after section heading em-dash/hyphen ("10. Heading.— (1)")
RE_SUB_LINE = re.compile(
    r"^(?:\s*(?:[-•]\s*)?(?:>\s*)?(?:\d{0,2}\[)?\s*)\(([0-9A-Za-z]{1,4})\)(?:\s|\]|$|-|—)"
)
RE_SUB_AFTER_HEADING = re.compile(
    r"^(?:\s*(?:>\s*)?(?:\d{0,2}\[)?\s*\d{1,4}[A-Z]{0,3}(?:-[A-Z]{1,3})?\.\s+[^\n]{2,160}?(?:\.—|\.-|\.–|—|:))\s*(?:\d{0,2}\[)?\(([0-9A-Za-z]{1,4})\)(?:\s|\]|$)"
)
RE_ROMAN = re.compile(
    r"^(?:i|ii|iii|iv|v|vi|vii|viii|ix|x|xi|xii|xiii|xiv|xv|xvi|xvii|xviii|xix|xx)$"
)
ROMAN_VAL = {
    "i": 1, "ii": 2, "iii": 3, "iv": 4, "v": 5, "vi": 6, "vii": 7, "viii": 8,
    "ix": 9, "x": 10, "xi": 11, "xii": 12, "xiii": 13, "xiv": 14, "xv": 15,
    "xvi": 16, "xvii": 17, "xviii": 18, "xix": 19, "xx": 20,
}

# Saving / Repeal / Historical context detection
RE_SAVING_HEADING = re.compile(
    r"\b(?:repeal\s+and\s+sav|repeals?\b|savings?\b|transitional|consequential\s+amendment|"
    r"amendment\s+of\s+(?:certain|the|Act)|amendments?\s+to\s+)",
    re.I,
)
RE_HISTORICAL_CTX = re.compile(
    r"(?:repealed\s+by|omitted\s+by|substituted\s+by|inserted\s+by|amended\s+by|"
    r"before\s+the\s+commencement|prior\s+to\s+the\s+commencement|formerly\s+known\s+as|"
    r"as\s+it\s+stood\s+before|corresponding\s+(?:section|provision)|for\s+the\s+words|"
    r"shall\s+be\s+(?:omitted|repealed|substituted|inserted)|is\s+hereby\s+repealed|"
    r"stands?\s+repealed|stand\s+repealed|re-enacted|w\.e\.f\.|subs\.\s+by|ins\.\s+by|"
    r"rep\.\s+by|repeal\s+and\s+savings|anything\s+done\s+or\s+any\s+action\s+taken\s+under|"
    r"notwithstanding\s+such\s+repeal|in\s+so\s+far\s+as\s+it\s+relates\s+to\s+repeal|"
    r"under\s+the\s+repealed|earlier\s+Act|erstwhile|superseded\s+by|hereby\s+superseded|"
    r"in\s+supersession\s+of|rescinded\s+except)",
    re.I,
)

# Cross-reference extraction patterns
RE_CONST_REF = re.compile(
    r"\b(?:article|articles)\s+(\d{1,3}[A-Z]?)(?:\s*\(([0-9A-Za-z]+)\))?"
    r"(?:\s+of\s+the\s+Constitution(?:\s+of\s+India)?)",
    re.I,
)
RE_CONST_SCH_REF = re.compile(
    r"\b(First|Second|Third|Fourth|Fifth|Sixth|Seventh|Eighth|Ninth|Tenth|Eleventh|Twelfth)"
    r"\s+Schedule\s+to\s+the\s+Constitution",
    re.I,
)
ORDINAL_TO_NUM = {
    "first": "1", "second": "2", "third": "3", "fourth": "4", "fifth": "5", "sixth": "6",
    "seventh": "7", "eighth": "8", "ninth": "9", "tenth": "10", "eleventh": "11", "twelfth": "12",
}

# Fast keyword-anchored cross-Act citation patterns (avoids backtracking across prose!)
RE_ACT_KEYWORD = re.compile(r"\b(?:Act|Code|Sanhita|Adhiniyam|Ordinance|Regulations)\b")
RE_CROSS_PREFIX = re.compile(
    r"(?:(?:sub-?section|clause)\s*\(([0-9A-Za-z]{1,4})\)\s+of\s+)?"
    r"\bsection\s+(\d{1,4}[A-Z]{0,3}(?:-[A-Z]{1,3})?)\s+of\s+the\s+"
    r"([A-Z][A-Za-z0-9,\-\(\)\s&']{2,110})$"
)
RE_MENTION_PREFIX = re.compile(
    r"\b(?:under|of|in|by|to|within\s+the\s+meaning\s+of)\s+the\s+"
    r"([A-Z][A-Za-z0-9\-\(\)\s&']{2,100})$"
)
RE_YEAR_SUFFIX = re.compile(r"^(?:\s*,?\s*(\d{4}))?(?:\s*\((?:Act\s+)?\d+\s+of\s+(\d{4})\))?")

# Intra-Act section reference: literal-prefixed for fast C-level scanning, plus backward prefix check
RE_INTRA_SEC = re.compile(
    r"\bsection\s+(\d{1,4}[A-Z]{0,3}(?:-[A-Z]{1,3})?)\b(?!\s+of\s+(?:the\s+)?[A-Z])",
    re.I,
)
RE_INTRA_SEC_PRE = re.compile(
    r"(?:(clause|sub-?clause)\s*\(([0-9A-Za-z]{1,4})\)\s+of\s+)?"
    r"(sub-?section|clause)\s*\(([0-9A-Za-z]{1,4})\)\s+of\s+$",
    re.I,
)

# Intra-section subdivision reference: "sub-section (2)", "clause (a)", "sub-clause (ii)"
RE_INTRA_SUB = re.compile(
    r"\b(sub-?section|clause|sub-?clause|item)\s*\(([0-9A-Za-z]{1,4})\)"
    r"(?!\s+of\s+(?:section|sub-?section|clause|the\s+[A-Z]))",
    re.I,
)

# Precompiled hot-path helpers (avoid repeated re._compile overhead)
RE_WS = re.compile(r"\s+")
RE_MD_HDR_HASH = re.compile(r"(?m)^\s*#{1,6}\s+")
RE_MD_BQ = re.compile(r"(?m)^\s*>\s*")
RE_MD_ITALIC = re.compile(r"(?<!\w)_([^_\n]{1,80})_(?!\w)")
RE_MULTI_NL = re.compile(r"\n{3,}")
RE_DTAG = re.compile(r"_(d\d+)$")
RE_SEC_HEADING_PARSE = re.compile(r"^(?:\d{1,4}[A-Z]{0,3}(?:-[A-Z]{1,3})?\.\s+)([^\n.—\-]{2,140})")
RE_PROVISO_CHECK = re.compile(r"\bProvided\s+(?:further\s+|also\s+)?that\b")
RE_NON_OBSTANTE_CHECK = re.compile(r"\bNotwithstanding\s+anything\s+contained\b", re.I)
RE_FN_BQ_HINT = re.compile(r"\b(?:Subs\.|Ins\.|Omitted|Rep\.|w\.e\.f\.|ibid\.|Act\s+\d+\s+of\s+\d+|for\s+\")", re.I)
RE_DESIG_NUM = re.compile(r"\d{1,3}[A-Z]{0,2}")
RE_DESIG_UPPER = re.compile(r"[A-Z]{1,2}")
RE_DESIG_LOWER = re.compile(r"[a-z]{1,2}")
RE_TITLE_REP_TAIL = re.compile(r"\s*,?\s*\(\s*Rep\.?.*$", re.I)
RE_TITLE_ACT_NO = re.compile(r"\s*,?\s*\b\d+\s+of\s+\d{4}\s*$", re.I)
RE_TITLE_YEAR = re.compile(r"\b(1[89]\d{2}|20[0-3]\d)\b\s*\.?$")
RE_TITLE_THE = re.compile(r"^the\s+", re.I)
RE_NON_ALNUM = re.compile(r"[^a-zA-Z0-9\s]")


# ---------------------------------------------------------------------------
# Normalization & Helper Utilities
# ---------------------------------------------------------------------------

def normalize_title(title: str) -> tuple[str, int | None]:
    """Normalize an Indian Act title to (clean_key_without_year, extracted_year)."""
    if not title:
        return "", None
    s = title.strip()
    if "(" in s:
        s = RE_TITLE_REP_TAIL.sub("", s)
    s = RE_TITLE_ACT_NO.sub("", s)
    yr = None
    m_yr = RE_TITLE_YEAR.search(s)
    if m_yr:
        yr = int(m_yr.group(1))
        s = s[:m_yr.start()]
    s = RE_TITLE_THE.sub("", s)
    if "&" in s:
        s = s.replace("&", " and ")
    s = RE_NON_ALNUM.sub(" ", s.lower())
    s = RE_WS.sub(" ", s).strip()
    return s, yr


def map_status(act_status: str | None, in_force: bool | None) -> str:
    st = (act_status or "").strip().lower()
    if st == "in_force":
        return "in-force"
    if st in ("repealed", "spent", "superseded", "omitted", "substituted", "reserved"):
        return st
    if in_force is False:
        return "repealed"
    return "in-force"


def sanitize_sec_num(raw_sn: str | None, sec_types: list[str]) -> str:
    """Normalize section_number to a clean Lean-safe ASCII string."""
    s = (raw_sn or "").strip()
    if not s:
        if sec_types and all(st == "preamble" for st in sec_types):
            return "preamble"
        return "0"
    if s.isascii() and "/" not in s and "\\" not in s and " " not in s and "\t" not in s:
        return s.strip("-") or "0"
    out = []
    had_non_ascii_digit = False
    for ch in s:
        if ch.isascii():
            if ch in "/\\ \t\n\r":
                out.append("-")
            else:
                out.append(ch)
        else:
            d = unicodedata.digit(ch, None)
            if d is not None:
                out.append(str(d))
                had_non_ascii_digit = True
            elif ch in "–—−":
                out.append("-")
    res = "".join(out).strip("-")
    if not res:
        return "0"
    if had_non_ascii_digit:
        res = res + "_ind"
    return res


def strip_vaquill_header(raw: str) -> str:
    """Strip the 1- or 2-line synthetic Vaquill header without eating body text."""
    if not raw:
        return ""
    text = raw.replace("\r\n", "\n").replace("\r", "\n") if "\r" in raw else raw
    if text.startswith("Act: "):
        lines = text.split("\n")
        start = 1
        if len(lines) > 1 and (not lines[1].strip() or RE_HDR_LINE2.match(lines[1].strip())):
            start = 2
        while start < len(lines) and not lines[start].strip():
            start += 1
        text = "\n".join(lines[start:])
    if "==> picture" in text:
        text = RE_PICTURE_OMITTED.sub("", text)
    if "[Footnotes]" in text:
        text = RE_FOOTNOTE_SECTION.sub("", text)
    return text.strip()


def is_editorial_footnote_chunk(body: str) -> bool:
    """True when every non-empty line in a chunk is an editorial amendment footnote."""
    lines = [ln.strip() for ln in body.splitlines() if ln.strip()]
    if not lines:
        return True
    fn_hits = 0
    for ln in lines:
        if RE_EDITORIAL_FN_LINE.match(ln):
            fn_hits += 1
        elif ln.startswith(">") and RE_FN_BQ_HINT.search(ln):
            fn_hits += 1
    return fn_hits == len(lines) or (len(lines) >= 2 and fn_hits / len(lines) >= 0.8)


def strip_inline_editorial_footnotes(body: str) -> str:
    """Remove standalone editorial footnote lines while preserving statutory text."""
    kept = []
    for ln in body.splitlines():
        s = ln.strip()
        if s and RE_EDITORIAL_FN_LINE.match(s):
            continue
        kept.append(ln)
    return "\n".join(kept).strip()


def clean_markdown_text(body: str) -> str:
    """Clean Vaquill PDF-to-Markdown artifacts while keeping exact readable statutory prose."""
    s = body
    if "_" in s:
        s = RE_MD_ITALIC_DESIG.sub(r"(\1)", s)
    if "**" in s:
        s = RE_MD_BOLD_DESIG.sub(r"(\1)", s)
        s = s.replace("**", "")
    if "#" in s:
        s = RE_MD_HDR_HASH.sub("", s)
    if ">" in s:
        s = RE_MD_BQ.sub("", s)
    if "_" in s:
        s = RE_MD_ITALIC.sub(r"\1", s)
    if "\n\n\n" in s:
        s = RE_MULTI_NL.sub("\n\n", s)
    return s.strip()


def chunk_sort_key(chunk_id: str, act_id: str) -> tuple[str, int, int, str]:
    """Return (d_tag, phase, num_idx, alpha_idx) for deterministic chunk ordering."""
    rest = chunk_id[len(act_id) + 1 :] if chunk_id.startswith(act_id + "_") else chunk_id
    d_tag = "base"
    if "_d" in rest:
        m_d = RE_DTAG.search(rest)
        if m_d:
            d_tag = m_d.group(1)
            rest = rest[: m_d.start()]
    parts = rest.split("_")
    if len(parts) <= 1:
        return (d_tag, 0, 0, "")
    tail = parts[-1]
    if tail.startswith("p") and tail[1:].isdigit():
        return (d_tag, 1, int(tail[1:]), "")
    if tail.isdigit():
        return (d_tag, 2, int(tail), "")
    if tail.isalpha():
        return (d_tag, 3, 0, tail)
    return (d_tag, 4, 0, tail)


def reassemble_section(
    act_id: str, sec_num: str, rows: list[dict]
) -> tuple[str, str, str, str, list[str], bool, bool, bool, bool, bool]:
    """Reassemble all chunks of (act_id, sec_num) into one clean canonical section."""
    seen_hashes: set[str] = set()
    by_d: dict[str, list[tuple[tuple, dict, str]]] = defaultdict(list)
    all_cleaned: list[tuple[tuple, dict, str]] = []

    for r in rows:
        body = strip_vaquill_header(r.get("text") or "")
        if not body:
            continue
        norm_key = RE_WS.sub(" ", body)
        h = hashlib.md5(norm_key.encode("utf-8")).hexdigest()
        if h in seen_hashes:
            continue
        seen_hashes.add(h)
        sk = chunk_sort_key(r.get("chunk_id") or "", act_id)
        all_cleaned.append((sk, r, body))

    if not all_cleaned:
        r0 = rows[0] if rows else {}
        return (
            "",
            r0.get("chapter") or "",
            "",
            r0.get("section_type") or "section",
            [],
            False,
            False,
            False,
            True,
            False,
        )

    # Filter out pure editorial footnote chunks unless ALL chunks are footnotes
    non_fn = [item for item in all_cleaned if not is_editorial_footnote_chunk(item[2])]
    is_footnote_only = False
    if non_fn:
        working = non_fn
    else:
        working = all_cleaned
        is_footnote_only = True

    # Filter out Statement of Objects & Reasons chunks if non-SOR chunks exist
    non_sor = [
        item for item in working
        if not (
            ("Bill" in item[2][:350] or "OBJECTS" in item[2][:350] or "CLAUSES" in item[2][:350] or "MEMORANDUM" in item[2][:350] or "proposed" in item[2][:350])
            and RE_SOR_CHUNK.search(item[2][:350])
        )
    ]
    if non_sor:
        working = non_sor

    for sk, r, body in working:
        by_d[sk[0]].append((sk, r, body))

    for tag in by_d:
        by_d[tag].sort(key=lambda x: x[0])

    had_collision = False
    if len(by_d) == 1:
        chosen_items = next(iter(by_d.values()))
    else:
        sec_pat = re.compile(
            r"(?:^|\n)[ \t]*(?:>[ \t]*)?(?:\*\*)?(?:\d{0,2}\[)?[ \t]*(?:\*\*)?"
            + re.escape(sec_num.replace("_ind", ""))
            + r"\.\s+[A-Z\[]"
        )

        def score_group(tag: str, items: list[tuple[tuple, dict, str]]) -> tuple[int, int]:
            first_body = items[0][2]
            score = 0
            if sec_pat.search(first_body[:450]):
                score += 12
            if tag == "base":
                score += 2
            if "|" in first_body and RE_TABLE_SEP.search(first_body):
                score -= 10
            lines = [ln.strip() for ln in first_body.splitlines() if ln.strip()]
            if lines and sum(1 for ln in lines[:8] if RE_TOC_LINE.match(ln)) >= 4:
                score -= 12
            if "SCHEDULE" in first_body[:150].upper():
                score -= 6
            total_len = sum(len(x[2]) for x in items)
            return (score, total_len)

        ranked = sorted(by_d.items(), key=lambda kv: score_group(kv[0], kv[1]), reverse=True)
        win_tag, chosen_items = ranked[0]
        win_ch = (chosen_items[0][1].get("chapter") or "").strip()

        for other_tag, other_items in ranked[1:]:
            other_ch = (other_items[0][1].get("chapter") or "").strip()
            other_first = other_items[0][2].lstrip()
            if (
                other_ch == win_ch
                and not sec_pat.search(other_first[:200])
                and not ("|" in other_first and RE_TABLE_SEP.search(other_first))
                and (other_first.startswith("(") or other_first.startswith("Provided") or other_first.startswith("Explanation"))
            ):
                chosen_items.extend(other_items)
            else:
                had_collision = True

    bodies = []
    chapters = []
    sec_types = []
    defined_terms: list[str] = []
    has_proviso = False
    has_non_obstante = False

    for _, r, body in chosen_items:
        b = strip_inline_editorial_footnotes(body)
        if b:
            bodies.append(b)
        if r.get("chapter"):
            chapters.append(r["chapter"])
        if r.get("section_type"):
            sec_types.append(r["section_type"])
        for dt in r.get("defined_terms") or []:
            if dt and dt not in defined_terms:
                defined_terms.append(dt)
        if r.get("has_proviso"):
            has_proviso = True
        if r.get("has_non_obstante"):
            has_non_obstante = True

    joined_raw = "\n\n".join(bodies)
    is_table_heavy = ("|" in joined_raw) and (joined_raw.count("|") > 12 or bool(RE_TABLE_SEP.search(joined_raw)))
    text_clean = clean_markdown_text(joined_raw)

    sec_heading = ""
    if text_clean:
        m_h = RE_SEC_HEADING_PARSE.match(text_clean)
        if m_h:
            sec_heading = m_h.group(1).strip(" .—-:")
    if not sec_heading and chosen_items:
        raw_hdr = (chosen_items[0][1].get("text") or "").split("\n")
        if len(raw_hdr) > 1 and "Section " in raw_hdr[1]:
            sec_heading = raw_hdr[1].split(":", 1)[-1].replace("**", "").strip()[:140]

    chapter = chapters[0] if chapters else ""
    sec_type = Counter(sec_types).most_common(1)[0][0] if sec_types else "section"
    if not has_proviso and "Provided" in text_clean and RE_PROVISO_CHECK.search(text_clean):
        has_proviso = True
    if not has_non_obstante and ("Notwithstanding" in text_clean or "notwithstanding" in text_clean) and RE_NON_OBSTANTE_CHECK.search(text_clean):
        has_non_obstante = True

    return (
        text_clean,
        chapter,
        sec_heading,
        sec_type,
        defined_terms,
        has_proviso,
        has_non_obstante,
        had_collision,
        is_footnote_only,
        is_table_heavy,
    )


# ---------------------------------------------------------------------------
# Subdivision Parser (Preserves Genuine Duplicate Designations!)
# ---------------------------------------------------------------------------

def classify_desig(d: str, stack: list[tuple[int, str]]) -> int | None:
    """Classify designation token `d` into hierarchy level 0..3 given current stack."""
    if RE_DESIG_NUM.fullmatch(d):
        return 0
    if RE_DESIG_UPPER.fullmatch(d):
        return 3
    if RE_DESIG_LOWER.fullmatch(d) or RE_ROMAN.fullmatch(d):
        # Disambiguate Roman numerals (i, v, x, iv, ii, ...) vs letter clauses (h -> i, u -> v, w -> x)
        is_rom = bool(RE_ROMAN.fullmatch(d))
        if is_rom and len(d) >= 2:
            # Multi-char Roman (ii, iii, iv, vi, vii, viii, ix, xi, ...) unless preceding clause was 'hh' etc.
            return 2
        if is_rom and len(d) == 1:
            # Single-char 'i', 'v', or 'x'
            top_l1 = next((tok for lvl, tok in reversed(stack) if lvl == 1), None)
            top_l2 = next((tok for lvl, tok in reversed(stack) if lvl == 2), None)
            if d == "i":
                if top_l1 == "h" and top_l2 is None:
                    return 1  # (h) followed by (i) -> letter clause i
                if top_l1 is not None:
                    return 2  # inside a clause -> Roman sub-clause (i)
                return 1
            if d == "v":
                if top_l2 == "iv":
                    return 2
                if top_l1 == "u":
                    return 1
                if top_l2 is not None:
                    return 2
                return 1
            if d == "x":
                if top_l2 == "ix":
                    return 2
                if top_l1 == "w":
                    return 1
                if top_l2 is not None:
                    return 2
                return 1
        return 1
    return None


def parse_subdivisions(
    text_clean: str, sec_status: str
) -> tuple[list[list[str]], list[tuple[str, str]]]:
    """Parse hierarchical subdivisions of a section.

    Returns:
      - subs: [[path, status], ...] in exact text order (preserving genuine duplicates!)
      - chunks_by_path: [(path, text), ...] for subdivision-level wording & rule analysis
    """
    if not text_clean:
        return [], []

    lines = text_clean.splitlines()
    stack: list[tuple[int, str]] = []
    # Each entry: [path, [lines_of_text]]
    entries: list[list] = [["", []]]
    subs: list[list[str]] = []

    for idx, ln in enumerate(lines):
        s = ln.strip()
        if not s:
            continue
        desig = None
        if idx <= 2:
            m_hdr = RE_SUB_AFTER_HEADING.match(ln)
            if m_hdr:
                desig = m_hdr.group(1)
        if desig is None:
            m_ln = RE_SUB_LINE.match(ln)
            if m_ln:
                desig = m_ln.group(1)

        if desig is not None:
            lvl = classify_desig(desig, stack)
            if lvl is not None:
                # Guard against bogus high numbers like (1999) or (2023)
                if lvl == 0 and desig.isdigit() and int(desig) > 250:
                    entries[-1][1].append(s)
                    continue
                # Pop stack to parent level strictly < lvl
                while stack and stack[-1][0] >= lvl:
                    stack.pop()
                stack.append((lvl, desig))
                path = "/".join(tok for _, tok in stack)
                entries.append([path, [s]])
                subs.append([path, sec_status])
                continue

        entries[-1][1].append(s)

    # Determine per-subdivision status (omitted/repealed markers in own text)
    chunks_by_path: list[tuple[str, str]] = []
    sub_idx = 0
    for path, lns in entries:
        txt = " ".join(lns).strip()
        chunks_by_path.append((path, txt))
        if path != "":
            st = sec_status
            if st == "in-force":
                if len(txt) < 300 and RE_INACTIVE_STUB.match(txt) and not RE_OPERATIVE_VERB.search(txt):
                    low = txt.lower()
                    if "repeal" in low:
                        st = "repealed"
                    elif "delet" in low or "omit" in low or "* * *" in low:
                        st = "omitted"
                    elif "reserv" in low:
                        st = "reserved"
                    else:
                        st = "omitted"
            subs[sub_idx][1] = st
            sub_idx += 1

    # Propagate inactive status from parent subdivision to its children
    inactive_prefixes: list[str] = []
    for entry in subs:
        p, st = entry
        for pfx in inactive_prefixes:
            if p.startswith(pfx + "/"):
                entry[1] = "omitted"
                st = "omitted"
                break
        if st != "in-force":
            inactive_prefixes.append(p)

    return subs, chunks_by_path


# ---------------------------------------------------------------------------
# Cross-Reference Extractor
# ---------------------------------------------------------------------------

def is_historical_window(text: str, start: int, end: int) -> bool:
    win = text[max(0, start - 130) : min(len(text), end + 80)]
    return bool(RE_HISTORICAL_CTX.search(win))


def lookup_central_act(
    raw_name: str,
    yr_str: str | None,
    central_by_name_yr: dict[tuple[str, int], dict],
    central_by_name: dict[str, list[dict]],
    sebi_superseded_by_name: dict[str, dict],
) -> dict | None:
    """Resolve a cited Act or Regulation name to our Central / External Repealed / SEBI registry."""
    norm, embedded_yr = normalize_title(raw_name)
    yr = int(yr_str) if yr_str and yr_str.isdigit() else embedded_yr
    if not norm or len(norm) < 4:
        return None

    full_key = f"{norm} {yr}".strip() if yr else norm

    # 1. Explicit Central Act aliases (exact)
    if full_key in CENTRAL_ACT_ALIASES:
        aid = CENTRAL_ACT_ALIASES[full_key]
        for rec in central_by_name.get(norm, []):
            if rec["act_id"] == aid:
                return rec
        # direct lookup via special map stored under __id__
        if aid in central_by_name_yr:
            return central_by_name_yr[aid]  # type: ignore[index]
    if norm in CENTRAL_ACT_ALIASES and yr is None:
        aid = CENTRAL_ACT_ALIASES[norm]
        if aid in central_by_name_yr:
            return central_by_name_yr[aid]  # type: ignore[index]

    # 2. Exact (name, year) match in Central Acts Parquet
    if yr is not None and (norm, yr) in central_by_name_yr:
        return central_by_name_yr[(norm, yr)]

    # 3. External well-known Repealed Central Acts (CrPC 1973, FERA 1973, MRTP 1969, etc.)
    if full_key in EXTERNAL_REPEALED_ACTS:
        ext = EXTERNAL_REPEALED_ACTS[full_key]
        return {
            "act_id": ext["act_id"],
            "title": ext["title"],
            "year": ext["year"],
            "status": "repealed",
            "corpus": "central",
            "external_repealed": True,
            "repealed_by": ext["repealed_by"],
            "successor_act_id": ext.get("successor_act_id", ""),
        }

    # 4. Unique name match without year in Central Acts (only if unambiguous!)
    if yr is None and norm in central_by_name and len(central_by_name[norm]) == 1:
        return central_by_name[norm][0]

    # 5. Superseded SEBI regulation match
    if full_key in sebi_superseded_by_name:
        return sebi_superseded_by_name[full_key]
    if yr is None and norm in sebi_superseded_by_name:
        return sebi_superseded_by_name[norm]

    return None


def extract_references(
    text_clean: str,
    corpus: str,
    jurisdiction: str,
    act_id: str,
    sec_num: str,
    acts_referenced_meta: list[str],
    is_saving_sec: bool,
    central_by_name_yr: dict,
    central_by_name: dict,
    sebi_superseded_by_name: dict,
) -> list[dict]:
    """Extract all structured intra-section, intra-act, cross-act, and constitutional references."""
    if not text_clean:
        return []

    refs: list[dict] = []
    seen: set[tuple] = set()
    text_low = text_clean.lower()

    def add_ref(rec: dict):
        key = (
            rec.get("kind"),
            rec.get("target_act_id"),
            rec.get("target_sec"),
            rec.get("target_path"),
            rec.get("level_word"),
        )
        if key not in seen:
            seen.add(key)
            refs.append(rec)

    # 1. Constitutional references (guarded by fast substring check)
    if "constitution" in text_low:
        for m in RE_CONST_REF.finditer(text_clean):
            art = m.group(1)
            clause = m.group(2) or ""
            hist = is_saving_sec or is_historical_window(text_clean, m.start(), m.end())
            add_ref({
                "kind": "const",
                "target_act_id": "CONST_INDIA",
                "target_sec": art,
                "target_path": clause,
                "target_sid": f"/in/const/art{art}",
                "phrase": m.group(0)[:160],
                "historical": hist,
            })
        if "schedule" in text_low:
            for m in RE_CONST_SCH_REF.finditer(text_clean):
                sch = ORDINAL_TO_NUM.get(m.group(1).lower(), "")
                if sch:
                    add_ref({
                        "kind": "const",
                        "target_act_id": "CONST_INDIA",
                        "target_sec": f"sch{sch}",
                        "target_path": "",
                        "target_sid": f"/in/const/sch{sch}",
                        "phrase": m.group(0)[:160],
                        "historical": is_saving_sec,
                    })

    # Track spans covered by cross-act citations so intra-act regex doesn't double-match them
    cross_spans: list[tuple[int, int]] = []

    # 2 & 3. Fast keyword-anchored Cross-Act section & Act-level references
    if (
        "Act" in text_clean
        or "Code" in text_clean
        or "Sanhita" in text_clean
        or "Adhiniyam" in text_clean
        or "Regulations" in text_clean
        or "Ordinance" in text_clean
    ):
        for kw in RE_ACT_KEYWORD.finditer(text_clean):
            kw_start = kw.start()
            kw_end = kw.end()
            kw_word = kw.group(0)
            pre_start = max(0, kw_start - 135)
            pre = text_clean[pre_start:kw_start]
            suf = text_clean[kw_end : min(len(text_clean), kw_end + 32)]
            ym = RE_YEAR_SUFFIX.match(suf)
            yr_str = (ym.group(1) or ym.group(2)) if ym else None
            full_end = kw_end + (ym.end() if ym else 0)

            mc = RE_CROSS_PREFIX.search(pre)
            if mc:
                sub_p = mc.group(1) or ""
                t_sec = mc.group(2)
                raw_act = mc.group(3) + kw_word
                match_start = pre_start + mc.start()
                cross_spans.append((match_start, full_end))
                hit = lookup_central_act(raw_act, yr_str, central_by_name_yr, central_by_name, sebi_superseded_by_name)
                if hit and hit["act_id"] != act_id:
                    hist = is_saving_sec or is_historical_window(text_clean, match_start, full_end)
                    t_corpus = hit.get("corpus", "central")
                    t_sid = (
                        f"/in/reg/{hit.get('jurisdiction', 'sebi')}/{hit['act_id']}/s{t_sec}"
                        if t_corpus == "regulator"
                        else f"/in/central/{hit['act_id']}/s{t_sec}"
                    )
                    add_ref({
                        "kind": "cross_act",
                        "target_act_id": hit["act_id"],
                        "target_act_title": hit["title"],
                        "target_act_status": hit["status"],
                        "target_sec": t_sec,
                        "target_path": sub_p,
                        "target_sid": t_sid,
                        "external_repealed": bool(hit.get("external_repealed", False)),
                        "repealed_by": hit.get("repealed_by", ""),
                        "phrase": text_clean[match_start:full_end][:200],
                        "historical": hist,
                    })
                continue

            mm = RE_MENTION_PREFIX.search(pre)
            if mm:
                raw_act = mm.group(1) + kw_word
                match_start = pre_start + mm.start()
                hit = lookup_central_act(raw_act, yr_str, central_by_name_yr, central_by_name, sebi_superseded_by_name)
                if hit and hit["act_id"] != act_id:
                    hist = is_saving_sec or is_historical_window(text_clean, match_start, full_end)
                    t_corpus = hit.get("corpus", "central")
                    t_sid = (
                        f"/in/reg/{hit.get('jurisdiction', 'sebi')}/{hit['act_id']}"
                        if t_corpus == "regulator"
                        else f"/in/central/{hit['act_id']}"
                    )
                    add_ref({
                        "kind": "cross_act_general",
                        "target_act_id": hit["act_id"],
                        "target_act_title": hit["title"],
                        "target_act_status": hit["status"],
                        "target_sec": "",
                        "target_path": "",
                        "target_sid": t_sid,
                        "external_repealed": bool(hit.get("external_repealed", False)),
                        "repealed_by": hit.get("repealed_by", ""),
                        "phrase": text_clean[match_start:full_end][:200],
                        "historical": hist,
                    })

    # 4. Verify Parquet `acts_referenced` metadata ONLY if exact Act name occurs in clean text
    for raw_act in acts_referenced_meta or []:
        if not raw_act:
            continue
        clean_raw = RE_WS.sub(" ", raw_act).strip()
        if len(clean_raw) < 8:
            continue
        hit = lookup_central_act(clean_raw, None, central_by_name_yr, central_by_name, sebi_superseded_by_name)
        if not hit or hit["act_id"] == act_id or hit["status"] == "in-force":
            continue
        pos = text_low.find(clean_raw.lower())
        if pos < 0:
            norm_core, yr = normalize_title(clean_raw)
            pat = re.escape(norm_core).replace(r"\ ", r"[\s,\-]+")
            if yr:
                pat += rf"[\s,]*(?:\([^)]*{yr}[^)]*\)|{yr})"
            mm2 = re.search(pat, text_clean, re.I)
            if not mm2:
                continue
            pos, end_pos = mm2.start(), mm2.end()
            phrase = mm2.group(0)[:200]
        else:
            end_pos = pos + len(clean_raw)
            phrase = text_clean[max(0, pos - 20) : min(len(text_clean), end_pos + 20)].strip()[:200]
        hist = is_saving_sec or is_historical_window(text_clean, pos, end_pos)
        add_ref({
            "kind": "cross_act_general",
            "target_act_id": hit["act_id"],
            "target_act_title": hit["title"],
            "target_act_status": hit["status"],
            "target_sec": "",
            "target_path": "",
            "target_sid": f"/in/central/{hit['act_id']}",
            "external_repealed": bool(hit.get("external_repealed", False)),
            "repealed_by": hit.get("repealed_by", ""),
            "phrase": phrase,
            "historical": hist,
        })

    # 5. Intra-Act section references (fast guard: "section" must occur)
    if "section" in text_low:
        for m in RE_INTRA_SEC.finditer(text_clean):
            if cross_spans and any(a <= m.start() < b for a, b in cross_spans):
                continue
            t_sec = m.group(1)
            if t_sec.isdigit() and int(t_sec) >= 1800:
                continue
            pre_start = max(0, m.start() - 55)
            pre = text_clean[pre_start : m.start()]
            mp = RE_INTRA_SEC_PRE.search(pre)
            parts = []
            lw = ""
            phrase_start = m.start()
            if mp:
                phrase_start = pre_start + mp.start()
                if mp.group(4):
                    parts.append(mp.group(4))
                if mp.group(2):
                    parts.append(mp.group(2))
                lw = (mp.group(3) or mp.group(1) or "").lower()
            t_path = "/".join(parts)
            hist = is_saving_sec or is_historical_window(text_clean, phrase_start, m.end())
            if corpus == "central":
                t_sid = f"/in/central/{act_id}/s{t_sec}"
            elif corpus == "state":
                t_sid = f"/in/state/{jurisdiction}/{act_id}/s{t_sec}"
            else:
                t_sid = f"/in/reg/{jurisdiction}/{act_id}/s{t_sec}"
            add_ref({
                "kind": "intra_act",
                "target_act_id": act_id,
                "target_sec": t_sec,
                "target_path": t_path,
                "target_sid": t_sid,
                "level_word": lw,
                "phrase": text_clean[phrase_start : m.end()][:180],
                "historical": hist,
            })

    # 6. Intra-Section subdivision references (fast guard)
    if "sub-section" in text_low or "subsection" in text_low or "clause" in text_low or "item" in text_low:
        for m in RE_INTRA_SUB.finditer(text_clean):
            if cross_spans and any(a <= m.start() < b for a, b in cross_spans):
                continue
            lw = m.group(1).lower().replace("subsection", "sub-section").replace("subclause", "sub-clause")
            desig = m.group(2)
            hist = is_saving_sec or is_historical_window(text_clean, m.start(), m.end())
            add_ref({
                "kind": "intra_sec",
                "target_act_id": act_id,
                "target_sec": sec_num,
                "target_path": desig,
                "target_sid": "",
                "level_word": lw,
                "phrase": m.group(0)[:140],
                "historical": hist,
            })

    return refs


# ---------------------------------------------------------------------------
# Main Pipeline
# ---------------------------------------------------------------------------

def classify_parquet_file(filename: str) -> tuple[str, str]:
    bn = os.path.basename(filename)
    if bn == "in_central_legislation.parquet":
        return "central", "central"
    if bn.endswith("_legislation.parquet"):
        return "state", bn[len("in_") : -len("_legislation.parquet")]
    if bn.endswith("_regulations.parquet"):
        return "regulator", bn[len("in_") : -len("_regulations.parquet")]
    return "other", bn.replace(".parquet", "")


def build_lookups(parquet_files: list[str]) -> tuple[dict, dict, dict]:
    """Pass 1: Build complete Central Act lookup table + SEBI superseded lookup table."""
    central_by_name_yr: dict = {}
    central_by_name: dict[str, list[dict]] = defaultdict(list)
    sebi_superseded_by_name: dict[str, dict] = {}

    central_path = next(p for p in parquet_files if os.path.basename(p) == "in_central_legislation.parquet")
    t = pq.read_table(central_path, columns=["act_id", "title", "year", "act_status", "in_force"])
    seen_acts: dict[str, dict] = {}
    for aid, ttl, yr, st, inf in zip(
        t["act_id"].to_pylist(),
        t["title"].to_pylist(),
        t["year"].to_pylist(),
        t["act_status"].to_pylist(),
        t["in_force"].to_pylist(),
    ):
        if aid in seen_acts:
            continue
        status = map_status(st, inf)
        norm, emb_yr = normalize_title(ttl or "")
        year_int = int(yr) if yr is not None and yr == yr else emb_yr
        rec = {
            "act_id": aid,
            "title": ttl or "",
            "year": year_int,
            "status": status,
            "corpus": "central",
            "jurisdiction": "central",
            "external_repealed": False,
        }
        seen_acts[aid] = rec
        central_by_name_yr[aid] = rec  # allow direct lookup by act_id for aliases
        if norm:
            central_by_name[norm].append(rec)
            if year_int:
                # Prefer non-amendment / principal act if collision on (norm, year)
                if (norm, year_int) not in central_by_name_yr or status == "in-force":
                    central_by_name_yr[(norm, year_int)] = rec

    # Also index SEBI superseded regulations for regulatory refToInactive checks
    sebi_files = [p for p in parquet_files if os.path.basename(p) == "in_sebi_regulations.parquet"]
    if sebi_files:
        ts = pq.read_table(sebi_files[0], columns=["act_id", "title", "year", "act_status", "in_force"])
        sebi_seen: set[str] = set()
        for aid, ttl, yr, st, inf in zip(
            ts["act_id"].to_pylist(),
            ts["title"].to_pylist(),
            ts["year"].to_pylist(),
            ts["act_status"].to_pylist(),
            ts["in_force"].to_pylist(),
        ):
            if aid in sebi_seen or st != "superseded":
                continue
            sebi_seen.add(aid)
            norm, emb_yr = normalize_title(ttl or "")
            # Strip "[Last amended on ...]" from SEBI regulation titles
            norm = re.sub(r"\blast amended on.*$", "", norm).strip()
            year_int = int(yr) if yr is not None and yr == yr else emb_yr
            if norm and len(norm) >= 15 and "regulation" in norm:
                rec = {
                    "act_id": aid,
                    "title": ttl or "",
                    "year": year_int,
                    "status": "superseded",
                    "corpus": "regulator",
                    "jurisdiction": "sebi",
                    "external_repealed": False,
                }
                if year_int:
                    sebi_superseded_by_name[f"{norm} {year_int}"] = rec

    return central_by_name_yr, central_by_name, sebi_superseded_by_name


def process_parquet_file(
    path: str,
    corpus: str,
    jurisdiction: str,
    out_secs_path: Path,
    central_by_name_yr: dict,
    central_by_name: dict,
    sebi_superseded_by_name: dict,
) -> tuple[list[dict], dict, dict]:
    """Process one Parquet file -> write its *_secs.jsonl and return (acts, sec_inventory, stats)."""
    cols = [
        "act_id",
        "chunk_id",
        "title",
        "chapter",
        "section_number",
        "section_title",
        "text",
        "act_status",
        "in_force",
        "provision_type",
        "section_type",
        "has_proviso",
        "has_non_obstante",
        "department",
        "acts_referenced",
        "defined_terms",
        "year",
        "source_url",
    ]
    table = pq.read_table(path, columns=cols)
    rows = table.to_pylist()

    # Group rows by act_id first so we can inspect embedded section headers across the whole Act
    by_act: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        by_act[r["act_id"]].append(r)

    acts_out: list[dict] = []
    sec_inventory: dict[str, dict] = {}
    stats = {
        "corpus": corpus,
        "jurisdiction": jurisdiction,
        "raw_chunks": len(rows),
        "acts": len(by_act),
        "acts_in_force": 0,
        "acts_inactive": 0,
        "sections": 0,
        "sections_in_force": 0,
        "sections_inactive": 0,
        "subdivisions": 0,
        "refs": 0,
    }

    out_secs_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_secs_path, "w", encoding="utf-8") as fo:
        for act_id in sorted(by_act.keys()):
            act_rows = by_act[act_id]
            r0 = act_rows[0]
            act_title = (r0.get("title") or "").strip()
            act_year = int(r0["year"]) if r0.get("year") is not None and r0["year"] == r0["year"] else None
            act_status_raw = r0.get("act_status") or "in_force"
            act_status = map_status(act_status_raw, r0.get("in_force"))
            act_in_force = act_status == "in-force"
            act_url = r0.get("source_url") or ""
            act_dept = r0.get("department") or ""

            if act_in_force:
                stats["acts_in_force"] += 1
            else:
                stats["acts_inactive"] += 1

            # Group act's chunks by raw section_number first
            by_raw_sn: dict[str, list[dict]] = defaultdict(list)
            embedded_secs: set[str] = set()
            for r in act_rows:
                raw_sn = (r.get("section_number") or "").strip()
                by_raw_sn[raw_sn].append(r)
                # Scan stripped text for any embedded section headers (e.g. 3A, 43A, 66A)
                raw_txt = strip_vaquill_header(r.get("text") or "")
                for em in RE_EMBEDDED_SEC_HDR.finditer(raw_txt):
                    tok = em.group(1)
                    if not (tok.isdigit() and int(tok) >= 1800):
                        embedded_secs.add(tok)

            # Map raw section numbers to clean ASCII section numbers without accidental collisions
            by_clean_sn: dict[str, list[dict]] = defaultdict(list)
            for raw_sn, grp in by_raw_sn.items():
                sn_clean = sanitize_sec_num(raw_sn, [x.get("section_type") or "" for x in grp])
                by_clean_sn[sn_clean].extend(grp)

            parsed_sec_nums: list[str] = []
            for sec_num in sorted(by_clean_sn.keys()):
                grp = by_clean_sn[sec_num]
                parsed_sec_nums.append(sec_num)
                (
                    text_clean,
                    chapter,
                    sec_heading,
                    sec_type,
                    defined_terms,
                    has_proviso,
                    has_non_obstante,
                    had_collision,
                    is_footnote_only,
                    is_table_heavy,
                ) = reassemble_section(act_id, sec_num, grp)

                # Determine section status
                sec_status = act_status
                if sec_status == "in-force":
                    if text_clean and len(text_clean) < 350:
                        # Strip section number & heading prefix before checking stub
                        body_wo_hdr = re.sub(
                            r"^\s*\d{1,4}[A-Z]{0,3}(?:-[A-Z]{1,3})?\.\s*(?:\[[^\]]{0,140}\]\s*)?",
                            "",
                            text_clean,
                        )
                        if RE_INACTIVE_STUB.match(body_wo_hdr) and not RE_OPERATIVE_VERB.search(body_wo_hdr):
                            low = body_wo_hdr.lower()
                            sec_status = "repealed" if "repeal" in low else "omitted"

                subs, _ = parse_subdivisions(text_clean, sec_status)

                # Canonical Lean-compatible ID
                if corpus == "central":
                    sid = f"/in/central/{act_id}/s{sec_num}"
                elif corpus == "state":
                    sid = f"/in/state/{jurisdiction}/{act_id}/s{sec_num}"
                else:
                    sid = f"/in/reg/{jurisdiction}/{act_id}/s{sec_num}"

                # Provision type majority across chunks
                ptypes = [x.get("provision_type") for x in grp if x.get("provision_type")]
                prov_type = Counter(ptypes).most_common(1)[0][0] if ptypes else "general"

                # Union of acts_referenced metadata
                acts_ref_meta: list[str] = []
                for x in grp:
                    for ar in x.get("acts_referenced") or []:
                        if ar and ar not in acts_ref_meta:
                            acts_ref_meta.append(ar)

                is_saving_sec = bool(
                    RE_SAVING_HEADING.search(sec_heading)
                    or RE_SAVING_HEADING.search(chapter)
                    or RE_SAVING_HEADING.search(text_clean[:200])
                )

                # Extract structured cross-references for all in-force sections
                refs: list[dict] = []
                if sec_status == "in-force" and not is_footnote_only:
                    refs = extract_references(
                        text_clean=text_clean,
                        corpus=corpus,
                        jurisdiction=jurisdiction,
                        act_id=act_id,
                        sec_num=sec_num,
                        acts_referenced_meta=acts_ref_meta,
                        is_saving_sec=is_saving_sec,
                        central_by_name_yr=central_by_name_yr,
                        central_by_name=central_by_name,
                        sebi_superseded_by_name=sebi_superseded_by_name,
                    )

                rec = {
                    "sid": sid,
                    "act_id": act_id,
                    "sec_num": sec_num,
                    "status": sec_status,
                    "subs": subs,
                    "title": act_title,
                    "sec_heading": sec_heading,
                    "chapter": chapter,
                    "source_url": act_url,
                    "text_clean": text_clean,
                    "refs": refs,
                    "has_proviso": has_proviso,
                    "has_non_obstante": has_non_obstante,
                    "provision_type": prov_type,
                    "section_type": sec_type,
                    "defined_terms": defined_terms,
                    "meta": {
                        "had_collision": had_collision,
                        "is_footnote_only": is_footnote_only,
                        "is_table_heavy": is_table_heavy,
                        "is_saving_sec": is_saving_sec,
                        "raw_chunks": len(grp),
                    },
                }
                fo.write(json.dumps(rec, ensure_ascii=False) + "\n")

                stats["sections"] += 1
                if sec_status == "in-force":
                    stats["sections_in_force"] += 1
                else:
                    stats["sections_inactive"] += 1
                stats["subdivisions"] += len(subs)
                stats["refs"] += len(refs)

            # Compute Act completeness metrics for high-precision danglingRef checking
            int_secs = sorted({int(s) for s in parsed_sec_nums if s.isdigit() and 0 < int(s) < 1800})
            int_emb = {int(s) for s in embedded_secs if s.isdigit() and 0 < int(s) < 1800}
            int_union = set(int_secs) | int_emb
            max_int = max(int_secs) if int_secs else 0
            coverage = (len([k for k in range(1, max_int + 1) if k in int_union]) / max_int) if max_int >= 5 else 0.0
            inv_key = f"{corpus}:{jurisdiction}:{act_id}"
            sec_inventory[inv_key] = {
                "act_id": act_id,
                "corpus": corpus,
                "jurisdiction": jurisdiction,
                "title": act_title,
                "status": act_status,
                "secs": parsed_sec_nums,
                "embedded_secs": sorted(embedded_secs),
                "max_int": max_int,
                "coverage": round(coverage, 4),
                "complete": (len(int_secs) >= 5 and max_int >= 5 and coverage >= 0.85),
            }

            acts_out.append({
                "act_id": act_id,
                "corpus": corpus,
                "jurisdiction": jurisdiction,
                "title": act_title,
                "year": act_year,
                "act_status": act_status_raw,
                "status": act_status,
                "in_force": act_in_force,
                "source_url": act_url,
                "sec_count": len(parsed_sec_nums),
                "department": act_dept,
            })

    return acts_out, sec_inventory, stats


_G_CENTRAL_BY_NAME_YR: dict = {}
_G_CENTRAL_BY_NAME: dict = {}
_G_SEBI_SUPERSEDED: dict = {}


def _worker_run(task: tuple[str, str, str, str]) -> tuple[str, list[dict], dict, dict]:
    pq_path, corpus, jur, out_file = task
    acts_out, inv, st = process_parquet_file(
        pq_path,
        corpus,
        jur,
        Path(out_file),
        _G_CENTRAL_BY_NAME_YR,
        _G_CENTRAL_BY_NAME,
        _G_SEBI_SUPERSEDED,
    )
    return pq_path, acts_out, inv, st


def main() -> None:
    import multiprocessing as mp

    ap = argparse.ArgumentParser(description="Parse all 49 Indian law Parquet files into structured JSONL.")
    ap.add_argument("--data-dir", default="/home/antigravity/data_cache/vaquill")
    ap.add_argument("--out-dir", default="/home/antigravity/lean-indian-law/build/corpus")
    ap.add_argument("--workers", type=int, default=2)
    args = ap.parse_args()

    t0 = time.time()
    data_dir = Path(args.data_dir)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "states").mkdir(parents=True, exist_ok=True)
    (out_dir / "regulators").mkdir(parents=True, exist_ok=True)

    parquet_files = sorted(glob.glob(str(data_dir / "*.parquet")))
    if not parquet_files:
        sys.exit(f"No parquet files found in {data_dir}")
    print(f"[parse_corpus] Found {len(parquet_files)} Parquet files in {data_dir}", flush=True)

    # Pass 1: Build Act & SEBI lookup tables
    global _G_CENTRAL_BY_NAME_YR, _G_CENTRAL_BY_NAME, _G_SEBI_SUPERSEDED
    _G_CENTRAL_BY_NAME_YR, _G_CENTRAL_BY_NAME, _G_SEBI_SUPERSEDED = build_lookups(parquet_files)
    print(
        f"[parse_corpus] Pass 1 lookup ready in {time.time() - t0:.1f}s: "
        f"{len(_G_CENTRAL_BY_NAME)} Central normalized titles, "
        f"{len(EXTERNAL_REPEALED_ACTS)} external repealed Central Acts, "
        f"{len(_G_SEBI_SUPERSEDED)} superseded SEBI regulations",
        flush=True,
    )

    # Save compact Central Act lookup for downstream scripts / Bill Linter
    lookup_export = {
        "central_acts": {
            aid: rec
            for aid, rec in _G_CENTRAL_BY_NAME_YR.items()
            if isinstance(aid, str)
        },
        "external_repealed_acts": EXTERNAL_REPEALED_ACTS,
        "aliases": CENTRAL_ACT_ALIASES,
    }
    (out_dir / "central_act_lookup.json").write_text(
        json.dumps(lookup_export, ensure_ascii=False, indent=1), encoding="utf-8"
    )

    # Prepare tasks ordered largest-file-first for best load balancing
    tasks: list[tuple[str, str, str, str]] = []
    for pq_path in sorted(parquet_files, key=lambda p: os.path.getsize(p), reverse=True):
        corpus, jur = classify_parquet_file(pq_path)
        if corpus == "central":
            out_file = out_dir / "central_secs.jsonl"
        elif corpus == "state":
            out_file = out_dir / "states" / f"{jur}_secs.jsonl"
        elif corpus == "regulator":
            out_file = out_dir / "regulators" / f"{jur}_secs.jsonl"
        else:
            out_file = out_dir / f"{jur}_secs.jsonl"
        tasks.append((pq_path, corpus, jur, str(out_file)))

    # Pass 2: Process all 49 Parquet files in parallel across forked workers
    results_by_path: dict[str, tuple[list[dict], dict, dict]] = {}
    if args.workers > 1:
        ctx = mp.get_context("fork")
        with ctx.Pool(processes=args.workers) as pool:
            for done_idx, (pq_path, acts_out, inv, st) in enumerate(pool.imap_unordered(_worker_run, tasks), 1):
                results_by_path[pq_path] = (acts_out, inv, st)
                if done_idx % 8 == 0 or st["corpus"] == "central" or done_idx == len(tasks):
                    print(
                        f"  [{done_idx:2d}/{len(tasks)}] {st['corpus']:9s} {st['jurisdiction']:22s} "
                        f"acts={st['acts']:4d} secs={st['sections']:6d} subs={st['subdivisions']:6d} "
                        f"refs={st['refs']:6d} ({time.time() - t0:.1f}s)",
                        flush=True,
                    )
    else:
        for done_idx, task in enumerate(tasks, 1):
            pq_path, acts_out, inv, st = _worker_run(task)
            results_by_path[pq_path] = (acts_out, inv, st)
            if done_idx % 8 == 0 or st["corpus"] == "central" or done_idx == len(tasks):
                print(
                    f"  [{done_idx:2d}/{len(tasks)}] {st['corpus']:9s} {st['jurisdiction']:22s} "
                    f"acts={st['acts']:4d} secs={st['sections']:6d} subs={st['subdivisions']:6d} "
                    f"refs={st['refs']:6d} ({time.time() - t0:.1f}s)",
                    flush=True,
                )

    # Assemble deterministically in sorted filename order
    all_acts: list[dict] = []
    full_inventory: dict[str, dict] = {}
    per_jurisdiction_stats: list[dict] = []
    totals = Counter()
    by_corpus = defaultdict(Counter)

    for pq_path in parquet_files:
        acts_out, inv, st = results_by_path[pq_path]
        all_acts.extend(acts_out)
        full_inventory.update(inv)
        per_jurisdiction_stats.append(st)
        for k in ("raw_chunks", "acts", "acts_in_force", "acts_inactive", "sections", "sections_in_force", "sections_inactive", "subdivisions", "refs"):
            totals[k] += st[k]
            by_corpus[st["corpus"]][k] += st[k]

    # Write acts.jsonl
    with open(out_dir / "acts.jsonl", "w", encoding="utf-8") as fo:
        for a in all_acts:
            fo.write(json.dumps(a, ensure_ascii=False) + "\n")

    # Write act_sec_inventory.json
    (out_dir / "act_sec_inventory.json").write_text(
        json.dumps(full_inventory, ensure_ascii=False), encoding="utf-8"
    )

    # Write stats.json
    summary = {
        "parquet_files": len(parquet_files),
        "elapsed_seconds": round(time.time() - t0, 2),
        "totals": dict(totals),
        "by_corpus": {c: dict(v) for c, v in by_corpus.items()},
        "jurisdictions": per_jurisdiction_stats,
    }
    (out_dir / "stats.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    print("\n[parse_corpus] COMPLETE:", flush=True)
    print(json.dumps({"totals": summary["totals"], "by_corpus": summary["by_corpus"]}, indent=2), flush=True)


if __name__ == "__main__":
    main()
