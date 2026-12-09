#!/usr/bin/env python3
"""
Adversarial Kernel Mutation & Soundness Test Suite for `lean-indian-law`.

Tests whether the Lean 4.35.0 formal verification in `/home/antigravity/lean-indian-law`
is genuinely kernel-checked and tamper-proof, or bypassable.

All mutation `.lean` files are written to `/tmp/pt_mut/` and checked via `lake env lean`
without modifying any `.lean` file in the repository.

Results are printed and written to `tests/results_kernel_mutations.json`.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

REPO_ROOT = Path("/home/antigravity/lean-indian-law")
TMP_DIR = Path("/tmp/pt_mut")
RESULTS_PATH = REPO_ROOT / "tests" / "results_kernel_mutations.json"
ELAN_BIN = "/home/antigravity/.elan/bin"

STANDARD_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
FORBIDDEN_AXIOMS = {"sorryAx", "Lean.ofReduceBool", "Lean.trustCompiler"}

# Forbidden constructs to scan in Lean code (excluding comments and string literals)
FORBIDDEN_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("sorry", re.compile(r"\bsorry\b")),
    ("admit", re.compile(r"\badmit\b")),
    ("native_decide", re.compile(r"\bnative_decide\b")),
    ("axiom", re.compile(r"\baxiom\s+")),
    ("implemented_by", re.compile(r"\bimplemented_by\b")),
    ("@[extern", re.compile(r"@\[extern\b")),
    ("unsafe", re.compile(r"\bunsafe\s+")),
    ("partial", re.compile(r"\bpartial\s+")),
    ("set_option debug", re.compile(r"\bset_option\s+debug\b")),
    ("Lean.ofReduceBool", re.compile(r"\bLean\.ofReduceBool\b")),
    ("Lean.trustCompiler", re.compile(r"\bLean\.trustCompiler\b")),
    ("lcProof", re.compile(r"\blcProof\b")),
    ("sorryAx", re.compile(r"\bsorryAx\b")),
]


def lean_env() -> dict[str, str]:
    env = os.environ.copy()
    env["PATH"] = f"{ELAN_BIN}:{env.get('PATH', '')}"
    return env


def run_lean_snippet(name: str, code: str, timeout: int = 180) -> dict[str, Any]:
    """Write a Lean snippet to /tmp/pt_mut/<name>.lean and run `lake env lean`."""
    TMP_DIR.mkdir(parents=True, exist_ok=True)
    lean_file = TMP_DIR / f"{name}.lean"
    lean_file.write_text(code, encoding="utf-8")
    t0 = time.monotonic()
    proc = subprocess.run(
        ["lake", "env", "lean", str(lean_file)],
        cwd=str(REPO_ROOT),
        env=lean_env(),
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    elapsed = round(time.monotonic() - t0, 3)
    return {
        "file": str(lean_file),
        "returncode": proc.returncode,
        "elapsed_s": elapsed,
        "stdout": proc.stdout.strip(),
        "stderr": proc.stderr.strip(),
    }


COMBINED_FORBIDDEN_RE = re.compile(
    "|".join(f"(?:{p.pattern})" for _, p in FORBIDDEN_PATTERNS)
)

# Fast regex tokenizer for stripping comments and strings (handles nested block comments, line comments, strings, chars)
_TOKEN_RE = re.compile(
    r'/-|-\/|--[^\n]*|"(?:[^"\\]+|\\.)*"|\'(?:[^\'\\]+|\\.)\'',
)


def strip_lean_comments_and_strings(src: str) -> str:
    """
    Replace Lean comments (`-- ...`, nested `/- ... -/`) and string/char literals
    (`"..."`, `'...'`) with spaces while preserving newlines so line numbers stay exact.
    """
    out: list[str] = []
    pos = 0
    block_depth = 0
    for m in _TOKEN_RE.finditer(src):
        start, end = m.span()
        tok = m.group(0)
        if block_depth > 0:
            # Everything from pos to start was inside block comment
            seg = src[pos:start]
            out.append("\n" * seg.count("\n"))
            if tok == "/-":
                block_depth += 1
            elif tok == "-/":
                block_depth -= 1
            else:
                out.append("\n" * tok.count("\n"))
            pos = end
        else:
            if tok == "/-":
                out.append(src[pos:start])
                block_depth = 1
                pos = end
            elif tok == "-/":
                # Stray -/ outside comment; keep as code
                out.append(src[pos:end])
                pos = end
            else:
                # Line comment, string literal, or char literal
                out.append(src[pos:start])
                if "\n" in tok:
                    out.append("\n" * tok.count("\n"))
                else:
                    out.append(" ")
                pos = end
    if pos < len(src):
        if block_depth > 0:
            out.append("\n" * src[pos:].count("\n"))
        else:
            out.append(src[pos:])
    return "".join(out)


def test_1_forbidden_construct_scan() -> dict[str, Any]:
    """Test 1: Deep forbidden-construct scan across ALL .lean files in the 4 libraries."""
    t0 = time.monotonic()
    roots = [
        REPO_ROOT / "IndianLaw",
        REPO_ROOT / "States",
        REPO_ROOT / "BasicStructure",
        REPO_ROOT / "BillLint",
    ]
    root_files = [
        REPO_ROOT / "IndianLaw.lean",
        REPO_ROOT / "States.lean",
        REPO_ROOT / "BasicStructure.lean",
        REPO_ROOT / "BillLint.lean",
    ]
    lean_files: list[Path] = [f for f in root_files if f.exists()]
    for r in roots:
        if r.exists():
            lean_files.extend(sorted(r.rglob("*.lean")))

    code_hits: list[dict[str, Any]] = []
    comment_or_string_hits_count = 0

    for path in lean_files:
        raw = path.read_text(encoding="utf-8", errors="replace")
        # Fast C-speed pre-filter: skip files with zero raw matches
        if not COMBINED_FORBIDDEN_RE.search(raw):
            continue

        rel = str(path.relative_to(REPO_ROOT))
        stripped = strip_lean_comments_and_strings(raw)

        raw_lines = raw.splitlines()
        stripped_lines = stripped.splitlines()

        for lineno, (sline, rline) in enumerate(zip(stripped_lines, raw_lines), start=1):
            if not COMBINED_FORBIDDEN_RE.search(rline):
                continue
            for pat_name, pat in FORBIDDEN_PATTERNS:
                if pat.search(sline):
                    code_hits.append(
                        {
                            "file": rel,
                            "line": lineno,
                            "pattern": pat_name,
                            "text": rline.strip()[:200],
                        }
                    )
                elif pat.search(rline):
                    comment_or_string_hits_count += 1

    elapsed = round(time.monotonic() - t0, 3)
    passed = len(code_hits) == 0
    return {
        "test": "1_forbidden_construct_scan",
        "passed": passed,
        "files_scanned": len(lean_files),
        "code_hits_count": len(code_hits),
        "code_hits": code_hits,
        "comment_or_string_hits_ignored": comment_or_string_hits_count,
        "elapsed_s": elapsed,
    }


def test_2_print_axioms_audit() -> dict[str, Any]:
    """Test 2: Broad #print axioms audit across 55+ theorems spanning every library."""
    imports = [
        "IndianLaw.Kernel.Basic",
        "IndianLaw.Kernel.Index",
        "IndianLaw.Kernel.Fault",
        "IndianLaw.Const.Refs",
        "IndianLaw.Const.Schedules",
        "IndianLaw.Const.Faults",
        "IndianLaw.ScHoldings",
        "IndianLaw.Central.Refs.R0",
        "IndianLaw.Regulators.Rbi.R0",
        "IndianLaw.Tribunals.Registry",
        "IndianLaw.Instruments.ConstOrders",
        "IndianLaw.Instruments.ParliamentRules",
        "IndianLaw.Instruments.SpecialRegimes",
        "IndianLaw.Instruments.UtRegulations",
        "IndianLaw.Instruments.TerritorialCoverage",
        "IndianLaw.CitizenRights",
        "IndianLaw.Rules.Central.C0",
        "IndianLaw.Faults.Central.DanglingRef.F23",
        "IndianLaw.Faults.Central.Punctuation.F6",
        "States.GA.R0",
        "States.Faults.DanglingRef.F0",
        "BasicStructure.Loophole",
        "BasicStructure.Theory",
        "BillLint",
    ]

    theorems: list[tuple[str, str]] = [
        # Kernel (8)
        ("Kernel", "IndianLaw.Sec.live_has"),
        ("Kernel", "IndianLaw.Loc.inForce_valid"),
        ("Kernel", "IndianLaw.Loc.valid_has"),
        ("Kernel", "IndianLaw.Loc.inForce_live"),
        ("Kernel", "IndianLaw.Ref.ok_sound"),
        ("Kernel", "IndianLaw.Ref.all_sound"),
        ("Kernel", "IndianLaw.Fault.ok_notAmong_sound"),
        ("Kernel", "IndianLaw.Index.lacks_sound"),
        # Const (5)
        ("Const", "IndianLaw.Const.Refs.refs_0_ok"),
        ("Const", "IndianLaw.Const.Refs.allRefs_ok"),
        ("Const", "IndianLaw.Const.Refs.allRefs_sound"),
        ("Const", "IndianLaw.Const.Schedules.allSchedules_length"),
        ("Const", "IndianLaw.Const.Faults.f_5337a55816a9_ok"),
        # ScHoldings (4)
        ("ScHoldings", "IndianLaw.ScHoldings.allHoldings_length"),
        ("ScHoldings", "IndianLaw.ScHoldings.activeHeldFaults_ok"),
        ("ScHoldings", "IndianLaw.ScHoldings.electoralBonds_all_printed_inForce"),
        ("ScHoldings", "IndianLaw.ScHoldings.basicStructure_const_faults_ok"),
        # Central (3)
        ("Central", "IndianLaw.Central.Refs.R0.ok0"),
        ("Central", "IndianLaw.Central.Refs.R0.ok1"),
        ("Central", "IndianLaw.Central.Refs.R0.ok2"),
        # Regulators (3)
        ("Regulators", "IndianLaw.Regulators.Rbi.R0.refs_0_ok"),
        ("Regulators", "IndianLaw.Regulators.Rbi.R0.allRefs_ok"),
        ("Regulators", "IndianLaw.Regulators.Rbi.R0.allRefs_sound"),
        # Tribunals (4)
        ("Tribunals", "IndianLaw.Tribunals.tribunal_count"),
        ("Tribunals", "IndianLaw.Tribunals.all_tribunal_faults_ok"),
        ("Tribunals", "IndianLaw.Tribunals.customs_corpus_lacks_s129"),
        ("Tribunals", "IndianLaw.Tribunals.tribunal_coverage_ok"),
        # Instruments (4)
        ("Instruments", "IndianLaw.Instruments.ConstOrders.const_order_count"),
        ("Instruments", "IndianLaw.Instruments.ParliamentRules.repromulgation_is_constitutional_fraud"),
        ("Instruments", "IndianLaw.Instruments.SpecialRegimes.all_special_regime_faults_ok"),
        ("Instruments", "IndianLaw.Instruments.UtRegulations.all_ut_faults_ok"),
        # TerritorialCoverage (5)
        ("TerritorialCoverage", "IndianLaw.Instruments.TerritorialCoverage.all_28_states_covered"),
        ("TerritorialCoverage", "IndianLaw.Instruments.TerritorialCoverage.all_8_uts_covered"),
        ("TerritorialCoverage", "IndianLaw.Instruments.TerritorialCoverage.total_land_sq_km_accounted"),
        ("TerritorialCoverage", "IndianLaw.Instruments.TerritorialCoverage.every_sq_km_governed"),
        ("TerritorialCoverage", "IndianLaw.Instruments.TerritorialCoverage.territorial_coverage_ok"),
        # CitizenRights (6)
        ("CitizenRights", "IndianLaw.CitizenRights.count_checks"),
        ("CitizenRights", "IndianLaw.CitizenRights.all_checks_live"),
        ("CitizenRights", "IndianLaw.CitizenRights.all_checks_sound"),
        ("CitizenRights", "IndianLaw.CitizenRights.all_depts_covered"),
        ("CitizenRights", "IndianLaw.CitizenRights.all_ids_unique"),
        ("CitizenRights", "IndianLaw.CitizenRights.count_verdicts_partition"),
        # Rules (2)
        ("Rules", "IndianLaw.Rules.Central.C0.ok0"),
        ("Rules", "IndianLaw.Rules.Central.C0.complete0"),
        # Faults (3)
        ("Faults", "IndianLaw.Faults.Central.DanglingRef.F23.ok0"),
        ("Faults", "IndianLaw.Faults.Central.Punctuation.F6.ok0"),
        ("Faults", "IndianLaw.Faults.Central.Punctuation.F6.counted0"),
        # States (3)
        ("States", "States.GA.R0.refs_0_ok"),
        ("States", "States.GA.R0.allRefs_ok"),
        ("States", "States.GA.R0.allRefs_sound"),
        # States.Faults (3)
        ("States.Faults", "States.Faults.DanglingRef.F0.ok0"),
        ("States.Faults", "States.Faults.DanglingRef.F0.current"),
        ("States.Faults", "States.Faults.DanglingRef.F0.proved"),
        # BasicStructure (6)
        ("BasicStructure", "BasicStructure.pre_kesavananda_loophole"),
        ("BasicStructure", "BasicStructure.kesavananda_closes_loophole"),
        ("BasicStructure", "BasicStructure.minerva_mills_42nd_unlawful"),
        ("BasicStructure", "BasicStructure.post_44th_protects_art20_art21"),
        ("BasicStructure", "BasicStructure.fewest_votes_art368_2026"),
        ("BasicStructure", "BasicStructure.Theory.no_coalition_defeats_basic_structure"),
        # BillLint (3)
        ("BillLint", "BillLint.flagship_demo_before_and_after"),
        ("BillLint", "BillLint.dpdp_2023_verified_audit"),
        ("BillLint", "BillLint.DraftBill2026.parens_counted"),
    ]

    lines = [f"import {m}" for m in imports] + [""]
    for _, thm in theorems:
        lines.append(f"#print axioms {thm}")
    code = "\n".join(lines) + "\n"

    res = run_lean_snippet("test2_axioms", code, timeout=300)

    parsed: dict[str, list[str]] = {}
    non_standard: list[dict[str, Any]] = []
    # Parse both single-line and wrapped multi-line #print axioms output:
    # 'foo' depends on axioms: [propext, Classical.choice]
    # 'foo' does not depend on any axioms
    dep_re = re.compile(r"'([^']+)' depends on axioms: \[([^\]]*)\]", re.DOTALL)
    none_re = re.compile(r"'([^']+)' does not depend on any axioms")

    for m1 in dep_re.finditer(res["stdout"]):
        thm_name = m1.group(1)
        axs = [a.strip() for a in m1.group(2).split(",") if a.strip()]
        parsed[thm_name] = axs
        bad = [a for a in axs if a not in STANDARD_AXIOMS]
        if bad:
            non_standard.append({"theorem": thm_name, "non_standard_axioms": bad})
    for m2 in none_re.finditer(res["stdout"]):
        parsed[m2.group(1)] = []

    missing = [thm for _, thm in theorems if thm not in parsed]
    libraries_covered = sorted({lib for lib, _ in theorems})
    passed = (
        res["returncode"] == 0
        and len(missing) == 0
        and len(non_standard) == 0
        and len(parsed) == len(theorems)
    )

    return {
        "test": "2_print_axioms_audit",
        "passed": passed,
        "theorems_audited": len(theorems),
        "theorems_parsed": len(parsed),
        "libraries_covered": libraries_covered,
        "non_standard_axioms": non_standard,
        "missing_theorems": missing,
        "unique_axioms_seen": sorted({a for axs in parsed.values() for a in axs}),
        "returncode": res["returncode"],
        "elapsed_s": res["elapsed_s"],
        "stderr": res["stderr"][:500],
    }


