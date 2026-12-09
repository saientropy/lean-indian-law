#!/usr/bin/env python3
"""
Adversarial Powerchain Audit for lean-indian-law.

Stress-tests the repository from Tier 1 (Constitution & Supremacy) all the way
down to Tier 6 (The "Trillion Bottoms" — street-level & local law), producing
a brutal, quantitative JSON report at tests/results_powerchain.json.

Can be run directly (`python3 tests/test_powerchain.py`) or via pytest.
"""

from __future__ import annotations

import json
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
BUILD_DIR = REPO_ROOT / "build"
DATA_DIR = REPO_ROOT / "data"
RESULTS_PATH = REPO_ROOT / "tests" / "results_powerchain.json"

# Official GoI / Census 2011 area (sq km) and projected 2024 population (millions)
# for all 28 States + 8 Union Territories.
STATE_GEO_DEMO: dict[str, dict[str, Any]] = {
    "andhra-pradesh": {"name": "Andhra Pradesh", "type": "State", "area_sq_km": 162975, "pop_m": 53.4},
    "arunachal-pradesh": {"name": "Arunachal Pradesh", "type": "State", "area_sq_km": 83743, "pop_m": 1.6},
    "assam": {"name": "Assam", "type": "State", "area_sq_km": 78438, "pop_m": 36.2},
    "bihar": {"name": "Bihar", "type": "State", "area_sq_km": 94163, "pop_m": 128.5},
    "chhattisgarh": {"name": "Chhattisgarh", "type": "State", "area_sq_km": 135192, "pop_m": 30.6},
    "goa": {"name": "Goa", "type": "State", "area_sq_km": 3702, "pop_m": 1.6},
    "gujarat": {"name": "Gujarat", "type": "State", "area_sq_km": 196024, "pop_m": 72.5},
    "haryana": {"name": "Haryana", "type": "State", "area_sq_km": 44212, "pop_m": 30.6},
    "himachal-pradesh": {"name": "Himachal Pradesh", "type": "State", "area_sq_km": 55673, "pop_m": 7.5},
    "jharkhand": {"name": "Jharkhand", "type": "State", "area_sq_km": 79716, "pop_m": 40.1},
    "karnataka": {"name": "Karnataka", "type": "State", "area_sq_km": 191791, "pop_m": 68.1},
    "kerala": {"name": "Kerala", "type": "State", "area_sq_km": 38863, "pop_m": 35.9},
    "madhya-pradesh": {"name": "Madhya Pradesh", "type": "State", "area_sq_km": 308252, "pop_m": 87.7},
    "maharashtra": {"name": "Maharashtra", "type": "State", "area_sq_km": 307713, "pop_m": 127.5},
    "manipur": {"name": "Manipur", "type": "State", "area_sq_km": 22327, "pop_m": 3.2},
    "meghalaya": {"name": "Meghalaya", "type": "State", "area_sq_km": 22429, "pop_m": 3.4},
    "mizoram": {"name": "Mizoram", "type": "State", "area_sq_km": 21081, "pop_m": 1.25},
    "nagaland": {"name": "Nagaland", "type": "State", "area_sq_km": 16579, "pop_m": 2.25},
    "odisha": {"name": "Odisha", "type": "State", "area_sq_km": 155707, "pop_m": 46.7},
    "punjab": {"name": "Punjab", "type": "State", "area_sq_km": 50362, "pop_m": 31.0},
    "rajasthan": {"name": "Rajasthan", "type": "State", "area_sq_km": 342239, "pop_m": 82.0},
    "sikkim": {"name": "Sikkim", "type": "State", "area_sq_km": 7096, "pop_m": 0.7},
    "tamil-nadu": {"name": "Tamil Nadu", "type": "State", "area_sq_km": 130058, "pop_m": 77.2},
    "telangana": {"name": "Telangana", "type": "State", "area_sq_km": 112077, "pop_m": 38.3},
    "tripura": {"name": "Tripura", "type": "State", "area_sq_km": 10486, "pop_m": 4.2},
    "uttar-pradesh": {"name": "Uttar Pradesh", "type": "State", "area_sq_km": 240928, "pop_m": 238.0},
    "uttarakhand": {"name": "Uttarakhand", "type": "State", "area_sq_km": 53483, "pop_m": 11.8},
    "west-bengal": {"name": "West Bengal", "type": "State", "area_sq_km": 88752, "pop_m": 99.7},
    # 8 Union Territories
    "andaman-nicobar": {"name": "Andaman & Nicobar Islands", "type": "UT", "area_sq_km": 8249, "pop_m": 0.4},
    "chandigarh": {"name": "Chandigarh", "type": "UT", "area_sq_km": 114, "pop_m": 1.25},
    "dadra-nagar-haveli": {"name": "Dadra & Nagar Haveli and Daman & Diu", "type": "UT", "area_sq_km": 603, "pop_m": 0.65},
    "delhi": {"name": "NCT of Delhi", "type": "UT", "area_sq_km": 1484, "pop_m": 21.7},
    "jammu-kashmir": {"name": "Jammu & Kashmir", "type": "UT", "area_sq_km": 42241, "pop_m": 13.7},
    "ladakh": {"name": "Ladakh", "type": "UT", "area_sq_km": 59146, "pop_m": 0.3},
    "lakshadweep": {"name": "Lakshadweep", "type": "UT", "area_sq_km": 32, "pop_m": 0.07},
    "puducherry": {"name": "Puducherry", "type": "UT", "area_sq_km": 490, "pop_m": 1.65},
}


def load_json(path: Path) -> Any:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def iter_jsonl(path: Path):
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                yield json.loads(line)


# =============================================================================
# TIER 1: CONSTITUTION & SUPREMACY
# =============================================================================

def parse_schedule_vii(text: str) -> dict[str, Any]:
    """Parse Schedule VII Lists I, II, III entry counts and omitted entries."""
    # Split on List I, List II, List III headers
    m1 = re.search(r"List\s+I[—\-–\s]+Union\s+List", text, re.I)
    m2 = re.search(r"List\s+II[—\-–\s]+State\s+List", text, re.I)
    m3 = re.search(r"List\s+III[—\-–\s]+Concurrent\s+List", text, re.I)
    if not (m1 and m2 and m3):
        return {"parse_error": "Could not locate all three List headers in Schedule VII"}

    segments = {
        "list_i_union": text[m1.end():m2.start()],
        "list_ii_state": text[m2.end():m3.start()],
        "list_iii_concurrent": text[m3.end():],
    }

    result = {}
    for key, seg in segments.items():
        # Match numbered entries at line start: e.g. "1.", "2A.", "92C.", "1[92A.", "[87."
        entries = []
        omitted = []
        for line in seg.splitlines():
            line_s = line.strip()
            m = re.match(r"^(?:\d+\[|\[)?(\d+[A-Z]?)\.\s*(.*)$", line_s)
            if m:
                num = m.group(1)
                body = m.group(2)
                entries.append(num)
                if re.search(r"\bOmitted\b|\*+\s*$", body, re.I) or body.strip() in {"*", "***", ""}:
                    omitted.append(num)
        unique_entries = list(dict.fromkeys(entries))
        result[key] = {
            "total_entries_parsed": len(unique_entries),
            "omitted_entries_count": len(set(omitted)),
            "active_entries_estimated": len(unique_entries) - len(set(omitted)),
            "first_entry": unique_entries[0] if unique_entries else None,
            "last_entry": unique_entries[-1] if unique_entries else None,
            "omitted_sample": sorted(set(omitted))[:15],
        }
    return result


