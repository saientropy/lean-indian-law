# `lean-indian-law`

**The law of the Republic of India formalized and machine-checked in [Lean 4](https://lean-lang.org/) (`v4.35.0`) — zero `sorry`, zero `native_decide`, zero custom axioms.**

`lean-indian-law` formalizes the **Constitution of India** (through the 106th Amendment Act, 2023), all **1,568 Central Acts of Parliament**, all **36 States & Union Territories** (28 States + 8 UTs, 8,544 Acts), all **12 Central Regulators** (12,152 regulatory instruments), all **15 National Statutory Tribunals** (813,168 profiled matters), **Constitutional Orders, Parliamentary Rules, UT Presidential Regulations & Special Regimes**, and an exhaustive formal proof that **every single square kilometer** of India's **`3,287,263 km²`** land territory and **`2,305,143 km²`** 200 NM Exclusive Economic Zone (**`5,592,406 km²`** total) is constitutionally governed.

Across **323,672 canonical sections & constitutional articles**, **1,195,575 subdivisions**, and **321,847 cross-references**, the formalization proves **151,779 live cross-references**, extracts **137,517 quote-verified Hohfeldian Central norms**, verifies **84 public Lean 4 theorems on India's Gödel's Loophole & Basic Structure Doctrine (1950–2026)**, ships an **Indian Parliamentary Bill Linter**, and surfaces **21,766 verified faults** across all 51 Indian legal jurisdictions (**19,951** — **91.7%** — proved directly in Lean 4's kernel).

![Verified Faults in Indian Law by Family, Basis, and Kind](visualisations/readme-results.png)

---

## Results

<!-- results:start -->
Browse all **21,766** faults interactively in [`results/index.html`](results/index.html), or load any of the six machine-readable tables below:

| File | Contents | Rows |
|---|---|---:|
| [`faults.csv`](results/faults.csv) / .jsonl / .json / .parquet / .xlsx / .sqlite | All verified faults across Indian law (6 formats) | 21,766 |
| [`by-family/reference.csv`](results/by-family/reference.csv) / .jsonl | Reference faults — Does the citation lead to a live provision that exists? | 15,939 |
| [`by-family/numbering.csv`](results/by-family/numbering.csv) / .jsonl | Numbering faults — Is the statute's own subdivision numbering sound? | 1,685 |
| [`by-family/wording.csv`](results/by-family/wording.csv) / .jsonl | Wording faults — Are the printed words, punctuation, and figures consistent? | 3,466 |
| [`by-family/logic.csv`](results/by-family/logic.csv) / .jsonl | Logic faults — Read as drafted, do the definitions and rules work without contradiction? | 182 |
| [`by-family/outdated.csv`](results/by-family/outdated.csv) / .jsonl | Outdated faults — Has the provision been overtaken by repeal, abolition, expiry, or Supreme Court invalidation? | 494 |
| [`proved.csv`](results/proved.csv) / .jsonl | Faults proved directly in Lean 4's kernel | 19,951 |
| [`mechanical.csv`](results/mechanical.csv) / .jsonl | All mechanically detected faults (proved + mechanical) | 21,123 |
| [`logical.csv`](results/logical.csv) / .jsonl | All logic-family faults (circular, contradiction, conflictingDefinition, gap) | 182 |
| `results/states/<st_code>/faults.csv & summary.json` | Per-State & per-UT splits for all 36 States & Union Territories | 36 |
| `results/regulators/<body_code>/faults.csv & summary.json` | Per-Regulator splits for all 12 Central Regulators | 12 |
| [`jurisdictions.csv`](results/jurisdictions.csv) | Master coverage & fault metrics across all 51 Indian jurisdictions | 52 |
| [`summary.json`](results/summary.json) / summary.csv | Counts by family, kind, basis, corpus, and top repealed Acts | 20 |

Each fault is classified by how it is known: **Proved in Lean** (**19,951** — kernel-verified theorem with `Evidence.proves = true`), **Mechanical** (**1,172** — structural/table check or Supreme Court invalidation registry), and **Reading** (**643** — textual/semantic analysis; never marked proved). Columns: [`results/SCHEMA.md`](results/SCHEMA.md); regenerate with `python3 tools/export_results.py`.
<!-- results:end -->

### Complete Breakdown by Family, Kind, and Basis

| Family | Kind | Total | Proved in Lean | Mechanical | Reading |
|---|---|---:|---:|---:|---:|
| `reference` | `refToInactive` | **11,684** | 10,593 | 1,091 | 0 |
| `reference` | `danglingRef` | **4,033** | 4,033 | 0 | 0 |
| `reference` | `wrongReference` | **222** | 186 | 36 | 0 |
| `numbering` | `duplicateDesignation` | **1,671** | 1,671 | 0 | 0 |
| `numbering` | `designationGap` | **14** | 14 | 0 | 0 |
| `wording` | `punctuation` | **3,454** | 3,453 | 0 | 1 |
| `wording` | `figureSlip` | **10** | 0 | 1 | 9 |
| `wording` | `wrongWord` | **2** | 0 | 0 | 2 |
| `logic` | `circular` | **88** | 0 | 0 | 88 |
| `logic` | `contradiction` | **80** | 0 | 0 | 80 |
| `logic` | `conflictingDefinition` | **13** | 0 | 0 | 13 |
| `logic` | `gap` | **1** | 0 | 1 | 0 |
| `outdated` | `staleName` | **450** | 1 | 0 | 449 |
| `outdated` | `heldUnconstitutional` | **43** | 0 | 43 | 0 |
| `outdated` | `expired` | **1** | 0 | 0 | 1 |
| **All** | **15 active kinds across 5 families** | **21,766** | **19,951** | **1,172** | **643** |

---

## Flagship Verified Discoveries

Every finding below was detected automatically and verified verbatim against official Ministry of Law & Justice, India Code, or regulatory texts:

1. **All 4 Electoral Bonds Provisions Still Printed Live (*ADR v. Union of India*, (2024) 5 SCC 1)** — Struck down unanimously by a 5-judge Constitution Bench on 15 February 2024, yet **RBI Act, 1934 s. 31(3)**, **Representation of the People Act, 1951 s. 29C**, **Companies Act, 2013 s. 182**, and **Income-tax Act, 1961 s. 13A** all remain printed unamended as `in_force` in official India Code bare acts (`IndianLaw.ScHoldings.electoralBonds_all_printed_inForce`).
2. **74-Year Zombie Statute (*State of West Bengal v. Anwar Ali Sarkar*, AIR 1952 SC 75)** — Section 5(1) of the **West Bengal Special Courts Act, 1950** (`IND_state_14582`), struck down in India's foundational 7-judge Article 14 decision in 1952, is still published as live law 74 years later. Four **entire** invalidated Acts also remain marked `in_force`: the **NJAC Act, 2014**, **National Tax Tribunal Act, 2005**, **IMDT Act, 1983**, and **Tamil Nadu Vanniyar Reservation Act, 2021**.
3. **Digital Personal Data Protection Act, 2023 s. 25 → Repealed IPC s. 21 (`repealedActRef`, Proved)** — India's flagship 2023 privacy statute still deems Data Protection Board officers public servants under **repealed Section 21 of the Indian Penal Code, 1860** (repealed by the Bharatiya Nyaya Sanhita, 2023 w.e.f. 1 July 2024) instead of **BNS s. 2(28)**.
4. **Copyright Act, 1957 s. 10 → Omitted IPAB (Trade Marks Act s. 83) (`notAmong`, Proved)** — Proved via `Index.lacks`: Copyright Act s. 10 still cross-references **Section 83 of the Trade Marks Act, 1999** (which established the Intellectual Property Appellate Board), omitted by the Tribunals Reforms Act, 2021.
5. **Mutual Circular Statutory Definitions (`circular`)** — In the **Bonded Labour System (Abolition) Act, 1976 s. 2**, `"bonded debt"` is defined in terms of `"bonded labourer"` and `"bonded labourer"` is defined in terms of `"bonded debt"`. The exact same 2-step closed definitional loop recurs in Parliament's **Surrogacy (Regulation) Act, 2021 s. 2** (`"intending couple"` ↔ `"surrogacy"`), **Coast Guard Act, 1978** (`"member"` ↔ `"sailor"`), and **Inland Vessels Act, 2021** (`"salvage"` ↔ `"salvor"`).
6. **Constitution Art. 368(4)–(5) (*Minerva Mills*, 1980) & Art. 323B(2)(f) → Omitted Art. 329A** — Forty-six years after *Minerva Mills Ltd. v. Union of India* ((1980) 3 SCC 625) struck down the 42nd Amendment's ouster of judicial review and unlimited constituent power, Clauses (4) and (5) remain printed verbatim in official bare Constitution editions (`IndianLaw.Const.Faults.f_0336a3ff9c4b`, `f_ba25b27fa98f`). Meanwhile, live **Article 323B(2)(f)** still excludes matters under **Article 329A**, which was omitted by the 44th Amendment Act, 1978 (`f_73743af3fa6b`, kernel-proved `Evidence.inactive`).
7. **Dissolved Planning Commission Still Enacted in Live Central Law (`staleName`)** — **Parliament (Prevention of Disqualification) Act, 1959 s. 3** (and 44 additional live statutory provisions) still grants active statutory authority or office-of-profit exemptions to the **Planning Commission**, dissolved on 1 January 2015.
8. **Assam 1939 Statute Still Grants Appeal to *His Majesty in Council* (`staleName`)** — **Assam Agricultural Income Tax Act, 1939 s. 29** still provides: *"An appeal shall lie to His Majesty in Council from any judgment of the High Court"* — 76 years after India became a Sovereign Republic.
9. **Words-vs-Numerals Contradictions (`figureSlip`)** — A binding **TRAI Direction (2020)** orders compliance within **`"one (21) days"`** (1 vs 21 days); a **Law Commission of India** text prints **`"Rs.50,0001 (Rupees Fifty Thousand only)"`** (₹5,00,001 vs ₹50,000); and the **Code of Civil Procedure, 1908** Order XXIII footnote cites `"the Limitation Act, 1973 (36 of 1963)"`.
10. **Pharmacy Act, 1948 s. 32C (2023 Amendment): Kernel-Proved Unclosed Parenthesis (`parens`, Proved)** — Genuine unbalanced parenthesis in the newly inserted Jammu & Kashmir Pharmacy Act transitional clause, proved by `Evidence.parens` + `Fault.counted` (`rfl`).
11. **Patents Act, 1970: Competing Act-Wide Non-Obstante Clauses (`contradiction`)** — Sections **100**, **124B**, **157A**, and **33** each declare *"Notwithstanding anything contained in this Act"* with no mutual statutory priority rule.
12. **Karnataka Land Reforms Act, 1961 s. 66 (`expired`)** — Still phrased in live mandatory tense requiring filings *"on or before the 31st day of December 1974"* — 52 years expired.

---

## The Zombie Code Ripple

When Parliament replaces a foundational code — such as repealing the **Indian Penal Code, 1860** (→ BNS 2023), **Indian Evidence Act, 1872** (→ BSA 2023), **Companies Act, 1956** (→ Companies Act 2013), or **Land Acquisition Act, 1894** (→ RFCTLARR Act 2013) — thousands of cross-references across Central Acts, State Acts, and Central Regulatory instruments are left pointing to dead statutes. Excluding historical, repeal, and saving clauses, **`11,684` live provisions across India still cite repealed statutes or omitted sections**, led by **5,067** live statutory citations to the repealed Indian Penal Code, 1860 (and **99** live citations to the *Indian Companies Act, 1913* — repealed 70 years ago).

![The Zombie Code Ripple — Live Indian Statutes Still Citing Repealed Codes](visualisations/repealed-code-ripple.png)

---

## Complete Coverage of Indian Law

![Complete Federal, State, Union Territory, Regulatory & Tribunal Coverage of India](visualisations/india-coverage-breakdown.png)

### Constitution of India & Supreme Court Holdings Registry

- **Constitution (`IndianLaw/Const/**`)**: Reconciled through the **106th Constitutional Amendment Act, 2023** — Preamble + **506 Articles** (**473** in force, **33** omitted/repealed) + **12 Schedules** (**748** entries incl. Schedule VII Lists I/II/III, Schedule VIII 22 Languages, Schedule IX 284 Acts, Schedule X Anti-Defection) + 3 Appendices (incl. C.O. 272 & C.O. 273). **965** internal cross-references proved by `decide +kernel`; **21** internal constitutional faults verified (**10** `refToInactive`, **11** `heldUnconstitutional`).
- **Supreme Court Holdings (`IndianLaw/ScHoldings/**`, `data/sc_holdings.jsonl`)**: **57** landmark constitutional holdings verified against official texts; **34** provisions remain printed unamended (`11` Constitution + `17` Central + `6` State).
- **Central Acts & Hohfeldian Rules (`IndianLaw/Central/**`, `IndianLaw/Rules/**`)**: All **1,568** Central Acts (**40,361** sections, **132,997** subdivisions, **153** verified Act `Index`es, **247** `RepealedRegistry` entries, **27,542** kernel-proved live cross-references) + **137,517** quote-verified Hohfeldian `Norm`s across all **31,825** in-force Central sections (`8,358` provisos, `2,820` non-obstante clauses, `26,371` verified rule references).

### All 36 States & Union Territories (`States/<CODE>/` & `results/states/<code>/`)

Every single one of India's **28 States** and **8 Union Territories** is formalized in Lean 4 (**8,544** Acts, **171,195** sections, **679,814** subdivisions, **602** verified Act `Index`es, **105,566** kernel-proved intra-State cross-references, **13,478** verified faults):

| Code | State / Union Territory | Tier | Area (km²) | High Court | Acts | Sections | Subdivisions | Faults |
|---|---|---|---:|---|---:|---:|---:|---:|
| `AP` | Andhra Pradesh | State | 162,968 | High Court of Andhra Pradesh | 190 | 4,976 | 18,227 | 262 |
| `AR` | Arunachal Pradesh | State | 83,743 | Gauhati High Court (Itanagar Bench) | 115 | 3,087 | 12,603 | 261 |
| `AS` | Assam | State | 78,438 | Gauhati High Court | 987 | 3,886 | 17,151 | 322 |
| `BR` | Bihar | State | 94,163 | High Court of Judicature at Patna | 297 | 4,116 | 16,164 | 398 |
| `CG` | Chhattisgarh | State | 135,191 | High Court of Chhattisgarh | 359 | 6,612 | 26,121 | 698 |
| `GA` | Goa | State | 3,702 | High Court of Judicature at Bombay (Goa Bench) | 154 | 5,562 | 17,293 | 294 |
| `GJ` | Gujarat | State | 196,024 | High Court of Gujarat | 226 | 3,131 | 15,857 | 320 |
| `HR` | Haryana | State | 44,212 | High Court of Punjab and Haryana | 211 | 3,239 | 16,802 | 300 |
| `HP` | Himachal Pradesh | State | 55,673 | High Court of Himachal Pradesh | 194 | 5,420 | 18,987 | 262 |
| `JH` | Jharkhand | State | 79,714 | High Court of Jharkhand | 137 | 3,582 | 18,101 | 288 |
| `KA` | Karnataka | State | 191,791 | High Court of Karnataka | 279 | 12,959 | 49,640 | 547 |
| `KL` | Kerala | State | 38,863 | High Court of Kerala | 322 | 6,959 | 26,533 | 508 |
| `MP` | Madhya Pradesh | State | 308,245 | High Court of Madhya Pradesh | 216 | 5,215 | 16,326 | 367 |
| `MH` | Maharashtra | State | 307,713 | High Court of Judicature at Bombay | 379 | 12,868 | 52,194 | 856 |
| `MN` | Manipur | State | 22,327 | High Court of Manipur | 187 | 1,495 | 6,570 | 115 |
| `ML` | Meghalaya | State | 22,429 | High Court of Meghalaya | 105 | 2,528 | 9,475 | 123 |
| `MZ` | Mizoram | State | 21,081 | Gauhati High Court (Aizawl Bench) | 83 | 936 | 3,432 | 108 |
| `NL` | Nagaland | State | 16,579 | Gauhati High Court (Kohima Bench) | 202 | 1,434 | 7,547 | 264 |
| `OR` | Odisha | State | 155,707 | High Court of Orissa | 282 | 3,885 | 16,533 | 280 |
| `PB` | Punjab | State | 50,362 | High Court of Punjab and Haryana | 303 | 6,181 | 23,753 | 639 |
| `RJ` | Rajasthan | State | 342,239 | High Court of Rajasthan | 383 | 11,283 | 47,159 | 872 |
| `SK` | Sikkim | State | 7,096 | High Court of Sikkim | 111 | 1,162 | 7,745 | 139 |
| `TN` | Tamil Nadu | State | 130,058 | High Court of Judicature at Madras | 308 | 5,002 | 21,670 | 332 |
| `TG` | Telangana | State | 112,077 | High Court for the State of Telangana | 259 | 7,736 | 22,773 | 401 |
| `TR` | Tripura | State | 10,486 | High Court of Tripura | 121 | 2,899 | 13,110 | 306 |
| `UP` | Uttar Pradesh | State | 240,928 | High Court of Judicature at Allahabad | 338 | 4,101 | 19,482 | 406 |
| `UK` | Uttarakhand | State | 53,483 | High Court of Uttarakhand | 244 | 1,664 | 16,877 | 279 |
| `WB` | West Bengal | State | 88,752 | High Court at Calcutta | 715 | 10,215 | 36,822 | 827 |
| `AN` | Andaman and Nicobar Islands | Union Territory | 8,249 | High Court at Calcutta (Port Blair Bench) | 45 | 1,891 | 7,649 | 295 |
| `CH` | Chandigarh | Union Territory | 114 | High Court of Punjab and Haryana | 256 | 9,774 | 34,735 | 1,099 |
| `DN` | Dadra and Nagar Haveli and Daman and Diu | Union Territory | 603 | High Court of Judicature at Bombay | 169 | 5,434 | 20,891 | 600 |
| `JK` | Jammu and Kashmir | Union Territory | 55,538 | High Court of Jammu & Kashmir and Ladakh | 137 | 4,548 | 13,164 | 86 |
| `LA` | Ladakh | Union Territory | 166,698 | High Court of Jammu & Kashmir and Ladakh | 55 | 1,733 | 4,263 | 26 |
| `LD` | Lakshadweep | Union Territory | 32 | High Court of Kerala | 1 | 81 | 523 | 8 |
| `DL` | National Capital Territory of Delhi | Union Territory | 1,483 | High Court of Delhi | 96 | 2,962 | 12,091 | 396 |
| `PY` | Puducherry | Union Territory | 479 | High Court of Judicature at Madras | 78 | 2,639 | 11,551 | 194 |
| **36** | **All States & Union Territories** *(+ 23 km² Survey of India boundary reserve = 3,287,263 km²)* | **28 States + 8 UTs** | **3,287,240** | **25 High Courts** | **8,544** | **171,195** | **679,814** | **13,478** |

### All 12 Central Regulators (`IndianLaw/Regulators/` & `results/regulators/<body>/`)

All **12** Central regulatory & statutory bodies (**12,152** instruments, **111,610** provisions, **380,202** subdivisions, **443** verified `Index`es, **17,706** kernel-proved intra-Regulator cross-references, **5,934** faults):

| Code | Regulatory Body | Instruments | Provisions | Subdivisions | Cross-Refs | Faults |
|---|---|---:|---:|---:|---:|---:|
| `RBI` | Reserve Bank of India | 2,640 | 30,485 | 88,087 | 8,408 | 1,477 |
| `MOEFCC` | Ministry of Environment, Forest and Climate Change | 1,399 | 13,744 | 57,785 | 6,136 | 125 |
| `SEBI` | Securities and Exchange Board of India | 1,144 | 13,657 | 78,809 | 4,211 | 542 |
| `LCI` | Law Commission of India | 558 | 11,603 | 22,738 | 15,227 | 1,439 |
| `TRAI` | Telecom Regulatory Authority of India | 834 | 10,172 | 11,346 | 2,417 | 404 |
| `MCA` | Ministry of Corporate Affairs | 2,666 | 10,028 | 34,800 | 6,586 | 423 |
| `SGST` | State GST Authorities & Notifications | 354 | 8,590 | 48,103 | 16,213 | 667 |
| `DFS` | Department of Financial Services | 283 | 4,031 | 18,089 | 3,535 | 332 |
| `CPCB` | Central Pollution Control Board | 558 | 2,966 | 3,959 | 1,002 | 90 |
| `IRDAI` | Insurance Regulatory and Development Authority of India | 314 | 2,952 | 10,324 | 2,633 | 237 |
| `DGFT` | Directorate General of Foreign Trade | 1,233 | 2,218 | 1,600 | 648 | 51 |
| `CBIC` | Central Board of Indirect Taxes and Customs | 169 | 1,164 | 4,562 | 2,371 | 147 |
| **12** | **All Central Regulators** | **12,152** | **111,610** | **380,202** | **69,387** | **5,934** |

### All 15 National Statutory Tribunals (`IndianLaw/Tribunals/`)

All **15** national tribunals profiled live from Vaquill tribunal Parquet datasets (**813,168** matters, **557,216** judgments, **273** benches, **11** governed by the Tribunals Reforms Act, 2021, **10** kernel-checked fault certificates, universal *L. Chandra Kumar* writ-review theorem `all_tribunals_subject_to_art226`):

| # | Acronym | Tribunal | Constitutional Basis | Parent Statute | Est. | Benches | Matters | Judgments | TRA 2021 |
|---|---|---|---|---|---:|---:|---:|---:|:---:|
| 01 | **APTEL** | Appellate Tribunal for Electricity | `statutoryEntry` | Electricity Act, 2003 | 2005 | 63 | 2,707 | 2,707 | Sl. 13 |
| 02 | **ATFP** | Appellate Tribunal for Forfeited Property (SAFEMA/PMLA/NDPS/PBPT/FEMA) | `art323B` | SAFEMA, 1976 | 1977 | 1 | 3,359 | 456 | Sl. 4 |
| 03 | **CAT** | Central Administrative Tribunal (Legacy Portal, 1985–2023) | `art323A` | Administrative Tribunals Act, 1985 | 1985 | 41 | 162,439 | 162,439 | Sl. 6 |
| 04 | **CAT-CIS** | Central Administrative Tribunal (CIS Orders, 2021–2025, incl. Jammu & Srinagar) | `art323A` | Administrative Tribunals Act, 1985 | 1985 | 19 | 181,429 | 0 | Sl. 6 |
| 05 | **CCI** | Competition Commission of India | `statutoryEntry` | Competition Act, 2002 | 2003 | 1 | 2,944 | 2,944 | — |
| 06 | **CESTAT** | Customs, Excise and Service Tax Appellate Tribunal | `art323B` | Customs Act, 1962 | 1982 | 9 | 122,612 | 122,612 | Sl. 3 |
| 07 | **DRT** | Debts Recovery Tribunals & DRATs | `statutoryEntry` | Recovery of Debts & Bankruptcy Act, 1993 | 1993 | 44 | 108,395 | 52,339 | Sl. 9 |
| 08 | **GST AAR** | GST Authority for Advance Ruling (22 State/UT Authorities) | `art323B` | CGST Act, 2017 | 2017 | 22 | 2,618 | 2,618 | — |
| 09 | **IBBI** | Insolvency and Bankruptcy Board of India (Disciplinary Committee) | `statutoryEntry` | Insolvency and Bankruptcy Code, 2016 | 2016 | 15 | 1,580 | 1,533 | — |
| 10 | **ITAT** | Income Tax Appellate Tribunal (India's Oldest Tribunal) | `art323B` | Income-tax Act, 1961 → 2025 | 1941 | 30 | 115,074 | 115,074 | Sl. 2 |
| 11 | **NCLT** | National Company Law Tribunal | `statutoryEntry` | Companies Act, 2013 & IBC 2016 | 2016 | 16 | 63,487 | 47,970 | Sl. 16 |
| 12 | **NGT** | National Green Tribunal | `statutoryEntry` | National Green Tribunal Act, 2010 | 2010 | 5 | 34,350 | 34,350 | Sl. 15 |
| 13 | **RERA** | Real Estate Regulatory Authorities & REATs | `statutoryEntry` | RERA, 2016 | 2016 | 3 | 1,530 | 1,530 | — |
| 14 | **SAT** | Securities Appellate Tribunal | `statutoryEntry` | SEBI Act, 1992 | 1995 | 3 | 9,296 | 9,296 | Sl. 8 |
| 15 | **TDSAT** | Telecom Disputes Settlement and Appellate Tribunal | `statutoryEntry` | TRAI Act, 1997 | 2000 | 1 | 1,348 | 1,348 | Sl. 11 |
| **15** | **All** | **All 15 National Tribunals** *(combined CAT = 343,868)* | **2 Art.323A · 4 Art.323B · 9 Entry** | **15 Statutory Frameworks** | **1941–2017** | **273** | **813,168** | **557,216** | **11** |

### Territorial Exhaustiveness (`5,592,406 km²`) & Constitutional Instruments (`IndianLaw/Instruments/`)

`IndianLaw.Instruments.TerritorialCoverage` proves a complete, zero-gap constitutional partition across all **43** territorial, maritime, vertical airspace, and extraterritorial legal zones:

- **Land Territory (`3,287,263 km²`)**: 28 States (`3,054,044 km²`) + 8 Union Territories (`233,196 km²`) + Survey of India boundary reconciliation reserve (`23 km²`) — kernel-proved by `all_28_states_covered`, `all_8_uts_covered`, `total_land_sq_km_accounted`, and universal `every_sq_km_governed`.
- **Maritime Territory (`2,305,143 km²` EEZ)**: 12 NM Territorial Waters, 24 NM Contiguous Zone, Continental Shelf, and 200 NM Exclusive Economic Zone (Maritime Zones Act, 1976 & Art. 297) → **`5,592,406 km²`** total Land + EEZ — plus sovereign Airspace and Art. 245(2) Extraterritorial Parliamentary laws.
- **All 9 Special Enclave Overlay Regimes**: Fifth Schedule Scheduled Areas (`10` States + PESA 1996), Sixth Schedule Autonomous District Councils (`10` ADCs across Assam, Meghalaya, Tripura, Mizoram), Articles 371–371J (`11` special provisions), 4 Inner Line Permit States (BEFR 1873), 62 Military Cantonments, SEZs, 12 Major Ports, Protected Forests/CRZ, and Parts IX/IXA Local Self-Government (`29` Panchayat + `18` Municipal subjects linked to `102` Panchayat & `224` Municipal Acts).
- **Constitutional Orders, Procedural Rules, UT Regulations & Special Regimes**: `21` Constitutional Orders & Art. 77(3) Business Rules (incl. C.O. 48/272/273), `8` Parliamentary & SC procedural instruments with a formal Ordinance Lifecycle state machine (`repromulgation_is_constitutional_fraud` [*D.C. Wadhwa* / *Krishna Kumar Singh*]), `28` Art. 240 UT Presidential Regulations (supplementing Lakshadweep, Ladakh, A&N, DNHDD), `16` Personal Law statutes (incl. Goa Portuguese Civil Code 1867 & Uttarakhand UCC 2024), all `51` CPC First Schedule Orders (`cpc_orders_contiguous_1_to_51`), live Art. 372 pre-1950 continuity audit (**894** live pre-1950 Acts, oldest **1806**), and `19` 2024–2026 enactments (incl. Income-tax Act, 2025).

---

## India's Gödel's Loophole & the Basic Structure Doctrine (`BasicStructure/`)

In 1947 Kurt Gödel conjectured that the US Constitution admitted a lawful path to dictatorship. In **India**, this was not theoretical — it unfolded across three decades of constitutional conflict between **1950 and 1980**. `BasicStructure/` formalizes all five amendment regimes, the 1975–77 Emergency, Article 368(2) double-quorum arithmetic, and Tenth Schedule anti-defection whip mechanics across **84 public Lean 4 theorems** (see [`BasicStructure/README.md`](BasicStructure/README.md)):

![India's Gödel's Loophole & Basic Structure Timeline (1950–2026)](visualisations/basic-structure-timeline.png)

| Proved Lean 4 Theorem | Constitutional Result |
|---|---|
| `pre_kesavananda_loophole` | Under `Const1950` and `Const1971`, both `.literal1950` and `.selfProtecting` admit a lawful 2-step `Loophole` to irreversible dictatorship (requiring State ratification on Step 1 via Art. 368(2) proviso (e)). |
| `golaknath_locks_part_iii_but_leaves_art368_open` | *I.C. Golaknath* (1967) blocks direct abridgement of Part III Fundamental Rights (Art. 21), yet leaves Article 368 (Part XX) and non-Part-III institutional structure open to capture. |
| `kesavananda_closes_loophole` | *Kesavananda Bharati* (1973, 13-judge bench, 7–6) makes all 8 Basic Structure pillars inductively invariant across **every** finite lawful amendment chain — closing Gödel's loophole permanently. |
| `minerva_mills_42nd_unlawful` | The 42nd Amendment's Art. 368(4)–(5) fails `Lawful .basicStructure1973` even with State ratification — whereas unchecked (`forty_second_without_basic_structure_enables_total_capture`), Parliament alone could establish total dictatorship in **1 step**. |
| `emergency_1975_suspends_art21` vs `post_44th_protects_art20_art21` | Proves that the June 1975 Emergency satisfied the literal 1950 text (`"internal disturbance"`, no written Cabinet advice, suspending Art. 21), and proves universally that the 44th Amendment (1978) permanently closed this loophole. |
| `fewest_votes_art368_2026` & `double_threshold_strictly_beats_quorum_trick` | India's Art. 368(2) double-majority rule (strict majority of total membership AND ≥ 2/3 present & voting) requires **`[272 LS, 123 RS, 14 States, 1 President]`**, mathematically closing the US Art. V quorum-shrinking trick (`[37, 17, 14, 1]`). |
| `tenth_schedule_whip_amplification` | Concrete 543-seat witness: a 280-seat party with 25 dissenters fails Art. 368(2) pre-1985 (`255 < 272`) but passes post-1985 (`280 ≥ 272`), yet still cannot bypass the `total / 2 + 1` floor (`tenth_schedule_cannot_bypass_total_majority`). |
| `no_coalition_defeats_basic_structure` | Even a unanimous coalition (`543/543` Lok Sabha + `245/245` Rajya Sabha + `28/28` States + President + Tenth Schedule whip) cannot lawfully defeat the Basic Structure. |

---

## Indian Parliamentary Bill Linter (`BillLint/`)

`tools/lint_bill.py` checks any draft Parliamentary Bill (JSON or plain Bare-Act text) against all **1,568 Central Acts**, **506 Constitutional Articles**, and the **Supreme Court Holdings Registry**, emitting a self-contained Lean 4 proof module:

- **Draft Bill (`BillLint/DraftBill2026.lean`)**: *The Digital Evidence and Cyber Adjudication (Amendment) Bill, 2026* — catches all **9** real-world Indian drafting faults across all 5 families (repealed IEA 1872 s. 65B → BSA 2023 s. 63, struck-down IT Act s. 66A, dangling `sub-section (9)`, level slip `"clause (2)"`, duplicate `(b)`, skipped `(c)`, unbalanced parentheses, ₹10,00,000 boundary contradiction, and Art. 226 writ ouster violating *L. Chandra Kumar*).
- **Revised Bill (`BillLint/RevisedBill2026.lean`)**: All 9 defects remediated; Lean 4 proves **`bill_no_faults : faults = [] := rfl`** and **26 live cross-references** (`bill_sound`, `bill_parens_balanced`).
- **Live Enacted Act Audit (`BillLint/DpdpAct2023.lean`, [`examples/bills/dpdp_2023_lint_report.md`](examples/bills/dpdp_2023_lint_report.md))**: Auditing Parliament's *Digital Personal Data Protection Act, 2023* (`IND_central_22037`) verifies **80 live cross-references** and catches **1 kernel-proved defect**: Section 25 still cites **repealed IPC s. 21** instead of **BNS s. 2(28)**.

```bash
python3 tools/lint_bill.py examples/bills/digital_evidence_amendment_bill_2026_draft.json \
  --corpus-dir build/corpus --lean-out BillLint/DraftBill2026.lean --check-lean
```

---

## Lean 4 Architecture, Verification & Audit

The repository spans **2,141 Lean 4 files**, **8,427 explicit theorems**, and **1,272 verified `IndexPart` proofs** — with **zero `sorry`**, **zero `native_decide`**, and **zero custom axioms**:

| Layer | `.lean` Files | Explicit `theorem`s | `IndexPart` Proofs |
|---|---:|---:|---:|
| Kernel (`IndianLaw.Kernel`) | 5 | 59 | 7 |
| Constitution of India (`IndianLaw.Const`) | 9 | 53 | 5 |
| Supreme Court Holdings (`IndianLaw.ScHoldings`) | 2 | 46 | 0 |
| Central Acts & Refs (`IndianLaw.Central`) | 441 | 231 | 164 |
| All 36 States & Union Territories (`States.*`) | 752 | 1,290 | 638 |
| All 12 Central Regulators (`IndianLaw.Regulators`) | 318 | 227 | 448 |
| All 15 National Tribunals (`IndianLaw.Tribunals`) | 2 | 16 | 2 |
| Constitutional Orders & Territorial Coverage (`IndianLaw.Instruments`) | 6 | 59 | 5 |
| Hohfeldian Central Rules (`IndianLaw.Rules`) | 93 | 1,902 | 0 |
| Fault Proof Certificates (`IndianLaw.Faults` & `States.Faults`) | 497 | 4,425 | 0 |
| Basic Structure / India's Gödel's Loophole (`BasicStructure`) | 11 | 89 | 0 |
| Parliamentary Bill Linter (`BillLint`) | 4 | 30 | 3 |
| Root Hub (`IndianLaw.lean`) | 1 | 0 | 0 |
| **Total** | **2,141** | **8,427** | **1,272** |

```bash
# Verify the Lean 4 formalization (Lean v4.35.0)
lake build IndianLaw States BasicStructure BillLint

# Audit for zero sorry / native_decide / custom axioms + #print axioms check
./tools/audit.sh
```

See [`REPRODUCE.md`](REPRODUCE.md) for full end-to-end build commands and [`REPORT.md`](REPORT.md) for the complete technical methodology.

### Honest Limits

- **Statutory & PDF source fidelity**: Upstream India Code and State portals include scanned PDFs where source-level OCR issues (e.g. footnote markers fused into section numbers or partial act ingestions) occur; filters aggressively reject noisy PDF artefacts, and structural provenance defects are labeled explicitly.
- **Section 8 of the General Clauses Act, 1897**: Many live references to repealed statutes (such as IPC 1860 or Companies Act 1956) continue to operate legally by statutory construction under s. 8 of the General Clauses Act, 1897; surfacing them provides a complete machine-checked ledger for consequential legislative revision.
- **Epistemic discipline**: Reading-only findings, competing non-obstante clauses, circular definitions, and judicial invalidation holdings (`Evidence.proves = false`) are never marked `proved`. Only structural properties formally checked by Lean 4's kernel with `Evidence.proves = true` carry `basis = proved`.
- **Not legal advice**: Official Gazette publications, India Code (`indiacode.nic.in`), Legislative Department editions, and Supreme Court Reports remain the sole legally authoritative texts.

---

## License & Attribution

- **Code, Lean 4 Kernel, Proofs & Tooling**: [Apache License 2.0](LICENSE).
- **Curated Datasets, Normalized Metadata & Fault Catalogs**: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), preserving upstream attribution to the **Vaquill Open India Law** corpus (`v2026.08.1`, CC BY 4.0) and open official Constitution mirrors.
- **Official Indian Legislative & Judicial Texts**: Reproduced under **Section 52(1)(q) of the Copyright Act, 1957** (Act No. 14 of 1957), which provides that reproduction or publication of any Act of a Legislature, report of a Government committee/commission, or judgment/order of a court or tribunal does not constitute copyright infringement.
