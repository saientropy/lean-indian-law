import IndianLaw.Kernel.Basic
import IndianLaw.Kernel.Index

/-! The Public Gambling Act, 1867 (IND_central_2269) — Verified Index Shard 0 (19 sections). -/

namespace IndianLaw.Central.Idx.Act2269.S0
open IndianLaw

noncomputable def pfx : String := "/in/central/IND_central_2269/s"

noncomputable def «spreamble» : Sec := ⟨pfx ++ "preamble", .inForce, []⟩
noncomputable def «s1» : Sec := ⟨pfx ++ "1", .inForce, []⟩
noncomputable def «s10» : Sec := ⟨pfx ++ "10", .inForce, []⟩
noncomputable def «s11» : Sec := ⟨pfx ++ "11", .inForce, []⟩
noncomputable def «s12» : Sec := ⟨pfx ++ "12", .inForce, []⟩
noncomputable def «s13» : Sec := ⟨pfx ++ "13", .inForce, []⟩
noncomputable def «s14» : Sec := ⟨pfx ++ "14", .inForce, [("i", .inForce), ("i/ii", .inForce), ("1", .inForce), ("1/a", .inForce), ("1/a/ii", .inForce), ("1/a/iii", .inForce), ("1/a/iv", .inForce), ("1/b", .inForce), ("2", .inForce)]⟩
noncomputable def «s15» : Sec := ⟨pfx ++ "15", .inForce, []⟩
noncomputable def «s16» : Sec := ⟨pfx ++ "16", .inForce, []⟩
noncomputable def «s17» : Sec := ⟨pfx ++ "17", .inForce, []⟩
noncomputable def «s18» : Sec := ⟨pfx ++ "18", .inForce, []⟩
noncomputable def «s2» : Sec := ⟨pfx ++ "2", .inForce, []⟩
noncomputable def «s3» : Sec := ⟨pfx ++ "3", .inForce, []⟩
noncomputable def «s4» : Sec := ⟨pfx ++ "4", .inForce, []⟩
noncomputable def «s5» : Sec := ⟨pfx ++ "5", .inForce, []⟩
noncomputable def «s6» : Sec := ⟨pfx ++ "6", .inForce, []⟩
noncomputable def «s7» : Sec := ⟨pfx ++ "7", .inForce, []⟩
noncomputable def «s8» : Sec := ⟨pfx ++ "8", .inForce, []⟩
noncomputable def «s9» : Sec := ⟨pfx ++ "9", .inForce, []⟩

noncomputable def secs : List Sec := [«spreamble», «s1», «s10», «s11», «s12», «s13», «s14», «s15», «s16», «s17», «s18», «s2», «s3», «s4», «s5», «s6», «s7», «s8», «s9»]
noncomputable def groups : List Group := [⟨"", ["preamble"]⟩, ⟨"1", ["1"]⟩, ⟨"10", ["10"]⟩, ⟨"11", ["11"]⟩, ⟨"12", ["12"]⟩, ⟨"13", ["13"]⟩, ⟨"14", ["14"]⟩, ⟨"15", ["15"]⟩, ⟨"16", ["16"]⟩, ⟨"17", ["17"]⟩, ⟨"18", ["18"]⟩, ⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9"]⟩]
noncomputable def part : IndexPart := ⟨false, pfx, "", "", secs, groups, by decide +kernel⟩

end IndianLaw.Central.Idx.Act2269.S0
