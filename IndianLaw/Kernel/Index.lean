import IndianLaw.Kernel.Basic

/-!
# Verified section index for Acts, the Constitution, and Regulations

A proof that a cited section does not exist cannot linearly scan an entire large statute or
regulatory compendium, so sections are grouped by a compact key (`keyOf`):
* for statutes and the Constitution (`isReg = false`), the leading ASCII digits (so `1`, `2A`,
  `14A`, `371J`, `43B`, `80CCD` file under `"1"`, `"2"`, `"14"`, `"371"`, `"43"`, `"80"`);
* for regulations (`isReg = true`), the prefix before `.` (so `10.2.1` files under `"10"`).

The index is never trusted blindly: each structure file carries its `IndexPart` proved against its
sections (`Group.indexes`), and the statute's `Index` joins the parts in ascending key order with
matching boundary identifiers (`chained`).

To keep Lean 4.35 kernel checking fast on large statutory shards (`ByteArray`-backed `String`),
`Group.indexes` checks strict key ordering, key derivation, and `pfx ++ num = s.id` in a single
non-allocating pass directly over UTF-8 byte lists (avoiding repeated UTF-8 decoding and
`String.append` allocation in the kernel). `Group.indexes_mem`, `IndexPart.mem_group_of_sec`, and
`Index.lacks_sound` prove full soundness against `keyOf`, `pfx ++ num`, and `Sec.id` for all valid
Unicode strings.
-/

namespace IndianLaw

/-- The index key for a section/article/regulation number:
when `isReg = true`, all characters before `.` (e.g. `"10.2.1"` ↦ `['1', '0']`);
when `isReg = false`, the leading ASCII digits (e.g. `"1"` ↦ `['1']`, `"2A"` ↦ `['2']`,
`"14A"` ↦ `['1', '4']`, `"371J"` ↦ `['3', '7', '1']`, `"43B"` ↦ `['4', '3']`,
`"80CCD"` ↦ `['8', '0']`). -/
def keyOf (isReg : Bool) (n : String) : List Char :=
  if isReg then n.toList.takeWhile (· != '.') else n.toList.takeWhile Char.isDigit

/-- Strictly ascending in lexicographic character order. -/
def ascending : List (List Char) → Bool
  | a :: b :: t => decide (a < b) && ascending (b :: t)
  | _ => true

/-- The section numbers that share one index key, in order. -/
structure Group where
  key : String
  nums : List String
  deriving DecidableEq, Repr, Inhabited

/-! ### Fast byte-level kernel checker for `Group.indexes` -/

private def bytesEq : List UInt8 → List UInt8 → Bool
  | [], [] => true
  | a :: as, b :: bs => a == b && bytesEq as bs
  | _, _ => false

private def bytesLt : List UInt8 → List UInt8 → Bool
  | [], _ :: _ => true
  | a :: as, b :: bs => if a == b then bytesLt as bs else a < b
  | _, _ => false

private def bytesPfxSuf : List UInt8 → List UInt8 → List UInt8 → Bool
  | [], suf, tgt => bytesEq suf tgt
  | a :: as, suf, b :: bs => a == b && bytesPfxSuf as suf bs
  | _ :: _, _, [] => false

private def byteKeyOf (isReg : Bool) (bs : List UInt8) : List UInt8 :=
  if isReg then bs.takeWhile (fun b => b != 46)
  else bs.takeWhile (fun b => 48 ≤ b && b ≤ 57)

private def checkNumsBytes (isReg : Bool) (pfxB keyB : List UInt8) :
    List String → List Sec → Option (List Sec)
  | [], ss => some ss
  | _ :: _, [] => none
  | n :: ns, s :: ss =>
    let nb := n.toByteArray.data.toList
    if bytesEq (byteKeyOf isReg nb) keyB && bytesPfxSuf pfxB nb s.id.toByteArray.data.toList then
      checkNumsBytes isReg pfxB keyB ns ss
    else none

private def checkGroupsBytes (isReg : Bool) (pfxB : List UInt8) :
    Option (List UInt8) → List Group → List Sec → Bool
  | _, [], [] => true
  | prev, g :: gs, ss =>
    let kb := g.key.toByteArray.data.toList
    let okOrd := match prev with | none => true | some pk => bytesLt pk kb
    if okOrd then
      match checkNumsBytes isReg pfxB kb g.nums ss with
      | some rest => checkGroupsBytes isReg pfxB (some kb) gs rest
      | none => false
    else false
  | _, _, _ => false

/-- `groups` index exactly the sections `secs`, in order: the keys strictly ascend, every number
belongs to its group's key, and the numbers prefixed with `pfx` match `secs.map Sec.id`. -/
def Group.indexes (isReg : Bool) (pfx : String) (groups : List Group) (secs : List Sec) : Bool :=
  checkGroupsBytes isReg pfx.toByteArray.data.toList none groups secs

/-- One structure file's slice of an instrument's index, proved against its sections at build time. -/
structure IndexPart where
  isReg : Bool
  pfx : String
  prev : String
  next : String
  secs : List Sec
  groups : List Group
  ok : Group.indexes isReg pfx groups secs = true

namespace IndexPart
def firstId (p : IndexPart) : String := (p.secs.head?.map Sec.id).getD ""
def lastId (p : IndexPart) : String := (p.secs.getLast?.map Sec.id).getD ""
def firstKey (p : IndexPart) : List Char := (p.groups.head?.map (·.key.toList)).getD []
def lastKey (p : IndexPart) : List Char := (p.groups.getLast?.map (·.key.toList)).getD []
end IndexPart

/-- The parts chain continuously without gaps, the last terminates the instrument, and keys never
decrease across part boundaries. -/
def chained : List IndexPart → Bool
  | a :: b :: t =>
      a.next == b.firstId && b.prev == a.lastId && !decide (b.firstKey < a.lastKey) && chained (b :: t)
  | [a] => a.next == ""
  | [] => false

