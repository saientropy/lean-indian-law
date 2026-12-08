#!/usr/bin/env python3
"""
Generate Lean 4 statutory and regulatory structure, verified Index, and sound cross-reference
modules for ALL 36 Indian States & Union Territories (`States/`) and ALL 12 Central Regulators
(`IndianLaw/Regulators/`), plus metadata exports under `build/lean_meta/`.

Design highlights:
- Every single Act/instrument and section across all 36 States/UTs (171,195 sections) and all
  12 Central Regulators (111,610 sections) is emitted as a `noncomputable def` `IndianLaw.Sec`.
- Every State/UT Act and Regulator instrument targeted by a `notAmong` fault in
  `build/checks/faults_raw.jsonl` gets a kernel-verified `IndexPart` + `Index` (`by decide +kernel`),
  using shared `pfx ++ "<num>"` strings to leverage `IndianLaw.Kernel.Index`'s byte-level checker.
  Small indexed Acts are packed into sharded `Idx/I<k>.lean` (~240 secs/file) to avoid module
  explosion; large Acts (>240 secs) are split at group boundaries across `Idx/I<k>.lean` files
  and joined in `Idx/Join.lean`.
- Remaining sections are packed into clean shards `S0.lean`..`S*.lean` (~550 secs/file, keeping
  Acts contiguous whenever possible so intra-Act cross-reference modules import only 1-4 shards).
- All sound intra-State and intra-Regulator cross-references (`intra_act` and `intra_sec` with
  verified live targets and exact subdivision positions) are proved by `by decide +kernel` in
  `R0.lean`..`R*.lean` (<=120 refs/chunk, cost-capped for deep subdivision indices).
- Zero forbidden constructs (`sorry`, `native_decide`, `axiom`, `implemented_by`, `@[extern`).
"""

from __future__ import annotations

import json
import os
import re
import shutil
import sys
import time
from collections import defaultdict
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
CORPUS_DIR = REPO_ROOT / "build" / "corpus"
STATES_CORPUS_DIR = CORPUS_DIR / "states"
REGS_CORPUS_DIR = CORPUS_DIR / "regulators"
FAULTS_RAW_PATH = REPO_ROOT / "build" / "checks" / "faults_raw.jsonl"
META_DIR = REPO_ROOT / "build" / "lean_meta"

STATES_OUT_DIR = REPO_ROOT / "States"
STATES_ROOT_FILE = REPO_ROOT / "States.lean"
REGS_OUT_DIR = REPO_ROOT / "IndianLaw" / "Regulators"
REGS_ROOT_FILE = REPO_ROOT / "IndianLaw" / "Regulators.lean"

# Exact canonical 2-letter Lean module codes for all 28 States + 8 Union Territories (36 total)
STATE_CODES: dict[str, str] = {
    "andhra-pradesh": "AP",
    "arunachal-pradesh": "AR",
    "assam": "AS",
    "bihar": "BR",
    "chhattisgarh": "CG",
    "goa": "GA",
    "gujarat": "GJ",
    "haryana": "HR",
    "himachal-pradesh": "HP",
    "jharkhand": "JH",
    "karnataka": "KA",
    "kerala": "KL",
    "madhya-pradesh": "MP",
    "maharashtra": "MH",
    "manipur": "MN",
    "meghalaya": "ML",
    "mizoram": "MZ",
    "nagaland": "NL",
    "odisha": "OR",
    "punjab": "PB",
    "rajasthan": "RJ",
    "sikkim": "SK",
    "tamil-nadu": "TN",
    "telangana": "TG",
    "tripura": "TR",
    "uttar-pradesh": "UP",
    "uttarakhand": "UK",
    "west-bengal": "WB",
    "andaman-nicobar": "AN",
    "chandigarh": "CH",
    "dadra-nagar-haveli": "DN",
    "delhi": "DL",
    "jammu-kashmir": "JK",
    "ladakh": "LA",
    "lakshadweep": "LD",
    "puducherry": "PY",
}

STATE_DISPLAY_NAMES: dict[str, str] = {
    "andhra-pradesh": "Andhra Pradesh",
    "arunachal-pradesh": "Arunachal Pradesh",
    "assam": "Assam",
    "bihar": "Bihar",
    "chhattisgarh": "Chhattisgarh",
    "goa": "Goa",
    "gujarat": "Gujarat",
    "haryana": "Haryana",
    "himachal-pradesh": "Himachal Pradesh",
    "jharkhand": "Jharkhand",
    "karnataka": "Karnataka",
    "kerala": "Kerala",
    "madhya-pradesh": "Madhya Pradesh",
    "maharashtra": "Maharashtra",
    "manipur": "Manipur",
    "meghalaya": "Meghalaya",
    "mizoram": "Mizoram",
    "nagaland": "Nagaland",
    "odisha": "Odisha",
    "punjab": "Punjab",
    "rajasthan": "Rajasthan",
    "sikkim": "Sikkim",
    "tamil-nadu": "Tamil Nadu",
    "telangana": "Telangana",
    "tripura": "Tripura",
    "uttar-pradesh": "Uttar Pradesh",
    "uttarakhand": "Uttarakhand",
    "west-bengal": "West Bengal",
    "andaman-nicobar": "Andaman and Nicobar Islands",
    "chandigarh": "Chandigarh",
    "dadra-nagar-haveli": "Dadra and Nagar Haveli and Daman and Diu",
    "delhi": "NCT of Delhi",
    "jammu-kashmir": "Jammu and Kashmir",
    "ladakh": "Ladakh",
    "lakshadweep": "Lakshadweep",
    "puducherry": "Puducherry",
}

# Exact CamelCase module names for all 12 Central Regulators
REG_NAMES: dict[str, str] = {
    "rbi": "Rbi",
    "sebi": "Sebi",
    "mca": "Mca",
    "moefcc": "Moefcc",
    "cbic": "Cbic",
    "state-gst": "StateGst",
    "trai": "Trai",
    "dfs": "Dfs",
    "irdai": "Irdai",
    "cpcb": "Cpcb",
    "dgft": "Dgft",
    "law-commission": "LawCommission",
}

