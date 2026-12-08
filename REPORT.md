# Technical Report — `lean-indian-law`

Comprehensive methodology, corpus inventory, verified fault catalog, Basic Structure proofs, and audit report for the Lean 4 formalization of the law of the Republic of India.

- **Fault export source**: `data/faults.jsonl`
- **Primary statutory & regulatory corpus**: Vaquill Open India Law Parquet snapshot `v2026.08.1` (49 legislation & regulatory Parquet files + 15 tribunal Parquet files; derived from India Code `indiacode.nic.in`, eGazette, and official regulatory portals)
- **Constitutional text**: Constitution of India as amended up to the **106th Constitutional Amendment Act, 2023** (reconciled across Ministry of Law & Justice 2026 bare edition, `Constitution-of-India/Constitution_of_India` PART01–22 + SCHEDULE01–12, and official appendices incl. C.O. 272 & C.O. 273)
- **Proof assistant**: Lean `v4.35.0` — **zero `sorry`**, **zero `native_decide`**, **zero custom axioms**

## 1. Executive Summary

| Metric | Count |
|---|---:|
| Statutory & regulatory enactments / instruments (+ Constitution of India) | **22,264** (21,166 in force, 1,098 inactive) |
| Canonical sections & constitutional articles | **323,672** (323,166 statutory/regulatory + 506 Constitution articles + 12 Schedules) |
| Hierarchical subdivisions | **1,193,013** |
| Structured cross-references mapped | **321,847** |
| Hohfeldian normative rules extracted (Central Acts, 100% quote-verified) | **137,517** (across 31,825 in-force Central sections) |
| States & Union Territories covered | **36 / 36** (all 28 States + all 8 Union Territories) |
| Central Regulators covered | **12 / 12** (RBI, SEBI, MCA, MOEFCC, CBIC, State GST, TRAI, DFS, IRDAI, CPCB, DGFT, Law Commission) |
| National Statutory Tribunals profiled | **15 / 15** (**813,168** matters, **557,216** judgments, **273** benches) |
| Territorial legal coverage proved in Lean 4 | **5,592,406 km²** (3,287,263 km² Land + 2,305,143 km² 200 NM EEZ) |
| Supreme Court constitutional holdings verified | **57** (**34** still printed unamended in official text) |
| **Total verified faults** | **21,766** (**19,951** [91.7%] proved in Lean, 1,172 mechanical, 643 reading) |

## 2. Corpus Completeness Across India

### 2.1 High-Level Corpus Matrix

| Layer | Enactments | Sections / Arts | Subdivisions | Cross-Refs | Faults |
|---|---:|---:|---:|---:|---:|
| Constitution of India (up to 106th Amdt) | 1 (506 Arts, 12 Scheds) | 519 | 0 | 965 | 21 |
| Central Acts of Parliament | 1,568 | 40,361 | 132,997 | 42,560 | 2,308 |
| All 36 States & Union Territories | 8,544 | 171,195 | 679,814 | 208,935 | 13,478 |
| All 12 Central Regulators | 12,152 | 111,610 | 380,202 | 69,387 | 5,934 |
| 15 Tribunals & Constitutional Instruments | 15 Tribunals + 57 Instruments | 273 benches + 57 CPC Orders | 813,168 matters | — | 25 |
| **All India** | **22,264 + Const.** | **323,672** | **1,193,013** | **321,847** | **21,766** |

### 2.2 All 28 States & 8 Union Territories

