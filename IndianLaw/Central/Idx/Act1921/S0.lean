import IndianLaw.Kernel.Basic
import IndianLaw.Kernel.Index

/-! The Public Records Act, 1993 (IND_central_1921) — Verified Index Shard 0 (17 sections). -/

namespace IndianLaw.Central.Idx.Act1921.S0
open IndianLaw

noncomputable def pfx : String := "/in/central/IND_central_1921/s"

noncomputable def «s1» : Sec := ⟨pfx ++ "1", .inForce, [("1", .inForce), ("2", .inForce)]⟩
noncomputable def «s10» : Sec := ⟨pfx ++ "10", .inForce, []⟩
noncomputable def «s11» : Sec := ⟨pfx ++ "11", .inForce, [("1", .inForce), ("2", .inForce)]⟩
noncomputable def «s12» : Sec := ⟨pfx ++ "12", .inForce, [("1", .inForce), ("2", .inForce)]⟩
noncomputable def «s13» : Sec := ⟨pfx ++ "13", .inForce, [("1", .inForce), ("2", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("2/c", .inForce), ("2/d", .inForce), ("2/e", .inForce), ("3", .inForce)]⟩
noncomputable def «s14» : Sec := ⟨pfx ++ "14", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce)]⟩
noncomputable def «s15» : Sec := ⟨pfx ++ "15", .inForce, []⟩
noncomputable def «s16» : Sec := ⟨pfx ++ "16", .inForce, []⟩
noncomputable def «s17» : Sec := ⟨pfx ++ "17", .inForce, [("1", .inForce), ("2", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("2/c", .inForce), ("2/d", .inForce), ("2/e", .inForce), ("2/f", .inForce), ("2/g", .inForce), ("2/h", .inForce), ("2/j", .inForce), ("2/k", .inForce)]⟩
noncomputable def «s18» : Sec := ⟨pfx ++ "18", .inForce, []⟩
noncomputable def «s2» : Sec := ⟨pfx ++ "2", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("e", .inForce), ("e/i", .inForce), ("e/ii", .inForce), ("e/iii", .inForce), ("e/iv", .inForce), ("f", .inForce), ("f/i", .inForce), ("f/ii", .inForce), ("f/iii", .inForce), ("f/iv", .inForce), ("g", .inForce), ("2", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("2/c", .inForce), ("2/d", .inForce), ("2/e", .inForce), ("2/f", .inForce), ("2/g", .inForce), ("2/h", .inForce), ("2/i", .inForce), ("2/j", .inForce), ("2/k", .inForce), ("2/l", .inForce), ("2/m", .inForce), ("2/n", .inForce), ("2/o", .inForce), ("2/p", .inForce), ("2/q", .inForce), ("2/r", .inForce)]⟩
noncomputable def «s4» : Sec := ⟨pfx ++ "4", .inForce, []⟩
noncomputable def «s5» : Sec := ⟨pfx ++ "5", .inForce, [("1", .inForce), ("2", .inForce)]⟩
noncomputable def «s6» : Sec := ⟨pfx ++ "6", .inForce, [("1", .inForce), ("1/a", .inForce), ("1/b", .inForce), ("1/c", .inForce), ("1/d", .inForce), ("1/e", .inForce), ("1/f", .inForce), ("1/g", .inForce), ("1/h", .inForce), ("1/i", .inForce), ("1/j", .inForce), ("1/k", .inForce), ("1/l", .inForce), ("2", .inForce)]⟩
noncomputable def «s7» : Sec := ⟨pfx ++ "7", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce)]⟩
noncomputable def «s8» : Sec := ⟨pfx ++ "8", .inForce, [("1", .inForce), ("2", .inForce)]⟩
noncomputable def «s9» : Sec := ⟨pfx ++ "9", .inForce, []⟩

noncomputable def secs : List Sec := [«s1», «s10», «s11», «s12», «s13», «s14», «s15», «s16», «s17», «s18», «s2», «s4», «s5», «s6», «s7», «s8», «s9»]
noncomputable def groups : List Group := [⟨"1", ["1"]⟩, ⟨"10", ["10"]⟩, ⟨"11", ["11"]⟩, ⟨"12", ["12"]⟩, ⟨"13", ["13"]⟩, ⟨"14", ["14"]⟩, ⟨"15", ["15"]⟩, ⟨"16", ["16"]⟩, ⟨"17", ["17"]⟩, ⟨"18", ["18"]⟩, ⟨"2", ["2"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9"]⟩]
noncomputable def part : IndexPart := ⟨false, pfx, "", "", secs, groups, by decide +kernel⟩

end IndianLaw.Central.Idx.Act1921.S0