/-- Complete verified index of an Act, the Constitution, or a regulatory instrument. -/
structure Index where
  isReg : Bool
  pfx : String
  parts : List IndexPart
  ok : (parts.all (fun p => p.isReg == isReg && p.pfx == pfx) &&
        (parts.head?.map (·.prev == "")).getD false &&
        chained parts) = true

/-- `num` does not appear among the indexed sections: every part before `i` ends strictly below
`keyOf x.isReg num`, every part from `i + n` onwards starts strictly above it, and no group in the
`n` parts starting at `i` with that key contains `num`. -/
def Index.lacks (x : Index) (num : String) (i n : Nat) : Bool :=
  let k := keyOf x.isReg num
  (i == 0 || (x.parts[i - 1]?.map (fun p => decide (p.lastKey < k))).getD false) &&
  (x.parts[i + n]?.map (fun p => decide (k < p.firstKey))).getD true &&
  ((x.parts.drop i).take n).all
    (fun p => p.groups.all (fun g => g.key.toList != k || !g.nums.contains num))

/-! ### Soundness proofs for `Group.indexes` and `Index.lacks` -/

private theorem char_lt_irrefl (a : Char) : ¬ (a < a) :=
  Nat.lt_irrefl a.toNat

private theorem char_lt_trans {a b c : Char} (h1 : a < b) (h2 : b < c) : a < c :=
  Nat.lt_trans h1 h2

private theorem char_lt_total (a b : Char) : a < b ∨ a = b ∨ b < a := by
  have h := Nat.lt_trichotomy a.toNat b.toNat
  rcases h with hlt | heq | hgt
  · exact Or.inl hlt
  · exact Or.inr (Or.inl (Char.ext (UInt32.eq_of_toBitVec_eq (BitVec.eq_of_toNat_eq heq))))
  · exact Or.inr (Or.inr hgt)

private theorem char_val_toNat_lt (c : Char) : c.val.toNat < 1114112 := by
  have h := c.valid
  unfold UInt32.isValidChar at h
  rcases h with h1 | ⟨_, h2⟩
  · have : c.val.toNat < 0xd800 := h1
    omega
  · exact h2

private theorem listChar_lt_irrefl : ∀ (a : List Char), ¬ (a < a)
  | [], h => by cases h
  | c :: cs, h => by
    cases h with
    | rel hlt => exact char_lt_irrefl c hlt
    | cons htail => exact listChar_lt_irrefl cs htail

private theorem listChar_lt_trans : ∀ {a b c : List Char}, a < b → b < c → a < c
  | [], _ :: _, _ :: _, _, _ => List.Lex.nil
  | [], _ :: _, [], _, h2 => by cases h2
  | _ :: _, [], _, h1, _ => by cases h1
  | a :: as, b :: bs, c :: cs, h1, h2 => by
    cases h1 with
    | rel hab =>
      cases h2 with
      | rel hbc => exact List.Lex.rel (char_lt_trans hab hbc)
      | cons _ => exact List.Lex.rel hab
    | cons has =>
      cases h2 with
      | rel hbc => exact List.Lex.rel hbc
      | cons hbs => exact List.Lex.cons (listChar_lt_trans has hbs)
  | _ :: _, _ :: _, [], _, h2 => by cases h2

private theorem listChar_lt_total : ∀ (a b : List Char), a < b ∨ a = b ∨ b < a
  | [], [] => Or.inr (Or.inl rfl)
  | [], _ :: _ => Or.inl List.Lex.nil
  | _ :: _, [] => Or.inr (Or.inr List.Lex.nil)
  | a :: as, b :: bs => by
    rcases char_lt_total a b with hab | rfl | hba
    · exact Or.inl (List.Lex.rel hab)
    · rcases listChar_lt_total as bs with hlt | rfl | hgt
      · exact Or.inl (List.Lex.cons hlt)
      · exact Or.inr (Or.inl rfl)
      · exact Or.inr (Or.inr (List.Lex.cons hgt))
    · exact Or.inr (Or.inr (List.Lex.rel hba))

/-! #### UTF-8 byte-level equivalence lemmas -/

private theorem string_eq_of_bytes_eq {s₁ s₂ : String}
    (h : s₁.toByteArray.data.toList = s₂.toByteArray.data.toList) : s₁ = s₂ := by
  cases s₁ with | ofByteArray b₁ v₁ =>
  cases s₂ with | ofByteArray b₂ v₂ =>
  cases b₁ with | mk d₁ =>
  cases b₂ with | mk d₂ =>
  cases d₁ with | mk l₁ =>
  cases d₂ with | mk l₂ =>
  simp only at h
  subst h
  rfl

private theorem bytesEq_eq_true : ∀ {a b : List UInt8}, bytesEq a b = true → a = b
  | [], [], _ => rfl
  | [], _ :: _, h => by simp [bytesEq] at h
  | _ :: _, [], h => by simp [bytesEq] at h
  | a :: as, b :: bs, h => by
    simp only [bytesEq, Bool.and_eq_true, beq_iff_eq] at h
    rw [h.1, bytesEq_eq_true h.2]

private theorem bytesPfxSuf_eq_true : ∀ {p s t : List UInt8}, bytesPfxSuf p s t = true → p ++ s = t
  | [], s, t, h => by
    simp only [List.nil_append]
    exact bytesEq_eq_true h
  | _ :: _, _, [], h => by simp [bytesPfxSuf] at h
  | a :: as, s, b :: bs, h => by
    simp only [bytesPfxSuf, Bool.and_eq_true, beq_iff_eq] at h
    simp only [List.cons_append, h.1, bytesPfxSuf_eq_true h.2]