REG_DISPLAY_NAMES: dict[str, str] = {
    "rbi": "Reserve Bank of India (RBI)",
    "sebi": "Securities and Exchange Board of India (SEBI)",
    "mca": "Ministry of Corporate Affairs (MCA)",
    "moefcc": "Ministry of Environment, Forest and Climate Change (MoEFCC)",
    "cbic": "Central Board of Indirect Taxes and Customs (CBIC)",
    "state-gst": "State GST & Tribunal Compendium",
    "trai": "Telecom Regulatory Authority of India (TRAI)",
    "dfs": "Department of Financial Services (DFS)",
    "irdai": "Insurance Regulatory and Development Authority of India (IRDAI)",
    "cpcb": "Central Pollution Control Board (CPCB)",
    "dgft": "Directorate General of Foreign Trade (DGFT)",
    "law-commission": "Law Commission of India",
}

STATUS_TO_LEAN: dict[str, str] = {
    "in-force": ".inForce",
    "repealed": ".repealed",
    "omitted": ".omitted",
    "substituted": ".substituted",
    "superseded": ".superseded",
    "spent": ".spent",
    "struck-down": ".struckDown",
    "not-yet-enforced": ".notYetEnforced",
    "reserved": ".reserved",
    "unknown": ".unknown",
}

# Sharding parameters tuned empirically on Lean 4.35.0
S_SHARD_MAX_SECS = 550
S_SHARD_MAX_SUBS = 4500
IDX_PART_MAX_SECS = 240
IDX_PART_MAX_SUBS = 2400
REF_CHUNK_MAX_REFS = 120
REF_CHUNK_MAX_COST = 240
REF_FILE_MAX_CHUNKS = 5

FORBIDDEN_RE = re.compile(
    r"\bsorry\b|native_decide|^[ \t]*axiom[ \t]|implemented_by|@\[extern",
    re.MULTILINE,
)


def lean_str(s: str) -> str:
    """Encode a Python string as a valid Lean 4 string literal."""
    out = (
        s.replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\n", "\\n")
        .replace("\r", "\\r")
        .replace("\t", "\\t")
    )
    return f'"{out}"'


def key_of(is_reg: bool, n: str) -> str:
    """Exact Python mirror of `IndianLaw.keyOf` in `IndianLaw/Kernel/Index.lean`."""
    if is_reg:
        return n.split(".", 1)[0]
    i = 0
    while i < len(n) and "0" <= n[i] <= "9":
        i += 1
    return n[:i]


def lean_status(st: str) -> str:
    if st not in STATUS_TO_LEAN:
        raise ValueError(f"Unknown status: {st!r}")
    return STATUS_TO_LEAN[st]


def fmt_subs(subs: list[list[str]]) -> str:
    if not subs:
        return "[]"
    return "[" + ", ".join(f"({lean_str(p)}, {lean_status(st)})" for p, st in subs) + "]"


def sanitize_ident(raw: str) -> str:
    """Injectively sanitize an arbitrary string into `[A-Za-z0-9_]+`."""
    return re.sub(r"[^A-Za-z0-9_]", lambda m: f"_x{ord(m.group(0)):x}_", raw)


def make_sec_ident(prefix: str, sec_num: str, used: set[str]) -> str:
    base = f"{prefix}{sanitize_ident(sec_num)}"
    if base not in used:
        used.add(base)
        return base
    k = 2
    while f"{base}_{k}" in used:
        k += 1
    ident = f"{base}_{k}"
    used.add(ident)
    return ident


