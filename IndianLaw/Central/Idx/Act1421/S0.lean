import IndianLaw.Kernel.Basic
import IndianLaw.Kernel.Index

/-! The Mines and Minerals (Development and Regulation) Act, 1957 (IND_central_1421) — Verified Index Shard 0 (20 sections). -/

namespace IndianLaw.Central.Idx.Act1421.S0
open IndianLaw

noncomputable def pfx : String := "/in/central/IND_central_1421/s"

noncomputable def «s1» : Sec := ⟨pfx ++ "1", .inForce, []⟩
noncomputable def «s10» : Sec := ⟨pfx ++ "10", .inForce, [("2", .inForce), ("3", .inForce), ("3/a", .inForce), ("3/b", .inForce), ("3/c", .inForce), ("3/d", .inForce), ("3/e", .inForce), ("4", .inForce), ("5", .inForce), ("6", .inForce), ("7", .inForce), ("8", .inForce), ("9", .inForce)]⟩
noncomputable def «s11» : Sec := ⟨pfx ++ "11", .inForce, [("2", .inForce)]⟩
noncomputable def «s12» : Sec := ⟨pfx ++ "12", .inForce, [("1", .inForce), ("2", .inForce), ("2/i", .inForce)]⟩
noncomputable def «s13» : Sec := ⟨pfx ++ "13", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce), ("3/a", .inForce), ("4", .inForce)]⟩
noncomputable def «s14» : Sec := ⟨pfx ++ "14", .inForce, []⟩
noncomputable def «s15» : Sec := ⟨pfx ++ "15", .inForce, []⟩
noncomputable def «s17» : Sec := ⟨pfx ++ "17", .inForce, [("1", .inForce), ("2", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("2/b/i", .inForce), ("2/b/ii", .inForce), ("2/c", .inForce), ("2/c/i", .inForce), ("2/c/ii", .inForce), ("2/d", .inForce)]⟩
noncomputable def «s18» : Sec := ⟨pfx ++ "18", .inForce, [("1", .inForce), ("2", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("2/c", .inForce), ("3", .inForce), ("4", .inForce), ("5", .inForce), ("6", .inForce), ("6/a", .inForce), ("6/b", .inForce), ("7", .inForce), ("8", .inForce), ("8/a", .inForce), ("8/b", .inForce), ("8/c", .inForce), ("8/d", .inForce), ("8/e", .inForce), ("8/f", .inForce), ("9", .inForce), ("10", .inForce), ("11", .inForce), ("12", .inForce)]⟩
noncomputable def «s19» : Sec := ⟨pfx ++ "19", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce), ("4/i", .inForce), ("4/i/ii", .inForce)]⟩
noncomputable def «s2» : Sec := ⟨pfx ++ "2", .inForce, [("1", .inForce), ("2", .inForce)]⟩
noncomputable def «s20» : Sec := ⟨pfx ++ "20", .inForce, []⟩
noncomputable def «s21» : Sec := ⟨pfx ++ "21", .inForce, []⟩
noncomputable def «s3» : Sec := ⟨pfx ++ "3", .inForce, []⟩
noncomputable def «s4» : Sec := ⟨pfx ++ "4", .inForce, [("i", .inForce), ("i/iii", .inForce)]⟩
noncomputable def «s5» : Sec := ⟨pfx ++ "5", .inForce, []⟩
noncomputable def «s6» : Sec := ⟨pfx ++ "6", .inForce, []⟩
noncomputable def «s7» : Sec := ⟨pfx ++ "7", .inForce, []⟩
noncomputable def «s8» : Sec := ⟨pfx ++ "8", .inForce, [("2", .inForce), ("2/i", .inForce), ("2/i/ii", .inForce), ("3", .inForce), ("3/i", .inForce), ("3/i/ii", .inForce), ("4", .inForce), ("5", .inForce)]⟩
noncomputable def «s9» : Sec := ⟨pfx ++ "9", .inForce, [("1", .inForce), ("1/a", .inForce), ("1/b", .inForce), ("2", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("3", .inForce), ("4", .inForce), ("4/a", .inForce), ("4/a/i", .inForce), ("4/a/i/A", .inForce), ("4/a/i/B", .inForce), ("4/a/ii", .inForce), ("4/a/iii", .inForce), ("4/a/iv", .inForce), ("4/b", .inForce), ("4/b/i", .inForce), ("4/b/ii", .inForce), ("4/b/iii", .inForce)]⟩

noncomputable def secs : List Sec := [«s1», «s10», «s11», «s12», «s13», «s14», «s15», «s17», «s18», «s19», «s2», «s20», «s21», «s3», «s4», «s5», «s6», «s7», «s8», «s9»]
noncomputable def groups : List Group := [⟨"1", ["1"]⟩, ⟨"10", ["10"]⟩, ⟨"11", ["11"]⟩, ⟨"12", ["12"]⟩, ⟨"13", ["13"]⟩, ⟨"14", ["14"]⟩, ⟨"15", ["15"]⟩, ⟨"17", ["17"]⟩, ⟨"18", ["18"]⟩, ⟨"19", ["19"]⟩, ⟨"2", ["2"]⟩, ⟨"20", ["20"]⟩, ⟨"21", ["21"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9"]⟩]
noncomputable def part : IndexPart := ⟨false, pfx, "", "", secs, groups, by decide +kernel⟩

end IndianLaw.Central.Idx.Act1421.S0
