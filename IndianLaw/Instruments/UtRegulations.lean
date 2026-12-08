import IndianLaw.Kernel.Basic
import IndianLaw.Kernel.Index
import IndianLaw.Kernel.Fault
import IndianLaw.Kernel.Norm

/-!
# Article 240 Presidential Regulations & All 8 Union Territory Legal Regimes

Covers all 8 Union Territories of India with exact live corpus counts from
`/home/antigravity/data_cache/vaquill/in_<ut>_legislation.parquet` and fills the
thin Lakshadweep (1 Act in India Code), Ladakh (55 carried-over Acts), Andaman & Nicobar,
and DNHDD datasets with canonical Article 240 Presidential Regulations & Adaptation Orders.
-/

namespace IndianLaw.Instruments.UtRegulations

inductive UtInstrumentKind where
  | presidentialRegulation
  | adaptationOrder
  | organicUtStatute
  deriving DecidableEq, Repr, Inhabited

structure UtRegimeRecord where
  slug : String
  name : String
  constBasis : String
  hasLegislature : Bool
  hasArt240Power : Bool
  highCourt : String
  corpusTotalActs : Nat
  corpusInForceActs : Nat
  corpusPre1950InForce : Nat
  deriving DecidableEq, Repr, Inhabited

structure UtInstrumentRecord where
  order : String
  utSlug : String
  code : String
  title : String
  enablingPower : String
  year : Nat
  kind : UtInstrumentKind
  presentInVaquillParquet : Bool
  deriving DecidableEq, Repr, Inhabited

def UtInstrumentRecord.toSec (u : UtInstrumentRecord) : Sec :=
  { id := "IN/UTReg/" ++ u.order
    status := .inForce
    subs := [(u.code, .inForce)] }

def allUnionTerritories : List UtRegimeRecord :=
  [
    { slug := "andaman-nicobar"
      name := "Andaman and Nicobar Islands"
      constBasis := "Art. 239 & Art. 240(1)(a)"
      hasLegislature := false
      hasArt240Power := true
      highCourt := "High Court at Calcutta (Circuit Bench at Port Blair)"
      corpusTotalActs := 45
      corpusInForceActs := 45
      corpusPre1950InForce := 9 },
    { slug := "chandigarh"
      name := "Chandigarh"
      constBasis := "Art. 239 & Punjab Reorganisation Act, 1966 s. 87 (IND_central_1645)"
      hasLegislature := false
      hasArt240Power := false
      highCourt := "High Court of Punjab and Haryana"
      corpusTotalActs := 256
      corpusInForceActs := 256
      corpusPre1950InForce := 87 },
    { slug := "dadra-nagar-haveli"
      name := "Dadra and Nagar Haveli and Daman and Diu"
      constBasis := "Art. 239, Art. 240(1)(c)&(d) & Merger Act, 2019 (IND_central_13079)"
      hasLegislature := false
      hasArt240Power := true
      highCourt := "High Court of Judicature at Bombay"
      corpusTotalActs := 169
      corpusInForceActs := 169
      corpusPre1950InForce := 22 },
    { slug := "delhi"
      name := "National Capital Territory of Delhi"
      constBasis := "Art. 239AA (69th Amendment, 1991) & GNCTD Act, 1991 (IND_central_1923)"
      hasLegislature := true
      hasArt240Power := false
      highCourt := "High Court of Delhi"
      corpusTotalActs := 96
      corpusInForceActs := 96
      corpusPre1950InForce := 5 },
    { slug := "jammu-kashmir"
      name := "Jammu and Kashmir"
      constBasis := "Art. 239A & Jammu and Kashmir Reorganisation Act, 2019 (IND_central_12030)"
      hasLegislature := true
      hasArt240Power := false
      highCourt := "High Court of Jammu & Kashmir and Ladakh"
      corpusTotalActs := 137
      corpusInForceActs := 137
      corpusPre1950InForce := 1 },
    { slug := "ladakh"
      name := "Ladakh"
      constBasis := "Art. 239, Art. 240(1)(h) & J&K Reorganisation Act, 2019 s. 96 (IND_central_12030)"
      hasLegislature := false
      hasArt240Power := true
      highCourt := "High Court of Jammu & Kashmir and Ladakh"
      corpusTotalActs := 55
      corpusInForceActs := 55
      corpusPre1950InForce := 1 },
    { slug := "lakshadweep"
      name := "Lakshadweep"
      constBasis := "Art. 239 & Art. 240(1)(b)"
      hasLegislature := false
      hasArt240Power := true
      highCourt := "High Court of Kerala"
      corpusTotalActs := 1
      corpusInForceActs := 1
      corpusPre1950InForce := 0 },
    { slug := "puducherry"
      name := "Puducherry"
      constBasis := "Art. 239A, Art. 240(1)(e) proviso & Govt. of Union Territories Act, 1963 (IND_central_1546)"
      hasLegislature := true
      hasArt240Power := true
      highCourt := "High Court of Judicature at Madras"
      corpusTotalActs := 78
      corpusInForceActs := 78
      corpusPre1950InForce := 2 }
  ]

