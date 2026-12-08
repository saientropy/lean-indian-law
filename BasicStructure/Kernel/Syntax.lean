/-!
# The Constitutional Vocabulary of India

Every structural provision of the Constitution of India from 26 January 1950 through the 106th Amendment (2023),
together with the Supreme Court of India's constitutional doctrines from *Shankari Prasad* (1951) through
*Kesavananda Bharati* (1973), *Minerva Mills* (1980), *I.R. Coelho* (2007), *NJAC* (2015), *Puttaswamy* (2017),
and *Electoral Bonds* (2024), is encoded in the algebraic types below.

No clause carries unstructured prose; every predicate on a constitution is a finite computation verifiable directly
by Lean 4's kernel.
-/

namespace BasicStructure

/-- A division of the Indian constitutional order: the Preamble, a numbered Part (I–XXII), a Schedule (I–XII),
a Constitutional Amendment Act, or a Parliamentary statute. -/
inductive Part where
  | preamble
  | part (n : Nat)
  | schedule (n : Nat)
  | amendment (n : Nat)
  | statute (year : Nat)
  deriving DecidableEq, Repr

/-- Exact location of a provision in the Constitution of India.
For example, Article 368(2) is `⟨.part 20, 368, "", 2, 0⟩`, Article 21A is `⟨.part 3, 21, "A", 0, 0⟩`,
and Tenth Schedule Paragraph 2(1) is `⟨.schedule 10, 2, "", 1, 0⟩`. -/
structure Loc where
  part : Part
  art : Nat
  suffix : String := ""
  cl : Nat := 0
  sub : Nat := 0
  deriving DecidableEq, Repr

/-- Constitutional organs, offices, federating units, and right-holders in the Republic of India. -/
inductive Actor where
  | lokSabha            -- House of the People (Art. 81)
  | rajyaSabha          -- Council of States (Art. 80)
  | parliament          -- Parliament of India: President + both Houses (Art. 79)
  | president           -- President of India (Art. 52)
  | vicePresident       -- Vice-President of India / Chairman of Rajya Sabha (Art. 63, 64)
  | primeMinister       -- Prime Minister of India (Art. 75)
  | councilOfMinisters  -- Union Council of Ministers / Cabinet (Art. 74, Art. 352(3))
  | supremeCourt        -- Supreme Court of India (Art. 124)
  | highCourts          -- High Courts for the States (Art. 214, Art. 226)
  | chiefJustice        -- Chief Justice of India (Art. 124)
  | speaker             -- Speaker of the Lok Sabha (Art. 93; Tenth Schedule Para 6)
  | governors           -- Governors of States (Art. 153)
  | stateLegislatures   -- Legislatures of the States (Art. 168; Art. 368(2) proviso)
  | electionCommission  -- Election Commission of India (Art. 324)
  | cag                 -- Comptroller and Auditor-General of India (Art. 148)
  | citizens            -- Citizens of India (Art. 15, 16, 19, 326)
  | persons             -- All persons (Art. 14, 20, 21, 25)
  | states              -- The States of the Union (Art. 1, Schedule VII)
  | people              -- "We, the People of India" (Preamble, adult suffrage electors)
  | partyWhip           -- Political party whip under the Tenth Schedule
  | other
  deriving DecidableEq, Repr

/-- The denominator over which a voting fraction is computed. -/
inductive Base where
  | totalMembership     -- Total membership of the House (Art. 368(2) first prong)
  | presentAndVoting    -- Members present and voting (Art. 368(2) second prong, Art. 100(1))
  | states              -- Total States of the Union (Art. 368(2) proviso)
  | cabinet             -- Union Cabinet (Art. 352(3))
  | unstated
  deriving DecidableEq, Repr

/-- A voting threshold required at one stage of a constitutional procedure.
India's Article 368(2) uniquely combines TWO simultaneous thresholds (`double`):
1. A strict majority (`> 1/2`) of the **total membership** of the House, AND
2. Not less than **two-thirds** (`≥ 2/3`) of the members **present and voting**. -/
inductive Quota where
  | single (num den : Nat) (strict : Bool := false) (base : Base := .totalMembership)
  | double (totalNum totalDen : Nat) (totalStrict : Bool)
           (presNum presDen : Nat) (presStrict : Bool)
  deriving DecidableEq, Repr

namespace Quota

/-- Strict majority (`> 1/2`) of total membership. -/
def majorityTotal : Quota := .single 1 2 true .totalMembership

