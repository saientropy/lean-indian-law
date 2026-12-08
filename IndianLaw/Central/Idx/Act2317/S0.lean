import IndianLaw.Kernel.Basic
import IndianLaw.Kernel.Index

/-! The Charitable Endowments Act, 1890 (IND_central_2317) — Verified Index Shard 0 (14 sections). -/

namespace IndianLaw.Central.Idx.Act2317.S0
open IndianLaw

noncomputable def pfx : String := "/in/central/IND_central_2317/s"

noncomputable def «spreamble» : Sec := ⟨pfx ++ "preamble", .inForce, []⟩
noncomputable def «s1» : Sec := ⟨pfx ++ "1", .inForce, []⟩
noncomputable def «s10» : Sec := ⟨pfx ++ "10", .inForce, [("2", .inForce), ("3", .inForce)]⟩
noncomputable def «s11» : Sec := ⟨pfx ++ "11", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("2", .inForce), ("3", .inForce)]⟩
noncomputable def «s14» : Sec := ⟨pfx ++ "14", .inForce, []⟩
noncomputable def «s15» : Sec := ⟨pfx ++ "15", .inForce, []⟩
noncomputable def «s2» : Sec := ⟨pfx ++ "2", .inForce, []⟩
noncomputable def «s3» : Sec := ⟨pfx ++ "3", .inForce, [("2", .inForce)]⟩
noncomputable def «s3A» : Sec := ⟨pfx ++ "3A", .inForce, []⟩
noncomputable def «s4» : Sec := ⟨pfx ++ "4", .inForce, [("2", .inForce), ("4", .inForce)]⟩
noncomputable def «s5» : Sec := ⟨pfx ++ "5", .inForce, [("2", .inForce), ("3", .inForce), ("4", .inForce), ("5", .inForce), ("6", .inForce)]⟩
noncomputable def «s6» : Sec := ⟨pfx ++ "6", .inForce, [("a", .inForce), ("b", .inForce), ("2", .inForce), ("2", .inForce), ("3", .inForce)]⟩
noncomputable def «s8» : Sec := ⟨pfx ++ "8", .inForce, [("2", .inForce), ("3", .inForce)]⟩
noncomputable def «s9» : Sec := ⟨pfx ++ "9", .inForce, []⟩

noncomputable def secs : List Sec := [«spreamble», «s1», «s10», «s11», «s14», «s15», «s2», «s3», «s3A», «s4», «s5», «s6», «s8», «s9»]
noncomputable def groups : List Group := [⟨"", ["preamble"]⟩, ⟨"1", ["1"]⟩, ⟨"10", ["10"]⟩, ⟨"11", ["11"]⟩, ⟨"14", ["14"]⟩, ⟨"15", ["15"]⟩, ⟨"2", ["2"]⟩, ⟨"3", ["3", "3A"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9"]⟩]
noncomputable def part : IndexPart := ⟨false, pfx, "", "", secs, groups, by decide +kernel⟩

end IndianLaw.Central.Idx.Act2317.S0
