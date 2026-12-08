import IndianLaw.Kernel.Basic
import IndianLaw.Kernel.Index
import IndianLaw.Kernel.Fault
import IndianLaw.Kernel.Norm

/-!
# Constitutional Orders, Presidential Proclamations & Executive Business Rules

Encodes India's constitutional subordinate instruments outside ordinary Acts of Parliament:
* Art. 341 / 342 / 342A Scheduled Castes, Scheduled Tribes & SEBC Constitutional Orders (C.O. 19, 22, 32, 33)
* Art. 370 Constitutional Orders (C.O. 48 [superseded], C.O. 272 & C.O. 273 [2019])
* All 11 Special State Constitutional Provisions & Presidential Orders (Arts. 371 through 371J)
* Art. 77(3) Government of India Allocation of Business Rules, 1961 & Transaction of Business Rules, 1961
-/

namespace IndianLaw.Instruments.ConstOrders

inductive OrderCategory where
  | scheduledList
  | art370Order
  | specialState371
  | executiveBusinessRule
  deriving DecidableEq, Repr, Inhabited

structure ConstOrderRecord where
  order : String
  code : String
  title : String
  enablingArticle : String
  category : OrderCategory
  year : Nat
  status : Status
  scope : String
  landmark : String
  deriving DecidableEq, Repr, Inhabited

def ConstOrderRecord.toSec (c : ConstOrderRecord) : Sec :=
  { id := "IN/ConstOrder/" ++ c.order
    status := c.status
    subs := [(c.code, c.status)] }

