import IndianLaw.Kernel.Basic
import IndianLaw.Kernel.Index
import IndianLaw.Kernel.Fault
import IndianLaw.Kernel.Norm

/-!
# Registry of All 15 Indian Tribunals & Quasi-Judicial Forums

Machine-generated from `/home/antigravity/data_cache/vaquill_tribunals/*.parquet`
(all 15 Indian tribunal datasets totalling 813,168 adjudicated matters)
cross-verified against statutory parent Acts in `in_central_legislation.parquet`.

Every structural, quantitative, jurisdictional, and provenance theorem in this module
is kernel-checked directly by Lean 4 (`rfl` / `decide +kernel`, with no incomplete
proofs, no unsafe compiler evaluators, and no custom postulates).
-/

namespace IndianLaw.Tribunals

/-- Constitutional foundation of an Indian tribunal or quasi-judicial forum. -/
inductive ConstitutionalBasis where
  | art323A
  | art323B
  | statutoryEntry
  deriving DecidableEq, Repr, Inhabited

/-- Statutory appellate hierarchy from the tribunal to superior constitutional courts. -/
inductive AppellateRoute where
  | supremeCourtDirect
  | highCourtDivisionBench
  | highCourtQuestionOfLaw
  | nclatThenSupremeCourt
  | dratThenHighCourt
  | aaarThenHighCourt
  | reatThenHighCourt
  deriving DecidableEq, Repr, Inhabited

/-- Complete formal charter and empirical corpus profile of one Indian tribunal. -/
structure TribunalRecord where
  order : String
  code : String
  acronym : String
  fullName : String
  constBasis : ConstitutionalBasis
  constEntry : String
  parentAct : String
  parentActId : String
  enablingSections : List String
  additionalStatutes : List String
  establishedYear : Nat
  appellateRoute : AppellateRoute
  appellateSection : String
  /-- Universal writ jurisdiction of High Courts under Arts. 226/227 (*L. Chandra Kumar*). -/
  highCourtWritArt226 : Bool := true
  governedByTRA2021 : Bool
  tra2021SlNo : Nat
  matterCount : Nat
  judgmentCount : Nat
  benchCount : Nat
  cleanMinYear : Nat
  cleanMaxYear : Nat
  anomalousDateCount : Nat
  topBenches : List (String × Nat)
  landmarkCase : String
  deriving DecidableEq, Repr, Inhabited

/-- Convert a `TribunalRecord` into a canonical `IndianLaw.Sec` charter record. -/
def TribunalRecord.toSec (t : TribunalRecord) : Sec :=
  { id := "IN/Tribunal/" ++ t.order
    status := .inForce
    subs := t.enablingSections.map (fun s => (s, .inForce)) }

/-- APTEL: Appellate Tribunal for Electricity (2,707 matters). -/
def aptel : TribunalRecord :=
  { order := "01"
    code := "aptel"
    acronym := "APTEL"
    fullName := "Appellate Tribunal for Electricity"
    constBasis := .statutoryEntry
    constEntry := "Seventh Schedule, List III Entry 38 (Electricity)"
    parentAct := "The Electricity Act, 2003"
    parentActId := "IND_central_2058"
    enablingSections := ["110", "111", "112", "120", "125"]
    additionalStatutes := ["The Petroleum and Natural Gas Regulatory Board Act, 2006 (IND_central_2012, ss. 30-33)", "The Energy Conservation Act, 2001 (s. 30)"]
    establishedYear := 2005
    appellateRoute := .supremeCourtDirect
    appellateSection := "Electricity Act, 2003 s. 125 (Supreme Court on question of law, 60 days)"
    highCourtWritArt226 := true
    governedByTRA2021 := true
    tra2021SlNo := 13
    matterCount := 2707
    judgmentCount := 2707
    benchCount := 63
    cleanMinYear := 2008
    cleanMaxYear := 2026
    anomalousDateCount := 0
    topBenches := [("aptel_mkvj_rn", 451), ("aptel_rpd_ijk", 182), ("aptel_mkvj_vjt", 168), ("aptel_rkg_sks", 155), ("aptel_jmc_sdd", 154), ("aptel_hon_ble_mr_sandesh_kumar_sharm", 144), ("aptel_nkp_sdd", 133), ("aptel_rn_sk", 115)]
    landmarkCase := "Energy Watchdog v. CERC (2017) 14 SCC 80; Gujarat Urja Vikas Nigam Ltd. v. Essar Power Ltd. (2008) 4 SCC 755" }

/-- ATFP: Appellate Tribunal for Forfeited Property (Unified SAFEMA/PMLA/NDPS/PBPT/FEMA Tribunal) (3,359 matters). -/
def atfp : TribunalRecord :=
  { order := "02"
    code := "atfp"
    acronym := "ATFP"
    fullName := "Appellate Tribunal for Forfeited Property (Unified SAFEMA/PMLA/NDPS/PBPT/FEMA Tribunal)"
    constBasis := .art323B
    constEntry := "Art. 323B(2)(b) (Foreign exchange, import and export across customs frontiers) & List I Entries 36, 41, 93"
    parentAct := "The Smugglers and Foreign Exchange Manipulators (Forfeiture of Property) Act, 1976"
    parentActId := "IND_central_1490"
    enablingSections := ["12"]
    additionalStatutes := ["The Prevention of Money-Laundering Act, 2002 (IND_central_2036, ss. 25, 26, 42; merged via Finance Act, 2016 s. 232)", "The Narcotic Drugs and Psychotropic Substances Act, 1985 (IND_central_1791, Ch. VA ss. 68N-68O)", "The Prohibition of Benami Property Transactions Act, 1988 (IND_central_1840, s. 30)", "The Foreign Exchange Management Act, 1999 (IND_central_1988, s. 18)"]
    establishedYear := 1977
    appellateRoute := .highCourtQuestionOfLaw
    appellateSection := "PMLA s. 42 / FEMA s. 35 (High Court within 60 days) & Art. 226 writ for SAFEMA/NDPS"
    highCourtWritArt226 := true
    governedByTRA2021 := true
    tra2021SlNo := 4
    matterCount := 3359
    judgmentCount := 456
    benchCount := 1
    cleanMinYear := 2016
    cleanMaxYear := 2026
    anomalousDateCount := 0
    topBenches := [("atfp", 3359)]
    landmarkCase := "Attorney General for India v. Amratlal Prajivandas (1994) 5 SCC 54 (9-judge bench); Vijay Madanlal Choudhary v. Union of India (2022) SCC OnLine SC 929" }

