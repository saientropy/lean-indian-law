import IndianLaw.Kernel.Basic
import IndianLaw.Kernel.Index

/-! The Disturbed Areas (Special Courts) Act, 1976 (IND_central_1482) — Verified Index Shard 0 (10 sections). -/

namespace IndianLaw.Central.Idx.Act1482.S0
open IndianLaw

noncomputable def pfx : String := "/in/central/IND_central_1482/s"

noncomputable def «s1» : Sec := ⟨pfx ++ "1", .inForce, []⟩
noncomputable def «s10» : Sec := ⟨pfx ++ "10", .inForce, [("1", .inForce), ("2", .inForce)]⟩
noncomputable def «s2» : Sec := ⟨pfx ++ "2", .inForce, [("a", .inForce), ("a/i", .inForce), ("a/ii", .inForce)]⟩
noncomputable def «s3» : Sec := ⟨pfx ++ "3", .inForce, []⟩
noncomputable def «s4» : Sec := ⟨pfx ++ "4", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce), ("3/a", .inForce), ("3/b", .inForce), ("4", .inForce)]⟩
noncomputable def «s5» : Sec := ⟨pfx ++ "5", .inForce, [("1", .inForce), ("2", .inForce)]⟩
noncomputable def «s6» : Sec := ⟨pfx ++ "6", .inForce, [("1", .inForce), ("2", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("3", .inForce), ("4", .inForce), ("5", .inForce), ("6", .inForce)]⟩
noncomputable def «s7» : Sec := ⟨pfx ++ "7", .inForce, []⟩
noncomputable def «s8» : Sec := ⟨pfx ++ "8", .inForce, []⟩
noncomputable def «s9» : Sec := ⟨pfx ++ "9", .inForce, [("1", .inForce), ("2", .inForce)]⟩

noncomputable def secs : List Sec := [«s1», «s10», «s2», «s3», «s4», «s5», «s6», «s7», «s8», «s9»]
noncomputable def groups : List Group := [⟨"1", ["1"]⟩, ⟨"10", ["10"]⟩, ⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9"]⟩]
noncomputable def part : IndexPart := ⟨false, pfx, "", "", secs, groups, by decide +kernel⟩

end IndianLaw.Central.Idx.Act1482.S0