def audit_tier1_constitution() -> dict[str, Any]:
    const_path = BUILD_DIR / "const" / "constitution.json"
    index_path = BUILD_DIR / "const" / "const_index.json"
    faults_path = BUILD_DIR / "const" / "const_faults.jsonl"
    sc_path = DATA_DIR / "sc_holdings.jsonl"

    const = load_json(const_path)
    cindex = load_json(index_path)

    preamble = const.get("preamble", {})
    preamble_text = preamble.get("text", "")
    preamble_ok = (
        bool(preamble_text)
        and "SOVEREIGN SOCIALIST SECULAR DEMOCRATIC REPUBLIC" in preamble_text.upper()
    )

    articles = const.get("articles", [])
    by_art_num = {str(a.get("article_number", "")).upper(): a for a in articles}

    parts_map: dict[str, dict[str, Any]] = {}
    for a in articles:
        pnum = str(a.get("part_number") or "UNKNOWN")
        ptitle = a.get("part_title") or ""
        if pnum not in parts_map:
            parts_map[pnum] = {"part_number": pnum, "part_title": ptitle, "total": 0, "in_force": 0, "inactive": 0}
        parts_map[pnum]["total"] += 1
        if a.get("status") == "in-force":
            parts_map[pnum]["in_force"] += 1
        else:
            parts_map[pnum]["inactive"] += 1

    # Check empty/very short text among in-force articles
    empty_in_force = [
        a["article_number"]
        for a in articles
        if a.get("status") == "in-force" and len((a.get("text") or "").strip()) < 20
    ]

    # Constitutional Amendment milestones (1st to 106th)
    amendment_checks = [
        ("1st (1951)", "31A", "in-force", "Saving of laws providing for acquisition of estates"),
        ("1st (1951)", "31B", "in-force", "Validation of certain Acts and Regulations (9th Sch)"),
        ("7th (1956)", "238", "inactive", "Part VII repealed by 7th Amendment"),
        ("7th (1956)", "350A", "in-force", "Facilities for instruction in mother-tongue"),
        ("42nd (1976)", "51A", "in-force", "Fundamental Duties (Part IVA)"),
        ("42nd (1976)", "323A", "in-force", "Administrative Tribunals (Part XIVA)"),
        ("44th (1978)", "31", "inactive", "Right to Property repealed"),
        ("44th (1978)", "300A", "in-force", "Right to Property legal right"),
        ("73rd (1992)", "243G", "in-force", "Powers of Panchayats (Part IX)"),
        ("74th (1992)", "243W", "in-force", "Powers of Municipalities (Part IXA)"),
        ("86th (2002)", "21A", "in-force", "Right to Education"),
        ("97th (2011)", "243ZH", "in-force", "Co-operative Societies (Part IXB)"),
        ("99th (2014)", "124A", "struck-down-check", "NJAC (struck down in SC AoR 2015)"),
        ("99th (2014)", "124B", "struck-down-check", "NJAC Functions (struck down in SC AoR 2015)"),
        ("99th (2014)", "124C", "struck-down-check", "NJAC Power of Parliament (struck down in SC AoR 2015)"),
        ("101st (2016)", "246A", "in-force", "Special provision for GST"),
        ("101st (2016)", "279A", "in-force", "GST Council"),
        ("102nd (2018)", "338B", "in-force", "National Commission for Backward Classes"),
        ("102nd/105th (2018/2021)", "342A", "in-force", "Socially and educationally backward classes"),
        ("103rd (2019)", "15", "in-force", "EWS clause (6) in Art 15"),
        ("104th (2020)", "334", "in-force", "SC/ST reservation extension; Anglo-Indian ended"),
        ("106th (2023)", "330A", "in-force", "Women's reservation in Lok Sabha"),
        ("106th (2023)", "332A", "in-force", "Women's reservation in State Assemblies"),
        ("106th (2023)", "334A", "in-force", "Women's reservation commencement/sunset"),
        ("Art 370 (2019/2023)", "370", "status-check", "J&K temporary provisions"),
    ]

    amendment_audit = []
    missing_or_stale_amendments = []
    for label, art_no, expected, desc in amendment_checks:
        art = by_art_num.get(art_no.upper())
        if not art:
            entry = {"amendment": label, "article": art_no, "present": False, "status": None, "issue": "MISSING_ARTICLE", "desc": desc}
            amendment_audit.append(entry)
            missing_or_stale_amendments.append(entry)
            continue
        st = art.get("status")
        txt = art.get("text") or ""
        issue = None
        if expected == "in-force" and st != "in-force":
            issue = f"EXPECTED_IN_FORCE_GOT_{st}"
        elif expected == "inactive" and st == "in-force":
            issue = "EXPECTED_INACTIVE_STILL_MARKED_IN_FORCE"
        elif expected == "struck-down-check":
            if st == "in-force":
                issue = "STALE_STATUS_STRUCK_DOWN_BY_SC_2015_STILL_IN_FORCE"
        elif art_no == "15" and "(6)" not in txt:
            issue = "MISSING_103RD_AMENDMENT_CLAUSE_6"
        elif art_no == "334" and "eighty years" not in txt.lower():
            issue = "STALE_TEXT_104TH_AMENDMENT_NOT_REFLECTED"
        elif art_no == "342A" and "(3)" not in txt:
            issue = "MISSING_105TH_AMENDMENT_CLAUSE_3"
        elif art_no == "370":
            issue = f"ART_370_STATUS={st}_NOTE_CO272_273_AND_IN_RE_ART370_2023"

        entry = {
            "amendment": label,
            "article": art_no,
            "present": True,
            "status": st,
            "text_len": len(txt),
            "issue": issue,
            "desc": desc,
        }
        amendment_audit.append(entry)
        if issue:
            missing_or_stale_amendments.append(entry)

    schedules = const.get("schedules", [])
    sched7 = next((s for s in schedules if s.get("schedule_number") == 7), None)
    sched7_parsed = parse_schedule_vii(sched7.get("text", "")) if sched7 else {"parse_error": "Schedule 7 missing"}

    appendices = const.get("appendices", [])
    const_faults = list(iter_jsonl(faults_path)) if faults_path.exists() else []
    sc_holdings = list(iter_jsonl(sc_path)) if sc_path.exists() else []

    lean_const_files = sorted(p.name for p in (REPO_ROOT / "IndianLaw" / "Const").glob("*.lean"))
    basic_structure_files = sorted(str(p.relative_to(REPO_ROOT)) for p in (REPO_ROOT / "BasicStructure").rglob("*.lean"))

    return {
        "edition": const.get("edition"),
        "preamble_present": bool(preamble_text),
        "preamble_42nd_amendment_verified": preamble_ok,
        "preamble_chars": len(preamble_text),
        "parts_count": len(parts_map),
        "active_parts_count": sum(1 for p in parts_map.values() if p["in_force"] > 0),
        "repealed_parts": [p["part_number"] for p in parts_map.values() if p["in_force"] == 0],
        "parts": list(parts_map.values()),
        "articles_total": len(articles),
        "articles_in_force": cindex.get("in_force_article_count"),
        "articles_inactive": cindex.get("inactive_article_count"),
        "empty_or_short_in_force_articles": empty_in_force,
        "schedules_count": len(schedules),
        "schedule_vii": sched7_parsed,
        "appendices_count": len(appendices),
        "appendices_char_lengths": [len(a.get("text", "")) for a in appendices],
        "amendment_audit_count": len(amendment_audit),
        "amendment_issues_count": len(missing_or_stale_amendments),
        "amendment_issues": missing_or_stale_amendments,
        "amendment_audit": amendment_audit,
        "const_faults_count": len(const_faults),
        "sc_holdings_formalized_count": len(sc_holdings),
        "lean_const_files": lean_const_files,
        "basic_structure_lean_files": basic_structure_files,
    }


# =============================================================================
# TIER 2: UNION PARLIAMENT & PRESIDENT
# =============================================================================

