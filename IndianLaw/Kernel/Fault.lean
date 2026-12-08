import IndianLaw.Kernel.Basic
import IndianLaw.Kernel.Index
import IndianLaw.Kernel.Words

/-!
# Faults, organized by logical family and kernel-checked evidence

Every fault found in Indian law belongs to one of 19 canonical kinds partitioned across five
families:
* **reference**: `danglingRef` (non-existent provision), `refToInactive` (repealed, omitted,
  superseded, or struck-down provision or repealed Act), `wrongReference` (wrong level word or
  misdirected citation).
* **numbering**: `duplicateDesignation` (two subdivisions with the same designation),
  `designationGap` (a skipped designation).
* **wording**: `wrongWord`, `missingWord`, `extraWord`, `punctuation` (including unbalanced
  parentheses), `figureSlip`.
* **logic**: `contradiction`, `gap`, `impossibleRule`, `circular`, `conflictingDefinition`,
  `invertedRule`.
* **outdated**: `expired`, `staleName`, `heldUnconstitutional` (e.g. provisions struck down by the
  Supreme Court of India or High Courts yet still printed as in force).

How a fault is established is recorded in `Evidence`: structural evidence (`missing`, `inactive`,
`notAmong`, `duplicate`, `levelSlip`, `gap`, `missingWords`, `gapWords`, `inactiveWords`, `parens`,
`repealedActRef`) is machine-checked directly by Lean's kernel through `Evidence.check`; compiler
notes, double-reviewed textual readings, overlapping definitions, and judicial holdings are recorded
explicitly with `Evidence.proves = false`.
-/

namespace IndianLaw

/-- Five high-level fault families. -/
inductive Family where
  | reference | numbering | wording | logic | outdated
  deriving DecidableEq, Repr, Inhabited

/-- All 19 canonical fault kinds. -/
inductive FaultKind where
  | danglingRef | refToInactive | wrongReference
  | duplicateDesignation | designationGap
  | wrongWord | missingWord | extraWord | punctuation | figureSlip
  | contradiction | gap | impossibleRule | circular | conflictingDefinition | invertedRule
  | expired | staleName | heldUnconstitutional
  deriving DecidableEq, Repr, Inhabited

/-- Map each canonical fault kind to its family. -/
def FaultKind.family : FaultKind → Family
  | .danglingRef | .refToInactive | .wrongReference => .reference
  | .duplicateDesignation | .designationGap => .numbering
  | .wrongWord | .missingWord | .extraWord | .punctuation | .figureSlip => .wording
  | .contradiction | .gap | .impossibleRule | .circular | .conflictingDefinition | .invertedRule => .logic
  | .expired | .staleName | .heldUnconstitutional => .outdated

/-- Every canonical kind in `IndianLaw` belongs to the current taxonomy. -/
def FaultKind.current : FaultKind → Bool
  | _ => true

/-- Whether parentheses in `cs` fail to balance outside quotation marks (`“...”` or `"..."`),
computed in a single pass with awaited closing quote `q` and nesting depth `d`. -/
def parensUnbalanced : List Char → Option Char → Nat → Bool
  | [], _, d => d != 0
  | c :: cs, some e, d => if c = e then parensUnbalanced cs none d else parensUnbalanced cs (some e) d
  | c :: cs, none, d =>
    if c = '“' then parensUnbalanced cs (some '”') d
    else if c = '"' then parensUnbalanced cs (some '"') d
    else if c = '(' then parensUnbalanced cs none (d + 1)
    else if c = ')' then (match d with | 0 => true | d + 1 => parensUnbalanced cs none d)
    else parensUnbalanced cs none d

instance : Repr Index := ⟨fun x _ => "index of " ++ x.pfx⟩

