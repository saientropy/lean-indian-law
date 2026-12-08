import IndianLaw.Kernel.Basic
import IndianLaw.Kernel.Index

/-! The Central Laws (Extension to Jammu and Kashmir) Act, 1968 (IND_central_1555) — Verified Index Shard 0 (8 sections). -/

namespace IndianLaw.Central.Idx.Act1555.S0
open IndianLaw

noncomputable def pfx : String := "/in/central/IND_central_1555/s"

noncomputable def «spreamble» : Sec := ⟨pfx ++ "preamble", .inForce, []⟩
noncomputable def «s1» : Sec := ⟨pfx ++ "1", .inForce, [("1", .inForce), ("2", .inForce)]⟩
noncomputable def «s2» : Sec := ⟨pfx ++ "2", .inForce, [("1", .inForce), ("2", .inForce)]⟩
noncomputable def «s3» : Sec := ⟨pfx ++ "3", .inForce, []⟩
noncomputable def «s4» : Sec := ⟨pfx ++ "4", .inForce, []⟩
noncomputable def «s5» : Sec := ⟨pfx ++ "5", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce)]⟩
noncomputable def «s6» : Sec := ⟨pfx ++ "6", .inForce, [("1", .inForce), ("2", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("2/c", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("2/b", .inForce), ("2/b", .inForce), ("2/b/i", .inForce), ("2/b/ii", .inForce), ("2/b/iii", .inForce), ("2/a", .inForce), ("2/b", .inForce)]⟩
noncomputable def «s620C» : Sec := ⟨pfx ++ "620C", .inForce, [("a", .inForce), ("b", .inForce), ("b", .inForce), ("b", .inForce)]⟩

noncomputable def secs : List Sec := [«spreamble», «s1», «s2», «s3», «s4», «s5», «s6», «s620C»]
noncomputable def groups : List Group := [⟨"", ["preamble"]⟩, ⟨"1", ["1"]⟩, ⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"620", ["620C"]⟩]
noncomputable def part : IndexPart := ⟨false, pfx, "", "", secs, groups, by decide +kernel⟩

end IndianLaw.Central.Idx.Act1555.S0