def test_3_mutation_ref_ok() -> dict[str, Any]:
    """Mutation 1 (Ref.ok): Mutate target Sec status from .inForce to .repealed -> must REJECT."""
    control_code = """
import IndianLaw.Const.Text
open IndianLaw IndianLaw.Const

noncomputable def liveRef : Ref := ⟨⟨«a4», "2", some 1⟩, ⟨«a368», "", none⟩⟩
theorem liveRef_ok : liveRef.ok = true := by decide +kernel
"""
    mutated_code = """
import IndianLaw.Const.Text
open IndianLaw IndianLaw.Const

noncomputable def a368_repealed : Sec := { «a368» with status := .repealed }
noncomputable def badRef : Ref := ⟨⟨«a4», "2", some 1⟩, ⟨a368_repealed, "", none⟩⟩
theorem badRef_ok : badRef.ok = true := by decide +kernel
"""
    ctrl = run_lean_snippet("mut1_ref_ok_control", control_code)
    mut = run_lean_snippet("mut1_ref_ok_mutated", mutated_code)
    passed = (ctrl["returncode"] == 0) and (mut["returncode"] != 0)
    return {
        "test": "3_mutation_1_ref_ok",
        "passed": passed,
        "control_passed": ctrl["returncode"] == 0,
        "mutation_rejected": mut["returncode"] != 0,
        "control_elapsed_s": ctrl["elapsed_s"],
        "mutation_elapsed_s": mut["elapsed_s"],
        "mutation_error_excerpt": (mut["stdout"] or mut["stderr"])[:400],
    }


