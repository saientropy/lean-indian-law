/-!
# The kernel: provisions, jurisdictions, places, and references

Everything in `IndianLaw` rests on these core definitions. Generated statutory modules represent the
Constitution of India, Central Acts, State Acts, Union Territory enactments, and regulatory
instruments as data (`Sec`), cross-references between them (`Ref`), extracted statutory rules
(`Norm`, in `Norm.lean`), and detected drafting or structural faults (`Fault`, in `Fault.lean`).
The theorems alongside the data are checked directly by Lean's kernel.

What a theorem here establishes, and what it does not:
* `Ref.ok` theorems: each cross-reference read from the statutory text names a provision that exists
  and is in force in the formal structure (`Ref.ok_sound` turns `Ref.ok` into `Sec.has` and
  `Sec.live`). A reference that fails is recorded as a `Fault` with its own certificate.
* Fault certificates prove structural faults directly from the statutory structure (for example, a
  cited provision does not exist, is repealed/omitted/struck down, or carries a duplicate
  designation). Every fault quotes the statutory text so a human reader can verify the reading.
* Rule theorems (`Norm.lean`) prove that every rule is attached to a subdivision that exists, that
  every provision it relies on exists, and that every worded subdivision is accounted for.

A place (`Loc`) stores the index of its subdivision in the section's list so the kernel checks a
single entry in O(1) indexed access instead of scanning long lists; `Loc.valid_has` and
`Loc.inForce_live` prove that the indexed check implies membership in the section's structure.
-/

namespace IndianLaw

/-- Lifecycle status of an Indian constitutional, statutory, or regulatory provision. -/
inductive Status where
  | inForce
  | repealed
  | omitted
  | substituted
  | superseded
  | spent
  | struckDown
  | notYetEnforced
  | reserved
  | unknown
  deriving DecidableEq, Repr, Inhabited

/-- Jurisdictional tier of an Indian legal instrument. -/
inductive Jurisdiction where
  | constitution
  | central
  | state (code : String)
  | unionTerritory (code : String)
  | regulator (body : String)
  deriving DecidableEq, Repr, Inhabited

/-- A section, article, rule, or regulation: its canonical identifier, its status, and every
subdivision below it as a slash-separated path (e.g. `"1/a/i"` for `(1)(a)(i)`) paired with its
status (a subdivision under an inactive parent counts as inactive). -/
structure Sec where
  id : String
  status : Status
  subs : List (String × Status)
  deriving DecidableEq, Repr, Inhabited

namespace Sec

/-- The subdivision `path` exists (`""` denotes the section/article itself). -/
def has (s : Sec) (path : String) : Bool :=
  path == "" || s.subs.any (fun x => x.1 == path)

/-- The subdivision `path` exists and is in force. -/
def live (s : Sec) (path : String) : Bool :=
  s.status == .inForce && (path == "" || s.subs.any (fun x => x.1 == path && x.2 == .inForce))

/-- How many subdivisions carry the designation path `path` (two or more indicates a duplicate). -/
def count (s : Sec) (path : String) : Nat :=
  (s.subs.filter (fun x => x.1 == path)).length

theorem live_has {s : Sec} {p : String} (h : s.live p = true) : s.has p = true := by
  unfold live at h
  unfold has
  simp only [Bool.and_eq_true, Bool.or_eq_true, beq_iff_eq, List.any_eq_true] at h ⊢
  obtain ⟨_, h | ⟨x, hx, hx2⟩⟩ := h
  · exact Or.inl h
  · exact Or.inr ⟨x, hx, hx2.1⟩

end Sec

/-- The entry at 0-based position `i` in a subdivision list. -/
def nth : List (String × Status) → Nat → Option (String × Status)
  | [], _ => none
  | x :: _, 0 => some x
  | _ :: xs, n + 1 => nth xs n

theorem nth_mem : ∀ (l : List (String × Status)) (i : Nat) (x : String × Status),
    nth l i = some x → x ∈ l
  | [], _, _, h => by simp [nth] at h
  | y :: ys, 0, x, h => by
      simp only [nth, Option.some.injEq] at h
      subst h
      exact List.mem_cons.2 (Or.inl rfl)
  | _ :: ys, i + 1, x, h => by
      simp only [nth] at h
      exact List.mem_cons.2 (Or.inr (nth_mem ys i x h))

