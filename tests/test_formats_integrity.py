#!/usr/bin/env python3
"""
Adversarial Formats, Exports, Bill Linter, and File Invariants Audit Suite
for lean-indian-law.

Covers:
1. 7-Way Canonical Parity Check (data/faults.jsonl, results/faults.{csv,jsonl,json,parquet,xlsx,sqlite})
2. Exact Partition Conservation Laws (by-family, proved/mechanical/logical, 36 states, 12 regulators, summaries)
3. 100% Lean Declaration Link Check (all 21,766 (lean_decl, lean_file) pairs on disk)
4. Offline Explorer Integrity (results/index.html JSON/JS validation via node)
5. Visualisations Integrity (visualisations/*.png headers, decode, >= 1500px wide)
6. Parliamentary Bill Linter Adversarial Fuzz Suite (tools/lint_bill.py)
7. GitHub Size & Cleanliness Check (zero tracked > 50MB, zero .olean/build/.lake)

Outputs structured JSON report to tests/results_formats_integrity.json.
"""

from __future__ import annotations

import csv
import json
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, List, Set, Tuple

import openpyxl
import pyarrow.parquet as pq
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parent.parent
RESULTS_JSON_PATH = Path(__file__).resolve().parent / "results_formats_integrity.json"
EXPECTED_TOTAL = 21766