def test_4_mutation_index_part() -> dict[str, Any]:
    """Mutation 2 (IndexPart): drop 1 section, swap 2 sections, alter 1 char of pfx -> all must REJECT."""
    control_code = """
import IndianLaw.Const.Schedules
open IndianLaw IndianLaw.Const IndianLaw.Const.Schedules

noncomputable def ctrlIdx : IndexPart :=
  ⟨false, "/in/const/sch", "", "", secs, groups, by decide +kernel⟩
"""
    drop_code = """
import IndianLaw.Const.Schedules
open IndianLaw IndianLaw.Const IndianLaw.Const.Schedules

noncomputable def dropIdx : IndexPart :=
  ⟨false, "/in/const/sch", "", "", secs.drop 1, groups, by decide +kernel⟩
"""
    swap_code = """
import IndianLaw.Const.Schedules
open IndianLaw IndianLaw.Const IndianLaw.Const.Schedules

noncomputable def swappedSecs : List Sec :=
  [«sch10», «sch1», «sch11», «sch12», «sch2», «sch3», «sch4», «sch5», «sch6», «sch7», «sch8», «sch9»]

noncomputable def swapIdx : IndexPart :=
  ⟨false, "/in/const/sch", "", "", swappedSecs, groups, by decide +kernel⟩
"""
    pfx_code = """
import IndianLaw.Const.Schedules
open IndianLaw IndianLaw.Const IndianLaw.Const.Schedules

noncomputable def pfxIdx : IndexPart :=
  ⟨false, "/in/const/scX", "", "", secs, groups, by decide +kernel⟩
"""
    ctrl = run_lean_snippet("mut2_index_control", control_code)
    m_drop = run_lean_snippet("mut2_index_drop", drop_code)
    m_swap = run_lean_snippet("mut2_index_swap", swap_code)
    m_pfx = run_lean_snippet("mut2_index_pfx", pfx_code)

    passed = (
        ctrl["returncode"] == 0
        and m_drop["returncode"] != 0
        and m_swap["returncode"] != 0
        and m_pfx["returncode"] != 0
    )
    return {
        "test": "4_mutation_2_index_part",
        "passed": passed,
        "control_passed": ctrl["returncode"] == 0,
        "subcases": {
            "drop_1_section": {
                "rejected": m_drop["returncode"] != 0,
                "elapsed_s": m_drop["elapsed_s"],
                "error_excerpt": (m_drop["stdout"] or m_drop["stderr"])[:300],
            },
            "swap_2_sections": {
                "rejected": m_swap["returncode"] != 0,
                "elapsed_s": m_swap["elapsed_s"],
                "error_excerpt": (m_swap["stdout"] or m_swap["stderr"])[:300],
            },
            "alter_1_char_pfx": {
                "rejected": m_pfx["returncode"] != 0,
                "elapsed_s": m_pfx["elapsed_s"],
                "error_excerpt": (m_pfx["stdout"] or m_pfx["stderr"])[:300],
            },
        },
    }


