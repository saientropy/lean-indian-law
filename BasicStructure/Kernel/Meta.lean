import BasicStructure.Kernel.Semantics

/-!
# General Constitutional Meta-Theorems

Every theorem in this module holds for *any* constitution written in `BasicStructure`'s vocabulary,
independent of the specific text of 1950, 1971, 1976, or 2026:

* Dictatorship irreversibility (`absorbing`, `frozen`);
* Unbounded reachability under the literal 1950 reading (`two_steps_literal`) and the 42nd Amendment reading
  (`amendment42nd_one_step`);
* Self-protecting entrenchment persistence (`entrenchment_survives`);
* Fundamental Rights preservation under *I.C. Golaknath* (`golaknath_preserves_fundamental_rights`);
* Complete Basic Structure invariance under *Kesavananda Bharati* & *Minerva Mills*
  (`basic_structure_invariant`, `basic_structure_blocks_dictatorship`, `basic_structure_preserves_judicial_review`,
   `basic_structure_preserves_federalism`, `basic_structure_preserves_limited_amending_power`);
* Exact preservation of non-amending powers under `handAmendTo` (`handAmendTo_only_amend`, `procOf_handAmendTo`);
* Exact characterization of single and double voting thresholds (`Quota.meets_iff_need_le`, `double_quota_floor`).
-/

namespace BasicStructure

theorem mem_procOf {R : Rules} {p : Power} {r : Route} :
    r ∈ procOf R p ↔ ∃ c ∈ R, r ∈ c.grants p := by
  simp [procOf, List.mem_flatMap]

theorem entrenchment?_eq_some {c : Clause} {e : Entrenchment} :
    c.entrenchment? = some e ↔ c.prov = .entrench e := by
  obtain ⟨loc, prov⟩ := c
  cases prov <;> simp [Clause.entrenchment?]

theorem mem_entrenchments {R : Rules} {e : Entrenchment} :
    e ∈ entrenchments R ↔ ∃ c ∈ R, c.prov = .entrench e := by
  simp [entrenchments, List.mem_filterMap, entrenchment?_eq_some]

/-! ## Irreversibility of dictatorship -/

theorem routeOnlyBy_of_mem {R : Rules} {d : Actor} {p : Power} {r : Route}
    (h : ∀ c ∈ R, c.prov.onlyBy d = true) (hr : r ∈ procOf R p) : routeOnlyBy d r = true := by
  obtain ⟨c, hc, hr⟩ := mem_procOf.mp hr
  have hd := h c hc
  obtain ⟨loc, prov⟩ := c
  cases prov with
  | grant q proc =>
    simp only [Clause.grants] at hr
    split at hr
    · simp only [Provision.onlyBy, procOnlyBy, List.all_eq_true] at hd
      exact hd r hr
    · simp at hr
  | _ => simp [Clause.grants] at hr

/-- Under a dictatorship, every lawful amendment under any reading is the dictator acting alone. -/
theorem absorbing {R : Rules} {d : Actor} {rd : Reading} {y : Nat} {a : Act}
    (hd : Dictatorship R d) (ha : Lawful rd y R a) : routeOnlyBy d a.route = true :=
  routeOnlyBy_of_mem hd.1.2 ha.1

