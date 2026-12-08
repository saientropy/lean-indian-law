import IndianLaw.Kernel.Basic
import IndianLaw.Kernel.Index

/-! Directorate General of Foreign Trade (DGFT) — Indexed Enactment Shard (1 enactment(s), 8 sections). -/

open IndianLaw

namespace IndianLaw.Regulators.Dgft.Idx.REG_DGFT_dgftnotifications63re2010200914
noncomputable def pfx0 : String := "/in/reg/dgft/REG_DGFT_dgftnotifications63re2010200914/s"
noncomputable def s_1 : Sec := ⟨pfx0 ++ "1", .inForce, []⟩
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, []⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, []⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce)]⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, []⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, []⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, []⟩
noncomputable def s_8 : Sec := ⟨pfx0 ++ "8", .inForce, []⟩
noncomputable def secs0 : List Sec := [s_1, s_2, s_3, s_4, s_5, s_6, s_7, s_8]
noncomputable def groups0 : List Group := [⟨"1", ["1"]⟩, ⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Dgft.Idx.REG_DGFT_dgftnotifications63re2010200914