SHARED_COLUMNS = [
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
BOOL_COLUMNS = {"in_force", "featured"}


def norm_bool(val: Any) -> str:
    if isinstance(val, bool):
        return "True" if val else "False"
    if isinstance(val, (int, float)):
        if val == 1:
            return "True"
        if val == 0:
            return "False"
    s = str(val).strip()
    if s in ("True", "true", "1", "TRUE"):
        return "True"
    if s in ("False", "false", "0", "FALSE"):
        return "False"
    return f"INVALID_BOOL:{val!r}"


def norm_val(col: str, val: Any) -> str:
    if col in BOOL_COLUMNS:
        return norm_bool(val)
    if val is None:
        return ""
    return str(val)


def normalize_row(row: Dict[str, Any]) -> Dict[str, str]:
    return {c: norm_val(c, row.get(c, "")) for c in SHARED_COLUMNS}


def has_devanagari(s: str) -> bool:
    return any("\u0900" <= ch <= "\u097f" for ch in s)


def run_all_checks() -> Dict[str, Any]:
    t0 = time.time()
    report: Dict[str, Any] = {
        "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "repo_root": str(REPO_ROOT),
        "expected_total": EXPECTED_TOTAL,
        "checks": {},
        "bugs_found": [],
        "summary": {},
    }

    def record_bug(check_name: str, severity: str, message: str, details: Any = None) -> None:
        bug = {"check": check_name, "severity": severity, "message": message}
        if details is not None:
            bug["details"] = details
        report["bugs_found"].append(bug)

    # =========================================================================
    # CHECK 1: 7-Way Canonical Parity Check
    # =========================================================================
    c1_t0 = time.time()
    c1: Dict[str, Any] = {"passed": True, "sources": {}, "details": {}}
    sources_rows: Dict[str, List[Dict[str, str]]] = {}
    sources_raw_null_drift: Dict[str, List[str]] = defaultdict(list)

    # 1a. data/faults.jsonl
    data_jsonl_rows: List[Dict[str, Any]] = []
    with open(REPO_ROOT / "data/faults.jsonl", "r", encoding="utf-8") as f:
        for idx, line in enumerate(f, 1):
            data_jsonl_rows.append(json.loads(line))
    sources_rows["data/faults.jsonl"] = [normalize_row(r) for r in data_jsonl_rows]

    # Check proved_in_lean consistency in data/faults.jsonl
    pil_mismatches = []
    for r in data_jsonl_rows:
        expected_pil = "True" if r.get("basis") == "proved" else "False"
        actual_pil = norm_bool(r.get("proved_in_lean"))
        if actual_pil != expected_pil:
            pil_mismatches.append({"id": r.get("id"), "basis": r.get("basis"), "proved_in_lean": r.get("proved_in_lean")})
    if pil_mismatches:
        c1["passed"] = False
        record_bug("1_canonical_parity", "high", f"data/faults.jsonl proved_in_lean != (basis=='proved') for {len(pil_mismatches)} rows", pil_mismatches[:5])

    # 1b. results/faults.jsonl
    res_jsonl_rows: List[Dict[str, Any]] = []
    with open(REPO_ROOT / "results/faults.jsonl", "r", encoding="utf-8") as f:
        for line in f:
            res_jsonl_rows.append(json.loads(line))
    sources_rows["results/faults.jsonl"] = [normalize_row(r) for r in res_jsonl_rows]

    # 1c. results/faults.json
    with open(REPO_ROOT / "results/faults.json", "r", encoding="utf-8") as f:
        res_json_data = json.load(f)
    if not isinstance(res_json_data, list):
        c1["passed"] = False
        record_bug("1_canonical_parity", "critical", f"results/faults.json top-level is {type(res_json_data).__name__}, expected list")
        res_json_rows = []
    else:
        res_json_rows = res_json_data
    sources_rows["results/faults.json"] = [normalize_row(r) for r in res_json_rows]

    # 1d. results/faults.csv
    res_csv_rows: List[Dict[str, Any]] = []
    with open(REPO_ROOT / "results/faults.csv", "r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        csv_cols = reader.fieldnames or []
        for r in reader:
            res_csv_rows.append(r)
    sources_rows["results/faults.csv"] = [normalize_row(r) for r in res_csv_rows]

    # 1e. results/faults.parquet
    pq_table = pq.read_table(REPO_ROOT / "results/faults.parquet")
    pq_cols = pq_table.column_names
    pq_dict = pq_table.to_pydict()
    pq_rows: List[Dict[str, str]] = []
    for i in range(pq_table.num_rows):
        row = {c: pq_dict[c][i] for c in pq_cols}
        for c in SHARED_COLUMNS:
            v = row.get(c)
            if v is None:
                sources_raw_null_drift["results/faults.parquet"].append(f"row {i} col {c} is None")
            elif isinstance(v, str) and v.lower() in ("nan", "none", "null"):
                sources_raw_null_drift["results/faults.parquet"].append(f"row {i} col {c} is {v!r}")
        pq_rows.append(normalize_row(row))
    sources_rows["results/faults.parquet"] = pq_rows

    # 1f. results/faults.xlsx (all sheets!)
    wb = openpyxl.load_workbook(REPO_ROOT / "results/faults.xlsx", read_only=True, data_only=True)
    xlsx_sheets = wb.sheetnames
    c1["details"]["xlsx_sheets"] = xlsx_sheets
    xlsx_faults_rows: List[Dict[str, str]] = []
    ws_faults = wb["faults"]
    it = ws_faults.iter_rows(values_only=True)
    xlsx_header = list(next(it))
    for r_vals in it:
        if all(v is None for v in r_vals):
            continue
        row = dict(zip(xlsx_header, r_vals))
        xlsx_faults_rows.append(normalize_row(row))
    sources_rows["results/faults.xlsx"] = xlsx_faults_rows

    xlsx_summary_rows = []
    ws_sum = wb["summary"]
    it_s = ws_sum.iter_rows(values_only=True)
    sum_hdr = list(next(it_s))
    for r_vals in it_s:
        if all(v is None for v in r_vals):
            continue
        xlsx_summary_rows.append(dict(zip(sum_hdr, r_vals)))

    xlsx_juris_rows = []
    ws_jur = wb["jurisdictions"]
    it_j = ws_jur.iter_rows(values_only=True)
    jur_hdr = list(next(it_j))
    for r_vals in it_j:
        if all(v is None for v in r_vals):
            continue
        xlsx_juris_rows.append(dict(zip(jur_hdr, r_vals)))
    wb.close()

    # 1g. results/faults.sqlite (faults, summary, jurisdictions)
    con = sqlite3.connect(str(REPO_ROOT / "results/faults.sqlite"))
    con.row_factory = sqlite3.Row
    cur = con.cursor()
    cur.execute("SELECT * FROM faults")
    sqlite_faults_raw = [dict(r) for r in cur.fetchall()]
    sources_rows["results/faults.sqlite"] = [normalize_row(r) for r in sqlite_faults_raw]

    cur.execute("SELECT * FROM summary")
    sqlite_summary_rows = [dict(r) for r in cur.fetchall()]
    cur.execute("SELECT * FROM jurisdictions")
    sqlite_juris_rows = [dict(r) for r in cur.fetchall()]
    con.close()

    # Validate row counts, duplicate IDs, UTF-8 / Devanagari / null-NaN drift, exact ID set & cell parity
    canon_name = "data/faults.jsonl"
    canon_by_id: Dict[str, Dict[str, str]] = {}
    for r in sources_rows[canon_name]:
        canon_by_id[r["id"]] = r

    canon_ids = set(canon_by_id.keys())
    devanagari_ids = {rid for rid, r in canon_by_id.items() if any(has_devanagari(v) for v in r.values())}
    c1["details"]["devanagari_row_count"] = len(devanagari_ids)

    for sname, rows in sources_rows.items():
        ids = [r["id"] for r in rows]
        id_set = set(ids)
        dup_count = len(ids) - len(id_set)
        missing_ids = canon_ids - id_set
        extra_ids = id_set - canon_ids

        # Check UTF-8 replacement char U+FFFD and NaN/None drift
        fffd_hits = 0
        nan_hits = 0
        invalid_bool_hits = 0
        cell_diffs = []
        dev_diffs = 0
        for r in rows:
            rid = r["id"]
            for c, v in r.items():
                if "\ufffd" in v:
                    fffd_hits += 1
                if v in ("nan", "NaN", "None", "NULL") and c not in ("words", "explanation"):
                    nan_hits += 1
                if c in BOOL_COLUMNS and v.startswith("INVALID_BOOL:"):
                    invalid_bool_hits += 1
            if sname != canon_name and rid in canon_by_id:
                cr = canon_by_id[rid]
                for c in SHARED_COLUMNS:
                    if r[c] != cr[c]:
                        # openpyxl sometimes strips leading/trailing or converts formula/newlines; report EVERY diff
                        if len(cell_diffs) < 20:
                            cell_diffs.append({"id": rid, "col": c, "expected": cr[c][:120], "actual": r[c][:120]})
                        if rid in devanagari_ids:
                            dev_diffs += 1

        # Count total cell diffs accurately if any
        total_cell_diffs = 0
        if sname != canon_name:
            for r in rows:
                rid = r["id"]
                if rid in canon_by_id:
                    cr = canon_by_id[rid]
                    for c in SHARED_COLUMNS:
                        if r[c] != cr[c]:
                            total_cell_diffs += 1

        src_ok = (
            len(rows) == EXPECTED_TOTAL
            and dup_count == 0
            and len(missing_ids) == 0
            and len(extra_ids) == 0
            and fffd_hits == 0
            and nan_hits == 0
            and invalid_bool_hits == 0
            and total_cell_diffs == 0
        )
        c1["sources"][sname] = {
            "row_count": len(rows),
            "unique_ids": len(id_set),
            "duplicate_ids": dup_count,
            "missing_vs_canonical": len(missing_ids),
            "extra_vs_canonical": len(extra_ids),
            "fffd_corruption_hits": fffd_hits,
            "nan_null_drift_hits": nan_hits,
            "invalid_bool_hits": invalid_bool_hits,
            "total_cell_diffs_vs_canonical": total_cell_diffs,
            "devanagari_diffs": dev_diffs,
            "passed": src_ok,
        }
        if not src_ok:
            c1["passed"] = False
            record_bug(
                "1_canonical_parity",
                "high",
                f"Parity mismatch in {sname}: rows={len(rows)}, dups={dup_count}, missing={len(missing_ids)}, extra={len(extra_ids)}, fffd={fffd_hits}, nan={nan_hits}, cell_diffs={total_cell_diffs}",
                cell_diffs[:10] if cell_diffs else None,
            )

    # Check xlsx summary & jurisdictions sheets vs sqlite summary & jurisdictions tables
    xlsx_sum_norm = sorted([(r["family"], r["kind"], r["basis"], int(r["faults"])) for r in xlsx_summary_rows])
    sql_sum_norm = sorted([(r["family"], r["kind"], r["basis"], int(r["faults"])) for r in sqlite_summary_rows])
    sum_sheet_match = xlsx_sum_norm == sql_sum_norm
    c1["details"]["xlsx_vs_sqlite_summary_match"] = sum_sheet_match
    c1["details"]["sqlite_summary_rows"] = len(sqlite_summary_rows)
    if not sum_sheet_match:
        c1["passed"] = False
        record_bug("1_canonical_parity", "high", "xlsx summary sheet != sqlite summary table")

    def norm_jur_row(r: Dict[str, Any]) -> Tuple:
        return tuple(str(r.get(k, "") if r.get(k) is not None else "") for k in sorted(r.keys()))

    xlsx_jur_norm = sorted([norm_jur_row(r) for r in xlsx_juris_rows])
    sql_jur_norm = sorted([norm_jur_row(r) for r in sqlite_juris_rows])
    jur_sheet_match = xlsx_jur_norm == sql_jur_norm
    c1["details"]["xlsx_vs_sqlite_jurisdictions_match"] = jur_sheet_match
    c1["details"]["sqlite_jurisdictions_rows"] = len(sqlite_juris_rows)
    if not jur_sheet_match:
        c1["passed"] = False
        record_bug("1_canonical_parity", "high", "xlsx jurisdictions sheet != sqlite jurisdictions table")

    c1["duration_sec"] = round(time.time() - c1_t0, 2)
    report["checks"]["1_canonical_parity"] = c1

    # =========================================================================
    # CHECK 2: Exact Partition Conservation Laws
    # =========================================================================
    c2_t0 = time.time()
    c2: Dict[str, Any] = {"passed": True, "details": {}}

    # 2a. by-family/{reference,numbering,wording,logic,outdated}.{csv,jsonl}
    families = ["reference", "numbering", "wording", "logic", "outdated"]
    fam_csv_ids: Dict[str, Set[str]] = {}
    fam_jsonl_ids: Dict[str, Set[str]] = {}
    fam_counts: Dict[str, int] = {}
    for fam in families:
        c_ids = set()
        c_rows = 0
        wrong_fam = 0
        with open(REPO_ROOT / f"results/by-family/{fam}.csv", "r", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                c_rows += 1
                c_ids.add(r["id"])
                if r["family"] != fam:
                    wrong_fam += 1
        j_ids = set()
        j_rows = 0
        with open(REPO_ROOT / f"results/by-family/{fam}.jsonl", "r", encoding="utf-8") as f:
            for line in f:
                r = json.loads(line)
                j_rows += 1
                j_ids.add(r["id"])
                if r["family"] != fam:
                    wrong_fam += 1
        fam_csv_ids[fam] = c_ids
        fam_jsonl_ids[fam] = j_ids
        fam_counts[fam] = c_rows
        if c_rows != len(c_ids) or j_rows != len(j_ids) or c_ids != j_ids or wrong_fam > 0:
            c2["passed"] = False
            record_bug("2_partition_conservation", "high", f"by-family/{fam} mismatch: csv={c_rows}, jsonl={j_rows}, wrong_fam={wrong_fam}")

    union_fam_ids = set().union(*fam_csv_ids.values())
    sum_fam_counts = sum(fam_counts.values())
    fam_overlap = sum_fam_counts - len(union_fam_ids)
    fam_missing = len(canon_ids - union_fam_ids)
    fam_extra = len(union_fam_ids - canon_ids)
    c2["details"]["by_family"] = {
        "counts": fam_counts,
        "sum": sum_fam_counts,
        "overlap": fam_overlap,
        "missing": fam_missing,
        "extra": fam_extra,
    }
    if sum_fam_counts != EXPECTED_TOTAL or fam_overlap != 0 or fam_missing != 0 or fam_extra != 0:
        c2["passed"] = False
        record_bug("2_partition_conservation", "high", f"by-family partition failed: sum={sum_fam_counts}, overlap={fam_overlap}, missing={fam_missing}, extra={fam_extra}")

    # 2b. proved.*, mechanical.*, logical.*
    def load_subset_ids(stem: str) -> Tuple[Set[str], Set[str], int, int]:
        c_ids = set()
        c_n = 0
        with open(REPO_ROOT / f"results/{stem}.csv", "r", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                c_n += 1
                c_ids.add(r["id"])
        j_ids = set()
        j_n = 0
        with open(REPO_ROOT / f"results/{stem}.jsonl", "r", encoding="utf-8") as f:
            for line in f:
                j_n += 1
                j_ids.add(json.loads(line)["id"])
        return c_ids, j_ids, c_n, j_n

    proved_c, proved_j, proved_cn, proved_jn = load_subset_ids("proved")
    mech_c, mech_j, mech_cn, mech_jn = load_subset_ids("mechanical")
    logic_c, logic_j, logic_cn, logic_jn = load_subset_ids("logical")

    expected_proved = {rid for rid, r in canon_by_id.items() if r["basis"] == "proved"}
    expected_non_proved_mech = {rid for rid, r in canon_by_id.items() if r["basis"] == "mechanical"}
    expected_reading = {rid for rid, r in canon_by_id.items() if r["basis"] == "reading"}
    expected_mech_file = expected_proved | expected_non_proved_mech

    subset_checks = {
        "proved_csv_eq_jsonl": proved_c == proved_j and proved_cn == len(proved_c) and proved_jn == len(proved_j),
        "proved_eq_expected": proved_c == expected_proved,
        "proved_plus_mech_plus_reading_eq_total": (
            len(proved_c) + len(expected_non_proved_mech) + len(expected_reading) == EXPECTED_TOTAL
            and (proved_c | expected_non_proved_mech | expected_reading) == canon_ids
        ),
        "mechanical_csv_eq_jsonl": mech_c == mech_j and mech_cn == len(mech_c) and mech_jn == len(mech_j),
        "mechanical_eq_proved_plus_mechanical": mech_c == expected_mech_file,
        "logical_csv_eq_jsonl": logic_c == logic_j and logic_cn == len(logic_c) and logic_jn == len(logic_j),
        "logical_eq_by_family_logic": logic_c == fam_csv_ids["logic"],
        "counts": {
            "proved": len(proved_c),
            "non_proved_mechanical": len(expected_non_proved_mech),
            "reading": len(expected_reading),
            "mechanical_file": len(mech_c),
            "logical_file": len(logic_c),
        },
    }
    c2["details"]["subsets"] = subset_checks
    for k, v in subset_checks.items():
        if k != "counts" and not v:
            c2["passed"] = False
            record_bug("2_partition_conservation", "high", f"Subset conservation failed: {k}")

    # 2c. All 36 states and 12 regulators vs sqlite
    con = sqlite3.connect(str(REPO_ROOT / "results/faults.sqlite"))
    con.row_factory = sqlite3.Row
    cur = con.cursor()

    state_dirs = sorted([d.name for d in (REPO_ROOT / "results/states").iterdir() if d.is_dir()])
    reg_dirs = sorted([d.name for d in (REPO_ROOT / "results/regulators").iterdir() if d.is_dir()])
    c2["details"]["states_dir_count"] = len(state_dirs)
    c2["details"]["regulators_dir_count"] = len(reg_dirs)
    if len(state_dirs) != 36:
        c2["passed"] = False
        record_bug("2_partition_conservation", "high", f"Expected 36 state dirs, found {len(state_dirs)}")
    if len(reg_dirs) != 12:
        c2["passed"] = False
        record_bug("2_partition_conservation", "high", f"Expected 12 regulator dirs, found {len(reg_dirs)}")

    state_mismatches = []
    total_state_rows = 0
    all_state_ids: Set[str] = set()
    for code in state_dirs:
        sdir = REPO_ROOT / "results/states" / code
        sum_j = json.loads((sdir / "summary.json").read_text(encoding="utf-8"))
        csv_rows = []
        with open(sdir / "faults.csv", "r", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                csv_rows.append(normalize_row(r))
        total_state_rows += len(csv_rows)
        all_state_ids.update(r["id"] for r in csv_rows)

        # Query sqlite by corpus='state' AND jurisdiction_code=code.upper()
        cur.execute(
            "SELECT * FROM faults WHERE corpus = 'state' AND UPPER(jurisdiction_code) = ?",
            (code.upper(),),
        )
        sql_rows = [normalize_row(dict(r)) for r in cur.fetchall()]
        csv_map = {r["id"]: r for r in csv_rows}
        sql_map = {r["id"]: r for r in sql_rows}

        if len(csv_rows) != len(csv_map) or csv_map != sql_map:
            state_mismatches.append({"state": code, "reason": "faults.csv != sqlite", "csv": len(csv_rows), "sqlite": len(sql_rows)})

        # Verify summary.json counts against sql_rows
        kind_c = Counter(r["kind"] for r in sql_rows)
        basis_c = Counter(r["basis"] for r in sql_rows)
        fam_c = Counter(r["family"] for r in sql_rows)
        if (
            sum_j.get("faults") != len(sql_rows)
            or sum_j.get("proved") != basis_c["proved"]
            or sum_j.get("mechanical") != basis_c["mechanical"]
            or sum_j.get("reading") != basis_c["reading"]
            or sum_j.get("reference") != fam_c["reference"]
            or sum_j.get("numbering") != fam_c["numbering"]
            or sum_j.get("wording") != fam_c["wording"]
            or sum_j.get("logic") != fam_c["logic"]
            or sum_j.get("outdated") != fam_c["outdated"]
            or sum_j.get("by_kind", {}) != dict(kind_c)
        ):
            state_mismatches.append({"state": code, "reason": "summary.json != sqlite aggregates"})

    reg_mismatches = []
    total_reg_rows = 0
    all_reg_ids: Set[str] = set()
    for slug in reg_dirs:
        rdir = REPO_ROOT / "results/regulators" / slug
        sum_j = json.loads((rdir / "summary.json").read_text(encoding="utf-8"))
        csv_rows = []
        with open(rdir / "faults.csv", "r", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                csv_rows.append(normalize_row(r))
        total_reg_rows += len(csv_rows)
        all_reg_ids.update(r["id"] for r in csv_rows)

        cur.execute(
            "SELECT * FROM faults WHERE corpus = 'regulator' AND jurisdiction = ?",
            (slug,),
        )
        sql_rows = [normalize_row(dict(r)) for r in cur.fetchall()]
        csv_map = {r["id"]: r for r in csv_rows}
        sql_map = {r["id"]: r for r in sql_rows}

        if len(csv_rows) != len(csv_map) or csv_map != sql_map:
            reg_mismatches.append({"regulator": slug, "reason": "faults.csv != sqlite", "csv": len(csv_rows), "sqlite": len(sql_rows)})

        kind_c = Counter(r["kind"] for r in sql_rows)
        basis_c = Counter(r["basis"] for r in sql_rows)
        fam_c = Counter(r["family"] for r in sql_rows)
        if (
            sum_j.get("faults") != len(sql_rows)
            or sum_j.get("proved") != basis_c["proved"]
            or sum_j.get("mechanical") != basis_c["mechanical"]
            or sum_j.get("reading") != basis_c["reading"]
            or sum_j.get("reference") != fam_c["reference"]
            or sum_j.get("numbering") != fam_c["numbering"]
            or sum_j.get("wording") != fam_c["wording"]
            or sum_j.get("logic") != fam_c["logic"]
            or sum_j.get("outdated") != fam_c["outdated"]
            or sum_j.get("by_kind", {}) != dict(kind_c)
        ):
            reg_mismatches.append({"regulator": slug, "reason": "summary.json != sqlite aggregates"})

    cur.execute("SELECT COUNT(*) FROM faults WHERE corpus = 'state'")
    sql_state_total = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM faults WHERE corpus = 'regulator'")
    sql_reg_total = cur.fetchone()[0]
    con.close()

    c2["details"]["states_reconciliation"] = {
        "total_rows_across_36_states": total_state_rows,
        "unique_ids": len(all_state_ids),
        "sqlite_state_total": sql_state_total,
        "mismatches": state_mismatches,
    }
    c2["details"]["regulators_reconciliation"] = {
        "total_rows_across_12_regulators": total_reg_rows,
        "unique_ids": len(all_reg_ids),
        "sqlite_regulator_total": sql_reg_total,
        "mismatches": reg_mismatches,
    }
    if state_mismatches or total_state_rows != sql_state_total or len(all_state_ids) != sql_state_total:
        c2["passed"] = False
        record_bug("2_partition_conservation", "high", f"State files mismatch sqlite: {len(state_mismatches)} states", state_mismatches[:5])
    if reg_mismatches or total_reg_rows != sql_reg_total or len(all_reg_ids) != sql_reg_total:
        c2["passed"] = False
        record_bug("2_partition_conservation", "high", f"Regulator files mismatch sqlite: {len(reg_mismatches)} regulators", reg_mismatches[:5])

    # 2d. Reconcile results/summary.json, results/summary.csv, data/summary.json, results/jurisdictions.csv
    res_summary = json.loads((REPO_ROOT / "results/summary.json").read_text(encoding="utf-8"))
    data_summary = json.loads((REPO_ROOT / "data/summary.json").read_text(encoding="utf-8"))

    actual_basis = dict(Counter(r["basis"] for r in canon_by_id.values()))
    actual_family = dict(Counter(r["family"] for r in canon_by_id.values()))
    actual_kind = dict(Counter(r["kind"] for r in canon_by_id.values()))
    actual_corpus = dict(Counter(r["corpus"] for r in canon_by_id.values()))
    actual_ev = dict(Counter(r["evidence_kind"] for r in canon_by_id.values()))
    actual_fkb = Counter((r["family"], r["kind"], r["basis"]) for r in canon_by_id.values())
    actual_in_force = sum(1 for r in canon_by_id.values() if r["in_force"] == "True")
    actual_featured = sum(1 for r in canon_by_id.values() if r["featured"] == "True")

    summary_mismatches = []
    if res_summary.get("faults") != EXPECTED_TOTAL:
        summary_mismatches.append("results/summary.json faults != 21766")
    if data_summary.get("total_faults") != EXPECTED_TOTAL:
        summary_mismatches.append("data/summary.json total_faults != 21766")
    for field, expected in [
        ("by_basis", actual_basis),
        ("by_family", actual_family),
        ("by_kind", actual_kind),
        ("by_corpus", actual_corpus),
        ("by_evidence_kind", actual_ev),
    ]:
        if res_summary.get(field) != expected:
            summary_mismatches.append(f"results/summary.json {field} mismatch")
        if data_summary.get(field) != expected:
            summary_mismatches.append(f"data/summary.json {field} mismatch")
    if res_summary.get("in_force") != actual_in_force:
        summary_mismatches.append("results/summary.json in_force mismatch")
    if res_summary.get("featured_count") != actual_featured or data_summary.get("featured_count") != actual_featured:
        summary_mismatches.append("featured_count mismatch")

    # results/summary.csv
    sum_csv_fkb = {}
    with open(REPO_ROOT / "results/summary.csv", "r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            sum_csv_fkb[(r["family"], r["kind"], r["basis"])] = int(r["faults"])
    if sum_csv_fkb != dict(actual_fkb):
        summary_mismatches.append("results/summary.csv != actual (family,kind,basis) counts")

    # results/jurisdictions.csv
    jur_totals = Counter()
    jur_row_count = 0
    with open(REPO_ROOT / "results/jurisdictions.csv", "r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            jur_row_count += 1
            f_cnt = int(r["faults"])
            p_cnt = int(r["proved"])
            m_cnt = int(r["mechanical"])
            rd_cnt = int(r["reading"])
            ref_cnt = int(r["reference"])
            num_cnt = int(r["numbering"])
            w_cnt = int(r["wording"])
            l_cnt = int(r["logic"])
            o_cnt = int(r["outdated"])
            if p_cnt + m_cnt + rd_cnt != f_cnt:
                summary_mismatches.append(f"jurisdictions.csv basis sum != faults for {r['code']}")
            if ref_cnt + num_cnt + w_cnt + l_cnt + o_cnt != f_cnt:
                summary_mismatches.append(f"jurisdictions.csv family sum != faults for {r['code']}")
            for k in ["faults", "proved", "mechanical", "reading", "reference", "numbering", "wording", "logic", "outdated"]:
                jur_totals[k] += int(r[k])

    if jur_totals["faults"] != EXPECTED_TOTAL:
        summary_mismatches.append(f"jurisdictions.csv total faults={jur_totals['faults']} != {EXPECTED_TOTAL}")
    if jur_totals["proved"] != actual_basis["proved"] or jur_totals["mechanical"] != actual_basis["mechanical"] or jur_totals["reading"] != actual_basis["reading"]:
        summary_mismatches.append("jurisdictions.csv basis totals mismatch")
    for fam in families:
        if jur_totals[fam] != actual_family[fam]:
            summary_mismatches.append(f"jurisdictions.csv {fam} total mismatch")

    c2["details"]["summary_reconciliation"] = {
        "jurisdictions_csv_rows": jur_row_count,
        "jurisdictions_totals": dict(jur_totals),
        "mismatches": summary_mismatches,
    }
    if summary_mismatches:
        c2["passed"] = False
        record_bug("2_partition_conservation", "high", f"Summary reconciliation errors: {summary_mismatches}")

    c2["duration_sec"] = round(time.time() - c2_t0, 2)
    report["checks"]["2_partition_conservation"] = c2

    # =========================================================================
    # CHECK 3: 100% Lean Declaration Link Check
    # =========================================================================
    c3_t0 = time.time()
    c3: Dict[str, Any] = {"passed": True, "details": {}}

    by_file: Dict[str, List[Tuple[str, str]]] = defaultdict(list)
    seen_decls: Set[str] = set()
    dup_decls: List[str] = []
    empty_links = 0

    for r in data_jsonl_rows:
        ld = (r.get("lean_decl") or "").strip()
        lf = (r.get("lean_file") or "").strip()
        if not ld or not lf:
            empty_links += 1
            continue
        if ld in seen_decls:
            dup_decls.append(ld)
        seen_decls.add(ld)
        by_file[lf].append((r["id"], ld))

    missing_files: List[str] = []
    missing_decls: List[Dict[str, str]] = []
    non_def_decls: List[Dict[str, str]] = []
    def_re = re.compile(
        r"^\s*(?:(?:private|protected|noncomputable|partial)\s+)*(def|theorem|abbrev)\s+([A-Za-z0-9_'.]+)\b",
        re.M,
    )

    checked_pairs = 0
    individual_def_count = 0
    list_element_def_count = 0
    for lf, items in by_file.items():
        fpath = REPO_ROOT / lf
        if not fpath.is_file():
            missing_files.append(lf)
            continue
        txt = fpath.read_text(encoding="utf-8")
        # Map short name -> keyword
        found_defs: Dict[str, str] = {}
        for m in def_re.finditer(txt):
            kw, name = m.group(1), m.group(2)
            found_defs[name] = kw
            if "." in name:
                found_defs[name.rsplit(".", 1)[-1]] = kw

        for rid, ld in items:
            checked_pairs += 1
            if "[" in ld and ld.endswith("]"):
                base_decl, elem_id = ld[:-1].split("[", 1)
                short_base = base_decl.rsplit(".", 1)[-1]
                kw = found_defs.get(base_decl) or found_defs.get(short_base)
                has_elem = f'id := "{elem_id}"' in txt
                if kw is None or not has_elem:
                    missing_decls.append({"id": rid, "lean_decl": ld, "lean_file": lf, "has_base_def": kw is not None, "has_elem_id": has_elem})
                else:
                    list_element_def_count += 1
                    if kw != "def":
                        non_def_decls.append({"id": rid, "lean_decl": ld, "lean_file": lf, "keyword": kw})
            else:
                short_name = ld.rsplit(".", 1)[-1]
                kw = found_defs.get(ld) or found_defs.get(short_name)
                if kw is None:
                    missing_decls.append({"id": rid, "lean_decl": ld, "lean_file": lf})
                else:
                    individual_def_count += 1
                    if kw != "def":
                        non_def_decls.append({"id": rid, "lean_decl": ld, "lean_file": lf, "keyword": kw})

    c3["details"] = {
        "unique_lean_files_referenced": len(by_file),
        "checked_pairs": checked_pairs,
        "individual_def_count": individual_def_count,
        "list_element_def_count": list_element_def_count,
        "empty_links": empty_links,
        "duplicate_lean_decls": len(dup_decls),
        "missing_files_count": len(missing_files),
        "missing_decls_count": len(missing_decls),
        "non_def_decls_count": len(non_def_decls),
        "sample_missing_decls": missing_decls[:10],
        "sample_non_def_decls": non_def_decls[:10],
    }
    if empty_links > 0 or dup_decls or missing_files or missing_decls:
        c3["passed"] = False
        record_bug(
            "3_lean_decl_links",
            "critical",
            f"Lean link check failed: empty={empty_links}, dup={len(dup_decls)}, missing_files={len(missing_files)}, missing_decls={len(missing_decls)}",
            {"missing_files": missing_files[:5], "missing_decls": missing_decls[:5]},
        )
    if non_def_decls:
        # Note whether any are theorem/abbrev instead of def
        record_bug(
            "3_lean_decl_links",
            "info",
            f"{len(non_def_decls)} declarations use non-'def' keyword (e.g. theorem/abbrev)",
            non_def_decls[:5],
        )

    c3["duration_sec"] = round(time.time() - c3_t0, 2)
    report["checks"]["3_lean_decl_links"] = c3

    # =========================================================================
    # CHECK 4: Offline Explorer Integrity (results/index.html)
    # =========================================================================
    c4_t0 = time.time()
    c4: Dict[str, Any] = {"passed": True, "details": {}}

    html_path = REPO_ROOT / "results/index.html"
    html_text = html_path.read_text(encoding="utf-8")

    # Find all <script ...>...</script> tags
    open_scripts = len(re.findall(r"<script\b", html_text, re.I))
    close_scripts = len(re.findall(r"</script>", html_text, re.I))
    c4["details"]["open_script_tags"] = open_scripts
    c4["details"]["close_script_tags"] = close_scripts
    if open_scripts != close_scripts or open_scripts != 2:
        c4["passed"] = False
        record_bug("4_offline_explorer", "high", f"Unexpected script tag balance in results/index.html: open={open_scripts}, close={close_scripts}")

    # Validate embedded JSON and JS via Node.js
    node_script = r"""
const fs = require('fs');
const vm = require('vm');
const html = fs.readFileSync(process.argv[1], 'utf8');
const re = /<script([^>]*)>([\s\S]*?)<\/script>/gi;
const scripts = [];
let m;
while ((m = re.exec(html)) !== null) {
    scripts.push({ attrs: m[1], body: m[2] });
}
const out = {
    scriptCount: scripts.length,
    jsonValid: false,
    jsSyntaxValid: false,
    rowCount: 0,
    uniqueIds: 0,
    oobErrors: 0,
    brokenScriptEscapes: 0,
    error: null,
};
try {
    if (scripts.length < 2) throw new Error('Expected at least 2 script tags');
    // Check for raw </script inside JSON or JS
    for (const s of scripts) {
        if (/<\/script/i.test(s.body)) out.brokenScriptEscapes++;
    }
    const data = JSON.parse(scripts[0].body);
    out.jsonValid = true;
    const rows = data.r || [];
    out.rowCount = rows.length;
    const ids = new Set();
    for (const r of rows) {
        // r[0]=id, r[1]=F, r[2]=K, r[3]=B, r[4]=C, r[5]=J/JL, r[13]=E
        ids.add(r[0]);
        if (typeof r[1] !== 'number' || r[1] < 0 || r[1] >= data.f.length) out.oobErrors++;
        if (typeof r[2] !== 'number' || r[2] < 0 || r[2] >= data.k.length) out.oobErrors++;
        if (typeof r[3] !== 'number' || r[3] < 0 || r[3] >= data.b.length) out.oobErrors++;
        if (typeof r[4] !== 'number' || r[4] < 0 || r[4] >= data.c.length) out.oobErrors++;
        if (typeof r[5] !== 'number' || r[5] < 0 || r[5] >= data.j.length || r[5] >= data.jl.length) out.oobErrors++;
        if (typeof r[13] !== 'number' || r[13] < 0 || r[13] >= data.e.length) out.oobErrors++;
    }
    out.uniqueIds = ids.size;
    // Syntax check JS script using vm.Script
    new vm.Script(scripts[1].body, { filename: 'index.html#script1' });
    out.jsSyntaxValid = true;
} catch (e) {
    out.error = String(e && e.stack ? e.stack : e);
}
console.log(JSON.stringify(out));
"""
    proc = subprocess.run(
        ["node", "-e", node_script, str(html_path)],
        capture_output=True,
        text=True,
        timeout=30,
    )
    if proc.returncode != 0:
        c4["passed"] = False
        c4["details"]["node_error"] = proc.stderr
        record_bug("4_offline_explorer", "critical", f"Node validation crashed: {proc.stderr[:300]}")
    else:
        node_out = json.loads(proc.stdout)
        c4["details"]["node_validation"] = node_out
        if (
            not node_out.get("jsonValid")
            or not node_out.get("jsSyntaxValid")
            or node_out.get("rowCount") != EXPECTED_TOTAL
            or node_out.get("uniqueIds") != EXPECTED_TOTAL
            or node_out.get("oobErrors", 1) != 0
            or node_out.get("brokenScriptEscapes", 1) != 0
            or node_out.get("error") is not None
        ):
            c4["passed"] = False
            record_bug("4_offline_explorer", "high", f"results/index.html validation failed", node_out)

    c4["duration_sec"] = round(time.time() - c4_t0, 2)
    report["checks"]["4_offline_explorer"] = c4

    # =========================================================================
    # CHECK 5: Visualisations Integrity (visualisations/*.png)
    # =========================================================================
    c5_t0 = time.time()
    c5: Dict[str, Any] = {"passed": True, "images": {}}
    expected_pngs = [
        "basic-structure-timeline.png",
        "india-coverage-breakdown.png",
        "readme-results.png",
        "repealed-code-ripple.png",
    ]
    png_magic = b"\x89PNG\r\n\x1a\n"
    for fname in expected_pngs:
        p = REPO_ROOT / "visualisations" / fname
        info: Dict[str, Any] = {"exists": p.is_file()}
        if not p.is_file():
            c5["passed"] = False
            record_bug("5_visualisations", "high", f"Missing visualisation: {fname}")
            c5["images"][fname] = info
            continue
        raw_head = p.read_bytes()[:8]
        info["size_bytes"] = p.stat().st_size
        info["valid_png_header"] = raw_head == png_magic
        try:
            with Image.open(p) as im:
                im.verify()
            with Image.open(p) as im:
                im.load()
                w, h = im.size
                info["width"] = w
                info["height"] = h
                info["mode"] = im.mode
                info["passed"] = info["valid_png_header"] and w >= 1500 and h > 0
        except Exception as e:
            info["error"] = str(e)
            info["passed"] = False

        if not info.get("passed"):
            c5["passed"] = False
            record_bug("5_visualisations", "high", f"Visualisation failed check: {fname}", info)
        c5["images"][fname] = info

    c5["duration_sec"] = round(time.time() - c5_t0, 2)
    report["checks"]["5_visualisations"] = c5

    # =========================================================================
    # CHECK 6: Parliamentary Bill Linter Adversarial Fuzz Suite
    # =========================================================================
    c6_t0 = time.time()
    c6: Dict[str, Any] = {"passed": True, "cases": {}}
    linter_py = str(REPO_ROOT / "tools/lint_bill.py")

    def run_linter(bill_path: Path, expect_success: bool = True, timeout_sec: int = 30) -> Dict[str, Any]:
        with tempfile.TemporaryDirectory() as td:
            json_out = Path(td) / "report.json"
            md_out = Path(td) / "report.md"
            t_start = time.time()
            try:
                proc = subprocess.run(
                    [sys.executable, linter_py, str(bill_path), "--json-out", str(json_out), "--md-out", str(md_out)],
                    cwd=str(REPO_ROOT),
                    capture_output=True,
                    text=True,
                    timeout=timeout_sec,
                )
                elapsed = round(time.time() - t_start, 2)
                has_tb = "Traceback (most recent call last):" in (proc.stderr + proc.stdout)
                parsed_json = None
                if json_out.is_file():
                    parsed_json = json.loads(json_out.read_text(encoding="utf-8"))
                md_text = md_out.read_text(encoding="utf-8") if md_out.is_file() else ""
                return {
                    "returncode": proc.returncode,
                    "elapsed_sec": elapsed,
                    "has_traceback": has_tb,
                    "stdout_tail": proc.stdout[-300:],
                    "stderr_tail": proc.stderr[-300:],
                    "json_report": parsed_json,
                    "md_len": len(md_text),
                    "md_text": md_text,
                }
            except subprocess.TimeoutExpired:
                return {"returncode": -1, "timeout": True, "elapsed_sec": timeout_sec, "has_traceback": False}

    # 6a. Draft bill -> must catch 9 faults
    r_draft = run_linter(REPO_ROOT / "examples/bills/digital_evidence_amendment_bill_2026_draft.json")
    draft_faults = len((r_draft.get("json_report") or {}).get("faults", []))
    draft_ok = r_draft["returncode"] == 0 and not r_draft["has_traceback"] and draft_faults == 9
    c6["cases"]["draft_bill_2026"] = {
        "returncode": r_draft["returncode"],
        "faults_caught": draft_faults,
        "expected": 9,
        "elapsed_sec": r_draft["elapsed_sec"],
        "passed": draft_ok,
    }
    if not draft_ok:
        c6["passed"] = False
        record_bug("6_bill_linter", "critical", f"Draft bill expected 9 faults, got {draft_faults} (rc={r_draft['returncode']})")

    # 6b. Revised bill -> must catch 0 faults
    r_rev = run_linter(REPO_ROOT / "examples/bills/digital_evidence_amendment_bill_2026_revised.json")
    rev_faults = len((r_rev.get("json_report") or {}).get("faults", []))
    rev_ok = r_rev["returncode"] == 0 and not r_rev["has_traceback"] and rev_faults == 0
    c6["cases"]["revised_bill_2026"] = {
        "returncode": r_rev["returncode"],
        "faults_caught": rev_faults,
        "expected": 0,
        "elapsed_sec": r_rev["elapsed_sec"],
        "passed": rev_ok,
    }
    if not rev_ok:
        c6["passed"] = False
        record_bug("6_bill_linter", "critical", f"Revised bill expected 0 faults, got {rev_faults} (rc={r_rev['returncode']})")

    # 6c. Fuzz cases in temporary directory
    with tempfile.TemporaryDirectory() as fuzz_dir:
        fdir = Path(fuzz_dir)

        # Fuzz 1: Empty bill ({} and empty clauses)
        p_empty = fdir / "empty_bill.json"
        p_empty.write_text(json.dumps({"title": "Empty Bill", "clauses": []}), encoding="utf-8")
        res_empty = run_linter(p_empty)
        empty_ok = res_empty["returncode"] == 0 and not res_empty["has_traceback"]
        c6["cases"]["fuzz_empty_bill"] = {
            "returncode": res_empty["returncode"],
            "has_traceback": res_empty["has_traceback"],
            "faults_caught": len((res_empty.get("json_report") or {}).get("faults", [])),
            "elapsed_sec": res_empty["elapsed_sec"],
            "passed": empty_ok,
        }
        if not empty_ok:
            c6["passed"] = False
            record_bug("6_bill_linter", "high", "Linter crashed on empty bill", res_empty["stderr_tail"])

        # Fuzz 1b: Completely empty JSON object {}
        p_empty_obj = fdir / "empty_obj.json"
        p_empty_obj.write_text("{}", encoding="utf-8")
        res_empty_obj = run_linter(p_empty_obj)
        empty_obj_ok = not res_empty_obj["has_traceback"]
        c6["cases"]["fuzz_empty_json_object"] = {
            "returncode": res_empty_obj["returncode"],
            "has_traceback": res_empty_obj["has_traceback"],
            "elapsed_sec": res_empty_obj["elapsed_sec"],
            "passed": empty_obj_ok,
        }
        if not empty_obj_ok:
            c6["passed"] = False
            record_bug("6_bill_linter", "medium", "Linter threw unhandled traceback on {} JSON", res_empty_obj["stderr_tail"])

        # Fuzz 2: Hindi/Devanagari Unicode text
        p_hindi = fdir / "hindi_bill.json"
        p_hindi.write_text(
            json.dumps(
                {
                    "title": "भारतीय साक्ष्य (संशोधन) विधेयक, 2026",
                    "bill_number": "Bill No. 101 of 2026",
                    "clauses": [
                        {
                            "number": "1",
                            "heading": "संक्षिप्त नाम और प्रारंभ",
                            "text": "इस अधिनियम का संक्षिप्त नाम भारतीय साक्ष्य (संशोधन) अधिनियम, 2026 है। यह संपूर्ण भारत में लागू होगा।",
                        },
                        {
                            "number": "2",
                            "heading": "दंड प्रावधान",
                            "text": "इस धारा के उल्लंघन के लिए Indian Penal Code, 1860 की धारा 420 के अंतर्गत दंड दिया जाएगा।",
                        },
                    ],
                },
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        res_hindi = run_linter(p_hindi)
        hindi_faults = len((res_hindi.get("json_report") or {}).get("faults", []))
        hindi_ok = res_hindi["returncode"] == 0 and not res_hindi["has_traceback"] and hindi_faults >= 1
        c6["cases"]["fuzz_hindi_unicode"] = {
            "returncode": res_hindi["returncode"],
            "has_traceback": res_hindi["has_traceback"],
            "faults_caught": hindi_faults,
            "elapsed_sec": res_hindi["elapsed_sec"],
            "passed": hindi_ok,
        }
        if not hindi_ok:
            c6["passed"] = False
            record_bug("6_bill_linter", "high", "Linter failed on Hindi/Devanagari Unicode bill", res_hindi["stderr_tail"])

        # Fuzz 3: XSS payload <script>alert(1)</script>
        p_xss = fdir / "xss_bill.json"
        p_xss.write_text(
            json.dumps(
                {
                    "title": "Test <script>alert(1)</script> Bill, 2026",
                    "clauses": [
                        {
                            "number": "1",
                            "heading": "<img src=x onerror=alert(1)>",
                            "text": "Any person violating <script>alert(1)</script> shall be punished under section 302 of the Indian Penal Code, 1860.",
                        }
                    ],
                }
            ),
            encoding="utf-8",
        )
        res_xss = run_linter(p_xss)
        xss_ok = res_xss["returncode"] == 0 and not res_xss["has_traceback"]
        c6["cases"]["fuzz_xss_payload"] = {
            "returncode": res_xss["returncode"],
            "has_traceback": res_xss["has_traceback"],
            "faults_caught": len((res_xss.get("json_report") or {}).get("faults", [])),
            "elapsed_sec": res_xss["elapsed_sec"],
            "passed": xss_ok,
        }
        if not xss_ok:
            c6["passed"] = False
            record_bug("6_bill_linter", "high", "Linter crashed on XSS payload", res_xss["stderr_tail"])

        # Fuzz 4: Deeply nested parens ((((((a)))))
        p_parens = fdir / "nested_parens_bill.json"
        p_parens.write_text(
            json.dumps(
                {
                    "title": "Deeply Nested Parens Bill, 2026",
                    "clauses": [
                        {
                            "number": "1",
                            "heading": "Unbalanced nested parens",
                            "text": "Provided that ((((((a))))) and also " + "(" * 50 + "x" + ")" * 49 + " shall apply.",
                        }
                    ],
                }
            ),
            encoding="utf-8",
        )
        res_parens = run_linter(p_parens, timeout_sec=15)
        parens_ok = res_parens["returncode"] == 0 and not res_parens["has_traceback"] and not res_parens.get("timeout")
        c6["cases"]["fuzz_nested_parens"] = {
            "returncode": res_parens["returncode"],
            "has_traceback": res_parens["has_traceback"],
            "faults_caught": len((res_parens.get("json_report") or {}).get("faults", [])),
            "elapsed_sec": res_parens["elapsed_sec"],
            "passed": parens_ok,
        }
        if not parens_ok:
            c6["passed"] = False
            record_bug("6_bill_linter", "high", "Linter failed/timed out on deeply nested parens", res_parens.get("stderr_tail"))

        # Fuzz 5: 500-clause stress bill
        p_stress = fdir / "stress_500_bill.json"
        stress_clauses = [
            {
                "number": str(i),
                "heading": f"Clause {i} Heading",
                "text": f"For the purposes of clause {i}, the Central Government may by notification make rules consistent with this Act.",
            }
            for i in range(1, 501)
        ]
        p_stress.write_text(json.dumps({"title": "Stress Test 500-Clause Bill, 2026", "clauses": stress_clauses}), encoding="utf-8")
        res_stress = run_linter(p_stress, timeout_sec=30)
        stress_ok = res_stress["returncode"] == 0 and not res_stress["has_traceback"] and not res_stress.get("timeout")
        c6["cases"]["fuzz_500_clause_stress"] = {
            "returncode": res_stress["returncode"],
            "has_traceback": res_stress["has_traceback"],
            "faults_caught": len((res_stress.get("json_report") or {}).get("faults", [])),
            "elapsed_sec": res_stress["elapsed_sec"],
            "passed": stress_ok,
        }
        if not stress_ok:
            c6["passed"] = False
            record_bug("6_bill_linter", "high", "Linter failed/timed out on 500-clause stress bill", res_stress.get("stderr_tail"))

        # Fuzz 6: Malformed JSON -> must fail gracefully WITHOUT unhandled Python traceback
        p_malformed = fdir / "malformed.json"
        p_malformed.write_text('{"title": "Broken Bill", "clauses": [ {"number": "1"', encoding="utf-8")
        res_mal = run_linter(p_malformed)
        mal_ok = res_mal["returncode"] != 0 and not res_mal["has_traceback"]
        c6["cases"]["fuzz_malformed_json"] = {
            "returncode": res_mal["returncode"],
            "has_traceback": res_mal["has_traceback"],
            "stderr_tail": res_mal["stderr_tail"],
            "elapsed_sec": res_mal["elapsed_sec"],
            "passed": mal_ok,
        }
        if not mal_ok:
            c6["passed"] = False
            record_bug(
                "6_bill_linter",
                "medium",
                f"Malformed JSON did not fail gracefully (rc={res_mal['returncode']}, has_traceback={res_mal['has_traceback']})",
                res_mal["stderr_tail"],
            )

    c6["duration_sec"] = round(time.time() - c6_t0, 2)
    report["checks"]["6_bill_linter"] = c6

    # =========================================================================
    # CHECK 7: GitHub Size & Cleanliness Check
    # =========================================================================
    c7_t0 = time.time()
    c7: Dict[str, Any] = {"passed": True, "details": {}}

    git_proc = subprocess.run(
        ["git", "ls-files", "-z"],
        cwd=str(REPO_ROOT),
        capture_output=True,
        check=True,
    )
    tracked_files = [p.decode("utf-8", errors="surrogateescape") for p in git_proc.stdout.split(b"\x00") if p]
    limit_bytes = 50 * 1024 * 1024
    oversized: List[Dict[str, Any]] = []
    forbidden_tracked: List[str] = []
    largest: List[Tuple[int, str]] = []

    for rel in tracked_files:
        if rel.endswith(".olean") or rel.startswith("build/") or "/build/" in rel or rel.startswith(".lake/") or "/.lake/" in rel:
            forbidden_tracked.append(rel)
        fp = REPO_ROOT / rel
        if fp.is_file():
            sz = fp.stat().st_size
            largest.append((sz, rel))
            if sz > limit_bytes:
                oversized.append({"file": rel, "size_mb": round(sz / (1024 * 1024), 2)})

    largest.sort(reverse=True)
    c7["details"] = {
        "total_tracked_files": len(tracked_files),
        "oversized_gt_50mb": oversized,
        "forbidden_olean_build_lake": forbidden_tracked,
        "top_5_largest_tracked": [{"file": f, "size_mb": round(s / (1024 * 1024), 2)} for s, f in largest[:5]],
    }
    if oversized or forbidden_tracked:
        c7["passed"] = False
        record_bug(
            "7_github_cleanliness",
            "critical",
            f"Git cleanliness violation: oversized={len(oversized)}, forbidden={len(forbidden_tracked)}",
            {"oversized": oversized, "forbidden": forbidden_tracked[:10]},
        )

    c7["duration_sec"] = round(time.time() - c7_t0, 2)
    report["checks"]["7_github_cleanliness"] = c7

    # =========================================================================
    # Summary
    # =========================================================================
    passed_checks = [k for k, v in report["checks"].items() if v["passed"]]
    failed_checks = [k for k, v in report["checks"].items() if not v["passed"]]
    report["summary"] = {
        "all_passed": len(failed_checks) == 0,
        "passed_count": len(passed_checks),
        "failed_count": len(failed_checks),
        "passed_checks": passed_checks,
        "failed_checks": failed_checks,
        "bugs_count": len(report["bugs_found"]),
        "total_duration_sec": round(time.time() - t0, 2),
    }

    RESULTS_JSON_PATH.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return report


class FormatsIntegrityTest(unittest.TestCase):
    report: Dict[str, Any] = {}

    @classmethod
    def setUpClass(cls) -> None:
        cls.report = run_all_checks()

    def test_1_canonical_parity(self) -> None:
        self.assertTrue(self.report["checks"]["1_canonical_parity"]["passed"], self.report["checks"]["1_canonical_parity"])

    def test_2_partition_conservation(self) -> None:
        self.assertTrue(self.report["checks"]["2_partition_conservation"]["passed"], self.report["checks"]["2_partition_conservation"])

    def test_3_lean_decl_links(self) -> None:
        self.assertTrue(self.report["checks"]["3_lean_decl_links"]["passed"], self.report["checks"]["3_lean_decl_links"])

    def test_4_offline_explorer(self) -> None:
        self.assertTrue(self.report["checks"]["4_offline_explorer"]["passed"], self.report["checks"]["4_offline_explorer"])

    def test_5_visualisations(self) -> None:
        self.assertTrue(self.report["checks"]["5_visualisations"]["passed"], self.report["checks"]["5_visualisations"])

    def test_6_bill_linter(self) -> None:
        self.assertTrue(self.report["checks"]["6_bill_linter"]["passed"], self.report["checks"]["6_bill_linter"])

    def test_7_github_cleanliness(self) -> None:
        self.assertTrue(self.report["checks"]["7_github_cleanliness"]["passed"], self.report["checks"]["7_github_cleanliness"])


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(FormatsIntegrityTest)
    runner = unittest.TextTestRunner(verbosity=2)
    res = runner.run(suite)
    sys.exit(0 if res.wasSuccessful() else 1)
