# Reproducing `lean-indian-law` End-to-End

This document gives the exact commands to reproduce the entire `lean-indian-law` formalization, Lean 4 kernel proofs, audit checks, exported fault tables (all 6 formats + 36 State/UT splits + 12 Regulator splits + interactive HTML explorer), publication visualisations, and `REPORT.md` from raw official sources.

---

## 1. Environment & Toolchain Prerequisites

| Dependency | Version | Purpose |
|---|---|---|
| **Lean 4** (`elan` + `lake`) | `v4.35.0` (pinned in [`lean-toolchain`](lean-toolchain)) | Kernel verification (`decide +kernel`, zero `sorry`, zero `native_decide`) |
| **Python** | `3.12+` | Corpus ingestion, fault checks, Lean generation, exports, visualisations |
| **Python packages** | `pyarrow`, `duckdb`, `openpyxl`, `matplotlib`, `numpy` | Parquet ingestion/export, Excel export, publication charts |
| **OS / Memory** | Linux x86_64/arm64, 16 GB+ RAM, ~6 GB free disk | Full parallel `lake build` and build cache |

Install Lean `v4.35.0` and Python packages:

```bash
# Install elan / Lean toolchain
curl https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh -sSf | sh -s -- -y
export PATH="$HOME/.elan/bin:$PATH"
lean --version   # should match lean-toolchain: leanprover/lean4:v4.35.0

# Install Python dependencies
python3 -m pip install --upgrade pyarrow duckdb openpyxl matplotlib numpy
```

---

## 2. Upstream Primary Legal Sources

### 2.1 Vaquill Open India Law Parquet Snapshot (`v2026.08.1`)

All statutory, regulatory, and tribunal texts derive from the open **Vaquill Open India Law** Parquet corpus (`v2026.08.1`, CC BY 4.0, compiled from India Code `indiacode.nic.in`, eGazette, and official regulatory & tribunal portals; statutory/judicial texts governed by Section 52(1)(q) of the Copyright Act, 1957):

- **49 Legislation & Regulatory Parquet files** (`~390 MB`, `1,098,269` chunks → `22,264` enactments/instruments, `323,166` sections):
  - `in_central_legislation.parquet` (1,568 Central Acts: 848 in force, 720 repealed/spent)
  - 36 State & Union Territory files: `in_<state-slug>_legislation.parquet` (all 28 States + all 8 UTs: 8,544 Acts)
  - 12 Central Regulator files: `in_<regulator-slug>_regulations.parquet` (`rbi`, `sebi`, `mca`, `moefcc`, `cbic`, `state-gst`, `trai`, `dfs`, `irdai`, `cpcb`, `dgft`, `law-commission`: 12,152 instruments)
- **15 National Tribunal Parquet files** (`813,168` matters, `557,216` judgments, `273` benches):
  - `in_{aptel,atfp,cat,cat_cis,cci,cestat,drt,gst_aar,ibbi,itat,nclt,ngt,rera,sat,tdsat}_tribunal_matters.parquet`

Stage the Parquet directories at:

```bash
export VAQUILL_DIR=/home/antigravity/data_cache/vaquill
export VAQUILL_TRIBUNALS_DIR=/home/antigravity/data_cache/vaquill_tribunals
```

### 2.2 Constitution of India (up to the 106th Constitutional Amendment Act, 2023)

Reconciled across three open official-text mirrors (Ministry of Law & Justice 2026 bare Constitution through the 106th Amendment Act, `Constitution-of-India/Constitution_of_India` PART01–22 + SCHEDULE01–12, and Appendices I–III including C.O. 272 & C.O. 273):

```bash
export CONST_CACHE_DIR=/home/antigravity/data_cache/constitution
```

---

## 3. Reproducing the Python Ingestion, Analysis & Generation Pipeline

Run from the repository root (`/home/antigravity/lean-indian-law`):

### Step 1 — Constitution of India & Supreme Court Holdings Registry
Parses Preamble + 506 Articles + 12 Schedules + 3 Appendices, proves 965 internal cross-references and 21 internal faults, and verifies 57 Supreme Court holdings (`34` unamended) against India Code Parquet files:

```bash
python3 tools/parse_constitution.py
# Produces:
#   build/const/{constitution.json,const_index.json,const_refs.jsonl,const_faults.jsonl}
#   IndianLaw/Const/{P0..P3,Text,Schedules,Index,Refs,Faults}.lean
#   data/sc_holdings.jsonl
#   IndianLaw/ScHoldings/{Cases.lean} & IndianLaw/ScHoldings.lean
```

### Step 2 — Full 49-File Indian Law Corpus Parsing, Fault Detection & Norm Extraction
Parses all 49 statutory/regulatory Parquet files, extracts 41,060 statutory definitions, runs all mechanical and semantic fault detectors across 323,166 canonical sections, and extracts 137,517 quote-verified Hohfeldian norms across all 31,825 in-force Central sections:

```bash
python3 tools/parse_corpus.py       # ~5 min -> build/corpus/{acts.jsonl,stats.json,central_secs.jsonl,states/*.jsonl,regulators/*.jsonl}
python3 tools/defs_indian_law.py    # ~1 min -> build/checks/{definitions.jsonl,def_faults.jsonl}
python3 tools/check_indian_law.py   # ~5 min -> build/checks/{faults_raw.jsonl,summary.json}
python3 tools/extract_rules.py      # ~2 min -> build/rules/{central_rules.jsonl,summary.json}
```

