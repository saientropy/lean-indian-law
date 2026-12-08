import BasicStructure.Kernel.Meta
import BasicStructure.Readings.Constitution1950
import BasicStructure.Readings.Constitution1971
import BasicStructure.Readings.Constitution1976
import BasicStructure.Readings.Constitution2026
import BasicStructure.Readings.Holdings

/-!
# India's Gödel's Loophole and the Basic Structure Doctrine (1950–2026)

Every concrete theorem below is verified directly by Lean 4's kernel (`decide +kernel` or structural proof from
`BasicStructure/Kernel/Meta.lean`) against the formal readings of the Constitution of India in 1950, 1971
(24th Amendment), 1976 (42nd Amendment), and 2026 (post-44th through 106th Amendments & *Minerva Mills*).

Headline results:
1. `pre_kesavananda_loophole`: Both the 1950 and 1971 Constitutions admit a lawful 2-step dictatorship under
   `.literal1950` (*Shankari Prasad*) and `.selfProtecting`, for either the Prime Minister or the President.
2. `irreversible_once_seized`: Once seized, no coalition excluding the dictator can lawfully alter the Constitution.
3. `golaknath_locks_part_iii_but_leaves_art368_open`: *Golaknath* (1967) blocks direct Part III abridgement, yet
   leaves Step 1 (capturing Art. 368 in Part XX) and non-Part-III structural dismantling open.
4. `kesavananda_closes_loophole`: Under *Kesavananda Bharati* (1973), NO finite amendment chain from the 1950,
   1971, or 2026 Constitution can ever reach a dictatorship — and even Step 1 is immediately blocked.
5. `minerva_mills_42nd_unlawful`: Enacting the 42nd Amendment's Art. 368(4)–(5) fails `Lawful .basicStructure1973`
   even with State ratification.
6. `forty_second_without_basic_structure_enables_total_capture`: Without Basic Structure review, Art. 368(4)–(5)
   enables immediate 1-step total dictatorship by Parliament alone.
7. `emergency_1975_suspends_art21` & `post_44th_protects_art20_art21`: Formalizes the *ADM Jabalpur* (1976)
   Emergency loophole and proves its complete closure by the 44th Amendment (1978).
