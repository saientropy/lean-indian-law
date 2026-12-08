import IndianLaw.Kernel.Basic
import IndianLaw.Kernel.Index

/-! The Cattle-Trespass Act, 1871 (IND_central_2294) — Verified Index Shard 0 (29 sections). -/

namespace IndianLaw.Central.Idx.Act2294.S0
open IndianLaw

noncomputable def pfx : String := "/in/central/IND_central_2294/s"

noncomputable def «spreamble» : Sec := ⟨pfx ++ "preamble", .inForce, []⟩
noncomputable def «s1» : Sec := ⟨pfx ++ "1", .inForce, [("a", .inForce), ("b", .inForce)]⟩
noncomputable def «s10» : Sec := ⟨pfx ++ "10", .inForce, []⟩
noncomputable def «s12» : Sec := ⟨pfx ++ "12", .inForce, []⟩
noncomputable def «s13» : Sec := ⟨pfx ++ "13", .inForce, []⟩
noncomputable def «s14» : Sec := ⟨pfx ++ "14", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce)]⟩
noncomputable def «s15» : Sec := ⟨pfx ++ "15", .inForce, []⟩
noncomputable def «s16» : Sec := ⟨pfx ++ "16", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("e", .inForce), ("f", .inForce)]⟩
noncomputable def «s17» : Sec := ⟨pfx ++ "17", .inForce, []⟩
noncomputable def «s19» : Sec := ⟨pfx ++ "19", .inForce, []⟩
noncomputable def «s2» : Sec := ⟨pfx ++ "2", .inForce, []⟩
noncomputable def «s20» : Sec := ⟨pfx ++ "20", .inForce, []⟩
noncomputable def «s21» : Sec := ⟨pfx ++ "21", .inForce, []⟩
noncomputable def «s22» : Sec := ⟨pfx ++ "22", .inForce, []⟩
noncomputable def «s23» : Sec := ⟨pfx ++ "23", .inForce, []⟩
noncomputable def «s24» : Sec := ⟨pfx ++ "24", .inForce, []⟩
noncomputable def «s26» : Sec := ⟨pfx ++ "26", .inForce, [("1", .inForce)]⟩
noncomputable def «s27» : Sec := ⟨pfx ++ "27", .inForce, []⟩
noncomputable def «s28» : Sec := ⟨pfx ++ "28", .inForce, []⟩
noncomputable def «s29» : Sec := ⟨pfx ++ "29", .inForce, []⟩
noncomputable def «s3» : Sec := ⟨pfx ++ "3", .inForce, []⟩
noncomputable def «s30» : Sec := ⟨pfx ++ "30", .inForce, []⟩
noncomputable def «s31» : Sec := ⟨pfx ++ "31", .inForce, [("a", .inForce)]⟩
noncomputable def «s4» : Sec := ⟨pfx ++ "4", .inForce, []⟩
noncomputable def «s5» : Sec := ⟨pfx ++ "5", .inForce, []⟩
noncomputable def «s6» : Sec := ⟨pfx ++ "6", .inForce, [("2", .inForce)]⟩
noncomputable def «s7» : Sec := ⟨pfx ++ "7", .inForce, []⟩
noncomputable def «s8» : Sec := ⟨pfx ++ "8", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce)]⟩
noncomputable def «s9» : Sec := ⟨pfx ++ "9", .inForce, []⟩

noncomputable def secs : List Sec := [«spreamble», «s1», «s10», «s12», «s13», «s14», «s15», «s16», «s17», «s19», «s2», «s20», «s21», «s22», «s23», «s24», «s26», «s27», «s28», «s29», «s3», «s30», «s31», «s4», «s5», «s6», «s7», «s8», «s9»]
noncomputable def groups : List Group := [⟨"", ["preamble"]⟩, ⟨"1", ["1"]⟩, ⟨"10", ["10"]⟩, ⟨"12", ["12"]⟩, ⟨"13", ["13"]⟩, ⟨"14", ["14"]⟩, ⟨"15", ["15"]⟩, ⟨"16", ["16"]⟩, ⟨"17", ["17"]⟩, ⟨"19", ["19"]⟩, ⟨"2", ["2"]⟩, ⟨"20", ["20"]⟩, ⟨"21", ["21"]⟩, ⟨"22", ["22"]⟩, ⟨"23", ["23"]⟩, ⟨"24", ["24"]⟩, ⟨"26", ["26"]⟩, ⟨"27", ["27"]⟩, ⟨"28", ["28"]⟩, ⟨"29", ["29"]⟩, ⟨"3", ["3"]⟩, ⟨"30", ["30"]⟩, ⟨"31", ["31"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9"]⟩]
noncomputable def part : IndexPart := ⟨false, pfx, "", "", secs, groups, by decide +kernel⟩

end IndianLaw.Central.Idx.Act2294.S0
