import IndianLaw.Kernel.Basic
import IndianLaw.Kernel.Index

/-! Reserve Bank of India (RBI) — Indexed Enactment Shard (19 enactment(s), 230 sections). -/

open IndianLaw

namespace IndianLaw.Regulators.Rbi.Idx.REG_RBI_78331
noncomputable def pfx0 : String := "/in/reg/rbi/REG_RBI_78331/s"
noncomputable def s_1 : Sec := ⟨pfx0 ++ "1", .inForce, [("i", .inForce), ("i/ii", .inForce), ("i/iii", .inForce)]⟩
noncomputable def s_10 : Sec := ⟨pfx0 ++ "10", .inForce, []⟩
noncomputable def s_11 : Sec := ⟨pfx0 ++ "11", .inForce, []⟩
noncomputable def s_13 : Sec := ⟨pfx0 ++ "13", .inForce, []⟩
noncomputable def s_14 : Sec := ⟨pfx0 ++ "14", .inForce, []⟩
noncomputable def s_15 : Sec := ⟨pfx0 ++ "15", .inForce, []⟩
noncomputable def s_16 : Sec := ⟨pfx0 ++ "16", .inForce, []⟩
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce)]⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, [("i", .inForce), ("i/ii", .inForce), ("2", .inForce), ("1", .inForce), ("1/i", .inForce), ("1/i/ii", .inForce), ("1/b", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce), ("4/a", .inForce), ("4/a/i", .inForce), ("4/a/ii", .inForce), ("4/b", .inForce), ("4/b/i", .inForce), ("4/b/ii", .inForce), ("4/b/iii", .inForce), ("4/c", .inForce), ("4/c/i", .inForce), ("4/c/ii", .inForce), ("4/c/iii", .inForce), ("4/d", .inForce), ("4/d/i", .inForce), ("4/d/ii", .inForce), ("4/e", .inForce), ("4/e/i", .inForce), ("4/e/ii", .inForce), ("5", .inForce), ("5/i", .inForce), ("5/a", .inForce), ("5/b", .inForce), ("5/c", .inForce), ("5/c/ii", .inForce), ("5/a", .inForce), ("5/b", .inForce), ("5/c", .inForce), ("5/e", .inForce), ("5/f", .inForce), ("5/f/ii", .inForce), ("5/a", .inForce), ("5/b", .inForce), ("5/a", .inForce), ("5/b", .inForce), ("5/c", .inForce), ("5/d", .inForce), ("5/e", .inForce), ("5/f", .inForce), ("5/g", .inForce), ("5/h", .inForce), ("5/h/ii", .inForce), ("5/a", .inForce), ("5/b", .inForce), ("5/a", .inForce), ("5/b", .inForce), ("5/c", .inForce), ("5/d", .inForce), ("5/d/iii", .inForce), ("14", .inForce), ("14/iv", .inForce), ("14/v", .inForce), ("14/b", .inForce), ("14/b/ii", .inForce), ("11", .inForce), ("12", .inForce), ("12/ii", .inForce), ("12/iii", .inForce), ("12/a", .inForce), ("12/b", .inForce), ("12/b/iv", .inForce)]⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, []⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, [("i", .inForce), ("i/ii", .inForce), ("2", .inForce), ("2/ii", .inForce), ("2/iii", .inForce)]⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, []⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, []⟩
noncomputable def s_8 : Sec := ⟨pfx0 ++ "8", .inForce, [("2", .inForce), ("3", .inForce), ("4", .inForce), ("4/i", .inForce), ("4/i/ii", .inForce), ("4/i/iii", .inForce), ("4/i/iv", .inForce), ("4/i/v", .inForce), ("5", .inForce), ("1", .inForce), ("2", .inForce), ("3", .inForce), ("3/i", .inForce), ("3/i/ii", .inForce), ("3/i/iii", .inForce), ("3/i/i", .inForce), ("3/i/ii", .inForce), ("3/i/iii", .inForce)]⟩
noncomputable def s_9 : Sec := ⟨pfx0 ++ "9", .inForce, []⟩
noncomputable def secs0 : List Sec := [s_1, s_10, s_11, s_13, s_14, s_15, s_16, s_2, s_3, s_4, s_5, s_6, s_7, s_8, s_9]
noncomputable def groups0 : List Group := [⟨"1", ["1"]⟩, ⟨"10", ["10"]⟩, ⟨"11", ["11"]⟩, ⟨"13", ["13"]⟩, ⟨"14", ["14"]⟩, ⟨"15", ["15"]⟩, ⟨"16", ["16"]⟩, ⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Rbi.Idx.REG_RBI_78331

namespace IndianLaw.Regulators.Rbi.Idx.REG_RBI_78340
noncomputable def pfx0 : String := "/in/reg/rbi/REG_RBI_78340/s"
noncomputable def s_1 : Sec := ⟨pfx0 ++ "1", .inForce, [("i", .inForce), ("i/ii", .inForce), ("i/iii", .inForce)]⟩
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce), ("3", .inForce)]⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, []⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, []⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, []⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, []⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, []⟩
noncomputable def s_9 : Sec := ⟨pfx0 ++ "9", .inForce, []⟩
noncomputable def secs0 : List Sec := [s_1, s_2, s_3, s_4, s_5, s_6, s_7, s_9]
noncomputable def groups0 : List Group := [⟨"1", ["1"]⟩, ⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"9", ["9"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Rbi.Idx.REG_RBI_78340

namespace IndianLaw.Regulators.Rbi.Idx.REG_RBI_78494
noncomputable def pfx0 : String := "/in/reg/rbi/REG_RBI_78494/s"
noncomputable def s_1 : Sec := ⟨pfx0 ++ "1", .inForce, [("i", .inForce), ("i/ii", .inForce), ("i/iii", .inForce)]⟩
noncomputable def s_10 : Sec := ⟨pfx0 ++ "10", .inForce, []⟩
noncomputable def s_11 : Sec := ⟨pfx0 ++ "11", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("2", .inForce)]⟩
noncomputable def s_13 : Sec := ⟨pfx0 ++ "13", .inForce, []⟩
noncomputable def s_14 : Sec := ⟨pfx0 ++ "14", .inForce, [("2", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("2/c", .inForce), ("2/c/ii", .inForce)]⟩
noncomputable def s_15 : Sec := ⟨pfx0 ++ "15", .inForce, []⟩
noncomputable def s_16 : Sec := ⟨pfx0 ++ "16", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("e", .inForce), ("f", .inForce), ("g", .inForce), ("2", .inForce), ("3", .inForce), ("2", .inForce)]⟩
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, []⟩
noncomputable def s_22 : Sec := ⟨pfx0 ++ "22", .inForce, []⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, []⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, []⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, []⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, []⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce), ("5", .inForce)]⟩
noncomputable def s_8 : Sec := ⟨pfx0 ++ "8", .inForce, []⟩
noncomputable def s_9 : Sec := ⟨pfx0 ++ "9", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("c/i", .inForce), ("a", .inForce), ("b", .inForce), ("b/ii", .inForce), ("b", .inForce), ("c", .inForce), ("c/i", .inForce), ("c/ii", .inForce), ("c/i", .inForce), ("c/ii", .inForce), ("c/ii", .inForce), ("c/iii", .inForce), ("c/iv", .inForce), ("c/v", .inForce), ("a", .inForce), ("a/i", .inForce), ("a/ii", .inForce), ("a/iii", .inForce), ("a/iv", .inForce), ("a/v", .inForce), ("b", .inForce), ("1", .inForce), ("1/ii", .inForce), ("1/c", .inForce), ("1/c", .inForce), ("1/d", .inForce), ("1/e", .inForce), ("1/e", .inForce), ("2", .inForce), ("2/i", .inForce), ("2/i/ii", .inForce), ("1", .inForce), ("1/a", .inForce)]⟩
noncomputable def secs0 : List Sec := [s_1, s_10, s_11, s_13, s_14, s_15, s_16, s_2, s_22, s_3, s_4, s_5, s_6, s_7, s_8, s_9]
noncomputable def groups0 : List Group := [⟨"1", ["1"]⟩, ⟨"10", ["10"]⟩, ⟨"11", ["11"]⟩, ⟨"13", ["13"]⟩, ⟨"14", ["14"]⟩, ⟨"15", ["15"]⟩, ⟨"16", ["16"]⟩, ⟨"2", ["2"]⟩, ⟨"22", ["22"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Rbi.Idx.REG_RBI_78494

namespace IndianLaw.Regulators.Rbi.Idx.REG_RBI_78525
noncomputable def pfx0 : String := "/in/reg/rbi/REG_RBI_78525/s"
noncomputable def s_1 : Sec := ⟨pfx0 ++ "1", .inForce, []⟩
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, []⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, [("i", .inForce), ("i/ii", .inForce), ("i/iii", .inForce), ("i/iv", .inForce), ("i/v", .inForce), ("i/i", .inForce), ("i/ii", .inForce), ("i/i", .inForce), ("i/ii", .inForce), ("i/iii", .inForce), ("i/iv", .inForce), ("i/v", .inForce), ("i/vi", .inForce), ("i/i", .inForce), ("i/ii", .inForce), ("i/i", .inForce), ("i/ii", .inForce), ("i/i", .inForce), ("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("d/ii", .inForce), ("d/i", .inForce), ("d/ii", .inForce), ("d/iii", .inForce), ("d/iv", .inForce), ("d/v", .inForce), ("d/vi", .inForce), ("d/vii", .inForce), ("d/viii", .inForce), ("d/ix", .inForce), ("d/i", .inForce), ("d/ii", .inForce), ("d/i", .inForce), ("d/ii", .inForce), ("a", .inForce), ("b", .inForce), ("c", .inForce), ("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("e", .inForce), ("f", .inForce), ("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("e", .inForce), ("a", .inForce), ("b", .inForce), ("c", .inForce), ("c/i", .inForce), ("c/ii", .inForce), ("c/i", .inForce), ("c/ii", .inForce), ("c/iii", .inForce), ("a", .inForce), ("b", .inForce), ("b/iv", .inForce), ("b/v", .inForce), ("a", .inForce), ("b", .inForce), ("c", .inForce)]⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, []⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, []⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, [("i", .inForce), ("i/ii", .inForce), ("i/i", .inForce), ("i/iii", .inForce), ("i/iv", .inForce), ("i/v", .inForce), ("i/i", .inForce), ("a", .inForce), ("b", .inForce), ("b/ii", .inForce), ("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("d/iii", .inForce), ("d/iv", .inForce), ("d/i", .inForce), ("d/ii", .inForce), ("d/iii", .inForce), ("d/iv", .inForce), ("d/v", .inForce), ("d/vi", .inForce), ("d/i", .inForce), ("d/ii", .inForce), ("d/iii", .inForce), ("d/iv", .inForce), ("d/v", .inForce), ("d/i", .inForce), ("d/ii", .inForce), ("d/i", .inForce), ("d/ii", .inForce), ("d/iii", .inForce), ("d/iv", .inForce), ("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("e", .inForce), ("e/i", .inForce), ("e/ii", .inForce), ("e/i", .inForce), ("e/ii", .inForce), ("e/iii", .inForce), ("e/iv", .inForce), ("e/v", .inForce), ("e/i", .inForce), ("e/ii", .inForce)]⟩
noncomputable def s_8 : Sec := ⟨pfx0 ++ "8", .inForce, []⟩
noncomputable def s_9 : Sec := ⟨pfx0 ++ "9", .inForce, [("i", .inForce), ("i/ii", .inForce), ("i/iii", .inForce), ("i/iv", .inForce), ("i/i", .inForce), ("i/ii", .inForce), ("i/iii", .inForce), ("a", .inForce), ("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("a", .inForce), ("b", .inForce), ("b/i", .inForce), ("b/ii", .inForce), ("b/iii", .inForce)]⟩
noncomputable def secs0 : List Sec := [s_1, s_2, s_3, s_4, s_5, s_6, s_8, s_9]
noncomputable def groups0 : List Group := [⟨"1", ["1"]⟩, ⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Rbi.Idx.REG_RBI_78525

namespace IndianLaw.Regulators.Rbi.Idx.REG_RBI_85284
noncomputable def pfx0 : String := "/in/reg/rbi/REG_RBI_85284/s"
noncomputable def s_1 : Sec := ⟨pfx0 ++ "1", .inForce, [("i", .inForce), ("i/ii", .inForce), ("i/iii", .inForce)]⟩
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, []⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, [("2", .inForce), ("1", .inForce), ("1/i", .inForce), ("1/i/ii", .inForce), ("1/a", .inForce), ("1/b", .inForce), ("1/c", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce), ("4/a", .inForce), ("4/a/i", .inForce), ("4/a/ii", .inForce), ("4/b", .inForce), ("4/b/i", .inForce), ("4/b/ii", .inForce), ("4/b/iii", .inForce), ("4/c", .inForce), ("4/c/i", .inForce), ("4/c/ii", .inForce), ("4/c/iii", .inForce), ("4/d", .inForce), ("4/d/i", .inForce), ("4/d/ii", .inForce), ("4/e", .inForce), ("4/e/i", .inForce), ("4/e/ii", .inForce), ("5", .inForce), ("5/i", .inForce), ("5/a", .inForce), ("5/b", .inForce), ("5/c", .inForce), ("5/c/ii", .inForce), ("5/a", .inForce), ("5/c", .inForce), ("6", .inForce), ("6/i", .inForce), ("6/i/ii", .inForce), ("8", .inForce), ("8/i", .inForce), ("8/i/ii", .inForce), ("8A", .inForce), ("9", .inForce), ("9/i", .inForce), ("9/i/ii", .inForce), ("10", .inForce), ("10/i", .inForce), ("10/i/ii", .inForce), ("11", .inForce), ("12", .inForce), ("12/ii", .inForce), ("12/a", .inForce), ("12/b", .inForce), ("12/c", .inForce), ("12/d", .inForce), ("12/e", .inForce), ("12/f", .inForce), ("13", .inForce), ("13/a", .inForce), ("13/b", .inForce), ("13/c", .inForce), ("13/d", .inForce), ("13/e", .inForce), ("13/f", .inForce), ("13/g", .inForce), ("13/g/i", .inForce), ("13/g/ii", .inForce), ("13/g/iii", .inForce), ("14", .inForce), ("14/ii", .inForce), ("14/a", .inForce), ("14/b", .inForce), ("14/b/iii", .inForce), ("14/a", .inForce), ("14/b", .inForce), ("14/b/iv", .inForce), ("14/b/v", .inForce), ("14/a", .inForce), ("14/a/i", .inForce), ("14/a/ii", .inForce), ("14/a/iii", .inForce), ("14/a/iv", .inForce), ("14/b", .inForce), ("14/b/ii", .inForce), ("14/a", .inForce), ("14/b", .inForce), ("14/c", .inForce), ("14/d", .inForce), ("14/e", .inForce), ("14/f", .inForce), ("14/g", .inForce), ("14/h", .inForce), ("14/h/ii", .inForce), ("14/a", .inForce), ("14/c", .inForce)]⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, []⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, [("i", .inForce), ("i/ii", .inForce), ("2", .inForce), ("2/ii", .inForce), ("2/iii", .inForce)]⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, []⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, [("1", .inForce), ("2", .inForce)]⟩
noncomputable def s_8 : Sec := ⟨pfx0 ++ "8", .inForce, [("2", .inForce), ("3", .inForce), ("4", .inForce), ("4/i", .inForce), ("4/i/ii", .inForce), ("4/i/iii", .inForce), ("4/i/iv", .inForce), ("4/i/v", .inForce), ("5", .inForce), ("1", .inForce), ("2", .inForce), ("3", .inForce), ("3/i", .inForce), ("3/i/ii", .inForce), ("3/i/iii", .inForce), ("3/i/i", .inForce), ("3/i/ii", .inForce), ("3/i/iii", .inForce)]⟩
noncomputable def secs0 : List Sec := [s_1, s_2, s_3, s_4, s_5, s_6, s_7, s_8]
noncomputable def groups0 : List Group := [⟨"1", ["1"]⟩, ⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Rbi.Idx.REG_RBI_85284

namespace IndianLaw.Regulators.Rbi.Idx.REG_RBI_85324
noncomputable def pfx0 : String := "/in/reg/rbi/REG_RBI_85324/s"
noncomputable def s_1 : Sec := ⟨pfx0 ++ "1", .inForce, [("i", .inForce), ("i/ii", .inForce), ("i/iii", .inForce)]⟩
noncomputable def s_10 : Sec := ⟨pfx0 ++ "10", .inForce, []⟩
noncomputable def s_11 : Sec := ⟨pfx0 ++ "11", .inForce, []⟩
noncomputable def s_13 : Sec := ⟨pfx0 ++ "13", .inForce, []⟩
noncomputable def s_14 : Sec := ⟨pfx0 ++ "14", .inForce, []⟩
noncomputable def s_16 : Sec := ⟨pfx0 ++ "16", .inForce, []⟩
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, [("i", .inForce), ("i/ii", .inForce), ("1", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce), ("1", .inForce), ("2", .inForce)]⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, []⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, []⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, []⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, []⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, []⟩
noncomputable def s_8 : Sec := ⟨pfx0 ++ "8", .inForce, []⟩
noncomputable def s_9 : Sec := ⟨pfx0 ++ "9", .inForce, []⟩
noncomputable def secs0 : List Sec := [s_1, s_10, s_11, s_13, s_14, s_16, s_2, s_3, s_4, s_5, s_6, s_7, s_8, s_9]
noncomputable def groups0 : List Group := [⟨"1", ["1"]⟩, ⟨"10", ["10"]⟩, ⟨"11", ["11"]⟩, ⟨"13", ["13"]⟩, ⟨"14", ["14"]⟩, ⟨"16", ["16"]⟩, ⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Rbi.Idx.REG_RBI_85324

namespace IndianLaw.Regulators.Rbi.Idx.REG_RBI_85330
noncomputable def pfx0 : String := "/in/reg/rbi/REG_RBI_85330/s"
noncomputable def s_1 : Sec := ⟨pfx0 ++ "1", .inForce, [("i", .inForce), ("i/ii", .inForce), ("i/iii", .inForce)]⟩
noncomputable def s_10 : Sec := ⟨pfx0 ++ "10", .inForce, []⟩
noncomputable def s_11 : Sec := ⟨pfx0 ++ "11", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("2", .inForce)]⟩
noncomputable def s_13 : Sec := ⟨pfx0 ++ "13", .inForce, []⟩
noncomputable def s_14 : Sec := ⟨pfx0 ++ "14", .inForce, [("2", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("2/c", .inForce), ("2/c/ii", .inForce)]⟩
noncomputable def s_15 : Sec := ⟨pfx0 ++ "15", .inForce, []⟩
noncomputable def s_16 : Sec := ⟨pfx0 ++ "16", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("e", .inForce), ("f", .inForce), ("g", .inForce), ("2", .inForce), ("3", .inForce), ("1", .inForce), ("2", .inForce)]⟩
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, []⟩
noncomputable def s_22 : Sec := ⟨pfx0 ++ "22", .inForce, []⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, []⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, []⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce), ("5", .inForce)]⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, []⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, []⟩
noncomputable def s_8 : Sec := ⟨pfx0 ++ "8", .inForce, []⟩
noncomputable def s_9 : Sec := ⟨pfx0 ++ "9", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("c/i", .inForce), ("a", .inForce), ("b", .inForce), ("b/ii", .inForce), ("b", .inForce), ("c", .inForce), ("c/i", .inForce), ("c/ii", .inForce), ("c/i", .inForce), ("c/ii", .inForce), ("c/i", .inForce), ("c/ii", .inForce), ("c/iii", .inForce), ("c/iv", .inForce), ("c/v", .inForce), ("a", .inForce), ("a/i", .inForce), ("a/ii", .inForce), ("a/iii", .inForce), ("a/iv", .inForce), ("a/v", .inForce), ("b", .inForce), ("1", .inForce), ("1/a", .inForce), ("1/b", .inForce), ("1/b/ii", .inForce), ("1/c", .inForce), ("1/c", .inForce), ("1/d", .inForce), ("1/b", .inForce), ("1/b/i", .inForce), ("1/b/ii", .inForce), ("1", .inForce), ("1/a", .inForce), ("1/e", .inForce)]⟩
noncomputable def secs0 : List Sec := [s_1, s_10, s_11, s_13, s_14, s_15, s_16, s_2, s_22, s_3, s_4, s_5, s_6, s_7, s_8, s_9]
noncomputable def groups0 : List Group := [⟨"1", ["1"]⟩, ⟨"10", ["10"]⟩, ⟨"11", ["11"]⟩, ⟨"13", ["13"]⟩, ⟨"14", ["14"]⟩, ⟨"15", ["15"]⟩, ⟨"16", ["16"]⟩, ⟨"2", ["2"]⟩, ⟨"22", ["22"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Rbi.Idx.REG_RBI_85330

namespace IndianLaw.Regulators.Rbi.Idx.REG_RBI_85330_2455
noncomputable def pfx0 : String := "/in/reg/rbi/REG_RBI_85330_2455/s"
noncomputable def s_1 : Sec := ⟨pfx0 ++ "1", .inForce, [("i", .inForce), ("i/ii", .inForce), ("i/iii", .inForce)]⟩
noncomputable def s_10 : Sec := ⟨pfx0 ++ "10", .inForce, []⟩
noncomputable def s_11 : Sec := ⟨pfx0 ++ "11", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("2", .inForce)]⟩
noncomputable def s_13 : Sec := ⟨pfx0 ++ "13", .inForce, []⟩
noncomputable def s_14 : Sec := ⟨pfx0 ++ "14", .inForce, [("2", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("2/c", .inForce), ("2/c/ii", .inForce)]⟩
noncomputable def s_15 : Sec := ⟨pfx0 ++ "15", .inForce, []⟩
noncomputable def s_16 : Sec := ⟨pfx0 ++ "16", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("e", .inForce), ("f", .inForce), ("g", .inForce), ("2", .inForce), ("3", .inForce), ("1", .inForce), ("2", .inForce)]⟩
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, []⟩
noncomputable def s_22 : Sec := ⟨pfx0 ++ "22", .inForce, []⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce)]⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, []⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce), ("5", .inForce)]⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, []⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, []⟩
noncomputable def s_8 : Sec := ⟨pfx0 ++ "8", .inForce, []⟩
noncomputable def s_9 : Sec := ⟨pfx0 ++ "9", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("c/i", .inForce), ("a", .inForce), ("b", .inForce), ("b/ii", .inForce), ("b", .inForce), ("c", .inForce), ("c/i", .inForce), ("c/ii", .inForce), ("c/i", .inForce), ("c/ii", .inForce), ("c/i", .inForce), ("c/ii", .inForce), ("c/iii", .inForce), ("c/iv", .inForce), ("c/v", .inForce), ("a", .inForce), ("a/i", .inForce), ("a/ii", .inForce), ("a/iii", .inForce), ("a/iv", .inForce), ("a/v", .inForce), ("b", .inForce), ("1", .inForce), ("1/a", .inForce), ("1/b", .inForce), ("1/b/ii", .inForce), ("1/c", .inForce), ("1/c", .inForce), ("1/d", .inForce), ("1/b", .inForce), ("1/b/i", .inForce), ("1/b/ii", .inForce), ("1", .inForce), ("1/a", .inForce), ("1/e", .inForce)]⟩
noncomputable def secs0 : List Sec := [s_1, s_10, s_11, s_13, s_14, s_15, s_16, s_2, s_22, s_3, s_4, s_5, s_6, s_7, s_8, s_9]
noncomputable def groups0 : List Group := [⟨"1", ["1"]⟩, ⟨"10", ["10"]⟩, ⟨"11", ["11"]⟩, ⟨"13", ["13"]⟩, ⟨"14", ["14"]⟩, ⟨"15", ["15"]⟩, ⟨"16", ["16"]⟩, ⟨"2", ["2"]⟩, ⟨"22", ["22"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Rbi.Idx.REG_RBI_85330_2455

namespace IndianLaw.Regulators.Rbi.Idx.REG_RBI_85388
noncomputable def pfx0 : String := "/in/reg/rbi/REG_RBI_85388/s"
noncomputable def s_1 : Sec := ⟨pfx0 ++ "1", .inForce, []⟩
noncomputable def s_10 : Sec := ⟨pfx0 ++ "10", .inForce, []⟩
noncomputable def s_11 : Sec := ⟨pfx0 ++ "11", .inForce, []⟩
noncomputable def s_12 : Sec := ⟨pfx0 ++ "12", .inForce, []⟩
noncomputable def s_13 : Sec := ⟨pfx0 ++ "13", .inForce, []⟩
noncomputable def s_16 : Sec := ⟨pfx0 ++ "16", .inForce, [("i", .inForce), ("i/ii", .inForce), ("i/iii", .inForce), ("i/i", .inForce), ("i/ii", .inForce), ("i/iii", .inForce), ("i/iv", .inForce), ("i/i", .inForce), ("i/ii", .inForce), ("i/iii", .inForce), ("i/iv", .inForce), ("i/v", .inForce), ("i/vi", .inForce), ("i/i", .inForce), ("i/ii", .inForce), ("i/iii", .inForce), ("i/iv", .inForce), ("i/v", .inForce), ("i/i", .inForce), ("i/ii", .inForce), ("i/i", .inForce), ("i/ii", .inForce), ("i/iii", .inForce), ("i/i", .inForce), ("i/ii", .inForce), ("i/iii", .inForce), ("i/iv", .inForce), ("i/v", .inForce), ("i/vi", .inForce), ("i/vii", .inForce), ("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("e", .inForce), ("f", .inForce), ("g", .inForce), ("f", .inForce), ("f/iii", .inForce), ("f/v", .inForce)]⟩
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, []⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, [("i", .inForce), ("i/ii", .inForce), ("i/iii", .inForce), ("i/iv", .inForce), ("i/v", .inForce), ("i/i", .inForce), ("i/ii", .inForce), ("i/iii", .inForce), ("i/iv", .inForce), ("i/v", .inForce), ("i/vi", .inForce), ("i/vii", .inForce), ("i/i", .inForce), ("i/ii", .inForce), ("i/iii", .inForce), ("i/iv", .inForce), ("i/v", .inForce), ("i/vi", .inForce), ("i/vii", .inForce), ("i/viii", .inForce), ("i/ix", .inForce), ("i/x", .inForce), ("i/xi", .inForce), ("i/xii", .inForce), ("i/xiii", .inForce), ("i/xiv", .inForce), ("i/xv", .inForce), ("i/xvi", .inForce), ("i/xvii", .inForce)]⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, []⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, []⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, []⟩
noncomputable def secs0 : List Sec := [s_1, s_10, s_11, s_12, s_13, s_16, s_2, s_3, s_4, s_5, s_6]
noncomputable def groups0 : List Group := [⟨"1", ["1"]⟩, ⟨"10", ["10"]⟩, ⟨"11", ["11"]⟩, ⟨"12", ["12"]⟩, ⟨"13", ["13"]⟩, ⟨"16", ["16"]⟩, ⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Rbi.Idx.REG_RBI_85388

namespace IndianLaw.Regulators.Rbi.Idx.REG_RBI_85480
noncomputable def pfx0 : String := "/in/reg/rbi/REG_RBI_85480/s"
noncomputable def s_1 : Sec := ⟨pfx0 ++ "1", .inForce, []⟩
noncomputable def s_10 : Sec := ⟨pfx0 ++ "10", .inForce, []⟩
noncomputable def s_11 : Sec := ⟨pfx0 ++ "11", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce), ("3/a", .inForce), ("3/b", .inForce), ("3/c", .inForce), ("3/c/i", .inForce), ("01", .inForce), ("03", .inForce), ("06", .inForce), ("09", .inForce), ("10", .inForce), ("10/A", .inForce), ("11", .inForce), ("12", .inForce), ("12/B", .inForce), ("16", .inForce), ("17", .inForce), ("17/C", .inForce), ("21", .inForce), ("23", .inForce), ("24", .inForce), ("26", .inForce), ("26/D", .inForce), ("30", .inForce), ("31", .inForce), ("31/E", .inForce), ("35", .inForce), ("35/F", .inForce), ("41", .inForce), ("43", .inForce), ("43/G", .inForce), ("47", .inForce), ("48", .inForce), ("49", .inForce), ("50", .inForce), ("51", .inForce), ("52", .inForce), ("53", .inForce), ("54", .inForce), ("55", .inForce), ("56", .inForce), ("57", .inForce), ("58", .inForce), ("58/H", .inForce), ("63", .inForce), ("64", .inForce), ("65", .inForce), ("66", .inForce), ("67", .inForce), ("67/I", .inForce), ("71", .inForce), ("73", .inForce), ("74", .inForce), ("75", .inForce), ("76", .inForce), ("77", .inForce), ("78", .inForce), ("79", .inForce), ("80", .inForce), ("85", .inForce), ("87", .inForce), ("88", .inForce), ("89", .inForce), ("90", .inForce), ("91", .inForce), ("92", .inForce), ("93", .inForce), ("99", .inForce), ("0", .inForce), ("1", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce)]⟩
noncomputable def s_12 : Sec := ⟨pfx0 ++ "12", .inForce, [("2", .inForce), ("3", .inForce), ("4", .inForce), ("5", .inForce)]⟩
noncomputable def s_13 : Sec := ⟨pfx0 ++ "13", .inForce, []⟩
noncomputable def s_15 : Sec := ⟨pfx0 ++ "15", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce)]⟩
noncomputable def s_17 : Sec := ⟨pfx0 ++ "17", .inForce, []⟩
noncomputable def s_19 : Sec := ⟨pfx0 ++ "19", .inForce, [("i", .inForce), ("i/ii", .inForce), ("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("d/iii", .inForce), ("d/iv", .inForce), ("a", .inForce), ("b", .inForce), ("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("d/ii", .inForce), ("d/i", .inForce), ("d/ii", .inForce), ("d/iii", .inForce), ("d/iv", .inForce), ("b", .inForce), ("b/i", .inForce), ("b/ii", .inForce), ("b/iii", .inForce), ("b/iv", .inForce), ("b/v", .inForce), ("b/vi", .inForce), ("b/i", .inForce), ("b/ii", .inForce), ("a", .inForce), ("b", .inForce), ("c", .inForce), ("a", .inForce), ("b", .inForce), ("c", .inForce), ("a", .inForce), ("b", .inForce)]⟩
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, []⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce)]⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, [("b", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("e", .inForce)]⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("c/i", .inForce), ("c/iii", .inForce), ("c/i", .inForce), ("c/ii", .inForce), ("c/i", .inForce), ("c/ii", .inForce), ("b", .inForce)]⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, []⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, []⟩
noncomputable def s_8 : Sec := ⟨pfx0 ++ "8", .inForce, [("a", .inForce), ("1", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce), ("5", .inForce), ("5/ii", .inForce), ("5/b", .inForce), ("1", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce), ("5", .inForce), ("5/ii", .inForce), ("5/c", .inForce), ("5/d", .inForce), ("5/d/i", .inForce), ("5/d/ii", .inForce), ("5/d/iii", .inForce), ("5/d/iv", .inForce), ("5/e", .inForce), ("5/f", .inForce)]⟩
noncomputable def s_9 : Sec := ⟨pfx0 ++ "9", .inForce, [("i", .inForce), ("a", .inForce), ("b", .inForce), ("c", .inForce), ("c/ii", .inForce), ("d", .inForce), ("e", .inForce), ("f", .inForce), ("g", .inForce), ("h", .inForce), ("i", .inForce), ("i/ii", .inForce), ("a", .inForce), ("b", .inForce), ("c", .inForce), ("c/ii", .inForce), ("d", .inForce), ("e", .inForce), ("f", .inForce), ("g", .inForce), ("h", .inForce), ("i", .inForce), ("i/iii", .inForce)]⟩
noncomputable def secs0 : List Sec := [s_1, s_10, s_11, s_12, s_13, s_15, s_17, s_19, s_2, s_3, s_4, s_5, s_6, s_7, s_8, s_9]
noncomputable def groups0 : List Group := [⟨"1", ["1"]⟩, ⟨"10", ["10"]⟩, ⟨"11", ["11"]⟩, ⟨"12", ["12"]⟩, ⟨"13", ["13"]⟩, ⟨"15", ["15"]⟩, ⟨"17", ["17"]⟩, ⟨"19", ["19"]⟩, ⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Rbi.Idx.REG_RBI_85480

namespace IndianLaw.Regulators.Rbi.Idx.REG_RBI_8mnbe010709full
noncomputable def pfx0 : String := "/in/reg/rbi/REG_RBI_8mnbe010709full/s"
noncomputable def s_1 : Sec := ⟨pfx0 ++ "1", .inForce, [("i", .inForce), ("i/ii", .inForce), ("i/iii", .inForce), ("a", .inForce), ("b", .inForce), ("c", .inForce), ("c/ii", .inForce), ("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("e", .inForce), ("f", .inForce), ("g", .inForce), ("2", .inForce), ("3", .inForce), ("3/i", .inForce), ("3/i/ii", .inForce), ("3/i/iii", .inForce)]⟩
noncomputable def s_10 : Sec := ⟨pfx0 ++ "10", .inForce, []⟩
noncomputable def s_11 : Sec := ⟨pfx0 ++ "11", .inForce, []⟩
noncomputable def s_14 : Sec := ⟨pfx0 ++ "14", .inForce, []⟩
noncomputable def s_15 : Sec := ⟨pfx0 ++ "15", .inForce, []⟩
noncomputable def s_16 : Sec := ⟨pfx0 ++ "16", .inForce, []⟩
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, [("3", .inForce), ("4", .inForce), ("1", .inForce), ("2", .inForce), ("3", .inForce)]⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, []⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, []⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, []⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, []⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, []⟩
noncomputable def s_8 : Sec := ⟨pfx0 ++ "8", .inForce, []⟩
noncomputable def s_9 : Sec := ⟨pfx0 ++ "9", .inForce, []⟩
noncomputable def secs0 : List Sec := [s_1, s_10, s_11, s_14, s_15, s_16, s_2, s_3, s_4, s_5, s_6, s_7, s_8, s_9]
noncomputable def groups0 : List Group := [⟨"1", ["1"]⟩, ⟨"10", ["10"]⟩, ⟨"11", ["11"]⟩, ⟨"14", ["14"]⟩, ⟨"15", ["15"]⟩, ⟨"16", ["16"]⟩, ⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Rbi.Idx.REG_RBI_8mnbe010709full

namespace IndianLaw.Regulators.Rbi.Idx.REG_RBI_91cr010714fs
noncomputable def pfx0 : String := "/in/reg/rbi/REG_RBI_91cr010714fs/s"
noncomputable def s_1 : Sec := ⟨pfx0 ++ "1", .inForce, [("n", .inForce), ("n/i", .inForce), ("n/ii", .inForce), ("a", .inForce), ("a/i", .inForce), ("a/ii", .inForce), ("a/iii", .inForce), ("a/iv", .inForce), ("a/v", .inForce)]⟩
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, [("i", .inForce), ("i/ii", .inForce)]⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, [("i", .inForce), ("i/ii", .inForce), ("i/iii", .inForce)]⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, []⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, []⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, []⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, []⟩
noncomputable def secs0 : List Sec := [s_1, s_2, s_3, s_4, s_5, s_6, s_7]
noncomputable def groups0 : List Group := [⟨"1", ["1"]⟩, ⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Rbi.Idx.REG_RBI_91cr010714fs

namespace IndianLaw.Regulators.Rbi.Idx.REG_RBI_92my30062014fs
noncomputable def pfx0 : String := "/in/reg/rbi/REG_RBI_92my30062014fs/s"
noncomputable def s_1 : Sec := ⟨pfx0 ++ "1", .inForce, []⟩
noncomputable def s_10 : Sec := ⟨pfx0 ++ "10", .inForce, []⟩
noncomputable def s_11 : Sec := ⟨pfx0 ++ "11", .inForce, []⟩
noncomputable def s_12 : Sec := ⟨pfx0 ++ "12", .inForce, []⟩
noncomputable def s_13 : Sec := ⟨pfx0 ++ "13", .inForce, []⟩
noncomputable def s_14 : Sec := ⟨pfx0 ++ "14", .inForce, []⟩
noncomputable def s_15 : Sec := ⟨pfx0 ++ "15", .inForce, []⟩
noncomputable def s_16 : Sec := ⟨pfx0 ++ "16", .inForce, []⟩
noncomputable def s_17 : Sec := ⟨pfx0 ++ "17", .inForce, []⟩
noncomputable def s_18 : Sec := ⟨pfx0 ++ "18", .inForce, []⟩
noncomputable def s_19 : Sec := ⟨pfx0 ++ "19", .inForce, []⟩
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, [("i", .inForce), ("b", .inForce), ("b/ii", .inForce), ("b/iii", .inForce), ("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("a", .inForce), ("a/i", .inForce), ("a/ii", .inForce), ("a/iii", .inForce), ("a/iv", .inForce), ("a/v", .inForce), ("a/vi", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("e", .inForce), ("f", .inForce), ("g", .inForce), ("h", .inForce), ("i", .inForce), ("i/ii", .inForce), ("i/iii", .inForce), ("i/i", .inForce), ("j", .inForce), ("k", .inForce), ("k/i", .inForce), ("k/ii", .inForce), ("k/iii", .inForce), ("k/i", .inForce), ("k/ii", .inForce), ("k/iii", .inForce), ("k/iv", .inForce), ("k/v", .inForce), ("k/vi", .inForce), ("k/vii", .inForce), ("k/viii", .inForce), ("k/ix", .inForce), ("k/x", .inForce), ("k/xi", .inForce), ("a", .inForce), ("a/i", .inForce), ("a/ii", .inForce), ("a/iii", .inForce), ("b", .inForce), ("a", .inForce), ("b", .inForce), ("c", .inForce), ("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("a", .inForce), ("b", .inForce), ("c", .inForce), ("a", .inForce), ("b", .inForce), ("b/i", .inForce), ("b/ii", .inForce), ("c", .inForce), ("c/i", .inForce), ("c/ii", .inForce), ("c/iii", .inForce), ("c/iv", .inForce), ("c/v", .inForce), ("c/vi", .inForce), ("d", .inForce), ("d/i", .inForce), ("d/ii", .inForce), ("d/iii", .inForce), ("e", .inForce), ("e/i", .inForce), ("e/ii", .inForce), ("e/iii", .inForce), ("e/iv", .inForce), ("e/v", .inForce), ("f", .inForce), ("g", .inForce), ("a", .inForce), ("b", .inForce), ("a", .inForce), ("b", .inForce), ("a", .inForce), ("a/i", .inForce), ("a/ii", .inForce), ("a/iii", .inForce), ("a/iv", .inForce), ("b", .inForce), ("b/i", .inForce), ("b/ii", .inForce), ("b/iii", .inForce), ("b/iv", .inForce), ("b/i", .inForce), ("b/ii", .inForce), ("b/iii", .inForce), ("c", .inForce), ("c/i", .inForce), ("c/ii", .inForce), ("c/iii", .inForce), ("a", .inForce), ("a", .inForce), ("a", .inForce), ("a/i", .inForce), ("a/ii", .inForce), ("a/iii", .inForce), ("a/iv", .inForce), ("b", .inForce), ("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("c", .inForce), ("c/i", .inForce), ("c/ii", .inForce), ("c/iii", .inForce), ("d", .inForce), ("d/i", .inForce), ("d/ii", .inForce), ("d/iii", .inForce), ("e", .inForce), ("f", .inForce), ("f/i", .inForce), ("f/ii", .inForce), ("f/iii", .inForce), ("f/iv", .inForce), ("f/v", .inForce), ("f/i", .inForce), ("f/ii", .inForce), ("f/iii", .inForce), ("f/iv", .inForce), ("f/v", .inForce), ("f/vi", .inForce), ("f/vii", .inForce), ("a", .inForce), ("b", .inForce), ("c", .inForce)]⟩
noncomputable def s_20 : Sec := ⟨pfx0 ++ "20", .inForce, []⟩
noncomputable def s_21 : Sec := ⟨pfx0 ++ "21", .inForce, []⟩
noncomputable def s_22 : Sec := ⟨pfx0 ++ "22", .inForce, []⟩
noncomputable def s_23 : Sec := ⟨pfx0 ++ "23", .inForce, []⟩
noncomputable def s_24 : Sec := ⟨pfx0 ++ "24", .inForce, []⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, []⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, [("i", .inForce), ("i/ii", .inForce), ("i/iii", .inForce), ("i/iv", .inForce), ("i/v", .inForce)]⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, []⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, []⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, []⟩
noncomputable def s_8 : Sec := ⟨pfx0 ++ "8", .inForce, []⟩
noncomputable def s_9 : Sec := ⟨pfx0 ++ "9", .inForce, []⟩
noncomputable def secs0 : List Sec := [s_1, s_10, s_11, s_12, s_13, s_14, s_15, s_16, s_17, s_18, s_19, s_2, s_20, s_21, s_22, s_23, s_24, s_3, s_4, s_5, s_6, s_7, s_8, s_9]
noncomputable def groups0 : List Group := [⟨"1", ["1"]⟩, ⟨"10", ["10"]⟩, ⟨"11", ["11"]⟩, ⟨"12", ["12"]⟩, ⟨"13", ["13"]⟩, ⟨"14", ["14"]⟩, ⟨"15", ["15"]⟩, ⟨"16", ["16"]⟩, ⟨"17", ["17"]⟩, ⟨"18", ["18"]⟩, ⟨"19", ["19"]⟩, ⟨"2", ["2"]⟩, ⟨"20", ["20"]⟩, ⟨"21", ["21"]⟩, ⟨"22", ["22"]⟩, ⟨"23", ["23"]⟩, ⟨"24", ["24"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Rbi.Idx.REG_RBI_92my30062014fs

namespace IndianLaw.Regulators.Rbi.Idx.REG_RBI_94ubr010710f
noncomputable def pfx0 : String := "/in/reg/rbi/REG_RBI_94ubr010710f/s"
noncomputable def s_1 : Sec := ⟨pfx0 ++ "1", .inForce, [("i", .inForce), ("i/ii", .inForce)]⟩
noncomputable def s_10 : Sec := ⟨pfx0 ++ "10", .inForce, [("i", .inForce), ("a", .inForce), ("b", .inForce), ("b/ii", .inForce), ("a", .inForce), ("b", .inForce), ("b/i", .inForce), ("b/ii", .inForce), ("b/iii", .inForce), ("b/iv", .inForce), ("a", .inForce), ("a/i", .inForce), ("a/ii", .inForce), ("b", .inForce), ("a", .inForce), ("b", .inForce), ("a", .inForce), ("c", .inForce), ("d", .inForce), ("f", .inForce)]⟩
noncomputable def s_11 : Sec := ⟨pfx0 ++ "11", .inForce, [("i", .inForce), ("i/ii", .inForce)]⟩
noncomputable def s_12 : Sec := ⟨pfx0 ++ "12", .inForce, []⟩
noncomputable def s_13 : Sec := ⟨pfx0 ++ "13", .inForce, []⟩
noncomputable def s_14 : Sec := ⟨pfx0 ++ "14", .inForce, []⟩
noncomputable def s_15 : Sec := ⟨pfx0 ++ "15", .inForce, [("i", .inForce), ("i/ii", .inForce)]⟩
noncomputable def s_16 : Sec := ⟨pfx0 ++ "16", .inForce, [("i", .inForce), ("i/ii", .inForce), ("i/iv", .inForce), ("i/v", .inForce), ("i/vi", .inForce), ("i/vii", .inForce)]⟩
noncomputable def s_17 : Sec := ⟨pfx0 ++ "17", .inForce, []⟩
noncomputable def s_18 : Sec := ⟨pfx0 ++ "18", .inForce, []⟩
noncomputable def s_19 : Sec := ⟨pfx0 ++ "19", .inForce, []⟩
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, [("i", .inForce), ("i/ii", .inForce), ("i/iii", .inForce), ("i/iv", .inForce), ("i/v", .inForce), ("i/vi", .inForce), ("i/i", .inForce), ("i/ii", .inForce), ("i/iii", .inForce), ("i/iv", .inForce), ("i/v", .inForce), ("i/vi", .inForce)]⟩
noncomputable def s_20 : Sec := ⟨pfx0 ++ "20", .inForce, []⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, []⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, []⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, [("i", .inForce), ("i/ii", .inForce)]⟩
noncomputable def s_5X : Sec := ⟨pfx0 ++ "5X", .inForce, [("ii", .inForce), ("ii", .inForce), ("ii", .inForce)]⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, [("i", .inForce), ("i/ii", .inForce), ("i/iv", .inForce), ("i/v", .inForce), ("i/vi", .inForce), ("i/vii", .inForce)]⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, []⟩
noncomputable def s_8 : Sec := ⟨pfx0 ++ "8", .inForce, [("ii", .inForce), ("i", .inForce), ("a", .inForce), ("b", .inForce), ("b/ii", .inForce), ("a", .inForce), ("b", .inForce), ("b/i", .inForce), ("b/ii", .inForce), ("b/iii", .inForce), ("b/iv", .inForce), ("a", .inForce), ("a/i", .inForce), ("a/ii", .inForce), ("b", .inForce), ("c", .inForce), ("a", .inForce), ("a/i", .inForce), ("a/ii", .inForce), ("b", .inForce), ("c", .inForce), ("a", .inForce), ("a/i", .inForce), ("a/ii", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("d/i", .inForce), ("a", .inForce), ("a/ii", .inForce), ("a/i", .inForce), ("a", .inForce), ("a/ii", .inForce), ("b", .inForce), ("b/i", .inForce), ("b/ii", .inForce), ("b/iii", .inForce), ("b/iv", .inForce), ("b/v", .inForce), ("b/vi", .inForce), ("b/i", .inForce), ("b/ii", .inForce), ("b/iii", .inForce), ("b/iv", .inForce), ("b/v", .inForce), ("b/i", .inForce), ("b/ii", .inForce), ("b/iii", .inForce), ("b/iv", .inForce), ("b/i", .inForce), ("b/ii", .inForce), ("b/iii", .inForce), ("b/i", .inForce), ("b/ii", .inForce), ("a", .inForce), ("b", .inForce), ("b/iii", .inForce), ("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("d/i", .inForce), ("d/ii", .inForce), ("d/iii", .inForce), ("d/iv", .inForce), ("d/v", .inForce)]⟩
noncomputable def s_9 : Sec := ⟨pfx0 ++ "9", .inForce, []⟩
noncomputable def secs0 : List Sec := [s_1, s_10, s_11, s_12, s_13, s_14, s_15, s_16, s_17, s_18, s_19, s_2, s_20, s_3, s_4, s_5, s_5X, s_6, s_7, s_8, s_9]
noncomputable def groups0 : List Group := [⟨"1", ["1"]⟩, ⟨"10", ["10"]⟩, ⟨"11", ["11"]⟩, ⟨"12", ["12"]⟩, ⟨"13", ["13"]⟩, ⟨"14", ["14"]⟩, ⟨"15", ["15"]⟩, ⟨"16", ["16"]⟩, ⟨"17", ["17"]⟩, ⟨"18", ["18"]⟩, ⟨"19", ["19"]⟩, ⟨"2", ["2"]⟩, ⟨"20", ["20"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5", "5X"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Rbi.Idx.REG_RBI_94ubr010710f

namespace IndianLaw.Regulators.Rbi.Idx.REG_RBI_apdicirfl030513
noncomputable def pfx0 : String := "/in/reg/rbi/REG_RBI_apdicirfl030513/s"
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, []⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, []⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, []⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, []⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, []⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, []⟩
noncomputable def s_8 : Sec := ⟨pfx0 ++ "8", .inForce, []⟩
noncomputable def secs0 : List Sec := [s_2, s_3, s_4, s_5, s_6, s_7, s_8]
noncomputable def groups0 : List Group := [⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Rbi.Idx.REG_RBI_apdicirfl030513

namespace IndianLaw.Regulators.Rbi.Idx.REG_RBI_changenamecooperativebanksec2a4d45aaf140
noncomputable def pfx0 : String := "/in/reg/rbi/REG_RBI_changenamecooperativebanksec2a4d45aaf140/s"
noncomputable def s_1 : Sec := ⟨pfx0 ++ "1", .inForce, []⟩
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, []⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, []⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, []⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, []⟩
noncomputable def secs0 : List Sec := [s_1, s_2, s_3, s_4, s_5]
noncomputable def groups0 : List Group := [⟨"1", ["1"]⟩, ⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Rbi.Idx.REG_RBI_changenamecooperativebanksec2a4d45aaf140

namespace IndianLaw.Regulators.Rbi.Idx.REG_RBI_mc163180909f
noncomputable def pfx0 : String := "/in/reg/rbi/REG_RBI_mc163180909f/s"
noncomputable def s_1 : Sec := ⟨pfx0 ++ "1", .inForce, [("i", .inForce), ("i/ii", .inForce)]⟩
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, [("i", .inForce), ("i/i", .inForce), ("i/ii", .inForce), ("i/i", .inForce), ("i/ii", .inForce), ("i/i", .inForce), ("i/ii", .inForce)]⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("e", .inForce), ("f", .inForce), ("g", .inForce), ("h", .inForce), ("i", .inForce), ("j", .inForce), ("k", .inForce), ("l", .inForce), ("n", .inForce), ("n/i", .inForce), ("n/ii", .inForce), ("n/i", .inForce), ("n/ii", .inForce), ("n/iii", .inForce), ("n/iv", .inForce), ("n/v", .inForce)]⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, []⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, []⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, []⟩
noncomputable def secs0 : List Sec := [s_1, s_2, s_3, s_4, s_6, s_7]
noncomputable def groups0 : List Group := [⟨"1", ["1"]⟩, ⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Rbi.Idx.REG_RBI_mc163180909f

namespace IndianLaw.Regulators.Rbi.Idx.REG_RBI_mcmrr0809
noncomputable def pfx0 : String := "/in/reg/rbi/REG_RBI_mcmrr0809/s"
noncomputable def s_1 : Sec := ⟨pfx0 ++ "1", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("a", .inForce)]⟩
noncomputable def s_10 : Sec := ⟨pfx0 ++ "10", .inForce, []⟩
noncomputable def s_15 : Sec := ⟨pfx0 ++ "15", .inForce, []⟩
noncomputable def s_17 : Sec := ⟨pfx0 ++ "17", .inForce, []⟩
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, []⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("e", .inForce), ("f", .inForce), ("g", .inForce), ("h", .inForce), ("i", .inForce), ("j", .inForce), ("k", .inForce), ("l", .inForce), ("m", .inForce), ("n", .inForce), ("o", .inForce), ("p", .inForce), ("p/i", .inForce), ("p/ii", .inForce), ("p/iii", .inForce), ("p/i", .inForce), ("p/ii", .inForce), ("p/iii", .inForce), ("p/i", .inForce), ("p/ii", .inForce), ("p/iii", .inForce), ("p/iv", .inForce)]⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, [("2", .inForce)]⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, []⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, []⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, [("i", .inForce), ("i/ii", .inForce), ("i/iii", .inForce), ("i/iv", .inForce), ("i/v", .inForce)]⟩
noncomputable def s_8 : Sec := ⟨pfx0 ++ "8", .inForce, []⟩
noncomputable def s_9 : Sec := ⟨pfx0 ++ "9", .inForce, []⟩
noncomputable def secs0 : List Sec := [s_1, s_10, s_15, s_17, s_2, s_3, s_4, s_5, s_6, s_7, s_8, s_9]
noncomputable def groups0 : List Group := [⟨"1", ["1"]⟩, ⟨"10", ["10"]⟩, ⟨"15", ["15"]⟩, ⟨"17", ["17"]⟩, ⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Rbi.Idx.REG_RBI_mcmrr0809

namespace IndianLaw.Regulators.Rbi.Idx.REG_RBI_nt10715d00f793d6d44e88cb1666fb1a4e791
noncomputable def pfx0 : String := "/in/reg/rbi/REG_RBI_nt10715d00f793d6d44e88cb1666fb1a4e791/s"
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, []⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, []⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, []⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, []⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, []⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, []⟩
noncomputable def secs0 : List Sec := [s_2, s_3, s_4, s_5, s_6, s_7]
noncomputable def groups0 : List Group := [⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Rbi.Idx.REG_RBI_nt10715d00f793d6d44e88cb1666fb1a4e791
