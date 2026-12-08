import IndianLaw.Kernel.Basic
import States.BR.S5

/-! Bihar — Verified Sound Cross-References Shard 4 (5 references). -/

namespace States.BR.R4
open IndianLaw

noncomputable def refs_0 : List Ref := [
  ⟨⟨States.BR.S5.IND_state_8243_s_19, "", none⟩, ⟨States.BR.S5.IND_state_8243_s_42, "", none⟩⟩,
  ⟨⟨States.BR.S5.IND_state_8243_s_20, "", none⟩, ⟨States.BR.S5.IND_state_8243_s_20, "1", (some 0)⟩⟩,
  ⟨⟨States.BR.S5.IND_state_8243_s_36, "", none⟩, ⟨States.BR.S5.IND_state_8243_s_35, "", none⟩⟩,
  ⟨⟨States.BR.S5.IND_state_8243_s_4, "", none⟩, ⟨States.BR.S5.IND_state_8243_s_3, "", none⟩⟩,
  ⟨⟨States.BR.S5.IND_state_8243_s_47, "", none⟩, ⟨States.BR.S5.IND_state_8243_s_47, "1", (some 0)⟩⟩
]
theorem refs_0_ok : refs_0.all Ref.ok = true := by decide +kernel

noncomputable def allRefs : List Ref := refs_0
theorem allRefs_ok : allRefs.all Ref.ok = true := refs_0_ok
theorem allRefs_sound : ∀ r ∈ allRefs, r.src.sec.has r.src.path = true ∧ r.dst.sec.live r.dst.path = true :=
  Ref.all_sound allRefs_ok

end States.BR.R4
