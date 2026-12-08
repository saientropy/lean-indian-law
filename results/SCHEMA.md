# Schema of `lean-indian-law` Result Tables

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
