import IndianLaw.Kernel.Basic
import IndianLaw.Kernel.Index

/-! The National Capital Territory of Delhi Laws (Special Provisions) Second Act, 2011 (IND_central_2115) — Verified Index Shard 0 (6 sections). -/

namespace IndianLaw.Central.Idx.Act2115.S0
open IndianLaw

noncomputable def pfx : String := "/in/central/IND_central_2115/s"

noncomputable def «s1» : Sec := ⟨pfx ++ "1", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce)]⟩
noncomputable def «s2» : Sec := ⟨pfx ++ "2", .inForce, [("1", .inForce), ("1/a", .inForce), ("1/b", .inForce), ("1/c", .inForce), ("1/d", .inForce), ("1/f", .inForce), ("1/g", .inForce), ("1/h", .inForce), ("1/i", .inForce), ("1/i/ii", .inForce), ("1/i/iii", .inForce), ("1/i/i", .inForce), ("1/j", .inForce), ("2", .inForce)]⟩
noncomputable def «s3» : Sec := ⟨pfx ++ "3", .inForce, [("1", .inForce), ("1/a", .inForce), ("1/e", .inForce), ("1/f", .inForce), ("1/g", .inForce), ("2", .inForce), ("2/i", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("2/c", .inForce), ("4", .inForce)]⟩
noncomputable def «s4» : Sec := ⟨pfx ++ "4", .inForce, [("a", .inForce), ("b", .inForce)]⟩
noncomputable def «s5» : Sec := ⟨pfx ++ "5", .inForce, []⟩
noncomputable def «s6» : Sec := ⟨pfx ++ "6", .inForce, []⟩

noncomputable def secs : List Sec := [«s1», «s2», «s3», «s4», «s5», «s6»]
noncomputable def groups : List Group := [⟨"1", ["1"]⟩, ⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩]
noncomputable def part : IndexPart := ⟨false, pfx, "", "", secs, groups, by decide +kernel⟩

end IndianLaw.Central.Idx.Act2115.S0
