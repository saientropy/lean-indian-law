/-!
# Words: kernel-level text inspection for printed statutory and regulatory provisions

Where subdivision structure is parsed from printed gazette or regulatory paragraphs (e.g. SEBI, RBI,
TRAI, IRDAI regulations or unXMLed statutes), a numbering or omission fault can be proved directly
against the printed words themselves: the fault quotes the words as characters, one line per
paragraph, and the kernel checks them here character by character.

`printsDesig d line` holds when `line` prints `(d)` anywhere, or begins with `d)` or `(d ` (missing
a parenthesis); proving a designation is not printed rules out all of those forms. For skipped
designations, `printsLoose` additionally matches `" d)"`, `"(d "` and case-swapped `"(D)"` anywhere
in the line. `saysInactive` recognizes standard Indian legislative/gazette omission and repeal
markers (`Omitted`, `Repealed`, `Substituted`, `Deleted`, `Reserved`, `Removed`).

`leads` and `occurs` are written directly via `List.rec` / `List.casesOn` so the Lean kernel reduces
them step by step without structural-recursion overhead.
-/

namespace IndianLaw

/-- `p` is a prefix of `l`. -/
noncomputable def leads (p : List Char) : List Char → Bool :=
  List.rec (motive := fun _ => List Char → Bool) (fun _ => true)
    (fun x _ ih l => List.casesOn (motive := fun _ => Bool) l false (fun c cs => x == c && ih cs)) p

/-- `p` occurs as a contiguous sublist of `l`. -/
noncomputable def occurs (p l : List Char) : Bool :=
  List.rec (motive := fun _ => Bool) p.isEmpty (fun c cs ih => leads p (c :: cs) || ih) l

/-- Auxiliary splitter for slash-separated designation paths. -/
def segsAux : List Char → List Char → List (List Char)
  | [], acc => [acc.reverse]
  | c :: cs, acc => if c = '/' then acc.reverse :: segsAux cs [] else segsAux cs (c :: acc)

/-- The designations of a path as character lists: `"1/a/i"` ↦ `[['1'], ['a'], ['i']]` (`""` ↦ `[]`). -/
def segs (path : String) : List (List Char) :=
  if path == "" then [] else segsAux path.toList []

/-- The last designation segment of a path: `"1/a/i"` ↦ `['i']`. -/
def lastSeg (path : String) : List Char :=
  (segs path).getLast?.getD []

/-- `sc` is `p` or an ancestor subdivision above `p` (`""` is the section itself). -/
def within (sc p : String) : Bool :=
  (segs sc).isPrefixOf (segs p)

/-- Swap ASCII letter case for loose designation checks. -/
def swapCase (c : Char) : Char :=
  if c.isLower then c.toUpper else if c.isUpper then c.toLower else c

/-- `line` prints designation `d`: `"(d)"` anywhere, or at the start `"d)"` or `"(d "`. -/
noncomputable def printsDesig (d line : List Char) : Bool :=
  occurs ('(' :: (d ++ [')'])) line || leads (d ++ [')']) line || leads ('(' :: (d ++ [' '])) line

/-- Looser designation match for skipped designations: `printsDesig`, or anywhere in `line`
`" d)"`, `"(d "`, or case-swapped `"(D)"`. -/
noncomputable def printsLoose (d line : List Char) : Bool :=
  printsDesig d line || occurs (' ' :: (d ++ [')'])) line || occurs ('(' :: (d ++ [' '])) line
    || occurs ('(' :: (d.map swapCase ++ [')'])) line

/-- `line` states that the subdivision is inactive under Indian statutory/gazette drafting
conventions (`Omitted`, `Repealed`, `Substituted`, `Deleted`, `Reserved`, or `Removed`). -/
noncomputable def saysInactive (line : List Char) : Bool :=
  occurs ['O', 'm', 'i', 't', 't', 'e', 'd'] line ||
  occurs ['R', 'e', 'p', 'e', 'a', 'l', 'e', 'd'] line ||
  occurs ['S', 'u', 'b', 's', 't', 'i', 't', 'u', 't', 'e', 'd'] line ||
  occurs ['D', 'e', 'l', 'e', 't', 'e', 'd'] line ||
  occurs ['R', 'e', 's', 'e', 'r', 'v', 'e', 'd'] line ||
  occurs ['R', 'e', 'm', 'o', 'v', 'e', 'd'] line

end IndianLaw
