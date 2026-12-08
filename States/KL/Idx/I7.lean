import IndianLaw.Kernel.Basic
import IndianLaw.Kernel.Index

/-! Kerala — Indexed Enactment IND_state_17250 Part 2 (18 sections). -/

open IndianLaw

namespace States.KL.Idx.IND_state_17250
noncomputable def pfx2 : String := "/in/state/kerala/IND_state_17250/s"
noncomputable def s_82 : Sec := ⟨pfx2 ++ "82", .inForce, []⟩
noncomputable def s_83 : Sec := ⟨pfx2 ++ "83", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce)]⟩
noncomputable def s_84 : Sec := ⟨pfx2 ++ "84", .inForce, [("a", .inForce), ("b", .inForce)]⟩
noncomputable def s_85 : Sec := ⟨pfx2 ++ "85", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("e", .inForce), ("f", .inForce)]⟩
noncomputable def s_86 : Sec := ⟨pfx2 ++ "86", .inForce, [("1", .inForce), ("2", .inForce)]⟩
noncomputable def s_87 : Sec := ⟨pfx2 ++ "87", .inForce, []⟩
noncomputable def s_88 : Sec := ⟨pfx2 ++ "88", .inForce, [("1", .inForce), ("2", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("2/c", .inForce)]⟩
noncomputable def s_9 : Sec := ⟨pfx2 ++ "9", .inForce, []⟩
noncomputable def s_90 : Sec := ⟨pfx2 ++ "90", .inForce, [("1", .inForce), ("1/b", .inForce), ("1/b/ii", .inForce), ("1/b/iii", .inForce), ("1/c", .inForce), ("1/d", .inForce), ("1/e", .inForce), ("1/f", .inForce), ("1/g", .inForce)]⟩
noncomputable def s_91 : Sec := ⟨pfx2 ++ "91", .inForce, [("1", .inForce), ("1/a", .inForce), ("1/b", .inForce), ("1/c", .inForce), ("1/d", .inForce), ("1/e", .inForce), ("1/f", .inForce), ("1/g", .inForce), ("1/h", .inForce), ("1/i", .inForce), ("1/j", .inForce), ("1/k", .inForce), ("1/k/i", .inForce), ("1/k/ii", .inForce), ("1/k/iii", .inForce)]⟩
noncomputable def s_92 : Sec := ⟨pfx2 ++ "92", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce)]⟩
noncomputable def s_93 : Sec := ⟨pfx2 ++ "93", .inForce, [("1", .inForce)]⟩
noncomputable def s_94 : Sec := ⟨pfx2 ++ "94", .inForce, [("2", .inForce)]⟩
noncomputable def s_95 : Sec := ⟨pfx2 ++ "95", .inForce, []⟩
noncomputable def s_96 : Sec := ⟨pfx2 ++ "96", .inForce, [("1", .inForce), ("2", .inForce)]⟩
noncomputable def s_97 : Sec := ⟨pfx2 ++ "97", .inForce, []⟩
noncomputable def s_98 : Sec := ⟨pfx2 ++ "98", .inForce, [("1", .inForce), ("2", .inForce)]⟩
noncomputable def s_99 : Sec := ⟨pfx2 ++ "99", .inForce, []⟩
noncomputable def secs2 : List Sec := [s_82, s_83, s_84, s_85, s_86, s_87, s_88, s_9, s_90, s_91, s_92, s_93, s_94, s_95, s_96, s_97, s_98, s_99]
noncomputable def groups2 : List Group := [⟨"82", ["82"]⟩, ⟨"83", ["83"]⟩, ⟨"84", ["84"]⟩, ⟨"85", ["85"]⟩, ⟨"86", ["86"]⟩, ⟨"87", ["87"]⟩, ⟨"88", ["88"]⟩, ⟨"9", ["9"]⟩, ⟨"90", ["90"]⟩, ⟨"91", ["91"]⟩, ⟨"92", ["92"]⟩, ⟨"93", ["93"]⟩, ⟨"94", ["94"]⟩, ⟨"95", ["95"]⟩, ⟨"96", ["96"]⟩, ⟨"97", ["97"]⟩, ⟨"98", ["98"]⟩, ⟨"99", ["99"]⟩]
noncomputable def part2 : IndexPart := ⟨false, pfx2, pfx2 ++ "81", "", secs2, groups2, by decide +kernel⟩
end States.KL.Idx.IND_state_17250
