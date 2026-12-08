import IndianLaw.Kernel.Basic
import IndianLaw.Kernel.Index

/-! Reserve Bank of India (RBI) — Indexed Enactment Shard (1 enactment(s), 16 sections). -/

open IndianLaw

namespace IndianLaw.Regulators.Rbi.Idx.REG_RBI_rnbcmc010709full
noncomputable def pfx0 : String := "/in/reg/rbi/REG_RBI_rnbcmc010709full/s"
noncomputable def s_1 : Sec := ⟨pfx0 ++ "1", .inForce, []⟩
noncomputable def s_10 : Sec := ⟨pfx0 ++ "10", .inForce, []⟩
noncomputable def s_11 : Sec := ⟨pfx0 ++ "11", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("2", .inForce)]⟩
noncomputable def s_13 : Sec := ⟨pfx0 ++ "13", .inForce, []⟩
noncomputable def s_14 : Sec := ⟨pfx0 ++ "14", .inForce, [("2", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("2/c", .inForce), ("2/c/ii", .inForce)]⟩
noncomputable def s_15 : Sec := ⟨pfx0 ++ "15", .inForce, []⟩
noncomputable def s_16 : Sec := ⟨pfx0 ++ "16", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("e", .inForce), ("f", .inForce), ("g", .inForce), ("2", .inForce), ("3", .inForce), ("2", .inForce)]⟩
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, []⟩
noncomputable def s_22 : Sec := ⟨pfx0 ++ "22", .inForce, []⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce)]⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, []⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, []⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, []⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce), ("5", .inForce)]⟩
noncomputable def s_8 : Sec := ⟨pfx0 ++ "8", .inForce, []⟩
noncomputable def s_9 : Sec := ⟨pfx0 ++ "9", .inForce, [("a", .inForce), ("b", .inForce), ("b/i", .inForce), ("a", .inForce), ("b", .inForce), ("b/ii", .inForce), ("b", .inForce), ("c", .inForce), ("c/i", .inForce), ("c/ii", .inForce), ("c/i", .inForce), ("c/ii", .inForce), ("c/i", .inForce), ("c/ii", .inForce), ("c/iii", .inForce), ("c/iv", .inForce), ("c/v", .inForce), ("a", .inForce), ("a/i", .inForce), ("a/ii", .inForce), ("a/iii", .inForce), ("a/iv", .inForce), ("a/v", .inForce), ("b", .inForce), ("1", .inForce), ("1/a", .inForce), ("1/b", .inForce), ("1/b/ii", .inForce), ("1/c", .inForce), ("2", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("2/c", .inForce), ("2/d", .inForce), ("2/e", .inForce), ("2/f", .inForce), ("2", .inForce), ("2/d", .inForce), ("2", .inForce), ("2/i", .inForce), ("2/i/ii", .inForce), ("2/c", .inForce), ("2/d", .inForce), ("2/b", .inForce), ("2/b/i", .inForce), ("2/b/ii", .inForce), ("1", .inForce), ("1/a", .inForce), ("1/e", .inForce)]⟩
noncomputable def secs0 : List Sec := [s_1, s_10, s_11, s_13, s_14, s_15, s_16, s_2, s_22, s_3, s_4, s_5, s_6, s_7, s_8, s_9]
noncomputable def groups0 : List Group := [⟨"1", ["1"]⟩, ⟨"10", ["10"]⟩, ⟨"11", ["11"]⟩, ⟨"13", ["13"]⟩, ⟨"14", ["14"]⟩, ⟨"15", ["15"]⟩, ⟨"16", ["16"]⟩, ⟨"2", ["2"]⟩, ⟨"22", ["22"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Rbi.Idx.REG_RBI_rnbcmc010709full