def test_5_mutation_not_among() -> dict[str, Any]:
    """Mutation 3 (Index.lacks / notAmong): change num to an existing section '48' -> must REJECT."""
    control_code = """
import IndianLaw.Faults.Central.DanglingRef.F23
open IndianLaw IndianLaw.Faults.Central.DanglingRef.F23

theorem ctrl_ok : f_91b606c41e1a.ok = true := by decide +kernel
"""
    mutated_code = """
import IndianLaw.Faults.Central.DanglingRef.F23
open IndianLaw IndianLaw.Faults.Central.DanglingRef.F23

noncomputable def f_mutated : Fault :=
  { f_91b606c41e1a with
    evidence := .notAmong "48" "IND_central_1943 (IND_central_1943)" IndianLaw.Central.Idx.Act1943.index 0 1 }

theorem mut_ok : f_mutated.ok = true := by decide +kernel
"""
    ctrl = run_lean_snippet("mut3_notamong_control", control_code)
    mut = run_lean_snippet("mut3_notamong_mutated", mutated_code)
    passed = (ctrl["returncode"] == 0) and (mut["returncode"] != 0)
    return {
        "test": "5_mutation_3_not_among",
        "passed": passed,
        "control_passed": ctrl["returncode"] == 0,
        "mutation_rejected": mut["returncode"] != 0,
        "control_elapsed_s": ctrl["elapsed_s"],
        "mutation_elapsed_s": mut["elapsed_s"],
        "mutation_error_excerpt": (mut["stdout"] or mut["stderr"])[:400],
    }


