import IndianLaw.Kernel.Basic
import IndianLaw.Kernel.Index

/-! The Agricultural Produce (Grading and Marking) Act, 1937 (IND_central_2403) — Verified Index Shard 0 (13 sections). -/

namespace IndianLaw.Central.Idx.Act2403.S0
open IndianLaw

noncomputable def pfx : String := "/in/central/IND_central_2403/s"

noncomputable def «spreamble» : Sec := ⟨pfx ++ "preamble", .inForce, []⟩
noncomputable def «s1» : Sec := ⟨pfx ++ "1", .inForce, [("2", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("2/c", .inForce), ("2/d", .inForce), ("2/e", .inForce), ("2/f", .inForce), ("2/g", .inForce), ("2/h", .inForce), ("2/i", .inForce), ("2/i/i", .inForce), ("2/i/ii", .inForce), ("2/i/iii", .inForce)]⟩
noncomputable def «s3» : Sec := ⟨pfx ++ "3", .inForce, [("2", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("2/c", .inForce), ("2/d", .inForce), ("2/e", .inForce), ("2/f", .inForce), ("2/g", .inForce), ("2/ga", .inForce), ("2/gb", .inForce), ("2/h", .inForce)]⟩
noncomputable def «s3B» : Sec := ⟨pfx ++ "3B", .inForce, [("1", .inForce), ("2", .inForce)]⟩
noncomputable def «s4» : Sec := ⟨pfx ++ "4", .inForce, []⟩
noncomputable def «s41» : Sec := ⟨pfx ++ "41", .inForce, []⟩
noncomputable def «s5» : Sec := ⟨pfx ++ "5", .inForce, []⟩
noncomputable def «s5A» : Sec := ⟨pfx ++ "5A", .inForce, []⟩
noncomputable def «s5B» : Sec := ⟨pfx ++ "5B", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce)]⟩
noncomputable def «s5C» : Sec := ⟨pfx ++ "5C", .inForce, [("1", .inForce), ("2", .inForce)]⟩
noncomputable def «s5D» : Sec := ⟨pfx ++ "5D", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce)]⟩
noncomputable def «s5E» : Sec := ⟨pfx ++ "5E", .inForce, []⟩
noncomputable def «s6» : Sec := ⟨pfx ++ "6", .inForce, []⟩

noncomputable def secs : List Sec := [«spreamble», «s1», «s3», «s3B», «s4», «s41», «s5», «s5A», «s5B», «s5C», «s5D», «s5E», «s6»]
noncomputable def groups : List Group := [⟨"", ["preamble"]⟩, ⟨"1", ["1"]⟩, ⟨"3", ["3", "3B"]⟩, ⟨"4", ["4"]⟩, ⟨"41", ["41"]⟩, ⟨"5", ["5", "5A", "5B", "5C", "5D", "5E"]⟩, ⟨"6", ["6"]⟩]
noncomputable def part : IndexPart := ⟨false, pfx, "", "", secs, groups, by decide +kernel⟩

end IndianLaw.Central.Idx.Act2403.S0
