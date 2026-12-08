import IndianLaw.Kernel.Basic
import IndianLaw.Kernel.Index

/-! NCT of Delhi — Indexed Enactment Shard (1 enactment(s), 26 sections). -/

open IndianLaw

namespace States.DL.Idx.IND_state_14041
noncomputable def pfx0 : String := "/in/state/delhi/IND_state_14041/s"
noncomputable def s_preamble : Sec := ⟨pfx0 ++ "preamble", .inForce, []⟩
noncomputable def s_1 : Sec := ⟨pfx0 ++ "1", .inForce, [("1", .inForce), ("1/b", .inForce), ("2", .inForce)]⟩
noncomputable def s_10 : Sec := ⟨pfx0 ++ "10", .inForce, [("2", .inForce), ("3", .inForce), ("2", .inForce)]⟩
noncomputable def s_11 : Sec := ⟨pfx0 ++ "11", .inForce, [("b", .inForce), ("2", .inForce)]⟩
noncomputable def s_12 : Sec := ⟨pfx0 ++ "12", .inForce, [("a", .inForce), ("v", .inForce), ("b", .inForce), ("m", .inForce), ("2", .inForce), ("2/i", .inForce), ("2", .inForce), ("2/m", .inForce), ("1", .inForce), ("4", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce), ("6", .inForce), ("1", .inForce), ("2", .inForce), ("2/ep", .inForce), ("5", .inForce), ("6", .inForce), ("7", .inForce), ("8", .inForce), ("9", .inForce), ("10", .inForce), ("12", .inForce), ("2", .inForce), ("2/w", .inForce), ("2/w/V", .inForce), ("2/tw", .inForce), ("2/tw/IT", .inForce), ("2", .inForce), ("3", .inForce), ("3/n", .inForce), ("4", .inForce), ("2", .inForce), ("2/IT", .inForce), ("2", .inForce), ("1", .inForce), ("2", .inForce), ("1", .inForce), ("2", .inForce), ("2", .inForce)]⟩
noncomputable def s_13 : Sec := ⟨pfx0 ++ "13", .inForce, []⟩
noncomputable def s_14 : Sec := ⟨pfx0 ++ "14", .inForce, [("1", .inForce), ("2", .inForce)]⟩
noncomputable def s_15 : Sec := ⟨pfx0 ++ "15", .inForce, [("b", .inForce)]⟩
noncomputable def s_16 : Sec := ⟨pfx0 ++ "16", .inForce, []⟩
noncomputable def s_17 : Sec := ⟨pfx0 ++ "17", .inForce, [("2", .inForce), ("2/m", .inForce), ("2/w", .inForce)]⟩
noncomputable def s_17B : Sec := ⟨pfx0 ++ "17B", .inForce, [("1", .inForce), ("2", .inForce)]⟩
noncomputable def s_18 : Sec := ⟨pfx0 ++ "18", .inForce, [("1", .inForce), ("1/a", .inForce), ("1/e", .inForce), ("1/f", .inForce), ("1/ga", .inForce), ("1/h", .inForce), ("1/i", .inForce), ("1/k", .inForce), ("3", .inForce)]⟩
noncomputable def s_19 : Sec := ⟨pfx0 ++ "19", .inForce, [("1", .inForce), ("2", .inForce), ("2/T", .inForce), ("2/sr", .inForce), ("3", .inForce)]⟩
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, [("11", .inForce), ("12", .inForce), ("2", .inForce), ("2/a", .inForce), ("3", .inForce), ("3", .inForce)]⟩
noncomputable def s_20 : Sec := ⟨pfx0 ++ "20", .inForce, []⟩
noncomputable def s_21 : Sec := ⟨pfx0 ++ "21", .inForce, []⟩
noncomputable def s_22 : Sec := ⟨pfx0 ++ "22", .inForce, []⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, []⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, []⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, [("a", .inForce)]⟩
noncomputable def s_6AA : Sec := ⟨pfx0 ++ "6AA", .inForce, [("3", .inForce), ("3/a", .inForce), ("3/b", .inForce), ("5", .inForce), ("6", .inForce), ("7", .inForce), ("9", .inForce)]⟩
noncomputable def s_6B : Sec := ⟨pfx0 ++ "6B", .inForce, [("2", .inForce), ("2/a", .inForce), ("2/a/i", .inForce), ("2/a/ii", .inForce), ("2/b", .inForce), ("2/b/ii", .inForce)]⟩
noncomputable def s_6BB : Sec := ⟨pfx0 ++ "6BB", .inForce, [("2", .inForce), ("3", .inForce), ("4", .inForce), ("5", .inForce)]⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, [("4", .inForce)]⟩
noncomputable def s_8 : Sec := ⟨pfx0 ++ "8", .inForce, [("a", .inForce)]⟩
noncomputable def s_9 : Sec := ⟨pfx0 ++ "9", .inForce, [("a", .inForce), ("a/i", .inForce), ("a/ii", .inForce)]⟩
noncomputable def secs0 : List Sec := [s_preamble, s_1, s_10, s_11, s_12, s_13, s_14, s_15, s_16, s_17, s_17B, s_18, s_19, s_2, s_20, s_21, s_22, s_3, s_4, s_6, s_6AA, s_6B, s_6BB, s_7, s_8, s_9]
noncomputable def groups0 : List Group := [⟨"", ["preamble"]⟩, ⟨"1", ["1"]⟩, ⟨"10", ["10"]⟩, ⟨"11", ["11"]⟩, ⟨"12", ["12"]⟩, ⟨"13", ["13"]⟩, ⟨"14", ["14"]⟩, ⟨"15", ["15"]⟩, ⟨"16", ["16"]⟩, ⟨"17", ["17", "17B"]⟩, ⟨"18", ["18"]⟩, ⟨"19", ["19"]⟩, ⟨"2", ["2"]⟩, ⟨"20", ["20"]⟩, ⟨"21", ["21"]⟩, ⟨"22", ["22"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"6", ["6", "6AA", "6B", "6BB"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end States.DL.Idx.IND_state_14041
