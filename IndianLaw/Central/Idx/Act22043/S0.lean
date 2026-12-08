import IndianLaw.Kernel.Basic
import IndianLaw.Kernel.Index

/-! The Industrial Employmnet (Standing Orders) Act, 1946 (IND_central_22043) — Verified Index Shard 0 (17 sections). -/

namespace IndianLaw.Central.Idx.Act22043.S0
open IndianLaw

noncomputable def pfx : String := "/in/central/IND_central_22043/s"

noncomputable def «s1» : Sec := ⟨pfx ++ "1", .inForce, [("1", .inForce), ("2", .inForce), ("4", .inForce), ("4/i", .inForce), ("4/i/ii", .inForce), ("4/i/iii", .inForce), ("4/i/i", .inForce), ("4/i/ii", .inForce), ("4/i/iii", .inForce), ("4/i/iv", .inForce)]⟩
noncomputable def «s10» : Sec := ⟨pfx ++ "10", .inForce, [("2", .inForce), ("3", .inForce), ("4", .inForce), ("4/i", .inForce), ("4/i/ii", .inForce), ("4/a", .inForce)]⟩
noncomputable def «s10A» : Sec := ⟨pfx ++ "10A", .inForce, [("1", .inForce), ("1/a", .inForce), ("1/b", .inForce), ("2", .inForce), ("3", .inForce)]⟩
noncomputable def «s11» : Sec := ⟨pfx ++ "11", .inForce, [("2", .inForce)]⟩
noncomputable def «s12» : Sec := ⟨pfx ++ "12", .inForce, [("a", .inForce), ("b", .inForce), ("2", .inForce)]⟩
noncomputable def «s13» : Sec := ⟨pfx ++ "13", .inForce, [("2", .inForce), ("3", .inForce), ("4", .inForce), ("4/i", .inForce), ("4/i/ii", .inForce), ("4/i/i", .inForce), ("4/i/ii", .inForce), ("4/i/iii", .inForce), ("4/b", .inForce), ("4/c", .inForce), ("2B", .inForce), ("2C", .inForce)]⟩
noncomputable def «s13B» : Sec := ⟨pfx ++ "13B", .inForce, [("2", .inForce)]⟩
noncomputable def «s14» : Sec := ⟨pfx ++ "14", .inForce, [("a", .inForce), ("b", .inForce)]⟩
noncomputable def «s15» : Sec := ⟨pfx ++ "15", .inForce, [("2", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("2/c", .inForce), ("2/d", .inForce), ("2/e", .inForce), ("3", .inForce), ("3/a", .inForce), ("3/b", .inForce)]⟩
noncomputable def «s2» : Sec := ⟨pfx ++ "2", .inForce, [("b", .inForce), ("d", .inForce), ("d/i", .inForce), ("d/ii", .inForce), ("d/iii", .inForce), ("e", .inForce), ("e/i", .inForce), ("e/iii", .inForce), ("e/iv", .inForce), ("f", .inForce), ("g", .inForce), ("h", .inForce), ("a", .inForce), ("c", .inForce), ("d", .inForce), ("ef", .inForce), ("1", .inForce), ("1/b", .inForce), ("2", .inForce), ("2/a", .inForce), ("2/b", .inForce)]⟩
noncomputable def «s3» : Sec := ⟨pfx ++ "3", .inForce, [("i", .inForce), ("i/ii", .inForce), ("b", .inForce)]⟩
noncomputable def «s4» : Sec := ⟨pfx ++ "4", .inForce, [("a", .inForce), ("b", .inForce)]⟩
noncomputable def «s5» : Sec := ⟨pfx ++ "5", .inForce, [("2", .inForce), ("3", .inForce), ("3/a", .inForce), ("3/a/i", .inForce), ("3/a/ii", .inForce), ("3/b", .inForce), ("3/b/i", .inForce), ("3/b/ii", .inForce), ("3/b/iii", .inForce), ("3/c", .inForce), ("3/c/i", .inForce), ("3/c/ii", .inForce), ("3/d", .inForce)]⟩
noncomputable def «s6» : Sec := ⟨pfx ++ "6", .inForce, [("2", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("2/b/i", .inForce), ("2/b/ii", .inForce)]⟩
noncomputable def «s7» : Sec := ⟨pfx ++ "7", .inForce, []⟩
noncomputable def «s8» : Sec := ⟨pfx ++ "8", .inForce, []⟩
noncomputable def «s9» : Sec := ⟨pfx ++ "9", .inForce, []⟩

noncomputable def secs : List Sec := [«s1», «s10», «s10A», «s11», «s12», «s13», «s13B», «s14», «s15», «s2», «s3», «s4», «s5», «s6», «s7», «s8», «s9»]
noncomputable def groups : List Group := [⟨"1", ["1"]⟩, ⟨"10", ["10", "10A"]⟩, ⟨"11", ["11"]⟩, ⟨"12", ["12"]⟩, ⟨"13", ["13", "13B"]⟩, ⟨"14", ["14"]⟩, ⟨"15", ["15"]⟩, ⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9"]⟩]
noncomputable def part : IndexPart := ⟨false, pfx, "", "", secs, groups, by decide +kernel⟩

end IndianLaw.Central.Idx.Act22043.S0