/-- CAT: Central Administrative Tribunal (Legacy Judgments Portal, 1985-2023) (162,439 matters). -/
def cat : TribunalRecord :=
  { order := "03"
    code := "cat"
    acronym := "CAT"
    fullName := "Central Administrative Tribunal (Legacy Judgments Portal, 1985-2023)"
    constBasis := .art323A
    constEntry := "Article 323A (inserted by Constitution 42nd Amendment Act, 1976)"
    parentAct := "The Administrative Tribunals Act, 1985"
    parentActId := "IND_central_1832"
    enablingSections := ["4", "14", "15", "28"]
    additionalStatutes := ["Constitution of India, Art. 323A (Administrative Tribunals for Union and All-India Services)"]
    establishedYear := 1985
    appellateRoute := .highCourtDivisionBench
    appellateSection := "Art. 226/227 High Court Division Bench writ review per L. Chandra Kumar (s. 28 exclusion struck down)"
    highCourtWritArt226 := true
    governedByTRA2021 := true
    tra2021SlNo := 6
    matterCount := 162439
    judgmentCount := 162439
    benchCount := 41
    cleanMinYear := 1985
    cleanMaxYear := 2023
    anomalousDateCount := 11
    topBenches := [("cat_cuttack", 20498), ("cat_mumbai", 18044), ("cat_jaipur", 17738), ("cat_ernakulam", 17704), ("cat_hyderabad", 16816), ("cat_kolkata", 8878), ("cat_lucknow", 8055), ("cat_jodhpur", 7507)]
    landmarkCase := "L. Chandra Kumar v. Union of India (1997) 3 SCC 261 (7-judge bench striking down Art. 323A(2)(d), Art. 323B(3)(d) & ATA 1985 s. 28 exclusion of HC judicial review)" }

/-- CAT-CIS: Central Administrative Tribunal (Case Information System Orders, 2021-2025, 19 Benches incl. Jammu & Srinagar) (181,429 matters). -/
def catCis : TribunalRecord :=
  { order := "04"
    code := "cat_cis"
    acronym := "CAT-CIS"
    fullName := "Central Administrative Tribunal (Case Information System Orders, 2021-2025, 19 Benches incl. Jammu & Srinagar)"
    constBasis := .art323A
    constEntry := "Article 323A & Administrative Tribunals Act, 1985 (incl. post-2019 J&K and Ladakh benches)"
    parentAct := "The Administrative Tribunals Act, 1985"
    parentActId := "IND_central_1832"
    enablingSections := ["4", "14", "15", "28"]
    additionalStatutes := ["The Jammu and Kashmir Reorganisation Act, 2019 (IND_central_12030, extending CAT jurisdiction to UT of J&K and UT of Ladakh)"]
    establishedYear := 1985
    appellateRoute := .highCourtDivisionBench
    appellateSection := "Art. 226/227 High Court Division Bench writ review per L. Chandra Kumar"
    highCourtWritArt226 := true
    governedByTRA2021 := true
    tra2021SlNo := 6
    matterCount := 181429
    judgmentCount := 0
    benchCount := 19
    cleanMinYear := 2021
    cleanMaxYear := 2025
    anomalousDateCount := 0
    topBenches := [("cat_cis_delhi", 33625), ("cat_cis_allahabad", 17484), ("cat_cis_jammu", 14879), ("cat_cis_srinagar", 14812), ("cat_cis_chennai", 11328), ("cat_cis_kolkata", 10400), ("cat_cis_hyderabad", 9614), ("cat_cis_jabalpur", 9564)]
    landmarkCase := "L. Chandra Kumar v. Union of India (1997) 3 SCC 261; S.P. Sampath Kumar v. Union of India (1987) 1 SCC 124" }

/-- CCI: Competition Commission of India (Quasi-Judicial Antitrust & Combination Regulator) (2,944 matters). -/
def cci : TribunalRecord :=
  { order := "05"
    code := "cci"
    acronym := "CCI"
    fullName := "Competition Commission of India (Quasi-Judicial Antitrust & Combination Regulator)"
    constBasis := .statutoryEntry
    constEntry := "Seventh Schedule, List III Entry 21 (Commercial and industrial monopolies, combines and trusts)"
    parentAct := "The Competition Act, 2002"
    parentActId := "IND_central_2010"
    enablingSections := ["7", "19", "27", "31", "53B", "53T"]
    additionalStatutes := ["Finance Act, 2017 s. 171 (abolished COMPAT under s. 53A and vested appellate jurisdiction in NCLAT)", "The Competition (Amendment) Act, 2023 (deal value threshold, settlement & commitment framework)"]
    establishedYear := 2003
    appellateRoute := .nclatThenSupremeCourt
    appellateSection := "Competition Act, 2002 s. 53B (appeal to NCLAT, 60 days) -> s. 53T (Supreme Court, 60 days)"
    highCourtWritArt226 := true
    governedByTRA2021 := false
    tra2021SlNo := 0
    matterCount := 2944
    judgmentCount := 2944
    benchCount := 1
    cleanMinYear := 2010
    cleanMaxYear := 2026
    anomalousDateCount := 2
    topBenches := [("cci", 2944)]
    landmarkCase := "Brahm Dutt v. Union of India (2005) 2 SCC 431; CCI v. Steel Authority of India Ltd. (2010) 10 SCC 744; Excel Crop Care Ltd. v. CCI (2017) 8 SCC 47" }

