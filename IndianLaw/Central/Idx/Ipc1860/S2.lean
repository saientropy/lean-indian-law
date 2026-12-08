import IndianLaw.Kernel.Basic
import IndianLaw.Kernel.Index

/-! The Indian Penal Code, 45 of 1860 (Rep., Act 45 of 2023) (IND_REP_659_1860) — Verified Index Shard 2 (33 sections). -/

namespace IndianLaw.Central.Idx.Ipc1860.S2
open IndianLaw

noncomputable def pfx : String := "/in/central/IND_REP_659_1860/s"

noncomputable def «s7» : Sec := ⟨pfx ++ "7", .repealed, [("a", .repealed), ("b", .repealed)]⟩
noncomputable def «s70» : Sec := ⟨pfx ++ "70", .repealed, []⟩
noncomputable def «s71» : Sec := ⟨pfx ++ "71", .repealed, [("a", .repealed), ("b", .repealed)]⟩
noncomputable def «s72» : Sec := ⟨pfx ++ "72", .repealed, []⟩
noncomputable def «s73» : Sec := ⟨pfx ++ "73", .repealed, []⟩
noncomputable def «s74» : Sec := ⟨pfx ++ "74", .repealed, []⟩
noncomputable def «s75» : Sec := ⟨pfx ++ "75", .repealed, [("a", .repealed)]⟩
noncomputable def «s76» : Sec := ⟨pfx ++ "76", .repealed, [("a", .repealed), ("b", .repealed)]⟩
noncomputable def «s77» : Sec := ⟨pfx ++ "77", .repealed, []⟩
noncomputable def «s78» : Sec := ⟨pfx ++ "78", .repealed, []⟩
noncomputable def «s79» : Sec := ⟨pfx ++ "79", .repealed, []⟩
noncomputable def «s8» : Sec := ⟨pfx ++ "8", .repealed, []⟩
noncomputable def «s80» : Sec := ⟨pfx ++ "80", .repealed, []⟩
noncomputable def «s81» : Sec := ⟨pfx ++ "81", .repealed, [("a", .repealed), ("b", .repealed)]⟩
noncomputable def «s82» : Sec := ⟨pfx ++ "82", .repealed, []⟩
noncomputable def «s83» : Sec := ⟨pfx ++ "83", .repealed, []⟩
noncomputable def «s84» : Sec := ⟨pfx ++ "84", .repealed, []⟩
noncomputable def «s85» : Sec := ⟨pfx ++ "85", .repealed, []⟩
noncomputable def «s86» : Sec := ⟨pfx ++ "86", .repealed, []⟩
noncomputable def «s87» : Sec := ⟨pfx ++ "87", .repealed, []⟩
noncomputable def «s88» : Sec := ⟨pfx ++ "88", .repealed, []⟩
noncomputable def «s89» : Sec := ⟨pfx ++ "89", .repealed, []⟩
noncomputable def «s9» : Sec := ⟨pfx ++ "9", .repealed, []⟩
noncomputable def «s90» : Sec := ⟨pfx ++ "90", .repealed, []⟩
noncomputable def «s91» : Sec := ⟨pfx ++ "91", .repealed, []⟩
noncomputable def «s92» : Sec := ⟨pfx ++ "92", .repealed, [("a", .repealed), ("b", .repealed), ("c", .repealed), ("d", .repealed)]⟩
noncomputable def «s93» : Sec := ⟨pfx ++ "93", .repealed, []⟩
noncomputable def «s94» : Sec := ⟨pfx ++ "94", .repealed, []⟩
noncomputable def «s95» : Sec := ⟨pfx ++ "95", .repealed, []⟩
noncomputable def «s96» : Sec := ⟨pfx ++ "96", .repealed, []⟩
noncomputable def «s97» : Sec := ⟨pfx ++ "97", .repealed, []⟩
noncomputable def «s98» : Sec := ⟨pfx ++ "98", .repealed, [("a", .repealed), ("b", .repealed)]⟩
noncomputable def «s99» : Sec := ⟨pfx ++ "99", .repealed, []⟩

noncomputable def secs : List Sec := [«s7», «s70», «s71», «s72», «s73», «s74», «s75», «s76», «s77», «s78», «s79», «s8», «s80», «s81», «s82», «s83», «s84», «s85», «s86», «s87», «s88», «s89», «s9», «s90», «s91», «s92», «s93», «s94», «s95», «s96», «s97», «s98», «s99»]
noncomputable def groups : List Group := [⟨"7", ["7"]⟩, ⟨"70", ["70"]⟩, ⟨"71", ["71"]⟩, ⟨"72", ["72"]⟩, ⟨"73", ["73"]⟩, ⟨"74", ["74"]⟩, ⟨"75", ["75"]⟩, ⟨"76", ["76"]⟩, ⟨"77", ["77"]⟩, ⟨"78", ["78"]⟩, ⟨"79", ["79"]⟩, ⟨"8", ["8"]⟩, ⟨"80", ["80"]⟩, ⟨"81", ["81"]⟩, ⟨"82", ["82"]⟩, ⟨"83", ["83"]⟩, ⟨"84", ["84"]⟩, ⟨"85", ["85"]⟩, ⟨"86", ["86"]⟩, ⟨"87", ["87"]⟩, ⟨"88", ["88"]⟩, ⟨"89", ["89"]⟩, ⟨"9", ["9"]⟩, ⟨"90", ["90"]⟩, ⟨"91", ["91"]⟩, ⟨"92", ["92"]⟩, ⟨"93", ["93"]⟩, ⟨"94", ["94"]⟩, ⟨"95", ["95"]⟩, ⟨"96", ["96"]⟩, ⟨"97", ["97"]⟩, ⟨"98", ["98"]⟩, ⟨"99", ["99"]⟩]
noncomputable def part : IndexPart := ⟨false, pfx, pfx ++ "69", "", secs, groups, by decide +kernel⟩

end IndianLaw.Central.Idx.Ipc1860.S2
