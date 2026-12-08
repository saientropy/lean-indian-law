import IndianLaw.Kernel.Basic
import IndianLaw.Kernel.Index

/-! Tamil Nadu — Indexed Enactment IND_state_21391 Part 1 (10 sections). -/

open IndianLaw

namespace States.TN.Idx.IND_state_21391
noncomputable def pfx1 : String := "/in/state/tamil-nadu/IND_state_21391/s"
noncomputable def s_90 : Sec := ⟨pfx1 ++ "90", .inForce, []⟩
noncomputable def s_91 : Sec := ⟨pfx1 ++ "91", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce), ("5", .inForce)]⟩
noncomputable def s_92 : Sec := ⟨pfx1 ++ "92", .inForce, []⟩
noncomputable def s_93 : Sec := ⟨pfx1 ++ "93", .inForce, []⟩
noncomputable def s_94 : Sec := ⟨pfx1 ++ "94", .inForce, [("1", .inForce), ("2", .inForce)]⟩
noncomputable def s_95 : Sec := ⟨pfx1 ++ "95", .inForce, [("1", .inForce), ("2", .inForce)]⟩
noncomputable def s_96 : Sec := ⟨pfx1 ++ "96", .inForce, [("1", .inForce), ("1/b", .inForce), ("1/b/ii", .inForce), ("1/b/ii/A", .inForce), ("1/b/ii/B", .inForce), ("1/c", .inForce), ("2", .inForce)]⟩
noncomputable def s_97 : Sec := ⟨pfx1 ++ "97", .inForce, [("1", .inForce), ("1/i", .inForce), ("1/i/ii", .inForce), ("1/i/iii", .inForce), ("1/i/iv", .inForce), ("1/i/v", .inForce), ("1/b", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce), ("5", .inForce), ("6", .inForce)]⟩
noncomputable def s_98 : Sec := ⟨pfx1 ++ "98", .inForce, [("1", .inForce), ("2", .inForce)]⟩
noncomputable def s_99 : Sec := ⟨pfx1 ++ "99", .inForce, [("2", .inForce), ("3", .inForce), ("4", .inForce)]⟩
noncomputable def secs1 : List Sec := [s_90, s_91, s_92, s_93, s_94, s_95, s_96, s_97, s_98, s_99]
noncomputable def groups1 : List Group := [⟨"90", ["90"]⟩, ⟨"91", ["91"]⟩, ⟨"92", ["92"]⟩, ⟨"93", ["93"]⟩, ⟨"94", ["94"]⟩, ⟨"95", ["95"]⟩, ⟨"96", ["96"]⟩, ⟨"97", ["97"]⟩, ⟨"98", ["98"]⟩, ⟨"99", ["99"]⟩]
noncomputable def part1 : IndexPart := ⟨false, pfx1, pfx1 ++ "9", "", secs1, groups1, by decide +kernel⟩
end States.TN.Idx.IND_state_21391