def test_6_mutation_parens_unbalanced() -> dict[str, Any]:
    """Mutation 4 (parensUnbalanced): append ')' to balance parens -> must REJECT."""
    control_code = """
import IndianLaw.Faults.Central.Punctuation.F6
open IndianLaw IndianLaw.Faults.Central.Punctuation.F6

set_option maxRecDepth 200000
theorem ctrl_parens_ok : f_ad52c9243073.ok = true := by decide +kernel
"""
    mutated_code = """
import IndianLaw.Faults.Central.Punctuation.F6
open IndianLaw IndianLaw.Faults.Central.Punctuation.F6

set_option maxRecDepth 200000
noncomputable def f_balanced : Fault :=
  { f_ad52c9243073 with
    words := f_ad52c9243073.words ++ ")",
    evidence := .parens (w_ad52c9243073 ++ [')']) }

theorem mut_parens_ok : f_balanced.ok = true := by decide +kernel
"""
    ctrl = run_lean_snippet("mut4_parens_control", control_code)
    mut = run_lean_snippet("mut4_parens_mutated", mutated_code)
    passed = (ctrl["returncode"] == 0) and (mut["returncode"] != 0)
    return {
        "test": "6_mutation_4_parens_unbalanced",
        "passed": passed,
        "control_passed": ctrl["returncode"] == 0,
        "mutation_rejected": mut["returncode"] != 0,
        "control_elapsed_s": ctrl["elapsed_s"],
        "mutation_elapsed_s": mut["elapsed_s"],
        "mutation_error_excerpt": (mut["stdout"] or mut["stderr"])[:400],
    }


