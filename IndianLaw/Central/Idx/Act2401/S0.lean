import IndianLaw.Kernel.Basic
import IndianLaw.Kernel.Index

/-! The Petroleum Act, 1934 (IND_central_2401) — Verified Index Shard 0 (26 sections). -/

namespace IndianLaw.Central.Idx.Act2401.S0
open IndianLaw

noncomputable def pfx : String := "/in/central/IND_central_2401/s"

noncomputable def «s1» : Sec := ⟨pfx ++ "1", .inForce, []⟩
noncomputable def «s10» : Sec := ⟨pfx ++ "10", .inForce, []⟩
noncomputable def «s12» : Sec := ⟨pfx ++ "12", .inForce, []⟩
noncomputable def «s13» : Sec := ⟨pfx ++ "13", .inForce, [("1", .inForce), ("2", .inForce)]⟩
noncomputable def «s14» : Sec := ⟨pfx ++ "14", .inForce, [("2", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("2/c", .inForce)]⟩
noncomputable def «s15» : Sec := ⟨pfx ++ "15", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce)]⟩
noncomputable def «s16» : Sec := ⟨pfx ++ "16", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce), ("5", .inForce)]⟩
noncomputable def «s17» : Sec := ⟨pfx ++ "17", .inForce, []⟩
noncomputable def «s18» : Sec := ⟨pfx ++ "18", .inForce, []⟩
noncomputable def «s19» : Sec := ⟨pfx ++ "19", .inForce, [("2", .inForce), ("3", .inForce)]⟩
noncomputable def «s2» : Sec := ⟨pfx ++ "2", .inForce, []⟩
noncomputable def «s20» : Sec := ⟨pfx ++ "20", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce)]⟩
noncomputable def «s21» : Sec := ⟨pfx ++ "21", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("e", .inForce), ("f", .inForce), ("g", .inForce), ("h", .inForce), ("i", .inForce), ("j", .inForce), ("k", .inForce)]⟩
noncomputable def «s22» : Sec := ⟨pfx ++ "22", .inForce, []⟩
noncomputable def «s24» : Sec := ⟨pfx ++ "24", .inForce, [("a", .inForce), ("b", .inForce), ("d", .inForce), ("e", .inForce), ("f", .inForce), ("2", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("2", .inForce)]⟩
noncomputable def «s25» : Sec := ⟨pfx ++ "25", .inForce, [("1", .inForce)]⟩
noncomputable def «s26» : Sec := ⟨pfx ++ "26", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce)]⟩
noncomputable def «s28» : Sec := ⟨pfx ++ "28", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce)]⟩
noncomputable def «s29» : Sec := ⟨pfx ++ "29", .inForce, [("1", .inForce), ("1/a", .inForce), ("1/b", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce)]⟩
noncomputable def «s3» : Sec := ⟨pfx ++ "3", .inForce, [("2", .inForce)]⟩
noncomputable def «s31» : Sec := ⟨pfx ++ "31", .inForce, [("a", .inForce), ("b", .inForce)]⟩
noncomputable def «s4» : Sec := ⟨pfx ++ "4", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("e", .inForce), ("f", .inForce), ("g", .inForce), ("h", .inForce), ("i", .inForce), ("j", .inForce), ("k", .inForce), ("l", .inForce)]⟩
noncomputable def «s5» : Sec := ⟨pfx ++ "5", .inForce, [("1", .inForce), ("2", .inForce), ("2/a", .inForce), ("2/b", .inForce)]⟩
noncomputable def «s6» : Sec := ⟨pfx ++ "6", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("e", .inForce), ("e/i", .inForce), ("e/ii", .inForce)]⟩
noncomputable def «s8» : Sec := ⟨pfx ++ "8", .inForce, [("1", .inForce), ("2", .inForce)]⟩
noncomputable def «s9» : Sec := ⟨pfx ++ "9", .inForce, [("1", .inForce), ("1/a", .inForce), ("1/b", .inForce)]⟩

noncomputable def secs : List Sec := [«s1», «s10», «s12», «s13», «s14», «s15», «s16», «s17», «s18», «s19», «s2», «s20», «s21», «s22», «s24», «s25», «s26», «s28», «s29», «s3», «s31», «s4», «s5», «s6», «s8», «s9»]
noncomputable def groups : List Group := [⟨"1", ["1"]⟩, ⟨"10", ["10"]⟩, ⟨"12", ["12"]⟩, ⟨"13", ["13"]⟩, ⟨"14", ["14"]⟩, ⟨"15", ["15"]⟩, ⟨"16", ["16"]⟩, ⟨"17", ["17"]⟩, ⟨"18", ["18"]⟩, ⟨"19", ["19"]⟩, ⟨"2", ["2"]⟩, ⟨"20", ["20"]⟩, ⟨"21", ["21"]⟩, ⟨"22", ["22"]⟩, ⟨"24", ["24"]⟩, ⟨"25", ["25"]⟩, ⟨"26", ["26"]⟩, ⟨"28", ["28"]⟩, ⟨"29", ["29"]⟩, ⟨"3", ["3"]⟩, ⟨"31", ["31"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9"]⟩]
noncomputable def part : IndexPart := ⟨false, pfx, "", "", secs, groups, by decide +kernel⟩

end IndianLaw.Central.Idx.Act2401.S0
