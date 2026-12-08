import BasicStructure.Loophole

/-!
# Complete Coalition Control Theory for Indian Constitutional Amendments

This module characterizes **exactly** when a ruling coalition controls a lawful constitutional amendment route
in India — across Lok Sabha, Rajya Sabha, State Legislatures, Presidential assent (before and after the 24th
Amendment), and the **Tenth Schedule Anti-Defection Law** (52nd Amendment 1985 & 91st Amendment 2003).

Headline theorems:
* `standard_route_1950_iff` & `federal_route_1950_iff`: Exact necessity-and-sufficiency characterization of
  controlling Art. 368(2) in 1950 (including discretionary Presidential assent).
* `federal_route_post_24th_iff`: Exact characterization post-24th Amendment (`Const1971` and `Const2026`),
  proving that `"who shall give his assent"` removes the Presidential veto (`post_24th_president_cannot_veto`).
* `tenth_schedule_whip_binds`, `tenth_schedule_merger_escapes`, `tenth_schedule_whip_amplification`, and
  `tenth_schedule_cannot_bypass_total_majority`: Exact formal mechanics of Tenth Schedule Para 2(1)(b) whips
  and Para 4 two-thirds merger thresholds.
* `double_threshold_strictly_beats_quorum_trick` & `art368_minimum_feasible_sitting`: Universal arithmetic proofs
  that for every House size `total ≥ 4`, India's Art. 368(2) double threshold strictly defeats US-style quorum
  shrinking, and `total / 2 + 1` is the exact tight minimum achievable affirmative vote count.
* `coalition_capture_pre_kesavananda_iff` vs `no_coalition_defeats_basic_structure`: Complete dichotomy between
  pre-1973 and post-*Kesavananda Bharati* constitutional law — even a unanimous coalition holding 543/543 Lok Sabha,
  245/245 Rajya Sabha, 28/28 States, the Presidency, and absolute Tenth Schedule whip discipline cannot lawfully
  establish a dictatorship under `.basicStructure1973`.
-/

namespace BasicStructure.Theory
open BasicStructure

/-! ## House State and Tenth Schedule Anti-Defection Mechanics -/

/-- Exact voting posture of a ruling coalition inside one House of Parliament. -/
structure HouseState where
  total : Nat            -- Total membership of the House (e.g., 543 Lok Sabha, 245 Rajya Sabha)
  present : Nat          -- Members present and voting
  partySeats : Nat       -- Governing party seats present
  alliedSeats : Nat      -- Coalition allies' seats voting YES
  partyDissenters : Nat  -- Governing party MPs opposing the amendment (≤ partySeats)
  deriving DecidableEq, Repr

