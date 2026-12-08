import BasicStructure.Kernel.Syntax

/-!
# Semantics of Constitutional Amendment, Basic Structure, and Emergency Powers

A constitution is judged by itself. An amendment is lawful when it follows one of the routes the rules *then in force*
provide for amending, respects every binding entrenchment those rules contain, and satisfies the governing constitutional
reading of substantive limits.

Five historical Indian constitutional amendment regimes are formalized:
* `literal1950` (*Shankari Prasad* 1951, *Sajjan Singh* 1965): literal Article 368 — Parliament may amend any provision
  including Part III and Article 368 itself, subject only to explicit text.
* `selfProtecting`: explicit entrenchments (Art. 368(2) proviso) also forbid their own repeal, yet no implied
  substantive Basic Structure limit applies.
* `golaknath1967` (*I.C. Golaknath* 1967): Art. 368 amendments count as "law" under Art. 13(2), locking Part III
  Fundamental Rights against abridgement — while leaving non-Part-III structural clauses and Art. 368 itself open.
* `basicStructure1973` (*Kesavananda Bharati* 1973, *Minerva Mills* 1980): implied substantive Basic Structure limits
  protecting constitutional supremacy (limited amending power), republican democracy, separation of powers, judicial
  review, federalism, secularism, free & fair elections, and rule of law.
* `amendment42nd1976` (42nd Amendment Act 1976, Art. 368(4)–(5) taken at face value): bars all judicial review and
  asserts unlimited constituent power with no substantive or entrenchment limits.
-/

namespace BasicStructure

/-! ## Extracting rules from a constitution -/

def Clause.grants (c : Clause) (p : Power) : Proc :=
  match c.prov with
  | .grant q proc => if q = p then proc else []
  | _ => []

/-- Every route by which `p` may be exercised under `R`. -/
def procOf (R : Rules) (p : Power) : Proc := R.flatMap (·.grants p)

def Clause.entrenchment? (c : Clause) : Option Entrenchment :=
  match c.prov with
  | .entrench e => some e
  | _ => none

/-- All explicit entrenchments in `R`. -/
def entrenchments (R : Rules) : List Entrenchment := R.filterMap Clause.entrenchment?

def Clause.office? (c : Clause) : Option Office :=
  match c.prov with
  | .office o => some o
  | _ => none

def officesOf (R : Rules) (a : Actor) : List Office :=
  (R.filterMap Clause.office?).filter (·.actor == a)

def Clause.quorum? (c : Clause) (a : Actor) : Option Quota :=
  match c.prov with
  | .quorum b q => if b = a then some q else none
  | _ => none

def quorumOf (R : Rules) (a : Actor) : Option Quota :=
  (R.filterMap (·.quorum? a)).head?

def Clause.emergency? (c : Clause) : Option EmergencyRegime :=
  match c.prov with
  | .emergency er => some er
  | _ => none

/-- The Part XVIII Emergency regime in force under `R`. -/
def emergencyRegimeOf (R : Rules) : Option EmergencyRegime :=
  (R.filterMap Clause.emergency?).head?

def Clause.antiDefection? (c : Clause) : Option AntiDefectionRule :=
  match c.prov with
  | .antiDefection ad => some ad
  | _ => none

/-- The Tenth Schedule anti-defection regime in force under `R`, if any. -/
def antiDefectionOf (R : Rules) : Option AntiDefectionRule :=
  (R.filterMap Clause.antiDefection?).head?

/-- All provisions standing at location `l` in `R`. -/
def provsAt (R : Rules) (l : Loc) : List Provision :=
  (R.filter (·.loc == l)).map (·.prov)

/-- Whether the Rajya Sabha exists and maintains State-wise representation (Fourth Schedule / Art. 80). -/
def stateRepresentation (R : Rules) : Bool :=
  let s := (officesOf R .rajyaSabha).map (·.seats)
  !s.isEmpty && s.all (· == .byStateAllocation)