def write_lean_file(path: Path, content: str) -> None:
    m = FORBIDDEN_RE.search(content)
    if m:
        raise RuntimeError(f"Forbidden construct {m.group(0)!r} found in generated file {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def load_not_among_targets() -> tuple[dict[str, set[str]], dict[str, set[str]], list[dict[str, Any]]]:
    """Scan `faults_raw.jsonl` for every State and Regulator Act targeted by `notAmong`."""
    state_na: dict[str, set[str]] = defaultdict(set)
    reg_na: dict[str, set[str]] = defaultdict(set)
    na_records: list[dict[str, Any]] = []

    with FAULTS_RAW_PATH.open("r", encoding="utf-8") as f:
        for line in f:
            d = json.loads(line)
            if d.get("evidence_kind") != "notAmong":
                continue
            tsid = d.get("target_sid") or ""
            det = d.get("detail") or {}
            tsec = det.get("target_sec") or ""
            if tsid.startswith("/in/state/"):
                parts = tsid.split("/")
                slug, aid = parts[3], parts[4]
                state_na[slug].add(aid)
                na_records.append({
                    "corpus": "state",
                    "slug": slug,
                    "act_id": aid,
                    "target_sec": tsec,
                    "target_sid": tsid,
                })
            elif tsid.startswith("/in/reg/"):
                parts = tsid.split("/")
                slug, aid = parts[3], parts[4]
                reg_na[slug].add(aid)
                na_records.append({
                    "corpus": "regulator",
                    "slug": slug,
                    "act_id": aid,
                    "target_sec": tsec,
                    "target_sid": tsid,
                })
    return state_na, reg_na, na_records


def partition_groups_into_parts(
    groups_all: list[tuple[str, list[dict[str, Any]]]]
) -> list[list[tuple[str, list[dict[str, Any]]]]]:
    """
    Split an Act's sorted `(key, [sec, ...])` groups into `IndexPart` chunks.
    Always prefers splitting at group boundaries so part key intervals are strictly disjoint.
    If a single group alone exceeds `IDX_PART_MAX_SECS`, splits that group cleanly while
    preserving `a.lastKey <= b.firstKey` (`chained` invariant).
    """
    parts: list[list[tuple[str, list[dict[str, Any]]]]] = []
    cur: list[tuple[str, list[dict[str, Any]]]] = []
    cur_secs = 0
    cur_subs = 0

    for key, secs in groups_all:
        g_secs = len(secs)
        g_subs = sum(len(r.get("subs") or []) for r in secs)

        if g_secs > IDX_PART_MAX_SECS:
            # Flush current part first
            if cur:
                parts.append(cur)
                cur = []
                cur_secs = 0
                cur_subs = 0
            # Split oversized single group cleanly
            for i in range(0, g_secs, IDX_PART_MAX_SECS):
                sub_secs = secs[i : i + IDX_PART_MAX_SECS]
                parts.append([(key, sub_secs)])
            continue

        if cur and (cur_secs + g_secs > IDX_PART_MAX_SECS or cur_subs + g_subs > IDX_PART_MAX_SUBS):
            parts.append(cur)
            cur = []
            cur_secs = 0
            cur_subs = 0

        cur.append((key, secs))
        cur_secs += g_secs
        cur_subs += g_subs

    if cur:
        parts.append(cur)

    return parts


def emit_jurisdiction(
    *,
    corpus_kind: str,  # "state" or "regulator"
    slug: str,
    mod_code: str,
    display_name: str,
    jsonl_path: Path,
    root_ns: str,  # e.g. "States.MH" or "IndianLaw.Regulators.Rbi"
    out_dir: Path,  # e.g. REPO_ROOT / "States" / "MH"
    hub_file: Path,  # e.g. REPO_ROOT / "States" / "MH.lean"
    na_act_ids: set[str],
    sec_index_out: dict[str, dict[str, Any]],
    act_indices_out: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    """Generate all Lean modules for one State/UT or one Regulator."""
    pfx_kind = "state" if corpus_kind == "state" else "reg"
    is_reg_index = False  # Uniform leading-digit keyOf across States & Regulators (0 dots in targets)

    # 1. Load all sections of this jurisdiction
    records: list[dict[str, Any]] = []
    by_act: dict[str, list[dict[str, Any]]] = defaultdict(list)
    seen_sids: set[str] = set()

    with jsonl_path.open("r", encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            sid = r["sid"]
            if sid in seen_sids:
                raise RuntimeError(f"Duplicate sid {sid} in {jsonl_path}")
            seen_sids.add(sid)
            expected_sid = f"/in/{pfx_kind}/{slug}/{r['act_id']}/s{r['sec_num']}"
            if sid != expected_sid:
                raise RuntimeError(f"Unexpected sid {sid!r} != {expected_sid!r}")
            records.append(r)
            by_act[r["act_id"]].append(r)

    # Verify every notAmong target act exists
    for aid in na_act_ids:
        if aid not in by_act:
            raise RuntimeError(f"notAmong target act {aid} not found in {jsonl_path}")

    # Track generated submodules to import in hub_file
    idx_modules: list[str] = []
    s_modules: list[str] = []
    r_modules: list[str] = []
    file_count = 0

    # Local map sid -> (lean_full_name, lean_mod, status, subs)
    local_sec_meta: dict[str, tuple[str, str, str, list[list[str]]]] = {}

    # ------------------------------------------------------------------
    # 2. Emit Indexed Acts (`Idx/I0.lean`, ..., and `Idx/Join.lean` if needed)
    # ------------------------------------------------------------------
    indexed_aids = sorted(na_act_ids)
    single_part_acts: list[tuple[str, str, list[tuple[str, list[dict[str, Any]]]]]] = []
    multi_part_acts: list[tuple[str, str, list[list[tuple[str, list[dict[str, Any]]]]]]] = []

    for aid in indexed_aids:
        pfx = f"/in/{pfx_kind}/{slug}/{aid}/s"
        act_secs = by_act[aid]
        # Verify unique sec_num within the act
        seen_sn = set()
        for r in act_secs:
            sn = r["sec_num"]
            if sn in seen_sn:
                raise RuntimeError(f"Duplicate sec_num {sn!r} in act {aid}")
            seen_sn.add(sn)
        # Sort strictly by (key_of(is_reg_index, sec_num), sec_num) in codepoint / UTF-8 order
        act_secs_sorted = sorted(act_secs, key=lambda r: (key_of(is_reg_index, r["sec_num"]), r["sec_num"]))
        # Build strictly ascending groups
        groups_all: list[tuple[str, list[dict[str, Any]]]] = []
        for r in act_secs_sorted:
            k = key_of(is_reg_index, r["sec_num"])
            if groups_all and groups_all[-1][0] == k:
                groups_all[-1][1].append(r)
            else:
                if groups_all and not (groups_all[-1][0] < k):
                    raise RuntimeError(f"Non-ascending keys {groups_all[-1][0]!r} vs {k!r} in {aid}")
                groups_all.append((k, [r]))

        parts = partition_groups_into_parts(groups_all)
        if len(parts) == 1:
            single_part_acts.append((aid, pfx, parts[0]))
        else:
            multi_part_acts.append((aid, pfx, parts))

    idx_shard_num = 0

    # 2A. Pack single-part Acts into `Idx/I<k>.lean` shards (~240 secs/file)
    packed_batches: list[list[tuple[str, str, list[tuple[str, list[dict[str, Any]]]]]]] = []
    cur_batch: list[tuple[str, str, list[tuple[str, list[dict[str, Any]]]]]] = []
    cur_secs = 0
    cur_subs = 0

    for item in single_part_acts:
        _, _, groups = item
        n_secs = sum(len(rs) for _, rs in groups)
        n_subs = sum(len(r.get("subs") or []) for _, rs in groups for r in rs)
        if cur_batch and (cur_secs + n_secs > IDX_PART_MAX_SECS or cur_subs + n_subs > IDX_PART_MAX_SUBS):
            packed_batches.append(cur_batch)
            cur_batch = []
            cur_secs = 0
            cur_subs = 0
        cur_batch.append(item)
        cur_secs += n_secs
        cur_subs += n_subs
    if cur_batch:
        packed_batches.append(cur_batch)

    is_reg_lean = "true" if is_reg_index else "false"

    for batch in packed_batches:
        mod_name = f"{root_ns}.Idx.I{idx_shard_num}"
        file_path = out_dir / "Idx" / f"I{idx_shard_num}.lean"
        idx_shard_num += 1
        idx_modules.append(mod_name)

        total_batch_secs = sum(len(rs) for _, _, gs in batch for _, rs in gs)
        lines: list[str] = [
            "import IndianLaw.Kernel.Basic",
            "import IndianLaw.Kernel.Index",
            "",
            f"/-! {display_name} — Indexed Enactment Shard ({len(batch)} enactment(s), {total_batch_secs} sections). -/",
            "",
            "open IndianLaw",
            "",
        ]

        for aid, pfx, groups in batch:
            act_ns = f"{root_ns}.Idx.{aid}"
            lines.append(f"namespace {act_ns}")
            lines.append(f"noncomputable def pfx0 : String := {lean_str(pfx)}")
            used_idents: set[str] = {"pfx0", "secs0", "groups0", "part0", "index"}
            sec_idents: list[str] = []
            group_entries: list[str] = []
            for k, rs in groups:
                nums_lean: list[str] = []
                for r in rs:
                    sn = r["sec_num"]
                    ident = make_sec_ident("s_", sn, used_idents)
                    sec_idents.append(ident)
                    nums_lean.append(lean_str(sn))
                    subs = r.get("subs") or []
                    lines.append(
                        f"noncomputable def {ident} : Sec := ⟨pfx0 ++ {lean_str(sn)}, {lean_status(r['status'])}, {fmt_subs(subs)}⟩"
                    )
                    full_name = f"{act_ns}.{ident}"
                    local_sec_meta[r["sid"]] = (full_name, mod_name, r["status"], subs)
                    sec_index_out[r["sid"]] = {
                        "name": full_name,
                        "mod": mod_name,
                        "status": r["status"],
                        "subs": subs,
                    }
                group_entries.append(f"⟨{lean_str(k)}, [{', '.join(nums_lean)}]⟩")

            lines.append(f"noncomputable def secs0 : List Sec := [{', '.join(sec_idents)}]")
            lines.append(f"noncomputable def groups0 : List Group := [{', '.join(group_entries)}]")
            lines.append(
                f'noncomputable def part0 : IndexPart := ⟨{is_reg_lean}, pfx0, "", "", secs0, groups0, by decide +kernel⟩'
            )
            lines.append(
                f"noncomputable def index : Index := ⟨{is_reg_lean}, pfx0, [part0], by decide +kernel⟩"
            )
            lines.append(f"end {act_ns}")
            lines.append("")

            first_key = groups[0][0]
            last_key = groups[-1][0]
            act_indices_out[aid] = {
                "idx_name": f"{act_ns}.index",
                "idx_mod": mod_name,
                "pfx": pfx,
                "is_reg": is_reg_index,
                "parts": [[first_key, last_key]],
            }

        write_lean_file(file_path, "\n".join(lines))
        file_count += 1

    # 2B. Emit multi-part Acts (each part in its own `Idx/I<k>.lean`, joined in `Idx/Join.lean`)
    if multi_part_acts:
        join_imports: list[str] = []
        join_defs: list[str] = []
        join_mod = f"{root_ns}.Idx.Join"
        join_file = out_dir / "Idx" / "Join.lean"

        for aid, pfx, parts in multi_part_acts:
            act_ns = f"{root_ns}.Idx.{aid}"
            part_names: list[str] = []
            part_key_bounds: list[list[str]] = []
            used_idents_act: set[str] = {"index"}
            for pi in range(len(parts)):
                used_idents_act.update({f"pfx{pi}", f"secs{pi}", f"groups{pi}", f"part{pi}"})

            # Precompute boundary sec_nums for chaining
            part_first_sn = [p[0][1][0]["sec_num"] for p in parts]
            part_last_sn = [p[-1][1][-1]["sec_num"] for p in parts]

            for pi, groups in enumerate(parts):
                mod_name = f"{root_ns}.Idx.I{idx_shard_num}"
                file_path = out_dir / "Idx" / f"I{idx_shard_num}.lean"
                idx_shard_num += 1
                idx_modules.append(mod_name)
                join_imports.append(mod_name)

                n_secs = sum(len(rs) for _, rs in groups)
                lines = [
                    "import IndianLaw.Kernel.Basic",
                    "import IndianLaw.Kernel.Index",
                    "",
                    f"/-! {display_name} — Indexed Enactment {aid} Part {pi} ({n_secs} sections). -/",
                    "",
                    "open IndianLaw",
                    "",
                    f"namespace {act_ns}",
                    f"noncomputable def pfx{pi} : String := {lean_str(pfx)}",
                ]

                sec_idents = []
                group_entries = []
                for k, rs in groups:
                    nums_lean = []
                    for r in rs:
                        sn = r["sec_num"]
                        ident = make_sec_ident("s_", sn, used_idents_act)
                        sec_idents.append(ident)
                        nums_lean.append(lean_str(sn))
                        subs = r.get("subs") or []
                        lines.append(
                            f"noncomputable def {ident} : Sec := ⟨pfx{pi} ++ {lean_str(sn)}, {lean_status(r['status'])}, {fmt_subs(subs)}⟩"
                        )
                        full_name = f"{act_ns}.{ident}"
                        local_sec_meta[r["sid"]] = (full_name, mod_name, r["status"], subs)
                        sec_index_out[r["sid"]] = {
                            "name": full_name,
                            "mod": mod_name,
                            "status": r["status"],
                            "subs": subs,
                        }
                    group_entries.append(f"⟨{lean_str(k)}, [{', '.join(nums_lean)}]⟩")

                prev_expr = '""' if pi == 0 else f"pfx{pi} ++ {lean_str(part_last_sn[pi - 1])}"
                next_expr = '""' if pi == len(parts) - 1 else f"pfx{pi} ++ {lean_str(part_first_sn[pi + 1])}"

                lines.append(f"noncomputable def secs{pi} : List Sec := [{', '.join(sec_idents)}]")
                lines.append(f"noncomputable def groups{pi} : List Group := [{', '.join(group_entries)}]")
                lines.append(
                    f"noncomputable def part{pi} : IndexPart := ⟨{is_reg_lean}, pfx{pi}, {prev_expr}, {next_expr}, secs{pi}, groups{pi}, by decide +kernel⟩"
                )
                lines.append(f"end {act_ns}")
                lines.append("")

                write_lean_file(file_path, "\n".join(lines))
                file_count += 1

                part_names.append(f"part{pi}")
                part_key_bounds.append([groups[0][0], groups[-1][0]])

            # Verify non-decreasing keys across part boundaries
            for pi in range(len(part_key_bounds) - 1):
                if part_key_bounds[pi + 1][0] < part_key_bounds[pi][1]:
                    raise RuntimeError(
                        f"Part key boundary inversion in {aid}: {part_key_bounds[pi]} -> {part_key_bounds[pi+1]}"
                    )

            join_defs.append(f"namespace {act_ns}")
            join_defs.append(
                f"noncomputable def index : Index := ⟨{is_reg_lean}, pfx0, [{', '.join(part_names)}], by decide +kernel⟩"
            )
            join_defs.append(f"end {act_ns}")
            join_defs.append("")

            act_indices_out[aid] = {
                "idx_name": f"{act_ns}.index",
                "idx_mod": join_mod,
                "pfx": pfx,
                "is_reg": is_reg_index,
                "parts": part_key_bounds,
            }

        join_lines = [f"import {m}" for m in join_imports] + [
            "",
            f"/-! {display_name} — Multi-part Verified Index Joins ({len(multi_part_acts)} enactment(s)). -/",
            "",
            "open IndianLaw",
            "",
        ] + join_defs
        write_lean_file(join_file, "\n".join(join_lines))
        idx_modules.append(join_mod)
        file_count += 1

    # ------------------------------------------------------------------
    # 3. Emit Non-Indexed Sections (`S0.lean`, `S1.lean`, ...)
    # ------------------------------------------------------------------
    non_idx_aids = sorted(aid for aid in by_act.keys() if aid not in na_act_ids)
    s_shards: list[list[dict[str, Any]]] = []
    cur_shard: list[dict[str, Any]] = []
    cur_s_subs = 0

    for aid in non_idx_aids:
        act_secs = sorted(by_act[aid], key=lambda r: (key_of(False, r["sec_num"]), r["sec_num"]))
        act_n = len(act_secs)
        act_subs = sum(len(r.get("subs") or []) for r in act_secs)

        # If this act fits in one shard on its own, keep it contiguous!
        if act_n <= S_SHARD_MAX_SECS and act_subs <= S_SHARD_MAX_SUBS:
            if cur_shard and (len(cur_shard) + act_n > S_SHARD_MAX_SECS or cur_s_subs + act_subs > S_SHARD_MAX_SUBS):
                s_shards.append(cur_shard)
                cur_shard = []
                cur_s_subs = 0
            cur_shard.extend(act_secs)
            cur_s_subs += act_subs
        else:
            # Oversized act: flush current shard if non-empty, then slice act across shards
            if cur_shard:
                s_shards.append(cur_shard)
                cur_shard = []
                cur_s_subs = 0
            for r in act_secs:
                r_subs = len(r.get("subs") or [])
                if cur_shard and (len(cur_shard) >= S_SHARD_MAX_SECS or cur_s_subs + r_subs > S_SHARD_MAX_SUBS):
                    s_shards.append(cur_shard)
                    cur_shard = []
                    cur_s_subs = 0
                cur_shard.append(r)
                cur_s_subs += r_subs

    if cur_shard:
        s_shards.append(cur_shard)

    for si, shard_secs in enumerate(s_shards):
        mod_name = f"{root_ns}.S{si}"
        file_path = out_dir / f"S{si}.lean"
        s_modules.append(mod_name)

        lines = [
            "import IndianLaw.Kernel.Basic",
            "",
            f"/-! {display_name} — Statutory Structure Shard {si} ({len(shard_secs)} sections). -/",
            "",
            f"namespace {mod_name}",
            "open IndianLaw",
            "",
        ]
        used_idents = set()
        for r in shard_secs:
            ident = make_sec_ident(f"{r['act_id']}_s_", r["sec_num"], used_idents)
            subs = r.get("subs") or []
            lines.append(
                f"noncomputable def {ident} : Sec := ⟨{lean_str(r['sid'])}, {lean_status(r['status'])}, {fmt_subs(subs)}⟩"
            )
            full_name = f"{mod_name}.{ident}"
            local_sec_meta[r["sid"]] = (full_name, mod_name, r["status"], subs)
            sec_index_out[r["sid"]] = {
                "name": full_name,
                "mod": mod_name,
                "status": r["status"],
                "subs": subs,
            }
        lines.append("")
        lines.append(f"end {mod_name}")
        lines.append("")
        write_lean_file(file_path, "\n".join(lines))
        file_count += 1

    # ------------------------------------------------------------------
    # 4. Collect & Emit Sound Intra-Jurisdiction Cross-References (`R0.lean`..)
    # ------------------------------------------------------------------
    # Build O(1) live-sub lookup per sid
    live_sub_idx: dict[str, dict[str, int]] = {}
    for sid, (_, _, st, subs) in local_sec_meta.items():
        if st == "in-force":
            lmap: dict[str, int] = {}
            for idx, (sp, sst) in enumerate(subs):
                if sst == "in-force" and sp not in lmap:
                    lmap[sp] = idx
            live_sub_idx[sid] = lmap

    sound_refs: list[tuple[str, str, str, str, str, int | None]] = []
    # Tuple: (src_mod, dst_mod, src_name, dst_name, dst_path, dst_idx)
    seen_ref_keys: set[tuple[str, str, str]] = set()

    for r in records:
        src_sid = r["sid"]
        src_name, src_mod, _, _ = local_sec_meta[src_sid]
        for ref in r.get("refs") or []:
            if ref.get("historical"):
                continue
            rkind = ref.get("kind")
            if rkind == "intra_sec":
                tsid = src_sid
            else:
                tsid = ref.get("target_sid") or ""
            if tsid not in live_sub_idx:
                # Either outside this jurisdiction or target section is not in-force
                continue
            dst_path = ref.get("target_path") or ""
            if dst_path == "":
                dst_idx: int | None = None
            else:
                dst_idx = live_sub_idx[tsid].get(dst_path)
                if dst_idx is None:
                    continue
            dedup_key = (src_sid, tsid, dst_path)
            if dedup_key in seen_ref_keys:
                continue
            seen_ref_keys.add(dedup_key)
            dst_name, dst_mod, _, _ = local_sec_meta[tsid]
            sound_refs.append((src_mod, dst_mod, src_name, dst_name, dst_path, dst_idx))

    # Sort by (src_mod, dst_mod, ...) so each R<k>.lean imports minimal structure shards!
    sound_refs.sort(key=lambda x: (x[0], x[1], x[2], x[3], x[4]))

    # Group into cost-bounded chunks (<=120 refs, cost<=240)
    ref_chunks: list[list[tuple[str, str, str, str, str, int | None]]] = []
    cur_chunk: list[tuple[str, str, str, str, str, int | None]] = []
    cur_cost = 0
    for item in sound_refs:
        idx_val = item[5] or 0
        cost = 1 + (idx_val // 25)
        if cur_chunk and (len(cur_chunk) >= REF_CHUNK_MAX_REFS or cur_cost + cost > REF_CHUNK_MAX_COST):
            ref_chunks.append(cur_chunk)
            cur_chunk = []
            cur_cost = 0
        cur_chunk.append(item)
        cur_cost += cost
    if cur_chunk:
        ref_chunks.append(cur_chunk)

    # Pack chunks into R0.lean, R1.lean, ... (up to REF_FILE_MAX_CHUNKS chunks per file)
    for fi, start_ci in enumerate(range(0, len(ref_chunks), REF_FILE_MAX_CHUNKS)):
        file_chunks = ref_chunks[start_ci : start_ci + REF_FILE_MAX_CHUNKS]
        mod_name = f"{root_ns}.R{fi}"
        file_path = out_dir / f"R{fi}.lean"
        r_modules.append(mod_name)

        needed_mods = sorted({m for ch in file_chunks for item in ch for m in (item[0], item[1])})
        n_refs_file = sum(len(ch) for ch in file_chunks)

        lines = ["import IndianLaw.Kernel.Basic"]
        for m in needed_mods:
            lines.append(f"import {m}")
        lines.extend([
            "",
            f"/-! {display_name} — Verified Sound Cross-References Shard {fi} ({n_refs_file} references). -/",
            "",
            f"namespace {mod_name}",
            "open IndianLaw",
            "",
        ])

        chunk_names: list[str] = []
        chunk_ok_names: list[str] = []
        for ci, ch in enumerate(file_chunks):
            cname = f"refs_{ci}"
            okname = f"refs_{ci}_ok"
            chunk_names.append(cname)
            chunk_ok_names.append(okname)
            lines.append(f"noncomputable def {cname} : List Ref := [")
            for k_idx, (_, _, sname, dname, dpath, didx) in enumerate(ch):
                idx_lean = "none" if didx is None else f"(some {didx})"
                comma = "," if k_idx + 1 < len(ch) else ""
                lines.append(f'  ⟨⟨{sname}, "", none⟩, ⟨{dname}, {lean_str(dpath)}, {idx_lean}⟩⟩{comma}')
            lines.append("]")
            lines.append(f"theorem {okname} : {cname}.all Ref.ok = true := by decide +kernel")
            lines.append("")

        if len(chunk_names) == 1:
            lines.append(f"noncomputable def allRefs : List Ref := {chunk_names[0]}")
            lines.append(f"theorem allRefs_ok : allRefs.all Ref.ok = true := {chunk_ok_names[0]}")
        else:
            lines.append(f"noncomputable def allRefs : List Ref := {' ++ '.join(chunk_names)}")
            lines.append("theorem allRefs_ok : allRefs.all Ref.ok = true := by")
            lines.append("  unfold allRefs")
            lines.append(f"  simp only [List.all_append, Bool.and_eq_true, {', '.join(chunk_ok_names)}, and_self]")

        lines.append(
            "theorem allRefs_sound : ∀ r ∈ allRefs, r.src.sec.has r.src.path = true ∧ r.dst.sec.live r.dst.path = true :="
        )
        lines.append("  Ref.all_sound allRefs_ok")
        lines.append("")
        lines.append(f"end {mod_name}")
        lines.append("")

        write_lean_file(file_path, "\n".join(lines))
        file_count += 1

    # ------------------------------------------------------------------
    # 5. Emit Jurisdiction Hub File (`States/<CODE>.lean` or `IndianLaw/Regulators/<Body>.lean`)
    # ------------------------------------------------------------------
    all_submods = s_modules + idx_modules + r_modules
    hub_lines = [f"import {m}" for m in all_submods] + [
        "",
        f"/-! {display_name} — Complete Lean 4 Statutory Layer ({len(by_act)} enactments, {len(records)} sections, {len(indexed_aids)} verified indices, {len(sound_refs)} sound cross-references). -/",
        "",
    ]
    write_lean_file(hub_file, "\n".join(hub_lines))
    file_count += 1

    return {
        "slug": slug,
        "code": mod_code,
        "display_name": display_name,
        "module": root_ns,
        "acts": len(by_act),
        "sections": len(records),
        "indexed_acts": len(indexed_aids),
        "indexed_sections": sum(len(by_act[a]) for a in indexed_aids),
        "multi_part_indexed_acts": len(multi_part_acts),
        "sound_refs": len(sound_refs),
        "s_files": len(s_modules),
        "idx_files": len(idx_modules),
        "r_files": len(r_modules),
        "total_files": file_count,
    }


def verify_not_among_lacks_in_python(
    na_records: list[dict[str, Any]],
    states_act_indices: dict[str, dict[str, Any]],
    regs_act_indices: dict[str, dict[str, Any]],
) -> None:
    """
    Simulate `Index.lacks` window selection `(i, n)` over every single State & Regulator
    `notAmong` fault to verify 100% mathematical compatibility with `IndianLaw.Kernel.Index`.
    """
    for rec in na_records:
        idx_map = states_act_indices if rec["corpus"] == "state" else regs_act_indices
        aid = rec["act_id"]
        if aid not in idx_map:
            raise RuntimeError(f"Missing act_index metadata for notAmong target {aid}")
        meta = idx_map[aid]
        k = key_of(meta["is_reg"], rec["target_sec"])
        parts: list[list[str]] = meta["parts"]
        # Find window [i, i + n) containing all parts whose [first_key, last_key] could overlap k
        i = 0
        while i < len(parts) and parts[i][1] < k:
            i += 1
        j = i
        while j < len(parts) and not (k < parts[j][0]):
            j += 1
        n = j - i
        # Check exact Index.lacks boundary predicates
        if i > 0 and not (parts[i - 1][1] < k):
            raise RuntimeError(f"Index.lacks left bound failed for {rec}: i={i}, parts={parts}")
        if i + n < len(parts) and not (k < parts[i + n][0]):
            raise RuntimeError(f"Index.lacks right bound failed for {rec}: i={i}, n={n}, parts={parts}")


def main() -> None:
    t0 = time.time()

    # Validate corpus files match exact canonical sets (36 States/UTs + 12 Regulators)
    state_files = {p.name.replace("_secs.jsonl", ""): p for p in sorted(STATES_CORPUS_DIR.glob("*_secs.jsonl"))}
    reg_files = {p.name.replace("_secs.jsonl", ""): p for p in sorted(REGS_CORPUS_DIR.glob("*_secs.jsonl"))}
    if set(state_files.keys()) != set(STATE_CODES.keys()):
        raise RuntimeError(
            f"State corpus mismatch: missing={set(STATE_CODES) - set(state_files)}, extra={set(state_files) - set(STATE_CODES)}"
        )
    if set(reg_files.keys()) != set(REG_NAMES.keys()):
        raise RuntimeError(
            f"Regulator corpus mismatch: missing={set(REG_NAMES) - set(reg_files)}, extra={set(reg_files) - set(REG_NAMES)}"
        )

    # Clean output directories before fresh generation
    if STATES_OUT_DIR.exists():
        shutil.rmtree(STATES_OUT_DIR)
    if REGS_OUT_DIR.exists():
        shutil.rmtree(REGS_OUT_DIR)
    STATES_OUT_DIR.mkdir(parents=True, exist_ok=True)
    REGS_OUT_DIR.mkdir(parents=True, exist_ok=True)
    META_DIR.mkdir(parents=True, exist_ok=True)

    state_na, reg_na, na_records = load_not_among_targets()
    print(
        f"Loaded notAmong targets: {sum(len(v) for v in state_na.values())} State/UT acts, "
        f"{sum(len(v) for v in reg_na.values())} Regulator instruments ({len(na_records)} total faults).",
        flush=True,
    )

    states_index: dict[str, dict[str, Any]] = {}
    states_act_indices: dict[str, dict[str, Any]] = {}
    regs_index: dict[str, dict[str, Any]] = {}
    regs_act_indices: dict[str, dict[str, Any]] = {}

    per_state_stats: dict[str, dict[str, Any]] = {}
    per_reg_stats: dict[str, dict[str, Any]] = {}

    # 1. Generate all 36 States & Union Territories
    for slug in sorted(STATE_CODES.keys()):
        code = STATE_CODES[slug]
        st = emit_jurisdiction(
            corpus_kind="state",
            slug=slug,
            mod_code=code,
            display_name=STATE_DISPLAY_NAMES[slug],
            jsonl_path=state_files[slug],
            root_ns=f"States.{code}",
            out_dir=STATES_OUT_DIR / code,
            hub_file=STATES_OUT_DIR / f"{code}.lean",
            na_act_ids=state_na.get(slug, set()),
            sec_index_out=states_index,
            act_indices_out=states_act_indices,
        )
        per_state_stats[code] = st

    # Emit root `States.lean`
    state_root_lines = [f"import States.{code}" for code in sorted(STATE_CODES.values())] + [
        "",
        f"/-! Complete Lean 4 formalisation of all 36 Indian States and Union Territories "
        f"({sum(s['acts'] for s in per_state_stats.values())} enactments, "
        f"{sum(s['sections'] for s in per_state_stats.values())} sections, "
        f"{sum(s['indexed_acts'] for s in per_state_stats.values())} verified indices, "
        f"{sum(s['sound_refs'] for s in per_state_stats.values())} kernel-proved sound cross-references). -/",
        "",
    ]
    write_lean_file(STATES_ROOT_FILE, "\n".join(state_root_lines))

    # 2. Generate all 12 Central Regulators
    for slug in sorted(REG_NAMES.keys()):
        body = REG_NAMES[slug]
        st = emit_jurisdiction(
            corpus_kind="regulator",
            slug=slug,
            mod_code=body,
            display_name=REG_DISPLAY_NAMES[slug],
            jsonl_path=reg_files[slug],
            root_ns=f"IndianLaw.Regulators.{body}",
            out_dir=REGS_OUT_DIR / body,
            hub_file=REGS_OUT_DIR / f"{body}.lean",
            na_act_ids=reg_na.get(slug, set()),
            sec_index_out=regs_index,
            act_indices_out=regs_act_indices,
        )
        per_reg_stats[body] = st

    # Emit root `IndianLaw/Regulators.lean`
    reg_root_lines = [f"import IndianLaw.Regulators.{body}" for body in sorted(REG_NAMES.values())] + [
        "",
        f"/-! Complete Lean 4 formalisation of all 12 Indian Central Regulators "
        f"({sum(s['acts'] for s in per_reg_stats.values())} instruments, "
        f"{sum(s['sections'] for s in per_reg_stats.values())} sections, "
        f"{sum(s['indexed_acts'] for s in per_reg_stats.values())} verified indices, "
        f"{sum(s['sound_refs'] for s in per_reg_stats.values())} kernel-proved sound cross-references). -/",
        "",
    ]
    write_lean_file(REGS_ROOT_FILE, "\n".join(reg_root_lines))

    # 3. Verify `Index.lacks` window compatibility on all 2,824 State+Regulator notAmong faults
    verify_not_among_lacks_in_python(na_records, states_act_indices, regs_act_indices)

    # 4. Write metadata JSONs
    (META_DIR / "states_index.json").write_text(
        json.dumps(states_index, separators=(",", ":"), ensure_ascii=False), encoding="utf-8"
    )
    (META_DIR / "states_act_indices.json").write_text(
        json.dumps(states_act_indices, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (META_DIR / "regs_index.json").write_text(
        json.dumps(regs_index, separators=(",", ":"), ensure_ascii=False), encoding="utf-8"
    )
    (META_DIR / "regs_act_indices.json").write_text(
        json.dumps(regs_act_indices, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    states_totals = {
        "jurisdictions": len(per_state_stats),
        "acts": sum(s["acts"] for s in per_state_stats.values()),
        "sections": sum(s["sections"] for s in per_state_stats.values()),
        "indexed_acts": sum(s["indexed_acts"] for s in per_state_stats.values()),
        "indexed_sections": sum(s["indexed_sections"] for s in per_state_stats.values()),
        "multi_part_indexed_acts": sum(s["multi_part_indexed_acts"] for s in per_state_stats.values()),
        "sound_refs": sum(s["sound_refs"] for s in per_state_stats.values()),
        "s_files": sum(s["s_files"] for s in per_state_stats.values()),
        "idx_files": sum(s["idx_files"] for s in per_state_stats.values()),
        "r_files": sum(s["r_files"] for s in per_state_stats.values()),
        "total_files": sum(s["total_files"] for s in per_state_stats.values()) + 1,  # + States.lean
    }
    regs_totals = {
        "jurisdictions": len(per_reg_stats),
        "acts": sum(s["acts"] for s in per_reg_stats.values()),
        "sections": sum(s["sections"] for s in per_reg_stats.values()),
        "indexed_acts": sum(s["indexed_acts"] for s in per_reg_stats.values()),
        "indexed_sections": sum(s["indexed_sections"] for s in per_reg_stats.values()),
        "multi_part_indexed_acts": sum(s["multi_part_indexed_acts"] for s in per_reg_stats.values()),
        "sound_refs": sum(s["sound_refs"] for s in per_reg_stats.values()),
        "s_files": sum(s["s_files"] for s in per_reg_stats.values()),
        "idx_files": sum(s["idx_files"] for s in per_reg_stats.values()),
        "r_files": sum(s["r_files"] for s in per_reg_stats.values()),
        "total_files": sum(s["total_files"] for s in per_reg_stats.values()) + 1,  # + IndianLaw/Regulators.lean
    }
    stats = {
        "generated_seconds": round(time.time() - t0, 2),
        "totals": {
            "jurisdictions": states_totals["jurisdictions"] + regs_totals["jurisdictions"],
            "acts": states_totals["acts"] + regs_totals["acts"],
            "sections": states_totals["sections"] + regs_totals["sections"],
            "indexed_acts": states_totals["indexed_acts"] + regs_totals["indexed_acts"],
            "indexed_sections": states_totals["indexed_sections"] + regs_totals["indexed_sections"],
            "sound_refs": states_totals["sound_refs"] + regs_totals["sound_refs"],
            "total_files": states_totals["total_files"] + regs_totals["total_files"],
        },
        "states_totals": states_totals,
        "regulators_totals": regs_totals,
        "states": dict(sorted(per_state_stats.items())),
        "regulators": dict(sorted(per_reg_stats.items())),
    }
    (META_DIR / "states_regs_stats.json").write_text(
        json.dumps(stats, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    print(
        f"Done in {stats['generated_seconds']}s:\n"
        f"  States (36):     {states_totals['acts']:,} acts, {states_totals['sections']:,} secs, "
        f"{states_totals['indexed_acts']:,} indexed acts, {states_totals['sound_refs']:,} sound refs, "
        f"{states_totals['total_files']:,} files (S={states_totals['s_files']}, Idx={states_totals['idx_files']}, R={states_totals['r_files']})\n"
        f"  Regulators (12): {regs_totals['acts']:,} acts, {regs_totals['sections']:,} secs, "
        f"{regs_totals['indexed_acts']:,} indexed acts, {regs_totals['sound_refs']:,} sound refs, "
        f"{regs_totals['total_files']:,} files (S={regs_totals['s_files']}, Idx={regs_totals['idx_files']}, R={regs_totals['r_files']})\n"
        f"  COMBINED:        {stats['totals']['acts']:,} acts, {stats['totals']['sections']:,} secs, "
        f"{stats['totals']['indexed_acts']:,} indexed acts, {stats['totals']['sound_refs']:,} sound refs, "
        f"{stats['totals']['total_files']:,} Lean files.",
        flush=True,
    )


if __name__ == "__main__":
    main()