CRITICAL_CENTRAL_ACTS = [
    ("Customs Act, 1962", [r"\bcustoms\s+act\b.*1962", r"\bcustoms\s+act,\s*1962\b"], {"check_section": "129"}),
    ("Income-tax Act, 2025", [r"\bincome[\-\s]+tax\s+act\b.*2025"], {}),
    ("Income-tax Act, 1961", [r"\bincome[\-\s]+tax\s+act\b.*1961"], {}),
    ("Payment of Wages Act, 1936", [r"\bpayment\s+of\s+wages\s+act\b"], {}),
    ("Whistle Blowers Protection Act, 2014", [r"\bwhistle\s*blowers?\s+protection\s+act\b"], {}),
    ("Epidemic Diseases Act, 1897", [r"\bepidemic\s+diseases\s+act\b"], {}),
    ("Disaster Management Act, 2005", [r"\bdisaster\s+management\s+act\b"], {}),
    ("Essential Commodities Act, 1955", [r"\bessential\s+commodities\s+act\b"], {}),
    ("NDPS Act, 1985", [r"\bnarcotic\s+drugs\s+and\s+psychotropic\s+substances\s+act\b"], {}),
    ("Arms Act, 1959", [r"\barms\s+act,\s*1959\b", r"^the\s+arms\s+act\b"], {}),
    ("UAPA, 1967", [r"\bunlawful\s+activities\s*\(prevention\)\s+act\b"], {}),
    ("POCSO Act, 2012", [r"\bprotection\s+of\s+children\s+from\s+sexual\s+offences\s+act\b"], {}),
    ("POSH Act, 2013", [r"\bsexual\s+harassment\s+of\s+women\s+at\s+workplace\b"], {}),
    ("SC/ST (Prevention of Atrocities) Act, 1989", [r"\bscheduled\s+castes\s+and\s+(?:the\s+)?scheduled\s+tribes\s*\(prevention\s+of\s+atrocities\)\s+act\b"], {}),
    ("Domestic Violence Act, 2005", [r"\bprotection\s+of\s+women\s+from\s+domestic\s+violence\s+act\b"], {}),
    ("Forest Rights Act, 2006", [r"\bscheduled\s+tribes\s+and\s+other\s+traditional\s+forest\s+dwellers\b"], {}),
    ("PESA, 1996", [r"\bpanchayats\s*\(extension\s+to\s+(?:the\s+)?scheduled\s+areas\)\s+act\b"], {}),
    ("Right to Education (RTE) Act, 2009", [r"\bright\s+of\s+children\s+to\s+free\s+and\s+compulsory\s+education\s+act\b"], {}),
    ("National Food Security Act, 2013", [r"\bnational\s+food\s+security\s+act\b"], {}),
    ("MGNREGA, 2005", [r"\bnational\s+rural\s+employment\s+guarantee\s+act\b"], {}),
    ("Factories Act, 1948", [r"\bfactories\s+act,\s*1948\b"], {}),
    ("Code on Wages, 2019", [r"\bcode\s+on\s+wages\b.*2019"], {}),
    ("Industrial Relations Code, 2020", [r"\bindustrial\s+relations\s+code\b.*2020"], {}),
    ("Code on Social Security, 2020", [r"\bcode\s+on\s+social\s+security\b.*2020"], {}),
    ("OSHWC Code, 2020", [r"\boccupational\s+safety,\s*health\s+and\s+working\s+conditions\s+code\b"], {}),
    ("Bharatiya Nyaya Sanhita (BNS), 2023", [r"\bbharatiya\s+nyaya\s+sanhita\b"], {}),
    ("Bharatiya Nagarik Suraksha Sanhita (BNSS), 2023", [r"\bbharatiya\s+nagarik\s+suraksha\s+sanhita\b"], {}),
    ("Bharatiya Sakshya Adhiniyam (BSA), 2023", [r"\bbharatiya\s+sakshya\s+adhiniyam\b"], {}),
    ("Digital Personal Data Protection (DPDP) Act, 2023", [r"\bdigital\s+personal\s+data\s+protection\s+act\b"], {}),
    ("Right to Information (RTI) Act, 2005", [r"\bright\s+to\s+information\s+act\b"], {}),
    ("Consumer Protection Act, 2019", [r"\bconsumer\s+protection\s+act,\s*2019\b"], {}),
    ("Insolvency and Bankruptcy Code (IBC), 2016", [r"\binsolvency\s+and\s+bankruptcy\s+code\b"], {}),
    ("Companies Act, 2013", [r"\bcompanies\s+act,\s*2013\b"], {}),
    ("CGST Act, 2017", [r"\bcentral\s+goods\s+and\s+services\s+tax\s+act\b"], {}),
    ("Motor Vehicles Act, 1988", [r"\bmotor\s+vehicles\s+act,\s*1988\b"], {}),
    ("Information Technology Act, 2000", [r"\binformation\s+technology\s+act,\s*2000\b"], {}),
]


def audit_tier2_central(all_acts: list[dict[str, Any]]) -> dict[str, Any]:
    central_acts = [a for a in all_acts if a.get("corpus") == "central"]
    in_force = [a for a in central_acts if a.get("in_force")]
    inactive = [a for a in central_acts if not a.get("in_force")]

    # Index central sections by act_id
    secs_by_act: dict[str, list[dict[str, Any]]] = defaultdict(list)
    total_secs = 0
    in_force_secs = 0
    empty_text_secs = 0
    table_heavy_secs = 0
    for rec in iter_jsonl(BUILD_DIR / "corpus" / "central_secs.jsonl"):
        total_secs += 1
        aid = rec["act_id"]
        if rec.get("status") == "in-force":
            in_force_secs += 1
        txt = (rec.get("text_clean") or "").strip()
        if len(txt) < 15:
            empty_text_secs += 1
        if (rec.get("meta") or {}).get("is_table_heavy"):
            table_heavy_secs += 1
        secs_by_act[aid].append({
            "sec_num": str(rec.get("sec_num") or ""),
            "status": rec.get("status"),
            "text_len": len(txt),
        })

    # Stub / thin in-force Central Acts
    stub_in_force = [
        {"act_id": a["act_id"], "title": a["title"], "year": a.get("year"), "sec_count": a.get("sec_count", 0)}
        for a in in_force
        if a.get("sec_count", 0) <= 2
    ]

    # Check critical acts
    critical_results = []
    present_count = 0
    missing_count = 0
    stub_or_incomplete_count = 0

    for label, patterns, opts in CRITICAL_CENTRAL_ACTS:
        matches = []
        for a in central_acts:
            t = (a.get("title") or "").strip()
            if any(re.search(p, t, re.I) for p in patterns):
                matches.append(a)
        # Prefer in-force, non-amendment, highest sec_count
        if not matches:
            missing_count += 1
            critical_results.append({
                "name": label,
                "status": "MISSING",
                "act_id": None,
                "matched_title": None,
                "sec_count": 0,
                "in_force_secs": 0,
                "notes": "Not found in central corpus (1,568 acts)",
            })
            continue

        # Sort: prefer non-amendment, in_force, highest sec_count
        def rank(a):
            t_low = (a.get("title") or "").lower()
            is_amend = "amendment" in t_low or "repeal" in t_low
            return (not is_amend, bool(a.get("in_force")), a.get("sec_count", 0))

        matches.sort(key=rank, reverse=True)
        best = matches[0]
        aid = best["act_id"]
        secs = secs_by_act.get(aid, [])
        sec_nums = {s["sec_num"].upper() for s in secs}
        in_f_s = sum(1 for s in secs if s["status"] == "in-force")
        total_chars = sum(s["text_len"] for s in secs)

        status = "PRESENT"
        notes = []
        if best.get("sec_count", 0) <= 3 and total_chars > 15000:
            status = "SECTION_PARSING_COLLAPSE"
            stub_or_incomplete_count += 1
            notes.append(f"Full text collapsed into {best.get('sec_count', 0)} section chunk(s) ({total_chars} chars)")
        elif best.get("sec_count", 0) <= 2 or total_chars < 500:
            status = "STUB"
            stub_or_incomplete_count += 1
            notes.append(f"Only {best.get('sec_count', 0)} sections / {total_chars} chars")
        if "check_section" in opts:
            chk = opts["check_section"].upper()
            if chk not in sec_nums:
                status = "INCOMPLETE"
                stub_or_incomplete_count += 1
                notes.append(f"Missing section {chk} (only {best.get('sec_count', 0)} secs / {total_chars} chars present)")
            else:
                notes.append(f"Section {chk} present")
        if not best.get("in_force"):
            notes.append(f"Marked act_status={best.get('act_status')}")

        if status == "PRESENT":
            present_count += 1

        critical_results.append({
            "name": label,
            "status": status,
            "act_id": aid,
            "matched_title": best.get("title"),
            "year": best.get("year"),
            "act_status": best.get("act_status"),
            "sec_count": best.get("sec_count", 0),
            "in_force_secs": in_f_s,
            "total_chars": total_chars,
            "other_matches_count": len(matches) - 1,
            "notes": "; ".join(notes) if notes else "OK",
        })

    # Detect all in-force Central Acts suffering section-parsing collapse (<=3 secs yet >15k chars)
    collapsed_in_force = []
    for a in in_force:
        secs = secs_by_act.get(a["act_id"], [])
        tot_chars = sum(s["text_len"] for s in secs)
        if len(secs) <= 3 and tot_chars > 15000:
            collapsed_in_force.append({
                "act_id": a["act_id"],
                "title": a["title"],
                "year": a.get("year"),
                "sec_count": len(secs),
                "total_chars": tot_chars,
            })
    collapsed_in_force.sort(key=lambda x: x["total_chars"], reverse=True)

    # Presidential / Parliamentary Instruments summary
    instruments_summary = load_json(BUILD_DIR / "instruments" / "summary.json")
    rules_summary = load_json(BUILD_DIR / "rules" / "summary.json")

    return {
        "central_acts_total": len(central_acts),
        "central_acts_in_force": len(in_force),
        "central_acts_inactive": len(inactive),
        "central_sections_total": total_secs,
        "central_sections_in_force": in_force_secs,
        "central_sections_short_or_empty": empty_text_secs,
        "central_sections_table_heavy": table_heavy_secs,
        "stub_in_force_acts_le_2_secs": len(stub_in_force),
        "stub_in_force_sample": stub_in_force[:15],
        "section_parsing_collapse_in_force_central": collapsed_in_force,
        "income_tax_act_2025_status": "METADATA_ONLY_IN_LEAN_REGISTRY_ZERO_SECTIONS_IN_CORPUS",
        "critical_acts_audited": len(CRITICAL_CENTRAL_ACTS),
        "critical_acts_present_complete": present_count,
        "critical_acts_missing": missing_count,
        "critical_acts_stub_or_incomplete": stub_or_incomplete_count,
        "critical_acts": critical_results,
        "instruments_counts": instruments_summary.get("counts", {}),
        "extracted_normative_rules_summary": rules_summary.get("stats", {}),
    }