private theorem bytesPfxSuf_sound {pfx n id : String}
    (h : bytesPfxSuf pfx.toByteArray.data.toList n.toByteArray.data.toList id.toByteArray.data.toList = true) :
    pfx ++ n = id := by
  have happ : pfx.toByteArray.data.toList ++ n.toByteArray.data.toList = id.toByteArray.data.toList :=
    bytesPfxSuf_eq_true h
  exact string_eq_of_bytes_eq happ

private theorem ui8_lt_iff (m n : Nat) (hm : m < 256) (hn : n < 256) :
    (UInt8.ofNat m < UInt8.ofNat n) ↔ m < n := by
  simp [UInt8.lt_iff_toNat_lt, Nat.mod_eq_of_lt hm, Nat.mod_eq_of_lt hn]

private theorem ui8_beq_iff (m n : Nat) (hm : m < 256) (hn : n < 256) :
    (UInt8.ofNat m == UInt8.ofNat n) = true ↔ m = n := by
  rw [beq_iff_eq]
  constructor
  · intro h
    have h2 := congrArg UInt8.toNat h
    simp [Nat.mod_eq_of_lt hm, Nat.mod_eq_of_lt hn] at h2
    exact h2
  · intro h; subst h; rfl

private theorem bytesLt_step_false {m n : Nat} {xs ys : List UInt8}
    (hm : m < 256) (hn : n < 256) (hgt : n < m) :
    bytesLt (UInt8.ofNat m :: xs) (UInt8.ofNat n :: ys) = false := by
  simp only [bytesLt]
  have hne : (UInt8.ofNat m == UInt8.ofNat n) = false := by
    cases h : (UInt8.ofNat m == UInt8.ofNat n)
    · rfl
    · exfalso; have := (ui8_beq_iff m n hm hn).1 h; omega
  rw [hne]
  exact decide_eq_false (by rw [ui8_lt_iff m n hm hn]; omega)

private theorem bytesLt_step_ge {m n : Nat} {xs ys : List UInt8}
    (hm : m < 256) (hn : n < 256) (hge : n ≤ m)
    (heq : m = n → bytesLt xs ys = false) :
    bytesLt (UInt8.ofNat m :: xs) (UInt8.ofNat n :: ys) = false := by
  rcases Nat.eq_or_lt_of_le hge with h | h
  · simp only [bytesLt]
    have htr : (UInt8.ofNat m == UInt8.ofNat n) = true := (ui8_beq_iff m n hm hn).2 h.symm
    rw [htr]
    exact heq h.symm
  · exact bytesLt_step_false hm hn h

private theorem utf8EncodeChar_gt_false {b a : Char} (hba : b < a) {xs ys : List UInt8} :
    bytesLt (String.utf8EncodeChar a ++ xs) (String.utf8EncodeChar b ++ ys) = false := by
  have ha_lt : a.val.toNat < 1114112 := char_val_toNat_lt a
  have hb_lt : b.val.toNat < 1114112 := char_val_toNat_lt b
  have hlt : b.val.toNat < a.val.toNat := hba
  unfold String.utf8EncodeChar
  dsimp only
  split <;> (try split) <;> (try split) <;> (try split) <;> (try split) <;> (try split)
  all_goals
    first
    | omega
    | (simp only [List.cons_append, List.nil_append]
       try (apply bytesLt_step_false <;> omega)
       try (apply bytesLt_step_ge; omega; omega; omega; intro _;
            try (apply bytesLt_step_false <;> omega)
            try (apply bytesLt_step_ge; omega; omega; omega; intro _;
                 try (apply bytesLt_step_false <;> omega)
                 try (apply bytesLt_step_ge; omega; omega; omega; intro _;
                      apply bytesLt_step_false <;> omega))))

private theorem utf8EncodeChar_ne_nil (c : Char) : String.utf8EncodeChar c ≠ [] := by
  unfold String.utf8EncodeChar
  dsimp only
  split <;> (try split) <;> (try split)
  all_goals simp

private theorem bytesLt_append_left : ∀ (p xs ys : List UInt8), bytesLt (p ++ xs) (p ++ ys) = bytesLt xs ys
  | [], _, _ => rfl
  | a :: ps, xs, ys => by
    simp only [List.cons_append, bytesLt, beq_self_eq_true, ↓reduceIte]
    exact bytesLt_append_left ps xs ys

private theorem utf8Encode_data_cons (c : Char) (l : List Char) :
    (c :: l).utf8Encode.data.toList = String.utf8EncodeChar c ++ l.utf8Encode.data.toList := by
  simp [List.utf8Encode]

private theorem utf8Encode_data_nil : ([] : List Char).utf8Encode.data.toList = [] := by
  simp [List.utf8Encode]

private theorem string_bytes_eq_utf8Encode (s : String) :
    s.toByteArray.data.toList = s.toList.utf8Encode.data.toList := by
  have h : (String.ofList s.toList).toByteArray = s.toList.utf8Encode := String.toByteArray_ofList
  rw [String.ofList_toList] at h
  exact congrArg (fun b => b.data.toList) h

private theorem bytesLt_utf8Encode_sound : ∀ (l₁ l₂ : List Char),
    bytesLt l₁.utf8Encode.data.toList l₂.utf8Encode.data.toList = true → l₁ < l₂
  | [], [], h => by simp [bytesLt] at h
  | [], _ :: _, _ => List.Lex.nil
  | c :: cs, [], h => by
    rw [utf8Encode_data_cons, utf8Encode_data_nil] at h
    cases hc : String.utf8EncodeChar c with
    | nil => exact False.elim (utf8EncodeChar_ne_nil c hc)
    | cons _ _ => simp [hc, bytesLt] at h
  | a :: as, b :: bs, h => by
    rw [utf8Encode_data_cons, utf8Encode_data_cons] at h
    rcases char_lt_total a b with hab | rfl | hba
    · exact List.Lex.rel hab
    · rw [bytesLt_append_left] at h
      exact List.Lex.cons (bytesLt_utf8Encode_sound as bs h)
    · rw [utf8EncodeChar_gt_false hba] at h
      exact Bool.noConfusion h