def allUtInstruments : List UtInstrumentRecord :=
  [
    { order := "01"
      utSlug := "lakshadweep"
      code := "LAK-REG-1960-COOP"
      title := "The Laccadive, Minicoy and Amindivi Islands Co-operative Societies Regulation, 1960 (Reg. 5 of 1960)"
      enablingPower := "Art. 240(1)(b)"
      year := 1960
      kind := .presidentialRegulation
      presentInVaquillParquet := false },
    { order := "02"
      utSlug := "lakshadweep"
      code := "LAK-REG-1964-ST"
      title := "The Lakshadweep (Protection of Scheduled Tribes) Regulation, 1964 (Reg. 8 of 1964)"
      enablingPower := "Art. 240(1)(b)"
      year := 1964
      kind := .presidentialRegulation
      presentInVaquillParquet := false },
    { order := "03"
      utSlug := "lakshadweep"
      code := "LAK-REG-1965-LAWS"
      title := "The Laccadive, Minicoy and Amindivi Islands (Laws) Regulation, 1965 (Reg. 8 of 1965)"
      enablingPower := "Art. 240(1)(b)"
      year := 1965
      kind := .presidentialRegulation
      presentInVaquillParquet := false },
    { order := "04"
      utSlug := "lakshadweep"
      code := "LAK-REG-1965-LAND"
      title := "The Lakshadweep Land Revenue and Tenancy Regulation, 1965 (Reg. 6 of 1965)"
      enablingPower := "Art. 240(1)(b)"
      year := 1965
      kind := .presidentialRegulation
      presentInVaquillParquet := false },
    { order := "05"
      utSlug := "lakshadweep"
      code := "LAK-AO-1974-NAME"
      title := "The Laccadive, Minicoy and Amindivi Islands (Alteration of Name) Adaptation of Laws Order, 1974"
      enablingPower := "Act 34 of 1973 s. 6"
      year := 1974
      kind := .adaptationOrder
      presentInVaquillParquet := false },
    { order := "06"
      utSlug := "lakshadweep"
      code := "LAK-REG-1979-PROHIB"
      title := "The Lakshadweep Prohibition Regulation, 1979 (Reg. 4 of 1979)"
      enablingPower := "Art. 240(1)(b)"
      year := 1979
      kind := .presidentialRegulation
      presentInVaquillParquet := false },
    { order := "07"
      utSlug := "lakshadweep"
      code := "LAK-REG-1994-PANCH"
      title := "The Lakshadweep Panchayats Regulation, 1994 (Reg. 4 of 1994 — 73rd Amendment)"
      enablingPower := "Art. 240(1)(b) & Art. 243L"
      year := 1994
      kind := .presidentialRegulation
      presentInVaquillParquet := false },
    { order := "08"
      utSlug := "ladakh"
      code := "LAD-AO-2020-CENTRAL"
      title := "The Union Territory of Ladakh Reorganisation (Adaptation of Central Laws) Order, 2020 (S.O. 3774(E))"
      enablingPower := "J&K Reorg. Act 2019 s. 96"
      year := 2020
      kind := .adaptationOrder
      presentInVaquillParquet := false },
    { order := "09"
      utSlug := "ladakh"
      code := "LAD-AO-2020-STATE"
      title := "The Union Territory of Ladakh Reorganisation (Adaptation of State Laws) Order, 2020 (S.O. 3775(E))"
      enablingPower := "J&K Reorg. Act 2019 s. 96"
      year := 2020
      kind := .adaptationOrder
      presentInVaquillParquet := false },
    { order := "10"
      utSlug := "ladakh"
      code := "LAD-LAHDC-1997"
      title := "The Ladakh Autonomous Hill Development Councils Act, 1997 (Leh & Kargil LAHDCs, adapted 2020)"
      enablingPower := "J&K Reorg. Act 2019 s. 96"
      year := 1997
      kind := .organicUtStatute
      presentInVaquillParquet := false },
    { order := "11"
      utSlug := "ladakh"
      code := "LAD-REG-2025-DOMICILE"
      title := "The Ladakh Civil Services Decentralization & Recruitment / Official Languages / LAHDC Reservation Regulations, 2025"
      enablingPower := "Art. 240(1)(h)"
      year := 2025
      kind := .presidentialRegulation
      presentInVaquillParquet := false },
    { order := "12"
      utSlug := "andaman-nicobar"
      code := "AN-REG-1956-PAT"
      title := "The Andaman and Nicobar Islands (Protection of Aboriginal Tribes) Regulation, 1956 (Reg. 3 of 1956)"
      enablingPower := "Art. 240(1)(a)"
      year := 1956
      kind := .presidentialRegulation
      presentInVaquillParquet := false },
    { order := "13"
      utSlug := "andaman-nicobar"
      code := "AN-REG-1966-LAND"
      title := "The Andaman and Nicobar Islands Land Revenue and Land Reforms Regulation, 1966 (Reg. 2 of 1966)"
      enablingPower := "Art. 240(1)(a)"
      year := 1966
      kind := .presidentialRegulation
      presentInVaquillParquet := false },
    { order := "14"
      utSlug := "andaman-nicobar"
      code := "AN-REG-1994-PANCH"
      title := "The Andaman and Nicobar Islands (Panchayats) Regulation, 1994 (Reg. 1 of 1994)"
      enablingPower := "Art. 240(1)(a) & Art. 243L"
      year := 1994
      kind := .presidentialRegulation
      presentInVaquillParquet := false },
    { order := "15"
      utSlug := "andaman-nicobar"
      code := "AN-REG-1994-MUNIC"
      title := "The Andaman and Nicobar Islands (Municipal) Regulation, 1994 (Reg. 5 of 1994)"
      enablingPower := "Art. 240(1)(a) & Art. 243ZB"
      year := 1994
      kind := .presidentialRegulation
      presentInVaquillParquet := true },
    { order := "16"
      utSlug := "andaman-nicobar"
      code := "AN-REG-2003-FISH"
      title := "The Andaman and Nicobar Islands Marine Fishing Regulation, 2003 (IND_state_18993)"
      enablingPower := "Art. 240(1)(a)"
      year := 2003
      kind := .presidentialRegulation
      presentInVaquillParquet := true },
    { order := "17"
      utSlug := "andaman-nicobar"
      code := "AN-REG-2012-EXCISE"
      title := "The Andaman and Nicobar Islands Excise Regulation, 2012 (IND_state_18984)"
      enablingPower := "Art. 240(1)(a)"
      year := 2012
      kind := .presidentialRegulation
      presentInVaquillParquet := true },
    { order := "18"
      utSlug := "dadra-nagar-haveli"
      code := "DNH-REG-1963-LAWS"
      title := "The Dadra and Nagar Haveli (Laws) Regulation, 1963 (Reg. 6 of 1963)"
      enablingPower := "Art. 240(1)(c)"
      year := 1963
      kind := .presidentialRegulation
      presentInVaquillParquet := false },
    { order := "19"
      utSlug := "dadra-nagar-haveli"
      code := "DD-REG-1962-LAWS"
      title := "The Goa, Daman and Diu (Laws) Regulation, 1962 (Reg. 12 of 1962)"
      enablingPower := "Art. 240(1)(d)"
      year := 1962
      kind := .presidentialRegulation
      presentInVaquillParquet := false },
    { order := "20"
      utSlug := "dadra-nagar-haveli"
      code := "DD-REG-2012-PANCH"
      title := "The Daman and Diu Panchayat Regulation, 2012"
      enablingPower := "Art. 240(1)(d)"
      year := 2012
      kind := .presidentialRegulation
      presentInVaquillParquet := true },
    { order := "21"
      utSlug := "dadra-nagar-haveli"
      code := "DNHDD-MERGER-2019"
      title := "The Dadra and Nagar Haveli and Daman and Diu (Merger of Union Territories) Act, 2019 (IND_central_13079) & Adaptation Orders 2020-2022"
      enablingPower := "Art. 3 & Art. 240(1)(c)-(d)"
      year := 2019
      kind := .organicUtStatute
      presentInVaquillParquet := true },
    { order := "22"
      utSlug := "jammu-kashmir"
      code := "JK-AO-2020-CENTRAL"
      title := "The Jammu and Kashmir Reorganisation (Adaptation of Central Laws) Order, 2020 (S.O. 1123(E), 18 Mar 2020)"
      enablingPower := "J&K Reorg. Act 2019 s. 96"
      year := 2020
      kind := .adaptationOrder
      presentInVaquillParquet := false },
    { order := "23"
      utSlug := "jammu-kashmir"
      code := "JK-AO-2020-STATE"
      title := "The Jammu and Kashmir Reorganisation (Adaptation of State Laws) Orders, 2020 (S.O. 1229(E) & S.O. 3808(E))"
      enablingPower := "J&K Reorg. Act 2019 s. 96"
      year := 2020
      kind := .adaptationOrder
      presentInVaquillParquet := false },
    { order := "24"
      utSlug := "jammu-kashmir"
      code := "JK-LANG-2020"
      title := "The Jammu and Kashmir Official Languages Act, 2020 (IND_state_16476 — Kashmiri, Dogri, Urdu, Hindi, English)"
      enablingPower := "Art. 239A & Act 23 of 2020"
      year := 2020
      kind := .organicUtStatute
      presentInVaquillParquet := true },
    { order := "25"
      utSlug := "chandigarh"
      code := "CHD-PUNJAB-REORG-S87"
      title := "Punjab Reorganisation Act, 1966 s. 87 (IND_central_1645 — Central Govt. power to extend State Acts to Chandigarh)"
      enablingPower := "Art. 239 & Act 31 of 1966"
      year := 1966
      kind := .organicUtStatute
      presentInVaquillParquet := true },
    { order := "26"
      utSlug := "chandigarh"
      code := "CHD-CAPITAL-1952"
      title := "The Capital of Punjab (Development and Regulation) Act, 1952 & Punjab Municipal Corp. (Extension to Chandigarh) Act, 1994"
      enablingPower := "Punjab Reorg. Act 1966 s. 87"
      year := 1952
      kind := .adaptationOrder
      presentInVaquillParquet := true },
    { order := "27"
      utSlug := "delhi"
      code := "DEL-GNCTD-1991"
      title := "The Government of National Capital Territory of Delhi Act, 1991 (IND_central_1923, as amended 2021 & 2023)"
      enablingPower := "Art. 239AA"
      year := 1991
      kind := .organicUtStatute
      presentInVaquillParquet := true },
    { order := "28"
      utSlug := "puducherry"
      code := "PY-GUT-1963"
      title := "The Government of Union Territories Act, 1963 (IND_central_1546) & Pondicherry (Extension of Laws) Act, 1968 (IND_central_1592)"
      enablingPower := "Art. 239A"
      year := 1963
      kind := .organicUtStatute
      presentInVaquillParquet := true }
  ]