| Code | Jurisdiction | Tier | Area (km²) | High Court | Acts | Sections | Subdivisions | Cross-Refs | Faults | Proved |
|---|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| `AP` | Andhra Pradesh | State | 162,968 | High Court of Andhra Pradesh | 190 | 4,976 | 18,227 | 4,205 | 262 | 230 |
| `AR` | Arunachal Pradesh | State | 83,743 | Gauhati High Court (Itanagar Bench) | 115 | 3,087 | 12,603 | 3,334 | 261 | 251 |
| `AS` | Assam | State | 78,438 | Gauhati High Court | 987 | 3,886 | 17,151 | 5,708 | 322 | 300 |
| `BR` | Bihar | State | 94,163 | High Court of Judicature at Patna | 297 | 4,116 | 16,164 | 5,250 | 398 | 368 |
| `CG` | Chhattisgarh | State | 135,191 | High Court of Chhattisgarh | 359 | 6,612 | 26,121 | 10,162 | 698 | 655 |
| `GA` | Goa | State | 3,702 | High Court of Judicature at Bombay (Goa Bench) | 154 | 5,562 | 17,293 | 4,408 | 294 | 256 |
| `GJ` | Gujarat | State | 196,024 | High Court of Gujarat | 226 | 3,131 | 15,857 | 5,612 | 320 | 294 |
| `HR` | Haryana | State | 44,212 | High Court of Punjab and Haryana | 211 | 3,239 | 16,802 | 4,320 | 300 | 279 |
| `HP` | Himachal Pradesh | State | 55,673 | High Court of Himachal Pradesh | 194 | 5,420 | 18,987 | 4,558 | 262 | 225 |
| `JH` | Jharkhand | State | 79,714 | High Court of Jharkhand | 137 | 3,582 | 18,101 | 4,288 | 288 | 269 |
| `KA` | Karnataka | State | 191,791 | High Court of Karnataka | 279 | 12,959 | 49,640 | 10,674 | 547 | 471 |
| `KL` | Kerala | State | 38,863 | High Court of Kerala | 322 | 6,959 | 26,533 | 7,110 | 508 | 486 |
| `MP` | Madhya Pradesh | State | 308,245 | High Court of Madhya Pradesh | 216 | 5,215 | 16,326 | 4,888 | 367 | 343 |
| `MH` | Maharashtra | State | 307,713 | High Court of Judicature at Bombay | 379 | 12,868 | 52,194 | 17,340 | 856 | 739 |
| `MN` | Manipur | State | 22,327 | High Court of Manipur | 187 | 1,495 | 6,570 | 1,907 | 115 | 105 |
| `ML` | Meghalaya | State | 22,429 | High Court of Meghalaya | 105 | 2,528 | 9,475 | 1,895 | 123 | 121 |
| `MZ` | Mizoram | State | 21,081 | Gauhati High Court (Aizawl Bench) | 83 | 936 | 3,432 | 1,288 | 108 | 101 |
| `NL` | Nagaland | State | 16,579 | Gauhati High Court (Kohima Bench) | 202 | 1,434 | 7,547 | 2,388 | 264 | 260 |
| `OR` | Odisha | State | 155,707 | High Court of Orissa | 282 | 3,885 | 16,533 | 4,674 | 280 | 253 |
| `PB` | Punjab | State | 50,362 | High Court of Punjab and Haryana | 303 | 6,181 | 23,753 | 7,471 | 639 | 602 |
| `RJ` | Rajasthan | State | 342,239 | High Court of Rajasthan | 383 | 11,283 | 47,159 | 10,951 | 872 | 823 |
| `SK` | Sikkim | State | 7,096 | High Court of Sikkim | 111 | 1,162 | 7,745 | 2,327 | 139 | 132 |
| `TN` | Tamil Nadu | State | 130,058 | High Court of Judicature at Madras | 308 | 5,002 | 21,670 | 6,441 | 332 | 302 |
| `TG` | Telangana | State | 112,077 | High Court for the State of Telangana | 259 | 7,736 | 22,773 | 7,253 | 401 | 357 |
| `TR` | Tripura | State | 10,486 | High Court of Tripura | 121 | 2,899 | 13,110 | 4,476 | 306 | 295 |
| `UP` | Uttar Pradesh | State | 240,928 | High Court of Judicature at Allahabad | 338 | 4,101 | 19,482 | 6,004 | 406 | 369 |
| `UK` | Uttarakhand | State | 53,483 | High Court of Uttarakhand | 244 | 1,664 | 16,877 | 5,368 | 279 | 258 |
| `WB` | West Bengal | State | 88,752 | High Court at Calcutta | 715 | 10,215 | 36,822 | 14,956 | 827 | 785 |
| `AN` | Andaman and Nicobar Islands | Union Territory | 8,249 | High Court at Calcutta (Port Blair Bench) | 45 | 1,891 | 7,649 | 3,347 | 295 | 281 |
| `CH` | Chandigarh | Union Territory | 114 | High Court of Punjab and Haryana | 256 | 9,774 | 34,735 | 15,155 | 1,099 | 1,035 |
| `DN` | Dadra and Nagar Haveli and Daman and Diu | Union Territory | 603 | High Court of Judicature at Bombay | 169 | 5,434 | 20,891 | 7,805 | 600 | 552 |
| `JK` | Jammu and Kashmir | Union Territory | 55,538 | High Court of Jammu & Kashmir and Ladakh | 137 | 4,548 | 13,164 | 3,266 | 86 | 85 |
| `LA` | Ladakh | Union Territory | 166,698 | High Court of Jammu & Kashmir and Ladakh | 55 | 1,733 | 4,263 | 1,124 | 26 | 26 |
| `LD` | Lakshadweep | Union Territory | 32 | High Court of Kerala | 1 | 81 | 523 | 191 | 8 | 6 |
| `DL` | National Capital Territory of Delhi | Union Territory | 1,483 | High Court of Delhi | 96 | 2,962 | 12,091 | 4,631 | 396 | 378 |
| `PY` | Puducherry | Union Territory | 479 | High Court of Judicature at Madras | 78 | 2,639 | 11,551 | 4,160 | 194 | 166 |
| **36** | **All States & UTs Subtotal** | **28 States + 8 UTs** | **3,287,240** | 25 High Courts | **8,544** | **171,195** | **679,814** | **208,935** | **13,478** | **12,458** |

### 2.3 All 12 Central Regulators

| Code | Regulatory Body | Instruments | In Force | Provisions | Subdivisions | Cross-Refs | Faults | Proved |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `RBI` | Reserve Bank of India | 2,640 | 2,640 | 30,485 | 88,087 | 8,408 | 1,477 | 1,433 |
| `MOEFCC` | Ministry of Environment, Forest and Climate Change | 1,399 | 1,399 | 13,744 | 57,785 | 6,136 | 125 | 119 |
| `SEBI` | Securities and Exchange Board of India | 1,144 | 766 | 13,657 | 78,809 | 4,211 | 542 | 521 |
| `LCI` | Law Commission of India | 558 | 558 | 11,603 | 22,738 | 15,227 | 1,439 | 1,166 |
| `TRAI` | Telecom Regulatory Authority of India | 834 | 834 | 10,172 | 11,346 | 2,417 | 404 | 373 |
| `MCA` | Ministry of Corporate Affairs | 2,666 | 2,666 | 10,028 | 34,800 | 6,586 | 423 | 407 |
| `SGST` | State GST Authorities & Notifications | 354 | 354 | 8,590 | 48,103 | 16,213 | 667 | 624 |
| `DFS` | Department of Financial Services | 283 | 283 | 4,031 | 18,089 | 3,535 | 332 | 325 |
| `CPCB` | Central Pollution Control Board | 558 | 558 | 2,966 | 3,959 | 1,002 | 90 | 88 |
| `IRDAI` | Insurance Regulatory and Development Authority of India | 314 | 314 | 2,952 | 10,324 | 2,633 | 237 | 233 |
| `DGFT` | Directorate General of Foreign Trade | 1,233 | 1,233 | 2,218 | 1,600 | 648 | 51 | 51 |
| `CBIC` | Central Board of Indirect Taxes and Customs | 169 | 169 | 1,164 | 4,562 | 2,371 | 147 | 147 |
| **12** | **All Regulators Subtotal** | **12,152** | **11,774** | **111,610** | **380,202** | **69,387** | **5,934** | **5,487** |

### 2.4 All 15 National Statutory Tribunals