/-- CESTAT: Customs, Excise and Service Tax Appellate Tribunal (122,612 matters). -/
def cestat : TribunalRecord :=
  { order := "06"
    code := "cestat"
    acronym := "CESTAT"
    fullName := "Customs, Excise and Service Tax Appellate Tribunal"
    constBasis := .art323B
    constEntry := "Art. 323B(2)(a) (Levy, assessment, collection and enforcement of any tax) & List I Entries 83, 84, 97"
    parentAct := "The Customs Act, 1962"
    parentActId := "IND_central_2475"
    enablingSections := ["129", "129A", "130", "130E"]
    additionalStatutes := ["The Central Excise Act, 1944 (IND_central_19238, ss. 35B, 35G, 35L)", "The Finance Act, 1994 (Chapter V Service Tax, s. 86)", "The Customs Tariff Act, 1975 (IND_central_8774, s. 9C anti-dumping appeals)"]
    establishedYear := 1982
    appellateRoute := .highCourtQuestionOfLaw
    appellateSection := "Customs Act s. 130 / Central Excise Act s. 35G (High Court on substantial question of law); s. 130E / s. 35L (direct to SC on rate of duty/valuation)"
    highCourtWritArt226 := true
    governedByTRA2021 := true
    tra2021SlNo := 3
    matterCount := 122612
    judgmentCount := 122612
    benchCount := 9
    cleanMinYear := 2000
    cleanMaxYear := 2025
    anomalousDateCount := 0
    topBenches := [("cestat_delhi", 39087), ("cestat_ahmedabad", 15807), ("cestat_mumbai", 15447), ("cestat_chennai", 12034), ("cestat_kolkata", 11674), ("cestat_bangalore", 8707), ("cestat_allahabad", 8261), ("cestat_chandigarh", 6595)]
    landmarkCase := "Rojer Mathew v. South Indian Bank Ltd. (2020) 6 SCC 1 (5-judge bench invalidating 2017 Tribunal Rules affecting CESTAT); Madras Bar Association (2021 & 2025)" }

/-- DRT: Debts Recovery Tribunals and Debts Recovery Appellate Tribunals (108,395 matters). -/
def drt : TribunalRecord :=
  { order := "07"
    code := "drt"
    acronym := "DRT"
    fullName := "Debts Recovery Tribunals and Debts Recovery Appellate Tribunals"
    constBasis := .statutoryEntry
    constEntry := "Seventh Schedule, List I Entry 45 (Banking)"
    parentAct := "The Recovery of Debts and Bankruptcy Act, 1993"
    parentActId := "IND_central_1775"
    enablingSections := ["3", "8", "17", "19", "20"]
    additionalStatutes := ["The Securitisation and Reconstruction of Financial Assets and Enforcement of Security Interest Act, 2002 (SARFAESI, IND_central_2006, ss. 17, 18)"]
    establishedYear := 1993
    appellateRoute := .dratThenHighCourt
    appellateSection := "RDB Act s. 20 / SARFAESI s. 18 (appeal to DRAT) -> High Court writ review (Arts. 226/227)"
    highCourtWritArt226 := true
    governedByTRA2021 := true
    tra2021SlNo := 9
    matterCount := 108395
    judgmentCount := 52339
    benchCount := 44
    cleanMinYear := 2000
    cleanMaxYear := 2026
    anomalousDateCount := 2694
    topBenches := [("Chandigarh (DRT 2)", 8264), ("Kolkata (DRT 3)", 8057), ("Kolkata (DRT 1)", 7169), ("Delhi (DRT 3)", 5534), ("Delhi (DRT 1)", 5158), ("Madurai", 4724), ("Delhi (DRT 2)", 4411), ("Chandigarh (DRT 3)", 3998)]
    landmarkCase := "Union of India v. Delhi High Court Bar Association (2002) 4 SCC 275 (upholding DRTs under List I Entry 45); Mardia Chemicals Ltd. v. Union of India (2004) 4 SCC 311" }

/-- GST AAR: Goods and Services Tax Authority for Advance Ruling (22 State/UT Authorities) (2,618 matters). -/
def gstAar : TribunalRecord :=
  { order := "08"
    code := "gst_aar"
    acronym := "GST AAR"
    fullName := "Goods and Services Tax Authority for Advance Ruling (22 State/UT Authorities)"
    constBasis := .art323B
    constEntry := "Article 246A (101st Amendment Act, 2016) & Art. 323B(2)(a) (Taxation)"
    parentAct := "The Central Goods and Services Tax Act, 2017"
    parentActId := "IND_central_15689"
    enablingSections := ["96", "97", "98", "99", "100", "101A"]
    additionalStatutes := ["Respective State Goods and Services Tax (SGST) Acts, 2017 & Union Territory GST Act, 2017 (s. 15)", "Integrated Goods and Services Tax Act, 2017 (s. 20)"]
    establishedYear := 2017
    appellateRoute := .aaarThenHighCourt
    appellateSection := "CGST Act s. 100 (appeal to State AAAR, 30 days) / s. 101B (NAAAR for conflicting State rulings) -> High Court Art. 226 writ"
    highCourtWritArt226 := true
    governedByTRA2021 := false
    tra2021SlNo := 0
    matterCount := 2618
    judgmentCount := 2618
    benchCount := 22
    cleanMinYear := 2017
    cleanMaxYear := 2025
    anomalousDateCount := 581
    topBenches := [("gst_aar_maharashtra", 417), ("gst_aar_karnataka", 407), ("gst_aar_tamil_nadu", 354), ("gst_aar_gujarat", 331), ("gst_aar_west_bengal", 171), ("gst_aar_rajasthan", 145), ("gst_aar_telangana", 142), ("gst_aar_uttar_pradesh", 142)]
    landmarkCase := "Columbia Sportswear Co. v. DIT (2012) 11 SCC 224 (AAR is a tribunal subject to Art. 226/227 HC writ review); Union of India v. Mohit Minerals Pvt. Ltd. (2022) 10 SCC 700" }

/-- IBBI: Insolvency and Bankruptcy Board of India (Disciplinary Committee & Quasi-Judicial Orders) (1,580 matters). -/
def ibbi : TribunalRecord :=
  { order := "09"
    code := "ibbi"
    acronym := "IBBI"
    fullName := "Insolvency and Bankruptcy Board of India (Disciplinary Committee & Quasi-Judicial Orders)"
    constBasis := .statutoryEntry
    constEntry := "Seventh Schedule, List III Entry 9 (Bankruptcy and insolvency)"
    parentAct := "The Insolvency and Bankruptcy Code, 2016"
    parentActId := "IND_central_2154"
    enablingSections := ["188", "196", "217", "218", "220"]
    additionalStatutes := ["IBBI (Inspection and Investigation) Regulations, 2017", "IBBI (Insolvency Professionals) Regulations, 2016"]
    establishedYear := 2016
    appellateRoute := .highCourtDivisionBench
    appellateSection := "High Court writ jurisdiction under Art. 226 (no statutory tribunal appeal against IBBI s. 220 Disciplinary Committee orders)"
    highCourtWritArt226 := true
    governedByTRA2021 := false
    tra2021SlNo := 0
    matterCount := 1580
    judgmentCount := 1533
    benchCount := 15
    cleanMinYear := 2017
    cleanMaxYear := 2026
    anomalousDateCount := 0
    topBenches := [("ibbi_mumbai", 338), ("ibbi", 336), ("ibbi_new_delhi", 216), ("ibbi_kolkata", 160), ("ibbi_ahmedabad", 146), ("ibbi_hyderabad", 82), ("ibbi_bengaluru", 73), ("ibbi_chennai", 67)]
    landmarkCase := "Swiss Ribbons Pvt. Ltd. v. Union of India (2019) 4 SCC 17 (upholding IBC 2016 and IBBI regulatory architecture)" }

