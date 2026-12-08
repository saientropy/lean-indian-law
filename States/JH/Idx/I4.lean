import IndianLaw.Kernel.Basic
import IndianLaw.Kernel.Index

/-! Jharkhand — Indexed Enactment IND_state_7796 Part 1 (17 sections). -/

open IndianLaw

namespace States.JH.Idx.IND_state_7796
noncomputable def pfx1 : String := "/in/state/jharkhand/IND_state_7796/s"
noncomputable def s_82 : Sec := ⟨pfx1 ++ "82", .inForce, [("a", .inForce), ("b", .inForce)]⟩
noncomputable def s_83 : Sec := ⟨pfx1 ++ "83", .inForce, [("2", .inForce), ("3", .inForce)]⟩
noncomputable def s_84 : Sec := ⟨pfx1 ++ "84", .inForce, [("2", .inForce)]⟩
noncomputable def s_85 : Sec := ⟨pfx1 ++ "85", .inForce, [("i", .inForce), ("i/ii", .inForce), ("a", .inForce), ("b", .inForce), ("4", .inForce), ("5", .inForce)]⟩
noncomputable def s_86 : Sec := ⟨pfx1 ++ "86", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("e", .inForce), ("f", .inForce)]⟩
noncomputable def s_87 : Sec := ⟨pfx1 ++ "87", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("e", .inForce), ("ee", .inForce), ("f", .inForce), ("2", .inForce)]⟩
noncomputable def s_88 : Sec := ⟨pfx1 ++ "88", .inForce, []⟩
noncomputable def s_89 : Sec := ⟨pfx1 ++ "89", .inForce, [("2", .inForce)]⟩
noncomputable def s_9 : Sec := ⟨pfx1 ++ "9", .inForce, [("2", .inForce), ("3", .inForce), ("4", .inForce)]⟩
noncomputable def s_92 : Sec := ⟨pfx1 ++ "92", .inForce, []⟩
noncomputable def s_93 : Sec := ⟨pfx1 ++ "93", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("2", .inForce), ("3", .inForce)]⟩
noncomputable def s_94 : Sec := ⟨pfx1 ++ "94", .inForce, [("2", .inForce)]⟩
noncomputable def s_95 : Sec := ⟨pfx1 ++ "95", .inForce, [("3", .inForce), ("4", .inForce)]⟩
noncomputable def s_96 : Sec := ⟨pfx1 ++ "96", .inForce, [("a", .inForce), ("b", .inForce)]⟩
noncomputable def s_97 : Sec := ⟨pfx1 ++ "97", .inForce, []⟩
noncomputable def s_98 : Sec := ⟨pfx1 ++ "98", .inForce, [("a", .inForce), ("b", .inForce), ("b/i", .inForce), ("b/ii", .inForce), ("3", .inForce)]⟩
noncomputable def s_99 : Sec := ⟨pfx1 ++ "99", .inForce, []⟩
noncomputable def secs1 : List Sec := [s_82, s_83, s_84, s_85, s_86, s_87, s_88, s_89, s_9, s_92, s_93, s_94, s_95, s_96, s_97, s_98, s_99]
noncomputable def groups1 : List Group := [⟨"82", ["82"]⟩, ⟨"83", ["83"]⟩, ⟨"84", ["84"]⟩, ⟨"85", ["85"]⟩, ⟨"86", ["86"]⟩, ⟨"87", ["87"]⟩, ⟨"88", ["88"]⟩, ⟨"89", ["89"]⟩, ⟨"9", ["9"]⟩, ⟨"92", ["92"]⟩, ⟨"93", ["93"]⟩, ⟨"94", ["94"]⟩, ⟨"95", ["95"]⟩, ⟨"96", ["96"]⟩, ⟨"97", ["97"]⟩, ⟨"98", ["98"]⟩, ⟨"99", ["99"]⟩]
noncomputable def part1 : IndexPart := ⟨false, pfx1, pfx1 ++ "81", "", secs1, groups1, by decide +kernel⟩
end States.JH.Idx.IND_state_7796