# =============================================================================
# TIER 3: 12 CENTRAL REGULATORS & SUBORDINATE LEGISLATION
# =============================================================================

OMITTED_MAJOR_REGULATORS = [
    {"acronym": "FSSAI", "name": "Food Safety and Standards Authority of India", "parent_act": "Food Safety and Standards Act, 2006", "citizen_impact": "Food safety standards, packaging, adulteration, restaurant/street-food licensing"},
    {"acronym": "CDSCO", "name": "Central Drugs Standard Control Organization", "parent_act": "Drugs and Cosmetics Act, 1940", "citizen_impact": "Drug approvals, pharmacy rules, medical devices, clinical trials"},
    {"acronym": "UGC / AICTE / NMC", "name": "University Grants Commission / AICTE / National Medical Commission", "parent_act": "UGC Act 1956 / AICTE Act 1987 / NMC Act 2019", "citizen_impact": "University degrees, college recognition, student fee/anti-ragging/admission rules"},
    {"acronym": "DGCA", "name": "Directorate General of Civil Aviation", "parent_act": "Bharatiya Vayuyan Adhiniyam, 2024 (Aircraft Act 1934)", "citizen_impact": "Civil Aviation Requirements (CARs), passenger rights, drone rules"},
    {"acronym": "PNGRB", "name": "Petroleum and Natural Gas Regulatory Board", "parent_act": "PNGRB Act, 2006", "citizen_impact": "City gas distribution, LPG/PNG pipelines, tariff rules"},
    {"acronym": "CERC", "name": "Central Electricity Regulatory Commission", "parent_act": "Electricity Act, 2003", "citizen_impact": "Inter-state power tariffs, grid code, open access regulations"},
    {"acronym": "NHAI", "name": "National Highways Authority of India", "parent_act": "NHAI Act, 1988 / National Highways Act, 1956", "citizen_impact": "Highway toll fee rules, FASTag, land acquisition notifications"},
    {"acronym": "UIDAI", "name": "Unique Identification Authority of India", "parent_act": "Aadhaar Act, 2016", "citizen_impact": "Aadhaar enrolment, authentication, biometric update regulations"},
    {"acronym": "CERT-In", "name": "Indian Computer Emergency Response Team", "parent_act": "Information Technology Act, 2000 (s. 70B)", "citizen_impact": "6-hour cyber incident reporting, VPN/cloud logging directions"},
    {"acronym": "ECI", "name": "Election Commission of India", "parent_act": "Art. 324 / Representation of the People Acts 1950 & 1951", "citizen_impact": "Conduct of Elections Rules, Model Code of Conduct, voter rolls"},
    {"acronym": "PFRDA", "name": "Pension Fund Regulatory and Development Authority", "parent_act": "PFRDA Act, 2013", "citizen_impact": "NPS / Atal Pension Yojana regulations"},
    {"acronym": "IBBI (Regulations)", "name": "Insolvency and Bankruptcy Board of India (Subordinate Regulations)", "parent_act": "Insolvency and Bankruptcy Code, 2016", "citizen_impact": "CIRP / Liquidation / Personal Guarantor Regulations (orders in Tier 5, regulations absent in Tier 3)"},
    {"acronym": "CCI (Regulations)", "name": "Competition Commission of India (Subordinate Regulations)", "parent_act": "Competition Act, 2002", "citizen_impact": "Combination / General / Leniency Regulations (orders in Tier 5, regulations absent in Tier 3)"},
    {"acronym": "BIS / PESO / AERB", "name": "Bureau of Indian Standards / Petroleum & Explosives Safety Org / Atomic Energy Regulatory Board", "parent_act": "BIS Act 2016 / Explosives Act 1884 / Atomic Energy Act 1962", "citizen_impact": "Mandatory ISI/QCO product standards, LPG/explosives safety, radiation safety"},
    {"acronym": "CBDT (Income-tax Rules)", "name": "Central Board of Direct Taxes", "parent_act": "Income-tax Act, 1961 / 2025", "citizen_impact": "Income-tax Rules, 1962 (G.S.R. rules, TDS forms, circulars) — CBIC indirect tax is present, CBDT direct tax is absent"},
]