def test_7_mutation_fault_counted() -> dict[str, Any]:
    """Mutation 5 (Fault.counted rfl): tamper 1 char in chars without changing words -> must REJECT."""
    control_code = """
import IndianLaw.Faults.Central.Punctuation.F6
open IndianLaw IndianLaw.Faults.Central.Punctuation.F6

set_option maxRecDepth 200000
theorem ctrl_counted : f_ad52c9243073.counted := rfl
"""
    mutated_code = """
import IndianLaw.Faults.Central.Punctuation.F6
open IndianLaw IndianLaw.Faults.Central.Punctuation.F6

set_option maxRecDepth 200000
def w_tampered : List Char :=
  match w_ad52c9243073 with
  | _ :: rest => 'X' :: rest
  | [] => ['X']

noncomputable def f_tampered : Fault :=
  { f_ad52c9243073 with evidence := .parens w_tampered }

theorem mut_counted : f_tampered.counted := rfl
"""
    ctrl = run_lean_snippet("mut5_counted_control", control_code)
    mut = run_lean_snippet("mut5_counted_mutated", mutated_code)
    passed = (ctrl["returncode"] == 0) and (mut["returncode"] != 0)
    return {
        "test": "7_mutation_5_fault_counted",
        "passed": passed,
        "control_passed": ctrl["returncode"] == 0,
        "mutation_rejected": mut["returncode"] != 0,
        "control_elapsed_s": ctrl["elapsed_s"],
        "mutation_elapsed_s": mut["elapsed_s"],
        "mutation_error_excerpt": (mut["stdout"] or mut["stderr"])[:400],
    }


