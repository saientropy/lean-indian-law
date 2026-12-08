#!/usr/bin/env python3
"""Generate the Lean 4 Central Acts structure, verified indices, Repealed Act Registry,
sound cross-reference proofs, and Hohfeldian normative rule coverages for `lean-indian-law`.

Reads:
  build/corpus/central_secs.jsonl      (40,361 sections across 1,568 Central Acts)
  build/corpus/acts.jsonl              (instrument metadata)
  build/corpus/central_act_lookup.json (19 external repealed Central Acts)
  build/checks/faults_raw.jsonl        (all 21,720 corpus faults across 49 jurisdictions)
  build/const/const_index.json         (Constitution of India articles & schedules)
  build/rules/central_rules.jsonl      (31,825 in-force Central sections, 137,517 norms)

Writes:
  IndianLaw/Central/Idx/<ActMod>/S*.lean     (indexed Act shards <= 250 secs, IndexPart)
  IndianLaw/Central/Idx/<ActMod>/Index.lean  (complete verified Index per indexed Act)
  IndianLaw/Central/S*.lean                  (bulk remaining Central Acts, ~460-480 secs/file)
  IndianLaw/Central/RepealedRegistry.lean    (all repealed/superseded/external targets)
  IndianLaw/Central/Refs/R*.lean             (sound Central->Central & Central->Const refs)
  IndianLaw/Central.lean                     (root Central module)
  IndianLaw/Rules/Central/C*.lean            (31,825 Coverage records, ~350 secs/file)
  IndianLaw/Rules/Central.lean               (Central rules aggregator)
  IndianLaw/Rules.lean                       (root Rules module)
  build/lean_meta/central_index.json         (sid & repealed act_id -> Lean decl metadata)
  build/lean_meta/central_act_indices.json   (act_id -> verified Index metadata)
  build/lean_meta/central_stats.json         (exact counts & coverage stats)
"""

from __future__ import annotations

import json
import re
import shutil
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"
LEAN_META = BUILD / "lean_meta"
CENTRAL_DIR = ROOT / "IndianLaw" / "Central"
RULES_DIR = ROOT / "IndianLaw" / "Rules"

IDX_SHARD_MAX = 250
BULK_SHARD_TARGET = 470
REF_CHUNK_SIZE = 120
REF_FILE_CHUNKS = 4          # 480 refs per R*.lean file
RULES_PER_FILE = 350         # ~91 C*.lean files
RULES_BATCH_MAX_SECS = 40
RULES_BATCH_MAX_ITEMS = 180

STATUS_MAP = {
    "in-force": ".inForce",
    "inForce": ".inForce",
    "repealed": ".repealed",
    "omitted": ".omitted",
    "substituted": ".substituted",
    "superseded": ".superseded",
    "spent": ".spent",
    "struck-down": ".struckDown",
    "struckDown": ".struckDown",
    "not-yet-enforced": ".notYetEnforced",
    "notYetEnforced": ".notYetEnforced",
    "reserved": ".reserved",
    "unknown": ".unknown",
}

VALID_NKINDS = {
    "duty", "prohibition", "permission", "power", "right", "exemption",
    "definition", "penalty", "effect", "establishment", "appropriation",
    "procedure", "purpose", "other",
}

# 30 landmark flagship Central Acts (guaranteed verified Index + human-readable module names)
FLAGSHIP_30: dict[str, str] = {
    "IND_central_20062": "Bns2023",               # Bharatiya Nyaya Sanhita, 2023
    "IND_central_20099": "Bnss2023",              # Bharatiya Nagarik Suraksha Sanhita, 2023
    "IND_central_20063": "Bsa2023",               # Bharatiya Sakshya Adhiniyam, 2023
    "IND_REP_659_1860":  "Ipc1860",               # Indian Penal Code, 1860 (repealed)
    "IND_REP_971_1872":  "Iea1872",               # Indian Evidence Act, 1872 (repealed)
    "IND_central_2191":  "Cpc1908",               # Code of Civil Procedure, 1908
    "IND_central_2435":  "IncomeTax1961",         # Income-tax Act, 1961
    "IND_central_2114":  "Companies2013",         # Companies Act, 2013
    "IND_central_15689": "Cgst2017",              # Central Goods and Services Tax Act, 2017
    "IND_central_2187":  "Contract1872",          # Indian Contract Act, 1872
    "IND_central_1999":  "ItAct2000",             # Information Technology Act, 2000
    "IND_central_22037": "Dpdp2023",              # Digital Personal Data Protection Act, 2023
    "IND_central_2154":  "Ibc2016",               # Insolvency and Bankruptcy Code, 2016
    "IND_central_1890":  "Sebi1992",              # SEBI Act, 1992
    "IND_central_2398":  "Rbi1934",               # RBI Act, 1934
    "IND_central_2096":  "Rpa1951",               # Representation of the People Act, 1951
    "IND_central_1978":  "Arbitration1996",       # Arbitration and Conciliation Act, 1996
    "IND_central_1367":  "Copyright1957",         # Copyright Act, 1957
    "IND_central_1993":  "TradeMarks1999",        # Trade Marks Act, 1999
    "IND_central_2338":  "TransferProperty1882",  # Transfer of Property Act, 1882
    "IND_central_1583":  "SpecificRelief1963",    # Specific Relief Act, 1963
    "IND_central_1565":  "Limitation1963",        # Limitation Act, 1963
    "IND_central_2189":  "NegotiableInst1881",    # Negotiable Instruments Act, 1881
    "IND_central_1798":  "MotorVehicles1988",     # Motor Vehicles Act, 1988
    "IND_central_2058":  "Electricity2003",       # Electricity Act, 2003
    "IND_central_1392":  "Patents1970",           # Patents Act, 1970
    "IND_central_2475":  "Customs1962",           # Customs Act, 1962
    "IND_central_1988":  "Fema1999",              # FEMA, 1999
    "IND_central_2010":  "Competition2002",       # Competition Act, 2002
    "IND_central_2036":  "Pmla2002",              # PMLA, 2002
}

