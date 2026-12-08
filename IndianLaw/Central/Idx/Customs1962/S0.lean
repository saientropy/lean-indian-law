import IndianLaw.Kernel.Basic
import IndianLaw.Kernel.Index

/-! The Customs Act,1962 (IND_central_2475) — Verified Index Shard 0 (3 sections). -/

namespace IndianLaw.Central.Idx.Customs1962.S0
open IndianLaw

noncomputable def pfx : String := "/in/central/IND_central_2475/s"

noncomputable def «s1» : Sec := ⟨pfx ++ "1", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce)]⟩
noncomputable def «s2» : Sec := ⟨pfx ++ "2", .inForce, [("1", .inForce), ("1A", .inForce), ("1B", .inForce), ("2", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("30A", .inForce), ("30AA", .inForce), ("30B", .inForce), ("31", .inForce), ("31/i", .inForce), ("31/i/ii", .inForce), ("31/i/iii", .inForce), ("21A", .inForce), ("22", .inForce), ("22/a", .inForce), ("22/b", .inForce), ("22/c", .inForce), ("22/d", .inForce), ("22/e", .inForce), ("23", .inForce), ("24", .inForce), ("25", .inForce), ("26", .inForce), ("27", .inForce), ("28", .inForce), ("28A", .inForce), ("29", .inForce), ("30", .inForce), ("10", .inForce), ("11", .inForce), ("12", .inForce), ("13", .inForce), ("14", .inForce), ("15", .inForce), ("16", .inForce), ("17", .inForce), ("18", .inForce), ("19", .inForce), ("19/c", .inForce), ("19/d", .inForce), ("32", .inForce), ("33", .inForce), ("34", .inForce), ("35", .inForce), ("36", .inForce), ("37", .inForce), ("38", .inForce), ("39", .inForce), ("40", .inForce), ("20", .inForce), ("20A", .inForce), ("21", .inForce), ("41", .inForce), ("42", .inForce), ("43", .inForce), ("44", .inForce)]⟩
noncomputable def «s5» : Sec := ⟨pfx ++ "5", .inForce, [("1", .inForce), ("1B", .inForce), ("2", .inForce), ("3", .inForce), ("3/a", .inForce), ("3/b", .inForce), ("3/c", .inForce), ("3/d", .inForce), ("3/e", .inForce), ("3/f", .inForce), ("5", .inForce)]⟩

noncomputable def secs : List Sec := [«s1», «s2», «s5»]
noncomputable def groups : List Group := [⟨"1", ["1"]⟩, ⟨"2", ["2"]⟩, ⟨"5", ["5"]⟩]
noncomputable def part : IndexPart := ⟨false, pfx, "", "", secs, groups, by decide +kernel⟩

end IndianLaw.Central.Idx.Customs1962.S0
