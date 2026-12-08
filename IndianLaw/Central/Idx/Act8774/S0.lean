import IndianLaw.Kernel.Basic
import IndianLaw.Kernel.Index

/-! The Customs Tariff Act, 1975 (IND_central_8774) — Verified Index Shard 0 (18 sections). -/

namespace IndianLaw.Central.Idx.Act8774.S0
open IndianLaw

noncomputable def pfx : String := "/in/central/IND_central_8774/s"

noncomputable def «spreamble» : Sec := ⟨pfx ++ "preamble", .inForce, []⟩
noncomputable def «s1» : Sec := ⟨pfx ++ "1", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce), ("2", .inForce)]⟩
noncomputable def «s10» : Sec := ⟨pfx ++ "10", .inForce, []⟩
noncomputable def «s11» : Sec := ⟨pfx ++ "11", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("e", .inForce), ("f", .inForce), ("g", .inForce), ("h", .inForce), ("ij", .inForce), ("2", .inForce), ("2", .inForce)]⟩
noncomputable def «s12» : Sec := ⟨pfx ++ "12", .inForce, [("1", .inForce), ("2", .inForce)]⟩
noncomputable def «s13» : Sec := ⟨pfx ++ "13", .inForce, []⟩
noncomputable def «s14» : Sec := ⟨pfx ++ "14", .inForce, []⟩
noncomputable def «s15» : Sec := ⟨pfx ++ "15", .inForce, []⟩
noncomputable def «s2» : Sec := ⟨pfx ++ "2", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("1", .inForce), ("2", .inForce)]⟩
noncomputable def «s3» : Sec := ⟨pfx ++ "3", .inForce, [("a", .inForce), ("b", .inForce)]⟩
noncomputable def «s4» : Sec := ⟨pfx ++ "4", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("c/i", .inForce), ("c/ii", .inForce), ("c/i", .inForce), ("c/ii", .inForce), ("2", .inForce), ("2/d", .inForce)]⟩
noncomputable def «s5» : Sec := ⟨pfx ++ "5", .inForce, [("1", .inForce), ("2", .inForce), ("4", .inForce)]⟩
noncomputable def «s6» : Sec := ⟨pfx ++ "6", .inForce, []⟩
noncomputable def «s7» : Sec := ⟨pfx ++ "7", .inForce, []⟩
noncomputable def «s8» : Sec := ⟨pfx ++ "8", .inForce, [("a", .inForce), ("b", .inForce), ("a", .inForce), ("a/i", .inForce), ("a/ii", .inForce), ("a/iii", .inForce), ("a/iv", .inForce), ("a/v", .inForce), ("a/vi", .inForce), ("b", .inForce)]⟩
noncomputable def «s9» : Sec := ⟨pfx ++ "9", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("e", .inForce)]⟩
noncomputable def «s9B» : Sec := ⟨pfx ++ "9B", .inForce, [("1", .inForce), ("1/a", .inForce), ("1/b", .inForce), ("1/b/i", .inForce), ("1/b/ii", .inForce), ("1/b/iii", .inForce), ("1/c", .inForce), ("1/c/i", .inForce), ("1/c/ii", .inForce), ("2", .inForce)]⟩
noncomputable def «s9C» : Sec := ⟨pfx ++ "9C", .inForce, [("i", .inForce), ("i/ii", .inForce), ("1A", .inForce), ("1B", .inForce), ("1B/a", .inForce), ("1B/b", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce), ("5", .inForce)]⟩

noncomputable def secs : List Sec := [«spreamble», «s1», «s10», «s11», «s12», «s13», «s14», «s15», «s2», «s3», «s4», «s5», «s6», «s7», «s8», «s9», «s9B», «s9C»]
noncomputable def groups : List Group := [⟨"", ["preamble"]⟩, ⟨"1", ["1"]⟩, ⟨"10", ["10"]⟩, ⟨"11", ["11"]⟩, ⟨"12", ["12"]⟩, ⟨"13", ["13"]⟩, ⟨"14", ["14"]⟩, ⟨"15", ["15"]⟩, ⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9", "9B", "9C"]⟩]
noncomputable def part : IndexPart := ⟨false, pfx, "", "", secs, groups, by decide +kernel⟩

end IndianLaw.Central.Idx.Act8774.S0
