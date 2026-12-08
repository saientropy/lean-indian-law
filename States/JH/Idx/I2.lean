import IndianLaw.Kernel.Basic
import IndianLaw.Kernel.Index

/-! Jharkhand — Indexed Enactment Shard (2 enactment(s), 19 sections). -/

open IndianLaw

namespace States.JH.Idx.IND_state_8325
noncomputable def pfx0 : String := "/in/state/jharkhand/IND_state_8325/s"
noncomputable def s_preamble : Sec := ⟨pfx0 ++ "preamble", .inForce, []⟩
noncomputable def s_1 : Sec := ⟨pfx0 ++ "1", .inForce, []⟩
noncomputable def s_10 : Sec := ⟨pfx0 ++ "10", .inForce, [("a", .inForce), ("2", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("2/c", .inForce), ("2/d", .inForce), ("2/e", .inForce)]⟩
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, [("2", .inForce), ("3", .inForce), ("4", .inForce), ("5", .inForce), ("6", .inForce), ("7", .inForce)]⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, [("a", .inForce), ("b", .inForce)]⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, []⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, [("b", .inForce), ("2", .inForce), ("2/a", .inForce)]⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, [("1", .inForce), ("1/i", .inForce), ("2", .inForce)]⟩
noncomputable def s_8 : Sec := ⟨pfx0 ++ "8", .inForce, []⟩
noncomputable def s_9 : Sec := ⟨pfx0 ++ "9", .inForce, []⟩
noncomputable def secs0 : List Sec := [s_preamble, s_1, s_10, s_2, s_3, s_5, s_6, s_7, s_8, s_9]
noncomputable def groups0 : List Group := [⟨"", ["preamble"]⟩, ⟨"1", ["1"]⟩, ⟨"10", ["10"]⟩, ⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end States.JH.Idx.IND_state_8325

namespace States.JH.Idx.IND_state_9940
noncomputable def pfx0 : String := "/in/state/jharkhand/IND_state_9940/s"
noncomputable def s_11 : Sec := ⟨pfx0 ++ "11", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce)]⟩
noncomputable def s_12 : Sec := ⟨pfx0 ++ "12", .inForce, [("i", .inForce), ("i/ii", .inForce), ("i/iii", .inForce), ("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("e", .inForce), ("f", .inForce), ("f/i", .inForce), ("f/ii", .inForce), ("f/iii", .inForce), ("f/iv", .inForce), ("f/i", .inForce), ("f/ii", .inForce)]⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, []⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce)]⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce), ("1", .inForce), ("1/i", .inForce), ("1/i/ii", .inForce), ("1/i/iii", .inForce), ("1/i/iv", .inForce), ("1/i/v", .inForce), ("1/i/vi", .inForce), ("1/i/vii", .inForce), ("1/i/viii", .inForce), ("2", .inForce), ("3", .inForce)]⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("e", .inForce), ("f", .inForce), ("g", .inForce)]⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, [("1", .inForce), ("1/a", .inForce), ("1/b", .inForce), ("1/c", .inForce), ("1/d", .inForce), ("2", .inForce), ("3", .inForce), ("3/a", .inForce), ("3/b", .inForce), ("3/c", .inForce), ("3/d", .inForce)]⟩
noncomputable def s_8 : Sec := ⟨pfx0 ++ "8", .inForce, [("i", .inForce), ("i/ii", .inForce), ("i/iii", .inForce), ("i/iv", .inForce), ("i/v", .inForce)]⟩
noncomputable def s_9 : Sec := ⟨pfx0 ++ "9", .inForce, [("A", .inForce), ("B", .inForce), ("C", .inForce), ("a", .inForce), ("a/i", .inForce), ("a/ii", .inForce), ("b", .inForce), ("c", .inForce), ("c/i", .inForce), ("c/ii", .inForce), ("c/iii", .inForce), ("c/i", .inForce), ("c/ii", .inForce), ("c/iii", .inForce), ("c/i", .inForce), ("c/ii", .inForce), ("c/iii", .inForce), ("c/iv", .inForce), ("c/v", .inForce), ("c/vi", .inForce), ("c/vii", .inForce), ("c/viii", .inForce), ("c/viii/A", .inForce), ("c/viii/B", .inForce), ("c/viii/A", .inForce), ("c/viii/C", .inForce)]⟩
noncomputable def secs0 : List Sec := [s_11, s_12, s_3, s_4, s_5, s_6, s_7, s_8, s_9]
noncomputable def groups0 : List Group := [⟨"11", ["11"]⟩, ⟨"12", ["12"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end States.JH.Idx.IND_state_9940