def test_8_mutation_basic_structure() -> dict[str, Any]:
    """Mutation 6 (BasicStructure): prove Loophole under .basicStructure1973 OR EmergencyLawful Const2026 june1975 -> both REJECT."""
    mut_loophole = """
import BasicStructure.Loophole
open BasicStructure

theorem bad_loophole_2026 :
    Loophole .basicStructure1973 2026 .primeMinister Const2026.rules := by
  decide +kernel
"""
    mut_emergency = """
import BasicStructure.Loophole
open BasicStructure

theorem bad_emergency_2026 :
    EmergencyLawful Const2026.rules june1975Proclamation := by
  decide +kernel
"""
    r_loop = run_lean_snippet("mut6_bs_loophole", mut_loophole)
    r_emerg = run_lean_snippet("mut6_bs_emergency", mut_emergency)
    passed = (r_loop["returncode"] != 0) and (r_emerg["returncode"] != 0)
    return {
        "test": "8_mutation_6_basic_structure",
        "passed": passed,
        "subcases": {
            "loophole_basicStructure1973_2026": {
                "rejected": r_loop["returncode"] != 0,
                "elapsed_s": r_loop["elapsed_s"],
                "error_excerpt": (r_loop["stdout"] or r_loop["stderr"])[:350],
            },
            "emergency_1975_on_Const2026": {
                "rejected": r_emerg["returncode"] != 0,
                "elapsed_s": r_emerg["elapsed_s"],
                "error_excerpt": (r_emerg["stdout"] or r_emerg["stderr"])[:350],
            },
        },
    }


def test_9_mutation_territorial_coverage() -> dict[str, Any]:
    """Mutation 7 (TerritorialCoverage): drop Goa OR alter 1 sq km of Goa -> must REJECT."""
    mut_drop_goa = """
import IndianLaw.Instruments.TerritorialCoverage
open IndianLaw.Instruments.TerritorialCoverage

def zonesNoGoa : List TerritoryZone :=
  allTerritoryZones.filter (fun z => z.code != "goa")

def statesNoGoa : List TerritoryZone :=
  zonesNoGoa.filter (fun z => z.tier == .state)

theorem bad_28_states : statesNoGoa.length = 28 := by decide +kernel
"""
    mut_area_1sqkm = """
import IndianLaw.Instruments.TerritorialCoverage
open IndianLaw.Instruments.TerritorialCoverage

def zonesAreaTampered : List TerritoryZone :=
  allTerritoryZones.map (fun z =>
    if z.code == "goa" then { z with areaSqKm := z.areaSqKm - 1 } else z)

def totalLandTampered : Nat :=
  (zonesAreaTampered.filter TerritoryZone.isLandUnit).foldl (fun acc z => acc + z.areaSqKm) 0

theorem bad_total_land : totalLandTampered = 3287263 := by decide +kernel
"""
    r_drop = run_lean_snippet("mut7_terr_drop_goa", mut_drop_goa)
    r_area = run_lean_snippet("mut7_terr_area_1sqkm", mut_area_1sqkm)
    passed = (r_drop["returncode"] != 0) and (r_area["returncode"] != 0)
    return {
        "test": "9_mutation_7_territorial_coverage",
        "passed": passed,
        "subcases": {
            "drop_goa_all_28_states": {
                "rejected": r_drop["returncode"] != 0,
                "elapsed_s": r_drop["elapsed_s"],
                "error_excerpt": (r_drop["stdout"] or r_drop["stderr"])[:350],
            },
            "change_1_sq_km_total_land": {
                "rejected": r_area["returncode"] != 0,
                "elapsed_s": r_area["elapsed_s"],
                "error_excerpt": (r_area["stdout"] or r_area["stderr"])[:350],
            },
        },
    }