def utInstrumentSecs : List Sec := allUtInstruments.map UtInstrumentRecord.toSec

def utInstrumentsIndexPart : IndexPart :=
  { isReg := false
    pfx := "IN/UTReg/"
    prev := ""
    next := ""
    secs := utInstrumentSecs
    groups := [{ key := "01", nums := ["01"] }, { key := "02", nums := ["02"] }, { key := "03", nums := ["03"] }, { key := "04", nums := ["04"] }, { key := "05", nums := ["05"] }, { key := "06", nums := ["06"] }, { key := "07", nums := ["07"] }, { key := "08", nums := ["08"] }, { key := "09", nums := ["09"] }, { key := "10", nums := ["10"] }, { key := "11", nums := ["11"] }, { key := "12", nums := ["12"] }, { key := "13", nums := ["13"] }, { key := "14", nums := ["14"] }, { key := "15", nums := ["15"] }, { key := "16", nums := ["16"] }, { key := "17", nums := ["17"] }, { key := "18", nums := ["18"] }, { key := "19", nums := ["19"] }, { key := "20", nums := ["20"] }, { key := "21", nums := ["21"] }, { key := "22", nums := ["22"] }, { key := "23", nums := ["23"] }, { key := "24", nums := ["24"] }, { key := "25", nums := ["25"] }, { key := "26", nums := ["26"] }, { key := "27", nums := ["27"] }, { key := "28", nums := ["28"] }]
    ok := by decide +kernel }

