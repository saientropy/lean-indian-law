# Results — `lean-indian-law`

Open [`index.html`](index.html) in any browser for the interactive, offline-capable Fault Explorer covering all **21,766** verified faults across the Republic of India (Constitution, 1,568 Central Acts, all 36 States & Union Territories, all 12 Central Regulators, all 15 Tribunals, and Constitutional Orders/Instruments).

## Exported Files

<!-- files:start -->
| File | Contents | Rows |
|---|---|---:|
| [`faults.csv`](faults.csv) / .jsonl / .json / .parquet / .xlsx / .sqlite | All verified faults across Indian law (6 formats) | 21,766 |
| [`by-family/reference.csv`](by-family/reference.csv) / .jsonl | Reference faults — Does the citation lead to a live provision that exists? | 15,939 |
| [`by-family/numbering.csv`](by-family/numbering.csv) / .jsonl | Numbering faults — Is the statute's own subdivision numbering sound? | 1,685 |
| [`by-family/wording.csv`](by-family/wording.csv) / .jsonl | Wording faults — Are the printed words, punctuation, and figures consistent? | 3,466 |
| [`by-family/logic.csv`](by-family/logic.csv) / .jsonl | Logic faults — Read as drafted, do the definitions and rules work without contradiction? | 182 |
| [`by-family/outdated.csv`](by-family/outdated.csv) / .jsonl | Outdated faults — Has the provision been overtaken by repeal, abolition, expiry, or Supreme Court invalidation? | 494 |
| [`proved.csv`](proved.csv) / .jsonl | Faults proved directly in Lean 4's kernel | 19,951 |
| [`mechanical.csv`](mechanical.csv) / .jsonl | All mechanically detected faults (proved + mechanical) | 21,123 |
| [`logical.csv`](logical.csv) / .jsonl | All logic-family faults (circular, contradiction, conflictingDefinition, gap) | 182 |
| `states/<st_code>/faults.csv & summary.json` | Per-State & per-UT splits for all 36 States & Union Territories | 36 |
| `regulators/<body_code>/faults.csv & summary.json` | Per-Regulator splits for all 12 Central Regulators | 12 |
| [`jurisdictions.csv`](jurisdictions.csv) | Master coverage & fault metrics across all 51 Indian jurisdictions | 52 |
| [`summary.json`](summary.json) / summary.csv | Counts by family, kind, basis, corpus, and top repealed Acts | 20 |
<!-- files:end -->

## How Each Fault Is Known

| Basis | Meaning | Faults |
|---|---|---:|
| **`proved`** | Proved directly in Lean 4's kernel from the official statutory structure (`Evidence.proves = true`, zero `sorry`, zero `native_decide`) | **19,951** |
| **`mechanical`** | Found mechanically from the official structure, Supreme Court invalidation registry, compiler note, or automated repealed-statute table (`Evidence.proves = false` or unproved check) | **1,172** |
| **`reading`** | Found by textual/semantic analysis of statutory words, definitions, figures, deadlines, or competing clauses (never marked proved) | **643** |
| **Total** | All verified faults across Indian law | **21,766** |

See [`SCHEMA.md`](SCHEMA.md) for the complete 25-column specification. Regenerate all exports with:

```bash
python3 tools/export_results.py
```
