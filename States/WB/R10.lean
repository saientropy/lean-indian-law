import IndianLaw.Kernel.Basic
import States.WB.S9

/-! West Bengal — Verified Sound Cross-References Shard 10 (20 references). -/

namespace States.WB.R10
open IndianLaw

noncomputable def refs_0 : List Ref := [
  ⟨⟨States.WB.S9.IND_state_14514_s_1, "", none⟩, ⟨States.WB.S9.IND_state_14514_s_10, "2", (some 2)⟩⟩,
  ⟨⟨States.WB.S9.IND_state_14514_s_1, "", none⟩, ⟨States.WB.S9.IND_state_14514_s_9, "", none⟩⟩,
  ⟨⟨States.WB.S9.IND_state_14514_s_11, "", none⟩, ⟨States.WB.S9.IND_state_14514_s_10, "", none⟩⟩,
  ⟨⟨States.WB.S9.IND_state_14514_s_11, "", none⟩, ⟨States.WB.S9.IND_state_14514_s_10, "2", (some 2)⟩⟩,
  ⟨⟨States.WB.S9.IND_state_14514_s_11, "", none⟩, ⟨States.WB.S9.IND_state_14514_s_9, "", none⟩⟩,
  ⟨⟨States.WB.S9.IND_state_14514_s_13, "", none⟩, ⟨States.WB.S9.IND_state_14514_s_10, "", none⟩⟩,
  ⟨⟨States.WB.S9.IND_state_14514_s_13, "", none⟩, ⟨States.WB.S9.IND_state_14514_s_4, "", none⟩⟩,
  ⟨⟨States.WB.S9.IND_state_14514_s_13, "", none⟩, ⟨States.WB.S9.IND_state_14514_s_5, "", none⟩⟩,
  ⟨⟨States.WB.S9.IND_state_14514_s_13, "", none⟩, ⟨States.WB.S9.IND_state_14514_s_6, "", none⟩⟩,
  ⟨⟨States.WB.S9.IND_state_14514_s_13, "", none⟩, ⟨States.WB.S9.IND_state_14514_s_7, "", none⟩⟩,
  ⟨⟨States.WB.S9.IND_state_14514_s_13, "", none⟩, ⟨States.WB.S9.IND_state_14514_s_8, "", none⟩⟩,
  ⟨⟨States.WB.S9.IND_state_14514_s_13, "", none⟩, ⟨States.WB.S9.IND_state_14514_s_9, "", none⟩⟩,
  ⟨⟨States.WB.S9.IND_state_14514_s_14, "", none⟩, ⟨States.WB.S9.IND_state_14514_s_4, "", none⟩⟩,
  ⟨⟨States.WB.S9.IND_state_14514_s_14, "", none⟩, ⟨States.WB.S9.IND_state_14514_s_5, "", none⟩⟩,
  ⟨⟨States.WB.S9.IND_state_14514_s_2, "", none⟩, ⟨States.WB.S9.IND_state_14514_s_3, "", none⟩⟩,
  ⟨⟨States.WB.S9.IND_state_14514_s_2, "", none⟩, ⟨States.WB.S9.IND_state_14514_s_4, "", none⟩⟩,
  ⟨⟨States.WB.S9.IND_state_14514_s_2, "", none⟩, ⟨States.WB.S9.IND_state_14514_s_5, "", none⟩⟩,
  ⟨⟨States.WB.S9.IND_state_14514_s_3, "", none⟩, ⟨States.WB.S9.IND_state_14514_s_3, "2", (some 0)⟩⟩,
  ⟨⟨States.WB.S9.IND_state_14514_s_4, "", none⟩, ⟨States.WB.S9.IND_state_14514_s_4, "", none⟩⟩,
  ⟨⟨States.WB.S9.IND_state_14514_s_4, "", none⟩, ⟨States.WB.S9.IND_state_14514_s_5, "", none⟩⟩
]
theorem refs_0_ok : refs_0.all Ref.ok = true := by decide +kernel

noncomputable def allRefs : List Ref := refs_0
theorem allRefs_ok : allRefs.all Ref.ok = true := refs_0_ok
theorem allRefs_sound : ∀ r ∈ allRefs, r.src.sec.has r.src.path = true ∧ r.dst.sec.live r.dst.path = true :=
  Ref.all_sound allRefs_ok

end States.WB.R10