def utInstrumentsIndex : Index :=
  { isReg := false
    pfx := "IN/UTReg/"
    parts := [utInstrumentsIndexPart]
    ok := by decide +kernel }

def totalUtCorpusActs : Nat := allUnionTerritories.foldl (fun acc u => acc + u.corpusTotalActs) 0

/-! ### Union Territory Corpus Fault Certificates -/

def secANExcise2012 : Sec :=
  { id := "IND_state_18984", status := .inForce, subs := [("title", .inForce)] }

def secLakshadweepCorpus : Sec :=
  { id := "IND_state_10900", status := .inForce, subs := [] }

def secChandigarhIPC : Sec :=
  { id := "IND_state_11091", status := .inForce, subs := [("1860", .inForce), ("1860", .inForce)] }

def secRepealedIPC1860 : Sec :=
  { id := "IND_REP_659_1860", status := .repealed, subs := [] }

def utFaults : List Fault :=
  [ { id := "UT-FAULT-01-AN-EXCISE-REGULATI0N-TYPO"
      kind := .wrongWord
      site := { sec := secANExcise2012, path := "title", idx := some 0 }
      words := "The andaman and nicobar islands excise regulati0n, 2012"
      evidence := .reading "regulati0n" "Digit zero (0) substituted for letter o in official India Code title of IND_state_18984."
      note := "Verified directly in in_andaman-nicobar_legislation.parquet." },
    { id := "UT-FAULT-02-LAKSHADWEEP-ART240-CORPUS-GAP"
      kind := .gap
      site := { sec := secLakshadweepCorpus, path := "", idx := none }
      words := "in_lakshadweep_legislation.parquet contains only 1 Act (The Waqf Act, 1995) and omits all 7 active Art. 240 Presidential Regulations."
      evidence := .compilerNote "Supplemented in IndianLaw.Instruments.UtRegulations with Lakshadweep Laws Reg. 1965, ST Protection Reg. 1964, Panchayats Reg. 1994, Prohibition Reg. 1979, Land Revenue Reg. 1965."
      note := "Empirical coverage audit across all 8 UTs." },
    { id := "UT-FAULT-03-CHANDIGARH-DUPLICATE-STALE-IPC"
      kind := .refToInactive
      site := { sec := secChandigarhIPC, path := "1860", idx := some 0 }
      words := "IND_state_11091 and IND_state_15407 in in_chandigarh_legislation.parquet both list The INDIAN PENAL CODE, 1860 as in_force post-BNS 2023."
      evidence := .repealedActRef secRepealedIPC1860
      note := "IPC 1860 was repealed by Bharatiya Nyaya Sanhita, 2023 s. 358 w.e.f. 1 July 2024." } ]

