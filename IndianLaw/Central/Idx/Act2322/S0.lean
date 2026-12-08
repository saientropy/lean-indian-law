import IndianLaw.Kernel.Basic
import IndianLaw.Kernel.Index

/-! The Bankers Books Evidence Act, 1891 (IND_central_2322) — Verified Index Shard 0 (8 sections). -/

namespace IndianLaw.Central.Idx.Act2322.S0
open IndianLaw

noncomputable def pfx : String := "/in/central/IND_central_2322/s"

noncomputable def «spreamble» : Sec := ⟨pfx ++ "preamble", .inForce, []⟩
noncomputable def «s1» : Sec := ⟨pfx ++ "1", .inForce, []⟩
noncomputable def «s2» : Sec := ⟨pfx ++ "2", .inForce, [("1", .inForce), ("1A", .inForce), ("2", .inForce), ("2/b", .inForce), ("3", .inForce), ("4", .inForce), ("4/i", .inForce), ("4/i/ii", .inForce), ("4/i/iii", .inForce)]⟩
noncomputable def «s3» : Sec := ⟨pfx ++ "3", .inForce, [("5", .inForce), ("6", .inForce), ("7", .inForce), ("8", .inForce), ("8/a", .inForce), ("8/b", .inForce), ("8/a", .inForce), ("8/b", .inForce), ("8/b/A", .inForce), ("8/b/B", .inForce), ("8/b/C", .inForce), ("8/b/D", .inForce), ("8/b/E", .inForce), ("8/b/F", .inForce), ("8/b/G", .inForce), ("8/b/H", .inForce), ("8/c", .inForce)]⟩
noncomputable def «s5» : Sec := ⟨pfx ++ "5", .inForce, []⟩
noncomputable def «s6» : Sec := ⟨pfx ++ "6", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce)]⟩
noncomputable def «s7» : Sec := ⟨pfx ++ "7", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce)]⟩
noncomputable def «s8» : Sec := ⟨pfx ++ "8", .inForce, []⟩

noncomputable def secs : List Sec := [«spreamble», «s1», «s2», «s3», «s5», «s6», «s7», «s8»]
noncomputable def groups : List Group := [⟨"", ["preamble"]⟩, ⟨"1", ["1"]⟩, ⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩]
noncomputable def part : IndexPart := ⟨false, pfx, "", "", secs, groups, by decide +kernel⟩

end IndianLaw.Central.Idx.Act2322.S0
