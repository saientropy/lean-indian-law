import IndianLaw.Kernel.Basic
import IndianLaw.Kernel.Index

/-! Department of Financial Services (DFS) — Indexed Enactment Shard (1 enactment(s), 17 sections). -/

open IndianLaw

namespace IndianLaw.Regulators.Dfs.Idx.REG_DFS_thelifeinsurancecorporationgeneralregula
noncomputable def pfx0 : String := "/in/reg/dfs/REG_DFS_thelifeinsurancecorporationgeneralregula/s"
noncomputable def s_1 : Sec := ⟨pfx0 ++ "1", .inForce, [("1", .inForce), ("2", .inForce), ("2", .inForce)]⟩
noncomputable def s_10 : Sec := ⟨pfx0 ++ "10", .inForce, [("3", .inForce)]⟩
noncomputable def s_11 : Sec := ⟨pfx0 ++ "11", .inForce, [("2", .inForce), ("3", .inForce), ("4", .inForce)]⟩
noncomputable def s_12 : Sec := ⟨pfx0 ++ "12", .inForce, []⟩
noncomputable def s_13 : Sec := ⟨pfx0 ++ "13", .inForce, []⟩
noncomputable def s_14 : Sec := ⟨pfx0 ++ "14", .inForce, [("2", .inForce)]⟩
noncomputable def s_15 : Sec := ⟨pfx0 ++ "15", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce)]⟩
noncomputable def s_16 : Sec := ⟨pfx0 ++ "16", .inForce, []⟩
noncomputable def s_17 : Sec := ⟨pfx0 ++ "17", .inForce, [("a", .inForce), ("b", .inForce)]⟩
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, [("2", .inForce)]⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, []⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, []⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, [("2", .inForce), ("3", .inForce)]⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, []⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, [("2", .inForce), ("2/ii", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("2/c", .inForce), ("2/d", .inForce), ("2/d/i", .inForce)]⟩
noncomputable def s_8 : Sec := ⟨pfx0 ++ "8", .inForce, []⟩
noncomputable def s_9 : Sec := ⟨pfx0 ++ "9", .inForce, []⟩
noncomputable def secs0 : List Sec := [s_1, s_10, s_11, s_12, s_13, s_14, s_15, s_16, s_17, s_2, s_3, s_4, s_5, s_6, s_7, s_8, s_9]
noncomputable def groups0 : List Group := [⟨"1", ["1"]⟩, ⟨"10", ["10"]⟩, ⟨"11", ["11"]⟩, ⟨"12", ["12"]⟩, ⟨"13", ["13"]⟩, ⟨"14", ["14"]⟩, ⟨"15", ["15"]⟩, ⟨"16", ["16"]⟩, ⟨"17", ["17"]⟩, ⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Dfs.Idx.REG_DFS_thelifeinsurancecorporationgeneralregula
