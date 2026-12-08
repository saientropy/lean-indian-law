import IndianLaw.Kernel.Basic
import IndianLaw.Kernel.Index

/-! The Goa, Daman and Diu (Extension of the Code of Civil Procedure and the Arbitration Act) Act, 1965 (IND_central_1575) — Verified Index Shard 0 (7 sections). -/

namespace IndianLaw.Central.Idx.Act1575.S0
open IndianLaw

noncomputable def pfx : String := "/in/central/IND_central_1575/s"

noncomputable def «s1» : Sec := ⟨pfx ++ "1", .inForce, [("1", .inForce), ("2", .inForce)]⟩
noncomputable def «s2» : Sec := ⟨pfx ++ "2", .inForce, [("a", .inForce), ("b", .inForce)]⟩
noncomputable def «s3» : Sec := ⟨pfx ++ "3", .inForce, []⟩
noncomputable def «s4» : Sec := ⟨pfx ++ "4", .inForce, [("1", .inForce), ("1/a", .inForce), ("1/b", .inForce), ("1/c", .inForce), ("2", .inForce)]⟩
noncomputable def «s5» : Sec := ⟨pfx ++ "5", .inForce, [("1", .inForce), ("1/a", .inForce), ("1/a/i", .inForce), ("1/a/ii", .inForce), ("1/b", .inForce), ("2", .inForce)]⟩
noncomputable def «s6» : Sec := ⟨pfx ++ "6", .inForce, []⟩
noncomputable def «s7» : Sec := ⟨pfx ++ "7", .inForce, [("i", .inForce), ("i/ii", .inForce), ("i/iii", .inForce)]⟩

noncomputable def secs : List Sec := [«s1», «s2», «s3», «s4», «s5», «s6», «s7»]
noncomputable def groups : List Group := [⟨"1", ["1"]⟩, ⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩]
noncomputable def part : IndexPart := ⟨false, pfx, "", "", secs, groups, by decide +kernel⟩

end IndianLaw.Central.Idx.Act1575.S0