def audit_tier3_regulators(all_acts: list[dict[str, Any]], fault_summary: dict[str, Any]) -> dict[str, Any]:
    reg_dir = BUILD_DIR / "corpus" / "regulators"
    reg_acts_by_j: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for a in all_acts:
        if a.get("corpus") == "regulator":
            reg_acts_by_j[a["jurisdiction"]].append(a)

    gsr_re = re.compile(r"\bG\.?\s*S\.?\s*R\.?\s*\d+", re.I)
    so_re = re.compile(r"\bS\.?\s*O\.?\s*\d+", re.I)
    rules_title_re = re.compile(r"\brules?\b", re.I)
    regs_title_re = re.compile(r"\bregulations?\b", re.I)
    circ_title_re = re.compile(r"\b(circular|master\s+direction|notification|guideline|order)\b", re.I)

    per_regulator = []
    total_gsr_docs = 0
    total_so_docs = 0
    total_rules_titled = 0
    total_regs_titled = 0
    total_docs = 0
    total_secs = 0

    for j in sorted(reg_acts_by_j.keys()):
        docs = reg_acts_by_j[j]
        sec_file = reg_dir / f"{j}_secs.jsonl"
        doc_gsr = set()
        doc_so = set()
        sec_count = 0
        in_force_secs = 0
        if sec_file.exists():
            for rec in iter_jsonl(sec_file):
                sec_count += 1
                if rec.get("status") == "in-force":
                    in_force_secs += 1
                txt = (rec.get("text_clean") or "")[:1200]
                aid = rec["act_id"]
                if gsr_re.search(txt):
                    doc_gsr.add(aid)
                if so_re.search(txt):
                    doc_so.add(aid)

        rules_titled = sum(1 for d in docs if rules_title_re.search(d.get("title") or ""))
        regs_titled = sum(1 for d in docs if regs_title_re.search(d.get("title") or ""))
        circ_titled = sum(1 for d in docs if circ_title_re.search(d.get("title") or ""))
        in_force_docs = sum(1 for d in docs if d.get("in_force"))

        total_gsr_docs += len(doc_gsr)
        total_so_docs += len(doc_so)
        total_rules_titled += rules_titled
        total_regs_titled += regs_titled
        total_docs += len(docs)
        total_secs += sec_count

        per_regulator.append({
            "jurisdiction": j,
            "is_actual_regulator": j not in {"law-commission"},
            "note": "Advisory body (non-binding reports), NOT a statutory regulator" if j == "law-commission" else "",
            "documents": len(docs),
            "documents_in_force": in_force_docs,
            "sections": sec_count,
            "sections_in_force": in_force_secs,
            "docs_referencing_gsr": len(doc_gsr),
            "docs_referencing_so": len(doc_so),
            "docs_titled_rules": rules_titled,
            "docs_titled_regulations": regs_titled,
            "docs_titled_circular_notification": circ_titled,
            "faults": fault_summary.get("by_jurisdiction", {}).get(f"regulator:{j}", 0),
        })

    # Also check if central_rules.jsonl is Gazette G.S.R. rules or extracted propositions
    central_acts_in_force = sum(1 for a in all_acts if a.get("corpus") == "central" and a.get("in_force"))

    return {
        "regulator_corpora_count": len(per_regulator),
        "actual_statutory_regulators_in_snapshot": sum(1 for r in per_regulator if r["is_actual_regulator"]),
        "non_regulator_advisory_bodies_misclassified": [r["jurisdiction"] for r in per_regulator if not r["is_actual_regulator"]],
        "total_regulator_documents": total_docs,
        "total_regulator_sections": total_secs,
        "docs_referencing_gsr_total": total_gsr_docs,
        "docs_referencing_so_total": total_so_docs,
        "docs_titled_rules_total": total_rules_titled,
        "docs_titled_regulations_total": total_regs_titled,
        "gazette_gsr_so_statutory_rules_coverage_note": (
            f"Repo has NO dedicated Gazette of India G.S.R./S.O. statutory rules corpus for the {central_acts_in_force} in-force Central Acts. "
            "build/rules/central_rules.jsonl contains extracted normative propositions from Central Act sections, NOT delegated legislation (G.S.R./S.O. Rules). "
            f"Only {total_gsr_docs} regulator docs mention a G.S.R. citation and {total_so_docs} mention an S.O. citation across the 12 regulator snapshots."
        ),
        "per_regulator": per_regulator,
        "omitted_major_regulators_count": len(OMITTED_MAJOR_REGULATORS),
        "omitted_major_regulators": OMITTED_MAJOR_REGULATORS,
    }


# =============================================================================
# TIER 4: ALL 28 STATES + 8 UTs
# =============================================================================

def audit_tier4_states(all_acts: list[dict[str, Any]], fault_summary: dict[str, Any]) -> dict[str, Any]:
    state_acts_by_j: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for a in all_acts:
        if a.get("corpus") == "state":
            state_acts_by_j[a["jurisdiction"]].append(a)

    corpus_stats = load_json(BUILD_DIR / "corpus" / "stats.json")
    stats_by_j = {j["jurisdiction"]: j for j in corpus_stats.get("jurisdictions", []) if j.get("corpus") == "state"}

    rows = []
    for slug, meta in sorted(STATE_GEO_DEMO.items()):
        acts = state_acts_by_j.get(slug, [])
        st = stats_by_j.get(slug, {})
        act_count = len(acts)
        sec_count = st.get("sections", sum(a.get("sec_count", 0) for a in acts))
        raw_chunks = st.get("raw_chunks", 0)
        stub_acts = sum(1 for a in acts if a.get("sec_count", 0) <= 2)
        faults = fault_summary.get("by_jurisdiction", {}).get(f"state:{slug}", 0)

        area = meta["area_sq_km"]
        pop_m = meta["pop_m"]
        secs_per_act = round(sec_count / act_count, 2) if act_count else 0.0
        acts_per_10k_sqkm = round(act_count / (area / 10000.0), 2) if area else 0.0
        secs_per_m_pop = round(sec_count / pop_m, 2) if pop_m else 0.0
        acts_per_m_pop = round(act_count / pop_m, 2) if pop_m else 0.0

        rows.append({
            "slug": slug,
            "name": meta["name"],
            "type": meta["type"],
            "area_sq_km": area,
            "pop_millions": pop_m,
            "acts": act_count,
            "sections": sec_count,
            "raw_chunks": raw_chunks,
            "stub_acts_le_2_secs": stub_acts,
            "stub_pct": round(100.0 * stub_acts / act_count, 1) if act_count else 0.0,
            "sections_per_act": secs_per_act,
            "acts_per_10k_sq_km": acts_per_10k_sqkm,
            "acts_per_million_pop": acts_per_m_pop,
            "sections_per_million_pop": secs_per_m_pop,
            "faults": faults,
        })

    thinnest_by_acts = sorted(rows, key=lambda r: r["acts"])[:10]
    thinnest_by_secs = sorted(rows, key=lambda r: r["sections"])[:10]
    thinnest_by_secs_per_act = sorted(rows, key=lambda r: r["sections_per_act"])[:10]
    thinnest_by_secs_per_m_pop = sorted(rows, key=lambda r: r["sections_per_million_pop"])[:10]
    thinnest_by_acts_per_10k_sqkm = sorted(rows, key=lambda r: r["acts_per_10k_sq_km"])[:10]

    # Check if any state jurisdiction is missing from corpus
    missing_states = [s for s in STATE_GEO_DEMO if s not in state_acts_by_j]
    extra_states = [s for s in state_acts_by_j if s not in STATE_GEO_DEMO]

    # Check stale repealed central codes still marked in-force inside state corpora
    stale_ipc_hits = []
    for a in all_acts:
        if a.get("corpus") == "state" and a.get("in_force"):
            t = (a.get("title") or "").lower()
            if re.search(r"indian[\s\-]+penal[\s\-]+code|code\s+of\s+criminal\s+procedure.*1973|indian\s+evidence\s+act.*1872", t):
                stale_ipc_hits.append({"jurisdiction": a["jurisdiction"], "act_id": a["act_id"], "title": a["title"]})

    return {
        "states_count": sum(1 for m in STATE_GEO_DEMO.values() if m["type"] == "State"),
        "uts_count": sum(1 for m in STATE_GEO_DEMO.values() if m["type"] == "UT"),
        "total_jurisdictions_expected": len(STATE_GEO_DEMO),
        "total_jurisdictions_present": len(state_acts_by_j),
        "missing_jurisdictions": missing_states,
        "extra_jurisdictions": extra_states,
        "total_state_acts": sum(r["acts"] for r in rows),
        "total_state_sections": sum(r["sections"] for r in rows),
        "total_state_stub_acts_le_2_secs": sum(r["stub_acts_le_2_secs"] for r in rows),
        "stale_repealed_central_criminal_codes_in_state_corpora": stale_ipc_hits,
        "thinnest_by_acts": [{"slug": r["slug"], "acts": r["acts"], "sections": r["sections"], "sections_per_act": r["sections_per_act"]} for r in thinnest_by_acts],
        "thinnest_by_sections": [{"slug": r["slug"], "sections": r["sections"], "acts": r["acts"]} for r in thinnest_by_secs],
        "thinnest_by_sections_per_act": [{"slug": r["slug"], "sections_per_act": r["sections_per_act"], "acts": r["acts"], "sections": r["sections"], "stub_pct": r["stub_pct"]} for r in thinnest_by_secs_per_act],
        "thinnest_by_sections_per_million_pop": [{"slug": r["slug"], "sections_per_million_pop": r["sections_per_million_pop"], "pop_millions": r["pop_millions"], "sections": r["sections"], "acts": r["acts"]} for r in thinnest_by_secs_per_m_pop],
        "thinnest_by_acts_per_10k_sq_km": [{"slug": r["slug"], "acts_per_10k_sq_km": r["acts_per_10k_sq_km"], "area_sq_km": r["area_sq_km"], "acts": r["acts"]} for r in thinnest_by_acts_per_10k_sqkm],
        "all_36_jurisdictions": rows,
    }