private theorem bytesLt_sound {a b : String}
    (h : bytesLt a.toByteArray.data.toList b.toByteArray.data.toList = true) :
    a.toList < b.toList := by
  rw [string_bytes_eq_utf8Encode a, string_bytes_eq_utf8Encode b] at h
  exact bytesLt_utf8Encode_sound a.toList b.toList h

private theorem utf8EncodeChar_ascii (c : Char) (h : c.toNat ≤ 127) :
    String.utf8EncodeChar c = [UInt8.ofNat c.toNat] := by
  unfold String.utf8EncodeChar
  have hval : c.val.toNat ≤ 127 := h
  simp only [hval, ↓reduceIte]
  rfl

private theorem ui8_ofNat_toNat_ge128 (m : Nat) (h1 : 128 ≤ m) (h2 : m < 256) :
    128 ≤ (UInt8.ofNat m).toNat := by
  have hm : (UInt8.ofNat m).toNat = m := by
    simp [Nat.mod_eq_of_lt h2]
  omega

private theorem utf8EncodeChar_non_ascii_ge128 (c : Char) (h : ¬ c.toNat ≤ 127) :
    ∀ b ∈ String.utf8EncodeChar c, 128 ≤ b.toNat := by
  have hc_lt : c.val.toNat < 1114112 := char_val_toNat_lt c
  have hval : ¬ c.val.toNat ≤ 127 := h
  unfold String.utf8EncodeChar
  dsimp only
  simp only [hval, ↓reduceIte]
  split <;> (try split)
  all_goals
    intro b hb
    simp only [List.mem_cons, List.not_mem_nil, or_false] at hb
    rcases hb with rfl | rfl | rfl | rfl
    all_goals
      apply ui8_ofNat_toNat_ge128 <;> omega

private theorem takeWhile_utf8_dot : ∀ (l : List Char),
    l.utf8Encode.data.toList.takeWhile (fun b => b != 46) =
    (l.takeWhile (· != '.')).utf8Encode.data.toList
  | [] => by simp
  | c :: cs => by
    rw [utf8Encode_data_cons]
    have ih := takeWhile_utf8_dot cs
    by_cases h1 : c.toNat ≤ 127
    · rw [utf8EncodeChar_ascii c h1]
      simp only [List.cons_append, List.nil_append]
      by_cases hdot : c = '.'
      · subst hdot
        simp
      · have hne_nat : c.toNat ≠ 46 := by
          intro heq
          apply hdot
          exact Char.ext (UInt32.eq_of_toBitVec_eq (BitVec.eq_of_toNat_eq heq))
        have hbn : (UInt8.ofNat c.toNat != 46) = true := by
          simp only [bne_iff_ne, ne_eq]
          intro hEq
          have h2 : (UInt8.ofNat c.toNat == UInt8.ofNat 46) = true := by simpa using hEq
          exact hne_nat ((ui8_beq_iff c.toNat 46 (by omega) (by omega)).1 h2)
        have hcn : (c != '.') = true := by simp [hdot]
        simp only [List.takeWhile_cons, hbn, hcn, ↓reduceIte]
        rw [utf8Encode_data_cons, utf8EncodeChar_ascii c h1, ih]
        rfl
    · have hcn : (c != '.') = true := by
        simp only [bne_iff_ne, ne_eq]
        intro heq
        subst heq
        have hdot_le : ('.' : Char).toNat ≤ 127 := by decide
        exact h1 hdot_le
      simp only [List.takeWhile_cons, hcn, ↓reduceIte]
      have hall_ne : ∀ b ∈ String.utf8EncodeChar c, (b != 46) = true := by
        intro b hb
        have hge := utf8EncodeChar_non_ascii_ge128 c h1 b hb
        simp only [bne_iff_ne, ne_eq]
        intro hEq
        subst hEq
        have h46 : (46 : UInt8).toNat = 46 := rfl
        omega
      have hpre : ∀ (xs ys : List UInt8), (∀ b ∈ xs, (b != 46) = true) →
          (xs ++ ys).takeWhile (fun b => b != 46) = xs ++ ys.takeWhile (fun b => b != 46) := by
        intro xs ys hxs
        induction xs with
        | nil => rfl
        | cons x xs' ihx =>
          have hx : (x != 46) = true := hxs x (List.mem_cons.2 (Or.inl rfl))
          simp only [List.cons_append, List.takeWhile_cons, hx, ↓reduceIte]
          rw [ihx (fun b hb => hxs b (List.mem_cons.2 (Or.inr hb)))]
      rw [hpre (String.utf8EncodeChar c) cs.utf8Encode.data.toList hall_ne, ih, utf8Encode_data_cons]

private theorem char_isDigit_iff (c : Char) : c.isDigit = true ↔ 48 ≤ c.toNat ∧ c.toNat ≤ 57 := by
  unfold Char.isDigit
  simp only [Bool.and_eq_true, decide_eq_true_eq]
  rfl