# Patterns checked by tools/audit.sh on raw .lean source
RE_AUDIT_STR = re.compile(r"\bsorry\b|native_decide|implemented_by|@\[extern")
RE_AUDIT_COMMENT = re.compile(r"\bsorry\b|native_decide|implemented_by|@\[extern|\baxiom\b", re.I)


def _escape_audit_match(m: re.Match[str]) -> str:
    """Replace the last character of a matched token with its Lean hex escape so the
    resulting Lean String value is byte-for-byte identical while never matching raw grep."""
    tok = m.group(0)
    return tok[:-1] + f"\\x{ord(tok[-1]):02x}"


def lean_str(s: str) -> str:
    """Emit a Lean 4 string literal preserving exact UTF-8 value and audit-safe raw text."""
    out_chars: list[str] = []
    for ch in s:
        if ch == "\\":
            out_chars.append("\\\\")
        elif ch == '"':
            out_chars.append('\\"')
        elif ch == "\n":
            out_chars.append("\\n")
        elif ch == "\r":
            out_chars.append("\\r")
        elif ch == "\t":
            out_chars.append("\\t")
        elif ord(ch) < 0x20:
            out_chars.append(f"\\x{ord(ch):02x}")
        else:
            out_chars.append(ch)
    escaped = "".join(out_chars)
    escaped = RE_AUDIT_STR.sub(_escape_audit_match, escaped)
    return '"' + escaped + '"'


def safe_comment(s: str) -> str:
    """Sanitize prose for Lean module/doc comments so it cannot break comment syntax or audit.sh."""
    s = s.replace("-/", "- /").replace("/-", "/ -").replace("\n", " ").replace("\r", " ")
    s = RE_AUDIT_COMMENT.sub("[redacted]", s)
    return s.strip()


def lean_status(st: str) -> str:
    return STATUS_MAP.get(st, ".unknown")


def guillemet(name: str) -> str:
    clean = name.replace("«", "").replace("»", "").replace("\n", "").replace("\r", "")
    return f"«{clean}»"


def key_of(is_reg: bool, num: str) -> str:
    """Exact Python mirror of `IndianLaw.keyOf`."""
    if is_reg:
        return num.split(".", 1)[0]
    i = 0
    while i < len(num) and "0" <= num[i] <= "9":
        i += 1
    return num[:i]


def act_mod_name(act_id: str) -> str:
    if act_id in FLAGSHIP_30:
        return FLAGSHIP_30[act_id]
    if act_id.startswith("IND_central_"):
        return "Act" + act_id[len("IND_central_"):]
    if act_id.startswith("IND_REP_"):
        return "Rep" + act_id[len("IND_REP_"):]
    if act_id.startswith("IND_SPENT_"):
        return "Spent" + act_id[len("IND_SPENT_"):]
    return "Act_" + re.sub(r"[^0-9A-Za-z_]", "_", act_id)


def format_subs(subs: list[list[str]]) -> str:
    if not subs:
        return "[]"
    return "[" + ", ".join(f"({lean_str(p)}, {lean_status(st)})" for p, st in subs) + "]"


def sim_index_lacks(parts_data: list[dict], is_reg: bool, num: str) -> tuple[bool, int, int]:
    """Exact Python simulation of `IndianLaw.Index.lacks` to verify every Central `notAmong`."""
    k = key_of(is_reg, num)
    # Find window [i, i+n) covering parts whose [first_key, last_key] could contain k
    i = 0
    while i < len(parts_data) and parts_data[i]["last_key"] < k:
        i += 1
    n = 0
    while i + n < len(parts_data) and not (k < parts_data[i + n]["first_key"]):
        n += 1
    # Check exact `Index.lacks` condition
    c1 = (i == 0) or (parts_data[i - 1]["last_key"] < k)
    c2 = (i + n >= len(parts_data)) or (k < parts_data[i + n]["first_key"])
    c3 = True
    for p in parts_data[i : i + n]:
        for gk, gnums in p["groups"]:
            if gk == k and num in gnums:
                c3 = False
                break
    return (c1 and c2 and c3), i, n