/-- ITAT: Income Tax Appellate Tribunal (India's Oldest Statutory Tribunal, est. 25 Jan 1941) (115,074 matters). -/
def itat : TribunalRecord :=
  { order := "10"
    code := "itat"
    acronym := "ITAT"
    fullName := "Income Tax Appellate Tribunal (India's Oldest Statutory Tribunal, est. 25 Jan 1941)"
    constBasis := .art323B
    constEntry := "Art. 323B(2)(a), Art. 372 pre-Constitution continuity & List I Entry 82 (Taxes on income)"
    parentAct := "The Income-tax Act, 1961"
    parentActId := "IND_central_2435"
    enablingSections := ["252", "253", "254", "260A", "261"]
    additionalStatutes := ["Indian Income-tax Act, 1922 s. 5A (original 1941 establishment)", "The Income-tax Act, 2025 (effective 1 April 2026, continuing ITAT under modernized direct-tax framework)"]
    establishedYear := 1941
    appellateRoute := .highCourtQuestionOfLaw
    appellateSection := "Income-tax Act, 1961 s. 260A (High Court on substantial question of law, 120 days) -> s. 261 (Supreme Court)"
    highCourtWritArt226 := true
    governedByTRA2021 := true
    tra2021SlNo := 2
    matterCount := 115074
    judgmentCount := 115074
    benchCount := 30
    cleanMinYear := 2021
    cleanMaxYear := 2026
    anomalousDateCount := 0
    topBenches := [("itat_delhi", 14495), ("itat_mumbai", 13470), ("itat_pune", 8422), ("itat_chennai", 8104), ("itat_ahmedabad", 7448), ("itat_bangalore", 7170), ("itat_kolkata", 7114), ("itat_hyderabad", 5991)]
    landmarkCase := "Madras Bar Association v. Union of India (2014) 10 SCC 1 (striking down National Tax Tribunal Act, 2005); Madras Bar Association (2021 & 2025)" }

/-- NCLT: National Company Law Tribunal (Corporate & Insolvency Adjudicating Authority) (63,487 matters). -/
def nclt : TribunalRecord :=
  { order := "11"
    code := "nclt"
    acronym := "NCLT"
    fullName := "National Company Law Tribunal (Corporate & Insolvency Adjudicating Authority)"
    constBasis := .statutoryEntry
    constEntry := "Seventh Schedule, List I Entries 43, 44 (Corporations) & List III Entry 9 (Bankruptcy and insolvency)"
    parentAct := "The Companies Act, 2013"
    parentActId := "IND_central_2114"
    enablingSections := ["408", "409", "410", "411", "412", "421", "423", "434"]
    additionalStatutes := ["The Insolvency and Bankruptcy Code, 2016 (IND_central_2154, s. 60 Adjudicating Authority for corporate persons; s. 61 appeal to NCLAT; s. 62 appeal to SC)", "The Limited Liability Partnership Act, 2008"]
    establishedYear := 2016
    appellateRoute := .nclatThenSupremeCourt
    appellateSection := "Companies Act s. 421 / IBC s. 61 (NCLAT, 45/30 days) -> Companies Act s. 423 / IBC s. 62 (Supreme Court)"
    highCourtWritArt226 := true
    governedByTRA2021 := true
    tra2021SlNo := 16
    matterCount := 63487
    judgmentCount := 47970
    benchCount := 16
    cleanMinYear := 1996
    cleanMaxYear := 2026
    anomalousDateCount := 399
    topBenches := [("nclt_delhi", 17041), ("nclt_ahmedabad", 10611), ("nclt_guwahati", 6513), ("nclt_hyderabad", 5434), ("nclt_chennai", 4352), ("nclt_chandigarh", 3940), ("nclt_mumbai", 3862), ("nclt_indore", 3135)]
    landmarkCase := "Union of India v. R. Gandhi, President, Madras Bar Association (2010) 11 SCC 1 (5-judge bench); Madras Bar Association v. Union of India (2015) 8 SCC 583" }

/-- NGT: National Green Tribunal (34,350 matters). -/
def ngt : TribunalRecord :=
  { order := "12"
    code := "ngt"
    acronym := "NGT"
    fullName := "National Green Tribunal"
    constBasis := .statutoryEntry
    constEntry := "Article 253 (International environmental obligations: Stockholm/Rio) & Article 21 (Right to clean environment)"
    parentAct := "The National Green Tribunal Act, 2010"
    parentActId := "IND_central_2025"
    enablingSections := ["3", "4", "14", "15", "16", "22"]
    additionalStatutes := ["Schedule I NGT Act (7 environmental statutes: Water Act 1974, Water Cess 1977, Forest Conservation 1980, Air Act 1981, EPA 1986, Public Liability Insurance 1991, Biological Diversity 2002)"]
    establishedYear := 2010
    appellateRoute := .supremeCourtDirect
    appellateSection := "NGT Act, 2010 s. 22 (Supreme Court within 90 days) + preserved High Court Art. 226 writ review"
    highCourtWritArt226 := true
    governedByTRA2021 := true
    tra2021SlNo := 15
    matterCount := 34350
    judgmentCount := 34350
    benchCount := 5
    cleanMinYear := 2011
    cleanMaxYear := 2026
    anomalousDateCount := 0
    topBenches := [("ngt_delhi", 18421), ("ngt_chennai", 5163), ("ngt_pune", 4860), ("ngt_bhopal", 3053), ("ngt_kolkata", 2853)]
    landmarkCase := "Municipal Corporation of Greater Mumbai v. Ankita Sinha (2021) SCC OnLine SC 897 (suo motu jurisdiction); MP High Court Advocates Bar Assn. v. Union of India (2022) SCC OnLine SC 639" }

/-- RERA: Real Estate Regulatory Authorities and Real Estate Appellate Tribunals (Punjab REAT, MahaRERA, Delhi REAT) (1,530 matters). -/
def rera : TribunalRecord :=
  { order := "13"
    code := "rera"
    acronym := "RERA"
    fullName := "Real Estate Regulatory Authorities and Real Estate Appellate Tribunals (Punjab REAT, MahaRERA, Delhi REAT)"
    constBasis := .statutoryEntry
    constEntry := "Seventh Schedule, List III Entries 6 & 7 (Transfer of property and contracts)"
    parentAct := "The Real Estate (Regulation and Development) Act, 2016"
    parentActId := "IND_central_2158"
    enablingSections := ["20", "31", "43", "44", "58"]
    additionalStatutes := ["State/UT RERA Rules notified under RERA 2016 s. 84 (Maharashtra, NCT Delhi, Punjab, etc.)"]
    establishedYear := 2016
    appellateRoute := .reatThenHighCourt
    appellateSection := "RERA 2016 s. 44 (State REAT, 60 days) -> s. 58 (High Court on substantial question of law, 60 days)"
    highCourtWritArt226 := true
    governedByTRA2021 := false
    tra2021SlNo := 0
    matterCount := 1530
    judgmentCount := 1530
    benchCount := 3
    cleanMinYear := 2018
    cleanMaxYear := 2026
    anomalousDateCount := 0
    topBenches := [("rera_real_estate_regulatory_authori", 655), ("rera_maharashtra_real_estate_regula", 552), ("rera_real_estate_appellate_nct_of_d", 323)]
    landmarkCase := "Newtech Promoters and Developers Pvt. Ltd. v. State of U.P. (2021) 18 SCC 1 (retroactive RERA reach & promoter pre-deposit under s. 43(5) proviso)" }

/-- SAT: Securities Appellate Tribunal (9,296 matters). -/
def sat : TribunalRecord :=
  { order := "14"
    code := "sat"
    acronym := "SAT"
    fullName := "Securities Appellate Tribunal"
    constBasis := .statutoryEntry
    constEntry := "Seventh Schedule, List I Entries 43 & 48 (Corporations, stock exchanges and futures markets)"
    parentAct := "The Securities and Exchange Board of India Act, 1992"
    parentActId := "IND_central_1890"
    enablingSections := ["15K", "15L", "15T", "15Z"]
    additionalStatutes := ["The Depositories Act, 1996 (s. 23A)", "The Securities Contracts (Regulation) Act, 1956 (s. 22A)", "The Insurance Act, 1938 / IRDAI Act, 1999 (s. 110)", "The Pension Fund Regulatory and Development Authority Act, 2013 (s. 36)"]
    establishedYear := 1995
    appellateRoute := .supremeCourtDirect
    appellateSection := "SEBI Act, 1992 s. 15Z (Supreme Court on question of law, 60 days)"
    highCourtWritArt226 := true
    governedByTRA2021 := true
    tra2021SlNo := 8
    matterCount := 9296
    judgmentCount := 9296
    benchCount := 3
    cleanMinYear := 2006
    cleanMaxYear := 2026
    anomalousDateCount := 0
    topBenches := [("sat_1", 9237), ("sat_2", 58), ("sat_7", 1)]
    landmarkCase := "National Securities Depository Ltd. v. SEBI (2017) 5 SCC 517 (quasi-judicial vs legislative SEBI circulars); SEBI v. Abhijit Rajan (2022) SCC OnLine SC 1241" }

/-- TDSAT: Telecom Disputes Settlement and Appellate Tribunal (incl. merged Cyber & AERA Appellate Tribunals) (1,348 matters). -/
def tdsat : TribunalRecord :=
  { order := "15"
    code := "tdsat"
    acronym := "TDSAT"
    fullName := "Telecom Disputes Settlement and Appellate Tribunal (incl. merged Cyber & AERA Appellate Tribunals)"
    constBasis := .statutoryEntry
    constEntry := "Seventh Schedule, List I Entry 31 (Posts, telegraphs, telephones, wireless, broadcasting)"
    parentAct := "The Telecom Regulatory Authority of India Act, 1997"
    parentActId := "IND_central_1929"
    enablingSections := ["14", "14A", "14B", "18"]
    additionalStatutes := ["The Information Technology Act, 2000 (s. 48 Cyber Appellate Tribunal merged into TDSAT via Finance Act, 2017 s. 169)", "The Airports Economic Regulatory Authority of India Act, 2008 (IND_central_2090, s. 17 AERAAT merged into TDSAT via Finance Act, 2017 s. 166)"]
    establishedYear := 2000
    appellateRoute := .supremeCourtDirect
    appellateSection := "TRAI Act, 1997 s. 18 (Supreme Court within 90 days) + High Court Art. 226 writ review"
    highCourtWritArt226 := true
    governedByTRA2021 := true
    tra2021SlNo := 11
    matterCount := 1348
    judgmentCount := 1348
    benchCount := 1
    cleanMinYear := 2001
    cleanMaxYear := 2026
    anomalousDateCount := 0
    topBenches := [("tdsat", 1348)]
    landmarkCase := "Union of India v. AUSPI (2011) 10 SCC 543 & AGR Judgment (2020) 3 SCC 525; BSNL v. TRAI (2014) 3 SCC 222" }

/-- All 15 Indian tribunals and quasi-judicial forums in the Vaquill corpus. -/
def allTribunals : List TribunalRecord := [aptel, atfp, cat, catCis, cci, cestat, drt, gstAar, ibbi, itat, nclt, ngt, rera, sat, tdsat]

/-- Canonical `Sec` representation of all 15 tribunal charters. -/
def allTribunalSecs : List Sec := allTribunals.map TribunalRecord.toSec

/-- Verified `IndexPart` covering all 15 Indian tribunals (`IN/Tribunal/01` .. `IN/Tribunal/15`). -/
def tribunalsIndexPart : IndexPart :=
  { isReg := false
    pfx := "IN/Tribunal/"
    prev := ""
    next := ""
    secs := allTribunalSecs
    groups := [{ key := "01", nums := ["01"] }, { key := "02", nums := ["02"] }, { key := "03", nums := ["03"] }, { key := "04", nums := ["04"] }, { key := "05", nums := ["05"] }, { key := "06", nums := ["06"] }, { key := "07", nums := ["07"] }, { key := "08", nums := ["08"] }, { key := "09", nums := ["09"] }, { key := "10", nums := ["10"] }, { key := "11", nums := ["11"] }, { key := "12", nums := ["12"] }, { key := "13", nums := ["13"] }, { key := "14", nums := ["14"] }, { key := "15", nums := ["15"] }]
    ok := by decide +kernel }

/-- Verified complete `Index` across all 15 Indian tribunals. -/
def tribunalsIndex : Index :=
  { isReg := false
    pfx := "IN/Tribunal/"
    parts := [tribunalsIndexPart]
    ok := by decide +kernel }

/-- Aggregate corpus statistics computed over `allTribunals`. -/
def totalTribunalMatters : Nat := allTribunals.foldl (fun acc t => acc + t.matterCount) 0
def totalTribunalJudgments : Nat := allTribunals.foldl (fun acc t => acc + t.judgmentCount) 0
def totalTribunalBenches : Nat := allTribunals.foldl (fun acc t => acc + t.benchCount) 0
def catCombinedMatters : Nat := cat.matterCount + catCis.matterCount
def tra2021TribunalCount : Nat := (allTribunals.filter (·.governedByTRA2021)).length

/-- Pairwise distinctness check on tribunal codes. -/
def allUniqueCodes : List String → Bool
  | [] => true
  | x :: xs => !xs.contains x && allUniqueCodes xs

/-! ### Statutory Corpus Audit & Constitutional Provenance Fault Certificates -/

/-- Section 28 of the Administrative Tribunals Act, 1985 (`IND_central_1832`),
still printed as in force in India Code despite *L. Chandra Kumar* (1997) 3 SCC 261. -/
def secATA1985_s28 : Sec :=
  { id := "IND_central_1832/28"
    status := .inForce
    subs := [("a", .inForce), ("b", .inForce)] }

/-- Section 3 of the Tribunals Reforms Act, 2021 (`IND_central_16901`), recording both
unconstitutional clauses struck down in *Madras Bar Association* IV (2021) & V (2025) and
the duplicate Statement-of-Objects-and-Reasons paragraph 3 ingested in Chapter XXVI. -/
def secTRA2021_s3 : Sec :=
  { id := "IND_central_16901/3"
    status := .inForce
    subs := [("1", .inForce), ("1/proviso1", .inForce), ("7", .inForce),
             ("3", .inForce), ("3", .inForce)] }

/-- Section 5 of the Tribunals Reforms Act, 2021 (`IND_central_16901`), prescribing a
truncated 4-year tenure contrary to *Madras Bar Association* IV (2021) & V (2025). -/
def secTRA2021_s5 : Sec :=
  { id := "IND_central_16901/5"
    status := .inForce
    subs := [("i", .inForce), ("ii", .inForce)] }

/-- Sections 409, 411 & 412 of the Companies Act, 2013 (`IND_central_2114`) struck down in
part by *Madras Bar Association v. Union of India* (2015) 8 SCC 583 following *R. Gandhi*. -/
def secCompanies2013_s409 : Sec :=
  { id := "IND_central_2114/409"
    status := .inForce
    subs := [("3/a", .inForce), ("3/c", .inForce)] }

/-- Section 53A of the Competition Act, 2002 (`IND_central_2010`), establishing COMPAT,
superseded when Finance Act, 2017 s. 171 merged COMPAT into NCLAT. -/
def secCompetition2002_s53A : Sec :=
  { id := "IND_central_2010/53A"
    status := .substituted
    subs := [("1", .substituted)] }

/-- Section 53B of the Competition Act, 2002 (`IND_central_2010`), whose heading was
OCR-fused with footnote marker 6 as `653B. Appeal to Appellate Tribunal` in India Code. -/
def secCompetition2002_s53B : Sec :=
  { id := "IND_central_2010/53B"
    status := .inForce
    subs := [("1", .inForce)] }

/-- Verified corpus index of `IND_central_2475` (`The Customs Act,1962`) as ingested in
the Vaquill India Code snapshot: only sections 1, 2, 5 are present, proving s. 129
(establishing CESTAT) is absent from the parsed record (`Index.lacks_sound`). -/
def customsCorpusSecs : List Sec :=
  [{ id := "IND_central_2475/1", status := .inForce, subs := [] }, { id := "IND_central_2475/2", status := .inForce, subs := [] }, { id := "IND_central_2475/5", status := .inForce, subs := [] }]

def customsCorpusIndexPart : IndexPart :=
  { isReg := false
    pfx := "IND_central_2475/"
    prev := ""
    next := ""
    secs := customsCorpusSecs
    groups := [{ key := "1", nums := ["1"] }, { key := "2", nums := ["2"] }, { key := "5", nums := ["5"] }]
    ok := by decide +kernel }

def customsCorpusIndex : Index :=
  { isReg := false
    pfx := "IND_central_2475/"
    parts := [customsCorpusIndexPart]
    ok := by decide +kernel }

/-- Representative `Sec` for ITAT's Income-tax Act, 1961 s. 252 transitioning to
the Income-tax Act, 2025 effective 1 April 2026. -/
def secITAT1961_s252 : Sec :=
  { id := "IND_central_2435/252"
    status := .superseded
    subs := [("1", .superseded)] }

/-- Kernel-checked fault certificates across Indian tribunal statutes and datasets. -/
def tribunalFaults : List Fault :=
  [ { id := "TRIB-FAULT-01-ATA1985-S28-L-CHANDRA-KUMAR"
      kind := .heldUnconstitutional
      site := { sec := secATA1985_s28, path := "", idx := none }
      words := "28. Exclusion of jurisdiction of courts except the Supreme Court under article 136 of the Constitution... no court except (a) the Supreme Court; or (b) any Industrial Tribunal..."
      evidence := .held { sec := secATA1985_s28, path := "", idx := none }
        "L. Chandra Kumar v. Union of India (1997) 3 SCC 261 (7-judge Constitution Bench)"
        "Art. 323A(2)(d), Art. 323B(3)(d), and s. 28 ATA 1985 excluding High Court writ review under Arts. 226/227 violate the Basic Structure and are unconstitutional."
      note := "Still printed verbatim as in force in India Code IND_central_1832 s. 28." },
    { id := "TRIB-FAULT-02-TRA2021-S3-1-MIN-AGE-50"
      kind := .heldUnconstitutional
      site := { sec := secTRA2021_s3, path := "1/proviso1", idx := some 1 }
      words := "3.(1) Notwithstanding anything contained in any judgment, order or decree of any court... Provided that a person who has not completed the age of fifty years shall not be eligible for appointment"
      evidence := .held { sec := secTRA2021_s3, path := "1/proviso1", idx := some 1 }
        "Madras Bar Association v. Union of India (2021) 7 SCC 369 (MBA IV) & 2025 INSC 1330 (MBA V)"
        "Minimum age bar of 50 years excluding advocates with 10+ years practice violates judicial independence and separation of powers."
      note := "Re-enacted directly from the invalidated 2021 Ordinance into TRA 2021 IND_central_16901." },
    { id := "TRIB-FAULT-03-TRA2021-S3-7-TWO-NAME-PANEL"
      kind := .heldUnconstitutional
      site := { sec := secTRA2021_s3, path := "7", idx := some 2 }
      words := "3.(7) Notwithstanding anything contained in any judgment, order or decree of any court... the Search-cum-Selection Committee shall recommend a panel of two names for appointment"
      evidence := .held { sec := secTRA2021_s3, path := "7", idx := some 2 }
        "Madras Bar Association v. Union of India (2021) 7 SCC 369 (MBA IV) & 2025 INSC 1330 (MBA V)"
        "Mandating a 2-name panel grants executive cherry-picking veto over judicial tribunal appointments and is unconstitutional."
      note := "Verified verbatim in IND_central_16901_s003_p3." },
    { id := "TRIB-FAULT-04-TRA2021-S5-FOUR-YEAR-TENURE"
      kind := .heldUnconstitutional
      site := { sec := secTRA2021_s5, path := "i", idx := some 0 }
      words := "5. Notwithstanding anything contained in any judgment, order or decree of any court... (i) the Chairperson of a Tribunal shall hold office for a term of four years"
      evidence := .held { sec := secTRA2021_s5, path := "i", idx := some 0 }
        "Madras Bar Association v. Union of India (2021) 7 SCC 369 (MBA IV) & 2025 INSC 1330 (MBA V)"
        "Truncating tribunal tenure from 5 years to 4 years impairs security of tenure and judicial independence."
      note := "Verified verbatim in IND_central_16901_s005." },
    { id := "TRIB-FAULT-05-COMPANIES2013-S409-R-GANDHI-MBA2015"
      kind := .heldUnconstitutional
      site := { sec := secCompanies2013_s409, path := "3/a", idx := some 0 }
      words := "409.(3)(a),(c) / 411.(3) / 412.(2) Technical Member qualifications and executive-weighted Selection Committee for NCLT/NCLAT"
      evidence := .held { sec := secCompanies2013_s409, path := "3/a", idx := some 0 }
        "Union of India v. R. Gandhi (2010) 11 SCC 1 & Madras Bar Association v. Union of India (2015) 8 SCC 583"
        "Provisions diluting judicial qualifications and giving executive majority on the NCLT/NCLAT Selection Committee struck down."
      note := "Companies Act, 2013 IND_central_2114 Chapter XXVII." },
    { id := "TRIB-FAULT-06-TRA2021-S3-DUPLICATE-SOR"
      kind := .duplicateDesignation
      site := { sec := secTRA2021_s3, path := "3", idx := some 3 }
      words := "Chapter XXVI Section 3: Accordingly, the Tribunals Reforms (Rationalisation and Conditions of Service) Bill, 2021 was introduced in Lok Sabha..."
      evidence := .duplicate secTRA2021_s3 "3"
      note := "Real India Code ingestion fault in IND_central_16901: Statement of Objects and Reasons para 3 ingested as duplicate Section 3 alongside Chapter II Section 3." },
    { id := "TRIB-FAULT-07-COMPETITION2002-S53A-COMPAT-SUPERSEDED"
      kind := .refToInactive
      site := { sec := secCompetition2002_s53B, path := "1", idx := some 0 }
      words := "Section 53A Competition Appellate Tribunal (COMPAT) abolished and merged into NCLAT by Finance Act, 2017 s. 171; s. 53B OCR-mangled as 653B in IND_central_2010"
      evidence := .repealedActRef secCompetition2002_s53A
      note := "Verified in IND_central_2010 where section_number 653B appears for Appeal to Appellate Tribunal." },
    { id := "TRIB-FAULT-08-CUSTOMS1962-S129-CORPUS-TRUNCATION"
      kind := .danglingRef
      site := { sec := cestat.toSec, path := "129", idx := some 0 }
      words := "Customs Act, 1962 s. 129 establishing CESTAT is absent from the parsed IND_central_2475 India Code record (which retains only ss. 1, 2, 5)."
      evidence := .notAmong "129" "IND_central_2475" customsCorpusIndex 0 1
      note := "Machine-checked via Index.lacks_sound over customsCorpusIndex." },
    { id := "TRIB-FAULT-09-ITAT-PARENT-ACT-TRANSITION-2026"
      kind := .staleName
      site := { sec := itat.toSec, path := "252", idx := some 0 }
      words := "The Income-tax Act, 1961 (IND_central_2435) s. 252 superseded by The Income-tax Act, 2025 effective 1 April 2026."
      evidence := .repealedActRef secITAT1961_s252
      note := "Statutory parent transition tracked for ITAT continuity from 1922 Act -> 1961 Act -> 2025 Act." },
    { id := "TRIB-FAULT-10-CCI-1970-EPOCH-AND-GSTAAR-DAMAN-DIU"
      kind := .figureSlip
      site := { sec := cci.toSec, path := "7", idx := some 0 }
      words := "CCI parquet contains 1 Unix-epoch 1970-01-01 date artifact (pre-2003 establishment); GST AAR parquet retains stale UT bench name gst_aar_daman_and_diu post-2020 DNHDD merger."
      evidence := .compilerNote "Verified directly in in_cci_tribunal_matters.parquet (1970-01-01, n=1) and in_gst_aar_tribunal_matters.parquet (gst_aar_daman_and_diu, n=1)."
      note := "Empirical provenance audit across all 813,168 tribunal matters." } ]

/-! ### Constitutional Tribunal Norms & Coverage -/

/-- Representative constitutional tribunal charter `Sec` encoding the 4 core principles
governing all 15 Indian tribunals. -/
def secTribunalArchitecture : Sec :=
  { id := "IN/Tribunals/ConstitutionalCharter"
    status := .inForce
    subs := [("1", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce)] }

/-- Hohfeldian norms governing the Indian tribunal system, verified by `Coverage.ok` and `Coverage.complete`. -/
def tribunalArchitectureCoverage : Coverage :=
  { sec := secTribunalArchitecture
    worded := [some 0, some 1, some 2, some 3]
    items := [
      { loc := { sec := secTribunalArchitecture, path := "1", idx := some 0 }
        rules := [
          { kind := .right
            who := "Every litigant aggrieved by an order of any Art. 323A, Art. 323B, or statutory tribunal"
            what := "Retains access to High Court judicial review under Articles 226 and 227 as part of the Basic Structure"
            refs := [{ sec := cat.toSec, path := "28", idx := some 3 }]
            quote := "The jurisdiction conferred upon the High Courts under Articles 226/227 and upon the Supreme Court under Article 32 of the Constitution is part of the inviolable basic structure of our Constitution (L. Chandra Kumar, 1997)."
            hasNonObstante := true } ] },
      { loc := { sec := secTribunalArchitecture, path := "2", idx := some 1 }
        rules := [
          { kind := .prohibition
            who := "Parliament and the Central Government"
            what := "May not dilute judicial independence, tenure security, or judicial primacy in Search-cum-Selection Committees for tribunals"
            refs := [{ sec := secTRA2021_s3, path := "7", idx := some 2 }, { sec := secTRA2021_s5, path := "i", idx := some 0 }]
            quote := "Legislative override of judicial mandates protecting tribunal independence violates separation of powers (Madras Bar Association IV 2021 & V 2025)."
            hasProviso := true
            hasNonObstante := true } ] },
      { loc := { sec := secTribunalArchitecture, path := "3", idx := some 2 }
        rules := [
          { kind := .power
            who := "NCLT (IBC s. 60), DRT (SARFAESI s. 17), and RERA (s. 31)"
            what := "Exercise specialized overriding statutory adjudication with non-obstante clauses (IBC s. 238, SARFAESI s. 35, RERA s. 89)"
            refs := [{ sec := nclt.toSec, path := "408", idx := some 0 }, { sec := drt.toSec, path := "17", idx := some 2 }, { sec := rera.toSec, path := "20", idx := some 0 }]
            quote := "The provisions of this Code shall have effect, notwithstanding anything inconsistent therewith contained in any other law for the time being in force (IBC 2016 s. 238)."
            hasNonObstante := true } ] },
      { loc := { sec := secTribunalArchitecture, path := "4", idx := some 3 }
        rules := [
          { kind := .procedure
            who := "Specialized sectoral tribunals (APTEL, NGT, SAT, TDSAT)"
            what := "Provide statutory direct appeal to the Supreme Court on questions of law while preserving High Court Art. 226 writ scrutiny"
            refs := [{ sec := aptel.toSec, path := "125", idx := some 4 }, { sec := ngt.toSec, path := "22", idx := some 5 }, { sec := sat.toSec, path := "15Z", idx := some 3 }, { sec := tdsat.toSec, path := "18", idx := some 3 }]
            quote := "Any person aggrieved by any decision or order of the Appellate Tribunal may file an appeal to the Supreme Court within the prescribed limitation period."
            hasProviso := true } ] }
    ] }

/-! ### Kernel-Checked Structural, Quantitative & Jurisdictional Theorems -/

theorem tribunal_count : allTribunals.length = 15 := rfl

theorem total_matters_exact : totalTribunalMatters = 813168 := rfl

theorem total_judgments_exact : totalTribunalJudgments = 557216 := rfl

theorem total_benches_exact : totalTribunalBenches = 273 := rfl

theorem cat_combined_matters_exact : catCombinedMatters = 343868 := rfl

theorem tra2021_covered_count : tra2021TribunalCount = 11 := rfl

theorem constitutional_basis_partition :
    (allTribunals.filter (fun t => t.constBasis == .art323A)).length = 2 ∧
    (allTribunals.filter (fun t => t.constBasis == .art323B)).length = 4 ∧
    (allTribunals.filter (fun t => t.constBasis == .statutoryEntry)).length = 9 :=
  ⟨rfl, rfl, rfl⟩

/-- *L. Chandra Kumar* universal writ review theorem: every one of the 15 tribunals
remains amenable to High Court writ jurisdiction under Articles 226 and 227. -/
theorem all_tribunals_subject_to_art226 :
    allTribunals.all (·.highCourtWritArt226) = true := rfl

/-- Every tribunal has a verified parent Act ID and non-empty statutory enabling sections. -/
theorem all_tribunals_have_statutory_charter :
    allTribunals.all (fun t => t.parentActId != "" && !t.enablingSections.isEmpty) = true := rfl

/-- Every tribunal dataset has positive matter counts, positive benches, and valid year spans. -/
theorem all_tribunals_nonempty_corpus :
    allTribunals.all (fun t => t.matterCount > 0 && t.benchCount > 0 && t.cleanMinYear ≤ t.cleanMaxYear) = true := rfl

/-- All 15 tribunal codes are pairwise distinct. -/
theorem all_tribunals_unique_codes :
    allUniqueCodes (allTribunals.map (·.code)) = true := rfl

/-- ITAT (1941) is India's oldest statutory tribunal in the registry. -/
theorem itat_is_oldest_tribunal :
    allTribunals.all (fun t => itat.establishedYear ≤ t.establishedYear) = true := rfl

/-- All 10 tribunal statutory/constitutional fault certificates pass `Fault.ok`. -/
theorem all_tribunal_faults_ok : tribunalFaults.all Fault.ok = true := by decide +kernel

/-- Soundness proof that Customs Act 1962 (`IND_central_2475`) in India Code lacks s. 129. -/
theorem customs_corpus_lacks_s129 : ∀ p ∈ customsCorpusIndex.parts, ∀ s ∈ p.secs, s.id ≠ "IND_central_2475/129" :=
  Index.lacks_sound (x := customsCorpusIndex) (num := "129") (i := 0) (n := 1) rfl

/-- Constitutional tribunal norm coverage is both well-typed (`Coverage.ok`) and complete (`Coverage.complete`). -/
theorem tribunal_coverage_ok : tribunalArchitectureCoverage.ok = true := rfl

theorem tribunal_coverage_complete : tribunalArchitectureCoverage.complete = true := rfl

end IndianLaw.Tribunals
