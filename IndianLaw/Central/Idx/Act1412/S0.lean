import IndianLaw.Kernel.Basic
import IndianLaw.Kernel.Index

/-! The Drugs and Magic Remedies (Objectionable Advertisement) Act, 1954 (IND_central_1412) — Verified Index Shard 0 (19 sections). -/

namespace IndianLaw.Central.Idx.Act1412.S0
open IndianLaw

noncomputable def pfx : String := "/in/central/IND_central_1412/s"

noncomputable def «s1» : Sec := ⟨pfx ++ "1", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce)]⟩
noncomputable def «s10» : Sec := ⟨pfx ++ "10", .inForce, []⟩
noncomputable def «s10A» : Sec := ⟨pfx ++ "10A", .inForce, []⟩
noncomputable def «s11» : Sec := ⟨pfx ++ "11", .inForce, []⟩
noncomputable def «s12» : Sec := ⟨pfx ++ "12", .inForce, []⟩
noncomputable def «s13» : Sec := ⟨pfx ++ "13", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("e", .inForce)]⟩
noncomputable def «s15» : Sec := ⟨pfx ++ "15", .inForce, []⟩
noncomputable def «s16» : Sec := ⟨pfx ++ "16", .inForce, [("2", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("3", .inForce)]⟩
noncomputable def «s2» : Sec := ⟨pfx ++ "2", .inForce, [("a", .inForce), ("b", .inForce), ("b/i", .inForce), ("b/ii", .inForce), ("b/iii", .inForce), ("b/iv", .inForce), ("c", .inForce), ("cc", .inForce), ("cc/i", .inForce), ("cc/ii", .inForce), ("d", .inForce), ("d/i", .inForce)]⟩
noncomputable def «s3» : Sec := ⟨pfx ++ "3", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("d/i", .inForce), ("d/ii", .inForce)]⟩
noncomputable def «s4» : Sec := ⟨pfx ++ "4", .inForce, []⟩
noncomputable def «s42» : Sec := ⟨pfx ++ "42", .inForce, []⟩
noncomputable def «s5» : Sec := ⟨pfx ++ "5", .inForce, []⟩
noncomputable def «s54» : Sec := ⟨pfx ++ "54", .inForce, []⟩
noncomputable def «s6» : Sec := ⟨pfx ++ "6", .inForce, []⟩
noncomputable def «s7» : Sec := ⟨pfx ++ "7", .inForce, [("a", .inForce), ("b", .inForce)]⟩
noncomputable def «s8» : Sec := ⟨pfx ++ "8", .inForce, [("1", .inForce), ("1/a", .inForce), ("1/b", .inForce), ("1/c", .inForce), ("2", .inForce), ("3", .inForce)]⟩
noncomputable def «s9» : Sec := ⟨pfx ++ "9", .inForce, [("1", .inForce), ("2", .inForce), ("2/a", .inForce), ("2/b", .inForce)]⟩
noncomputable def «s9A» : Sec := ⟨pfx ++ "9A", .inForce, []⟩

noncomputable def secs : List Sec := [«s1», «s10», «s10A», «s11», «s12», «s13», «s15», «s16», «s2», «s3», «s4», «s42», «s5», «s54», «s6», «s7», «s8», «s9», «s9A»]
noncomputable def groups : List Group := [⟨"1", ["1"]⟩, ⟨"10", ["10", "10A"]⟩, ⟨"11", ["11"]⟩, ⟨"12", ["12"]⟩, ⟨"13", ["13"]⟩, ⟨"15", ["15"]⟩, ⟨"16", ["16"]⟩, ⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"42", ["42"]⟩, ⟨"5", ["5"]⟩, ⟨"54", ["54"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9", "9A"]⟩]
noncomputable def part : IndexPart := ⟨false, pfx, "", "", secs, groups, by decide +kernel⟩

end IndianLaw.Central.Idx.Act1412.S0
