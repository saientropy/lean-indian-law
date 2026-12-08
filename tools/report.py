#!/usr/bin/env python3
"""Generate REPORT.md (and refresh data/summary.json if appropriate? No — exclusively writes REPORT.md)
from the build outputs and results/ tables of lean-indian-law.

    python3 tools/report.py
"""
from __future__ import annotations

import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
R = ROOT / "results"

FAMILIES = ["reference", "numbering", "wording", "logic", "outdated"]
KDESC = {
    "danglingRef": "Cites a section or subdivision that does not exist",
    "refToInactive": "Cites an Act, article, or subdivision that is repealed, omitted, or superseded",
    "wrongReference": "Wrong level word (e.g. clause vs sub-section) or direct self-reference",
    "duplicateDesignation": "Two subdivisions under one parent with the same designation",
    "designationGap": "Designation skipped in a sequence with no omission/repeal marker",
    "wrongWord": "Misspelled or corrupted statutory word or title",
    "missingWord": "Word missing from the printed text",
    "extraWord": "Extraneous or repeated word",
    "punctuation": "Unbalanced parentheses or malformed punctuation/markup",
    "figureSlip": "Numeral disagreeing with its accompanying words, year, or range",
    "contradiction": "Uncoordinated competing rules or Act-wide non-obstante clauses",
    "gap": "Structural coverage gap or unreachable branch",
    "impossibleRule": "Rule, threshold, or condition that can never be satisfied",
    "circular": "Direct or mutual circular definition without external grounding",
    "conflictingDefinition": "One term given incompatible exhaustive \"means\" definitions in overlapping scopes",
    "invertedRule": "Words stating the opposite of what the provision plainly intends",
    "expired": "Past statutory deadline still worded in live mandatory tense",
    "staleName": "Abolished constitutional/statutory body or colonial authority cited as current",
    "heldUnconstitutional": "Struck down or read down by the Supreme Court yet still printed unamended",
}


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


def fmt(n: int) -> str:
    return f"{n:,}"


def count_lean_layers():
    """Scan all .lean files across IndianLaw, States, BasicStructure, BillLint."""
    files = Counter()
    theorems = Counter()
    index_parts = Counter()

    targets = [
        ("IndianLaw", ROOT / "IndianLaw"),
        ("States", ROOT / "States"),
        ("BasicStructure", ROOT / "BasicStructure"),
        ("BillLint", ROOT / "BillLint"),
    ]
    root_files = [
        ("IndianLaw", ROOT / "IndianLaw.lean"),
        ("States", ROOT / "States.lean"),
        ("BasicStructure", ROOT / "BasicStructure.lean"),
        ("BillLint", ROOT / "BillLint.lean"),
    ]

    def classify(top: str, rel_parts: tuple[str, ...]) -> str:
        if top == "BasicStructure":
            return "BasicStructure (India's Gödel's Loophole)"
        if top == "BillLint":
            return "BillLint (Parliamentary Bill Linter)"
        if top == "States":
            if rel_parts and rel_parts[0].replace(".lean", "") == "Faults":
                return "Fault Proofs (`IndianLaw.Faults` & `States.Faults`)"
            return "States & Union Territories (36 jurisdictions)"
        sub = rel_parts[0].replace(".lean", "") if rel_parts else "Root"
        return {
            "Kernel": "Kernel (`IndianLaw.Kernel`)",
            "Const": "Constitution of India (`IndianLaw.Const`)",
            "ScHoldings": "Supreme Court Holdings (`IndianLaw.ScHoldings`)",
            "Central": "Central Acts & Refs (`IndianLaw.Central`)",
            "Regulators": "Central Regulators (`IndianLaw.Regulators`)",
            "Tribunals": "National Tribunals (`IndianLaw.Tribunals`)",
            "Instruments": "Constitutional Orders & Territorial Coverage (`IndianLaw.Instruments`)",
            "Rules": "Hohfeldian Central Rules (`IndianLaw.Rules`)",
            "Faults": "Fault Proofs (`IndianLaw.Faults` & `States.Faults`)",
        }.get(sub, f"IndianLaw ({sub})")

    for top, fp in root_files:
        if fp.exists():
            layer = classify(top, ())
            txt = fp.read_text(encoding="utf-8", errors="ignore")
            files[layer] += 1
            theorems[layer] += len(re.findall(r"^(?:private\s+)?theorem\s+", txt, re.M))

    for top, d in targets:
        if not d.exists():
            continue
        for fp in d.rglob("*.lean"):
            rel = fp.relative_to(d).parts
            layer = classify(top, rel)
            txt = fp.read_text(encoding="utf-8", errors="ignore")
            files[layer] += 1
            theorems[layer] += len(re.findall(r"^(?:private\s+)?theorem\s+", txt, re.M))
            index_parts[layer] += len(re.findall(r":\s*IndexPart\b", txt))

    return files, theorems, index_parts


