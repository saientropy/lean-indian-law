import IndianLaw.Kernel.Basic
import IndianLaw.Kernel.Index

/-! The Central Road and Infrastructure Fund Act, 2000 (IND_central_1931) — Verified Index Shard 0 (16 sections). -/

namespace IndianLaw.Central.Idx.Act1931.S0
open IndianLaw

noncomputable def pfx : String := "/in/central/IND_central_1931/s"

noncomputable def «s1» : Sec := ⟨pfx ++ "1", .inForce, [("2", .inForce), ("3", .inForce)]⟩
noncomputable def «s10» : Sec := ⟨pfx ++ "10", .inForce, [("i", .inForce), ("i/ii", .inForce), ("i/iv", .inForce), ("i/vi", .inForce), ("2", .inForce)]⟩
noncomputable def «s11» : Sec := ⟨pfx ++ "11", .inForce, [("2", .inForce), ("3", .inForce), ("3/a", .inForce), ("3/b", .inForce), ("4", .inForce), ("5", .inForce)]⟩
noncomputable def «s12» : Sec := ⟨pfx ++ "12", .inForce, [("1", .inForce), ("2", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("2/d", .inForce)]⟩
noncomputable def «s13» : Sec := ⟨pfx ++ "13", .inForce, []⟩
noncomputable def «s14» : Sec := ⟨pfx ++ "14", .inForce, [("a", .inForce), ("b", .inForce)]⟩
noncomputable def «s15» : Sec := ⟨pfx ++ "15", .inForce, [("1", .inForce), ("2", .inForce)]⟩
noncomputable def «s2» : Sec := ⟨pfx ++ "2", .inForce, [("3", .inForce)]⟩
noncomputable def «s3» : Sec := ⟨pfx ++ "3", .inForce, [("a", .omitted), ("b", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce)]⟩
noncomputable def «s4» : Sec := ⟨pfx ++ "4", .inForce, []⟩
noncomputable def «s5» : Sec := ⟨pfx ++ "5", .inForce, []⟩
noncomputable def «s6» : Sec := ⟨pfx ++ "6", .inForce, [("1", .inForce), ("2", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("2/c", .inForce), ("2/d", .inForce)]⟩
noncomputable def «s7» : Sec := ⟨pfx ++ "7", .inForce, [("i", .inForce), ("i/ii", .inForce), ("i/iii", .inForce), ("i/iv", .inForce), ("i/v", .inForce), ("2", .inForce), ("3", .inForce)]⟩
noncomputable def «s7A» : Sec := ⟨pfx ++ "7A", .inForce, []⟩
noncomputable def «s8» : Sec := ⟨pfx ++ "8", .inForce, [("1", .inForce), ("2", .inForce)]⟩
noncomputable def «s9» : Sec := ⟨pfx ++ "9", .inForce, [("a", .inForce), ("b", .inForce)]⟩

noncomputable def secs : List Sec := [«s1», «s10», «s11», «s12», «s13», «s14», «s15», «s2», «s3», «s4», «s5», «s6», «s7», «s7A», «s8», «s9»]
noncomputable def groups : List Group := [⟨"1", ["1"]⟩, ⟨"10", ["10"]⟩, ⟨"11", ["11"]⟩, ⟨"12", ["12"]⟩, ⟨"13", ["13"]⟩, ⟨"14", ["14"]⟩, ⟨"15", ["15"]⟩, ⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7", "7A"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9"]⟩]
noncomputable def part : IndexPart := ⟨false, pfx, "", "", secs, groups, by decide +kernel⟩

end IndianLaw.Central.Idx.Act1931.S0