private theorem takeWhile_utf8_digit : ∀ (l : List Char),
    l.utf8Encode.data.toList.takeWhile (fun b => 48 ≤ b && b ≤ 57) =
    (l.takeWhile Char.isDigit).utf8Encode.data.toList
  | [] => by simp
  | c :: cs => by
    rw [utf8Encode_data_cons]
    have ih := takeWhile_utf8_digit cs
    by_cases h1 : c.toNat ≤ 127
    · rw [utf8EncodeChar_ascii c h1]
      simp only [List.cons_append, List.nil_append]
      have hmod : (UInt8.ofNat c.toNat).toNat = c.toNat := by
        simp [Nat.mod_eq_of_lt (by omega : c.toNat < 256)]
      have hle_iff : (48 ≤ UInt8.ofNat c.toNat && UInt8.ofNat c.toNat ≤ 57) = true ↔ c.isDigit = true := by
        rw [char_isDigit_iff]
        simp only [Bool.and_eq_true, decide_eq_true_eq, UInt8.le_iff_toNat_le, hmod]
        rfl
      cases hd : c.isDigit with
      | false =>
        have hbf : (48 ≤ UInt8.ofNat c.toNat && UInt8.ofNat c.toNat ≤ 57) = false := by
          cases hb : (48 ≤ UInt8.ofNat c.toNat && UInt8.ofNat c.toNat ≤ 57)
          · rfl
          · exfalso; have := hle_iff.1 hb; rw [hd] at this; exact Bool.noConfusion this
        simp only [List.takeWhile_cons, hbf, hd, Bool.false_eq_true, ↓reduceIte, utf8Encode_data_nil]
      | true =>
        have hbt : (48 ≤ UInt8.ofNat c.toNat && UInt8.ofNat c.toNat ≤ 57) = true := hle_iff.2 hd
        simp only [List.takeWhile_cons, hbt, hd, ↓reduceIte]
        rw [utf8Encode_data_cons, utf8EncodeChar_ascii c h1, ih]
        rfl
    · have hdf : c.isDigit = false := by
        cases hd : c.isDigit
        · rfl
        · exfalso; have := (char_isDigit_iff c).1 hd; omega
      cases hcs : String.utf8EncodeChar c with
      | nil => exact False.elim (utf8EncodeChar_ne_nil c hcs)
      | cons b0 bs0 =>
        have hge : 128 ≤ b0.toNat :=
          utf8EncodeChar_non_ascii_ge128 c h1 b0 (by rw [hcs]; exact List.mem_cons.2 (Or.inl rfl))
        have hbf : (48 ≤ b0 && b0 ≤ 57) = false := by
          simp only [Bool.and_eq_false_iff, decide_eq_false_iff_not, UInt8.le_iff_toNat_le]
          right
          have h57 : (57 : UInt8).toNat = 57 := rfl
          omega
        simp only [List.cons_append, List.takeWhile_cons, hbf, hdf, Bool.false_eq_true, ↓reduceIte,
          utf8Encode_data_nil]

private theorem byteKeyOf_sound {isReg : Bool} {n k : String}
    (h : bytesEq (byteKeyOf isReg n.toByteArray.data.toList) k.toByteArray.data.toList = true) :
    keyOf isReg n = k.toList := by
  have heq := bytesEq_eq_true h
  rw [string_bytes_eq_utf8Encode n, string_bytes_eq_utf8Encode k] at heq
  have hutf : (keyOf isReg n).utf8Encode.data.toList = k.toList.utf8Encode.data.toList := by
    cases isReg with
    | false =>
      simp only [byteKeyOf, keyOf, Bool.false_eq_true, ↓reduceIte] at heq ⊢
      rw [← takeWhile_utf8_digit n.toList]
      exact heq
    | true =>
      simp only [byteKeyOf, keyOf, ↓reduceIte] at heq ⊢
      rw [← takeWhile_utf8_dot n.toList]
      exact heq
  have hstr : String.ofList (keyOf isReg n) = String.ofList k.toList := by
    apply string_eq_of_bytes_eq
    simpa [String.toByteArray_ofList] using hutf
  have hlist := congrArg String.toList hstr
  simpa [String.toList_ofList] using hlist

/-! #### Structural lemmas on `checkNumsBytes` and `checkGroupsBytes` -/

private theorem checkNumsBytes_spec : ∀ {isReg : Bool} {pfxB keyB : List UInt8}
    {nums : List String} {secs rest : List Sec},
    checkNumsBytes isReg pfxB keyB nums secs = some rest →
    ∃ pre, secs = pre ++ rest ∧
      ∀ s ∈ pre, ∃ n ∈ nums,
        bytesEq (byteKeyOf isReg n.toByteArray.data.toList) keyB = true ∧
        bytesPfxSuf pfxB n.toByteArray.data.toList s.id.toByteArray.data.toList = true
  | _, _, _, [], secs, rest, h => by
    simp only [checkNumsBytes, Option.some.injEq] at h
    subst h
    exact ⟨[], rfl, fun _ hs => by simp at hs⟩
  | _, _, _, _ :: _, [], _, h => by simp [checkNumsBytes] at h
  | isReg, pfxB, keyB, n :: ns, s :: ss, rest, h => by
    simp only [checkNumsBytes] at h
    split at h
    · rename_i hchk
      simp only [Bool.and_eq_true] at hchk
      obtain ⟨pre, hss, hpre⟩ := checkNumsBytes_spec h
      refine ⟨s :: pre, by rw [hss]; rfl, ?_⟩
      intro s' hs'
      rcases List.mem_cons.1 hs' with rfl | hs''
      · exact ⟨n, List.mem_cons.2 (Or.inl rfl), hchk.1, hchk.2⟩
      · obtain ⟨n', hn', h1, h2⟩ := hpre s' hs''
        exact ⟨n', List.mem_cons.2 (Or.inr hn'), h1, h2⟩
    · simp at h

private theorem checkGroupsBytes_cons_inv {isReg : Bool} {pfxB : List UInt8}
    {prev : Option (List UInt8)} {g : Group} {gs : List Group} {ss : List Sec}
    (h : checkGroupsBytes isReg pfxB prev (g :: gs) ss = true) :
    (∀ pk, prev = some pk → bytesLt pk g.key.toByteArray.data.toList = true) ∧
    ∃ rest, checkNumsBytes isReg pfxB g.key.toByteArray.data.toList g.nums ss = some rest ∧
      checkGroupsBytes isReg pfxB (some g.key.toByteArray.data.toList) gs rest = true := by
  unfold checkGroupsBytes at h
  dsimp only at h
  cases prev with
  | none =>
    simp only [↓reduceIte] at h
    cases hnums : checkNumsBytes isReg pfxB g.key.toByteArray.data.toList g.nums ss with
    | none => simp [hnums] at h
    | some rest =>
      simp only [hnums] at h
      exact ⟨(fun _ hp => nomatch hp), rest, rfl, h⟩
  | some pk =>
    cases hord : bytesLt pk g.key.toByteArray.data.toList with
    | false => simp [hord] at h
    | true =>
      simp only [hord, ↓reduceIte] at h
      cases hnums : checkNumsBytes isReg pfxB g.key.toByteArray.data.toList g.nums ss with
      | none => simp [hnums] at h
      | some rest =>
        simp only [hnums] at h
        refine ⟨fun pk' hp => ?_, rest, rfl, h⟩
        injection hp with hp'
        subst hp'
        exact hord