def main() -> None:
    t_start = time.time()
    print("[gen_central] Loading corpus, acts, faults, Constitution index, and Central rules...")

    # 1. Load Central sections
    secs: list[dict] = []
    with open(BUILD / "corpus" / "central_secs.jsonl", encoding="utf-8") as f:
        for line in f:
            secs.append(json.loads(line))
    sec_by_sid: dict[str, dict] = {s["sid"]: s for s in secs}
    secs_by_act: dict[str, list[dict]] = defaultdict(list)
    for s in secs:
        secs_by_act[s["act_id"]].append(s)
    assert len(sec_by_sid) == len(secs), "Duplicate sid detected in central_secs.jsonl"

    # Load acts metadata
    acts_meta: dict[str, dict] = {}
    with open(BUILD / "corpus" / "acts.jsonl", encoding="utf-8") as f:
        for line in f:
            a = json.loads(line)
            acts_meta[a["act_id"]] = a

    # Load external repealed acts lookup
    lookup = json.load(open(BUILD / "corpus" / "central_act_lookup.json", encoding="utf-8"))
    ext_rep_lookup: dict[str, dict] = {}
    for entry in lookup.get("external_repealed_acts", {}).values():
        ext_rep_lookup[entry["act_id"]] = entry

    # Load Constitution index
    const_idx_raw = json.load(open(BUILD / "const" / "const_index.json", encoding="utf-8"))
    const_by_sid: dict[str, dict] = {}
    for info in const_idx_raw["articles"].values():
        const_by_sid[info["id"]] = info
    for info in const_idx_raw["schedules"].values():
        const_by_sid[info["id"]] = info
    const_by_sid[const_idx_raw["preamble"]["id"]] = const_idx_raw["preamble"]

    # Load ALL faults across all 49 jurisdictions
    faults: list[dict] = []
    with open(BUILD / "checks" / "faults_raw.jsonl", encoding="utf-8") as f:
        for line in f:
            faults.append(json.loads(line))

    # Identify all Central acts targeted by `notAmong` across ALL 49 jurisdictions
    not_among_central_acts: set[str] = set()
    not_among_central_faults: list[dict] = []
    central_ref_fault_triples: set[tuple[str, str, str]] = set()
    for fl in faults:
        if fl["corpus"] == "central" and fl["family"] == "reference":
            central_ref_fault_triples.add(
                (fl["site_sid"], fl.get("target_sid") or "", fl.get("target_path") or "")
            )
        if fl["evidence_kind"] == "notAmong":
            tsid = fl.get("target_sid") or ""
            det = fl.get("detail") or {}
            tact = det.get("target_act_id") or ""
            if (tsid.startswith("/in/central/") or tact in secs_by_act) and tact in secs_by_act:
                not_among_central_acts.add(tact)
                not_among_central_faults.append(fl)

    # Validate flagship 30 exist
    for aid in FLAGSHIP_30:
        assert aid in secs_by_act, f"Flagship Act missing from central_secs.jsonl: {aid}"

    indexed_acts = sorted(not_among_central_acts | set(FLAGSHIP_30.keys()))
    indexed_act_set = set(indexed_acts)
    remaining_acts = sorted(a for a in secs_by_act if a not in indexed_act_set)

    # Verify unique module names for indexed acts
    mod_names = [act_mod_name(a) for a in indexed_acts]
    assert len(mod_names) == len(set(mod_names)), "Collision in indexed Act module names!"

    # Clean ONLY our owned output directories
    if CENTRAL_DIR.exists():
        shutil.rmtree(CENTRAL_DIR)
    if RULES_DIR.exists():
        shutil.rmtree(RULES_DIR)
    CENTRAL_DIR.mkdir(parents=True, exist_ok=True)
    (CENTRAL_DIR / "Idx").mkdir(parents=True, exist_ok=True)
    (CENTRAL_DIR / "Refs").mkdir(parents=True, exist_ok=True)
    (RULES_DIR / "Central").mkdir(parents=True, exist_ok=True)
    LEAN_META.mkdir(parents=True, exist_ok=True)

    # Metadata maps to populate
    central_index: dict[str, dict] = {}
    central_act_indices: dict[str, dict] = {}
    act_parts_sim: dict[str, list[dict]] = {}

    # Precompute subdivision position lookup tables for Ref & Coverage generation
    pos_first: dict[str, dict[str, int]] = {}
    pos_live: dict[str, dict[str, int]] = {}
    for s in secs:
        pf: dict[str, int] = {}
        pl: dict[str, int] = {}
        for idx, (p, st) in enumerate(s.get("subs", [])):
            pf.setdefault(p, idx)
            if st == "in-force":
                pl.setdefault(p, idx)
        pos_first[s["sid"]] = pf
        pos_live[s["sid"]] = pl

    const_pos_live: dict[str, dict[str, int]] = {}
    for csid, ci in const_by_sid.items():
        pl = {}
        for idx, (p, st) in enumerate(ci.get("subs", [])):
            if st == "in-force":
                pl.setdefault(p, idx)
        const_pos_live[csid] = pl

    # -----------------------------------------------------------------------
    # 2. Generate Indexed Central Acts: IndianLaw/Central/Idx/<ActMod>/{S*,Index}.lean
    # -----------------------------------------------------------------------
    indexed_part_modules: list[str] = []
    indexed_index_modules: list[str] = []
    indexed_sec_count = 0

    for aid in indexed_acts:
        amod = act_mod_name(aid)
        act_dir = CENTRAL_DIR / "Idx" / amod
        act_dir.mkdir(parents=True, exist_ok=True)
        pfx = f"/in/central/{aid}/s"
        title = safe_comment(acts_meta.get(aid, {}).get("title") or aid)

        act_secs = sorted(
            secs_by_act[aid],
            key=lambda s: (key_of(False, s["sec_num"]), s["sec_num"]),
        )
        # Group into contiguous key groups (never splitting a key group across shards)
        key_groups: list[tuple[str, list[dict]]] = []
        for s in act_secs:
            k = key_of(False, s["sec_num"])
            if not key_groups or key_groups[-1][0] != k:
                key_groups.append((k, [s]))
            else:
                key_groups[-1][1].append(s)

        shards: list[list[tuple[str, list[dict]]]] = []
        cur_groups: list[tuple[str, list[dict]]] = []
        cur_count = 0
        for kg in key_groups:
            gsize = len(kg[1])
            if cur_groups and cur_count + gsize > IDX_SHARD_MAX:
                shards.append(cur_groups)
                cur_groups = [kg]
                cur_count = gsize
            else:
                cur_groups.append(kg)
                cur_count += gsize
        if cur_groups:
            shards.append(cur_groups)

        # Flat lists of sections per shard for prev/next boundary IDs
        shard_secs_list: list[list[dict]] = [
            [s for _, slist in sh for s in slist] for sh in shards
        ]
        parts_bounds: list[list[str]] = []
        parts_sim: list[dict] = []

        for c, (sh_groups, sh_secs) in enumerate(zip(shards, shard_secs_list)):
            mod = f"IndianLaw.Central.Idx.{amod}.S{c}"
            lines = [
                "import IndianLaw.Kernel.Basic",
                "import IndianLaw.Kernel.Index",
                "",
                f"/-! {title} ({aid}) — Verified Index Shard {c} ({len(sh_secs)} sections). -/",
                "",
                f"namespace {mod}",
                "open IndianLaw",
                "",
                f"noncomputable def pfx : String := {lean_str(pfx)}",
                "",
            ]
            sec_names: list[str] = []
            for s in sh_secs:
                num = s["sec_num"]
                lname = guillemet(f"s{num}")
                sec_names.append(lname)
                subs_s = format_subs(s.get("subs", []))
                lines.append(
                    f"noncomputable def {lname} : Sec := ⟨pfx ++ {lean_str(num)}, {lean_status(s['status'])}, {subs_s}⟩"
                )
                central_index[s["sid"]] = {
                    "name": f"{mod}.{lname}",
                    "mod": mod,
                    "status": s["status"],
                    "subs": s.get("subs", []),
                }
                indexed_sec_count += 1

            prev_expr = (
                '""'
                if c == 0
                else f"pfx ++ {lean_str(shard_secs_list[c - 1][-1]['sec_num'])}"
            )
            next_expr = (
                '""'
                if c + 1 == len(shards)
                else f"pfx ++ {lean_str(shard_secs_list[c + 1][0]['sec_num'])}"
            )
            groups_lean = ", ".join(
                f"⟨{lean_str(k)}, [{', '.join(lean_str(s['sec_num']) for s in slist)}]⟩"
                for k, slist in sh_groups
            )
            lines += [
                "",
                f"noncomputable def secs : List Sec := [{', '.join(sec_names)}]",
                f"noncomputable def groups : List Group := [{groups_lean}]",
                f"noncomputable def part : IndexPart := ⟨false, pfx, {prev_expr}, {next_expr}, secs, groups, by decide +kernel⟩",
                "",
                f"end {mod}",
                "",
            ]
            (act_dir / f"S{c}.lean").write_text("\n".join(lines), encoding="utf-8")
            indexed_part_modules.append(mod)
            parts_bounds.append([sh_groups[0][0], sh_groups[-1][0]])
            parts_sim.append({
                "first_key": sh_groups[0][0],
                "last_key": sh_groups[-1][0],
                "groups": [(k, [s["sec_num"] for s in slist]) for k, slist in sh_groups],
            })

        # Emit Index.lean joining all parts
        idx_mod = f"IndianLaw.Central.Idx.{amod}.Index"
        idx_ns = f"IndianLaw.Central.Idx.{amod}"
        idx_lines = [f"import IndianLaw.Central.Idx.{amod}.S{c}" for c in range(len(shards))]
        part_refs = ", ".join(f"S{c}.part" for c in range(len(shards)))
        idx_lines += [
            "",
            f"/-! Complete kernel-verified section Index for {title} ({aid}, {len(act_secs)} sections across {len(shards)} shard(s)). -/",
            "",
            f"namespace {idx_ns}",
            "open IndianLaw",
            "",
            f"noncomputable def index : Index := ⟨false, {lean_str(pfx)}, [{part_refs}], by decide +kernel⟩",
            "",
            f"end {idx_ns}",
            "",
        ]
        (act_dir / "Index.lean").write_text("\n".join(idx_lines), encoding="utf-8")
        indexed_index_modules.append(idx_mod)

        central_act_indices[aid] = {
            "idx_name": f"{idx_ns}.index",
            "idx_mod": idx_mod,
            "pfx": pfx,
            "is_reg": False,
            "parts": parts_bounds,
        }
        act_parts_sim[aid] = parts_sim

    # Self-verify 100% of Central `notAmong` faults against our generated Indices!
    na_ok = 0
    for fl in not_among_central_faults:
        det = fl.get("detail") or {}
        tact = det["target_act_id"]
        tsec = det["target_sec"]
        ok, _, _ = sim_index_lacks(act_parts_sim[tact], False, tsec)
        assert ok, f"Index.lacks simulation failed for notAmong fault {fl['id']} ({tact} s.{tsec})"
        na_ok += 1
    print(f"[gen_central] Indexed Acts: {len(indexed_acts)} acts, {indexed_sec_count} secs, "
          f"{len(indexed_part_modules)} S-shards + {len(indexed_index_modules)} Index files; "
          f"verified {na_ok}/{len(not_among_central_faults)} Central notAmong targets.")

    # -----------------------------------------------------------------------
    # 3. Generate Bulk Remaining Central Acts: IndianLaw/Central/S0.lean..S*.lean
    # -----------------------------------------------------------------------
    bulk_shards: list[list[dict]] = []
    cur_bulk: list[dict] = []
    for aid in remaining_acts:
        act_secs = sorted(
            secs_by_act[aid],
            key=lambda s: (key_of(False, s["sec_num"]), s["sec_num"]),
        )
        if cur_bulk and len(cur_bulk) + len(act_secs) > BULK_SHARD_TARGET:
            bulk_shards.append(cur_bulk)
            cur_bulk = []
        # If a single remaining act exceeds BULK_SHARD_TARGET (e.g. Merchant Shipping 532), split cleanly
        for i in range(0, len(act_secs), BULK_SHARD_TARGET):
            chunk = act_secs[i : i + BULK_SHARD_TARGET]
            if cur_bulk and len(cur_bulk) + len(chunk) > BULK_SHARD_TARGET:
                bulk_shards.append(cur_bulk)
                cur_bulk = []
            cur_bulk.extend(chunk)
    if cur_bulk:
        bulk_shards.append(cur_bulk)

    bulk_modules: list[str] = []
    bulk_sec_count = 0
    for k, sh_secs in enumerate(bulk_shards):
        mod = f"IndianLaw.Central.S{k}"
        act_cnt = len({s["act_id"] for s in sh_secs})
        lines = [
            "import IndianLaw.Kernel.Basic",
            "",
            f"/-! Central Acts Structure Shard {k} ({len(sh_secs)} sections across {act_cnt} Acts). -/",
            "",
            f"namespace {mod}",
            "open IndianLaw",
            "",
        ]
        for s in sh_secs:
            lname = guillemet(f"{s['act_id']}__s{s['sec_num']}")
            subs_s = format_subs(s.get("subs", []))
            lines.append(
                f"noncomputable def {lname} : Sec := ⟨{lean_str(s['sid'])}, {lean_status(s['status'])}, {subs_s}⟩"
            )
            central_index[s["sid"]] = {
                "name": f"{mod}.{lname}",
                "mod": mod,
                "status": s["status"],
                "subs": s.get("subs", []),
            }
            bulk_sec_count += 1
        lines += ["", f"end {mod}", ""]
        (CENTRAL_DIR / f"S{k}.lean").write_text("\n".join(lines), encoding="utf-8")
        bulk_modules.append(mod)

    assert indexed_sec_count + bulk_sec_count == len(secs), "Section count mismatch!"
    print(f"[gen_central] Bulk Central Acts: {len(remaining_acts)} acts, {bulk_sec_count} secs in {len(bulk_modules)} shards.")

    # -----------------------------------------------------------------------
    # 4. Generate Repealed Act Registry: IndianLaw/Central/RepealedRegistry.lean
    # -----------------------------------------------------------------------
    # Collect:
    #   (a) All target_sids in repealedActRef not in central_secs (e.g. 20 superseded SEBI regs)
    #   (b) All 19 external repealed Central Acts + every EXT_REP_* target_sid in faults_raw
    #   (c) One representative act-level Sec for every distinct target_act_id in repealedActRef (145 acts)
    reg_entries: dict[str, dict] = {}  # lean_ident -> {sid, status, act_id, comment, index_keys}

    def add_reg_entry(ident_raw: str, sid: str, status: str, comment: str, keys: list[str]) -> str:
        ident = guillemet(re.sub(r"[^0-9A-Za-z_.\-]", "_", ident_raw))
        if ident not in reg_entries:
            reg_entries[ident] = {
                "sid": sid,
                "status": status,
                "comment": safe_comment(comment),
                "keys": set(keys),
            }
        else:
            reg_entries[ident]["keys"].update(keys)
        return ident

    # (a) External repealed Central Acts from central_act_lookup.json
    for aid, info in sorted(ext_rep_lookup.items()):
        act_sid = f"/in/central/{aid}"
        title = info.get("title") or aid
        rep_by = info.get("repealed_by") or "repealed"
        add_reg_entry(
            f"ext_{aid}",
            act_sid,
            "repealed",
            f"{title} ({rep_by})",
            [act_sid, aid],
        )

    # (b) Scan ALL faults in faults_raw.jsonl for repealedActRef & EXT_REP_* refToInactive
    rep_act_ref_faults = [fl for fl in faults if fl["evidence_kind"] == "repealedActRef"]
    rep_act_status_title: dict[str, tuple[str, str, str]] = {}

    for fl in faults:
        if fl["kind"] != "refToInactive":
            continue
        tsid = fl.get("target_sid") or ""
        det = fl.get("detail") or {}
        tact = det.get("target_act_id") or ""
        tstat = det.get("target_status") or "repealed"
        if tstat == "in-force":
            tstat = "repealed"
        ttitle = det.get("target_act_title") or tact or tsid

        if fl["evidence_kind"] == "repealedActRef":
            if tact and tact not in rep_act_status_title:
                # Determine representative act-level sid
                if tsid.startswith("/in/reg/"):
                    pfx_parts = tsid.split("/")[:5]
                    rep_sid = "/".join(pfx_parts)
                else:
                    rep_sid = f"/in/central/{tact}"
                rep_act_status_title[tact] = (tstat, ttitle, rep_sid)
            if tsid and tsid not in central_index:
                # Superseded SEBI regulation or any other target_sid missing from central_secs
                slug = re.sub(r"[^0-9A-Za-z_]", "_", tsid.strip("/"))
                add_reg_entry(
                    f"rep_{slug}",
                    tsid,
                    tstat,
                    f"{ttitle} ({tstat})",
                    [tsid],
                )
        elif tsid.startswith("/in/central/EXT_REP_"):
            if tsid != f"/in/central/{tact}":
                slug = re.sub(r"[^0-9A-Za-z_]", "_", tsid.strip("/"))
                add_reg_entry(
                    f"ext_{slug}",
                    tsid,
                    "repealed",
                    f"{ttitle} (external repealed provision)",
                    [tsid],
                )
            elif tact and tact not in ext_rep_lookup:
                add_reg_entry(
                    f"ext_{tact}",
                    tsid,
                    "repealed",
                    f"{ttitle} (external repealed Act)",
                    [tsid, tact],
                )

    # (c) Act-level representative Sec for all 145 target_act_ids in repealedActRef
    for tact, (tstat, ttitle, rep_sid) in sorted(rep_act_status_title.items()):
        keys = [tact]
        if rep_sid not in central_index:
            keys.append(rep_sid)
        add_reg_entry(
            f"act_{tact}",
            rep_sid,
            tstat,
            f"Repealed/superseded instrument: {ttitle} ({tstat})",
            keys,
        )

    reg_mod = "IndianLaw.Central.RepealedRegistry"
    reg_lines = [
        "import IndianLaw.Kernel.Basic",
        "",
        f"/-! Registry of Repealed Central Acts, External Pre-Corpus Repealed Acts (CrPC 1973, FERA 1973, "
        f"MRTP 1969, LAA 1894, Income-tax Act 1922, etc.), and Superseded SEBI Regulations referenced across "
        f"all 49 Indian jurisdictions ({len(reg_entries)} inactive entries). -/",
        "",
        f"namespace {reg_mod}",
        "open IndianLaw",
        "",
    ]
    all_reg_idents: list[str] = []
    for ident, info in sorted(reg_entries.items()):
        all_reg_idents.append(ident)
        reg_lines.append(f"/-- {info['comment']} -/")
        reg_lines.append(
            f"noncomputable def {ident} : Sec := ⟨{lean_str(info['sid'])}, {lean_status(info['status'])}, []⟩"
        )
        for key in info["keys"]:
            # Do not overwrite an existing full Central section entry in central_index
            if key not in central_index:
                central_index[key] = {
                    "name": f"{reg_mod}.{ident}",
                    "mod": reg_mod,
                    "status": info["status"],
                    "subs": [],
                }

    reg_lines += [
        "",
        f"noncomputable def allRepealed : List Sec := [{', '.join(all_reg_idents)}]",
        "",
        "theorem all_inactive : allRepealed.all (fun s => s.status != .inForce) = true := by decide +kernel",
        "",
        f"end {reg_mod}",
        "",
    ]
    (CENTRAL_DIR / "RepealedRegistry.lean").write_text("\n".join(reg_lines), encoding="utf-8")

    # Self-verify 100% of all 10,551 repealedActRef faults resolve in central_index to inactive Secs!
    rep_cov = 0
    for fl in rep_act_ref_faults:
        tsid = fl.get("target_sid") or ""
        tact = (fl.get("detail") or {}).get("target_act_id") or ""
        assert tsid in central_index, f"repealedActRef target_sid missing from central_index: {tsid}"
        assert central_index[tsid]["status"] != "in-force", f"repealedActRef target_sid is in-force: {tsid}"
        if tact:
            assert tact in central_index, f"repealedActRef target_act_id missing from central_index: {tact}"
            assert central_index[tact]["status"] != "in-force", f"repealedActRef target_act_id is in-force: {tact}"
        rep_cov += 1
    print(f"[gen_central] RepealedRegistry: {len(reg_entries)} entries; "
          f"verified {rep_cov}/{len(rep_act_ref_faults)} repealedActRef targets (100%).")

    # -----------------------------------------------------------------------
    # 5. Sound Central Cross-References: IndianLaw/Central/Refs/R0.lean..R*.lean
    # -----------------------------------------------------------------------
    sound_refs: list[tuple[str, str, int | None, str, str, int | None, str, str, str]] = []
    # Each entry: (src_sid, src_path, src_idx, dst_sid, dst_path, dst_idx, src_mod, dst_mod, kind)
    seen_refs: set[tuple[str, str, str, str]] = set()
    ref_kind_counts: Counter[str] = Counter()

    for s in secs:
        ssid = s["sid"]
        sinfo = central_index[ssid]
        smod = sinfo["mod"]
        for r in s.get("refs", []):
            if r.get("historical"):
                continue
            rkind = r.get("kind") or ""
            spath = r.get("src_path") or ""
            tpath = r.get("target_path") or ""
            if rkind == "intra_sec":
                if s["status"] != "in-force" or tpath == "":
                    continue
                tsid = ssid
            else:
                tsid = r.get("target_sid") or ""
                if not tsid:
                    continue

            # Exclude anything flagged as a reference fault
            if (ssid, tsid, tpath) in central_ref_fault_triples:
                continue

            # Validate src Loc.valid
            if spath == "":
                sidx: int | None = None
            else:
                if spath not in pos_first[ssid]:
                    continue
                sidx = pos_first[ssid][spath]

            # Validate dst Loc.inForce
            if tsid.startswith("/in/central/"):
                ds = sec_by_sid.get(tsid)
                if not ds or ds["status"] != "in-force":
                    continue
                if tpath == "":
                    didx: int | None = None
                else:
                    if tpath not in pos_live[tsid]:
                        continue
                    didx = pos_live[tsid][tpath]
                dmod = central_index[tsid]["mod"]
            elif tsid.startswith("/in/const/"):
                ci = const_by_sid.get(tsid)
                if not ci or ci["status"] != "in-force":
                    continue
                if tpath == "":
                    didx = None
                else:
                    if tpath not in const_pos_live[tsid]:
                        continue
                    didx = const_pos_live[tsid][tpath]
                # Use IndianLaw.Const.Text for articles/preamble, IndianLaw.Const.Schedules for schedules
                dmod = "IndianLaw.Const.Schedules" if tsid.startswith("/in/const/sch") else "IndianLaw.Const.Text"
            else:
                continue

            rkey = (ssid, spath, tsid, tpath)
            if rkey in seen_refs:
                continue
            seen_refs.add(rkey)
            sound_refs.append((ssid, spath, sidx, tsid, tpath, didx, smod, dmod, rkind))
            ref_kind_counts[rkind] += 1

    # Sort to cluster imports tightly (Constitution refs grouped cleanly, then Central by (src_mod, dst_mod))
    sound_refs.sort(key=lambda x: (0 if x[8] == "const" else 1, x[6], x[7], x[0], x[3], x[4]))

    def fmt_loc(sid: str, path: str, idx: int | None) -> str:
        if sid.startswith("/in/const/"):
            name = const_by_sid[sid]["lean_name"]
        else:
            name = central_index[sid]["name"]
        idx_s = "none" if idx is None else f"(some {idx})"
        return f"⟨{name}, {lean_str(path)}, {idx_s}⟩"

    ref_file_size = REF_CHUNK_SIZE * REF_FILE_CHUNKS
    ref_modules: list[str] = []
    for fidx in range(0, len(sound_refs), ref_file_size):
        file_refs = sound_refs[fidx : fidx + ref_file_size]
        rnum = fidx // ref_file_size
        mod = f"IndianLaw.Central.Refs.R{rnum}"
        imports = sorted({x[6] for x in file_refs} | {x[7] for x in file_refs})
        lines = ["import IndianLaw.Kernel.Basic"] + [f"import {m}" for m in imports] + [
            "",
            f"/-! Verified Sound Central Cross-References Shard {rnum} ({len(file_refs)} live references). -/",
            "",
            f"namespace {mod}",
            "open IndianLaw",
            "",
        ]
        for cidx in range(0, len(file_refs), REF_CHUNK_SIZE):
            chunk = file_refs[cidx : cidx + REF_CHUNK_SIZE]
            k = cidx // REF_CHUNK_SIZE
            body = ",\n  ".join(
                f"⟨{fmt_loc(a, ap, ai)}, {fmt_loc(b, bp, bi)}⟩"
                for a, ap, ai, b, bp, bi, _, _, _ in chunk
            )
            lines.append(f"noncomputable def refs{k} : List Ref := [\n  {body}]")
            lines.append(f"theorem ok{k} : refs{k}.all Ref.ok = true := by decide +kernel")
            lines.append("")
        lines += [f"end {mod}", ""]
        (CENTRAL_DIR / "Refs" / f"R{rnum}.lean").write_text("\n".join(lines), encoding="utf-8")
        ref_modules.append(mod)

    print(f"[gen_central] Sound Refs: {len(sound_refs)} refs ({dict(ref_kind_counts)}) in {len(ref_modules)} files.")

    # -----------------------------------------------------------------------
    # 6. Root IndianLaw/Central.lean
    # -----------------------------------------------------------------------
    all_central_root_imports = (
        sorted(indexed_index_modules)
        + sorted(bulk_modules, key=lambda m: int(m.rsplit("S", 1)[1]))
        + [reg_mod]
        + sorted(ref_modules, key=lambda m: int(m.rsplit("R", 1)[1]))
    )
    central_root_lines = (
        [f"import {m}" for m in all_central_root_imports]
        + [
            "",
            f"/-! Root module for ALL {len(secs_by_act)} Central Acts ({len(secs)} sections), "
            f"{len(indexed_acts)} kernel-verified Act Indices, Repealed Act Registry ({len(reg_entries)} entries), "
            f"and {len(sound_refs)} kernel-proved live Central cross-references. -/",
            "",
        ]
    )
    (ROOT / "IndianLaw" / "Central.lean").write_text("\n".join(central_root_lines), encoding="utf-8")

    # -----------------------------------------------------------------------
    # 7. Hohfeldian Normative Rules: IndianLaw/Rules/Central/C0.lean..C*.lean
    # -----------------------------------------------------------------------
    rules_rows: list[dict] = []
    with open(BUILD / "rules" / "central_rules.jsonl", encoding="utf-8") as f:
        for line in f:
            rules_rows.append(json.loads(line))

    # Sort by (sec_mod, sid) so each C*.lean imports minimal structure shards!
    rules_rows.sort(key=lambda r: (central_index[r["sid"]]["mod"], r["sid"]))

    rules_modules: list[str] = []
    rules_total_items = 0
    rules_total_norms = 0
    rules_total_refs = 0

    for fidx in range(0, len(rules_rows), RULES_PER_FILE):
        file_rows = rules_rows[fidx : fidx + RULES_PER_FILE]
        cnum = fidx // RULES_PER_FILE
        mod = f"IndianLaw.Rules.Central.C{cnum}"

        imports_set: set[str] = set()
        defs_lines: list[str] = []
        cov_entries: list[tuple[str, int]] = []  # (cov_var_name, item_count)
        used_vars: set[str] = set()

        for row in file_rows:
            sid = row["sid"]
            sinfo = central_index[sid]
            sv = sinfo["name"]
            imports_set.add(sinfo["mod"])
            pf = pos_first[sid]

            item_strs: list[str] = []
            item_idxs: list[int | None] = []

            for it in row["items"]:
                p = it["path"]
                if p == "":
                    idx_val: int | None = None
                    idx_s = "none"
                else:
                    assert p in pf, f"Rule item path {p!r} missing in {sid}"
                    idx_val = pf[p]
                    idx_s = f"(some {idx_val})"
                item_idxs.append(idx_val)
                rules_total_items += 1

                norm_strs: list[str] = []
                for n in it["rules"]:
                    rules_total_norms += 1
                    nk = n["kind"]
                    assert nk in VALID_NKINDS, f"Invalid NKind {nk!r} in {sid}"
                    fields = [
                        f"kind := .{nk}",
                        f"who := {lean_str(n.get('who') or '')}",
                        f"what := {lean_str(n.get('what') or '')}",
                    ]
                    if n.get("cond"):
                        fields.append("cond := [" + ", ".join(lean_str(x) for x in n["cond"]) + "]")
                    if n.get("exc"):
                        fields.append("exc := [" + ", ".join(lean_str(x) for x in n["exc"]) + "]")
                    if n.get("when"):
                        fields.append(f"when := {lean_str(n['when'])}")
                    if n.get("amt"):
                        fields.append(f"amt := {lean_str(n['amt'])}")
                    if n.get("scope"):
                        fields.append(f"scope := {lean_str(n['scope'])}")
                    nrefs = n.get("refs") or []
                    if nrefs:
                        ref_locs: list[str] = []
                        for rsid in nrefs:
                            if rsid in central_index:
                                rinfo = central_index[rsid]
                                imports_set.add(rinfo["mod"])
                                ref_locs.append(f'⟨{rinfo["name"]}, "", none⟩')
                                rules_total_refs += 1
                            elif rsid in const_by_sid:
                                ci = const_by_sid[rsid]
                                rmod = "IndianLaw.Const.Schedules" if rsid.startswith("/in/const/sch") else "IndianLaw.Const.Text"
                                imports_set.add(rmod)
                                ref_locs.append(f'⟨{ci["lean_name"]}, "", none⟩')
                                rules_total_refs += 1
                            else:
                                raise AssertionError(f"Rule ref {rsid} missing from index in {sid}")
                        fields.append("refs := [" + ", ".join(ref_locs) + "]")
                    fields.append(f"quote := {lean_str(n.get('quote') or '')}")
                    if n.get("has_proviso"):
                        fields.append("hasProviso := true")
                    if n.get("has_non_obstante"):
                        fields.append("hasNonObstante := true")
                    norm_strs.append("{ " + ", ".join(fields) + " }")

                read_part = "" if it.get("read", True) else ", read := false"
                item_strs.append(
                    f"{{ loc := ⟨{sv}, {lean_str(p)}, {idx_s}⟩, rules := [{', '.join(norm_strs)}]{read_part} }}"
                )

            # Validate worded subsequence invariant before emitting
            w_idxs: list[int | None] = []
            w_strs: list[str] = []
            for wp in row["worded"]:
                if wp == "":
                    w_idxs.append(None)
                    w_strs.append("none")
                else:
                    assert wp in pf, f"Rule worded path {wp!r} missing in {sid}"
                    wi = pf[wp]
                    w_idxs.append(wi)
                    w_strs.append(f"some {wi}")
            # Exact subseq check
            j = 0
            for ii in item_idxs:
                if j < len(w_idxs) and w_idxs[j] == ii:
                    j += 1
            assert j == len(w_idxs), f"Coverage.complete invariant failed for {sid}"

            base_var = "cov_" + re.sub(r"[^0-9A-Za-z_]", "_", f"{row['act_id']}_s{row['sec_num']}")
            cvar = base_var
            suffix = 1
            while cvar in used_vars:
                cvar = f"{base_var}_{suffix}"
                suffix += 1
            used_vars.add(cvar)

            defs_lines.append(
                f"noncomputable def {cvar} : Coverage := "
                f"{{ sec := {sv}, items := [{', '.join(item_strs)}], worded := [{', '.join(w_strs)}] }}"
            )
            cov_entries.append((cvar, len(item_strs)))

        # Pack coverages into proof batches (<= 40 secs and <= 180 items per theorem)
        batches: list[list[str]] = []
        cur_batch: list[str] = []
        cur_items = 0
        for cvar, icnt in cov_entries:
            if cur_batch and (len(cur_batch) >= RULES_BATCH_MAX_SECS or cur_items + icnt > RULES_BATCH_MAX_ITEMS):
                batches.append(cur_batch)
                cur_batch = [cvar]
                cur_items = icnt
            else:
                cur_batch.append(cvar)
                cur_items += icnt
        if cur_batch:
            batches.append(cur_batch)

        lines = (
            ["import IndianLaw.Kernel.Basic", "import IndianLaw.Kernel.Norm"]
            + [f"import {m}" for m in sorted(imports_set)]
            + [
                "",
                f"/-! Hohfeldian Normative Rules — Central Acts Shard {cnum} ({len(file_rows)} sections, "
                f"{sum(ic for _, ic in cov_entries)} items). -/",
                "",
                f"namespace {mod}",
                "open IndianLaw",
                "",
            ]
            + defs_lines
            + [""]
        )
        for bi, bvars in enumerate(batches):
            lines.append(f"noncomputable def batch{bi} : List Coverage := [{', '.join(bvars)}]")
            lines.append(f"theorem ok{bi} : batch{bi}.all Coverage.ok = true := by decide +kernel")
            lines.append(f"theorem complete{bi} : batch{bi}.all Coverage.complete = true := by decide +kernel")
        lines += ["", f"end {mod}", ""]
        (RULES_DIR / "Central" / f"C{cnum}.lean").write_text("\n".join(lines), encoding="utf-8")
        rules_modules.append(mod)

    # Emit IndianLaw/Rules/Central.lean and IndianLaw/Rules.lean
    rules_central_lines = [f"import {m}" for m in rules_modules] + [
        "",
        f"/-! Complete Hohfeldian Rule Layer for Central Acts ({len(rules_rows)} in-force sections, "
        f"{rules_total_norms} kernel-verified norms across {len(rules_modules)} shards). -/",
        "",
    ]
    (RULES_DIR / "Central.lean").write_text("\n".join(rules_central_lines), encoding="utf-8")
    (ROOT / "IndianLaw" / "Rules.lean").write_text(
        "import IndianLaw.Rules.Central\n\n"
        "/-! Root Hohfeldian Normative Rules module for `lean-indian-law`. -/\n",
        encoding="utf-8",
    )
    print(f"[gen_central] Rules: {len(rules_rows)} sections, {rules_total_items} items, "
          f"{rules_total_norms} norms, {rules_total_refs} verified rule refs in {len(rules_modules)} files.")

    # -----------------------------------------------------------------------
    # 8. Export Metadata JSONs to build/lean_meta/
    # -----------------------------------------------------------------------
    (LEAN_META / "central_index.json").write_text(
        json.dumps(central_index, separators=(",", ":")), encoding="utf-8"
    )
    (LEAN_META / "central_act_indices.json").write_text(
        json.dumps(central_act_indices, indent=2), encoding="utf-8"
    )

    total_central_modules = (
        len(indexed_part_modules)
        + len(indexed_index_modules)
        + len(bulk_modules)
        + 1  # RepealedRegistry
        + len(ref_modules)
        + 1  # IndianLaw/Central.lean
    )
    total_rules_modules = len(rules_modules) + 2  # Central.lean + Rules.lean

    stats = {
        "total_acts": len(secs_by_act),
        "total_sections": len(secs),
        "total_subdivisions": sum(len(s.get("subs", [])) for s in secs),
        "indexed_acts": len(indexed_acts),
        "indexed_not_among_acts": len(not_among_central_acts),
        "indexed_flagship_acts": len(FLAGSHIP_30),
        "indexed_sections": indexed_sec_count,
        "indexed_part_modules": len(indexed_part_modules),
        "indexed_index_modules": len(indexed_index_modules),
        "bulk_acts": len(remaining_acts),
        "bulk_sections": bulk_sec_count,
        "bulk_modules": len(bulk_modules),
        "repealed_registry_entries": len(reg_entries),
        "repealed_act_ref_faults_covered": rep_cov,
        "repealed_act_ref_faults_total": len(rep_act_ref_faults),
        "not_among_central_faults_covered": na_ok,
        "not_among_central_faults_total": len(not_among_central_faults),
        "central_index_keys": len(central_index),
        "sound_refs_total": len(sound_refs),
        "sound_refs_by_kind": dict(ref_kind_counts),
        "ref_modules": len(ref_modules),
        "rules_sections": len(rules_rows),
        "rules_items": rules_total_items,
        "rules_norms": rules_total_norms,
        "rules_verified_refs": rules_total_refs,
        "rules_modules": len(rules_modules),
        "total_central_modules": total_central_modules,
        "total_rules_modules": total_rules_modules,
        "total_lean_files": total_central_modules + total_rules_modules,
        "elapsed_seconds": round(time.time() - t_start, 2),
    }
    (LEAN_META / "central_stats.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
    print("[gen_central] DONE:", json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()