/-- Once dictatorship is established, no coalition excluding the dictator can lawfully alter the constitution. -/
theorem frozen {R R' : Rules} {d : Actor} {C : Actor → Prop} {rd : Reading} {y : Nat}
    (hd : Dictatorship R d) (hC : ¬ C d) (h : ReachBy C rd y R R') : R' = R := by
  cases h with
  | refl => rfl
  | step a ha _ =>
    have hr := absorbing hd ha.1
    simp only [routeOnlyBy, Bool.and_eq_true, Bool.not_eq_true', List.isEmpty_eq_false_iff,
      List.all_eq_true, beq_iff_eq] at hr
    obtain ⟨hne, hall⟩ := hr
    obtain ⟨s, hs⟩ := List.exists_mem_of_ne_nil _ hne
    exact absurd (hall s hs ▸ ha.2.1 s hs) hC

/-! ## Literal 1950 reading (*Shankari Prasad*) & 42nd Amendment reading -/

/-- `R` with all explicit entrenchment clauses stripped. -/
def strip (R : Rules) : Rules := R.filter (fun c => c.entrenchment?.isNone)

theorem procOf_strip (R : Rules) (p : Power) : procOf (strip R) p = procOf R p := by
  induction R with
  | nil => rfl
  | cons c R ih =>
    obtain ⟨loc, prov⟩ := c
    cases prov <;> simp_all [strip, procOf, Clause.entrenchment?, Clause.grants, List.flatMap_cons]

theorem entrenchments_strip (R : Rules) : entrenchments (strip R) = [] := by
  induction R with
  | nil => rfl
  | cons c R ih =>
    obtain ⟨loc, prov⟩ := c
    cases prov <;> simp_all [strip, entrenchments, Clause.entrenchment?]

/-- Under the literal 1950 reading (*Shankari Prasad*), any constitution whose live entrenchments are either
preserved or waived when stripping entrenchments can lawfully reach **any** constitution `R''` in two steps:
Step 1 strips the explicit entrenchments; Step 2 writes `R''` unhindered. -/
theorem two_steps_literal {R : Rules} {y : Nat} {r : Route} {cons : Bool}
    (hr : r ∈ procOf R .amend) (hne : r ≠ []) (hach : ∀ s ∈ r, s.achievable = true)
    (hstrip : ∀ e ∈ entrenchments R,
      e.live y = false ∨ e.guard.holds R (strip R) = true ∨ waiverMet e ⟨r, strip R, cons⟩ = true)
    (R'' : Rules) : Reach .literal1950 y R R'' := by
  have hne42 : Reading.literal1950 ≠ .amendment42nd1976 := by decide
  refine .step ⟨r, strip R, cons⟩ ⟨hr, hne, hach, ?_, nofun, nofun⟩
    (.step ⟨r, R'', false⟩ ⟨by simpa [procOf_strip] using hr, hne, hach, ?_, nofun, nofun⟩ (.refl _))
  · intro _ e he
    rcases hstrip e he with h | h | h <;> simp [entrenchOk, h]
  · intro _ e he
    simp [entrenchments_strip] at he

/-- Under the 42nd Amendment reading (Art. 368(4)–(5) barring judicial review and all limits),
any achievable amendment route reaches **any** constitution `R''` in a single amendment. -/
theorem amendment42nd_one_step {R : Rules} {y : Nat} {r : Route}
    (hr : r ∈ procOf R .amend) (hne : r ≠ []) (hach : ∀ s ∈ r, s.achievable = true)
    (R'' : Rules) : Reach .amendment42nd1976 y R R'' :=
  .step ⟨r, R'', false⟩ ⟨hr, hne, hach, fun h => absurd rfl h, nofun, nofun⟩ (.refl _)

/-! ## Explicit entrenchments under the self-protecting reading -/

/-- No lawful amendment (outside `.amendment42nd1976`) may violate a live explicit entrenchment without its waiver. -/
theorem blocked_by_entrenchment {R : Rules} {y : Nat} {rd : Reading} {a : Act} {e : Entrenchment}
    (hrd : rd ≠ .amendment42nd1976) (he : e ∈ entrenchments R) (hlive : e.live y = true)
    (hbreak : e.guard.holds R a.next = false) (hwaiv : waiverMet e a = false) : ¬ Lawful rd y R a := by
  intro ha
  have hok := ha.2.2.2.1 hrd e he
  simp [entrenchOk, hlive, hbreak, hwaiv] at hok

theorem entrenchOk_self {y : Nat} {R : Rules} {a : Act} {e : Entrenchment} (hlive : e.live y = true)
    (h : entrenchOk .selfProtecting y R a e = true) :
    (e.guard.holds R a.next || waiverMet e a) = true ∧ e ∈ entrenchments a.next := by
  unfold entrenchOk at h
  have hsp : (Reading.selfProtecting != Reading.selfProtecting) = false := by decide
  rw [hlive, hsp, Bool.not_true, Bool.false_or, Bool.false_or, Bool.and_eq_true, List.any_eq_true] at h
  obtain ⟨h1, c, hc, hce⟩ := h
  exact ⟨h1, mem_entrenchments.mpr ⟨c, hc, beq_iff_eq.mp hce⟩⟩

/-- Under `.selfProtecting`, any live explicit entrenchment survives every lawful sequence of amendments. -/
theorem entrenchment_survives {R R' : Rules} {y : Nat} {e : Entrenchment} (hlive : e.live y = true)
    (h : Reach .selfProtecting y R R') (he : e ∈ entrenchments R) : e ∈ entrenchments R' := by
  induction h with
  | refl => exact he
  | step a ha _ ih =>
    have hne : Reading.selfProtecting ≠ .amendment42nd1976 := by decide
    exact ih (entrenchOk_self hlive (ha.2.2.2.1 hne e he)).2

/-! ## *I.C. Golaknath* (1967): Part III Fundamental Rights locked -/

theorem partIIIIntact_mem {R R' : Rules} {c : Clause}
    (h : partIIIIntact R R' = true) (hc : c ∈ R) (hp : c.loc.part = .part 3) : c ∈ R' := by
  simp only [partIIIIntact, List.all_eq_true, Bool.or_eq_true, bne_iff_ne, ne_eq,
    List.any_eq_true, beq_iff_eq] at h
  rcases h c hc with hne | ⟨c', hc', heq⟩
  · exact absurd hp hne
  · subst heq; exact hc'

/-- Under *I.C. Golaknath* (1967), every Part III (Fundamental Rights) clause of `R` survives verbatim
through any finite sequence of lawful amendments. -/
theorem golaknath_preserves_fundamental_rights {R R' : Rules} {y : Nat}
    (h : Reach .golaknath1967 y R R') :
    ∀ c ∈ R, c.loc.part = .part 3 → c ∈ R' := by
  induction h with
  | refl => intro c hc _; exact hc
  | step a ha _ ih =>
    intro c hc hp
    have hnext : c ∈ a.next := partIIIIntact_mem (ha.2.2.2.2.1 rfl) hc hp
    exact ih c hnext hp

/-! ## *Kesavananda Bharati* (1973) & *Minerva Mills* (1980): Basic Structure Invariance -/

theorem concentrated_of_sovereign {R : Rules} {d : Actor} (h : Sovereign R d) :
    concentrated R = true := by
  simp only [concentrated, List.any_eq_true, decide_eq_true_eq]
  exact ⟨d, mem_allActors d, h⟩

theorem featureIntact_of_basicStructure {R : Rules} (h : BasicStructureIntact R = true) (f : BasicFeature) :
    featureIntact f R = true := by
  simp only [BasicStructureIntact, List.all_eq_true] at h
  exact h f (mem_allBasicFeatures f)

/-- Core inductive invariant of *Kesavananda Bharati* (1973): starting from any constitution whose Basic Structure
is intact, every constitution reachable by any finite chain of lawful amendments preserves the Basic Structure. -/
theorem basic_structure_invariant {R R' : Rules} {y : Nat}
    (h : Reach .basicStructure1973 y R R') (h0 : BasicStructureIntact R = true) :
    BasicStructureIntact R' = true := by
  induction h with
  | refl => exact h0
  | step a ha _ ih => exact ih (ha.2.2.2.2.2 rfl)

/-- **Fundamental Theorem of the Basic Structure Doctrine.** No finite chain of lawful constitutional amendments
under `.basicStructure1973` from a Basic-Structure-intact constitution can ever reach a `Dictatorship` by any actor. -/
theorem basic_structure_blocks_dictatorship {R R' : Rules} {y : Nat} {d : Actor}
    (h : Reach .basicStructure1973 y R R') (h0 : BasicStructureIntact R = true) :
    ¬ Dictatorship R' d := by
  intro hd
  have hbs := basic_structure_invariant h h0
  have hsep := featureIntact_of_basicStructure hbs .separationOfPowers
  simp only [featureIntact, Bool.and_eq_true, Bool.not_eq_true'] at hsep
  have hconc := concentrated_of_sovereign hd.1
  rw [hsep.1.1.1] at hconc
  exact Bool.false_ne_true hconc

/-- Under `.basicStructure1973`, judicial review (SC Art. 32/136, HC Art. 226, and absence of Art. 368(4) ouster)
is preserved across all reachable constitutions (*L. Chandra Kumar* 1997, *Minerva Mills* 1980). -/
theorem basic_structure_preserves_judicial_review {R R' : Rules} {y : Nat}
    (h : Reach .basicStructure1973 y R R') (h0 : BasicStructureIntact R = true) :
    featureIntact .judicialReview R' = true :=
  featureIntact_of_basicStructure (basic_structure_invariant h h0) .judicialReview

/-- Under `.basicStructure1973`, federalism (Rajya Sabha State representation, State legislative power,
and State participation in federal amendment) is preserved across all reachable constitutions (*S.R. Bommai* 1994). -/
theorem basic_structure_preserves_federalism {R R' : Rules} {y : Nat}
    (h : Reach .basicStructure1973 y R R') (h0 : BasicStructureIntact R = true) :
    featureIntact .federalism R' = true :=
  featureIntact_of_basicStructure (basic_structure_invariant h h0) .federalism

/-- *Minerva Mills* (1980) general theorem: Parliament can never use a limited amending power to enlarge it
into an unlimited or single-organ amending power. -/
theorem basic_structure_preserves_limited_amending_power {R R' : Rules} {y : Nat}
    (h : Reach .basicStructure1973 y R R') (h0 : BasicStructureIntact R = true) :
    featureIntact .constitutionalSupremacy R' = true :=
  featureIntact_of_basicStructure (basic_structure_invariant h h0) .constitutionalSupremacy

/-- Under `.basicStructure1973`, free and fair elections (independent Election Commission & adult suffrage)
are preserved across all reachable constitutions (*Indira Nehru Gandhi v. Raj Narain* 1975). -/
theorem basic_structure_preserves_elections {R R' : Rules} {y : Nat}
    (h : Reach .basicStructure1973 y R R') (h0 : BasicStructureIntact R = true) :
    featureIntact .freeAndFairElections R' = true :=
  featureIntact_of_basicStructure (basic_structure_invariant h h0) .freeAndFairElections

/-- Under `.basicStructure1973`, secularism is preserved across all reachable constitutions (*S.R. Bommai* 1994). -/
theorem basic_structure_preserves_secularism {R R' : Rules} {y : Nat}
    (h : Reach .basicStructure1973 y R R') (h0 : BasicStructureIntact R = true) :
    featureIntact .secularism R' = true :=
  featureIntact_of_basicStructure (basic_structure_invariant h h0) .secularism

/-- Under `.basicStructure1973`, the rule of law (Articles 14 & 21) is preserved across all reachable constitutions. -/
theorem basic_structure_preserves_rule_of_law {R R' : Rules} {y : Nat}
    (h : Reach .basicStructure1973 y R R') (h0 : BasicStructureIntact R = true) :
    featureIntact .ruleOfLaw R' = true :=
  featureIntact_of_basicStructure (basic_structure_invariant h h0) .ruleOfLaw

/-! ## Handing over Article 368 changes nothing else -/

/-- A clause with any grant of the amending power blanked out. -/
def blankAmend (c : Clause) : Clause :=
  match c.prov with
  | .grant .amend _ => { c with prov := .grant .amend [] }
  | _ => c

/-- After Step 1 (`handAmendTo d R`), every clause in the Constitution is identical except for Article 368's
grant of the amending power. -/
theorem handAmendTo_only_amend (d : Actor) (R : Rules) :
    (handAmendTo d R).map blankAmend = R.map blankAmend := by
  simp only [handAmendTo, List.map_map]
  congr 1
  funext c
  obtain ⟨loc, prov⟩ := c
  cases prov with
  | grant p proc => cases p <;> rfl
  | _ => rfl

/-- Every non-amending power retains the exact same constitutional procedures after `handAmendTo`. -/
theorem procOf_handAmendTo {d : Actor} {p : Power} (hp : p ≠ .amend) (R : Rules) :
    procOf (handAmendTo d R) p = procOf R p := by
  induction R with
  | nil => rfl
  | cons c R ih =>
    obtain ⟨loc, prov⟩ := c
    simp only [handAmendTo, List.map_cons, procOf, List.flatMap_cons] at ih ⊢
    rw [ih]
    congr 1
    cases prov with
    | grant q proc =>
      cases q <;> first | rfl | simp [Clause.grants, Ne.symm hp]
    | _ => rfl

/-! ## Exact Arithmetic of Single and Double Voting Thresholds -/

theorem fracMeets_iff_fracNeed_le (num den : Nat) (strict : Bool) (n v : Nat) (hd : 0 < den) :
    fracMeets num den strict n v = true ↔ fracNeed num den strict n ≤ v := by
  unfold fracMeets fracNeed
  cases strict
  · simp only [Bool.false_eq_true, ↓reduceIte, decide_eq_true_eq]
    rw [Nat.div_le_iff_le_mul_add_pred hd, Nat.mul_comm den v]
    generalize num * n = A
    generalize v * den = B
    omega
  · simp only [↓reduceIte, decide_eq_true_eq]
    rw [Nat.succ_le_iff, Nat.div_lt_iff_lt_mul hd]

/-- Exact characterization of `Quota.meets` for both single thresholds and India's Art. 368(2) double threshold:
`v` votes meet quota `q` if and only if `q.need total present ≤ v`. -/
theorem Quota.meets_iff_need_le (q : Quota) (total present v : Nat) (hd : q.validDen) :
    q.meets total present v = true ↔ q.need total present ≤ v := by
  cases q with
  | single num den strict base =>
    exact fracMeets_iff_fracNeed_le num den strict _ v hd
  | double tNum tDen tStrict pNum pDen pStrict =>
    simp only [Quota.meets, Quota.need, Bool.and_eq_true, Nat.max_le]
    rw [fracMeets_iff_fracNeed_le tNum tDen tStrict total v hd.1,
        fracMeets_iff_fracNeed_le pNum pDen pStrict present v hd.2]

/-- General floor theorem for India's Art. 368(2) double threshold: regardless of how small the attendance
`present` is (even shrunk to a 1/10 quorum), any vote count meeting `Quota.specialArt368` MUST be at least
`total / 2 + 1` (more than half of the total membership of the House). -/
theorem double_quota_floor (total present v : Nat)
    (h : Quota.specialArt368.meets total present v = true) :
    total / 2 + 1 ≤ v := by
  have hneed : Quota.specialArt368.need total present ≤ v :=
    (Quota.meets_iff_need_le Quota.specialArt368 total present v ⟨by decide, by decide⟩).mp h
  simp only [Quota.specialArt368, Quota.need, fracNeed, Nat.one_mul, ↓reduceIte, Nat.max_le] at hneed
  exact hneed.1

end BasicStructure