/-- Simple majority (`> 1/2`) of members present and voting (Art. 100(1)). -/
def simplePresent : Quota := .single 1 2 true .presentAndVoting

/-- One-tenth (`≥ 1/10`) of total membership: Parliamentary quorum under Art. 100(3). -/
def oneTenth : Quota := .single 1 10 false .totalMembership

/-- Two-thirds (`≥ 2/3`) of members present and voting only (the US Article V rule). -/
def twoThirdsPresent : Quota := .single 2 3 false .presentAndVoting

/-- Two-thirds (`≥ 2/3`) of total membership (Art. 61 impeachment of the President). -/
def twoThirdsTotal : Quota := .single 2 3 false .totalMembership

/-- Not less than one-half (`≥ 1/2`) of the States (literal wording of Art. 368(2) proviso). -/
def halfStates : Quota := .single 1 2 false .states

/-- Strict majority (`> 1/2`) of the States (for comparative analysis against `halfStates`). -/
def majorityStates : Quota := .single 1 2 true .states

/-- India's Article 368(2) special-majority double requirement:
strict majority (`> 1/2`) of total membership AND at least two-thirds (`≥ 2/3`) of members present and voting. -/
def specialArt368 : Quota := .double 1 2 true 2 3 false

/-- Unanimity / single office-holder acting (e.g., Presidential assent, sole actor). -/
def all : Quota := .single 1 1 false .totalMembership

end Quota

/-- What an actor does at one stage of a constitutional procedure. -/
inductive Role where
  | propose
  | pass
  | ratify
  | assent              -- Presidential assent (discretionary in literal 1950 text)
  | mandatoryAssent     -- Presidential assent made mandatory by 24th Amendment (1971): "who shall give his assent"
  | advise
  | writtenAdvice       -- Written Cabinet decision required by 44th Amendment (Art. 352(3))
  | review
  | elect
  | appoint
  | impeach
  | disqualify
  | act
  deriving DecidableEq, Repr

/-- One stage of a procedure: an actor performing a role by a specified quota. -/
structure Stage where
  actor : Actor
  role : Role
  quota : Quota
  deriving DecidableEq, Repr

/-- A route is a sequence of stages that must all succeed; a procedure is a list of alternative routes. -/
abbrev Route := List Stage
abbrev Proc := List Route

/-- Constitutional powers granted by the Constitution of India. -/
inductive Power where
  | legislate           -- Union legislative power (Art. 79, 107, 246 List I)
  | execute             -- Union executive power (Art. 53, 73, 74)
  | judge               -- Judicial power (Art. 124, 131, 136, 141, 214)
  | amend               -- Constituent power to amend the Constitution (Art. 368)
  | judicialReview      -- Constitutional writ & review jurisdiction (Art. 13, 32, 226)
  | stateLegislate      -- State legislative power (Art. 168, 246(3) List II)
  | proclaimEmergency   -- Proclamation of National Emergency (Art. 352)
  | suspendRights       -- Suspension of Part III enforcement during Emergency (Art. 359)
  | conductElections    -- Superintendence, direction, and control of elections (Art. 324)
  | audit               -- Public accounts audit (Art. 148)
  | appointJudges       -- Appointment of Supreme Court & High Court judges (Art. 124, 217)
  | impeachPresident    -- Impeachment of the President (Art. 61)
  | disqualifyDefectors -- Tenth Schedule anti-defection adjudication
  | dissolveHouse       -- Dissolution of Lok Sabha (Art. 85)
  | moneyBill           -- Money Bill exclusive Lok Sabha passage (Art. 109–110)
  | ordinance           -- Presidential Ordinance-making power (Art. 123)
  | pardon              -- Presidential pardoning power (Art. 72)
  | presidentRule       -- Failure of constitutional machinery in States (Art. 356)
  | admitStates         -- Admission / reorganization of States (Art. 2–3)
  | other
  deriving DecidableEq, Repr

/-- Seat allocation rule for a constitutional body or office. -/
inductive Seats where
  | one
  | fixed (n : Nat)
  | byStateAllocation   -- Fourth Schedule State-wise allocation in Rajya Sabha (Art. 80)
  | apportioned         -- Territorial constituencies apportioned by population (Art. 81)
  | unstated
  deriving DecidableEq, Repr

