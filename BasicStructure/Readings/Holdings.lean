import BasicStructure.Kernel.Syntax

/-!
# Landmark Constitutional Holdings of the Supreme Court of India (1951–2024)

Formal registry of the controlling Supreme Court of India benches that shaped Article 368's amending power,
Part III Fundamental Rights, Emergency powers, and the Basic Structure Doctrine from *Shankari Prasad* (1951)
through *Electoral Bonds* (2024).
-/

namespace BasicStructure.Holdings

/-- A landmark constitutional decision of the Supreme Court of India. -/
structure Holding where
  caseName : String
  citation : String
  year : Nat
  benchSize : Nat
  majority : Nat
  doctrine : Doctrine
  overruled : Bool := false
  deriving DecidableEq, Repr

def shankariPrasad : Holding :=
  ⟨"Sri Sankari Prasad Singh Deo v. Union of India", "AIR 1951 SC 458", 1951, 5, 5, .amendmentNotLawArt13, true⟩

def sajjanSingh : Holding :=
  ⟨"Sajjan Singh v. State of Rajasthan", "AIR 1965 SC 845", 1965, 5, 3, .amendmentNotLawArt13, true⟩

def golaknath : Holding :=
  ⟨"I.C. Golaknath v. State of Punjab", "AIR 1967 SC 1643", 1967, 11, 6, .amendmentIsLawArt13, true⟩

def kesavanandaBharati : Holding :=
  ⟨"Kesavananda Bharati v. State of Kerala", "(1973) 4 SCC 225", 1973, 13, 7, .basicStructureLimit, false⟩

def indiraNehruGandhi : Holding :=
  ⟨"Indira Nehru Gandhi v. Raj Narain", "1975 Supp SCC 1", 1975, 5, 5, .freeAndFairElectionsBasic, false⟩

def admJabalpur : Holding :=
  ⟨"ADM Jabalpur v. Shivkant Shukla", "(1976) 2 SCC 521", 1976, 5, 4, .emergencySuspendsHabeasCorpus, true⟩

def minervaMills : Holding :=
  ⟨"Minerva Mills Ltd. v. Union of India", "(1980) 3 SCC 625", 1980, 5, 4, .limitedAmendingPowerBasic, false⟩

def kihotoHollohan : Holding :=
  ⟨"Kihoto Hollohan v. Zachillhu", "1992 Supp (2) SCC 651", 1992, 5, 3, .tenthScheduleReviewable, false⟩

def srBommai : Holding :=
  ⟨"S.R. Bommai v. Union of India", "(1994) 3 SCC 1", 1994, 9, 9, .secularismFederalismBasic, false⟩

def lChandraKumar : Holding :=
  ⟨"L. Chandra Kumar v. Union of India", "(1997) 3 SCC 261", 1997, 7, 7, .judicialReviewArt32Art226Basic, false⟩

def irCoelho : Holding :=
  ⟨"I.R. Coelho v. State of Tamil Nadu", "(2007) 2 SCC 1", 2007, 9, 9, .ninthScheduleBasicStructureTest, false⟩

def njac : Holding :=
  ⟨"Supreme Court Advocates-on-Record Ass'n v. Union of India (NJAC)", "(2016) 5 SCC 1", 2015, 5, 4, .judicialIndependenceBasic, false⟩

def puttaswamy : Holding :=
  ⟨"Justice K.S. Puttaswamy (Retd.) v. Union of India", "(2017) 10 SCC 1", 2017, 9, 9, .privacyAndAdmJabalpurOverruled, false⟩

def electoralBonds : Holding :=
  ⟨"Association for Democratic Reforms v. Union of India", "2024 INSC 113", 2024, 5, 5, .electoralTransparencyBasic, false⟩

/-- All landmark constitutional holdings in chronological order. -/
def allHoldings : List Holding :=
  [ shankariPrasad, sajjanSingh, golaknath, kesavanandaBharati, indiraNehruGandhi
  , admJabalpur, minervaMills, kihotoHollohan, srBommai, lChandraKumar
  , irCoelho, njac, puttaswamy, electoralBonds ]

/-- Doctrines prevailing in the pre-*Golaknath* era (1951–1966). -/
def doctrines1951 : List Doctrine := [shankariPrasad.doctrine, sajjanSingh.doctrine]

/-- Doctrines prevailing in the *Golaknath* era (1967–1972). -/
def doctrines1967 : List Doctrine := [golaknath.doctrine]

/-- Controlling doctrines in force from *Kesavananda Bharati* (1973) through 2026 (excluding overruled benches). -/
def doctrinesCurrent : List Doctrine :=
  (allHoldings.filter (fun h => !h.overruled)).map (·.doctrine)

end BasicStructure.Holdings