/-- Evidence supporting a statutory or regulatory fault. -/
inductive Evidence where
  /-- The cited subdivision does not exist in the cited section. -/
  | missing (s : Sec) (path : String)
  /-- The cited subdivision exists but is not in force (repealed, omitted, substituted, etc.). -/
  | inactive (s : Sec) (path : String)
  /-- The cited section does not exist: the verified index `idx` lacks `num` in parts `[i, i + n)`. -/
  | notAmong (num : String) (container : String) (idx : Index) (i n : Nat)
  /-- Two or more subdivisions of the section share the same designation path. -/
  | duplicate (s : Sec) (path : String)
  /-- The text cites a designation at a level where it does not exist, while another level has it. -/
  | levelSlip (s : Sec) (said fits : String)
  /-- A designation is skipped between existing subdivisions `before` and `after`. -/
  | gap (s : Sec) (before skipped after : String)
  /-- Missing subdivision proved against the printed paragraphs `words` within `scope`. -/
  | missingWords (s : Sec) (path scope : String) (d : List Char) (words : List (List Char))
  /-- Skipped designation proved against the printed paragraphs `span` and `next`. -/
  | gapWords (s : Sec) (before skipped after : String) (span : List (List Char)) (next : List Char)
  /-- Inactive subdivision proved against its printed paragraph `line` via `saysInactive`. -/
  | inactiveWords (s : Sec) (path : String) (line : List Char)
  /-- Unbalanced parentheses over `chars` (tied to `Fault.words` via `Fault.counted`). -/
  | parens (chars : List Char)
  /-- Citation to a repealed/superseded Act (e.g. IPC 1860, CrPC 1973, IEA 1872, Companies Act 1956)
  whose representative `Sec` is not `.inForce`. -/
  | repealedActRef (actSec : Sec)
  /-- Official legislative compiler/editor note (e.g. India Code / Gazette footnote). -/
  | compilerNote (note : String)
  /-- A textual reading confirmed by independent second review. -/
  | reading (quote why : String)
  /-- The same term is defined in an overlapping scope at `other`; `why` explains the conflict. -/
  | overlap (other : Loc) (term why : String)
  /-- The provision at `l` is still printed as in force despite being struck down in `case`. -/
  | held (l : Loc) (case holding : String)
  deriving Repr, Inhabited

/-- Kernel-checkable predicate for a piece of `Evidence`. -/
noncomputable def Evidence.check (_words : String) : Evidence → Bool
  | .missing s p => !s.has p
  | .inactive s p => s.has p && !s.live p
  | .notAmong m _ x i n => x.lacks m i n
  | .duplicate s p => decide (s.count p ≥ 2)
  | .levelSlip s a b => !s.has a && s.has b
  | .gap s a p b => s.has a && !s.has p && s.has b
  | .missingWords s p sc d w => !s.has p && s.has sc && within sc p && ((segs p).drop (segs sc).length).contains d
      && !w.isEmpty && (sc == "" || (w.head?.any (printsDesig (lastSeg sc)))) && !w.any (printsDesig d)
  | .gapWords s a p b sp n => s.has a && !s.has p && s.has b && sp.head?.any (printsDesig (lastSeg a))
      && printsDesig (lastSeg b) n && !(n :: sp).any (printsLoose (lastSeg p))
  | .inactiveWords s p l => p != "" && s.has p && !s.live p && printsDesig (lastSeg p) l && saysInactive l
  | .parens cs => parensUnbalanced cs none 0
  | .repealedActRef actSec => actSec.status != .inForce
  | .compilerNote n => n != ""
  | .reading q _ => q != ""
  | .overlap o t _ => o.valid && t != ""
  | .held l c h => l.inForce && c != "" && h != ""

/-- Whether the evidence formally proves the fault rather than recording a note, reading, or holding. -/
def Evidence.proves : Evidence → Bool
  | .compilerNote _ | .reading _ _ | .overlap _ _ _ | .held _ _ _ => false
  | _ => true

/-- A verified or recorded fault in Indian law. -/
structure Fault where
  /-- Stable identifier (hash of kind, citing provision, target, and words). -/
  id : String
  kind : FaultKind
  /-- Location of the faulty words. -/
  site : Loc
  /-- Verbatim statutory/regulatory text containing the fault. -/
  words : String
  evidence : Evidence
  /-- Brief human-readable explanation. -/
  note : String := ""
  /-- Whether the citation appears in a subordinate instrument's enabling-authority preamble. -/
  authorityNote : Bool := false
  deriving Repr, Inhabited

/-- A fault checks when its site exists and its evidence checks. -/
noncomputable def Fault.ok (f : Fault) : Bool :=
  f.site.valid && f.evidence.check f.words

/-- Ties character-list parenthesis evidence back to `Fault.words` (typically proved by `rfl`). -/
def Fault.counted (f : Fault) : Prop :=
  match f.evidence with
  | .parens cs => f.words = String.ofList cs
  | _ => True

/-- Soundness of a `notAmong` fault: both the citing site exists and no indexed section equals
`idx.pfx ++ num`. -/
theorem Fault.ok_notAmong_sound {f : Fault} {num container : String} {idx : Index} {i n : Nat}
    (hev : f.evidence = .notAmong num container idx i n) (hok : f.ok = true) :
    f.site.sec.has f.site.path = true ∧ ∀ p ∈ idx.parts, ∀ s ∈ p.secs, s.id ≠ idx.pfx ++ num := by
  unfold Fault.ok at hok
  rw [hev] at hok
  simp only [Evidence.check, Bool.and_eq_true] at hok
  exact ⟨Loc.valid_has hok.1, Index.lacks_sound hok.2⟩

end IndianLaw