/-- How holders of a constitutional office are chosen. -/
inductive Selection where
  | electedBy (a : Actor)
  | appointedBy (a : Actor) (advice : Option Actor)
  | chosenBy (a : Actor)
  | exOfficio (a : Actor)
  | unstated
  deriving DecidableEq, Repr

/-- Term of office or institutional duration. -/
inductive Term where
  | years (n : Nat)
  | permanentBody       -- Rajya Sabha: not subject to dissolution, 1/3 retire every 2 years (Art. 83(1))
  | goodBehaviour       -- Judges until retirement age, removable only by parliamentary address (Art. 124(4))
  | life
  | atPleasure
  | unstated
  deriving DecidableEq, Repr

/-- A constitutional office or institution. -/
structure Office where
  actor : Actor
  seats : Seats
  selection : Selection
  term : Term
  deriving DecidableEq, Repr

/-- Constitutional restrictions and Fundamental Rights protections. -/
inductive Restriction where
  | denyEquality                -- Art. 14: equality before law
  | discriminateReligion        -- Art. 15: prohibition of discrimination on religion/race/caste/sex/place of birth
  | abridgeSpeech               -- Art. 19(1)(a): freedom of speech and expression
  | abridgeAssembly             -- Art. 19(1)(b): peaceful assembly
  | abridgeAssociation          -- Art. 19(1)(c): associations/unions
  | abridgeMovement             -- Art. 19(1)(d)-(e): movement and residence
  | exPostFacto                 -- Art. 20(1): protection against ex post facto criminal laws
  | doubleJeopardy              -- Art. 20(2): protection against double jeopardy
  | selfIncrimination           -- Art. 20(3): protection against self-incrimination
  | depriveLifeLiberty          -- Art. 21: protection of life and personal liberty (habeas corpus)
  | arbitraryDetention          -- Art. 22: safeguards against arrest and detention
  | forcedLabour                -- Art. 23: prohibition of traffic in human beings and forced labour
  | abridgeReligion             -- Art. 25: freedom of conscience and religion
  | abridgeMinorityRights       -- Art. 29–30: cultural and educational rights of minorities
  | depriveProperty             -- Original Art. 19(1)(f) & Art. 31 (omitted by 44th Amendment, 1978)
  | abridgeConstitutionalRemedies -- Art. 32: right to move Supreme Court for enforcement of Part III
  | denyAdultSuffrage           -- Art. 326: universal adult suffrage
  | barJudicialReview           -- Ousting Supreme Court / High Court review of amendments
  | suspendArt20Art21           -- Suspending Art. 20 or Art. 21 during Emergency
  | other
  deriving DecidableEq, Repr

/-- The eight core pillars of India's Basic Structure Doctrine established in *Kesavananda Bharati* (1973),
*Indira Nehru Gandhi v. Raj Narain* (1975), *Minerva Mills* (1980), *S.R. Bommai* (1994),
*L. Chandra Kumar* (1997), and *NJAC* (2015). -/
inductive BasicFeature where
  | constitutionalSupremacy     -- Supremacy of the Constitution & limited amending power (*Minerva Mills*)
  | republicanDemocracy         -- Parliamentary democracy, elected Lok Sabha, no life/self-chosen ruler
  | separationOfPowers          -- No single actor is sovereign; legislature, executive, judiciary distinct
  | judicialReview              -- Independent SC (Art. 32/136) & HCs (Art. 226); no Art. 368(4) ouster
  | federalism                  -- States, State Legislatures (List II), Rajya Sabha State representation
  | secularism                  -- Freedom of religion (Art. 25) & bar on religious discrimination (Art. 15)
  | freeAndFairElections        -- Independent Election Commission (Art. 324) & adult suffrage (Art. 326)
  | ruleOfLaw                   -- Equality before law (Art. 14) & life and personal liberty (Art. 21)
  deriving DecidableEq, Repr

/-- What an explicit constitutional entrenchment protects. -/
inductive Guard where
  | clauses (ls : List Loc)     -- Clauses at these locations may not be altered without waiver
  | art368Ratification          -- Art. 368(2) proviso (e): changing Art. 368 requires State ratification
  | stateRepresentation         -- Art. 368(2) proviso (d): representation of States in Parliament (Rajya Sabha)
  | partIIIRights               -- Art. 13(2) (under *Golaknath*): Part III Fundamental Rights
  | basicFeature (f : BasicFeature)
  deriving DecidableEq, Repr