| # | Tribunal | Constitutional Basis | Parent Statute | Est. | Benches | Matters | Judgments | TRA 2021 |
|---|---|---|---|---:|---:|---:|---:|:---:|
| 01 | **APTEL** — Appellate Tribunal for Electricity | `statutoryEntry` | The Electricity Act, 2003 | 2005 | 63 | 2,707 | 2,707 | Sl. 13 |
| 02 | **ATFP** — Appellate Tribunal for Forfeited Property (Unified SAFEMA/PMLA/NDPS/PBPT/FEMA Tribunal) | `art323B` | The Smugglers and Foreign Exchange Manipulators (Forfeiture of Property) Act, 1976 | 1977 | 1 | 3,359 | 456 | Sl. 4 |
| 03 | **CAT** — Central Administrative Tribunal (Legacy Judgments Portal, 1985-2023) | `art323A` | The Administrative Tribunals Act, 1985 | 1985 | 41 | 162,439 | 162,439 | Sl. 6 |
| 04 | **CAT-CIS** — Central Administrative Tribunal (Case Information System Orders, 2021-2025, 19 Benches incl. Jammu & Srinagar) | `art323A` | The Administrative Tribunals Act, 1985 | 1985 | 19 | 181,429 | 0 | Sl. 6 |
| 05 | **CCI** — Competition Commission of India (Quasi-Judicial Antitrust & Combination Regulator) | `statutoryEntry` | The Competition Act, 2002 | 2003 | 1 | 2,944 | 2,944 | — |
| 06 | **CESTAT** — Customs, Excise and Service Tax Appellate Tribunal | `art323B` | The Customs Act, 1962 | 1982 | 9 | 122,612 | 122,612 | Sl. 3 |
| 07 | **DRT** — Debts Recovery Tribunals and Debts Recovery Appellate Tribunals | `statutoryEntry` | The Recovery of Debts and Bankruptcy Act, 1993 | 1993 | 44 | 108,395 | 52,339 | Sl. 9 |
| 08 | **GST AAR** — Goods and Services Tax Authority for Advance Ruling (22 State/UT Authorities) | `art323B` | The Central Goods and Services Tax Act, 2017 | 2017 | 22 | 2,618 | 2,618 | — |
| 09 | **IBBI** — Insolvency and Bankruptcy Board of India (Disciplinary Committee & Quasi-Judicial Orders) | `statutoryEntry` | The Insolvency and Bankruptcy Code, 2016 | 2016 | 15 | 1,580 | 1,533 | — |
| 10 | **ITAT** — Income Tax Appellate Tribunal (India's Oldest Statutory Tribunal, est. 25 Jan 1941) | `art323B` | The Income-tax Act, 1961 | 1941 | 30 | 115,074 | 115,074 | Sl. 2 |
| 11 | **NCLT** — National Company Law Tribunal (Corporate & Insolvency Adjudicating Authority) | `statutoryEntry` | The Companies Act, 2013 | 2016 | 16 | 63,487 | 47,970 | Sl. 16 |
| 12 | **NGT** — National Green Tribunal | `statutoryEntry` | The National Green Tribunal Act, 2010 | 2010 | 5 | 34,350 | 34,350 | Sl. 15 |
| 13 | **RERA** — Real Estate Regulatory Authorities and Real Estate Appellate Tribunals (Punjab REAT, MahaRERA, Delhi REAT) | `statutoryEntry` | The Real Estate (Regulation and Development) Act, 2016 | 2016 | 3 | 1,530 | 1,530 | — |
| 14 | **SAT** — Securities Appellate Tribunal | `statutoryEntry` | The Securities and Exchange Board of India Act, 1992 | 1995 | 3 | 9,296 | 9,296 | Sl. 8 |
| 15 | **TDSAT** — Telecom Disputes Settlement and Appellate Tribunal (incl. merged Cyber & AERA Appellate Tribunals) | `statutoryEntry` | The Telecom Regulatory Authority of India Act, 1997 | 2000 | 1 | 1,348 | 1,348 | Sl. 11 |
| **15** | **All Tribunals Subtotal** | 2 Art.323A · 4 Art.323B · 9 Entry | 15 Enabling Frameworks | 1941–2017 | **273** | **813,168** | **557,216** | **11 governed** |

### 2.5 Territorial Exhaustiveness & Constitutional Instruments

`IndianLaw.Instruments.TerritorialCoverage` proves a complete, gap-free legal partition across all **43** territorial, maritime, vertical airspace, and extraterritorial zones of the Republic of India:
- **Land Territory (`3,287,263 km²`)**: 28 States (`3,054,044 km²`) + 8 Union Territories (`233,196 km²`) + Survey of India inter-State boundary reconciliation reserve (`23 km²`, MP 7 + CG 3 + AP/Puducherry 13) — proved by `total_land_sq_km_accounted` and universal `every_sq_km_governed`.
- **Maritime Zones (Maritime Zones Act, 1976 & Art. 297)**: 12 NM Territorial Waters, 24 NM Contiguous Zone, Continental Shelf, and 200 NM Exclusive Economic Zone (**`2,305,143 km²`**) → **`5,592,406 km²`** total Land + EEZ.
- **Vertical Airspace & Art. 245(2) Extraterritoriality**: Sovereign airspace column + global-nexus Parliamentary enactments.
- **All 9 Special Enclave Overlays**: Fifth Schedule Scheduled Areas (10 States + PESA 1996), Sixth Schedule Autonomous District Councils (10 ADCs across Assam, Meghalaya, Tripura, Mizoram), Articles 371–371J Special State provisions (11), 4 Inner Line Permit States (BEFR 1873), 62 Military Cantonments, SEZs, 12 Major Ports, Protected Forests/CRZ, and Parts IX/IXA Local Self-Government (29 Panchayat + 18 Municipal subjects linked to 102 in-force Panchayat Acts and 224 Municipal Acts).
- **Pre-1950 Art. 372 Continuity**: Live audit of all 37 legislation Parquet files found **1,528** pre-1950 enactments, of which **894** remain `in_force` (198 Central, 569 State, 127 UT; oldest: *Bengal Troops Transport and Travellers' Assistance Regulation, 1806* [`IND_state_15668`]).
- **Civil Procedure Code & Subordinate Instruments**: All **51** CPC First Schedule Orders (I–LI) + **6** supplementary Orders verified contiguous (`cpc_orders_contiguous_1_to_51`), **21** Constitutional Orders & Art. 77(3) Business Rules, **28** Art. 240 UT Presidential Regulations & Adaptation Orders, **16** Personal Law statutes (incl. Goa Portuguese Civil Code 1867 & Uttarakhand UCC 2024), and **19** 2024–2026 enactments (incl. Income-tax Act, 2025 w.e.f. 1 April 2026).

## 3. Hohfeldian Normative Rules (Central Acts)

All **31,825** in-force Central statutory sections were decomposed into **137,517** structured Hohfeldian `Norm` records across all 14 `NKind` categories. **137,517 / 137,517 (100.0%)** carry verbatim quotes verified word-for-word against the official text, with **18,889** linked to verified Central cross-references, **8,358** carrying statutory provisos (`hasProviso = true`), and **2,820** carrying non-obstante clauses (`hasNonObstante = true`).

| Hohfeldian `NKind` | Extracted Norms | Share |
|---|---:|---:|
| `duty` | 73,421 | 53.4% |
| `other` | 18,117 | 13.2% |
| `power` | 9,826 | 7.1% |
| `permission` | 9,574 | 7.0% |
| `definition` | 7,834 | 5.7% |
| `prohibition` | 5,579 | 4.1% |
| `effect` | 4,922 | 3.6% |
| `penalty` | 2,775 | 2.0% |
| `procedure` | 1,418 | 1.0% |
| `purpose` | 1,388 | 1.0% |
| `right` | 1,193 | 0.9% |
| `exemption` | 803 | 0.6% |
| `establishment` | 501 | 0.4% |
| `appropriation` | 166 | 0.1% |

## 4. Fault Taxonomy & Complete Results

Every fault belongs to one of **5 families** and **19 canonical `IndianLaw.FaultKind` constructors**, and is tagged with its epistemic **basis**:
- **Proved in Lean (`19,951`, 91.7%)**: Backed by a structural `Evidence` constructor where `Evidence.proves = true` (`repealedActRef`, `parens`, `notAmong`, `duplicate`, `missingWords`, `levelSlip`, `inactive`, `missing`, `gapWords`, `gap`).
- **Mechanical (`1,172`)**: Detected mechanically via official tables, Supreme Court invalidation registry (`Evidence.held`), compiler notes (`Evidence.compilerNote`), or unproved structural checks.
- **Reading (`643`)**: Textual/semantic findings (circular definitions, competing non-obstante contradictions, conflicting definitions, abolished body names, words-vs-numerals slips, expired deadlines). A reading-only fault is **never** marked proved.

### 4.1 Faults by Family, Kind, and Basis

| Family | Kind | Description | Total | Proved | Mechanical | Reading |
|---|---|---|---:|---:|---:|---:|
| `reference` | `refToInactive` | Cites an Act, article, or subdivision that is repealed, omitted, or superseded | **11,684** | 10,593 | 1,091 | 0 |
| `reference` | `danglingRef` | Cites a section or subdivision that does not exist | **4,033** | 4,033 | 0 | 0 |
| `reference` | `wrongReference` | Wrong level word (e.g. clause vs sub-section) or direct self-reference | **222** | 186 | 36 | 0 |
| `numbering` | `duplicateDesignation` | Two subdivisions under one parent with the same designation | **1,671** | 1,671 | 0 | 0 |
| `numbering` | `designationGap` | Designation skipped in a sequence with no omission/repeal marker | **14** | 14 | 0 | 0 |
| `wording` | `punctuation` | Unbalanced parentheses or malformed punctuation/markup | **3,454** | 3,453 | 0 | 1 |
| `wording` | `figureSlip` | Numeral disagreeing with its accompanying words, year, or range | **10** | 0 | 1 | 9 |
| `wording` | `wrongWord` | Misspelled or corrupted statutory word or title | **2** | 0 | 0 | 2 |
| `logic` | `circular` | Direct or mutual circular definition without external grounding | **88** | 0 | 0 | 88 |
| `logic` | `contradiction` | Uncoordinated competing rules or Act-wide non-obstante clauses | **80** | 0 | 0 | 80 |
| `logic` | `conflictingDefinition` | One term given incompatible exhaustive "means" definitions in overlapping scopes | **13** | 0 | 0 | 13 |
| `logic` | `gap` | Structural coverage gap or unreachable branch | **1** | 0 | 1 | 0 |
| `outdated` | `staleName` | Abolished constitutional/statutory body or colonial authority cited as current | **450** | 1 | 0 | 449 |
| `outdated` | `heldUnconstitutional` | Struck down or read down by the Supreme Court yet still printed unamended | **43** | 0 | 43 | 0 |
| `outdated` | `expired` | Past statutory deadline still worded in live mandatory tense | **1** | 0 | 0 | 1 |
| **All** | | **All verified faults across Indian law** | **21,766** | **19,951** | **1,172** | **643** |

### 4.2 Faults by Corpus and Family

| Family | Constitution | Central Acts | 36 States & UTs | 12 Regulators | 15 Tribunals | Instruments | Total |
|---|---:|---:|---:|---:|---:|---:|---:|
| `reference` | 10 | 1,831 | 10,166 | 3,926 | 2 | 4 | **15,939** |
| `numbering` | 0 | 155 | 1,174 | 354 | 1 | 1 | **1,685** |
| `wording` | 0 | 127 | 1,960 | 1,374 | 1 | 4 | **3,466** |
| `logic` | 0 | 95 | 67 | 19 | 0 | 1 | **182** |
| `outdated` | 11 | 100 | 111 | 261 | 6 | 5 | **494** |
| **Total** | **21** | **2,308** | **13,478** | **5,934** | **10** | **15** | **21,766** |

### 4.3 The Zombie Code Ripple — Top 15 Repealed Statutes Cited as Live Law

| Rank | Repealed Statute / Superseded Regulation | Total Citations | Central | States & UTs | Regulators |
|---:|---|---:|---:|---:|---:|
| 1 | The Indian Penal Code, 45 of 1860 (Rep., Act 45 of 2023) | **5,067** | 485 | 4,073 | 509 |
| 2 | The Companies Act 1956, 1 of 1956, (Rep., Act 18 of 2013) | **1,784** | 293 | 656 | 835 |
| 3 | The Indian Evidence Act, 1872, 1 of 1872 (Rep., Act 47 of 2023) | **782** | 119 | 523 | 140 |
| 4 | The Land Acquisition Act, 1894 | **694** | 43 | 635 | 16 |
| 5 | The Factories Act, 1948, 63 of 1948 (Rep., Act 37 of 2020) | **340** | 24 | 306 | 10 |
| 6 | The Motor Vehicles Act, 1939, 4 of 1939 (Rep., Act 59 of 1988) | **266** | 13 | 241 | 12 |
| 7 | The Payment of Wages Act, 1936, 4 of 1936 (Rep., Act 29 of 2019) | **232** | 5 | 227 | 0 |
| 8 | The Indian Limitation Act 1908, 9 of 1908 (Rep., Act 36 of 1963) | **138** | 12 | 117 | 9 |
| 9 | The Indian Electricity Act, 1910, 9 of 1910 (Rep., Act 36 of 2003) | **127** | 4 | 120 | 3 |
| 10 | The Mines Act, 1952, 35 of 1952 (Rep., Act 37 of 2020) | **122** | 11 | 105 | 6 |
| 11 | The Indian Telegraph Act, 1885, 13 of 1885, (Rep., Act 44 of 2023) | **117** | 15 | 43 | 59 |
| 12 | The Arbitration Act 1940, 10 of 1940, (Rep., Act 26 of 1996) | **114** | 27 | 67 | 20 |
| 13 | The Minimum Wages Act, 1948, 11 of 1948 (Rep., Act 29 of 2019) | **108** | 7 | 97 | 4 |
| 14 | The Indian Companies Act 1913, 7 of 1913, (Rep., Act 1 of 1956) | **99** | 15 | 29 | 55 |
| 15 | The Electricity (Supply) Act, 1948 | **93** | 13 | 65 | 15 |

## 5. Selected Verified Discoveries by Family

### 5.1 Reference

- **Digital Personal Data Protection Act, 2023 s. 25 → repealed IPC s. 21** (`e6df41cc77d2`, `proved`, `Evidence.repealedActRef` · `IndianLaw.Faults.Central.RefToInactive.F4.f_e6df41cc77d2`)
  - *Citation*: The Digital Personal Data Protection Act, 2023, s. 25
  - *Quote*: `"section 21 of the Indian Penal Code (45 of 1860)"`
  - *Finding*: Live in-force provision cites repealed instrument "The Indian Penal Code, 45 of 1860 (Rep., Act 45 of 2023)".
- **Copyright Act, 1957 s. 10 → omitted Trade Marks Act, 1999 s. 83 (IPAB abolished 2021)** (`eb9dfa9421b5`, `proved`, `Evidence.notAmong` · `IndianLaw.Faults.Central.DanglingRef.F28.f_eb9dfa9421b5`)
  - *Citation*: The Copyright Act, 1957, s. 10
  - *Quote*: `"section 83 of the Trade Marks Act, 1999 (47 of 1999)"`
  - *Finding*: Cites non-existent section 83 of The Trade Marks Act, 1999 (complete Act with 161 sections, max 159).
- **Constitution Art. 323B(2)(f) → omitted Art. 329A (44th Amendment, 1978)** (`73743af3fa6b`, `proved`, `Evidence.inactive` · `IndianLaw.Const.Faults.f_73743af3fa6b`)
  - *Citation*: Const. of India, art. 323B(2)(f)
  - *Quote*: `"a State, but excluding the matters referred to in article 329 and article 329A;"`
  - *Finding*: /in/const/art323B/2/f cites /in/const/art329A, which is omitted.
- **Customs Act, 1962 (`IND_central_2475`) missing CESTAT enabling s. 129 (`Index.lacks_sound`)** (`TRIB-FAULT-08-CUSTOMS1962-S129-CORPUS-TRUNCATION`, `proved`, `Evidence.notAmong` · `IndianLaw.Tribunals.tribunalFaults[TRIB-FAULT-08-CUSTOMS1962-S129-CORPUS-TRUNCATION]`)
  - *Citation*: Tribunal 06 s. 129
  - *Quote*: `"Customs Act, 1962 s. 129 establishing CESTAT is absent from the parsed IND_central_2475 India Code record (which retains only ss. 1, 2, 5)."`
  - *Finding*: Machine-checked via Index.lacks_sound over customsCorpusIndex.

### 5.2 Numbering

- **Tribunals Reforms Act, 2021: duplicate Section 3 from SOR paragraph ingestion** (`TRIB-FAULT-06-TRA2021-S3-DUPLICATE-SOR`, `proved`, `Evidence.duplicate` · `IndianLaw.Tribunals.tribunalFaults[TRIB-FAULT-06-TRA2021-S3-DUPLICATE-SOR]`)
  - *Citation*: The Tribunals Reforms Act, 2021 (IND_central_16901/3)(3)
  - *Quote*: `"Chapter XXVI Section 3: Accordingly, the Tribunals Reforms (Rationalisation and Conditions of Service) Bill, 2021 was introduced in Lok Sabha..."`
  - *Finding*: Real India Code ingestion fault in IND_central_16901: Statement of Objects and Reasons para 3 ingested as duplicate Section 3 alongside Chapter II Section 3.
- **Goa Money Lenders Act, 2013 s. 2: sequence skips directly from `(b)` to `(d)` (`gapWords`)** (`21ed56326d2b`, `proved`, `Evidence.gapWords` · `States.Faults.DesignationGap.F0.f_21ed56326d2b`)
  - *Citation*: The Goa Money Lenders and Accredited Loan Providers Act, 2013, s. 2(b)
  - *Quote*: `"(b) notified in this behalf by the Government, in consultation with the Reserve Bank of India. [...] (d) "borrower" means a person to whom a loan is advanced and includes a successor-ininterest or sur"`
  - *Finding*: Designation gap: sequence jumps from (b) directly to (d), skipping (c) with no omission/repeal marker.
- **Code of Civil Procedure, 1908 Order VII Rule 10 corrupted into `310`** (`SPEC-FAULT-02-CPC-ORDER-VII-RULE-10-OCR-310`, `proved`, `Evidence.gap` · `IndianLaw.Instruments.SpecialRegimes.specialRegimeFaults[SPEC-FAULT-02-CPC-ORDER-VII-RULE-10-OCR-310]`)
  - *Citation*: The Code of Civil Procedure, 1908 (IND_central_2191/OrderVII)(310)
  - *Quote*: `"310. Return of plaint.—(1) Subject to the provisions of rule 10A, the plaint shall at any stage of the suit be returned..."`
  - *Finding*: Footnote marker 3 fused with Order VII Rule 10 into section_number 310 in IND_central_2191_s310.

### 5.3 Wording

- **Pharmacy Act, 1948 s. 32C (2023 Amendment): kernel-proved unclosed parenthesis (`Evidence.parens`)** (`521c179a13c6`, `proved`, `Evidence.parens` · `IndianLaw.Faults.Central.Punctuation.F4.f_521c179a13c6`)
  - *Citation*: The Pharmacy Act, 1948, s. 32C
  - *Quote*: `"1[ 32C. Special provision relating to persons registered or qualified under Jammu and Kashmir Pharmacy Act, 2011 .—Notwithstanding anything contained in section 32, any person whose name has been ente"`
  - *Finding*: Unbalanced parentheses in official statutory text (final balance=1, min depth=0).
- **TRAI Direction to Tata Sky (2020): `"one (21) days"` (1 vs 21 days)** (`96654cd7fcc1`, `reading`, `Evidence.reading` · `IndianLaw.Faults.Regulators.FigureSlip.F0.f_96654cd7fcc1`)
  - *Citation*: Direction to M/s Tata Sky Limited to ensure compliance to Direct to Home Broadcasting Servic..., cl./reg. 6
  - *Quote*: `"one (21) days"`
  - *Finding*: Words-vs-numerals mismatch: words "one" (1) disagree with numeral "21" (21).
- **Law Commission of India: `"Rs.50,0001 (Rupees Fifty Thousand only)"` (10× typo)** (`b88c384d41dc`, `reading`, `Evidence.reading` · `IndianLaw.Faults.Regulators.FigureSlip.F0.f_b88c384d41dc`)
  - *Citation*: Dissent Note, cl./reg. 3
  - *Quote*: `"Rs.50,0001 (Rupees Fifty Thousand only)"`
  - *Finding*: Words-vs-numerals mismatch: words "Fifty Thousand" (50,000) disagree with numeral "50,0001" (500,001).
- **CPC Order XXIII footnote: `"Limitation Act, 1973 (36 of 1963)"`** (`SPEC-FAULT-01-CPC-LIMITATION-1973-SLIP`, `reading`, `Evidence.reading` · `IndianLaw.Instruments.SpecialRegimes.specialRegimeFaults[SPEC-FAULT-01-CPC-LIMITATION-1973-SLIP]`)
  - *Citation*: The Code of Civil Procedure, 1908 (IND_central_2191/OrderXXIII/1A)(fn1)
  - *Quote*: `"_See_ now the Limitation Act, 1973 (36 of 1963), ss. 4 and 5."`
  - *Finding*: Act 36 of 1963 is the Limitation Act, 1963 — year 1973 is a figure slip in India Code IND_central_2191_s001_p0_d12. (Verified verbatim in in_central_legislation.parquet for CPC 1908.)

### 5.4 Logic

- **Bonded Labour System (Abolition) Act, 1976 s. 2: mutual circular definition `"bonded debt"` ↔ `"bonded labourer"`** (`96024f0d2885`, `reading`, `Evidence.reading` · `IndianLaw.Faults.Central.Circular.F0.f_96024f0d2885`)
  - *Citation*: The Bonded Labour System (Abolition) Act, 1976, s. 2(d)
  - *Quote*: `""bonded debt" means an advance obtained, or presumed to have been obtained, by a bonded labourer under, or in pursuance of, the bonded labour system; (e"`
  - *Finding*: Mutual 2-step circular definition: "bonded debt" and "bonded labourer" each define the other without external statutory grounding.
- **Surrogacy (Regulation) Act, 2021 s. 2: mutual circular definition `"intending couple"` ↔ `"surrogacy"`** (`8849d8a2668a`, `reading`, `Evidence.reading` · `IndianLaw.Faults.Central.Circular.F0.f_8849d8a2668a`)
  - *Citation*: The Surrogacy (Regulation) Act, 2021, s. 1(2)(r)
  - *Quote*: `""intending couple" means a couple who have a medical indication necessitating gestational surrogacy and who intend to become parents through surrogacy; (s"`
  - *Finding*: Mutual 2-step circular definition: "intending couple" and "surrogacy" each define the other without external statutory grounding.
- **Patents Act, 1970 ss. 100, 124B, 157A, 33: uncoordinated competing Act-wide non-obstante clauses** (`0b7696bd88b6`, `reading`, `Evidence.reading` · `IndianLaw.Faults.Central.Contradiction.F0.f_0b7696bd88b6`)
  - *Citation*: The Patents Act, 1970, s. 100
  - *Quote*: `"Government to use inventions for purposes Government.— (1) Notwithstanding anything contained in this Act, at any time after an application for a patent has been filed at the patent office or a patent"`
  - *Finding*: Uncoordinated competing Act-wide non-obstante clauses: both s.100 and s.124B unconditionally override "anything contained in this Act" with no statutory priority rule between them.
- **Manipur Land Revenue & Land Reforms Act, 1960: conflicting exhaustive definitions of `"holding"` (s. 2 vs s. 151)** (`a994c352f3c3`, `reading`, `Evidence.overlap` · `IndianLaw.Faults.Central.ConflictingDefinition.F0.f_a994c352f3c3`)
  - *Citation*: The Manipur Land Revenue and Land Reforms Act, 1960, s. 151(a)
  - *Quote*: `""holding" means the aggregate area of land held by a person as a landowner; -"`
  - *Finding*: Term "holding" given incompatible exhaustive "means" definitions in overlapping scopes: s.151 (chapter) vs s.2 (act) (token overlap 0.10).

### 5.5 Outdated

- **Electoral Bonds (*ADR v. UOI*, 2024): all 4 struck-down provisions (Companies Act s. 182, RBI Act s. 31(3), RPA 1951 s. 29C, Income-tax Act s. 13A) still printed unamended** (`83832bae1d32`, `mechanical`, `Evidence.held` · `IndianLaw.Faults.Central.HeldUnconstitutional.F0.f_83832bae1d32`)
  - *Citation*: The Companies Act, 2013, s. 182(1)
  - *Quote*: `"182. Prohibitions and restrictions regarding political contributions. —(1) Notwithstanding anything contained in any other provision of this Act, a company, other than a Government company and a compa"`
  - *Finding*: Struck down / read down in Association for Democratic Reforms v. Union of India ((2024) 5 SCC 1): Struck down Section 154 of the Finance Act, 2017 amending Section 182(1) and (3) of the Companies Act, 2013 allowing unlimited anonymous corporate political funding as manifestly arbitrary under Article 14.
- **Constitution Art. 368(4)–(5) (*Minerva Mills*, 1980): struck down 46 years ago, still printed verbatim** (`0336a3ff9c4b`, `mechanical`, `Evidence.held` · `IndianLaw.Const.Faults.f_0336a3ff9c4b`)
  - *Citation*: Const. of India, art. 368(4)
  - *Quote*: `"(4) No amendment of this Constitution (including the provisions of Part III) made or purporting to have been made under this article whether before or after the commencement of section 55 of the Const"`
  - *Finding*: Minerva Mills Ltd. v. Union of India, (1980) 3 SCC 625: Clause (4) of Article 368 (inserted by the 42nd Amendment Act, 1976, s. 55) barring judicial review of constitutional amendments was struck down as violating the Basic Structure of the Constitution, yet remains printed in official Ministry of Law and Justice bare editions.
- **West Bengal Special Courts Act, 1950 s. 5(1) (*Anwar Ali Sarkar*, 1952): 74-year zombie statute** (`c0459a25bc70`, `mechanical`, `Evidence.held` · `States.Faults.HeldUnconstitutional.F0.f_c0459a25bc70`)
  - *Citation*: The West Bengal Special Courts Act, 1950, s. 5
  - *Quote*: `"5. (1) A Special Court shall try such offences or classes _of offences or cases or classes of cases, as the State Government may, by general or special order in writing, direct. (2)[No direction shall"`
  - *Finding*: Struck down / read down in State of West Bengal v. Anwar Ali Sarkar (AIR 1952 SC 75): Foundational 7-judge Art. 14 precedent striking down Section 5(1) of the West Bengal Special Courts Act, 1950 conferring unguided executive discretion to refer any case to a Special Court with curtailed procedural rights.
- **Parliament (Prevention of Disqualification) Act, 1959 s. 3: cites dissolved Planning Commission (abolished 2015)** (`f4526895d64e`, `reading`, `Evidence.reading` · `IndianLaw.Faults.Central.StaleName.F0.f_f4526895d64e`)
  - *Citation*: The Parliament (Prevention of Disqualification) Act, 1959, s. 3
  - *Quote*: `"name; 2 [(aa) the office of a Leader of the Opposition in Parliament;] 3[(ab) the office of Deputy Chairman, Planning Commission;] 4 5 [(ac) the office of [each leader and each deputy leader] of a rec"`
  - *Finding*: Live statute cites abolished/obsolete body "Planning Commission": Planning Commission was dissolved on 1 January 2015 and replaced by NITI Aayog.
- **Assam Agricultural Income Tax Act, 1939 s. 29: live statutory appeal to *His Majesty in Council*** (`23204b2d8fe7`, `reading`, `Evidence.reading` · `States.Faults.StaleName.F0.f_23204b2d8fe7`)
  - *Citation*: The Assam Agricultural Income Tax Act, 1939, s. 29
  - *Quote*: `"29. (i) An appeal shall lie to His Majesty in Council from any judgment of the High Court delivered in a reference made under the foregoing section in a"`
  - *Finding*: Live statute cites abolished/obsolete body "His Majesty": British Crown sovereign reference obsolete since India became a Sovereign Republic on 26 January 1950.
- **Karnataka Land Reforms Act, 1961 s. 66: mandatory filing deadline `"31st day of December 1974"`** (`d5da11111e1f`, `reading`, `Evidence.reading` · `States.Faults.Expired.F0.f_d5da11111e1f`)
  - *Citation*: The KARNATAKA LAND REFORMS ACT, 1961, s. 66
  - *Quote*: `"but not having any irrigation facilities from a source of water belonging to the State Government, shall on or before the 31st day of December 1974][2] ; - (b) every person who acquires land in excess"`
  - *Finding*: Live mandatory statutory deadline "31st day of December 1974" has long expired (year 1974).

## 6. Supreme Court of India Constitutional Holdings Registry

`data/sc_holdings.jsonl` and `IndianLaw/ScHoldings/Cases.lean` track **57** landmark Supreme Court constitutional holdings cross-verified verbatim against the official Constitution and India Code Parquet files. **34** struck-down provisions remain printed verbatim as `in_force` in official bare texts — including **11** Constitutional clauses, **17** Central statutory provisions (all 4 Electoral Bonds provisions and 3 entire invalidated Central Acts: NJAC Act 2014, National Tax Tribunal Act 2005, IMDT Act 1983), and **6** State provisions (including the West Bengal Special Courts Act 1950 struck down in *Anwar Ali Sarkar*, AIR 1952 SC 75 — 74 years ago, and the entire Tamil Nadu Vanniyar Reservation Act 2021).

## 7. India's Gödel's Loophole & the Basic Structure Doctrine (`BasicStructure/`)

While Kurt Gödel's 1947 constitutional loophole remained theoretical in the United States, India lived through the exact constitutional crisis between 1950 and 1980. `BasicStructure/` formalizes all five amendment regimes (`.literal1950`, `.selfProtecting`, `.golaknath1967`, `.basicStructure1973`, `.amendment42nd1976`), the 1975–77 Emergency vs 44th Amendment, Article 368(2) double-quorum arithmetic, and Tenth Schedule anti-defection whip mechanics across **84 public Lean 4 theorems** (see [`BasicStructure/README.md`](BasicStructure/README.md)):
- `pre_kesavananda_loophole`: Under `Const1950` and `Const1971`, both `.literal1950` and `.selfProtecting` admit a lawful 2-step dictatorship.
- `golaknath_locks_part_iii_but_leaves_art368_open`: *Golaknath* (1967) protects Part III rights from direct abridgement yet leaves Article 368 (Part XX) exposed.
- `kesavananda_closes_loophole`: Under `.basicStructure1973`, all 8 Basic Structure pillars are inductively invariant across every finite amendment chain.
- `minerva_mills_42nd_unlawful` vs `forty_second_without_basic_structure_enables_total_capture`: Art. 368(4)–(5) fail `.basicStructure1973` even with State ratification, whereas unchecked they enable 1-step total capture by Parliament alone.
- `emergency_1975_suspends_art21` vs `post_44th_protects_art20_art21`: The 44th Amendment (1978) permanently bars `internalDisturbance`, mandates written Cabinet advice (Art. 352(3)), and renders Arts. 20 & 21 non-suspendable.
- `fewest_votes_art368_2026` & `double_threshold_strictly_beats_quorum_trick`: India's Art. 368(2) double-quorum requires **`[272 LS, 123 RS, 14 States, 1 President]`**, mathematically defeating US-style present-only quorum shrinking (`[37, 17, 14, 1]`).
- `no_coalition_defeats_basic_structure`: Not even a unanimous `543/543 LS + 245/245 RS + 28/28 States + President + Tenth Schedule whip` coalition can lawfully establish dictatorship post-1973.

## 8. Indian Parliamentary Bill Linter (`BillLint/`)

`tools/lint_bill.py` checks draft Parliamentary Bills (structured JSON or plain Bare-Act text) against all **1,568 Central Acts**, **506 Constitutional Articles**, and the **Supreme Court Holdings Registry**, emitting self-contained Lean 4 proof modules:
1. **Draft Bill (`BillLint/DraftBill2026.lean`)**: *The Digital Evidence and Cyber Adjudication (Amendment) Bill, 2026* — catches all **9** real-world Indian drafting faults across all 5 families (repealed IEA 1872 s. 65B → BSA 2023 s. 63, struck-down IT Act s. 66A, dangling `sub-section (9)`, level slip `"clause (2)"`, duplicate `(b)`, skipped `(c)`, unbalanced parenthesis, Rs. 10,00,000 boundary contradiction, and Art. 226 writ ouster violating *L. Chandra Kumar*).
2. **Revised Bill (`BillLint/RevisedBill2026.lean`)**: All 9 defects remediated; kernel-proved **0 faults** (`bill_no_faults : faults = [] := rfl`) and **26 verified live cross-references** (`bill_sound`, `bill_parens_balanced`).
3. **Live Central Act Audit (`BillLint/DpdpAct2023.lean`, [`examples/bills/dpdp_2023_lint_report.md`](examples/bills/dpdp_2023_lint_report.md))**: Auditing Parliament's enacted *Digital Personal Data Protection Act, 2023* (`IND_central_22037`, 44 sections, 292 subdivisions) verifies **80 live cross-references** (`valid_refs_sound`) and flags **1 genuine kernel-proved defect**: Section 25 still cites **repealed Section 21 of the Indian Penal Code, 1860** instead of **Section 2(28) of the Bharatiya Nyaya Sanhita, 2023**.

## 9. Lean 4 Build Architecture, Audit & Methodological Limits

| Layer | `.lean` Files | Explicit `theorem`s | `IndexPart` Proofs |
|---|---:|---:|---:|
| Kernel (`IndianLaw.Kernel`) | 5 | 59 | 7 |
| Constitution of India (`IndianLaw.Const`) | 9 | 53 | 5 |
| Supreme Court Holdings (`IndianLaw.ScHoldings`) | 2 | 46 | 0 |
| Central Acts & Refs (`IndianLaw.Central`) | 441 | 231 | 164 |
| States & Union Territories (36 jurisdictions) | 752 | 1,290 | 638 |
| Central Regulators (`IndianLaw.Regulators`) | 318 | 227 | 448 |
| National Tribunals (`IndianLaw.Tribunals`) | 2 | 16 | 2 |
| Constitutional Orders & Territorial Coverage (`IndianLaw.Instruments`) | 6 | 59 | 5 |
| Hohfeldian Central Rules (`IndianLaw.Rules`) | 93 | 1,902 | 0 |
| Fault Proofs (`IndianLaw.Faults` & `States.Faults`) | 497 | 4,425 | 0 |
| BasicStructure (India's Gödel's Loophole) | 11 | 89 | 0 |
| BillLint (Parliamentary Bill Linter) | 4 | 30 | 3 |
| IndianLaw (Root) | 1 | 0 | 0 |
| **Total** | **2,141** | **8,427** | **1,272** |

### Audit Guarantees

`./tools/audit.sh` verifies two strict invariants across the entire repository:
1. **Zero forbidden constructs**: No `sorry`, `native_decide`, custom `axiom`, `implemented_by`, or `@[extern]` anywhere in `IndianLaw`, `States`, `BasicStructure`, or `BillLint`.
2. **Clean axiom footprint**: `#print axioms` confirms every checked theorem relies exclusively on Lean 4's standard core axioms (`propext`, `Classical.choice`, `Quot.sound`) — never `sorryAx`, `Lean.ofReduceBool`, or `Lean.trustCompiler`.

### Methodological Limits & Honest Caveats

- **Upstream PDF/OCR ingestion artifacts**: Where India Code or State portals publish scanned PDFs, source-level OCR issues (e.g., footnote digits fused into section numbers like CPC Order VII Rule `310`, or truncated Act records like `IND_central_2475` Customs Act) are surfaced honestly and distinguished from substantive statutory drafting faults; automated filters aggressively reject noisy PDF artefacts prior to fault emission.
- **Saving clauses & repealed code citations**: While `parse_corpus.py` and `check_indian_law.py` exclude explicit repeal, saving, and transitional clauses (*"repealed by"*, *"as it stood before"*, *"corresponding section of"*), some statutory references to repealed codes (e.g., IPC 1860, Companies Act 1956) continue to operate legally via Section 8 of the General Clauses Act, 1897 (construction of references to repealed enactments). Flagging them highlights concrete statutory text requiring consequential legislative updating.
- **Non-proved faults**: Faults with `basis = mechanical` or `basis = reading` (such as competing non-obstante clauses, circular definitions, and judicial holdings) carry kernel-checked location/validity certificates (`Fault.ok = true`) where applicable, while keeping `Evidence.proves = false` so they are never conflated with purely structural kernel proofs.
- **Snapshot currency**: Statutory status reflects Vaquill Open India Law `v2026.08.1` and Constitution text through the 106th Amendment Act, 2023; official India Code, eGazette, and Supreme Court Reports remain the sole legally authoritative texts. This project is a formal verification and research instrument and does not constitute legal advice.

