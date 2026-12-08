import IndianLaw.Kernel.Basic
import IndianLaw.Kernel.Index

/-! Chandigarh — Indexed Enactment IND_state_15479 Part 1 (16 sections). -/

open IndianLaw

namespace States.CH.Idx.IND_state_15479
noncomputable def pfx1 : String := "/in/state/chandigarh/IND_state_15479/s"
noncomputable def s_84 : Sec := ⟨pfx1 ++ "84", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce)]⟩
noncomputable def s_85 : Sec := ⟨pfx1 ++ "85", .inForce, [("1", .inForce), ("2", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("3", .inForce), ("3/a", .inForce), ("3/b", .inForce), ("3/c", .inForce), ("3/d", .inForce), ("3/e", .inForce), ("3/f", .inForce), ("4", .inForce)]⟩
noncomputable def s_86 : Sec := ⟨pfx1 ++ "86", .inForce, [("1", .inForce), ("1/a", .inForce), ("1/b", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce), ("5", .inForce), ("6", .inForce), ("7", .inForce), ("7/a", .inForce), ("7/b", .inForce), ("7/c", .inForce)]⟩
noncomputable def s_87 : Sec := ⟨pfx1 ++ "87", .inForce, [("1", .inForce), ("1/a", .inForce), ("1/b", .inForce), ("1/c", .inForce), ("2", .inForce), ("3", .inForce), ("3/a", .inForce), ("3/b", .inForce), ("3/b/i", .inForce), ("3/b/ii", .inForce)]⟩
noncomputable def s_89 : Sec := ⟨pfx1 ++ "89", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce), ("5", .inForce), ("5/a", .inForce), ("5/b", .inForce)]⟩
noncomputable def s_9 : Sec := ⟨pfx1 ++ "9", .inForce, [("a", .inForce), ("b", .inForce), ("2", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("2/b/i", .inForce), ("2/b/ii", .inForce), ("2/b/iii", .inForce), ("2/b/iv", .inForce), ("2/c", .inForce)]⟩
noncomputable def s_90 : Sec := ⟨pfx1 ++ "90", .inForce, [("1", .inForce), ("1/a", .inForce), ("1/b", .inForce), ("2", .inForce)]⟩
noncomputable def s_91 : Sec := ⟨pfx1 ++ "91", .inForce, [("1", .inForce), ("1/a", .inForce), ("1/b", .inForce), ("1/c", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce)]⟩
noncomputable def s_92 : Sec := ⟨pfx1 ++ "92", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce), ("3/a", .inForce), ("3/b", .inForce), ("3/c", .inForce), ("4", .inForce), ("5", .inForce), ("6", .inForce)]⟩
noncomputable def s_93 : Sec := ⟨pfx1 ++ "93", .inForce, []⟩
noncomputable def s_94 : Sec := ⟨pfx1 ++ "94", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce), ("4/a", .inForce), ("4/b", .inForce), ("4/c", .inForce), ("4/d", .inForce), ("5", .inForce), ("6", .inForce)]⟩
noncomputable def s_95 : Sec := ⟨pfx1 ++ "95", .inForce, [("1", .inForce), ("2", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("3", .inForce), ("4", .inForce), ("4/a", .inForce), ("4/b", .inForce), ("4/c", .inForce), ("5", .inForce), ("6", .inForce), ("7", .inForce)]⟩
noncomputable def s_96 : Sec := ⟨pfx1 ++ "96", .inForce, [("1", .inForce), ("1/a", .inForce), ("1/b", .inForce), ("1/b/i", .inForce), ("1/b/ii", .inForce), ("2", .inForce), ("3", .inForce)]⟩
noncomputable def s_97 : Sec := ⟨pfx1 ++ "97", .inForce, [("1", .inForce), ("2", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("3", .inForce), ("4", .inForce), ("5", .inForce), ("6", .inForce)]⟩
noncomputable def s_98 : Sec := ⟨pfx1 ++ "98", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce), ("5", .inForce), ("6", .inForce), ("6/a", .inForce), ("6/b", .inForce), ("7", .inForce), ("8", .inForce), ("8/a", .inForce), ("8/b", .inForce)]⟩
noncomputable def s_99 : Sec := ⟨pfx1 ++ "99", .inForce, [("1", .inForce), ("2", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("2/c", .inForce), ("3", .inForce), ("4", .inForce), ("5", .inForce), ("6", .inForce), ("6/a", .inForce), ("6/b", .inForce), ("7", .inForce), ("8", .inForce), ("9", .inForce), ("10", .inForce)]⟩
noncomputable def secs1 : List Sec := [s_84, s_85, s_86, s_87, s_89, s_9, s_90, s_91, s_92, s_93, s_94, s_95, s_96, s_97, s_98, s_99]
noncomputable def groups1 : List Group := [⟨"84", ["84"]⟩, ⟨"85", ["85"]⟩, ⟨"86", ["86"]⟩, ⟨"87", ["87"]⟩, ⟨"89", ["89"]⟩, ⟨"9", ["9"]⟩, ⟨"90", ["90"]⟩, ⟨"91", ["91"]⟩, ⟨"92", ["92"]⟩, ⟨"93", ["93"]⟩, ⟨"94", ["94"]⟩, ⟨"95", ["95"]⟩, ⟨"96", ["96"]⟩, ⟨"97", ["97"]⟩, ⟨"98", ["98"]⟩, ⟨"99", ["99"]⟩]
noncomputable def part1 : IndexPart := ⟨false, pfx1, pfx1 ++ "83", "", secs1, groups1, by decide +kernel⟩
end States.CH.Idx.IND_state_15479