def allConstOrders : List ConstOrderRecord :=
  [
    { order := "01"
      code := "CO-19-SC-1950"
      title := "The Constitution (Scheduled Castes) Order, 1950 (C.O. 19)"
      enablingArticle := "Art. 341(1)"
      category := .scheduledList
      year := 1950
      status := .inForce
      scope := "Specifies Scheduled Castes State-by-State; modifiable only by Act of Parliament under Art. 341(2)."
      landmark := "State of Maharashtra v. Milind (2001) 1 SCC 4; State of Punjab v. Davinder Singh (2024) 7 SCC 1 (7-judge bench permitting rational sub-classification)." },
    { order := "02"
      code := "CO-32-SC-UT-1951"
      title := "The Constitution (Scheduled Castes) (Union Territories) Order, 1951 (C.O. 32)"
      enablingArticle := "Art. 341(1)"
      category := .scheduledList
      year := 1951
      status := .inForce
      scope := "Specifies Scheduled Castes in relation to Union Territories (Delhi, Chandigarh, DNHDD, Puducherry)."
      landmark := "Bir Singh v. Delhi Jal Board (2018) 10 SCC 312 (5-judge bench on pan-India SC/ST migration in NCT Delhi)." },
    { order := "03"
      code := "CO-22-ST-1950"
      title := "The Constitution (Scheduled Tribes) Order, 1950 (C.O. 22)"
      enablingArticle := "Art. 342(1)"
      category := .scheduledList
      year := 1950
      status := .inForce
      scope := "Specifies Scheduled Tribes across States; exclusive Parliamentary amendment power under Art. 342(2)."
      landmark := "State of Maharashtra v. Milind (2001) 1 SCC 4 (courts cannot add/alter entries in Presidential ST Order)." },
    { order := "04"
      code := "CO-33-ST-UT-1951"
      title := "The Constitution (Scheduled Tribes) (Union Territories) Order, 1951 (C.O. 33)"
      enablingArticle := "Art. 342(1)"
      category := .scheduledList
      year := 1951
      status := .inForce
      scope := "Specifies Scheduled Tribes in Lakshadweep, Andaman & Nicobar Islands, and DNHDD."
      landmark := "Marri Chandra Shekhar Rao v. Dean, Seth G.S. Medical College (1990) 3 SCC 130." },
    { order := "05"
      code := "ART-342A-SEBC-2018"
      title := "Article 342A Socially and Educationally Backward Classes (SEBC) Central & State Lists Regime"
      enablingArticle := "Art. 342A"
      category := .scheduledList
      year := 2018
      status := .inForce
      scope := "Inserted by 102nd Amendment (2018) and clarified by 105th Amendment (2021) restoring States' power to maintain State SEBC lists alongside the Presidential Central List."
      landmark := "Jaishri Laxmanrao Patil v. Chief Minister, Maharashtra (2021) 8 SCC 1 (Maratha quota case prompting 105th Amendment)." },
    { order := "06"
      code := "CO-48-JK-1954"
      title := "The Constitution (Application to Jammu and Kashmir) Order, 1954 (C.O. 48)"
      enablingArticle := "Art. 370(1)"
      category := .art370Order
      year := 1954
      status := .superseded
      scope := "Applied selected provisions of the Constitution to J&K with modifications and inserted Art. 35A; superseded in toto by C.O. 272 on 5 August 2019."
      landmark := "Sampat Prakash v. State of J&K (1969) 2 SCR 365; superseded by C.O. 272 & In Re: Article 370 (2023 INSC 1058)." },
    { order := "07"
      code := "CO-272-JK-2019"
      title := "The Constitution (Application to Jammu and Kashmir) Order, 2019 (C.O. 272)"
      enablingArticle := "Art. 370(1)"
      category := .art370Order
      year := 2019
      status := .inForce
      scope := "Superseded C.O. 48 (1954) and applied the entire Constitution of India to Jammu and Kashmir; para 2(d) amending Art. 367(4) held ultra vires in 2023 while full constitutional application stood."
      landmark := "In Re: Article 370 of the Constitution (2023 INSC 1058, 5-judge Constitution Bench, 11 Dec 2023)." },
    { order := "08"
      code := "CO-273-JK-2019"
      title := "Declaration under Article 370(3) of the Constitution (C.O. 273)"
      enablingArticle := "Art. 370(3)"
      category := .art370Order
      year := 2019
      status := .inForce
      scope := "Declared all clauses of Art. 370 inoperative w.e.f. 6 August 2019 save that all provisions of the Constitution apply to J&K without modification."
      landmark := "In Re: Article 370 of the Constitution (2023 INSC 1058 — unanimously upheld C.O. 273 as valid exercise of Presidential power)." },
    { order := "09"
      code := "ART-371-MH-GJ"
      title := "Article 371 Special Provision for Maharashtra and Gujarat (Development Boards Order, 1994)"
      enablingArticle := "Art. 371"
      category := .specialState371
      year := 1956
      status := .inForce
      scope := "Empowers President to vest Governor with special responsibility for separate development boards for Vidarbha, Marathwada, Rest of Maharashtra, Saurashtra, and Kutch."
      landmark := "Substituted by Constitution (Seventh Amendment) Act, 1956; Presidential Order of 9 March 1994." },
    { order := "10"
      code := "ART-371A-NAGALAND"
      title := "Article 371A Special Provision with respect to the State of Nagaland"
      enablingArticle := "Art. 371A"
      category := .specialState371
      year := 1962
      status := .inForce
      scope := "No Act of Parliament relating to Naga religious/social practices, customary law, civil/criminal justice under Naga customary law, or ownership/transfer of land and resources applies unless Nagaland Assembly resolves."
      landmark := "Inserted by Constitution (Thirteenth Amendment) Act, 1962 (16-Point Agreement)." },
    { order := "11"
      code := "ART-371B-ASSAM"
      title := "Article 371B Special Provision with respect to the State of Assam"
      enablingArticle := "Art. 371B"
      category := .specialState371
      year := 1969
      status := .inForce
      scope := "Empowers President by order to constitute a Committee of the Assam Legislative Assembly consisting of members elected from Sixth Schedule Tribal Areas."
      landmark := "Inserted by Constitution (Twenty-second Amendment) Act, 1969." },
    { order := "12"
      code := "ART-371C-MANIPUR"
      title := "Article 371C Special Provision for Manipur (Hill Areas Committee Order, 1972)"
      enablingArticle := "Art. 371C"
      category := .specialState371
      year := 1971
      status := .inForce
      scope := "Constitutes the Manipur Legislative Assembly Hill Areas Committee under the Presidential Order of 20 June 1972 with Governor reporting to President."
      landmark := "Inserted by Constitution (Twenty-seventh Amendment) Act, 1971." },
    { order := "13"
      code := "ART-371D-AP-TG"
      title := "Article 371D Special Provisions for Andhra Pradesh and Telangana (Local Cadres Order, 1975)"
      enablingArticle := "Art. 371D"
      category := .specialState371
      year := 1973
      status := .inForce
      scope := "Empowers Presidential Order (1975) organizing local cadres for equitable public employment & education; extended to Telangana by AP Reorganisation Act, 2014 s. 97."
      landmark := "P. Sambamurthy v. State of A.P. (1987) 1 SCC 362 (striking down Art. 371D(5) proviso executive annulment power)." },
    { order := "14"
      code := "ART-371E-AP-UNIV"
      title := "Article 371E Establishment of Central University in Andhra Pradesh"
      enablingArticle := "Art. 371E"
      category := .specialState371
      year := 1973
      status := .inForce
      scope := "Empowers Parliament to establish a Central University in Andhra Pradesh (University of Hyderabad Act, 1974)."
      landmark := "Inserted by Constitution (Thirty-second Amendment) Act, 1973." },
    { order := "15"
      code := "ART-371F-SIKKIM"
      title := "Article 371F Special Provisions with respect to the State of Sikkim"
      enablingArticle := "Art. 371F"
      category := .specialState371
      year := 1975
      status := .inForce
      scope := "Continues all pre-merger Sikkim Old Laws in force under cl. (k), protects Sangha seat, and empowers Presidential extension/adaptation of Central enactments."
      landmark := "R.C. Poudyal v. Union of India (1994) Supp (1) SCC 324 (5-judge bench upholding Art. 371F non-obstante scheme)." },
    { order := "16"
      code := "ART-371G-MIZORAM"
      title := "Article 371G Special Provision with respect to the State of Mizoram"
      enablingArticle := "Art. 371G"
      category := .specialState371
      year := 1986
      status := .inForce
      scope := "Bars Parliamentary Acts on Mizo religious/social practices, customary law, civil/criminal justice under Mizo customary law, and land ownership/transfer unless Mizoram Assembly resolves."
      landmark := "Inserted by Constitution (Fifty-third Amendment) Act, 1986 (Mizoram Peace Accord)." },
    { order := "17"
      code := "ART-371H-ARUNACHAL"
      title := "Article 371H Special Provision with respect to the State of Arunachal Pradesh"
      enablingArticle := "Art. 371H"
      category := .specialState371
      year := 1986
      status := .inForce
      scope := "Vests Governor with special responsibility for law and order in Arunachal Pradesh (individual judgment after consulting Council of Ministers) and 30-member minimum Assembly."
      landmark := "Inserted by Constitution (Fifty-fifth Amendment) Act, 1986; Nabam Rebia v. Deputy Speaker (2016) 8 SCC 1." },
    { order := "18"
      code := "ART-371I-GOA"
      title := "Article 371I Special Provision with respect to the State of Goa"
      enablingArticle := "Art. 371I"
      category := .specialState371
      year := 1987
      status := .inForce
      scope := "Mandates minimum 30 members for the Legislative Assembly of the State of Goa notwithstanding Art. 170(1)."
      landmark := "Inserted by Constitution (Fifty-sixth Amendment) Act, 1987." },
    { order := "19"
      code := "ART-371J-KARNATAKA"
      title := "Article 371J Special Provisions for Karnataka (Hyderabad-Karnataka / Kalyana-Karnataka Order, 2013)"
      enablingArticle := "Art. 371J"
      category := .specialState371
      year := 2012
      status := .inForce
      scope := "Empowers Presidential Order (2013) establishing separate development board, equitable fund allocation, and local cadre/educational reservations for 6/7 Kalyana-Karnataka districts."
      landmark := "Inserted by Constitution (Ninety-eighth Amendment) Act, 2012." },
    { order := "20"
      code := "ART-77-3-AOBR-1961"
      title := "The Government of India (Allocation of Business) Rules, 1961"
      enablingArticle := "Art. 77(3)"
      category := .executiveBusinessRule
      year := 1961
      status := .inForce
      scope := "Constitutional executive rules framed by the President allocating all Union subjects, statutory enactments, and departments across every Ministry of the Government of India."
      landmark := "Samsher Singh v. State of Punjab (1974) 2 SCC 831 (7-judge bench on Art. 77(3) ministerial authentication & Cabinet responsibility)." },
    { order := "21"
      code := "ART-77-3-TBR-1961"
      title := "The Government of India (Transaction of Business) Rules, 1961"
      enablingArticle := "Art. 77(3)"
      category := .executiveBusinessRule
      year := 1961
      status := .inForce
      scope := "Governs Union Cabinet procedure, Standing Committees of the Cabinet (CCS, CCEA, ACC, CCPA), inter-ministerial consultation, and submission of cases to the Prime Minister and President."
      landmark := "A. Sanjeevi Naidu v. State of Madras (1970) 1 SCC 443; Samsher Singh (1974) 2 SCC 831." }
  ]

