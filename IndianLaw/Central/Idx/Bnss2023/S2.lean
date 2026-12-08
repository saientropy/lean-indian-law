import IndianLaw.Kernel.Basic
import IndianLaw.Kernel.Index

/-! The Bharatiya Nagarik Suraksha Sanhita, 2023 (IND_central_20099) — Verified Index Shard 2 (26 sections). -/

namespace IndianLaw.Central.Idx.Bnss2023.S2
open IndianLaw

noncomputable def pfx : String := "/in/central/IND_central_20099/s"

noncomputable def «s76» : Sec := ⟨pfx ++ "76", .inForce, []⟩
noncomputable def «s77» : Sec := ⟨pfx ++ "77", .inForce, []⟩
noncomputable def «s78» : Sec := ⟨pfx ++ "78", .inForce, []⟩
noncomputable def «s79» : Sec := ⟨pfx ++ "79", .inForce, []⟩
noncomputable def «s8» : Sec := ⟨pfx ++ "8", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce), ("5", .inForce), ("6", .inForce), ("7", .inForce), ("8", .inForce)]⟩
noncomputable def «s80» : Sec := ⟨pfx ++ "80", .inForce, [("1", .inForce), ("2", .inForce)]⟩
noncomputable def «s81» : Sec := ⟨pfx ++ "81", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce)]⟩
noncomputable def «s82» : Sec := ⟨pfx ++ "82", .inForce, [("1", .inForce), ("2", .inForce)]⟩
noncomputable def «s83» : Sec := ⟨pfx ++ "83", .inForce, [("1", .inForce), ("2", .inForce)]⟩
noncomputable def «s84» : Sec := ⟨pfx ++ "84", .inForce, [("1", .inForce), ("2", .inForce), ("2/i", .inForce), ("2/b", .inForce), ("2/c", .inForce), ("2/c/ii", .inForce), ("3", .inForce), ("4", .inForce), ("5", .inForce)]⟩
noncomputable def «s85» : Sec := ⟨pfx ++ "85", .inForce, [("1", .inForce), ("1/a", .inForce), ("1/b", .inForce), ("2", .inForce), ("3", .inForce), ("3/a", .inForce), ("3/b", .inForce), ("3/c", .inForce), ("3/d", .inForce), ("4", .inForce), ("4/a", .inForce), ("4/b", .inForce), ("4/c", .inForce), ("4/d", .inForce), ("5", .inForce), ("6", .inForce)]⟩
noncomputable def «s86» : Sec := ⟨pfx ++ "86", .inForce, []⟩
noncomputable def «s87» : Sec := ⟨pfx ++ "87", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce)]⟩
noncomputable def «s88» : Sec := ⟨pfx ++ "88", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce)]⟩
noncomputable def «s89» : Sec := ⟨pfx ++ "89", .inForce, []⟩
noncomputable def «s9» : Sec := ⟨pfx ++ "9", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce)]⟩
noncomputable def «s90» : Sec := ⟨pfx ++ "90", .inForce, [("a", .inForce), ("b", .inForce)]⟩
noncomputable def «s91» : Sec := ⟨pfx ++ "91", .inForce, []⟩
noncomputable def «s92» : Sec := ⟨pfx ++ "92", .inForce, []⟩
noncomputable def «s93» : Sec := ⟨pfx ++ "93", .inForce, []⟩
noncomputable def «s94» : Sec := ⟨pfx ++ "94", .inForce, [("2", .inForce), ("3", .inForce), ("3/a", .inForce), ("3/b", .inForce)]⟩
noncomputable def «s95» : Sec := ⟨pfx ++ "95", .inForce, [("1", .inForce), ("2", .inForce)]⟩
noncomputable def «s96» : Sec := ⟨pfx ++ "96", .inForce, [("1", .inForce), ("1/a", .inForce), ("1/b", .inForce), ("1/c", .inForce), ("2", .inForce), ("3", .inForce)]⟩
noncomputable def «s97» : Sec := ⟨pfx ++ "97", .inForce, [("1", .inForce), ("1/a", .inForce), ("1/b", .inForce), ("1/c", .inForce), ("1/d", .inForce), ("1/e", .inForce), ("2", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("2/c", .inForce), ("2/d", .inForce), ("2/e", .inForce), ("2/f", .inForce), ("2/g", .inForce)]⟩
noncomputable def «s98» : Sec := ⟨pfx ++ "98", .inForce, [("1", .inForce), ("1/a", .inForce), ("1/b", .inForce), ("2", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("3", .inForce)]⟩
noncomputable def «s99» : Sec := ⟨pfx ++ "99", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce), ("5", .inForce)]⟩

noncomputable def secs : List Sec := [«s76», «s77», «s78», «s79», «s8», «s80», «s81», «s82», «s83», «s84», «s85», «s86», «s87», «s88», «s89», «s9», «s90», «s91», «s92», «s93», «s94», «s95», «s96», «s97», «s98», «s99»]
noncomputable def groups : List Group := [⟨"76", ["76"]⟩, ⟨"77", ["77"]⟩, ⟨"78", ["78"]⟩, ⟨"79", ["79"]⟩, ⟨"8", ["8"]⟩, ⟨"80", ["80"]⟩, ⟨"81", ["81"]⟩, ⟨"82", ["82"]⟩, ⟨"83", ["83"]⟩, ⟨"84", ["84"]⟩, ⟨"85", ["85"]⟩, ⟨"86", ["86"]⟩, ⟨"87", ["87"]⟩, ⟨"88", ["88"]⟩, ⟨"89", ["89"]⟩, ⟨"9", ["9"]⟩, ⟨"90", ["90"]⟩, ⟨"91", ["91"]⟩, ⟨"92", ["92"]⟩, ⟨"93", ["93"]⟩, ⟨"94", ["94"]⟩, ⟨"95", ["95"]⟩, ⟨"96", ["96"]⟩, ⟨"97", ["97"]⟩, ⟨"98", ["98"]⟩, ⟨"99", ["99"]⟩]
noncomputable def part : IndexPart := ⟨false, pfx, pfx ++ "75", "", secs, groups, by decide +kernel⟩

end IndianLaw.Central.Idx.Bnss2023.S2