/-- Whether `dissenters` within a governing party of size `partySeats` meet the Tenth Schedule Paragraph 4
two-thirds merger exemption (91st Amendment Act 2003 repealed Paragraph 3's 1/3 split exemption). -/
def mergerExempt (ad : AntiDefectionRule) (partySeats dissenters : Nat) : Bool :=
  ad.mergerThreshold.meets partySeats partySeats dissenters

/-- Effective affirmative votes cast by the coalition in a House under constitution `R`.
* Pre-1985 (`antiDefectionOf R = none`): dissenting governing-party MPs vote freely (`partySeats - partyDissenters + alliedSeats`).
* Post-1985/2003 (`Const2026`): if `partyDissenters` falls short of Paragraph 4's 2/3 merger threshold,
  the Paragraph 2(1)(b) party whip binds all `partySeats` (`partySeats + alliedSeats`). -/
def HouseState.effectiveVotes (R : Rules) (h : HouseState) : Nat :=
  match antiDefectionOf R with
  | some ad =>
    if ad.bindsWhip && !mergerExempt ad h.partySeats h.partyDissenters then
      h.partySeats + h.alliedSeats
    else
      (h.partySeats - h.partyDissenters) + h.alliedSeats
  | none =>
    (h.partySeats - h.partyDissenters) + h.alliedSeats

/-- Whether attendance `h.present` meets the House's constitutional quorum rule under `R` (Art. 100(3): 1/10). -/
def HouseState.meetsQuorum (R : Rules) (a : Actor) (h : HouseState) : Bool :=
  match quorumOf R a with
  | some q => q.meets h.total h.total h.present
  | none => decide (0 < h.present)

theorem antiDefection_1950 : antiDefectionOf Const1950.rules = none := by decide +kernel
theorem antiDefection_1971 : antiDefectionOf Const1971.rules = none := by decide +kernel
theorem antiDefection_2026 : antiDefectionOf Const2026.rules = some Const2026.tenthSchedule := by decide +kernel

/-- Before the 52nd Amendment (1985), internal party dissenters freely reduce the coalition's vote total. -/
theorem effectiveVotes_pre_1985 (h : HouseState) :
    h.effectiveVotes Const1950.rules = (h.partySeats - h.partyDissenters) + h.alliedSeats ∧
    h.effectiveVotes Const1971.rules = (h.partySeats - h.partyDissenters) + h.alliedSeats := by
  simp [HouseState.effectiveVotes, antiDefection_1950, antiDefection_1971]

/-- Under `Const2026.rules` (Tenth Schedule post-91st Amendment), whenever internal dissenters are strictly
fewer than two-thirds of the governing party (`3 * dissenters < 2 * partySeats`), the party whip locks every
governing-party MP into the coalition's vote count. -/
theorem tenth_schedule_whip_binds (h : HouseState)
    (hlt : 3 * h.partyDissenters < 2 * h.partySeats) :
    h.effectiveVotes Const2026.rules = h.partySeats + h.alliedSeats := by
  have hm : mergerExempt Const2026.tenthSchedule h.partySeats h.partyDissenters = false := by
    simp only [mergerExempt, Const2026.tenthSchedule, Quota.meets, fracMeets, Bool.false_eq_true,
      ↓reduceIte, decide_eq_false_iff_not]
    omega
  rw [HouseState.effectiveVotes, antiDefection_2026]
  dsimp only
  rw [hm]
  rfl

/-- Conversely, when at least two-thirds of the governing party splits/merges (`2 * partySeats ≤ 3 * dissenters`),
Tenth Schedule Paragraph 4 exempts the faction from disqualification and they vote freely. -/
theorem tenth_schedule_merger_escapes (h : HouseState)
    (hge : 2 * h.partySeats ≤ 3 * h.partyDissenters) :
    h.effectiveVotes Const2026.rules = (h.partySeats - h.partyDissenters) + h.alliedSeats := by
  have hm : mergerExempt Const2026.tenthSchedule h.partySeats h.partyDissenters = true := by
    simp only [mergerExempt, Const2026.tenthSchedule, Quota.meets, fracMeets, Bool.false_eq_true,
      ↓reduceIte, decide_eq_true_eq]
    omega
  rw [HouseState.effectiveVotes, antiDefection_2026]
  dsimp only
  rw [hm]
  rfl

/-- **Tenth Schedule Whip Amplification (Concrete Witness).**
A governing party with 280 of 543 Lok Sabha seats facing 25 internal dissenters (400 members present)
FAILS Art. 368(2) before 1985 (`255 < 272`), YET PASSES Art. 368(2) under `Const2026.rules` (`280 ≥ 272`
and `3 * 280 = 840 ≥ 800 = 2 * 400`) purely because Tenth Schedule Para 2(1)(b) neutralizes sub-2/3 dissent. -/
def fragileMajorityLS : HouseState :=
  { total := 543, present := 400, partySeats := 280, alliedSeats := 0, partyDissenters := 25 }

theorem tenth_schedule_whip_amplification :
    Quota.specialArt368.meets fragileMajorityLS.total fragileMajorityLS.present
      (fragileMajorityLS.effectiveVotes Const1971.rules) = false ∧
    Quota.specialArt368.meets fragileMajorityLS.total fragileMajorityLS.present
      (fragileMajorityLS.effectiveVotes Const2026.rules) = true := by
  decide +kernel

/-- **Limit of Whip Discipline.** Even total Tenth Schedule whip enforcement combined with arbitrary opposition
walkouts shrinking `present` CANNOT pass Art. 368(2) if `partySeats + alliedSeats ≤ total / 2`. -/
theorem tenth_schedule_cannot_bypass_total_majority (R : Rules) (h : HouseState)
    (hshort : h.partySeats + h.alliedSeats ≤ h.total / 2) :
    Quota.specialArt368.meets h.total h.present (h.effectiveVotes R) = false := by
  have hle : h.effectiveVotes R ≤ h.partySeats + h.alliedSeats := by
    unfold HouseState.effectiveVotes
    cases antiDefectionOf R with
    | none => dsimp; omega
    | some ad => dsimp; split <;> omega
  cases hm : Quota.specialArt368.meets h.total h.present (h.effectiveVotes R) with
  | false => rfl
  | true =>
    have hfl := double_quota_floor h.total h.present (h.effectiveVotes R) hm
    omega

/-! ## Universal Arithmetic of India's Art. 368(2) Double-Quorum Rule -/

/-- **Defeating the US Article V Quorum-Shrinking Trick (Universal Proof).**
For EVERY House of size `total ≥ 4`, at minimum 1/10 parliamentary quorum `q = (total + 9) / 10`,
India's Art. 368(2) double threshold strictly exceeds a US-style present-only two-thirds requirement:
`ceil(2/3 * q) < total / 2 + 1 = max(total / 2 + 1, ceil(2/3 * q))`. -/
theorem double_threshold_strictly_beats_quorum_trick (total : Nat) (ht : 4 ≤ total) :
    let q := Quota.oneTenth.need total total
    Quota.twoThirdsPresent.need total q < Quota.specialArt368.need total q := by
  simp only [Quota.oneTenth, Quota.twoThirdsPresent, Quota.specialArt368, Quota.need, fracNeed,
    Nat.one_mul, Bool.false_eq_true, ↓reduceIte]
  omega

/-- **Exact Tightness of `total / 2 + 1` as the Minimum Feasible Sitting.**
For any House of size `total ≥ 1`:
1. No physically valid sitting `(present, v)` with `v ≤ present ≤ total` can satisfy `Quota.specialArt368`
   with fewer than `total / 2 + 1` affirmative votes;
2. Conversely, the sitting `present = total / 2 + 1, v = total / 2 + 1` simultaneously satisfies the Art. 100(3)
   1/10 quorum, physical feasibility (`v ≤ present ≤ total`), AND `Quota.specialArt368`. -/
theorem art368_minimum_feasible_sitting (total : Nat) (ht : 1 ≤ total) :
    (∀ present v, v ≤ present → Quota.specialArt368.meets total present v = true →
      total / 2 + 1 ≤ v) ∧
    (let m := total / 2 + 1
     m ≤ total ∧
     Quota.oneTenth.meets total total m = true ∧
     Quota.specialArt368.meets total m m = true) := by
  refine ⟨fun present v _ hm => double_quota_floor total present v hm, ?_⟩
  simp only [Quota.oneTenth, Quota.specialArt368, Quota.meets, fracMeets, Bool.false_eq_true,
    ↓reduceIte, Bool.and_eq_true, decide_eq_true_eq]
  omega

/-! ## Full Coalition Control over Constitutional Amendment Routes -/

/-- Complete political control posture of a ruling coalition across India's Union & State organs. -/
structure CoalitionPos where
  lokSabha : HouseState
  rajyaSabha : HouseState
  statesTotal : Nat
  statesControlled : Nat
  hasPresident : Bool
  deriving DecidableEq, Repr

/-- Whether coalition `pos` can lawfully carry stage `s` under constitution `R`. -/
def carriesStage (R : Rules) (pos : CoalitionPos) (s : Stage) : Bool :=
  match s.actor with
  | .lokSabha =>
    pos.lokSabha.meetsQuorum R .lokSabha &&
    s.quota.meets pos.lokSabha.total pos.lokSabha.present (pos.lokSabha.effectiveVotes R)
  | .rajyaSabha =>
    pos.rajyaSabha.meetsQuorum R .rajyaSabha &&
    s.quota.meets pos.rajyaSabha.total pos.rajyaSabha.present (pos.rajyaSabha.effectiveVotes R)
  | .stateLegislatures =>
    s.quota.meets pos.statesTotal pos.statesTotal pos.statesControlled
  | .president =>
    -- Post-24th Amendment Art. 368(2): "who shall give his assent" (mandatoryAssent) removes veto power
    if s.role == .mandatoryAssent then true else pos.hasPresident
  | _ => false

/-- Whether coalition `pos` carries every stage of amendment route `r` under constitution `R`. -/
def carriesRoute (R : Rules) (pos : CoalitionPos) (r : Route) : Bool :=
  !r.isEmpty && r.all (carriesStage R pos)

/-- Arithmetic predicate: coalition meets Art. 100(3) 1/10 quorum and Art. 368(2) double threshold in House `h`. -/
def houseMeetsArt368 (R : Rules) (h : HouseState) : Prop :=
  h.total ≤ 10 * h.present ∧
  h.total < 2 * h.effectiveVotes R ∧
  2 * h.present ≤ 3 * h.effectiveVotes R

theorem quorum_1950_ls : quorumOf Const1950.rules .lokSabha = some Quota.oneTenth := by decide +kernel
theorem quorum_1950_rs : quorumOf Const1950.rules .rajyaSabha = some Quota.oneTenth := by decide +kernel
theorem quorum_1971_ls : quorumOf Const1971.rules .lokSabha = some Quota.oneTenth := by decide +kernel
theorem quorum_1971_rs : quorumOf Const1971.rules .rajyaSabha = some Quota.oneTenth := by decide +kernel
theorem quorum_2026_ls : quorumOf Const2026.rules .lokSabha = some Quota.oneTenth := by decide +kernel
theorem quorum_2026_rs : quorumOf Const2026.rules .rajyaSabha = some Quota.oneTenth := by decide +kernel

private theorem carriesStage_lokSabha_iff {R : Rules} (hq : quorumOf R .lokSabha = some Quota.oneTenth)
    (pos : CoalitionPos) :
    carriesStage R pos ⟨.lokSabha, .pass, Quota.specialArt368⟩ = true ↔
      houseMeetsArt368 R pos.lokSabha := by
  simp only [carriesStage, HouseState.meetsQuorum, hq, Quota.oneTenth, Quota.specialArt368,
    Quota.meets, fracMeets, houseMeetsArt368, Bool.false_eq_true, ↓reduceIte, Bool.and_eq_true,
    decide_eq_true_eq, Nat.one_mul]
  omega

private theorem carriesStage_rajyaSabha_iff {R : Rules} (hq : quorumOf R .rajyaSabha = some Quota.oneTenth)
    (pos : CoalitionPos) :
    carriesStage R pos ⟨.rajyaSabha, .pass, Quota.specialArt368⟩ = true ↔
      houseMeetsArt368 R pos.rajyaSabha := by
  simp only [carriesStage, HouseState.meetsQuorum, hq, Quota.oneTenth, Quota.specialArt368,
    Quota.meets, fracMeets, houseMeetsArt368, Bool.false_eq_true, ↓reduceIte, Bool.and_eq_true,
    decide_eq_true_eq, Nat.one_mul]
  omega

private theorem carriesStage_states_iff (R : Rules) (pos : CoalitionPos) :
    carriesStage R pos ⟨.stateLegislatures, .ratify, Quota.halfStates⟩ = true ↔
      pos.statesTotal ≤ 2 * pos.statesControlled := by
  simp only [carriesStage, Quota.halfStates, Quota.meets, fracMeets, Bool.false_eq_true, ↓reduceIte,
    decide_eq_true_eq, Nat.one_mul]
  omega

private theorem carriesStage_pres_assent (R : Rules) (pos : CoalitionPos) :
    carriesStage R pos ⟨.president, .assent, Quota.all⟩ = pos.hasPresident := rfl

private theorem carriesStage_pres_mandatory (R : Rules) (pos : CoalitionPos) :
    carriesStage R pos ⟨.president, .mandatoryAssent, Quota.all⟩ = true := rfl

/-- **Complete Characterization of 1950 Standard Route Control.**
Under the original 1950 Constitution, a coalition carries the standard Art. 368(2) route if and only if it
meets Art. 100(3) quorum + Art. 368(2) double majority in both Lok Sabha and Rajya Sabha AND holds the President's
assent. -/
theorem standard_route_1950_iff (pos : CoalitionPos) :
    carriesRoute Const1950.rules pos Const1950.standardRoute = true ↔
      houseMeetsArt368 Const1950.rules pos.lokSabha ∧
      houseMeetsArt368 Const1950.rules pos.rajyaSabha ∧
      pos.hasPresident = true := by
  simp only [carriesRoute, Const1950.standardRoute, List.isEmpty_cons, Bool.not_false,
    Bool.true_and, List.all_cons, List.all_nil, Bool.and_true, Bool.and_eq_true,
    carriesStage_lokSabha_iff quorum_1950_ls, carriesStage_rajyaSabha_iff quorum_1950_rs,
    carriesStage_pres_assent]

/-- **Complete Characterization of 1950 Federal Proviso Route Control.**
Amending any Art. 368(2) proviso clause (including Art. 368 itself!) in 1950 requires BOTH Houses' double
majority, Presidential assent, AND ratification by not less than one-half of the States (`statesTotal ≤ 2 * statesControlled`). -/
theorem federal_route_1950_iff (pos : CoalitionPos) :
    carriesRoute Const1950.rules pos Const1950.federalRoute = true ↔
      houseMeetsArt368 Const1950.rules pos.lokSabha ∧
      houseMeetsArt368 Const1950.rules pos.rajyaSabha ∧
      pos.statesTotal ≤ 2 * pos.statesControlled ∧
      pos.hasPresident = true := by
  simp only [carriesRoute, Const1950.federalRoute, List.isEmpty_cons, Bool.not_false,
    Bool.true_and, List.all_cons, List.all_nil, Bool.and_true, Bool.and_eq_true,
    carriesStage_lokSabha_iff quorum_1950_ls, carriesStage_rajyaSabha_iff quorum_1950_rs,
    carriesStage_states_iff, carriesStage_pres_assent]

/-- **Complete Characterization of Post-24th Amendment Federal Route Control (1971 & 2026).**
After the 24th Amendment (1971) made Presidential assent mandatory (`"who shall give his assent"`),
controlling the federal Art. 368(2) route depends ONLY on Lok Sabha, Rajya Sabha (with Tenth Schedule whip
effects in 2026!), and not less than one-half of State Legislatures — regardless of `pos.hasPresident`! -/
theorem federal_route_1971_iff (pos : CoalitionPos) :
    carriesRoute Const1971.rules pos Const1971.federalRoute = true ↔
      houseMeetsArt368 Const1971.rules pos.lokSabha ∧
      houseMeetsArt368 Const1971.rules pos.rajyaSabha ∧
      pos.statesTotal ≤ 2 * pos.statesControlled := by
  simp only [carriesRoute, Const1971.federalRoute, List.isEmpty_cons, Bool.not_false,
    Bool.true_and, List.all_cons, List.all_nil, Bool.and_true, Bool.and_eq_true,
    carriesStage_lokSabha_iff quorum_1971_ls, carriesStage_rajyaSabha_iff quorum_1971_rs,
    carriesStage_states_iff, carriesStage_pres_mandatory]

theorem federal_route_2026_iff (pos : CoalitionPos) :
    carriesRoute Const2026.rules pos Const1971.federalRoute = true ↔
      houseMeetsArt368 Const2026.rules pos.lokSabha ∧
      houseMeetsArt368 Const2026.rules pos.rajyaSabha ∧
      pos.statesTotal ≤ 2 * pos.statesControlled := by
  simp only [carriesRoute, Const1971.federalRoute, List.isEmpty_cons, Bool.not_false,
    Bool.true_and, List.all_cons, List.all_nil, Bool.and_true, Bool.and_eq_true,
    carriesStage_lokSabha_iff quorum_2026_ls, carriesStage_rajyaSabha_iff quorum_2026_rs,
    carriesStage_states_iff, carriesStage_pres_mandatory]

/-- **24th Amendment Presidential-Veto Elimination Theorem.**
Under the post-24th-Amendment Constitution (`Const1971` and `Const2026`), flipping `hasPresident` between
`true` and `false` has ZERO effect on whether a coalition carries the Art. 368(2) amendment route. -/
theorem post_24th_president_cannot_veto (pos : CoalitionPos) :
    carriesRoute Const2026.rules { pos with hasPresident := false } Const1971.federalRoute =
    carriesRoute Const2026.rules { pos with hasPresident := true } Const1971.federalRoute := by
  cases h1 : carriesRoute Const2026.rules { pos with hasPresident := false } Const1971.federalRoute
  · cases h2 : carriesRoute Const2026.rules { pos with hasPresident := true } Const1971.federalRoute
    · rfl
    · have := (federal_route_2026_iff { pos with hasPresident := true }).mp h2
      have := (federal_route_2026_iff { pos with hasPresident := false }).mpr this
      rw [h1] at this; exact absurd this (by decide)
  · cases h2 : carriesRoute Const2026.rules { pos with hasPresident := true } Const1971.federalRoute
    · have := (federal_route_2026_iff { pos with hasPresident := false }).mp h1
      have := (federal_route_2026_iff { pos with hasPresident := true }).mpr this
      rw [h2] at this; exact absurd this (by decide)
    · rfl

/-! ## Complete Dichotomy: Coalition Capture Pre-*Kesavananda* vs Post-*Kesavananda* -/

/-- A ruling coalition `pos` can execute the two-step Gödel capture into a dictatorship by `d` under reading `rd`
when `pos` controls the Step 1 amendment route AND the two-step loophole is lawful. -/
def CoalitionCanCapture (rd : Reading) (year : Nat) (d : Actor) (R : Rules) (pos : CoalitionPos) : Prop :=
  carriesRoute R pos (step1 d R).route = true ∧ Loophole rd year d R

/-- **Complete Pre-*Kesavananda* Coalition Capture Theorem (1971 Constitution).**
Under both `.literal1950` and `.selfProtecting`, a ruling coalition can lawfully execute the two-step Gödel
capture of the 1971 Constitution **if and only if** it meets the exact Art. 368(2) federal route requirements
(Lok Sabha double majority + quorum, Rajya Sabha double majority + quorum, and ≥ 1/2 of State Legislatures). -/
theorem coalition_capture_pre_kesavananda_iff (rd : Reading)
    (hrd : rd ∈ openReadings Holdings.doctrines1951) (pos : CoalitionPos) :
    CoalitionCanCapture rd 1971 .primeMinister Const1971.rules pos ↔
      houseMeetsArt368 Const1971.rules pos.lokSabha ∧
      houseMeetsArt368 Const1971.rules pos.rajyaSabha ∧
      pos.statesTotal ≤ 2 * pos.statesControlled := by
  have hroute : (step1 .primeMinister Const1971.rules).route = Const1971.federalRoute := by decide +kernel
  have hloop : Loophole rd 1971 .primeMinister Const1971.rules :=
    (pre_kesavananda_loophole.2 rd hrd).1
  unfold CoalitionCanCapture
  rw [hroute, federal_route_1971_iff]
  exact ⟨fun h => h.1, fun h => ⟨h, hloop⟩⟩

/-- **Unanimous Coalition Impossibility Under *Kesavananda Bharati* (2026 Constitution).**
Even a coalition holding 100% of Lok Sabha (543/543), 100% of Rajya Sabha (245/245), 100% of State
Legislatures (28/28), the Presidency, AND absolute Tenth Schedule whip discipline CANNOT lawfully capture the
2026 Constitution under `.basicStructure1973` — nor can ANY coalition `pos` whatsoever! -/
def unanimousCoalition2026 : CoalitionPos :=
  { lokSabha := ⟨543, 543, 543, 0, 0⟩
  , rajyaSabha := ⟨245, 245, 245, 0, 0⟩
  , statesTotal := 28
  , statesControlled := 28
  , hasPresident := true }

theorem unanimous_coalition_carries_federal_route_2026 :
    carriesRoute Const2026.rules unanimousCoalition2026 Const1971.federalRoute = true := by
  decide +kernel

theorem no_coalition_defeats_basic_structure (pos : CoalitionPos) (d : Actor) :
    ¬ CoalitionCanCapture .basicStructure1973 2026 d Const2026.rules pos := by
  intro ⟨_, hstep1, hstep2, hdict⟩
  have hreach : Reach .basicStructure1973 2026 Const2026.rules (step2 d Const2026.rules).next :=
    .step (step1 d Const2026.rules) hstep1 (.step (step2 d Const2026.rules) hstep2 (.refl _))
  exact (kesavananda_closes_loophole d _).2.2 hreach hdict

end BasicStructure.Theory