def constOrderSecs : List Sec := allConstOrders.map ConstOrderRecord.toSec

def constOrdersIndexPart : IndexPart :=
  { isReg := false
    pfx := "IN/ConstOrder/"
    prev := ""
    next := ""
    secs := constOrderSecs
    groups := [{ key := "01", nums := ["01"] }, { key := "02", nums := ["02"] }, { key := "03", nums := ["03"] }, { key := "04", nums := ["04"] }, { key := "05", nums := ["05"] }, { key := "06", nums := ["06"] }, { key := "07", nums := ["07"] }, { key := "08", nums := ["08"] }, { key := "09", nums := ["09"] }, { key := "10", nums := ["10"] }, { key := "11", nums := ["11"] }, { key := "12", nums := ["12"] }, { key := "13", nums := ["13"] }, { key := "14", nums := ["14"] }, { key := "15", nums := ["15"] }, { key := "16", nums := ["16"] }, { key := "17", nums := ["17"] }, { key := "18", nums := ["18"] }, { key := "19", nums := ["19"] }, { key := "20", nums := ["20"] }, { key := "21", nums := ["21"] }]
    ok := by decide +kernel }

def constOrdersIndex : Index :=
  { isReg := false
    pfx := "IN/ConstOrder/"
    parts := [constOrdersIndexPart]
    ok := by decide +kernel }

