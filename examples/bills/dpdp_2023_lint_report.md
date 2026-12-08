# Indian Parliamentary Bill Lint Report: The Digital Personal Data Protection Act, 2023

- **Instrument ID**: `ind_central_22037` (Act (2023))
- **Stage**: Enacted Central Act
- **Corpus Checked Against**: build/corpus (1568 Central Acts, 40361 sections, 506 Constitution articles)
- **Total Clauses / Sections Parsed**: 44 (292 subdivisions)
- **Verified Live Cross-References**: 80
- **Total Faults Found**: **1**

## Fault Summary by Family & Kind

| Family | Kind | Count |
|---|---|---:|
| `reference` | `refToInactive` | 1 |

## Detailed Findings

### 1. `refToInactive` (reference) — Section/Clause 25
- **Fault ID**: `ffad869bcd91`
- **Evidence Type**: `repealedActRef` (`proves=true`)
- **Verbatim Quote**: `"section 21 of the Indian Penal Code"`
- **Analysis**: Cites repealed statute 'The Indian Penal Code, 1860' (s. 21), repealed by The Bharatiya Nyaya Sanhita, 2023 (45 of 2023), s. 358 (w.e.f. 1 July 2024).
- **Recommended Fix**: Replace 'section 21 of the Indian Penal Code' with 'section 2(28) of The Bharatiya Nyaya Sanhita, 2023 (45 of 2023)'.

## Sample Verified Live Cross-References

| Source | Target | Verbatim Citation |
|---|---|---|
| `s.2(a)` | The Telecom Regulatory Authority of India Act, 1997 s. 14 | `section 14 of the Telecom Regulatory Authority of India Act, 1997` |
| `s.2(zb)` | Constitution of India, Article 12 | `article 12` |
| `s.7(h)` | The Disaster Management Act, 2005 s. 2 | `section 2 of the Disaster Management Act, 2005` |
| `s.17(1/f)` | The Insolvency and Bankruptcy Code, 2016. s. 3 | `section 3 of the Insolvency and Bankruptcy Code, 2016` |
| `s.29(8)` | The Telecom Regulatory Authority of India Act, 1997 s. 16 | `section 16 of the Telecom Regulatory Authority of India Act, 1997` |
| `s.29(9)` | The Telecom Regulatory Authority of India Act, 1997 s. 18 | `section 18 of the Telecom Regulatory Authority of India Act, 1997` |
| `s.44(1)` | The Telecom Regulatory Authority of India Act, 1997 s. 14 | `section 14 of the Telecom Regulatory Authority of India Act, 1997` |
| `s.44(3)` | The Right to Information Act, 2005 s. 8 | `section 8 of the Right to Information Act, 2005` |
| `s.2(c)` | Clause 18 | `section 18` |
| `s.2(d)` | Clause 7 | `section 7` |
| `s.2(l)` | Clause 10(2/a) | `clause (a) of sub-section (2) of section 10` |
| `s.2(z)` | Clause 10 | `section 10` |
| `s.5(1)` | Clause 6 | `section 6` |
| `s.5(1/ii)` | Clause 6(4) | `sub-section (4) of section 6` |
| `s.5(1/ii)` | Clause 13 | `section 13` |
| `s.5(2/a/ii)` | Clause 6(4) | `sub-section (4) of section 6` |
| `s.5(2/a/ii)` | Clause 13 | `section 13` |
| `s.6(2)` | Clause 6(1) | `sub-section (1)` |
| `s.6(5)` | Clause 6(4) | `sub-section (4)` |
| `s.6(6)` | Clause 6(5) | `sub-section (5)` |
| `s.8(8)` | Clause 8(7/a) | `clause (a) of sub-section (7)` |
| `s.11(1)` | Clause 7(a) | `clause (a) of section 7` |
| `s.11(2)` | Clause 11(1/b) | `clause (b) or clause (c) of sub-section (1)` |
| `s.11(2)` | Clause 11(1/c) | `clause (b) or clause (c) of sub-section (1)` |
| `s.12(1)` | Clause 7(a) | `clause (a) of section 7` |
| `s.13(2)` | Clause 13(1) | `sub-section (1)` |
| `s.17(1)` | Clause 8 | `section 8` |
| `s.17(1)` | Clause 16 | `section 16` |
| `s.17(3)` | Clause 5 | `section 5` |
| `s.17(3)` | Clause 8 | `section 8` |
| `s.17(4)` | Clause 8(7) | `subsection (7) of section 8` |
| `s.17(4)` | Clause 12(3) | `sub-section (3) of section 12` |
| `s.17(4)` | Clause 12(2) | `sub-section (2) of section 12` |
| `s.27(1/a)` | Clause 8(6) | `sub-section (6) of section 8` |
| `s.27(1/e)` | Clause 37(2) | `sub-section (2) of section 37` |
| `s.27(3)` | Clause 27(1) | `sub-section (1)` |
| `s.27(3)` | Clause 27(2) | `sub-section (2)` |
| `s.28(2)` | Clause 27(1) | `sub-section (1) of section 27` |
| `s.28(11)` | Clause 33 | `section 33` |
| `s.29(2)` | Clause 29(1) | `sub-section (1)` |

*...and 40 additional verified cross-references.*