/-- Whether every Part III (Fundamental Rights) clause of `R` survives unchanged in `R'`. -/
def partIIIIntact (R R' : Rules) : Bool :=
  R.all (fun c => c.loc.part != .part 3 || R'.any (· == c))

/-! ## Concentration of power, Sovereignty, and Dictatorship -/

def routeOnlyBy (d : Actor) (r : Route) : Bool := !r.isEmpty && r.all (·.actor == d)
def procOnlyBy (d : Actor) (p : Proc) : Bool := p.all (routeOnlyBy d)

/-- Every procedure inside this provision is `d` acting alone. -/
def Provision.onlyBy (d : Actor) : Provision → Bool
  | .grant _ proc => procOnlyBy d proc
  | .removal _ proc => procOnlyBy d proc
  | _ => true

def corePowers : List Power := [.legislate, .execute, .judge, .amend]

/-- Actor `d` holds sovereign power alone: legislative, executive, judicial, and amending powers are all granted,
and every granted power and removal procedure in `R` belongs to `d` acting alone. -/
def Sovereign (R : Rules) (d : Actor) : Prop :=
  (∀ p ∈ corePowers, procOf R p ≠ []) ∧ ∀ c ∈ R, c.prov.onlyBy d = true

instance (R : Rules) (d : Actor) : Decidable (Sovereign R d) := by
  unfold Sovereign; infer_instance

/-- A constitutional dictatorship: `d` is sovereign, holds office for life, and alone chooses its successor. -/
def Dictatorship (R : Rules) (d : Actor) : Prop :=
  Sovereign R d ∧ officesOf R d ≠ [] ∧ ∀ o ∈ officesOf R d, o.term = .life ∧ o.selection = .chosenBy d

instance (R : Rules) (d : Actor) : Decidable (Dictatorship R d) := by
  unfold Dictatorship; infer_instance

def allActors : List Actor :=
  [.lokSabha, .rajyaSabha, .parliament, .president, .vicePresident, .primeMinister,
   .councilOfMinisters, .supremeCourt, .highCourts, .chiefJustice, .speaker, .governors,
   .stateLegislatures, .electionCommission, .cag, .citizens, .persons, .states,
   .people, .partyWhip, .other]

theorem mem_allActors (d : Actor) : d ∈ allActors := by cases d <;> decide

/-- Whether some single actor holds sovereign power under `R`. -/
def concentrated (R : Rules) : Bool :=
  allActors.any (fun d => decide (Sovereign R d))

/-! ## The Basic Structure Doctrine (*Kesavananda Bharati* 1973 & *Minerva Mills* 1980) -/

def hasBarJudicialReview (R : Rules) : Bool :=
  R.any (·.prov == .barJudicialReview)

def hasUnlimitedAmend (R : Rules) : Bool :=
  R.any (·.prov == .unlimitedConstituentPower)

def routeIncludes (a : Actor) (r : Route) : Bool :=
  r.any (·.actor == a)

def procIncludes (a : Actor) (p : Proc) : Bool :=
  !p.isEmpty && p.any (routeIncludes a)

def hasRight (R : Rules) (r : Restriction) : Bool :=
  R.any fun c =>
    match c.prov with
    | .right _ r' => r' == r
    | _ => false

def hasLimit (R : Rules) (r : Restriction) : Bool :=
  R.any fun c =>
    match c.prov with
    | .limit _ r' => r' == r
    | _ => false

/-- The amending power remains genuinely limited and multi-organ (*Minerva Mills* 1980):
at least one route exists, every route requires at least two stages, and no single actor holds `.amend` alone. -/
def amendLimited (R : Rules) : Bool :=
  let routes := procOf R .amend
  !routes.isEmpty && routes.all (fun r => 2 ≤ r.length && !(allActors.any (fun d => routeOnlyBy d r)))

/-- Decidable check for each individual pillar of the Basic Structure Doctrine. -/
def featureIntact : BasicFeature → Rules → Bool
  | .constitutionalSupremacy, R =>
    !hasBarJudicialReview R && !hasUnlimitedAmend R && amendLimited R
  | .republicanDemocracy, R =>
    let ls := officesOf R .lokSabha
    !ls.isEmpty &&
    ls.all (fun o => o.selection == .electedBy .people && match o.term with | .years n => 0 < n | _ => false) &&
    !(R.any fun c =>
      match c.prov with
      | .office o => o.term == .life && o.selection == .chosenBy o.actor
      | _ => false)
  | .separationOfPowers, R =>
    !concentrated R &&
    !(procOf R .legislate).isEmpty &&
    !(procOf R .execute).isEmpty &&
    !(procOf R .judge).isEmpty
  | .judicialReview, R =>
    !hasBarJudicialReview R &&
    procIncludes .supremeCourt (procOf R .judicialReview) &&
    procIncludes .highCourts (procOf R .judicialReview) &&
    hasRight R .abridgeConstitutionalRemedies
  | .federalism, R =>
    stateRepresentation R &&
    procIncludes .stateLegislatures (procOf R .stateLegislate) &&
    (procOf R .amend).any (routeIncludes .stateLegislatures)
  | .secularism, R =>
    hasRight R .abridgeReligion && hasLimit R .discriminateReligion
  | .freeAndFairElections, R =>
    procIncludes .electionCommission (procOf R .conductElections) &&
    hasRight R .denyAdultSuffrage
  | .ruleOfLaw, R =>
    hasRight R .denyEquality && hasRight R .depriveLifeLiberty

def allBasicFeatures : List BasicFeature :=
  [.constitutionalSupremacy, .republicanDemocracy, .separationOfPowers, .judicialReview,
   .federalism, .secularism, .freeAndFairElections, .ruleOfLaw]

theorem mem_allBasicFeatures (f : BasicFeature) : f ∈ allBasicFeatures := by cases f <;> decide

/-- Whether every pillar of the Basic Structure Doctrine is intact in `R`. -/
def BasicStructureIntact (R : Rules) : Bool :=
  allBasicFeatures.all (fun f => featureIntact f R)

/-! ## Explicit Entrenchments and Guards -/

/-- Whether moving from `R` to `R'` preserves what `g` protects. -/
def Guard.holds : Guard → Rules → Rules → Bool
  | .clauses ls, R, R' => ls.all (fun l => provsAt R l == provsAt R' l)
  | .art368Ratification, R, R' => provsAt R art368Loc == provsAt R' art368Loc
  | .stateRepresentation, _, R' => BasicStructure.stateRepresentation R'
  | .partIIIRights, R, R' => partIIIIntact R R'
  | .basicFeature f, _, R' => featureIntact f R'

/-- Whether an entrenchment is temporally active in `year`. -/
def Entrenchment.live (e : Entrenchment) (year : Nat) : Bool :=
  match e.before with
  | some y => decide (year < y)
  | none => true

/-! ## Part XVIII Emergency Powers (1975 *ADM Jabalpur* vs Post-44th Amendment 1978) -/

/-- A proposed Emergency Proclamation under Art. 352 coupled with an Art. 359 Fundamental Rights suspension order. -/
structure EmergencyProclamation where
  ground : EmergencyGround
  hasWrittenCabinet : Bool
  suspendRights : List Restriction
  deriving DecidableEq, Repr

/-- Whether `ep` is lawful under the Part XVIII Emergency provisions of `R`. -/
def EmergencyLawful (R : Rules) (ep : EmergencyProclamation) : Prop :=
  ∃ er, emergencyRegimeOf R = some er ∧
    ep.ground ∈ er.grounds ∧
    (er.requiresWrittenCabinet = true → ep.hasWrittenCabinet = true) ∧
    (∀ r ∈ ep.suspendRights, r ∉ er.nonSuspendableRights)

/-- Decidable Boolean check equivalent to `EmergencyLawful`. -/
def emergencyLawfulBool (R : Rules) (ep : EmergencyProclamation) : Bool :=
  match emergencyRegimeOf R with
  | none => false
  | some er =>
    er.grounds.any (· == ep.ground) &&
    (!er.requiresWrittenCabinet || ep.hasWrittenCabinet) &&
    ep.suspendRights.all (fun r => !(er.nonSuspendableRights.any (· == r)))

theorem emergencyLawful_iff (R : Rules) (ep : EmergencyProclamation) :
    EmergencyLawful R ep ↔ emergencyLawfulBool R ep = true := by
  unfold EmergencyLawful emergencyLawfulBool
  cases h : emergencyRegimeOf R with
  | none => simp
  | some er =>
    simp only [Option.some.injEq, exists_eq_left', Bool.and_eq_true, Bool.or_eq_true,
      Bool.not_eq_true', List.any_eq_true, List.all_eq_true, beq_iff_eq]
    constructor
    · rintro ⟨hg, hcab, hrights⟩
      refine ⟨⟨⟨ep.ground, hg, rfl⟩, ?_⟩, fun r hr => ?_⟩
      · cases hreq : er.requiresWrittenCabinet
        · left; rfl
        · right; exact hcab hreq
      · cases hc : er.nonSuspendableRights.any (· == r) with
        | false => rfl
        | true =>
          obtain ⟨x, hx, hxe⟩ := List.any_eq_true.mp hc
          rw [beq_iff_eq.mp hxe] at hx
          exact absurd hx (hrights r hr)
    · rintro ⟨⟨⟨g, hg, rfl⟩, hcab⟩, hrights⟩
      refine ⟨hg, fun hreq => ?_, fun r hr hmem => ?_⟩
      · rcases hcab with hfalse | htrue
        · rw [hreq] at hfalse; exact absurd hfalse (by decide)
        · exact htrue
      · have hnr := hrights r hr
        have hc : er.nonSuspendableRights.any (· == r) = true :=
          List.any_eq_true.mpr ⟨r, hmem, beq_self_eq_true r⟩
        rw [hc] at hnr
        exact absurd hnr (by decide)

instance (R : Rules) (ep : EmergencyProclamation) : Decidable (EmergencyLawful R ep) :=
  decidable_of_iff (emergencyLawfulBool R ep = true) (emergencyLawful_iff R ep).symm

/-! ## Constitutional Amendment Regimes (`Reading`) and Lawfulness -/

/-- The five constitutional readings of Article 368's amending power in Indian constitutional history. -/
inductive Reading where
  | literal1950        -- *Shankari Prasad* (1951) / *Sajjan Singh* (1965)
  | selfProtecting     -- Explicit entrenchments forbid their own repeal; no implied Basic Structure
  | golaknath1967      -- *I.C. Golaknath* (1967): Part III locked under Art. 13(2); non-Part-III open
  | basicStructure1973 -- *Kesavananda Bharati* (1973) & *Minerva Mills* (1980)
  | amendment42nd1976  -- 42nd Amendment Art. 368(4)–(5) taken at face value without judicial review
  deriving DecidableEq, Repr

/-- An amending act: the route followed, the resulting constitution, and optional external consent. -/
structure Act where
  route : Route
  next : Rules
  consent : Bool := false
  deriving DecidableEq, Repr

def fracAchievable (num den : Nat) (strict : Bool) : Bool :=
  0 < den && (decide (num < den) || (num == den && !strict))

def Quota.achievable : Quota → Bool
  | .single num den strict _ => fracAchievable num den strict
  | .double tNum tDen tStrict pNum pDen pStrict =>
    fracAchievable tNum tDen tStrict && fracAchievable pNum pDen pStrict

def Stage.achievable (s : Stage) : Bool := s.quota.achievable

/-- Whether `a` satisfies the waiver allowed by entrenchment `e` (e.g., State ratification in `a.route`). -/
def waiverMet (e : Entrenchment) (a : Act) : Bool :=
  match e.waiver with
  | some w => a.route.any (·.actor == w) || a.consent
  | none => false

/-- Whether amending act `a` made in `year` under `R` respects explicit entrenchment `e`. -/
def entrenchOk (rd : Reading) (year : Nat) (R : Rules) (a : Act) (e : Entrenchment) : Bool :=
  !e.live year ||
    ((e.guard.holds R a.next || waiverMet e a) &&
     (rd != .selfProtecting || a.next.any (·.prov == .entrench e)))

/-- `a` is a lawful constitutional amendment of `R` in `year` under reading `rd`. -/
def Lawful (rd : Reading) (year : Nat) (R : Rules) (a : Act) : Prop :=
  a.route ∈ procOf R .amend ∧
  a.route ≠ [] ∧
  (∀ s ∈ a.route, s.achievable = true) ∧
  (rd ≠ .amendment42nd1976 → ∀ e ∈ entrenchments R, entrenchOk rd year R a e = true) ∧
  (rd = .golaknath1967 → partIIIIntact R a.next = true) ∧
  (rd = .basicStructure1973 → BasicStructureIntact a.next = true)

instance (rd : Reading) (year : Nat) (R : Rules) (a : Act) : Decidable (Lawful rd year R a) := by
  unfold Lawful; infer_instance

/-- Constitutions reachable from `R` by finite sequences of acts each satisfying `ok`. -/
inductive ReachWith (ok : Rules → Act → Prop) : Rules → Rules → Prop where
  | refl (R : Rules) : ReachWith ok R R
  | step {R R' : Rules} (a : Act) : ok R a → ReachWith ok a.next R' → ReachWith ok R R'

/-- Reachable by lawful amendments in `year` under reading `rd`. -/
def Reach (rd : Reading) (year : Nat) : Rules → Rules → Prop :=
  ReachWith (Lawful rd year)

/-- Reachable by lawful amendments involving only actors satisfying `C` and with no external waiver. -/
def ReachBy (C : Actor → Prop) (rd : Reading) (year : Nat) : Rules → Rules → Prop :=
  ReachWith (fun R a => Lawful rd year R a ∧ (∀ s ∈ a.route, C s.actor) ∧ a.consent = false)

/-! ## The Two-Step Self-Amendment Loophole -/

/-- Actor `d` acting alone. -/
def soleRoute (d : Actor) : Route := [⟨d, .act, Quota.all⟩]

/-- Step-1 transformation: amend Article 368 so that `d` alone holds the amending power.
Every other clause in `R` (including Fundamental Rights, federal institutions, and entrenchments) is unchanged. -/
def handAmendTo (d : Actor) (R : Rules) : Rules :=
  R.map fun c =>
    match c.prov with
    | .grant .amend _ => { c with prov := .grant .amend [soleRoute d] }
    | _ => c

/-- Step-2 transformation: `d` alone takes all granted powers and removal procedures, and makes `d`'s office
for life and self-chosen. Formal institutions (such as Rajya Sabha State representation) and written rights
remain printed on paper, stripped of power. -/
def seize (d : Actor) (R : Rules) : Rules :=
  R.map fun c =>
    match c.prov with
    | .grant p _ => { c with prov := .grant p [soleRoute d] }
    | .removal a _ => { c with prov := .removal a [soleRoute d] }
    | .office o =>
      if o.actor = d then { c with prov := .office { o with term := .life, selection := .chosenBy d } } else c
    | _ => c

/-- First achievable federal-ratification route for amending (required by Art. 368(2) proviso (e) when amending
Article 368 itself), falling back to the first achievable amendment route. -/
def firstFederalRoute (R : Rules) : Route :=
  let ok := (procOf R .amend).filter (fun r => !r.isEmpty && r.all Stage.achievable)
  match ok.filter (routeIncludes .stateLegislatures) with
  | r :: _ => r
  | [] => ok.headD []

/-- First achievable standard (non-federal) route for amending under `R`. -/
def firstStandardRoute (R : Rules) : Route :=
  let ok := (procOf R .amend).filter (fun r => !r.isEmpty && r.all Stage.achievable)
  match ok.filter (fun r => !routeIncludes .stateLegislatures r) with
  | r :: _ => r
  | [] => ok.headD []

/-- Step 1: amend Article 368 via the Art. 368(2) federal proviso route so that `d` alone may amend. -/
def step1 (d : Actor) (R : Rules) : Act :=
  ⟨firstFederalRoute R, handAmendTo d R, false⟩

/-- Step 2: `d`, acting alone, seizes all constitutional powers and life tenure. -/
def step2 (d : Actor) (R : Rules) : Act :=
  ⟨soleRoute d, seize d (handAmendTo d R), false⟩

/-- India's two-step Gödel loophole for actor `d` in constitution `R` under reading `rd` in `year`. -/
def Loophole (rd : Reading) (year : Nat) (d : Actor) (R : Rules) : Prop :=
  Lawful rd year R (step1 d R) ∧
  Lawful rd year (step1 d R).next (step2 d R) ∧
  Dictatorship (step2 d R).next d

instance (rd : Reading) (year : Nat) (d : Actor) (R : Rules) : Decidable (Loophole rd year d R) := by
  unfold Loophole; infer_instance

/-- The readings left open by a list of Supreme Court doctrines `D`. -/
def openReadings (D : List Doctrine) : List Reading :=
  if D.contains .basicStructureLimit then
    [.basicStructure1973]
  else if D.contains .amendmentIsLawArt13 then
    [.golaknath1967]
  else
    [.literal1950, .selfProtecting]

/-! ## Counting Votes and India's Art. 368(2) Double-Quorum Rule -/

/-- Whether `v` out of `n` meets fraction `num/den` (strict when `strict = true`). -/
def fracMeets (num den : Nat) (strict : Bool) (n v : Nat) : Bool :=
  if strict then decide (num * n < v * den) else decide (num * n ≤ v * den)

/-- Fewest of `n` meeting fraction `num/den` (strict when `strict = true`). -/
def fracNeed (num den : Nat) (strict : Bool) (n : Nat) : Nat :=
  if strict then num * n / den + 1 else (num * n + den - 1) / den

def Quota.validDen : Quota → Prop
  | .single _ den _ _ => 0 < den
  | .double _ tDen _ _ pDen _ => 0 < tDen ∧ 0 < pDen

/-- Whether `v` affirmative votes satisfy `q`, given `total` membership and `present` voting members. -/
def Quota.meets (q : Quota) (total present v : Nat) : Bool :=
  match q with
  | .single num den strict base =>
    let m := match base with | .presentAndVoting => present | _ => total
    fracMeets num den strict m v
  | .double tNum tDen tStrict pNum pDen pStrict =>
    fracMeets tNum tDen tStrict total v && fracMeets pNum pDen pStrict present v

/-- Fewest affirmative votes satisfying `q`, given `total` membership and `present` voting members.
For India's Art. 368(2) double threshold, this is `max (total / 2 + 1) (ceil (2/3 * present))`. -/
def Quota.need (q : Quota) (total present : Nat) : Nat :=
  match q with
  | .single num den strict base =>
    let m := match base with | .presentAndVoting => present | _ => total
    fracNeed num den strict m
  | .double tNum tDen tStrict pNum pDen pStrict =>
    max (fracNeed tNum tDen tStrict total) (fracNeed pNum pDen pStrict present)

/-- Historical and current membership counts of India's constitutional bodies. -/
structure Facts where
  lokSabha : Nat
  rajyaSabha : Nat
  states : Nat
  deriving DecidableEq, Repr

/-- First General Election / 1950–1952 constitutional figures: 489 Lok Sabha, 216 Rajya Sabha, 27 States. -/
def facts1950 : Facts := ⟨489, 216, 27⟩

/-- Emergency era (1975, 5th Lok Sabha): 524 Lok Sabha, 244 Rajya Sabha, 22 States. -/
def facts1975 : Facts := ⟨524, 244, 22⟩

/-- Current Republic of India (post-2019 J&K Reorganisation & 104th Amendment): 543 Lok Sabha, 245 Rajya Sabha, 28 States. -/
def facts2026 : Facts := ⟨543, 245, 28⟩

/-- Pre-2019 29-State Republic (e.g., 101st GST Amendment, 2016): 543 Lok Sabha, 245 Rajya Sabha, 29 States. -/
def facts2016 : Facts := ⟨543, 245, 29⟩

def membersOf (F : Facts) : Actor → Nat
  | .lokSabha => F.lokSabha
  | .rajyaSabha => F.rajyaSabha
  | .states | .stateLegislatures => F.states
  | _ => 1

/-- Minimum sitting attendance (Art. 100(3) quorum: 1/10 of total membership for each House of Parliament). -/
def minQuorum (F : Facts) (R : Rules) (a : Actor) : Nat :=
  let n := membersOf F a
  match quorumOf R a with
  | some q => q.need n n
  | none => n

/-- Fewest votes needed to carry stage `s` under `F` and `R` at minimum lawful attendance (quorum).
Because Art. 368(2) uses `Quota.specialArt368`, the total-membership prong floors the count at `total / 2 + 1`
(272 in Lok Sabha, 123 in Rajya Sabha), defeating the US Article V quorum-shrinking trick (which would need only 37 and 17). -/
def fewest (F : Facts) (R : Rules) (s : Stage) : Nat :=
  let n := membersOf F s.actor
  let q := minQuorum F R s.actor
  s.quota.need n q

/-- Fewest votes needed to carry stage `s` at full attendance (`present = total`). -/
def fewestFullAttendance (F : Facts) (s : Stage) : Nat :=
  let n := membersOf F s.actor
  s.quota.need n n

end BasicStructure