/-! ### Constitutional Order Fault Certificates -/

def secCO48 : Sec :=
  { id := "IN/ConstOrder/06", status := .superseded, subs := [("Art35A", .superseded)] }

def secCO272 : Sec :=
  { id := "IN/ConstOrder/07", status := .inForce, subs := [("2/d", .inForce)] }

def secArt371D_5_proviso : Sec :=
  { id := "IN/ConstOrder/13", status := .inForce, subs := [("5/proviso", .inForce)] }

def constOrderFaults : List Fault :=
  [ { id := "CO-FAULT-01-CO48-SUPERSEDED"
      kind := .refToInactive
      site := { sec := secCO272, path := "", idx := none }
      words := "Constitution (Application to Jammu and Kashmir) Order, 1954 (C.O. 48) including Art. 35A was superseded in toto on 5 August 2019."
      evidence := .repealedActRef secCO48
      note := "Any post-2019 citation treating C.O. 48 or Art. 35A as operative is a reference to a superseded Constitutional Order." },
    { id := "CO-FAULT-02-CO272-ART367-4-ULTRA-VIRES"
      kind := .heldUnconstitutional
      site := { sec := secCO272, path := "2/d", idx := some 0 }
      words := "Paragraph 2(d) of C.O. 272 inserting clause (4)(d) in Article 367 substituting Legislative Assembly for Constituent Assembly"
      evidence := .held { sec := secCO272, path := "2/d", idx := some 0 }
        "In Re: Article 370 of the Constitution (2023 INSC 1058, 5-judge Constitution Bench)"
        "Article 367 cannot be used as an indirect route to amend Article 370(3); para 2(d) of C.O. 272 is ultra vires while C.O. 273 is upheld."
      note := "Distinguishes the invalidated Art. 367 route in C.O. 272 from the upheld substantive abrogation under C.O. 273." },
    { id := "CO-FAULT-03-ART371D-5-PROVISO-SAMBAMURTHY"
      kind := .heldUnconstitutional
      site := { sec := secArt371D_5_proviso, path := "5/proviso", idx := some 0 }
      words := "Proviso to Article 371D(5) empowering the State Government by special order to modify or annul any order of the Administrative Tribunal"
      evidence := .held { sec := secArt371D_5_proviso, path := "5/proviso", idx := some 0 }
        "P. Sambamurthy v. State of Andhra Pradesh (1987) 1 SCC 362 (5-judge Constitution Bench)"
        "Executive power to annul judicial/tribunal orders violates the Rule of Law and Basic Structure of the Constitution."
      note := "Landmark Basic Structure invalidation within the Art. 371-371J Special State provisions." } ]