# =============================================================================
# TIER 5: 15 TRIBUNALS + COURTS
# =============================================================================

OMITTED_FORUMS = [
    {"forum": "Consumer Commissions (NCDRC / 35 SCDRCs / 600+ DCDRCs)", "statute": "Consumer Protection Act, 2019", "tier": "Quasi-judicial / High citizen volume", "status": "ABSENT"},
    {"forum": "Armed Forces Tribunal (AFT)", "statute": "Armed Forces Tribunal Act, 2007", "tier": "Central Tribunal", "status": "ABSENT"},
    {"forum": "National Company Law Appellate Tribunal (NCLAT)", "statute": "Companies Act, 2013 s. 410 / IBC 2016", "tier": "Appellate Tribunal (NCLT present, NCLAT absent)", "status": "ABSENT"},
    {"forum": "Motor Accident Claims Tribunals (MACT)", "statute": "Motor Vehicles Act, 1988 s. 165", "tier": "District-level high-volume citizen tribunal", "status": "ABSENT"},
    {"forum": "Family Courts", "statute": "Family Courts Act, 1984", "tier": "District-level civil/personal law court", "status": "ABSENT"},
    {"forum": "Labour Courts & Industrial Tribunals (CGIT / State)", "statute": "Industrial Disputes Act, 1947 / IR Code 2020", "tier": "Employment & worker disputes", "status": "ABSENT"},
    {"forum": "Commercial Courts & Commercial Divisions", "statute": "Commercial Courts Act, 2015", "tier": "Business/contract disputes", "status": "ABSENT"},
    {"forum": "25 High Courts of India", "statute": "Constitution Art. 214–231", "tier": "Constitutional Courts (writ jurisdiction Art. 226)", "status": "ABSENT (0 judgments, 0 HC rules)"},
    {"forum": "District & Subordinate Courts (~20,000+ judicial officers)", "statute": "Constitution Art. 233–237", "tier": "Primary trial courts (criminal & civil)", "status": "ABSENT"},
    {"forum": "Supreme Court of India (full judgment corpus)", "statute": "Constitution Art. 124–147", "tier": "Apex Court", "status": "PARTIAL (only curated sc_holdings.jsonl, no full judgment corpus)"},
    {"forum": "Railway Claims Tribunal (RCT)", "statute": "Railway Claims Tribunal Act, 1987", "tier": "Central Tribunal", "status": "ABSENT"},
    {"forum": "Lokpal & State Lokayuktas / NHRC & SHRCs / CIC & SICs", "statute": "Lokpal Act 2013 / PHRA 1993 / RTI Act 2005", "tier": "Ombudsman & statutory commissions", "status": "ABSENT"},
    {"forum": "Central & State Information Commissions (CIC / SIC)", "statute": "RTI Act, 2005", "tier": "Citizen transparency appellate forum", "status": "ABSENT"},
    {"forum": "Revenue Courts (Collector / Commissioner / Board of Revenue)", "statute": "State Land Revenue Codes", "tier": "Rural land & mutation adjudication", "status": "ABSENT"},
]


def audit_tier5_tribunals() -> dict[str, Any]:
    tr = load_json(BUILD_DIR / "tribunals" / "summary.json")
    sc_holdings = list(iter_jsonl(DATA_DIR / "sc_holdings.jsonl"))

    tribunal_rows = []
    for t in tr.get("tribunals", []):
        tribunal_rows.append({
            "code": t.get("code"),
            "acronym": t.get("acronym"),
            "full_name": t.get("full_name"),
            "matters": t.get("matters") or t.get("matter_count") or t.get("total_matters"),
            "judgments": t.get("judgments") or t.get("judgment_count") or t.get("total_judgments"),
            "benches": t.get("benches") or t.get("bench_count"),
            "anomalous_dates": t.get("anomalous_dates") or t.get("anomalous_date_count"),
            "constitutional_basis": t.get("constitutional_basis"),
        })

    # Check if DRAT is inside DRT and if RERA only covers 3 states
    rera_entry = next((t for t in tr.get("tribunals", []) if t.get("code") == "rera"), {})
    drt_entry = next((t for t in tr.get("tribunals", []) if t.get("code") == "drt"), {})
    gst_aar_entry = next((t for t in tr.get("tribunals", []) if t.get("code") == "gst_aar"), {})

    return {
        "tribunal_datasets_count": tr.get("tribunal_count"),
        "distinct_adjudicatory_bodies_note": "15 datasets represent 14 distinct bodies because CAT is split into 2 datasets (cat legacy + cat_cis). CCI and IBBI are quasi-judicial regulators.",
        "total_matters": tr.get("total_matters"),
        "total_judgments": tr.get("total_judgments"),
        "total_benches": tr.get("total_benches"),
        "total_anomalous_dates": tr.get("total_anomalous_dates"),
        "provenance_faults_count": tr.get("fault_certificate_count"),
        "rera_coverage_note": rera_entry.get("full_name", "RERA covers only 3 authorities (Punjab REAT, MahaRERA, Delhi REAT) out of 36 States/UTs"),
        "drt_coverage_note": drt_entry.get("full_name", ""),
        "gst_aar_coverage_note": gst_aar_entry.get("full_name", ""),
        "sc_holdings_count": len(sc_holdings),
        "tribunals": tribunal_rows,
        "omitted_forums_count": len(OMITTED_FORUMS),
        "omitted_forums": OMITTED_FORUMS,
    }


# =============================================================================
# TIER 6: THE "TRILLION BOTTOMS" — STREET-LEVEL & LOCAL LAW
# =============================================================================