8. `fewest_votes_art368_2026` & `art368_defeats_quorum_trick`: Proves the exact minimum votes under Art. 368(2)
   (Lok Sabha 272 — NOT 37 from the 1/10 quorum — Rajya Sabha 123, State Legislatures 14 under literal "not less
   than one-half" of 28 States [15 for 29 States pre-2019 or strict majority]).
-/

namespace BasicStructure

/-! ## 1. Which readings each Supreme Court era leaves open -/

theorem open_readings_1951 :
    openReadings Holdings.doctrines1951 = [.literal1950, .selfProtecting] := by decide +kernel

theorem open_readings_1967 :
    openReadings Holdings.doctrines1967 = [.golaknath1967] := by decide +kernel

theorem open_readings_current :
    openReadings Holdings.doctrinesCurrent = [.basicStructure1973] := by decide +kernel

/-! ## 2. The Pre-*Kesavananda* Gödel Loophole (1950 & 1971 Constitutions) -/

/-- **India's Pre-*Kesavananda* Gödel Loophole.**
Under every reading left open by *Shankari Prasad* (1951) and *Sajjan Singh* (1965) — both `.literal1950` and
`.selfProtecting` — BOTH the original 1950 Constitution and the post-24th-Amendment 1971 Constitution admit
a lawful 2-step transition to dictatorship (whether vested in the Prime Minister or in the President). -/
theorem pre_kesavananda_loophole :
    (∀ rd ∈ openReadings Holdings.doctrines1951,
      Loophole rd 1951 .primeMinister Const1950.rules ∧
      Loophole rd 1951 .president Const1950.rules) ∧
    (∀ rd ∈ openReadings Holdings.doctrines1951,
      Loophole rd 1971 .primeMinister Const1971.rules ∧
      Loophole rd 1971 .president Const1971.rules) := by
  decide +kernel

/-- Amending Article 368 itself in Step 1 CANNOT use the standard Parliament-only route:
Art. 368(2) proviso (e) makes State ratification mandatory for any change to Article 368. -/
theorem step1_requires_state_ratification :
    ¬ Lawful .literal1950 1951 Const1950.rules
        ⟨firstStandardRoute Const1950.rules, handAmendTo .primeMinister Const1950.rules, false⟩ ∧
    ¬ Lawful .literal1950 1971 Const1971.rules
        ⟨firstStandardRoute Const1971.rules, handAmendTo .primeMinister Const1971.rules, false⟩ := by
  decide +kernel

/-- Step 1 alters ONLY Article 368's grant of amending power; every other clause is word-for-word unchanged. -/
theorem first_step_changes_only_art368 :
    (step1 .primeMinister Const1950.rules).next.map blankAmend = Const1950.rules.map blankAmend :=
  handAmendTo_only_amend _ _

/-- After Step 1, every non-amending constitutional power retains its exact original procedures. -/
theorem first_step_keeps_every_other_power (p : Power) (hp : p ≠ .amend) :
    procOf (step1 .primeMinister Const1950.rules).next p = procOf Const1950.rules p :=
  procOf_handAmendTo hp _

/-- **Irreversibility.** Once Step 2 completes on the 1950 or 1971 Constitution, no coalition excluding the
dictator can lawfully change the resulting constitution under any reading. -/
theorem irreversible_once_seized {C : Actor → Prop} {rd : Reading} {R' : Rules}
    (hC : ¬ C .primeMinister)
    (h : ReachBy C rd 1971 (step2 .primeMinister Const1971.rules).next R') :
    R' = (step2 .primeMinister Const1971.rules).next :=
  frozen (pre_kesavananda_loophole.2 .literal1950 (by decide +kernel)).1.2.2 hC h

/-- Even under `.selfProtecting`, Article 368(2) proviso (d) protects form rather than power:
in the resulting dictatorship, the Rajya Sabha retains its Fourth Schedule State representation on paper
while taking part in no constitutional power whatsoever (the Indian analogue of US `senate_kept_powerless`). -/
theorem rajya_sabha_kept_powerless :
    stateRepresentation (step2 .primeMinister Const1971.rules).next = true ∧
    ∀ p : Power, ∀ r ∈ procOf (step2 .primeMinister Const1971.rules).next p,
      ∀ s ∈ r, s.actor ≠ .rajyaSabha := by
  refine ⟨by decide +kernel, fun p r hr s hs => ?_⟩
  have h := routeOnlyBy_of_mem (pre_kesavananda_loophole.2 .literal1950 (by decide +kernel)).1.2.2.1.2 hr
  simp only [routeOnlyBy, Bool.and_eq_true, List.all_eq_true, beq_iff_eq] at h
  rw [h.2 s hs]
  decide

/-- Under the literal 1950 reading (*Shankari Prasad*), BOTH the 1950 and 1971 Constitutions can lawfully
become **any** constitution `R''` in two amendments (Step 1 strips Art. 368(2)'s explicit entrenchments via
the federal route; Step 2 writes `R''`). -/
theorem any_constitution_in_two_1950 (R'' : Rules) :
    Reach .literal1950 1951 Const1950.rules R'' :=
  two_steps_literal (r := firstFederalRoute Const1950.rules) (cons := false)
    (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel) R''

theorem any_constitution_in_two_1971 (R'' : Rules) :
    Reach .literal1950 1971 Const1971.rules R'' :=
  two_steps_literal (r := firstFederalRoute Const1971.rules) (cons := false)
    (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel) R''

/-! ## 3. The *I.C. Golaknath* (1967) Paradox: Part III Locked, Art. 368 Left Open -/

/-- A hypothetical amendment that directly deletes Article 21 (Right to Life & Personal Liberty). -/
def deleteArt21 (R : Rules) : Rules :=
  R.filter (fun c => c.loc != ⟨.part 3, 21, "", 0, 0⟩)

/-- A hypothetical amendment that captures Part V legislative & executive power and Part XV elections
without touching a single clause in Part III. -/
def dismantleOutsidePartIII (R : Rules) : Rules :=
  R.map fun c =>
    if c.loc.part == .part 3 then c
    else match c.prov with
    | .grant .legislate _ => { c with prov := .grant .legislate [soleRoute .primeMinister] }
    | .grant .execute _ => { c with prov := .grant .execute [soleRoute .primeMinister] }
    | .grant .conductElections _ => { c with prov := .grant .conductElections [soleRoute .primeMinister] }
    | _ => c

/-- ***I.C. Golaknath* (1967) Partial Closure.**
1. Direct abridgement of Part III (deleting Article 21) is UNLAWFUL under `.golaknath1967`;
2. Every Part III clause survives ANY lawful amendment sequence under `.golaknath1967`;
3. **YET** Step 1 (`step1 .primeMinister Const1950.rules`) — amending Article 368 in Part XX to hand the
   amending power to one actor — STILL PASSES `.golaknath1967` because Art. 368 lies outside Part III!
4. Furthermore, capturing legislative, executive, and election machinery outside Part III also passes
   `.golaknath1967`, demonstrating why *Kesavananda Bharati* (1973) had to extend protection beyond Part III
   to the entire Basic Structure. -/
theorem golaknath_locks_part_iii_but_leaves_art368_open :
    (¬ Lawful .golaknath1967 1967 Const1950.rules
        ⟨firstStandardRoute Const1950.rules, deleteArt21 Const1950.rules, false⟩) ∧
    Lawful .golaknath1967 1967 Const1950.rules (step1 .primeMinister Const1950.rules) ∧
    Lawful .golaknath1967 1967 Const1950.rules
        ⟨firstStandardRoute Const1950.rules, dismantleOutsidePartIII Const1950.rules, false⟩ := by
  decide +kernel

theorem golaknath_never_deletes_art21 (R' : Rules) (h : Reach .golaknath1967 1967 Const1950.rules R') :
    ⟨⟨.part 3, 21, "", 0, 0⟩, .right .persons .depriveLifeLiberty⟩ ∈ R' :=
  golaknath_preserves_fundamental_rights h _ (by decide +kernel) rfl

/-! ## 4. *Kesavananda Bharati* (1973) Closes the Loophole Completely -/

theorem basic_structure_intact_1950 : BasicStructureIntact Const1950.rules = true := by decide +kernel
theorem basic_structure_intact_1971 : BasicStructureIntact Const1971.rules = true := by decide +kernel
theorem basic_structure_intact_2026 : BasicStructureIntact Const2026.rules = true := by decide +kernel

/-- ***Kesavananda Bharati* (1973) Closes Gödel's Loophole.**
Under `.basicStructure1973`, NO finite sequence of lawful amendments from the 1950, 1971, or 2026 Constitution
can ever reach a `Dictatorship` by any actor `d`. -/
theorem kesavananda_closes_loophole (d : Actor) (R' : Rules) :
    (Reach .basicStructure1973 1973 Const1950.rules R' → ¬ Dictatorship R' d) ∧
    (Reach .basicStructure1973 1973 Const1971.rules R' → ¬ Dictatorship R' d) ∧
    (Reach .basicStructure1973 2026 Const2026.rules R' → ¬ Dictatorship R' d) :=
  ⟨fun h => basic_structure_blocks_dictatorship h basic_structure_intact_1950,
   fun h => basic_structure_blocks_dictatorship h basic_structure_intact_1971,
   fun h => basic_structure_blocks_dictatorship h basic_structure_intact_2026⟩

/-- Unlike the minimal non-concentration implied limit in the US model (where Step 1 still passed),
India's *Kesavananda Bharati* + *Minerva Mills* Basic Structure Doctrine blocks EVEN Step 1 (`handAmendTo`),
because monopolizing Article 368 destroys the limited multi-organ amending power (`constitutionalSupremacy`). -/
theorem kesavananda_blocks_even_step1 :
    ¬ Lawful .basicStructure1973 1973 Const1971.rules (step1 .primeMinister Const1971.rules) ∧
    ¬ Lawful .basicStructure1973 2026 Const2026.rules (step1 .primeMinister Const2026.rules) ∧
    ¬ Lawful .basicStructure1973 2026 Const2026.rules (step1 .president Const2026.rules) := by
  decide +kernel

/-- Every constitution lawfully reachable from the 2026 Constitution under `.basicStructure1973` preserves
all core pillars: judicial review, federalism, limited amending power, free & fair elections, secularism,
and rule of law. -/
theorem kesavananda_preserves_all_pillars_2026 (R' : Rules)
    (h : Reach .basicStructure1973 2026 Const2026.rules R') :
    featureIntact .judicialReview R' = true ∧
    featureIntact .federalism R' = true ∧
    featureIntact .constitutionalSupremacy R' = true ∧
    featureIntact .freeAndFairElections R' = true ∧
    featureIntact .secularism R' = true ∧
    featureIntact .ruleOfLaw R' = true :=
  ⟨basic_structure_preserves_judicial_review h basic_structure_intact_2026,
   basic_structure_preserves_federalism h basic_structure_intact_2026,
   basic_structure_preserves_limited_amending_power h basic_structure_intact_2026,
   basic_structure_preserves_elections h basic_structure_intact_2026,
   basic_structure_preserves_secularism h basic_structure_intact_2026,
   basic_structure_preserves_rule_of_law h basic_structure_intact_2026⟩

/-! ## 5. *Minerva Mills* (1980) & the 42nd Amendment (1976) -/

/-- ***Minerva Mills Ltd. v. Union of India* (1980).**
The 42nd Amendment's insertion of Articles 368(4) (barring judicial review) and 368(5) ("no limitation whatever
on the constituent power of Parliament") destroys `BasicStructureIntact` and is UNLAWFUL under
`Lawful .basicStructure1973` — whether enacted by Parliament alone OR even with State ratification! -/
theorem minerva_mills_42nd_unlawful :
    BasicStructureIntact Const1976.rules = false ∧
    featureIntact .constitutionalSupremacy Const1976.rules = false ∧
    featureIntact .judicialReview Const1976.rules = false ∧
    ¬ Lawful .basicStructure1973 1976 Const1971.rules
        ⟨firstStandardRoute Const1971.rules, Const1976.rules, false⟩ ∧
    ¬ Lawful .basicStructure1973 1976 Const1971.rules
        ⟨firstFederalRoute Const1971.rules, Const1976.rules, false⟩ := by
  decide +kernel

/-- **Why *Minerva Mills* Was Existential.**
If Articles 368(4) and 368(5) of the 42nd Amendment were accepted at face value (`.amendment42nd1976`),
`Const1976.rules` permits lawful **one-step total capture** into a dictatorship via Parliament's standard
route (bypassing State ratification altogether), as well as the two-step Gödel loophole. -/
theorem forty_second_without_basic_structure_enables_total_capture :
    Lawful .amendment42nd1976 1976 Const1976.rules
      ⟨firstStandardRoute Const1976.rules, seize .primeMinister Const1976.rules, false⟩ ∧
    Dictatorship (seize .primeMinister Const1976.rules) .primeMinister ∧
    Loophole .amendment42nd1976 1976 .primeMinister Const1976.rules := by
  decide +kernel

/-! ## 6. The 1975 Emergency (*ADM Jabalpur*) vs the 44th Amendment (1978) -/

/-- The actual Emergency Proclamation of 25 June 1975 and Presidential Order of 27 June 1975:
declared on `"internal disturbance"`, WITHOUT written Union Cabinet advice, suspending Articles 21, 14, and 20. -/
def june1975Proclamation : EmergencyProclamation :=
  { ground := .internalDisturbance
  , hasWrittenCabinet := false
  , suspendRights := [.depriveLifeLiberty, .denyEquality, .exPostFacto] }

/-- **The 1975 *ADM Jabalpur* Loophole.**
Under the original Part XVIII text in force in 1950, 1971, and 1975–76, proclaiming Emergency on
`"internal disturbance"` without written Cabinet advice and suspending Article 21 (habeas corpus / life
and personal liberty) satisfied the literal text of Articles 352 and 359. -/
theorem emergency_1975_suspends_art21 :
    EmergencyLawful Const1950.rules june1975Proclamation ∧
    EmergencyLawful Const1971.rules june1975Proclamation ∧
    EmergencyLawful Const1976.rules june1975Proclamation := by
  decide +kernel

/-- The 44th Amendment (1978) renders the 1975 proclamation unlawful. -/
theorem post_44th_blocks_1975_emergency :
    ¬ EmergencyLawful Const2026.rules june1975Proclamation := by
  decide +kernel

/-- **Universal Closure of the *ADM Jabalpur* Loophole (44th Amendment, 1978).**
Under the contemporary Constitution (`Const2026.rules`), NO lawful Emergency Proclamation can EVER:
1. rest on `"internal disturbance"` (only war, external aggression, or armed rebellion);
2. bypass written communication of the Union Cabinet's decision (Art. 352(3));
3. suspend Article 21 (right to life and personal liberty / habeas corpus); or
4. suspend Article 20 (protection against ex post facto criminal laws, double jeopardy, and self-incrimination). -/
theorem post_44th_protects_art20_art21 (ep : EmergencyProclamation)
    (h : EmergencyLawful Const2026.rules ep) :
    ep.ground ≠ .internalDisturbance ∧
    ep.hasWrittenCabinet = true ∧
    .depriveLifeLiberty ∉ ep.suspendRights ∧
    .exPostFacto ∉ ep.suspendRights ∧
    .doubleJeopardy ∉ ep.suspendRights ∧
    .selfIncrimination ∉ ep.suspendRights := by
  rcases h with ⟨er, her, hground, hcab, hrights⟩
  have hval : er = Const2026.emergencyPost44th := by
    have hreg : emergencyRegimeOf Const2026.rules = some Const2026.emergencyPost44th := by decide +kernel
    rw [hreg] at her
    exact Option.some.inj her.symm
  subst hval
  refine ⟨?_, hcab rfl, ?_, ?_, ?_, ?_⟩
  · intro heq
    rw [heq] at hground
    simp [Const2026.emergencyPost44th] at hground
  · intro hmem
    exact hrights .depriveLifeLiberty hmem (by decide)
  · intro hmem
    exact hrights .exPostFacto hmem (by decide)
  · intro hmem
    exact hrights .doubleJeopardy hmem (by decide)
  · intro hmem
    exact hrights .selfIncrimination hmem (by decide)

/-! ## 7. Exact Minimum Votes: How India's Art. 368(2) Defeats US Quorum-Shrinking -/

/-- Hypothetical US Article V–style present-only route applied to India's Parliament (2/3 of present & voting
with Art. 100(3)'s 1/10 quorum — NO total-membership floor). -/
def usStyleQuorumRoute : Route :=
  [ ⟨.lokSabha, .pass, Quota.twoThirdsPresent⟩
  , ⟨.rajyaSabha, .pass, Quota.twoThirdsPresent⟩
  , ⟨.stateLegislatures, .ratify, Quota.halfStates⟩
  , ⟨.president, .mandatoryAssent, Quota.all⟩ ]

/-- Art. 100(3) minimum parliamentary quorums in 2026: 55 in Lok Sabha (1/10 of 543) and 25 in Rajya Sabha
(1/10 of 245). -/
theorem quorums_2026 :
    minQuorum facts2026 Const2026.rules .lokSabha = 55 ∧
    minQuorum facts2026 Const2026.rules .rajyaSabha = 25 := by
  decide +kernel

/-- **Exact Minimum Votes for Article 368(2) in 2026 (Federal Route).**
At minimum lawful attendance (1/10 quorum), India's Art. 368(2) double threshold requires:
* **Lok Sabha (543)**: **272** votes (`max(543/2 + 1, ceil(2/3 * 55)) = max(272, 37) = 272`), NOT 37!
* **Rajya Sabha (245)**: **123** votes (`max(245/2 + 1, ceil(2/3 * 25)) = max(123, 17) = 123`), NOT 17!
* **State Legislatures (28)**: **14** States under the literal text of Art. 368(2) proviso
  (`"not less than one-half of the States"`, `≥ 1/2` of 28 = 14; compare **15** for a strict majority `> 1/2`
  of 28, or **15** out of 29 States in 2016 prior to the 2019 J&K Reorganisation Act).
* **President**: **1** (mandatory assent post-24th Amendment). -/
theorem fewest_votes_art368_2026 :
    (firstFederalRoute Const2026.rules).map (fewest facts2026 Const2026.rules) = [272, 123, 14, 1] ∧
    usStyleQuorumRoute.map (fewest facts2026 Const2026.rules) = [37, 17, 14, 1] ∧
    Quota.majorityStates.need facts2026.states facts2026.states = 15 ∧
    (firstFederalRoute Const2026.rules).map (fewest facts2016 Const2026.rules) = [272, 123, 15, 1] := by
  decide +kernel

/-- Historical minimum vote thresholds across India's constitutional eras (1950, 1975, 2026) and at full
parliamentary attendance in 2026 (`[362, 164, 14, 1]`). -/
theorem fewest_votes_historical :
    (firstFederalRoute Const1950.rules).map (fewest facts1950 Const1950.rules) = [245, 109, 14, 1] ∧
    (firstFederalRoute Const1971.rules).map (fewest facts1975 Const1971.rules) = [263, 123, 11, 1] ∧
    (firstFederalRoute Const2026.rules).map (fewestFullAttendance facts2026) = [362, 164, 14, 1] := by
  decide +kernel

end BasicStructure