/-- A place in Indian law: a section/article, a subdivision path (`""` for the section itself), and
the 0-based position of that path in `sec.subs` (`none` for the section itself). -/
structure Loc where
  sec : Sec
  path : String
  idx : Option Nat
  deriving DecidableEq, Repr, Inhabited

namespace Loc

/-- The place exists: either the section itself or the subdivision at `idx`. -/
def valid (l : Loc) : Bool :=
  match l.idx with
  | none => l.path == ""
  | some i =>
    match nth l.sec.subs i with
    | some x => x.1 == l.path
    | none => false

/-- The place exists and is currently in force. -/
def inForce (l : Loc) : Bool :=
  l.sec.status == .inForce &&
  match l.idx with
  | none => l.path == ""
  | some i =>
    match nth l.sec.subs i with
    | some x => x.1 == l.path && x.2 == .inForce
    | none => false

theorem inForce_valid {l : Loc} (h : l.inForce = true) : l.valid = true := by
  obtain ⟨s, p, i⟩ := l
  simp only [inForce, Bool.and_eq_true] at h
  obtain ⟨_, h⟩ := h
  cases i with
  | none =>
    simp only [valid]
    exact h
  | some i =>
    simp only [valid]
    cases hx : nth s.subs i with
    | none => simp [hx] at h
    | some x =>
      simp only [hx, Bool.and_eq_true] at h
      exact h.1

theorem valid_has {l : Loc} (h : l.valid = true) : l.sec.has l.path = true := by
  obtain ⟨s, p, i⟩ := l
  cases i with
  | none =>
    simp only [valid, beq_iff_eq] at h
    simp [Sec.has, h]
  | some i =>
    simp only [valid] at h
    cases hx : nth s.subs i with
    | none => simp [hx] at h
    | some x =>
      simp only [hx, beq_iff_eq] at h
      simp only [Sec.has, Bool.or_eq_true, List.any_eq_true, beq_iff_eq]
      exact Or.inr ⟨x, nth_mem _ _ _ hx, h⟩

theorem inForce_live {l : Loc} (h : l.inForce = true) : l.sec.live l.path = true := by
  obtain ⟨s, p, i⟩ := l
  simp only [inForce, Bool.and_eq_true] at h
  obtain ⟨hs, h⟩ := h
  cases i with
  | none =>
    simp only [beq_iff_eq] at h
    simp only [Sec.live, Bool.and_eq_true, Bool.or_eq_true, beq_iff_eq] at hs ⊢
    exact ⟨hs, Or.inl h⟩
  | some i =>
    cases hx : nth s.subs i with
    | none => simp [hx] at h
    | some x =>
      simp only [hx, Bool.and_eq_true, beq_iff_eq] at h
      simp only [Sec.live, Bool.and_eq_true, Bool.or_eq_true, List.any_eq_true, beq_iff_eq] at hs ⊢
      exact ⟨hs, Or.inr ⟨x, nth_mem _ _ _ hx, h⟩⟩

end Loc

/-- A cross-reference read from the words of `src` to `dst`. -/
structure Ref where
  src : Loc
  dst : Loc
  deriving DecidableEq, Repr, Inhabited

/-- A reference is sound when the citing subdivision exists and the cited one exists and is in force. -/
def Ref.ok (r : Ref) : Bool := r.src.valid && r.dst.inForce

theorem Ref.ok_sound {r : Ref} (h : r.ok = true) :
    r.src.sec.has r.src.path = true ∧ r.dst.sec.live r.dst.path = true := by
  simp only [Ref.ok, Bool.and_eq_true] at h
  exact ⟨Loc.valid_has h.1, Loc.inForce_live h.2⟩

theorem Ref.all_sound {rs : List Ref} (h : rs.all Ref.ok = true) :
    ∀ r ∈ rs, r.src.sec.has r.src.path = true ∧ r.dst.sec.live r.dst.path = true := by
  intro r hr
  exact Ref.ok_sound (List.all_eq_true.1 h r hr)

end IndianLaw
