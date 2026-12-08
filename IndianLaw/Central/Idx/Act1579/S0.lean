import IndianLaw.Kernel.Basic
import IndianLaw.Kernel.Index

/-! The Essential Commodities Act, 1955 (IND_central_1579) — Verified Index Shard 0 (19 sections). -/

namespace IndianLaw.Central.Idx.Act1579.S0
open IndianLaw

noncomputable def pfx : String := "/in/central/IND_central_1579/s"

noncomputable def «s1» : Sec := ⟨pfx ++ "1", .inForce, []⟩
noncomputable def «s10» : Sec := ⟨pfx ++ "10", .inForce, [("2", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("2", .inForce), ("3", .inForce)]⟩
noncomputable def «s10C» : Sec := ⟨pfx ++ "10C", .inForce, [("2", .inForce)]⟩
noncomputable def «s11» : Sec := ⟨pfx ++ "11", .inForce, [("a", .inForce), ("b", .inForce), ("2", .inForce), ("2/a", .inForce), ("2/a/ii", .inForce), ("2/a/iii", .inForce), ("2/b", .inForce), ("3", .inForce)]⟩
noncomputable def «s13» : Sec := ⟨pfx ++ "13", .inForce, []⟩
noncomputable def «s14» : Sec := ⟨pfx ++ "14", .inForce, []⟩
noncomputable def «s15» : Sec := ⟨pfx ++ "15", .inForce, [("2", .inForce), ("2/a", .inForce), ("2/b", .inForce)]⟩
noncomputable def «s16» : Sec := ⟨pfx ++ "16", .inForce, [("a", .inForce), ("b", .inForce), ("2", .inForce), ("3", .inForce), ("1", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce), ("5", .inForce), ("6", .inForce), ("7", .inForce), ("7/ii", .inForce), ("7/iii", .inForce)]⟩
noncomputable def «s2» : Sec := ⟨pfx ++ "2", .inForce, [("c", .inForce), ("4", .inForce), ("4/a", .inForce), ("4/b", .inForce), ("5", .inForce), ("5/a", .inForce), ("5/b", .inForce), ("5/b/i", .inForce), ("5/b/ii", .inForce), ("6", .inForce), ("4", .inForce), ("5", .inForce)]⟩
noncomputable def «s3» : Sec := ⟨pfx ++ "3", .inForce, [("2", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("2/c", .inForce), ("2/d", .inForce), ("2/e", .inForce), ("2/f", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("2/g", .inForce), ("2/h", .inForce), ("2/i", .inForce), ("2/i/ii", .inForce), ("2/j", .inForce), ("2/j/i", .inForce), ("2/j/ii", .inForce), ("2/j/iii", .inForce), ("3", .inForce), ("3/a", .inForce), ("3/b", .inForce), ("3/c", .inForce), ("3A", .inForce), ("3A/ii", .inForce), ("3A/iii", .inForce), ("3A/a", .inForce), ("3A/b", .inForce), ("3A/c", .inForce), ("3A/c/iv", .inForce), ("3B", .inForce), ("3B/a", .inForce), ("3B/b", .inForce), ("3B/c", .inForce), ("3B/d", .inForce), ("3C", .inForce), ("3C/a", .inForce), ("3C/b", .inForce), ("3C/c", .inForce), ("3C/d", .inForce), ("3C/a", .inForce), ("3C/b", .inForce), ("3C/c", .inForce), ("3C/d", .inForce), ("3D", .inForce), ("3E", .inForce), ("3E/a", .inForce), ("3E/b", .inForce)]⟩
noncomputable def «s4» : Sec := ⟨pfx ++ "4", .inForce, []⟩
noncomputable def «s5» : Sec := ⟨pfx ++ "5", .inForce, [("a", .inForce), ("b", .inForce), ("4", .inForce)]⟩
noncomputable def «s6» : Sec := ⟨pfx ++ "6", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("2", .inForce), ("2/i", .inForce), ("2/i/ii", .inForce), ("3", .inForce), ("3/a", .inForce), ("3/b", .inForce), ("3/c", .inForce)]⟩
noncomputable def «s6B» : Sec := ⟨pfx ++ "6B", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("2", .inForce), ("3", .inForce)]⟩
noncomputable def «s6C» : Sec := ⟨pfx ++ "6C", .inForce, [("2", .inForce), ("2/i", .inForce), ("2/i/ii", .inForce), ("2/i/iii", .inForce)]⟩
noncomputable def «s6D» : Sec := ⟨pfx ++ "6D", .inForce, []⟩
noncomputable def «s7» : Sec := ⟨pfx ++ "7", .inForce, [("a", .inForce), ("a/i", .inForce), ("a/ii", .inForce), ("b", .inForce), ("c", .inForce), ("2", .inForce), ("2A", .inForce), ("2B", .inForce), ("3", .inForce), ("3/a", .inForce), ("3/b", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce)]⟩
noncomputable def «s8» : Sec := ⟨pfx ++ "8", .inForce, []⟩
noncomputable def «s9» : Sec := ⟨pfx ++ "9", .inForce, [("i", .inForce), ("i/ii", .inForce)]⟩

noncomputable def secs : List Sec := [«s1», «s10», «s10C», «s11», «s13», «s14», «s15», «s16», «s2», «s3», «s4», «s5», «s6», «s6B», «s6C», «s6D», «s7», «s8», «s9»]
noncomputable def groups : List Group := [⟨"1", ["1"]⟩, ⟨"10", ["10", "10C"]⟩, ⟨"11", ["11"]⟩, ⟨"13", ["13"]⟩, ⟨"14", ["14"]⟩, ⟨"15", ["15"]⟩, ⟨"16", ["16"]⟩, ⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6", "6B", "6C", "6D"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9"]⟩]
noncomputable def part : IndexPart := ⟨false, pfx, "", "", secs, groups, by decide +kernel⟩

end IndianLaw.Central.Idx.Act1579.S0