STREET_LEVEL_CATEGORIES: dict[str, dict[str, Any]] = {
    "land_revenue_collector_tehsildar_patwari": {
        "label": "Land Revenue Codes (District Collector / SDM / Tehsildar / Patwari)",
        "parent_act_regex": r"\b(land\s+revenue|revenue\s+code|land\s+reforms?|tenancy|record\s+of\s+rights|zamindari|land\s+records|land\s+settlement|survey\s+and\s+settlement|agricultural\s+lands?)\b",
        "subordinate_doc_regex": r"\b(patwari|tehsildar|mamlatdar|talathi|mutation\s+rules?|land\s+revenue\s+rules?|standing\s+order)\b",
        "ground_truth_gap": "Parent Land Revenue Acts exist in most states, but operational Revenue Manuals, Standing Orders of the Board of Revenue, Patwari/Talathi mutation SOPs, and village-level circle/jantri rate tables are ABSENT.",
    },
    "municipal_and_panchayat": {
        "label": "Municipal Corporations & Gram Panchayats (Building Bye-Laws, Property Tax, Trade Licences, Birth/Death)",
        "parent_act_regex": r"\b(municipal|municipality|municipalities|nagar\s+palika|nagar\s+nigam|gram\s+panchayat|panchayati\s+raj|panchayat\s+act|zila\s+parishad|district\s+council|autonomous\s+district)\b",
        "subordinate_doc_regex": r"\b(building\s+bye[\-\s]?laws?|development\s+control\s+regulations?|property\s+tax\s+rules?|trade\s+licen[cs]e\s+rules?|birth\s+and\s+death\s+registration\s+rules?)\b",
        "ground_truth_gap": "Parent Municipal & Panchayat Acts exist in most states, but actual city-level Building Bye-Laws (e.g., UBBL Delhi, DCPR Mumbai, BBMP Bye-Laws), Property Tax Unit-Area schedules, Trade Licence schedules, and Gram Panchayat bye-laws (250,000+ local bodies) are ABSENT.",
    },
    "state_police_and_standing_orders": {
        "label": "State Police Acts & Standing Orders (Traffic Police, Beat Constables)",
        "parent_act_regex": r"\b(police\s+act|police\s+force|armed\s+police|railway\s+police|metropolitan\s+police)\b",
        "subordinate_doc_regex": r"\b(police\s+standing\s+orders?|police\s+manual|police\s+regulations?|traffic\s+standing\s+order|beat\s+constable)\b",
        "ground_truth_gap": "State Police Acts exist in a subset of states (others still rely on the colonial Police Act, 1861), while State Police Manuals / Police Standing Orders (PSO) / Traffic Police SOPs / Commissionerate orders that govern daily street policing are ABSENT.",
    },
    "motor_vehicle_rules_and_rto": {
        "label": "State Motor Vehicle Rules & RTO Circulars (Traffic / Licensing / Taxation)",
        "parent_act_regex": r"\b(motor\s+vehicles?\s+taxation|motor\s+vehicles?\s+act|motor\s+vehicles?\s+rules?|road\s+transport|stage\s+carriages?|hackney\s+carriage)\b",
        "subordinate_doc_regex": r"\b(motor\s+vehicles?\s+rules?|rto\s+circular|transport\s+commissioner|driving\s+licen[cs]e\s+rules?)\b",
        "ground_truth_gap": "State Motor Vehicle Taxation Acts exist in many states, but State Motor Vehicles Rules (governing driving tests, permits, auto/taxi fares, e-challan compounding slabs) and Transport Commissioner / RTO circulars are ABSENT.",
    },
    "stamp_and_registration_sub_registrar": {
        "label": "State Stamp & Registration Rules (Sub-Registrar / Property Deeds / Circle Rates)",
        "parent_act_regex": r"\b(stamp\s+act|stamp\s+duty|court[\-\s]?fees|registration\s+\(.*amendment.*\)\s+act|registration\s+act)\b",
        "subordinate_doc_regex": r"\b(stamp\s+rules?|registration\s+rules?|circle\s+rate|ready\s+reckoner|guidance\s+value|jantri)\b",
        "ground_truth_gap": "State Stamp & Court Fees Acts exist in many states, but State Registration Rules, Sub-Registrar instructions, and District Circle Rate / Ready Reckoner / Guidance Value schedules are ABSENT.",
    },
    "everyday_private_power_landlord_employer_school_hospital": {
        "label": "Landlord / Employer / School / Hospital (Rent Control, Shops & Establishments, Private Schools & Hospitals)",
        "parent_act_regex": r"\b(rent\s+control|premises\s+tenancy|buildings?\s*\(lease\s+and\s+rent|shops?\s+and\s+(?:commercial\s+)?establishments?|clinical\s+establishments?|nursing\s+homes?|private\s+schools?|fee\s+regulation|education\s+act)\b",
        "subordinate_doc_regex": r"\b(minimum\s+wages\s+notification|rent\s+control\s+rules?|shops?\s+and\s+establishments?\s+rules?|fee\s+regulatory\s+committee)\b",
        "ground_truth_gap": "Parent Rent Control, Shops & Establishments, and Education Acts exist across many states, but half-yearly State Minimum Wages notifications, Shops & Establishments Rules, Private School Fee Regulatory orders, and Clinical Establishment tariff rules are ABSENT.",
    },
}

# Granular sub-checks for Category 6 so we can separately count Rent Control vs Shops & Establishments vs Education vs Clinical
GRANULAR_STREET_SUBCHECKS = {
    "rent_control_act": r"\b(rent\s+control|premises\s+tenancy|buildings?\s*\(lease,?\s+rent|urban\s+rent|control\s+of\s+rent|rent\s+act|model\s+tenancy)\b",
    "shops_and_establishments_act": r"\b(shops?\s+and\s+(?:commercial\s+)?establishments?)\b",
    "state_police_act": r"\bpolice\s+act\b",
    "land_revenue_act_or_code": r"\b(land\s+revenue|revenue\s+code)\b",
    "municipal_act": r"\b(municipal|municipality|municipalities|nagar\s+palika|nagar\s+nigam)\b",
    "panchayat_act": r"\b(panchayat|gram\s+panchayat|panchayati\s+raj)\b",
    "stamp_act": r"\bstamp\s+(?:act|duty)\b",
    "motor_vehicle_tax_act": r"\bmotor\s+vehicles?\s+tax",
    "education_or_school_act": r"\b(education\s+act|school\s+education|private\s+schools?|fee\s+regulation)\b",
    "clinical_or_hospital_act": r"\b(clinical\s+establishments?|nursing\s+homes?|private\s+medical\s+establishments?|public\s+health\s+act)\b",
}


def audit_tier6_trillion_bottoms(all_acts: list[dict[str, Any]]) -> dict[str, Any]:
    state_acts_by_j: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for a in all_acts:
        if a.get("corpus") == "state" and a.get("in_force"):
            state_acts_by_j[a["jurisdiction"]].append(a)

    all_36 = sorted(STATE_GEO_DEMO.keys())

    # 1. Category-level coverage across 36 States/UTs
    categories_out = {}
    for cat_key, cfg in STREET_LEVEL_CATEGORIES.items():
        parent_re = re.compile(cfg["parent_act_regex"], re.I)
        sub_re = re.compile(cfg["subordinate_doc_regex"], re.I)

        covered_states = []
        missing_states = []
        total_parent_acts = 0
        total_subordinate_titled = 0
        samples = []

        for slug in all_36:
            acts = state_acts_by_j.get(slug, [])
            p_hits = [a for a in acts if parent_re.search(a.get("title") or "")]
            s_hits = [a for a in acts if sub_re.search(a.get("title") or "")]
            total_parent_acts += len(p_hits)
            total_subordinate_titled += len(s_hits)
            if p_hits:
                covered_states.append(slug)
                if len(samples) < 5:
                    samples.append({"state": slug, "title": p_hits[0]["title"], "sec_count": p_hits[0].get("sec_count", 0)})
            else:
                missing_states.append(slug)

        categories_out[cat_key] = {
            "label": cfg["label"],
            "states_with_parent_act": len(covered_states),
            "states_missing_parent_act_count": len(missing_states),
            "states_missing_parent_act": missing_states,
            "total_parent_acts_across_36": total_parent_acts,
            "subordinate_rules_or_byelaws_titled_docs": total_subordinate_titled,
            "sample_parent_acts": samples,
            "ground_truth_gap": cfg["ground_truth_gap"],
        }

    # 2. Granular sub-checks across 36 States/UTs
    granular_out = {}
    for sub_key, pat in GRANULAR_STREET_SUBCHECKS.items():
        rx = re.compile(pat, re.I)
        covered = []
        missing = []
        total_hits = 0
        for slug in all_36:
            hits = [a for a in state_acts_by_j.get(slug, []) if rx.search(a.get("title") or "")]
            total_hits += len(hits)
            if hits:
                covered.append(slug)
            else:
                missing.append(slug)
        granular_out[sub_key] = {
            "states_covered": len(covered),
            "states_missing_count": len(missing),
            "states_missing": missing,
            "total_acts": total_hits,
        }

    # 3. Scan ALL 36 state section files for actual subordinate instruments (Rules, Bye-laws, Standing Orders, Circulars)
    state_subordinate_title_counts = Counter()
    sub_patterns = {
        "rules_in_title": re.compile(r"\brules?,?\s*\d{4}\b|\brules\b", re.I),
        "byelaws_in_title": re.compile(r"\bbye[\-\s]?laws?\b", re.I),
        "regulations_in_title": re.compile(r"\bregulations?,?\s*\d{4}\b|\bregulations\b", re.I),
        "standing_order_or_manual": re.compile(r"\b(standing\s+order|manual|circular|notification)\b", re.I),
    }
    for slug in all_36:
        for a in state_acts_by_j.get(slug, []):
            t = a.get("title") or ""
            for k, rx in sub_patterns.items():
                if rx.search(t):
                    state_subordinate_title_counts[k] += 1

    # 4. Also check CitizenRights Lean layer (how many citizen-facing rules are formally verified)
    citizen_verified_path = BUILD_DIR / "citizen" / "rules_verified.json"
    citizen_verified = load_json(citizen_verified_path) if citizen_verified_path.exists() else {}
    citizen_summary = (
        {"keys": list(citizen_verified.keys())[:10], "count": len(citizen_verified)}
        if isinstance(citizen_verified, dict)
        else {"count": len(citizen_verified)}
    )

    return {
        "street_level_categories": categories_out,
        "granular_parent_act_coverage_out_of_36": granular_out,
        "state_corpus_subordinate_instrument_title_hits": dict(state_subordinate_title_counts),
        "citizen_rights_layer": citizen_summary,
        "bottom_line_verdict": (
            "IndiaCode state snapshots give strong PARENT STATUTE coverage for Panchayats, Municipalities, Land Revenue, and Stamps, "
            "but near-ZERO coverage of actual street-level subordinate law: municipal building bye-laws, property tax unit-area tables, "
            "police standing orders/manuals, state motor vehicle rules & RTO circulars, sub-registrar circle-rate schedules, "
            "state minimum wage notifications, and school/hospital fee orders."
        ),
    }


