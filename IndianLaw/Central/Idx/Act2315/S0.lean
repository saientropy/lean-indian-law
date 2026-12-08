import IndianLaw.Kernel.Basic
import IndianLaw.Kernel.Index

/-! The Revenue Recovery Act, 1890 (IND_central_2315) — Verified Index Shard 0 (11 sections). -/

namespace IndianLaw.Central.Idx.Act2315.S0
open IndianLaw

noncomputable def pfx : String := "/in/central/IND_central_2315/s"

noncomputable def «spreamble» : Sec := ⟨pfx ++ "preamble", .inForce, []⟩
noncomputable def «s1» : Sec := ⟨pfx ++ "1", .inForce, [("1", .inForce), ("2", .inForce)]⟩
noncomputable def «s10» : Sec := ⟨pfx ++ "10", .inForce, []⟩
noncomputable def «s2» : Sec := ⟨pfx ++ "2", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce)]⟩
noncomputable def «s3» : Sec := ⟨pfx ++ "3", .inForce, [("1", .inForce), ("1/a", .inForce), ("1/b", .inForce)]⟩
noncomputable def «s4» : Sec := ⟨pfx ++ "4", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce)]⟩
noncomputable def «s5» : Sec := ⟨pfx ++ "5", .inForce, [("2", .inForce), ("4", .inForce), ("3", .inForce)]⟩
noncomputable def «s6» : Sec := ⟨pfx ++ "6", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce), ("5", .inForce), ("5/a", .inForce), ("5/b", .inForce), ("5/c", .inForce)]⟩
noncomputable def «s7» : Sec := ⟨pfx ++ "7", .inForce, [("2", .inForce)]⟩
noncomputable def «s8» : Sec := ⟨pfx ++ "8", .inForce, []⟩
noncomputable def «s9» : Sec := ⟨pfx ++ "9", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce)]⟩

noncomputable def secs : List Sec := [«spreamble», «s1», «s10», «s2», «s3», «s4», «s5», «s6», «s7», «s8», «s9»]
noncomputable def groups : List Group := [⟨"", ["preamble"]⟩, ⟨"1", ["1"]⟩, ⟨"10", ["10"]⟩, ⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9"]⟩]
noncomputable def part : IndexPart := ⟨false, pfx, "", "", secs, groups, by decide +kernel⟩

end IndianLaw.Central.Idx.Act2315.S0
