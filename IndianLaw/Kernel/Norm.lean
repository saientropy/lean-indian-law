import IndianLaw.Kernel.Basic

/-!
# Statutory and constitutional norms

A `Norm` represents one legal rule expressed by a subdivision of the Constitution of India, a
Central or State Act, or a regulatory instrument in Hohfeldian terms (`NKind`): who bears it, what
it requires/forbids/permits/confers, its conditions, exceptions, timing, amount, scope, referenced
provisions (`refs`), verbatim `quote`, and Indian legislative-drafting flags (`hasProviso` for
`"Provided that ..."` provisos and `hasNonObstante` for `"Notwithstanding anything contained in ..."`
non-obstante clauses).

`Coverage` accounts for an entire section or article: one `Item` per worded subdivision, with
kernel-checked theorems proving that every item belongs to the section and exists, every referenced
location exists, and every worded subdivision appears in order.
-/

namespace IndianLaw

/-- Hohfeldian and legislative norm categories. -/
inductive NKind where
  | duty | prohibition | permission | power | right | exemption | definition | penalty | effect
  | establishment | appropriation | procedure | purpose | other
  deriving DecidableEq, Repr, Inhabited

/-- One legal norm extracted from a statutory, constitutional, or regulatory subdivision. -/
structure Norm where
  kind : NKind
  who : String
  what : String
  cond : List String := []
  exc : List String := []
  when : String := ""
  amt : String := ""
  scope : String := ""
  refs : List Loc := []
  quote : String
  /-- Whether the provision contains a qualifying proviso (`"Provided that ..."`). -/
  hasProviso : Bool := false
  /-- Whether the provision contains a non-obstante override (`"Notwithstanding anything ..."`). -/
  hasNonObstante : Bool := false
  deriving DecidableEq, Repr, Inhabited

/-- One subdivision and the norms it expresses (`read = false` marks an unread subdivision). -/
structure Item where
  loc : Loc
  rules : List Norm
  read : Bool := true
  deriving DecidableEq, Repr, Inhabited

/-- `xs` occurs as an order-preserving subsequence of `ys`. -/
def subseq : List (Option Nat) → List (Option Nat) → Bool
  | [], _ => true
  | _ :: _, [] => false
  | a :: as, b :: bs => if a == b then subseq as bs else subseq (a :: as) bs

/-- Complete rule coverage record for a single section or article. -/
structure Coverage where
  sec : Sec
  items : List Item
  /-- 0-based positions of worded subdivisions in order (`none` for the section's own text). -/
  worded : List (Option Nat)
  deriving DecidableEq, Repr, Inhabited

/-- Every item lies on an existing subdivision of `c.sec`, and every location cited by its norms exists. -/
def Coverage.ok (c : Coverage) : Bool :=
  c.items.all (fun it =>
    it.loc.sec.id == c.sec.id && it.loc.valid && it.rules.all (fun n => n.refs.all Loc.valid))

/-- Every worded subdivision of `c.sec` is covered by an `Item`, in order. -/
def Coverage.complete (c : Coverage) : Bool :=
  subseq c.worded (c.items.map (fun it => it.loc.idx))

/-- Soundness of `Coverage.ok`: every item's place and every norm's referenced place exists. -/
theorem Coverage.ok_sound {c : Coverage} (h : c.ok = true) :
    ∀ it ∈ c.items,
      it.loc.sec.id = c.sec.id ∧
      it.loc.sec.has it.loc.path = true ∧
      ∀ n ∈ it.rules, ∀ r ∈ n.refs, r.sec.has r.path = true := by
  unfold Coverage.ok at h
  simp only [List.all_eq_true, Bool.and_eq_true, beq_iff_eq] at h
  intro it hit
  obtain ⟨⟨hid, hval⟩, hrules⟩ := h it hit
  exact ⟨hid, Loc.valid_has hval, fun n hn r hr => Loc.valid_has (hrules n hn r hr)⟩

end IndianLaw