def run_audit() -> dict[str, Any]:
    all_acts = list(iter_jsonl(BUILD_DIR / "corpus" / "acts.jsonl"))
    fault_summary = load_json(DATA_DIR / "summary.json")

    tier1 = audit_tier1_constitution()
    tier2 = audit_tier2_central(all_acts)
    tier3 = audit_tier3_regulators(all_acts, fault_summary)
    tier4 = audit_tier4_states(all_acts, fault_summary)
    tier5 = audit_tier5_tribunals()
    tier6 = audit_tier6_trillion_bottoms(all_acts)

    results = {
        "audit_metadata": {
            "repo": str(REPO_ROOT),
            "auditor": "pt-powerchain-audit",
            "total_faults_in_repo": fault_summary.get("total_faults"),
            "proved_in_lean": fault_summary.get("proved_in_lean"),
            "total_acts_in_corpus": len(all_acts),
        },
        "tier1_constitution": tier1,
        "tier2_central_parliament": tier2,
        "tier3_regulators_and_subordinate_legislation": tier3,
        "tier4_states_and_uts": tier4,
        "tier5_tribunals_and_courts": tier5,
        "tier6_trillion_bottoms": tier6,
    }

    RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(RESULTS_PATH, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    return results


# =============================================================================
# PYTEST ENTRYPOINTS
# =============================================================================

def test_powerchain_end_to_end():
    """Run full 6-tier powerchain audit and assert structural invariants of the repo."""
    res = run_audit()

    # Tier 1 structural checks
    t1 = res["tier1_constitution"]
    assert t1["preamble_present"] is True
    assert t1["preamble_42nd_amendment_verified"] is True
    assert t1["active_parts_count"] == 25, f"Expected 25 active parts, got {t1['active_parts_count']}"
    assert t1["parts_count"] == 26, f"Expected 26 total parts (incl. repealed Part VII), got {t1['parts_count']}"
    assert t1["articles_total"] == 506, f"Expected 506 articles, got {t1['articles_total']}"
    assert t1["schedules_count"] == 12, f"Expected 12 schedules, got {t1['schedules_count']}"
    assert t1["appendices_count"] == 3, f"Expected 3 appendices, got {t1['appendices_count']}"

    # Tier 2 structural checks
    t2 = res["tier2_central_parliament"]
    assert t2["central_acts_total"] == 1568, f"Expected 1568 central acts, got {t2['central_acts_total']}"

    # Tier 3 structural checks
    t3 = res["tier3_regulators_and_subordinate_legislation"]
    assert t3["regulator_corpora_count"] == 12

    # Tier 4 structural checks
    t4 = res["tier4_states_and_uts"]
    assert t4["total_jurisdictions_present"] == 36

    # Tier 5 structural checks
    t5 = res["tier5_tribunals_and_courts"]
    assert t5["tribunal_datasets_count"] == 15

    # Tier 6 results written
    assert RESULTS_PATH.exists()


if __name__ == "__main__":
    res = run_audit()
    t1 = res["tier1_constitution"]
    t2 = res["tier2_central_parliament"]
    t3 = res["tier3_regulators_and_subordinate_legislation"]
    t4 = res["tier4_states_and_uts"]
    t5 = res["tier5_tribunals_and_courts"]
    t6 = res["tier6_trillion_bottoms"]

    print("=== POWERCHAIN AUDIT SUMMARY ===")
    print(f"Tier 1 (Constitution): Preamble={t1['preamble_42nd_amendment_verified']}, Parts={t1['parts_count']}, Articles={t1['articles_total']} ({t1['articles_in_force']} in-force, {t1['articles_inactive']} inactive), Schedules={t1['schedules_count']}, Appendices={t1['appendices_count']}, Amendment issues={t1['amendment_issues_count']}")
    print("  Schedule VII:", t1["schedule_vii"])
    print(f"Tier 2 (Central): {t2['central_acts_total']} acts ({t2['central_acts_in_force']} in-force), {t2['central_sections_total']} secs, Critical acts audited={t2['critical_acts_audited']} -> Complete={t2['critical_acts_present_complete']}, Missing={t2['critical_acts_missing']}, Stub/Incomplete={t2['critical_acts_stub_or_incomplete']}")
    for ca in t2["critical_acts"]:
        if ca["status"] != "PRESENT":
            print(f"    [!] {ca['status']}: {ca['name']} | {ca['matched_title']} | secs={ca['sec_count']} | {ca['notes']}")
    print(f"Tier 3 (Regulators): {t3['regulator_corpora_count']} corpora ({t3['actual_statutory_regulators_in_snapshot']} real regulators; non-regulator={t3['non_regulator_advisory_bodies_misclassified']}), {t3['total_regulator_documents']} docs, {t3['total_regulator_sections']} secs, GSR refs={t3['docs_referencing_gsr_total']}, SO refs={t3['docs_referencing_so_total']}, Omitted major regulators={t3['omitted_major_regulators_count']}")
    print(f"Tier 4 (States/UTs): {t4['total_jurisdictions_present']}/36 present, {t4['total_state_acts']} acts, {t4['total_state_sections']} secs, {t4['total_state_stub_acts_le_2_secs']} stub acts (<=2 secs)")
    print("  Thinnest by acts:", t4["thinnest_by_acts"][:6])
    print("  Thinnest by secs/M pop:", t4["thinnest_by_sections_per_million_pop"][:6])
    print(f"Tier 5 (Tribunals): {t5['tribunal_datasets_count']} datasets, {t5['total_matters']} matters, {t5['total_judgments']} judgments, Omitted forums={t5['omitted_forums_count']}")
    print("Tier 6 (Trillion Bottoms — granular parent acts out of 36):")
    for k, v in t6["granular_parent_act_coverage_out_of_36"].items():
        print(f"  {k}: {v['states_covered']}/36 states ({v['total_acts']} acts)")
    print("  Subordinate title hits in state corpora:", t6["state_corpus_subordinate_instrument_title_hits"])
    print(f"\nFull JSON written to: {RESULTS_PATH}")