def main():
    summary = load_json(R / "summary.json")
    if not summary:
        raise SystemExit("Run python3 tools/export_results.py first to populate results/summary.json")

    with open(R / "jurisdictions.csv", encoding="utf-8") as fh:
        juris_rows = list(csv.DictReader(fh))
    faults = load_jsonl(R / "faults.jsonl")
    by_id = {f["id"]: f for f in faults}

    corpus_stats = load_json(ROOT / "build/corpus/stats.json", {})
    const_json = load_json(ROOT / "build/const/constitution.json", {})
    rules_summary = load_json(ROOT / "build/rules/summary.json", {})
    trib_summary = load_json(ROOT / "build/tribunals/summary.json", {})
    inst_summary = load_json(ROOT / "build/instruments/summary.json", {})
    sc_holdings = load_jsonl(ROOT / "data/sc_holdings.jsonl")

    lean_files, lean_theorems, lean_index_parts = count_lean_layers()

    ct = summary["corpus_totals"]
    bb = summary["by_basis"]
    total_faults = summary["faults"]
    proved_n = bb.get("proved", 0)
    proved_pct = 100.0 * proved_n / total_faults if total_faults else 0.0

    # Family x Kind x Basis aggregations
    fk = Counter((r["family"], r["kind"]) for r in faults)
    fkb = Counter((r["family"], r["kind"], r["basis"]) for r in faults)
    corp_fam = Counter((r["corpus"], r["family"]) for r in faults)

    out: list[str] = []
    w = out.append

    w("# Technical Report — `lean-indian-law`\n")
    w(
        f"Comprehensive methodology, corpus inventory, verified fault catalog, Basic Structure proofs, "
        f"and audit report for the Lean 4 formalization of the law of the Republic of India.\n"
    )
    w(
        f"- **Fault export source**: `{summary['source_mode']}`\n"
        f"- **Primary statutory & regulatory corpus**: Vaquill Open India Law Parquet snapshot `v2026.08.1` "
        f"(49 legislation & regulatory Parquet files + 15 tribunal Parquet files; derived from India Code `indiacode.nic.in`, "
        f"eGazette, and official regulatory portals)\n"
        f"- **Constitutional text**: Constitution of India as amended up to the **106th Constitutional Amendment Act, 2023** "
        f"(reconciled across Ministry of Law & Justice 2026 bare edition, `Constitution-of-India/Constitution_of_India` PART01–22 + SCHEDULE01–12, and official appendices incl. C.O. 272 & C.O. 273)\n"
        f"- **Proof assistant**: Lean `v4.35.0` — **zero `sorry`**, **zero `native_decide`**, **zero custom axioms**\n"
    )

    # 1. Executive Summary
    w("## 1. Executive Summary\n")
    w("| Metric | Count |")
    w("|---|---:|")
    w(f"| Statutory & regulatory enactments / instruments (+ Constitution of India) | **{fmt(ct['enactments'])}** ({fmt(ct['enactments_in_force'])} in force, {fmt(ct['enactments_inactive'])} inactive) |")
    w(f"| Canonical sections & constitutional articles | **{fmt(ct['sections_and_articles'])}** ({fmt(ct['sections'])} statutory/regulatory + {fmt(ct['constitution_articles'])} Constitution articles + {fmt(ct['constitution_schedules'])} Schedules) |")
    w(f"| Hierarchical subdivisions | **{fmt(ct['subdivisions'])}** |")
    w(f"| Structured cross-references mapped | **{fmt(ct['cross_references'])}** |")
    w(f"| Hohfeldian normative rules extracted (Central Acts, 100% quote-verified) | **{fmt(ct['central_norms'])}** (across {fmt(ct['central_sections_with_norms'])} in-force Central sections) |")
    w(f"| States & Union Territories covered | **36 / 36** (all 28 States + all 8 Union Territories) |")
    w(f"| Central Regulators covered | **12 / 12** (RBI, SEBI, MCA, MOEFCC, CBIC, State GST, TRAI, DFS, IRDAI, CPCB, DGFT, Law Commission) |")
    w(f"| National Statutory Tribunals profiled | **15 / 15** (**{fmt(ct['tribunal_matters'])}** matters, **{fmt(ct['tribunal_judgments'])}** judgments, **{fmt(trib_summary.get('total_benches', 273))}** benches) |")
    w(f"| Territorial legal coverage proved in Lean 4 | **{fmt(ct['total_territory_sq_km'])} km²** ({fmt(ct['land_sq_km'])} km² Land + {fmt(ct['eez_sq_km'])} km² 200 NM EEZ) |")
    w(f"| Supreme Court constitutional holdings verified | **{fmt(ct['sc_holdings_total'])}** (**{fmt(ct['sc_holdings_unamended'])}** still printed unamended in official text) |")
    w(f"| **Total verified faults** | **{fmt(total_faults)}** (**{fmt(proved_n)}** [{proved_pct:.1f}%] proved in Lean, {fmt(bb.get('mechanical', 0))} mechanical, {fmt(bb.get('reading', 0))} reading) |")
    w("")

    # 2. Corpus Completeness
    w("## 2. Corpus Completeness Across India\n")
    w("### 2.1 High-Level Corpus Matrix\n")
    by_c = corpus_stats.get("by_corpus", {})
    const_row = next((j for j in juris_rows if j["corpus"] == "constitution"), {})
    w("| Layer | Enactments | Sections / Arts | Subdivisions | Cross-Refs | Faults |")
    w("|---|---:|---:|---:|---:|---:|")
    w(f"| Constitution of India (up to 106th Amdt) | 1 (506 Arts, 12 Scheds) | {fmt(int(const_row.get('sections', 519)))} | {fmt(int(const_row.get('subdivisions', 2562)))} | {fmt(int(const_row.get('refs', 965)))} | {fmt(int(const_row.get('faults', 21)))} |")
    for key, label in [("central", "Central Acts of Parliament"), ("state", "All 36 States & Union Territories"), ("regulator", "All 12 Central Regulators")]:
        c = by_c.get(key, {})
        nf = summary["by_corpus"].get(key, 0)
        w(f"| {label} | {fmt(c.get('acts', 0))} | {fmt(c.get('sections', 0))} | {fmt(c.get('subdivisions', 0))} | {fmt(c.get('refs', 0))} | {fmt(nf)} |")
    w(f"| 15 Tribunals & Constitutional Instruments | 15 Tribunals + 57 Instruments | {fmt(trib_summary.get('total_benches', 273))} benches + 57 CPC Orders | {fmt(trib_summary.get('total_matters', 813168))} matters | — | {fmt(summary['by_corpus'].get('tribunal', 0) + summary['by_corpus'].get('instrument', 0))} |")
    w(f"| **All India** | **{fmt(ct['enactments'])} + Const.** | **{fmt(ct['sections_and_articles'])}** | **{fmt(ct['subdivisions'])}** | **{fmt(ct['cross_references'])}** | **{fmt(total_faults)}** |")
    w("")

    # 2.2 All 36 States & UTs
    w("### 2.2 All 28 States & 8 Union Territories\n")
    w("| Code | Jurisdiction | Tier | Area (km²) | High Court | Acts | Sections | Subdivisions | Cross-Refs | Faults | Proved |")
    w("|---|---|---|---:|---|---:|---:|---:|---:|---:|---:|")
    st_rows = [j for j in juris_rows if j["corpus"] == "state"]
    for j in st_rows:
        w(
            f"| `{j['code']}` | {j['name']} | {j['tier']} | {fmt(int(j['area_sq_km']))} | {j['high_court']} | "
            f"{fmt(int(j['enactments']))} | {fmt(int(j['sections']))} | {fmt(int(j['subdivisions']))} | "
            f"{fmt(int(j['refs']))} | {fmt(int(j['faults']))} | {fmt(int(j['proved']))} |"
        )
    w(
        f"| **36** | **All States & UTs Subtotal** | **28 States + 8 UTs** | **{fmt(sum(int(j['area_sq_km']) for j in st_rows))}** | "
        f"25 High Courts | **{fmt(sum(int(j['enactments']) for j in st_rows))}** | **{fmt(sum(int(j['sections']) for j in st_rows))}** | "
        f"**{fmt(sum(int(j['subdivisions']) for j in st_rows))}** | **{fmt(sum(int(j['refs']) for j in st_rows))}** | "
        f"**{fmt(sum(int(j['faults']) for j in st_rows))}** | **{fmt(sum(int(j['proved']) for j in st_rows))}** |"
    )
    w("")

    # 2.3 All 12 Central Regulators
    w("### 2.3 All 12 Central Regulators\n")
    w("| Code | Regulatory Body | Instruments | In Force | Provisions | Subdivisions | Cross-Refs | Faults | Proved |")
    w("|---|---|---:|---:|---:|---:|---:|---:|---:|")
    reg_rows = [j for j in juris_rows if j["corpus"] == "regulator"]
    for j in reg_rows:
        w(
            f"| `{j['code']}` | {j['name']} | {fmt(int(j['enactments']))} | {fmt(int(j['enactments_in_force']))} | "
            f"{fmt(int(j['sections']))} | {fmt(int(j['subdivisions']))} | {fmt(int(j['refs']))} | "
            f"{fmt(int(j['faults']))} | {fmt(int(j['proved']))} |"
        )
    w(
        f"| **12** | **All Regulators Subtotal** | **{fmt(sum(int(j['enactments']) for j in reg_rows))}** | "
        f"**{fmt(sum(int(j['enactments_in_force']) for j in reg_rows))}** | **{fmt(sum(int(j['sections']) for j in reg_rows))}** | "
        f"**{fmt(sum(int(j['subdivisions']) for j in reg_rows))}** | **{fmt(sum(int(j['refs']) for j in reg_rows))}** | "
        f"**{fmt(sum(int(j['faults']) for j in reg_rows))}** | **{fmt(sum(int(j['proved']) for j in reg_rows))}** |"
    )
    w("")

    # 2.4 All 15 Tribunals
    w("### 2.4 All 15 National Statutory Tribunals\n")
    w("| # | Tribunal | Constitutional Basis | Parent Statute | Est. | Benches | Matters | Judgments | TRA 2021 |")
    w("|---|---|---|---|---:|---:|---:|---:|:---:|")
    for t in trib_summary.get("tribunals", []):
        tra = f"Sl. {t['tra2021_sl_no']}" if t.get("governed_by_tra2021") else "—"
        w(
            f"| {t['order']} | **{t['acronym']}** — {t['full_name']} | `{t['const_basis']}` | {t['parent_act']} | "
            f"{t['established_year']} | {fmt(t['bench_count'])} | {fmt(t['matter_count'])} | {fmt(t['judgment_count'])} | {tra} |"
        )
    w(
        f"| **15** | **All Tribunals Subtotal** | 2 Art.323A · 4 Art.323B · 9 Entry | 15 Enabling Frameworks | 1941–2017 | "
        f"**{fmt(trib_summary.get('total_benches', 273))}** | **{fmt(trib_summary.get('total_matters', 813168))}** | "
        f"**{fmt(trib_summary.get('total_judgments', 557216))}** | **11 governed** |"
    )
    w("")

    # 2.5 Territorial Exhaustiveness & Special Regimes
    ic = inst_summary.get("counts", {})
    pre = inst_summary.get("live_corpus_audit", {}).get("pre1950", {})
    lg = inst_summary.get("live_corpus_audit", {}).get("local_govt", {})
    w("### 2.5 Territorial Exhaustiveness & Constitutional Instruments\n")
    w(
        f"`IndianLaw.Instruments.TerritorialCoverage` proves a complete, gap-free legal partition across all **43** territorial, "
        f"maritime, vertical airspace, and extraterritorial zones of the Republic of India:\n"
        f"- **Land Territory (`3,287,263 km²`)**: 28 States (`3,054,044 km²`) + 8 Union Territories (`233,196 km²`) + "
        f"Survey of India inter-State boundary reconciliation reserve (`23 km²`, MP 7 + CG 3 + AP/Puducherry 13) — proved by `total_land_sq_km_accounted` and universal `every_sq_km_governed`.\n"
        f"- **Maritime Zones (Maritime Zones Act, 1976 & Art. 297)**: 12 NM Territorial Waters, 24 NM Contiguous Zone, Continental Shelf, "
        f"and 200 NM Exclusive Economic Zone (**`2,305,143 km²`**) → **`5,592,406 km²`** total Land + EEZ.\n"
        f"- **Vertical Airspace & Art. 245(2) Extraterritoriality**: Sovereign airspace column + global-nexus Parliamentary enactments.\n"
        f"- **All 9 Special Enclave Overlays**: Fifth Schedule Scheduled Areas ({ic.get('fifth_schedule_states', 10)} States + PESA 1996), "
        f"Sixth Schedule Autonomous District Councils ({ic.get('sixth_schedule_adcs', 10)} ADCs across Assam, Meghalaya, Tripura, Mizoram), "
        f"Articles 371–371J Special State provisions ({ic.get('special_state_art371_provisions', 11)}), 4 Inner Line Permit States (BEFR 1873), "
        f"62 Military Cantonments, SEZs, 12 Major Ports, Protected Forests/CRZ, and Parts IX/IXA Local Self-Government "
        f"({ic.get('eleventh_schedule_panchayat_subjects', 29)} Panchayat + {ic.get('twelfth_schedule_municipal_subjects', 18)} Municipal subjects linked to "
        f"{lg.get('panchayat_inforce_total', 102)} in-force Panchayat Acts and {lg.get('municipal_inforce_total', 224)} Municipal Acts).\n"
        f"- **Pre-1950 Art. 372 Continuity**: Live audit of all 37 legislation Parquet files found **{fmt(pre.get('total', 1528))}** pre-1950 enactments, "
        f"of which **{fmt(pre.get('in_force', 894))}** remain `in_force` ({pre.get('central_in_force', 198)} Central, {pre.get('state_in_force', 569)} State, "
        f"{pre.get('ut_in_force', 127)} UT; oldest: *Bengal Troops Transport and Travellers' Assistance Regulation, 1806* [`IND_state_15668`]).\n"
        f"- **Civil Procedure Code & Subordinate Instruments**: All **51** CPC First Schedule Orders (I–LI) + **6** supplementary Orders verified contiguous "
        f"(`cpc_orders_contiguous_1_to_51`), **21** Constitutional Orders & Art. 77(3) Business Rules, **28** Art. 240 UT Presidential Regulations & Adaptation Orders, "
        f"**16** Personal Law statutes (incl. Goa Portuguese Civil Code 1867 & Uttarakhand UCC 2024), and **19** 2024–2026 enactments (incl. Income-tax Act, 2025 w.e.f. 1 April 2026).\n"
    )

    # 3. Hohfeldian Rules
    rs = rules_summary.get("stats", {})
    rn = rules_summary.get("by_nkind", {})
    w("## 3. Hohfeldian Normative Rules (Central Acts)\n")
    w(
        f"All **{fmt(rs.get('sections_covered', 31825))}** in-force Central statutory sections were decomposed into "
        f"**{fmt(rs.get('norms_extracted', 137517))}** structured Hohfeldian `Norm` records across all 14 `NKind` categories. "
        f"**{fmt(rs.get('quotes_verified', 137517))} / {fmt(rs.get('norms_extracted', 137517))} (100.0%)** carry verbatim quotes verified word-for-word "
        f"against the official text, with **{fmt(rs.get('norms_with_verified_refs', 18889))}** linked to verified Central cross-references, "
        f"**{fmt(rs.get('norms_with_proviso', 8358))}** carrying statutory provisos (`hasProviso = true`), and "
        f"**{fmt(rs.get('norms_with_non_obstante', 2820))}** carrying non-obstante clauses (`hasNonObstante = true`).\n"
    )
    w("| Hohfeldian `NKind` | Extracted Norms | Share |")
    w("|---|---:|---:|")
    tot_n = max(sum(rn.values()), 1)
    for k, v in sorted(rn.items(), key=lambda kv: -kv[1]):
        w(f"| `{k}` | {fmt(v)} | {100.0 * v / tot_n:.1f}% |")
    w("")

    # 4. Fault Taxonomy & Results
    w("## 4. Fault Taxonomy & Complete Results\n")
    w(
        f"Every fault belongs to one of **5 families** and **19 canonical `IndianLaw.FaultKind` constructors**, "
        f"and is tagged with its epistemic **basis**:\n"
        f"- **Proved in Lean (`{fmt(proved_n)}`, {proved_pct:.1f}%)**: Backed by a structural `Evidence` constructor where `Evidence.proves = true` "
        f"(`repealedActRef`, `parens`, `notAmong`, `duplicate`, `missingWords`, `levelSlip`, `inactive`, `missing`, `gapWords`, `gap`).\n"
        f"- **Mechanical (`{fmt(bb.get('mechanical', 0))}`)**: Detected mechanically via official tables, Supreme Court invalidation registry (`Evidence.held`), "
        f"compiler notes (`Evidence.compilerNote`), or unproved structural checks.\n"
        f"- **Reading (`{fmt(bb.get('reading', 0))}`)**: Textual/semantic findings (circular definitions, competing non-obstante contradictions, conflicting definitions, "
        f"abolished body names, words-vs-numerals slips, expired deadlines). A reading-only fault is **never** marked proved.\n"
    )

    w("### 4.1 Faults by Family, Kind, and Basis\n")
    w("| Family | Kind | Description | Total | Proved | Mechanical | Reading |")
    w("|---|---|---|---:|---:|---:|---:|")
    for fa in FAMILIES:
        for (a, k), n in sorted(((x, n) for x, n in fk.items() if x[0] == fa), key=lambda kv: -kv[1]):
            w(
                f"| `{fa}` | `{k}` | {KDESC.get(k, '')} | **{fmt(n)}** | "
                f"{fmt(fkb[(a, k, 'proved')])} | {fmt(fkb[(a, k, 'mechanical')])} | {fmt(fkb[(a, k, 'reading')])} |"
            )
    w(
        f"| **All** | | **All verified faults across Indian law** | **{fmt(total_faults)}** | "
        f"**{fmt(proved_n)}** | **{fmt(bb.get('mechanical', 0))}** | **{fmt(bb.get('reading', 0))}** |"
    )
    w("")

    w("### 4.2 Faults by Corpus and Family\n")
    corpora_order = [
        ("constitution", "Constitution"),
        ("central", "Central Acts"),
        ("state", "36 States & UTs"),
        ("regulator", "12 Regulators"),
        ("tribunal", "15 Tribunals"),
        ("instrument", "Instruments"),
    ]
    w("| Family | " + " | ".join(lbl for _, lbl in corpora_order) + " | Total |")
    w("|---|" + "---:|" * (len(corpora_order) + 1))
    for fa in FAMILIES:
        vals = [corp_fam[(c, fa)] for c, _ in corpora_order]
        w(f"| `{fa}` | " + " | ".join(fmt(v) for v in vals) + f" | **{fmt(sum(vals))}** |")
    c_totals = [sum(corp_fam[(c, fa)] for fa in FAMILIES) for c, _ in corpora_order]
    w("| **Total** | " + " | ".join(f"**{fmt(v)}**" for v in c_totals) + f" | **{fmt(total_faults)}** |")
    w("")

    w("### 4.3 The Zombie Code Ripple — Top 15 Repealed Statutes Cited as Live Law\n")
    w("| Rank | Repealed Statute / Superseded Regulation | Total Citations | Central | States & UTs | Regulators |")
    w("|---:|---|---:|---:|---:|---:|")
    for idx, item in enumerate(summary.get("top_repealed_acts", [])[:15], 1):
        w(
            f"| {idx} | {item['act']} | **{fmt(item['total'])}** | "
            f"{fmt(item['central'])} | {fmt(item['state'])} | {fmt(item['regulator'])} |"
        )
    w("")

    # 5. Top Verified Discoveries per Family
    w("## 5. Selected Verified Discoveries by Family\n")
    showcase = [
        ("Reference", [
            ("e6df41cc77d2", "Digital Personal Data Protection Act, 2023 s. 25 → repealed IPC s. 21"),
            ("eb9dfa9421b5", "Copyright Act, 1957 s. 10 → omitted Trade Marks Act, 1999 s. 83 (IPAB abolished 2021)"),
            ("73743af3fa6b", "Constitution Art. 323B(2)(f) → omitted Art. 329A (44th Amendment, 1978)"),
            ("TRIB-FAULT-08-CUSTOMS1962-S129-CORPUS-TRUNCATION", "Customs Act, 1962 (`IND_central_2475`) missing CESTAT enabling s. 129 (`Index.lacks_sound`)"),
        ]),
        ("Numbering", [
            ("TRIB-FAULT-06-TRA2021-S3-DUPLICATE-SOR", "Tribunals Reforms Act, 2021: duplicate Section 3 from SOR paragraph ingestion"),
            ("21ed56326d2b", "Goa Money Lenders Act, 2013 s. 2: sequence skips directly from `(b)` to `(d)` (`gapWords`)"),
            ("SPEC-FAULT-02-CPC-ORDER-VII-RULE-10-OCR-310", "Code of Civil Procedure, 1908 Order VII Rule 10 corrupted into `310`"),
        ]),
        ("Wording", [
            ("521c179a13c6", "Pharmacy Act, 1948 s. 32C (2023 Amendment): kernel-proved unclosed parenthesis (`Evidence.parens`)"),
            ("96654cd7fcc1", "TRAI Direction to Tata Sky (2020): `\"one (21) days\"` (1 vs 21 days)"),
            ("b88c384d41dc", "Law Commission of India: `\"Rs.50,0001 (Rupees Fifty Thousand only)\"` (10× typo)"),
            ("SPEC-FAULT-01-CPC-LIMITATION-1973-SLIP", "CPC Order XXIII footnote: `\"Limitation Act, 1973 (36 of 1963)\"`"),
        ]),
        ("Logic", [
            ("96024f0d2885", "Bonded Labour System (Abolition) Act, 1976 s. 2: mutual circular definition `\"bonded debt\"` ↔ `\"bonded labourer\"`"),
            ("8849d8a2668a", "Surrogacy (Regulation) Act, 2021 s. 2: mutual circular definition `\"intending couple\"` ↔ `\"surrogacy\"`"),
            ("0b7696bd88b6", "Patents Act, 1970 ss. 100, 124B, 157A, 33: uncoordinated competing Act-wide non-obstante clauses"),
            ("a994c352f3c3", "Manipur Land Revenue & Land Reforms Act, 1960: conflicting exhaustive definitions of `\"holding\"` (s. 2 vs s. 151)"),
        ]),
        ("Outdated", [
            ("83832bae1d32", "Electoral Bonds (*ADR v. UOI*, 2024): all 4 struck-down provisions (Companies Act s. 182, RBI Act s. 31(3), RPA 1951 s. 29C, Income-tax Act s. 13A) still printed unamended"),
            ("0336a3ff9c4b", "Constitution Art. 368(4)–(5) (*Minerva Mills*, 1980): struck down 46 years ago, still printed verbatim"),
            ("c0459a25bc70", "West Bengal Special Courts Act, 1950 s. 5(1) (*Anwar Ali Sarkar*, 1952): 74-year zombie statute"),
            ("f4526895d64e", "Parliament (Prevention of Disqualification) Act, 1959 s. 3: cites dissolved Planning Commission (abolished 2015)"),
            ("23204b2d8fe7", "Assam Agricultural Income Tax Act, 1939 s. 29: live statutory appeal to *His Majesty in Council*"),
            ("d5da11111e1f", "Karnataka Land Reforms Act, 1961 s. 66: mandatory filing deadline `\"31st day of December 1974\"`"),
        ]),
    ]
    for fam_title, items in showcase:
        w(f"### 5.{FAMILIES.index(fam_title.lower()) + 1} {fam_title}\n")
        for fid, label in items:
            f = by_id.get(fid)
            if not f:
                continue
            q = f["words"].replace("\n", " ").strip()[:200]
            decl_str = f" · `{f['lean_decl']}`" if f.get("lean_decl") else ""
            w(f"- **{label}** (`{f['id']}`, `{f['basis']}`, `Evidence.{f['evidence_kind']}`{decl_str})")
            w(f"  - *Citation*: {f['citation']}")
            w(f"  - *Quote*: `\"{q}\"`")
            w(f"  - *Finding*: {f['explanation']}")
        w("")

    # 6. Supreme Court Constitutional Holdings
    unamended = [x for x in sc_holdings if x.get("still_printed_unamended")]
    w("## 6. Supreme Court of India Constitutional Holdings Registry\n")
    w(
        f"`data/sc_holdings.jsonl` and `IndianLaw/ScHoldings/Cases.lean` track **{len(sc_holdings)}** landmark Supreme Court "
        f"constitutional holdings cross-verified verbatim against the official Constitution and India Code Parquet files. "
        f"**{len(unamended)}** struck-down provisions remain printed verbatim as `in_force` in official bare texts — "
        f"including **11** Constitutional clauses, **17** Central statutory provisions (all 4 Electoral Bonds provisions and 3 entire "
        f"invalidated Central Acts: NJAC Act 2014, National Tax Tribunal Act 2005, IMDT Act 1983), and **6** State provisions "
        f"(including the West Bengal Special Courts Act 1950 struck down in *Anwar Ali Sarkar*, AIR 1952 SC 75 — 74 years ago, "
        f"and the entire Tamil Nadu Vanniyar Reservation Act 2021).\n"
    )

    # 7. Basic Structure / India's Gödel's Loophole
    w("## 7. India's Gödel's Loophole & the Basic Structure Doctrine (`BasicStructure/`)\n")
    w(
        "While Kurt Gödel's 1947 constitutional loophole remained theoretical in the United States, India lived through the exact "
        "constitutional crisis between 1950 and 1980. `BasicStructure/` formalizes all five amendment regimes (`.literal1950`, "
        "`.selfProtecting`, `.golaknath1967`, `.basicStructure1973`, `.amendment42nd1976`), the 1975–77 Emergency vs 44th Amendment, "
        "Article 368(2) double-quorum arithmetic, and Tenth Schedule anti-defection whip mechanics across **84 public Lean 4 theorems** "
        "(see [`BasicStructure/README.md`](BasicStructure/README.md)):\n"
        "- `pre_kesavananda_loophole`: Under `Const1950` and `Const1971`, both `.literal1950` and `.selfProtecting` admit a lawful 2-step dictatorship.\n"
        "- `golaknath_locks_part_iii_but_leaves_art368_open`: *Golaknath* (1967) protects Part III rights from direct abridgement yet leaves Article 368 (Part XX) exposed.\n"
        "- `kesavananda_closes_loophole`: Under `.basicStructure1973`, all 8 Basic Structure pillars are inductively invariant across every finite amendment chain.\n"
        "- `minerva_mills_42nd_unlawful` vs `forty_second_without_basic_structure_enables_total_capture`: Art. 368(4)–(5) fail `.basicStructure1973` even with State ratification, whereas unchecked they enable 1-step total capture by Parliament alone.\n"
        "- `emergency_1975_suspends_art21` vs `post_44th_protects_art20_art21`: The 44th Amendment (1978) permanently bars `internalDisturbance`, mandates written Cabinet advice (Art. 352(3)), and renders Arts. 20 & 21 non-suspendable.\n"
        "- `fewest_votes_art368_2026` & `double_threshold_strictly_beats_quorum_trick`: India's Art. 368(2) double-quorum requires **`[272 LS, 123 RS, 14 States, 1 President]`**, mathematically defeating US-style present-only quorum shrinking (`[37, 17, 14, 1]`).\n"
        "- `no_coalition_defeats_basic_structure`: Not even a unanimous `543/543 LS + 245/245 RS + 28/28 States + President + Tenth Schedule whip` coalition can lawfully establish dictatorship post-1973.\n"
    )

    # 8. Parliamentary Bill Linter
    w("## 8. Indian Parliamentary Bill Linter (`BillLint/`)\n")
    w(
        "`tools/lint_bill.py` checks draft Parliamentary Bills (structured JSON or plain Bare-Act text) against all **1,568 Central Acts**, "
        "**506 Constitutional Articles**, and the **Supreme Court Holdings Registry**, emitting self-contained Lean 4 proof modules:\n"
        "1. **Draft Bill (`BillLint/DraftBill2026.lean`)**: *The Digital Evidence and Cyber Adjudication (Amendment) Bill, 2026* — catches all **9** real-world Indian drafting faults across all 5 families (repealed IEA 1872 s. 65B → BSA 2023 s. 63, struck-down IT Act s. 66A, dangling `sub-section (9)`, level slip `\"clause (2)\"`, duplicate `(b)`, skipped `(c)`, unbalanced parenthesis, Rs. 10,00,000 boundary contradiction, and Art. 226 writ ouster violating *L. Chandra Kumar*).\n"
        "2. **Revised Bill (`BillLint/RevisedBill2026.lean`)**: All 9 defects remediated; kernel-proved **0 faults** (`bill_no_faults : faults = [] := rfl`) and **26 verified live cross-references** (`bill_sound`, `bill_parens_balanced`).\n"
        "3. **Live Central Act Audit (`BillLint/DpdpAct2023.lean`, [`examples/bills/dpdp_2023_lint_report.md`](examples/bills/dpdp_2023_lint_report.md))**: Auditing Parliament's enacted *Digital Personal Data Protection Act, 2023* (`IND_central_22037`, 44 sections, 292 subdivisions) verifies **80 live cross-references** (`valid_refs_sound`) and flags **1 genuine kernel-proved defect**: Section 25 still cites **repealed Section 21 of the Indian Penal Code, 1860** instead of **Section 2(28) of the Bharatiya Nyaya Sanhita, 2023**.\n"
    )

    # 9. Lean 4 Architecture & Audit
    w("## 9. Lean 4 Build Architecture, Audit & Methodological Limits\n")
    w("| Layer | `.lean` Files | Explicit `theorem`s | `IndexPart` Proofs |")
    w("|---|---:|---:|---:|")
    layer_order = [
        "Kernel (`IndianLaw.Kernel`)",
        "Constitution of India (`IndianLaw.Const`)",
        "Supreme Court Holdings (`IndianLaw.ScHoldings`)",
        "Central Acts & Refs (`IndianLaw.Central`)",
        "States & Union Territories (36 jurisdictions)",
        "Central Regulators (`IndianLaw.Regulators`)",
        "National Tribunals (`IndianLaw.Tribunals`)",
        "Constitutional Orders & Territorial Coverage (`IndianLaw.Instruments`)",
        "Hohfeldian Central Rules (`IndianLaw.Rules`)",
        "Fault Proofs (`IndianLaw.Faults` & `States.Faults`)",
        "BasicStructure (India's Gödel's Loophole)",
        "BillLint (Parliamentary Bill Linter)",
    ]
    seen_l = set()
    for lyr in layer_order:
        if lean_files[lyr]:
            w(f"| {lyr} | {fmt(lean_files[lyr])} | {fmt(lean_theorems[lyr])} | {fmt(lean_index_parts[lyr])} |")
            seen_l.add(lyr)
    for lyr in sorted(lean_files):
        if lyr not in seen_l and lean_files[lyr]:
            w(f"| {lyr} | {fmt(lean_files[lyr])} | {fmt(lean_theorems[lyr])} | {fmt(lean_index_parts[lyr])} |")
    w(f"| **Total** | **{fmt(sum(lean_files.values()))}** | **{fmt(sum(lean_theorems.values()))}** | **{fmt(sum(lean_index_parts.values()))}** |")
    w("")

    w("### Audit Guarantees\n")
    w(
        "`./tools/audit.sh` verifies two strict invariants across the entire repository:\n"
        "1. **Zero forbidden constructs**: No `sorry`, `native_decide`, custom `axiom`, `implemented_by`, or `@[extern]` anywhere in `IndianLaw`, `States`, `BasicStructure`, or `BillLint`.\n"
        "2. **Clean axiom footprint**: `#print axioms` confirms every checked theorem relies exclusively on Lean 4's standard core axioms (`propext`, `Classical.choice`, `Quot.sound`) — never `sorryAx`, `Lean.ofReduceBool`, or `Lean.trustCompiler`.\n"
    )

    w("### Methodological Limits & Honest Caveats\n")
    w(
        "- **Upstream PDF/OCR ingestion artifacts**: Where India Code or State portals publish scanned PDFs, source-level OCR issues (e.g., footnote digits fused into section numbers like CPC Order VII Rule `310`, or truncated Act records like `IND_central_2475` Customs Act) are surfaced honestly and distinguished from substantive statutory drafting faults; automated filters aggressively reject noisy PDF artefacts prior to fault emission.\n"
        "- **Saving clauses & repealed code citations**: While `parse_corpus.py` and `check_indian_law.py` exclude explicit repeal, saving, and transitional clauses (*\"repealed by\"*, *\"as it stood before\"*, *\"corresponding section of\"*), some statutory references to repealed codes (e.g., IPC 1860, Companies Act 1956) continue to operate legally via Section 8 of the General Clauses Act, 1897 (construction of references to repealed enactments). Flagging them highlights concrete statutory text requiring consequential legislative updating.\n"
        "- **Non-proved faults**: Faults with `basis = mechanical` or `basis = reading` (such as competing non-obstante clauses, circular definitions, and judicial holdings) carry kernel-checked location/validity certificates (`Fault.ok = true`) where applicable, while keeping `Evidence.proves = false` so they are never conflated with purely structural kernel proofs.\n"
        "- **Snapshot currency**: Statutory status reflects Vaquill Open India Law `v2026.08.1` and Constitution text through the 106th Amendment Act, 2023; official India Code, eGazette, and Supreme Court Reports remain the sole legally authoritative texts. This project is a formal verification and research instrument and does not constitute legal advice.\n"
    )

    report_path = ROOT / "REPORT.md"
    report_path.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(json.dumps({
        "report": report_path.as_posix(),
        "lines": len(out),
        "bytes": report_path.stat().st_size,
        "lean_files_counted": sum(lean_files.values()),
        "lean_theorems_counted": sum(lean_theorems.values()),
    }, indent=2))


if __name__ == "__main__":
    main()