private theorem checkGroupsBytes_mem : ∀ {isReg : Bool} {pfx : String}
    {prev : Option (List UInt8)} {groups : List Group} {secs : List Sec},
    checkGroupsBytes isReg pfx.toByteArray.data.toList prev groups secs = true →
    ∀ s ∈ secs, ∃ g ∈ groups, ∃ n ∈ g.nums, pfx ++ n = s.id ∧ keyOf isReg n = g.key.toList
  | _, _, _, [], [], _, _, hs => by simp at hs
  | _, _, _, [], _ :: _, h, _, _ => by simp [checkGroupsBytes] at h
  | _, _, _, g :: gs, ss, h, s, hs => by
    obtain ⟨_, rest, hnums, hrest⟩ := checkGroupsBytes_cons_inv h
    obtain ⟨pre, hss, hpre⟩ := checkNumsBytes_spec hnums
    rw [hss] at hs
    rcases List.mem_append.1 hs with hs_pre | hs_rest
    · obtain ⟨n, hn, hkeyB, hpfxB⟩ := hpre s hs_pre
      exact ⟨g, List.mem_cons.2 (Or.inl rfl), n, hn, bytesPfxSuf_sound hpfxB, byteKeyOf_sound hkeyB⟩
    · obtain ⟨g', hg', n', hn', hid, hkey⟩ := checkGroupsBytes_mem hrest s hs_rest
      exact ⟨g', List.mem_cons.2 (Or.inr hg'), n', hn', hid, hkey⟩

private theorem checkGroupsBytes_ascending : ∀ {isReg : Bool} {pfxB : List UInt8}
    {prev : Option (List UInt8)} {groups : List Group} {secs : List Sec},
    checkGroupsBytes isReg pfxB prev groups secs = true →
    (∀ pk, prev = some pk → ∀ g, groups.head? = some g → bytesLt pk g.key.toByteArray.data.toList = true) ∧
    ascending (groups.map (·.key.toList)) = true
  | _, _, _, [], [], _ => ⟨fun _ _ _ h => by simp at h, rfl⟩
  | _, _, _, [], _ :: _, h => by simp [checkGroupsBytes] at h
  | _, _, _, g :: gs, _, h => by
    obtain ⟨hord, _, _, hrest⟩ := checkGroupsBytes_cons_inv h
    obtain ⟨hnext, hasc_gs⟩ := checkGroupsBytes_ascending hrest
    refine ⟨?_, ?_⟩
    · intro pk hpk g' hg'
      simp only [List.head?_cons, Option.some.injEq] at hg'
      subst hg'
      exact hord pk hpk
    · cases gs with
      | nil => rfl
      | cons g2 gs2 =>
        have hltB := hnext g.key.toByteArray.data.toList rfl g2 rfl
        have hlt : g.key.toList < g2.key.toList := bytesLt_sound hltB
        simp only [List.map_cons, ascending, Bool.and_eq_true, decide_eq_true_eq]
        exact ⟨hlt, hasc_gs⟩

/-- Non-strict order `a ≤ b` defined as `¬ (b < a)` on `List Char`. -/
private def keyLe (a b : List Char) : Prop := ¬ (b < a)

private theorem keyLe_refl (a : List Char) : keyLe a a :=
  listChar_lt_irrefl a

private theorem keyLe_of_lt {a b : List Char} (h : a < b) : keyLe a b :=
  fun hba => listChar_lt_irrefl a (listChar_lt_trans h hba)

private theorem keyLe_trans {a b c : List Char} (hab : keyLe a b) (hbc : keyLe b c) : keyLe a c := by
  intro hca
  rcases listChar_lt_total a b with h1 | rfl | h1
  · exact hbc (listChar_lt_trans hca h1)
  · exact hbc hca
  · exact hab h1

private theorem lt_of_keyLe_of_lt {a b c : List Char} (hab : keyLe a b) (hbc : b < c) : a < c := by
  rcases listChar_lt_total a b with h1 | rfl | h1
  · exact listChar_lt_trans h1 hbc
  · exact hbc
  · exact False.elim (hab h1)

private theorem lt_of_lt_of_keyLe {a b c : List Char} (hab : a < b) (hbc : keyLe b c) : a < c := by
  rcases listChar_lt_total b c with h1 | rfl | h1
  · exact listChar_lt_trans hab h1
  · exact hab
  · exact False.elim (hbc h1)

