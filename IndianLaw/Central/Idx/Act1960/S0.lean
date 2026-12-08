import IndianLaw.Kernel.Basic
import IndianLaw.Kernel.Index

/-! The Public Liability Insurance Act, 1991 (IND_central_1960) — Verified Index Shard 0 (27 sections). -/

namespace IndianLaw.Central.Idx.Act1960.S0
open IndianLaw

noncomputable def pfx : String := "/in/central/IND_central_1960/s"

noncomputable def «spreamble» : Sec := ⟨pfx ++ "preamble", .inForce, []⟩
noncomputable def «s1» : Sec := ⟨pfx ++ "1", .inForce, [("a", .inForce), ("b", .inForce)]⟩
noncomputable def «s10» : Sec := ⟨pfx ++ "10", .inForce, []⟩
noncomputable def «s11» : Sec := ⟨pfx ++ "11", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce)]⟩
noncomputable def «s12» : Sec := ⟨pfx ++ "12", .inForce, []⟩
noncomputable def «s13» : Sec := ⟨pfx ++ "13", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce), ("3/a", .inForce), ("3/b", .inForce), ("4", .inForce), ("2", .inForce)]⟩
noncomputable def «s15» : Sec := ⟨pfx ++ "15", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce)]⟩
noncomputable def «s15A» : Sec := ⟨pfx ++ "15A", .inForce, [("1", .inForce), ("2", .inForce)]⟩
noncomputable def «s15B» : Sec := ⟨pfx ++ "15B", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce)]⟩
noncomputable def «s16» : Sec := ⟨pfx ++ "16", .inForce, [("2", .inForce)]⟩
noncomputable def «s17A» : Sec := ⟨pfx ++ "17A", .inForce, []⟩
noncomputable def «s17B» : Sec := ⟨pfx ++ "17B", .inForce, [("1", .inForce), ("1/a", .inForce), ("1/b", .inForce), ("2", .inForce), ("3", .inForce), ("3/a", .inForce), ("3/b", .inForce)]⟩
noncomputable def «s18» : Sec := ⟨pfx ++ "18", .inForce, [("a", .inForce), ("b", .inForce)]⟩
noncomputable def «s19» : Sec := ⟨pfx ++ "19", .inForce, []⟩
noncomputable def «s2» : Sec := ⟨pfx ++ "2", .inForce, [("b", .inForce), ("c", .inForce), ("d", .inForce), ("e", .inForce), ("f", .inForce), ("g", .inForce), ("g/i", .inForce), ("g/ii", .inForce), ("g/iii", .inForce), ("h", .inForce), ("ha", .inForce), ("ha/i", .inForce)]⟩
noncomputable def «s20» : Sec := ⟨pfx ++ "20", .inForce, []⟩
noncomputable def «s21» : Sec := ⟨pfx ++ "21", .inForce, [("1", .inForce), ("2", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("2/c", .inForce), ("2/d", .inForce), ("3", .inForce)]⟩
noncomputable def «s22» : Sec := ⟨pfx ++ "22", .inForce, []⟩
noncomputable def «s23» : Sec := ⟨pfx ++ "23", .inForce, [("1", .inForce), ("2", .inForce), ("2/aa", .inForce), ("2/ab", .inForce), ("2/b", .inForce), ("2/c", .inForce), ("2/d", .inForce), ("2/e", .inForce), ("2/ea", .inForce), ("2/eb", .inForce), ("2/ec", .inForce), ("2/ed", .inForce), ("2/ee", .inForce), ("2/f", .inForce), ("3", .inForce)]⟩
noncomputable def «s3» : Sec := ⟨pfx ++ "3", .inForce, []⟩
noncomputable def «s4» : Sec := ⟨pfx ++ "4", .inForce, [("i", .inForce), ("i/ii", .inForce), ("2", .inForce), ("2B", .inForce), ("2C", .inForce), ("2D", .inForce), ("3", .inForce), ("3/a", .inForce), ("3/b", .inForce), ("3/c", .inForce), ("3/d", .inForce)]⟩
noncomputable def «s5» : Sec := ⟨pfx ++ "5", .inForce, []⟩
noncomputable def «s6» : Sec := ⟨pfx ++ "6", .inForce, [("1", .inForce), ("1/a", .inForce), ("1/b", .inForce), ("1/c", .inForce), ("1/d", .inForce), ("1A", .inForce), ("2", .inForce), ("3", .inForce)]⟩
noncomputable def «s7» : Sec := ⟨pfx ++ "7", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce), ("3/a", .inForce), ("3/b", .inForce), ("3/c", .inForce), ("4", .inForce), ("5", .inForce), ("6", .inForce), ("7", .inForce), ("8", .inForce), ("9", .inForce)]⟩
noncomputable def «s7A» : Sec := ⟨pfx ++ "7A", .inForce, [("1", .inForce), ("1A", .inForce), ("1A/a", .inForce), ("1A/b", .inForce), ("1A/c", .inForce), ("1A/d", .inForce), ("2", .inForce), ("3", .inForce)]⟩
noncomputable def «s8» : Sec := ⟨pfx ++ "8", .inForce, [("1", .inForce), ("2", .inForce)]⟩
noncomputable def «s9» : Sec := ⟨pfx ++ "9", .inForce, []⟩

noncomputable def secs : List Sec := [«spreamble», «s1», «s10», «s11», «s12», «s13», «s15», «s15A», «s15B», «s16», «s17A», «s17B», «s18», «s19», «s2», «s20», «s21», «s22», «s23», «s3», «s4», «s5», «s6», «s7», «s7A», «s8», «s9»]
noncomputable def groups : List Group := [⟨"", ["preamble"]⟩, ⟨"1", ["1"]⟩, ⟨"10", ["10"]⟩, ⟨"11", ["11"]⟩, ⟨"12", ["12"]⟩, ⟨"13", ["13"]⟩, ⟨"15", ["15", "15A", "15B"]⟩, ⟨"16", ["16"]⟩, ⟨"17", ["17A", "17B"]⟩, ⟨"18", ["18"]⟩, ⟨"19", ["19"]⟩, ⟨"2", ["2"]⟩, ⟨"20", ["20"]⟩, ⟨"21", ["21"]⟩, ⟨"22", ["22"]⟩, ⟨"23", ["23"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7", "7A"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9"]⟩]
noncomputable def part : IndexPart := ⟨false, pfx, "", "", secs, groups, by decide +kernel⟩

end IndianLaw.Central.Idx.Act1960.S0