### Step 3 — National Tribunals, Constitutional Orders & Territorial Coverage
Profiles all 15 Tribunal Parquet files (`813,168` matters) and generates the 100% land + EEZ territorial partition (`3,287,263 km²` land + `2,305,143 km²` EEZ = `5,592,406 km²`), Constitutional Orders, Parliamentary Rules, UT Regulations, and Special Regimes:

```bash
python3 tools/build_tribunals.py    # -> build/tribunals/summary.json, IndianLaw/Tribunals/**
python3 tools/build_instruments.py  # -> build/instruments/summary.json, IndianLaw/Instruments/**
```

### Step 4 — Lean 4 Structure, Index, Reference, Rule & Fault Generation
Generates all Lean 4 modules for Central Acts, Rules, all 36 States & Union Territories, all 12 Central Regulators, and kernel-checked fault certificates:

```bash
python3 tools/gen_central.py        # ~23s -> IndianLaw/Central/**, IndianLaw/Rules/**, build/lean_meta/central_*.json
python3 tools/gen_states_regs.py    # ~35s -> States/**, IndianLaw/Regulators/**, build/lean_meta/{states,regs}_*.json
python3 tools/gen_faults.py         # -> IndianLaw/Faults/**, data/faults.jsonl (master fault catalog with lean_decl/lean_file/proved_in_lean)
```

### Step 5 — Parliamentary Bill Linter Demo & Live Act Audit

```bash
# 1. Draft Bill with 9 real-world Indian drafting faults -> BillLint/DraftBill2026.lean
python3 tools/lint_bill.py examples/bills/digital_evidence_amendment_bill_2026_draft.json \
  --corpus-dir build/corpus --lean-out BillLint/DraftBill2026.lean --check-lean

# 2. Revised Bill (all 9 faults fixed, 0 faults proved) -> BillLint/RevisedBill2026.lean
python3 tools/lint_bill.py examples/bills/digital_evidence_amendment_bill_2026_revised.json \
  --corpus-dir build/corpus --lean-out BillLint/RevisedBill2026.lean --check-lean

# 3. Live audit of Parliament's Digital Personal Data Protection Act, 2023 (IND_central_22037)
python3 tools/lint_bill.py --act-id IND_central_22037 \
  --corpus-dir build/corpus --lean-out BillLint/DpdpAct2023.lean \
  --md-out examples/bills/dpdp_2023_lint_report.md --check-lean
```

---

## 4. Building & Auditing in Lean 4

Verify every kernel definition, index, cross-reference, Basic Structure theorem, Bill Linter proof, and fault certificate directly with Lean `v4.35.0`:

```bash
# Build core default targets (IndianLaw + BasicStructure)
lake build

# Build all libraries including all 36 States/UTs and the Parliamentary Bill Linter
lake build IndianLaw States BasicStructure BillLint

# Run the zero-sorry / zero-native_decide / #print axioms audit
./tools/audit.sh
```

`./tools/audit.sh` fails immediately if:
1. Any `.lean` file in `IndianLaw`, `States`, `BasicStructure`, or `BillLint` contains `sorry`, `native_decide`, a custom `axiom`, `implemented_by`, or `@[extern]`.
2. `#print axioms` on any sampled kernel or downstream theorem contains `sorryAx`, `Lean.ofReduceBool`, or `Lean.trustCompiler`.

---

## 5. Exporting Results, Visualisations & Technical Report

Once the Lean build and `data/faults.jsonl` are in place (or during development against `build/checks/faults_raw.jsonl`), regenerate all user-facing artefacts in under 30 seconds:

```bash
# 1. Export all 6 formats, family/basis/state/regulator splits, SCHEMA.md & interactive results/index.html
python3 tools/export_results.py

# 2. Render all 4 publication-grade 300 DPI charts in visualisations/
python3 tools/make_visuals.py

# 3. Regenerate REPORT.md from live build & results outputs
python3 tools/report.py
```

### Verifying the Exported Artefacts

```bash
# Inspect summary totals
cat results/summary.json | head -n 45

# Verify SQLite tables & indexes
sqlite3 results/faults.sqlite "SELECT basis, COUNT(*) FROM faults GROUP BY basis;"
sqlite3 results/faults.sqlite "SELECT COUNT(*) FROM jurisdictions;"

# Verify all 36 State/UT and 12 Regulator directories exist
ls results/states | wc -l      # 36
ls results/regulators | wc -l  # 12

# Open interactive offline Fault Explorer in a browser
xdg-open results/index.html    # or open results/index.html on macOS
```

---

## 6. Verification Checklist

- [ ] `lean --version` matches `lean-toolchain` (`v4.35.0`).
- [ ] `lake build IndianLaw States BasicStructure BillLint` exits `0` with zero errors.
- [ ] `./tools/audit.sh` reports `PASS: no sorry, native_decide, axiom, implemented_by, or @[extern]` and `PASS: axiom audit succeeded`.
- [ ] `python3 tools/export_results.py` reports `"over_50MB": []`, `36` States/UTs exported, and `12` Regulators exported.
- [ ] `python3 tools/make_visuals.py` writes all 4 PNGs to `visualisations/`.
- [ ] `python3 tools/report.py` writes `REPORT.md` matching `results/summary.json`.