def secUtCharter : Sec :=
  { id := "IN/UTReg/Charter", status := .inForce, subs := [("1", .inForce), ("2", .inForce)] }

def utCoverage : Coverage :=
  { sec := secUtCharter
    worded := [some 0, some 1]
    items := [
      { loc := { sec := secUtCharter, path := "1", idx := some 0 }
        rules := [
          { kind := .power
            who := "President of India under Article 240"
            what := "Makes Regulations for peace, progress and good government of A&N Islands, Lakshadweep, DNHDD, Ladakh, and (when Legislature suspended/dissolved) Puducherry; any such Regulation may repeal or amend an Act of Parliament"
            refs := [{ sec := secANExcise2012, path := "", idx := none }]
            quote := "Any regulation so made may repeal or amend any Act made by Parliament or any other law which is for the time being applicable to the Union territory (Art. 240(2))."
            hasProviso := true }] },
      { loc := { sec := secUtCharter, path := "2", idx := some 1 }
        rules := [
          { kind := .exemption
            who := "Legislative Assembly of NCT of Delhi under Art. 239AA(3)(a)"
            what := "Legislates on State List and Concurrent List matters EXCEPT Entries 1 (Public Order), 2 (Police), and 18 (Land) of the State List"
            refs := [{ sec := secLakshadweepCorpus, path := "", idx := none }]
            quote := "The Legislative Assembly shall have power to make laws for the whole or any part of the National Capital Territory with respect to any of the matters enumerated in the State List except matters with respect to Entries 1, 2 and 18 (Art. 239AA(3)(a))." }] }
    ] }

/-! ### Kernel-Checked Theorems -/

theorem ut_count : allUnionTerritories.length = 8 := rfl

theorem ut_instrument_count : allUtInstruments.length = 28 := rfl

theorem total_ut_corpus_acts_exact : totalUtCorpusActs = 837 := rfl

theorem art240_ut_count : (allUnionTerritories.filter (·.hasArt240Power)).length = 5 := rfl

theorem ut_with_legislature_count : (allUnionTerritories.filter (·.hasLegislature)).length = 3 := rfl

theorem lakshadweep_supplemented_regulations : (allUtInstruments.filter (fun u => u.utSlug == "lakshadweep")).length = 7 := rfl

theorem every_ut_has_at_least_one_instrument :
    allUnionTerritories.all (fun u => allUtInstruments.any (fun i => i.utSlug == u.slug)) = true := rfl

theorem all_ut_faults_ok : utFaults.all Fault.ok = true := by decide +kernel

theorem ut_coverage_ok : utCoverage.ok = true := rfl

theorem ut_coverage_complete : utCoverage.complete = true := rfl

end IndianLaw.Instruments.UtRegulations