/-- An explicit limit on constitutional amendment.
If `before = some y`, it binds only before year `y`.
If `waiver = some a`, satisfaction by actor `a` (e.g., `.stateLegislatures` ratification) lifts it. -/
structure Entrenchment where
  guard : Guard
  before : Option Nat := none
  waiver : Option Actor := none
  deriving DecidableEq, Repr

/-- Grounds for proclaiming a National Emergency under Article 352(1). -/
inductive EmergencyGround where
  | war
  | externalAggression
  | internalDisturbance         -- Original 1950 text (invoked on 25 June 1975); removed by 44th Amendment (1978)
  | armedRebellion              -- Substituted by 44th Amendment (1978)
  deriving DecidableEq, Repr

/-- The constitutional rules governing Part XVIII Emergency Proclamations (Art. 352 & Art. 359). -/
structure EmergencyRegime where
  grounds : List EmergencyGround
  requiresWrittenCabinet : Bool
  approvalQuota : Quota
  nonSuspendableRights : List Restriction
  deriving DecidableEq, Repr

/-- The Tenth Schedule Anti-Defection regime (added by 52nd Amendment, 1985; amended by 91st Amendment, 2003). -/
structure AntiDefectionRule where
  bindsWhip : Bool
  mergerThreshold : Quota       -- Para 4: 2/3 of legislature party required for merger exemption
  adjudicator : Actor           -- Para 6: Speaker / Chairman
  judicialReviewBarred : Bool   -- Para 7 barred review until struck down in *Kihoto Hollohan* (1992)
  deriving DecidableEq, Repr

/-- Constitutional doctrines settled by landmark decisions of the Supreme Court of India. -/
inductive Doctrine where
  | amendmentNotLawArt13                -- *Shankari Prasad* (1951), *Sajjan Singh* (1965)
  | amendmentIsLawArt13                 -- *I.C. Golaknath* (1967)
  | basicStructureLimit                 -- *Kesavananda Bharati* (1973) (13-judge bench, 7–6)
  | freeAndFairElectionsBasic           -- *Indira Nehru Gandhi v. Raj Narain* (1975)
  | emergencySuspendsHabeasCorpus       -- *ADM Jabalpur* (1976) (4–1; later overruled by *Puttaswamy* 2017)
  | limitedAmendingPowerBasic           -- *Minerva Mills* (1980) (struck down Art. 368(4)–(5))
  | tenthScheduleReviewable             -- *Kihoto Hollohan* (1992) (struck down 10th Schedule Para 7)
  | secularismFederalismBasic           -- *S.R. Bommai* (1994)
  | judicialReviewArt32Art226Basic      -- *L. Chandra Kumar* (1997)
  | ninthScheduleBasicStructureTest     -- *I.R. Coelho* (2007)
  | judicialIndependenceBasic           -- *SCAORA v. Union of India (NJAC)* (2015)
  | privacyAndAdmJabalpurOverruled      -- *K.S. Puttaswamy* (2017) (9-judge bench, unanimous)
  | electoralTransparencyBasic          -- *Association for Democratic Reforms (Electoral Bonds)* (2024)
  | other
  deriving DecidableEq, Repr

/-- A constitutional provision encoded as pure data. -/
inductive Provision where
  | grant (p : Power) (proc : Proc)
  | office (o : Office)
  | removal (a : Actor) (proc : Proc)
  | quorum (a : Actor) (q : Quota)
  | limit (on : Actor) (r : Restriction)
  | right (holder : Actor) (r : Restriction)
  | entrench (e : Entrenchment)
  | emergency (er : EmergencyRegime)
  | antiDefection (ad : AntiDefectionRule)
  | art13ExemptsArt368                  -- Art. 13(4) & Art. 368(3) (24th Amendment, 1971)
  | barJudicialReview                   -- Art. 368(4) (42nd Amendment, 1976 — struck down in *Minerva Mills*)
  | unlimitedConstituentPower           -- Art. 368(5) (42nd Amendment, 1976 — struck down in *Minerva Mills*)
  | repeal (l : Loc)
  deriving DecidableEq, Repr

/-- A located provision in a constitution. -/
structure Clause where
  loc : Loc
  prov : Provision
  deriving DecidableEq, Repr

/-- A constitution is the list of all clauses in force. -/
abbrev Rules := List Clause

/-- Canonical location of the Article 368(2) amending-power grant. -/
def art368Loc : Loc := ⟨.part 20, 368, "", 2, 0⟩

end BasicStructure