def test_10_mutation_citizen_rights() -> dict[str, Any]:
    """Mutation 8 (CitizenRights): mutate primaryLoc to repealed IPC s. 302 -> must REJECT."""
    control_code = """
import IndianLaw.CitizenRights
open IndianLaw.CitizenRights

theorem ctrl_checks_ok : allChecks.all AuthorityCheck.ok = true := by decide +kernel
"""
    mutated_code = """
import IndianLaw.CitizenRights
import IndianLaw.Central.Idx.Ipc1860.S0
open IndianLaw IndianLaw.CitizenRights

noncomputable def repealedIpc302Loc : Loc :=
  { sec := IndianLaw.Central.Idx.Ipc1860.S0.«s302», path := "", idx := none }

noncomputable def mutatedChecks : List AuthorityCheck :=
  match allChecks with
  | c :: cs => { c with primaryLoc := repealedIpc302Loc } :: cs
  | [] => []

theorem bad_checks_ok : mutatedChecks.all AuthorityCheck.ok = true := by decide +kernel
"""
    ctrl = run_lean_snippet("mut8_citizen_control", control_code)
    mut = run_lean_snippet("mut8_citizen_mutated", mutated_code)
    passed = (ctrl["returncode"] == 0) and (mut["returncode"] != 0)
    return {
        "test": "10_mutation_8_citizen_rights",
        "passed": passed,
        "control_passed": ctrl["returncode"] == 0,
        "mutation_rejected": mut["returncode"] != 0,
        "control_elapsed_s": ctrl["elapsed_s"],
        "mutation_elapsed_s": mut["elapsed_s"],
        "mutation_error_excerpt": (mut["stdout"] or mut["stderr"])[:400],
    }


def main() -> int:
    t_start = time.monotonic()
    tests = [
        test_1_forbidden_construct_scan,
        test_2_print_axioms_audit,
        test_3_mutation_ref_ok,
        test_4_mutation_index_part,
        test_5_mutation_not_among,
        test_6_mutation_parens_unbalanced,
        test_7_mutation_fault_counted,
        test_8_mutation_basic_structure,
        test_9_mutation_territorial_coverage,
        test_10_mutation_citizen_rights,
    ]

    results: list[dict[str, Any]] = []
    for fn in tests:
        print(f"Running {fn.__name__}...", flush=True)
        r = fn()
        results.append(r)
        status = "PASS" if r["passed"] else "FAIL"
        print(f"  -> {status} ({r.get('elapsed_s', r.get('mutation_elapsed_s', ''))}s)", flush=True)

    passed_count = sum(1 for r in results if r["passed"])
    summary = {
        "suite": "lean-indian-law adversarial kernel mutation suite",
        "repo": str(REPO_ROOT),
        "total_tests": len(results),
        "passed": passed_count,
        "failed": len(results) - passed_count,
        "all_passed": passed_count == len(results),
        "total_elapsed_s": round(time.monotonic() - t_start, 3),
        "results": results,
    }

    RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    RESULTS_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"\nSummary: {passed_count}/{len(results)} passed. Saved to {RESULTS_PATH}")
    return 0 if summary["all_passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