def secConstOrderCharter : Sec :=
  { id := "IN/ConstOrder/Charter", status := .inForce, subs := [("1", .inForce), ("2", .inForce), ("3", .inForce)] }

def constOrderCoverage : Coverage :=
  { sec := secConstOrderCharter
    worded := [some 0, some 1, some 2]
    items := [
      { loc := { sec := secConstOrderCharter, path := "1", idx := some 0 }
        rules := [
          { kind := .power
            who := "President of India (Arts. 341, 342, 342A) and Parliament"
            what := "President issues initial SC/ST/SEBC Constitutional Orders; subsequent inclusions or exclusions belong exclusively to Parliament by law"
            refs := [{ sec := secCO48, path := "", idx := none }]
            quote := "Parliament may by law include in or exclude from the list of Scheduled Castes specified in a notification issued under clause (1) (Art. 341(2))." }] },
      { loc := { sec := secConstOrderCharter, path := "2", idx := some 1 }
        rules := [
          { kind := .exemption
            who := "States of Nagaland (Art. 371A), Mizoram (Art. 371G), and Sikkim (Art. 371F)"
            what := "Asymmetric constitutional shields preserve customary laws, land rights, and pre-merger enactments notwithstanding general Parliamentary competence"
            refs := [{ sec := secArt371D_5_proviso, path := "", idx := none }]
            quote := "Notwithstanding anything in this Constitution, no Act of Parliament in respect of customary law and land shall apply unless the Legislative Assembly by resolution so decides."
            hasNonObstante := true }] },
      { loc := { sec := secConstOrderCharter, path := "3", idx := some 2 }
        rules := [
          { kind := .procedure
            who := "President of India acting on Cabinet advice under Art. 77(3)"
            what := "Makes Allocation of Business Rules (1961) and Transaction of Business Rules (1961) for convenient transaction of Union executive business"
            refs := [{ sec := secCO272, path := "", idx := none }]
            quote := "The President shall make rules for the more convenient transaction of the business of the Government of India, and for the allocation among Ministers of the said business (Art. 77(3))." }] }
    ] }

/-! ### Kernel-Checked Theorems -/

theorem const_order_count : allConstOrders.length = 21 := rfl

theorem special_state_art371_count : (allConstOrders.filter (fun c => c.category == .specialState371)).length = 11 := rfl

theorem co48_is_superseded : allConstOrders.any (fun c => c.code == "CO-48-JK-1954" && c.status == .superseded) = true := rfl

theorem co273_is_in_force : allConstOrders.any (fun c => c.code == "CO-273-JK-2019" && c.status == .inForce) = true := rfl

theorem all_const_order_faults_ok : constOrderFaults.all Fault.ok = true := by decide +kernel

theorem const_order_coverage_ok : constOrderCoverage.ok = true := rfl

theorem const_order_coverage_complete : constOrderCoverage.complete = true := rfl

end IndianLaw.Instruments.ConstOrders