private theorem ascending_head_le : ∀ {x : List Char} {xs : List (List Char)},
    ascending (x :: xs) = true → ∀ y ∈ x :: xs, keyLe x y
  | _, [], _, y, hy => by
    simp only [List.mem_singleton] at hy
    subst hy
    exact keyLe_refl _
  | _, z :: zs, hasc, y, hy => by
    simp only [ascending, Bool.and_eq_true, decide_eq_true_eq] at hasc
    rcases List.mem_cons.1 hy with rfl | hy'
    · exact keyLe_refl _
    · exact keyLe_trans (keyLe_of_lt hasc.1) (ascending_head_le hasc.2 y hy')

private theorem ascending_le_last : ∀ {xs : List (List Char)} {last : List Char},
    ascending xs = true → xs.getLast? = some last → ∀ y ∈ xs, keyLe y last
  | [], _, _, hlast, _, _ => by simp at hlast
  | [_], last, _, hlast, y, hy => by
    simp only [List.getLast?_singleton, Option.some.injEq] at hlast
    simp only [List.mem_singleton] at hy
    subst hlast; subst hy
    exact keyLe_refl _
  | _ :: z :: zs, last, hasc, hlast, y, hy => by
    simp only [ascending, Bool.and_eq_true, decide_eq_true_eq] at hasc
    have hlast' : (z :: zs).getLast? = some last := by
      simpa using hlast
    have hz_le : keyLe z last := ascending_le_last hasc.2 hlast' z (List.mem_cons.2 (Or.inl rfl))
    rcases List.mem_cons.1 hy with rfl | hy'
    · exact keyLe_trans (keyLe_of_lt hasc.1) hz_le
    · exact ascending_le_last hasc.2 hlast' y hy'

private theorem string_append_left_cancel {p a b : String} (h : p ++ a = p ++ b) : a = b := by
  have hlist : (p ++ a).toList = (p ++ b).toList := congrArg String.toList h
  rw [String.toList_append, String.toList_append] at hlist
  have heq : a.toList = b.toList := List.append_cancel_left hlist
  exact String.toList_inj.1 heq

/-- If `groups` validly indexes `secs`, every section `s ∈ secs` appears in some group `g ∈ groups`
as a number `n ∈ g.nums` satisfying `pfx ++ n = s.id` and `keyOf isReg n = g.key.toList`. -/
theorem Group.indexes_mem {isReg : Bool} {pfx : String} {groups : List Group} {secs : List Sec}
    (hok : Group.indexes isReg pfx groups secs = true) {s : Sec} (hs : s ∈ secs) :
    ∃ g ∈ groups, ∃ n ∈ g.nums, pfx ++ n = s.id ∧ keyOf isReg n = g.key.toList :=
  checkGroupsBytes_mem hok s hs

/-- If `groups` validly indexes `secs`, the group keys strictly ascend in `List Char` order. -/
theorem Group.indexes_ascending {isReg : Bool} {pfx : String} {groups : List Group} {secs : List Sec}
    (hok : Group.indexes isReg pfx groups secs = true) :
    ascending (groups.map (·.key.toList)) = true :=
  (checkGroupsBytes_ascending hok).2

/-- Every section in an `IndexPart` whose id equals `p.pfx ++ num` lies in a group of `p` with key
`keyOf p.isReg num` and containing `num`. -/
theorem IndexPart.mem_group_of_sec (p : IndexPart) {s : Sec} {num : String}
    (hs : s ∈ p.secs) (hid : s.id = p.pfx ++ num) :
    ∃ g ∈ p.groups, num ∈ g.nums ∧ g.key.toList = keyOf p.isReg num := by
  obtain ⟨g, hg, n, hn, hnid, hkey⟩ := Group.indexes_mem p.ok hs
  have hne : n = num := string_append_left_cancel (hnid.trans hid)
  subst hne
  exact ⟨g, hg, hn, hkey.symm⟩

private theorem IndexPart.key_bounds (p : IndexPart) {g : Group} (hg : g ∈ p.groups) :
    keyLe p.firstKey g.key.toList ∧ keyLe g.key.toList p.lastKey := by
  have hasc : ascending (p.groups.map (·.key.toList)) = true := Group.indexes_ascending p.ok
  cases hgs : p.groups with
  | nil => simp [hgs] at hg
  | cons g0 gs =>
    rw [hgs] at hasc hg
    have hmem : g.key.toList ∈ (g0 :: gs).map (·.key.toList) := List.mem_map.2 ⟨g, hg, rfl⟩
    have hfirst : p.firstKey = g0.key.toList := by
      simp [IndexPart.firstKey, hgs]
    have hlo : keyLe p.firstKey g.key.toList := by
      rw [hfirst]
      exact ascending_head_le hasc g.key.toList hmem
    have hlast_ne : ((g0 :: gs).map (·.key.toList)) ≠ [] := by simp
    cases hgl : ((g0 :: gs).map (·.key.toList)).getLast? with
    | none =>
      exact False.elim (hlast_ne (List.getLast?_eq_none_iff.1 hgl))
    | some lk =>
      have hlast : p.lastKey = lk := by
        simp only [IndexPart.lastKey, hgs]
        rw [← List.getLast?_map, hgl]
        rfl
      have hhi : keyLe g.key.toList p.lastKey := by
        rw [hlast]
        exact ascending_le_last hasc hgl g.key.toList hmem
      exact ⟨hlo, hhi⟩

private theorem IndexPart.firstKey_le_lastKey (p : IndexPart) : keyLe p.firstKey p.lastKey := by
  cases hgs : p.groups with
  | nil =>
    simp [IndexPart.firstKey, IndexPart.lastKey, hgs]
    exact keyLe_refl []
  | cons g0 gs =>
    have hg0 : g0 ∈ p.groups := by simp [hgs]
    have h := p.key_bounds hg0
    exact keyLe_trans h.1 h.2

private theorem chained_step : ∀ {ps : List IndexPart} {j : Nat},
    chained ps = true → (h1 : j + 1 < ps.length) →
    keyLe ps[j].lastKey ps[j + 1].firstKey
  | [], _, hc, _ => by simp [chained] at hc
  | [_], _, _, h1 => by simp at h1
  | _ :: _ :: _, 0, hc, _ => by
    simp only [chained, Bool.and_eq_true, Bool.not_eq_true', decide_eq_false_iff_not] at hc
    exact hc.1.2
  | _ :: b :: t, j + 1, hc, h1 => by
    simp only [chained, Bool.and_eq_true] at hc
    exact chained_step (ps := b :: t) (j := j) hc.2 (Nat.lt_of_succ_lt_succ h1)

private theorem chained_keys_mono {ps : List IndexPart} (hc : chained ps = true)
    {a b : Nat} (hab : a ≤ b) (hb : b < ps.length) :
    keyLe ps[a].firstKey ps[b].firstKey ∧ keyLe ps[a].lastKey ps[b].lastKey := by
  induction b with
  | zero =>
    have ha : a = 0 := Nat.le_zero.1 hab
    subst ha
    exact ⟨keyLe_refl _, keyLe_refl _⟩
  | succ b ih =>
    rcases Nat.eq_or_lt_of_le hab with rfl | hlt
    · exact ⟨keyLe_refl _, keyLe_refl _⟩
    · have hab' : a ≤ b := Nat.le_of_lt_succ hlt
      have hb' : b < ps.length := Nat.lt_trans (Nat.lt_succ_self b) hb
      obtain ⟨hf, hl⟩ := ih hab' hb'
      have hstep : keyLe ps[b].lastKey ps[b + 1].firstKey := chained_step hc hb
      have hb_fl : keyLe ps[b].firstKey ps[b].lastKey := ps[b].firstKey_le_lastKey
      have hb1_fl : keyLe ps[b + 1].firstKey ps[b + 1].lastKey := ps[b + 1].firstKey_le_lastKey
      exact ⟨keyLe_trans hf (keyLe_trans hb_fl hstep), keyLe_trans hl (keyLe_trans hstep hb1_fl)⟩

/-- Structural soundness of `Index.lacks`: if `x.lacks num i n = true`, then no section in any
part of `x` has identifier `x.pfx ++ num`. -/
theorem Index.lacks_sound {x : Index} {num : String} {i n : Nat}
    (hl : x.lacks num i n = true) :
    ∀ p ∈ x.parts, ∀ s ∈ p.secs, s.id ≠ x.pfx ++ num := by
  intro p hp s hs hid
  have hxok := x.ok
  simp only [Bool.and_eq_true, List.all_eq_true, beq_iff_eq] at hxok
  obtain ⟨⟨hmeta, _⟩, hchain⟩ := hxok
  obtain ⟨hreg, hpfx⟩ := hmeta p hp
  have hid' : s.id = p.pfx ++ num := by simpa [hpfx] using hid
  obtain ⟨g, hg, hnum_mem, hgkey⟩ := p.mem_group_of_sec hs hid'
  have hgkey' : g.key.toList = keyOf x.isReg num := by simpa [hreg] using hgkey
  obtain ⟨hfirst_le, hle_last⟩ := p.key_bounds hg
  rw [hgkey'] at hfirst_le hle_last
  obtain ⟨j, hj_lt, hjp⟩ := List.mem_iff_getElem.1 hp
  unfold Index.lacks at hl
  simp only [Bool.and_eq_true, Bool.or_eq_true, beq_iff_eq, List.all_eq_true] at hl
  obtain ⟨⟨hbefore, hafter⟩, hwindow⟩ := hl
  let k := keyOf x.isReg num
  by_cases hji : j < i
  · have hi_ne : i ≠ 0 := Nat.ne_of_gt (Nat.lt_of_le_of_lt (Nat.zero_le j) hji)
    rcases hbefore with hi0 | hprev
    · exact hi_ne hi0
    · cases hq : x.parts[i - 1]? with
      | none => simp [hq] at hprev
      | some q =>
        simp only [hq, Option.map_some, Option.getD_some, decide_eq_true_eq] at hprev
        have him1_lt : i - 1 < x.parts.length := by
          cases Decidable.em (i - 1 < x.parts.length) with
          | inl h => exact h
          | inr h =>
            have hnone : x.parts[i - 1]? = none := List.getElem?_eq_none (Nat.le_of_not_lt h)
            simp [hnone] at hq
        have hq_eq : x.parts[i - 1] = q := by
          rw [List.getElem?_eq_getElem him1_lt] at hq
          exact Option.some.inj hq
        have hj_le : j ≤ i - 1 := Nat.le_sub_one_of_lt hji
        have hmono := (chained_keys_mono hchain hj_le him1_lt).2
        rw [hjp, hq_eq] at hmono
        have hlt : k < k := lt_of_keyLe_of_lt (keyLe_trans hle_last hmono) hprev
        exact listChar_lt_irrefl k hlt
  · have hij : i ≤ j := Nat.le_of_not_lt hji
    by_cases hjn : j < i + n
    · have hp_win : p ∈ (x.parts.drop i).take n := by
        have hsub : j - i < ((x.parts.drop i).take n).length := by
          simp only [List.length_take, List.length_drop]
          exact Nat.lt_min.2 ⟨Nat.sub_lt_left_of_lt_add hij hjn, Nat.sub_lt_sub_right hij hj_lt⟩
        have hget : ((x.parts.drop i).take n)[j - i] = p := by
          simp only [List.getElem_take, List.getElem_drop]
          have hadd : i + (j - i) = j := Nat.add_sub_cancel' hij
          simpa [hadd] using hjp
        rw [← hget]
        exact List.getElem_mem hsub
      have hchk := hwindow p hp_win g hg
      simp only [bne_iff_ne, ne_eq, Bool.not_eq_true'] at hchk
      rcases hchk with hneq | hnotmem
      · exact hneq hgkey'
      · simp [hnum_mem] at hnotmem
    · have hin_le : i + n ≤ j := Nat.le_of_not_lt hjn
      have hin_lt : i + n < x.parts.length := Nat.lt_of_le_of_lt hin_le hj_lt
      have hq : x.parts[i + n]? = some x.parts[i + n] := List.getElem?_eq_getElem hin_lt
      simp only [hq, Option.map_some, Option.getD_some, decide_eq_true_eq] at hafter
      have hmono := (chained_keys_mono hchain hin_le hj_lt).1
      rw [hjp] at hmono
      have hlt : k < k := lt_of_lt_of_keyLe (lt_of_lt_of_keyLe hafter hmono) hfirst_le
      exact listChar_lt_irrefl k hlt

end IndianLaw
