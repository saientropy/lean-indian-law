# Indian Parliamentary Bill Linter — Worked Demos & Real Act Audits

Pre-enactment formal verification for Bills before the Parliament of India (`tools/lint_bill.py` + `BillLint/`), powered by the `IndianLaw` Lean 4.35.0 kernel (`decide +kernel` / `rfl`, zero `sorry`, zero `native_decide`).

## Quickstart

```bash
# Lint the flagship 2026 Draft Bill (catches all 9 faults across all 5 families)
python3 tools/lint_bill.py \
  examples/bills/digital_evidence_amendment_bill_2026_draft.json \
  --lean-out BillLint/DraftBill2026.lean \
  --check-lean

# Lint the plain-text Lok Sabha Bill format (identical 9 faults caught)
python3 tools/lint_bill.py \
  examples/bills/digital_evidence_amendment_bill_2026_draft.txt

# Lint the Revised 2026 Bill (0 faults, 25+ cross-references proved live in Lean 4)
python3 tools/lint_bill.py \
  examples/bills/digital_evidence_amendment_bill_2026_revised.json \
  --lean-out BillLint/RevisedBill2026.lean \
  --check-lean

# Lint a real enacted Indian Central Act directly from India Code / Vaquill corpus
python3 tools/lint_bill.py \
  --act-id IND_central_22037 \
  --md-out examples/bills/dpdp_2023_lint_report.md \
  --lean-out BillLint/DpdpAct2023.lean \
  --check-lean

# Build & kernel-verify all BillLint modules together
lake build BillLint
```

## Flagship Demo: *The Digital Evidence and Cyber Adjudication (Amendment) Bill, 2026*

| # | Clause | Family | Fault Kind | Lean 4 Evidence | Draft Defect | Revised Fix |
|---:|---|---|---|---|---|---|
| 1 | `3(1)` | `reference` | `refToInactive` | `Evidence.repealedActRef` *(proved)* | Cites repealed **s. 65B, Indian Evidence Act, 1872** | Replaced with **s. 63, Bharatiya Sakshya Adhiniyam, 2023** (`IND_central_20063`) |
| 2 | `6(2)` | `outdated` | `heldUnconstitutional` | `Evidence.held` *(SC holding)* | Cites struck-down **s. 66A, IT Act, 2000** (*Shreya Singhal*, 2015; omitted 2023) | Replaced with **s. 229, Bharatiya Nyaya Sanhita, 2023** (`IND_central_20062`) |
| 3 | `5(1/a)` | `reference` | `danglingRef` | `Evidence.missing` *(proved)* | Cites non-existent **`sub-section (9) of clause 4`** | Corrected to **`sub-clause (2) of clause 4`** |
| 4 | `5(1/b)` | `reference` | `wrongReference` | `Evidence.levelSlip` *(proved)* | Wrong level word **`"clause (2)"`** for sub-clause `(2)` (`1/2` missing, `2` exists) | Corrected to **`"sub-clause (2)"`** |
| 5 | `4(2/b)` | `numbering` | `duplicateDesignation` | `Evidence.duplicate` *(proved)* | Duplicate sub-clause **`(b)`** (`count "2/b" = 2`) | Sequentially re-lettered `(a)`, `(b)`, `(c)`, `(d)` |
| 6 | `4(2/d)` | `numbering` | `designationGap` | `Evidence.gap` *(proved)* | Skips **`(c)`** from `(b)` to `(d)` with no omission marker | Restored `(c)` so `(a)–(d)` are continuous |
| 7 | `6(3)` | `wording` | `punctuation` | `Evidence.parens` + `Fault.counted` *(proved)* | Unbalanced parenthesis in MSME penalty proviso (`depth = 1`) | Added missing closing `)` — kernel-proved balanced |
| 8 | `6(1)` | `logic` | `contradiction` | `Evidence.reading` | Boundary overlap at **Rs. 10,00,000** (`not exceeding` vs `not less than ... exclusively`) | Partitioned disjointly (`not exceeding` vs `exceeding`) |
| 9 | `7(1)` | `outdated` | `heldUnconstitutional` | `Evidence.held` *(SC holding)* | Ouster clause barring **Article 226** High Court writ jurisdiction (*L. Chandra Kumar*, 1997 / Basic Structure) | Restricted bar to civil courts; preserved Arts. 32, 226 & 227 writ jurisdiction |

## Real-World Enacted Statute Audit: *The Digital Personal Data Protection Act, 2023*

Running `tools/lint_bill.py --act-id IND_central_22037` against the official India Code / Vaquill corpus (**1,568 Central Acts, 39,734 sections, 506 Constitutional Articles, 39+ Supreme Court invalidation holdings**):
- **44 sections, 292 subdivisions** indexed and verified in `BillLint/DpdpAct2023.lean`
- **80 live internal & external cross-references** proved sound via `Ref.ok` (`decide +kernel`)
- **1 genuine, kernel-proved defect**: **Section 25** still deems Board members and officers to be public servants under **Section 21 of the Indian Penal Code (45 of 1860)**, which was repealed by the Bharatiya Nyaya Sanhita, 2023 (45 of 2023) w.e.f. 1 July 2024 (exact suggested successor: **Section 2(28) of the Bharatiya Nyaya Sanhita, 2023**).

See [dpdp_2023_lint_report.md](dpdp_2023_lint_report.md) for the full report.
