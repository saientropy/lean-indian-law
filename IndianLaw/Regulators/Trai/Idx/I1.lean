import IndianLaw.Kernel.Basic
import IndianLaw.Kernel.Index

/-! Telecom Regulatory Authority of India (TRAI) — Indexed Enactment Shard (28 enactment(s), 237 sections). -/

open IndianLaw

namespace IndianLaw.Regulators.Trai.Idx.REG_TRAI_direction110313
noncomputable def pfx0 : String := "/in/reg/trai/REG_TRAI_direction110313/s"
noncomputable def s_10 : Sec := ⟨pfx0 ++ "10", .inForce, []⟩
noncomputable def s_11 : Sec := ⟨pfx0 ++ "11", .inForce, [("a", .inForce), ("b", .inForce)]⟩
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, []⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, []⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, []⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, [("i", .inForce), ("i/ii", .inForce)]⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, []⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, [("v", .inForce)]⟩
noncomputable def s_8 : Sec := ⟨pfx0 ++ "8", .inForce, []⟩
noncomputable def s_9 : Sec := ⟨pfx0 ++ "9", .inForce, []⟩
noncomputable def secs0 : List Sec := [s_10, s_11, s_2, s_3, s_4, s_5, s_6, s_7, s_8, s_9]
noncomputable def groups0 : List Group := [⟨"10", ["10"]⟩, ⟨"11", ["11"]⟩, ⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Trai.Idx.REG_TRAI_direction110313

namespace IndianLaw.Regulators.Trai.Idx.REG_TRAI_direction13062023
noncomputable def pfx0 : String := "/in/reg/trai/REG_TRAI_direction13062023/s"
noncomputable def s_10 : Sec := ⟨pfx0 ++ "10", .inForce, []⟩
noncomputable def s_11 : Sec := ⟨pfx0 ++ "11", .inForce, []⟩
noncomputable def s_12 : Sec := ⟨pfx0 ++ "12", .inForce, [("a", .inForce)]⟩
noncomputable def s_13 : Sec := ⟨pfx0 ++ "13", .inForce, []⟩
noncomputable def s_14 : Sec := ⟨pfx0 ++ "14", .inForce, []⟩
noncomputable def s_15 : Sec := ⟨pfx0 ++ "15", .inForce, [("5", .inForce), ("7", .inForce)]⟩
noncomputable def s_16 : Sec := ⟨pfx0 ++ "16", .inForce, []⟩
noncomputable def s_17 : Sec := ⟨pfx0 ++ "17", .inForce, [("i", .inForce), ("i/ii", .inForce), ("i/iii", .inForce), ("i/iv", .inForce), ("i/v", .inForce), ("i/vi", .inForce)]⟩
noncomputable def s_18 : Sec := ⟨pfx0 ++ "18", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("c/i", .inForce), ("c/ii", .inForce), ("d", .inForce), ("e", .inForce)]⟩
noncomputable def s_19 : Sec := ⟨pfx0 ++ "19", .inForce, []⟩
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, []⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, []⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, []⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, [("5", .inForce), ("7", .inForce)]⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, []⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, []⟩
noncomputable def s_8 : Sec := ⟨pfx0 ++ "8", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("c/i", .inForce), ("c/ii", .inForce), ("d", .inForce), ("e", .inForce)]⟩
noncomputable def s_9 : Sec := ⟨pfx0 ++ "9", .inForce, []⟩
noncomputable def secs0 : List Sec := [s_10, s_11, s_12, s_13, s_14, s_15, s_16, s_17, s_18, s_19, s_2, s_3, s_4, s_5, s_6, s_7, s_8, s_9]
noncomputable def groups0 : List Group := [⟨"10", ["10"]⟩, ⟨"11", ["11"]⟩, ⟨"12", ["12"]⟩, ⟨"13", ["13"]⟩, ⟨"14", ["14"]⟩, ⟨"15", ["15"]⟩, ⟨"16", ["16"]⟩, ⟨"17", ["17"]⟩, ⟨"18", ["18"]⟩, ⟨"19", ["19"]⟩, ⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Trai.Idx.REG_TRAI_direction13062023

namespace IndianLaw.Regulators.Trai.Idx.REG_TRAI_direction13062025
noncomputable def pfx0 : String := "/in/reg/trai/REG_TRAI_direction13062025/s"
noncomputable def s_1 : Sec := ⟨pfx0 ++ "1", .inForce, []⟩
noncomputable def s_10 : Sec := ⟨pfx0 ++ "10", .inForce, []⟩
noncomputable def s_11 : Sec := ⟨pfx0 ++ "11", .inForce, []⟩
noncomputable def s_12 : Sec := ⟨pfx0 ++ "12", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("e", .inForce), ("f", .inForce), ("g", .inForce), ("h", .inForce), ("i", .inForce), ("k", .inForce), ("1", .inForce), ("1/m", .inForce), ("1/n", .inForce), ("1/o", .inForce)]⟩
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, []⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, []⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, []⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, []⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, []⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce)]⟩
noncomputable def s_8 : Sec := ⟨pfx0 ++ "8", .inForce, []⟩
noncomputable def s_9 : Sec := ⟨pfx0 ++ "9", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("e", .inForce), ("1", .inForce), ("1/g", .inForce), ("1/h", .inForce), ("1", .inForce), ("1/ii", .inForce), ("1/iii", .inForce), ("1/iv", .inForce), ("1/v", .inForce), ("1/vi", .inForce)]⟩
noncomputable def secs0 : List Sec := [s_1, s_10, s_11, s_12, s_2, s_3, s_4, s_5, s_6, s_7, s_8, s_9]
noncomputable def groups0 : List Group := [⟨"1", ["1"]⟩, ⟨"10", ["10"]⟩, ⟨"11", ["11"]⟩, ⟨"12", ["12"]⟩, ⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Trai.Idx.REG_TRAI_direction13062025

namespace IndianLaw.Regulators.Trai.Idx.REG_TRAI_direction13122013broad
noncomputable def pfx0 : String := "/in/reg/trai/REG_TRAI_direction13122013broad/s"
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, [("a", .inForce), ("b", .inForce)]⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, []⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce)]⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, [("1", .inForce)]⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, []⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, []⟩
noncomputable def secs0 : List Sec := [s_2, s_3, s_4, s_5, s_6, s_7]
noncomputable def groups0 : List Group := [⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Trai.Idx.REG_TRAI_direction13122013broad

namespace IndianLaw.Regulators.Trai.Idx.REG_TRAI_direction15022021
noncomputable def pfx0 : String := "/in/reg/trai/REG_TRAI_direction15022021/s"
noncomputable def s_10 : Sec := ⟨pfx0 ++ "10", .inForce, []⟩
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, []⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, []⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, []⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, []⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, []⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, [("a", .inForce), ("b", .inForce)]⟩
noncomputable def s_8 : Sec := ⟨pfx0 ++ "8", .inForce, []⟩
noncomputable def s_9 : Sec := ⟨pfx0 ++ "9", .inForce, []⟩
noncomputable def secs0 : List Sec := [s_10, s_2, s_3, s_4, s_5, s_6, s_7, s_8, s_9]
noncomputable def groups0 : List Group := [⟨"10", ["10"]⟩, ⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Trai.Idx.REG_TRAI_direction15022021

namespace IndianLaw.Regulators.Trai.Idx.REG_TRAI_direction180920200
noncomputable def pfx0 : String := "/in/reg/trai/REG_TRAI_direction180920200/s"
noncomputable def s_10 : Sec := ⟨pfx0 ++ "10", .inForce, [("A", .inForce), ("i", .inForce), ("i/ii", .inForce), ("i/iii", .inForce), ("i/iv", .inForce), ("i/v", .inForce), ("i/vi", .inForce), ("i/vii", .inForce), ("i/vii/B", .inForce), ("i/i", .inForce), ("i/ii", .inForce), ("i/iii", .inForce), ("i/iv", .inForce), ("i/v", .inForce), ("i/vi", .inForce), ("i/vii", .inForce), ("i/vii/C", .inForce), ("i/vii/D", .inForce), ("i/vii/E", .inForce)]⟩
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, []⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, []⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, []⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, []⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, []⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, []⟩
noncomputable def s_8 : Sec := ⟨pfx0 ++ "8", .inForce, []⟩
noncomputable def s_9 : Sec := ⟨pfx0 ++ "9", .inForce, []⟩
noncomputable def secs0 : List Sec := [s_10, s_2, s_3, s_4, s_5, s_6, s_7, s_8, s_9]
noncomputable def groups0 : List Group := [⟨"10", ["10"]⟩, ⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Trai.Idx.REG_TRAI_direction180920200

namespace IndianLaw.Regulators.Trai.Idx.REG_TRAI_direction18june08
noncomputable def pfx0 : String := "/in/reg/trai/REG_TRAI_direction18june08/s"
noncomputable def s_10 : Sec := ⟨pfx0 ++ "10", .inForce, [("a", .inForce), ("b", .inForce)]⟩
noncomputable def s_11 : Sec := ⟨pfx0 ++ "11", .inForce, []⟩
noncomputable def s_12 : Sec := ⟨pfx0 ++ "12", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce)]⟩
noncomputable def s_13 : Sec := ⟨pfx0 ++ "13", .inForce, [("a", .inForce), ("a/i", .inForce), ("a/ii", .inForce), ("c", .inForce)]⟩
noncomputable def s_14 : Sec := ⟨pfx0 ++ "14", .inForce, [("a", .inForce), ("a/i", .inForce), ("a/ii", .inForce), ("b", .inForce)]⟩
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce)]⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, []⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, []⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("e", .inForce), ("f", .inForce), ("g", .inForce)]⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, []⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, []⟩
noncomputable def s_8 : Sec := ⟨pfx0 ++ "8", .inForce, []⟩
noncomputable def s_9 : Sec := ⟨pfx0 ++ "9", .inForce, []⟩
noncomputable def secs0 : List Sec := [s_10, s_11, s_12, s_13, s_14, s_2, s_3, s_4, s_5, s_6, s_7, s_8, s_9]
noncomputable def groups0 : List Group := [⟨"10", ["10"]⟩, ⟨"11", ["11"]⟩, ⟨"12", ["12"]⟩, ⟨"13", ["13"]⟩, ⟨"14", ["14"]⟩, ⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Trai.Idx.REG_TRAI_direction18june08

namespace IndianLaw.Regulators.Trai.Idx.REG_TRAI_direction19092024
noncomputable def pfx0 : String := "/in/reg/trai/REG_TRAI_direction19092024/s"
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, []⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, []⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, [("i", .inForce), ("i/ii", .inForce), ("i/iii", .inForce)]⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, []⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, []⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, []⟩
noncomputable def s_8 : Sec := ⟨pfx0 ++ "8", .inForce, []⟩
noncomputable def secs0 : List Sec := [s_2, s_3, s_4, s_5, s_6, s_7, s_8]
noncomputable def groups0 : List Group := [⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Trai.Idx.REG_TRAI_direction19092024

namespace IndianLaw.Regulators.Trai.Idx.REG_TRAI_direction19092024_468
noncomputable def pfx0 : String := "/in/reg/trai/REG_TRAI_direction19092024_468/s"
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, []⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, []⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, [("i", .inForce), ("i/ii", .inForce), ("i/iii", .inForce)]⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, []⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, []⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, []⟩
noncomputable def s_8 : Sec := ⟨pfx0 ++ "8", .inForce, []⟩
noncomputable def secs0 : List Sec := [s_2, s_3, s_4, s_5, s_6, s_7, s_8]
noncomputable def groups0 : List Group := [⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Trai.Idx.REG_TRAI_direction19092024_468

namespace IndianLaw.Regulators.Trai.Idx.REG_TRAI_direction19may06
noncomputable def pfx0 : String := "/in/reg/trai/REG_TRAI_direction19may06/s"
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, []⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, []⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, []⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, []⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, []⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, []⟩
noncomputable def s_8 : Sec := ⟨pfx0 ++ "8", .inForce, []⟩
noncomputable def s_9 : Sec := ⟨pfx0 ++ "9", .inForce, []⟩
noncomputable def secs0 : List Sec := [s_2, s_3, s_4, s_5, s_6, s_7, s_8, s_9]
noncomputable def groups0 : List Group := [⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Trai.Idx.REG_TRAI_direction19may06

namespace IndianLaw.Regulators.Trai.Idx.REG_TRAI_direction22112024
noncomputable def pfx0 : String := "/in/reg/trai/REG_TRAI_direction22112024/s"
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, []⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, [("a", .inForce), ("d", .inForce), ("3", .inForce)]⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, []⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, []⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, []⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, []⟩
noncomputable def s_8 : Sec := ⟨pfx0 ++ "8", .inForce, []⟩
noncomputable def s_9 : Sec := ⟨pfx0 ++ "9", .inForce, [("i", .inForce), ("i/ii", .inForce), ("i/i", .inForce), ("i/ii", .inForce), ("i/iii", .inForce), ("i/iv", .inForce), ("i/v", .inForce), ("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("e", .inForce), ("e/vi", .inForce), ("e/i", .inForce), ("e/ii", .inForce), ("e/iii", .inForce), ("e/iv", .inForce), ("e/v", .inForce), ("e/vi", .inForce), ("e/vii", .inForce), ("e/viii", .inForce), ("e/ix", .inForce)]⟩
noncomputable def secs0 : List Sec := [s_2, s_3, s_4, s_5, s_6, s_7, s_8, s_9]
noncomputable def groups0 : List Group := [⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Trai.Idx.REG_TRAI_direction22112024

namespace IndianLaw.Regulators.Trai.Idx.REG_TRAI_direction22112024_469
noncomputable def pfx0 : String := "/in/reg/trai/REG_TRAI_direction22112024_469/s"
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, []⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, [("a", .inForce), ("d", .inForce), ("3", .inForce)]⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, []⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, []⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, []⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, []⟩
noncomputable def s_8 : Sec := ⟨pfx0 ++ "8", .inForce, []⟩
noncomputable def s_9 : Sec := ⟨pfx0 ++ "9", .inForce, [("i", .inForce), ("i/ii", .inForce), ("i/i", .inForce), ("i/ii", .inForce), ("i/iii", .inForce), ("i/iv", .inForce), ("i/v", .inForce), ("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("e", .inForce), ("e/vi", .inForce), ("e/i", .inForce), ("e/ii", .inForce), ("e/iii", .inForce), ("e/iv", .inForce), ("e/v", .inForce), ("e/vi", .inForce), ("e/vii", .inForce), ("e/viii", .inForce), ("e/ix", .inForce)]⟩
noncomputable def secs0 : List Sec := [s_2, s_3, s_4, s_5, s_6, s_7, s_8, s_9]
noncomputable def groups0 : List Group := [⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Trai.Idx.REG_TRAI_direction22112024_469

namespace IndianLaw.Regulators.Trai.Idx.REG_TRAI_direction23042019
noncomputable def pfx0 : String := "/in/reg/trai/REG_TRAI_direction23042019/s"
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, [("i", .inForce), ("i/ii", .inForce), ("i/iii", .inForce), ("i/iv", .inForce), ("i/v", .inForce)]⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, []⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, []⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, []⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, []⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, []⟩
noncomputable def s_8 : Sec := ⟨pfx0 ++ "8", .inForce, []⟩
noncomputable def secs0 : List Sec := [s_2, s_3, s_4, s_5, s_6, s_7, s_8]
noncomputable def groups0 : List Group := [⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Trai.Idx.REG_TRAI_direction23042019

namespace IndianLaw.Regulators.Trai.Idx.REG_TRAI_direction24062024
noncomputable def pfx0 : String := "/in/reg/trai/REG_TRAI_direction24062024/s"
noncomputable def s_10 : Sec := ⟨pfx0 ++ "10", .inForce, []⟩
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, []⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, []⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, []⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, []⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, []⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, []⟩
noncomputable def s_8 : Sec := ⟨pfx0 ++ "8", .inForce, []⟩
noncomputable def s_9 : Sec := ⟨pfx0 ++ "9", .inForce, [("i", .inForce), ("i/ii", .inForce), ("i/iii", .inForce), ("i/iv", .inForce)]⟩
noncomputable def secs0 : List Sec := [s_10, s_2, s_3, s_4, s_5, s_6, s_7, s_8, s_9]
noncomputable def groups0 : List Group := [⟨"10", ["10"]⟩, ⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Trai.Idx.REG_TRAI_direction24062024

namespace IndianLaw.Regulators.Trai.Idx.REG_TRAI_direction24june2016
noncomputable def pfx0 : String := "/in/reg/trai/REG_TRAI_direction24june2016/s"
noncomputable def s_10 : Sec := ⟨pfx0 ++ "10", .inForce, [("a", .inForce), ("a/i", .inForce), ("a/ii", .inForce), ("a/iii", .inForce), ("a/iv", .inForce), ("a/v", .inForce), ("a/vi", .inForce), ("a/vii", .inForce), ("a/viii", .inForce), ("a/ix", .inForce), ("a/x", .inForce), ("b", .inForce), ("b/i", .inForce), ("b/ii", .inForce), ("c", .inForce), ("c/i", .inForce), ("c/ii", .inForce)]⟩
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, []⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, []⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, []⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, []⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, []⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, []⟩
noncomputable def s_8 : Sec := ⟨pfx0 ++ "8", .inForce, []⟩
noncomputable def s_9 : Sec := ⟨pfx0 ++ "9", .inForce, []⟩
noncomputable def secs0 : List Sec := [s_10, s_2, s_3, s_4, s_5, s_6, s_7, s_8, s_9]
noncomputable def groups0 : List Group := [⟨"10", ["10"]⟩, ⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Trai.Idx.REG_TRAI_direction24june2016

namespace IndianLaw.Regulators.Trai.Idx.REG_TRAI_direction25072024
noncomputable def pfx0 : String := "/in/reg/trai/REG_TRAI_direction25072024/s"
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, []⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce), ("5", .inForce), ("6", .inForce)]⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, []⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, []⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, []⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, [("a", .inForce), ("b", .inForce)]⟩
noncomputable def secs0 : List Sec := [s_2, s_3, s_4, s_5, s_6, s_7]
noncomputable def groups0 : List Group := [⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Trai.Idx.REG_TRAI_direction25072024

namespace IndianLaw.Regulators.Trai.Idx.REG_TRAI_direction28082007
noncomputable def pfx0 : String := "/in/reg/trai/REG_TRAI_direction28082007/s"
noncomputable def s_1 : Sec := ⟨pfx0 ++ "1", .inForce, []⟩
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, []⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, []⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, []⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, []⟩
noncomputable def secs0 : List Sec := [s_1, s_2, s_3, s_4, s_5]
noncomputable def groups0 : List Group := [⟨"1", ["1"]⟩, ⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Trai.Idx.REG_TRAI_direction28082007

namespace IndianLaw.Regulators.Trai.Idx.REG_TRAI_direction2gnetwork011120170
noncomputable def pfx0 : String := "/in/reg/trai/REG_TRAI_direction2gnetwork011120170/s"
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, []⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, []⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, []⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, []⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, []⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, []⟩
noncomputable def s_8 : Sec := ⟨pfx0 ++ "8", .inForce, [("iii", .inForce), ("iv", .inForce), ("v", .inForce)]⟩
noncomputable def secs0 : List Sec := [s_2, s_3, s_4, s_5, s_6, s_7, s_8]
noncomputable def groups0 : List Group := [⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Trai.Idx.REG_TRAI_direction2gnetwork011120170

namespace IndianLaw.Regulators.Trai.Idx.REG_TRAI_direction2gnw01112017
noncomputable def pfx0 : String := "/in/reg/trai/REG_TRAI_direction2gnw01112017/s"
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, []⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, []⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, []⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, []⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, []⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, []⟩
noncomputable def s_8 : Sec := ⟨pfx0 ++ "8", .inForce, [("iii", .inForce), ("iv", .inForce), ("v", .inForce)]⟩
noncomputable def secs0 : List Sec := [s_2, s_3, s_4, s_5, s_6, s_7, s_8]
noncomputable def groups0 : List Group := [⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Trai.Idx.REG_TRAI_direction2gnw01112017

namespace IndianLaw.Regulators.Trai.Idx.REG_TRAI_directionairceldishnet27022018
noncomputable def pfx0 : String := "/in/reg/trai/REG_TRAI_directionairceldishnet27022018/s"
noncomputable def s_10 : Sec := ⟨pfx0 ++ "10", .inForce, [("a", .inForce), ("a/i", .inForce), ("a/iii", .inForce), ("a/iv", .inForce), ("a/v", .inForce), ("a/vi", .inForce), ("a/vii", .inForce), ("a/viii", .inForce), ("a/ix", .inForce), ("a/x", .inForce), ("a/xi", .inForce), ("a/xii", .inForce), ("a/xiii", .inForce), ("a/xiv", .inForce), ("a/xv", .inForce), ("a/xvi", .inForce), ("a/xvii", .inForce), ("b", .inForce), ("c", .inForce)]⟩
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, []⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, []⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, []⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, []⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, []⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, []⟩
noncomputable def s_8 : Sec := ⟨pfx0 ++ "8", .inForce, []⟩
noncomputable def s_9 : Sec := ⟨pfx0 ++ "9", .inForce, []⟩
noncomputable def secs0 : List Sec := [s_10, s_2, s_3, s_4, s_5, s_6, s_7, s_8, s_9]
noncomputable def groups0 : List Group := [⟨"10", ["10"]⟩, ⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Trai.Idx.REG_TRAI_directionairceldishnet27022018

namespace IndianLaw.Regulators.Trai.Idx.REG_TRAI_directionairtel27052025
noncomputable def pfx0 : String := "/in/reg/trai/REG_TRAI_directionairtel27052025/s"
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, []⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, []⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, []⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, []⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, []⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, []⟩
noncomputable def secs0 : List Sec := [s_2, s_3, s_4, s_5, s_6, s_7]
noncomputable def groups0 : List Group := [⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Trai.Idx.REG_TRAI_directionairtel27052025

namespace IndianLaw.Regulators.Trai.Idx.REG_TRAI_directionbhartiairtel22feb11
noncomputable def pfx0 : String := "/in/reg/trai/REG_TRAI_directionbhartiairtel22feb11/s"
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, []⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, []⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, []⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, []⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, []⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, []⟩
noncomputable def secs0 : List Sec := [s_2, s_3, s_4, s_5, s_6, s_7]
noncomputable def groups0 : List Group := [⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Trai.Idx.REG_TRAI_directionbhartiairtel22feb11

namespace IndianLaw.Regulators.Trai.Idx.REG_TRAI_directiondensatellite04122020
noncomputable def pfx0 : String := "/in/reg/trai/REG_TRAI_directiondensatellite04122020/s"
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, [("a", .inForce), ("b", .inForce)]⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, []⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, []⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, [("2", .inForce), ("4", .inForce)]⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, []⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, []⟩
noncomputable def s_8 : Sec := ⟨pfx0 ++ "8", .inForce, []⟩
noncomputable def s_9 : Sec := ⟨pfx0 ++ "9", .inForce, []⟩
noncomputable def secs0 : List Sec := [s_2, s_3, s_4, s_5, s_6, s_7, s_8, s_9]
noncomputable def groups0 : List Group := [⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Trai.Idx.REG_TRAI_directiondensatellite04122020

namespace IndianLaw.Regulators.Trai.Idx.REG_TRAI_directioner
noncomputable def pfx0 : String := "/in/reg/trai/REG_TRAI_directioner/s"
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, []⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, []⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, []⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, []⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, [("i", .inForce), ("i/ii", .inForce), ("i/iii", .inForce), ("i/iv", .inForce), ("i/v", .inForce)]⟩
noncomputable def s_8 : Sec := ⟨pfx0 ++ "8", .inForce, []⟩
noncomputable def secs0 : List Sec := [s_2, s_3, s_4, s_5, s_6, s_8]
noncomputable def groups0 : List Group := [⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"8", ["8"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Trai.Idx.REG_TRAI_directioner

namespace IndianLaw.Regulators.Trai.Idx.REG_TRAI_directionjio27052025
noncomputable def pfx0 : String := "/in/reg/trai/REG_TRAI_directionjio27052025/s"
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, []⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, []⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, []⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, []⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, []⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, []⟩
noncomputable def secs0 : List Sec := [s_2, s_3, s_4, s_5, s_6, s_7]
noncomputable def groups0 : List Group := [⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Trai.Idx.REG_TRAI_directionjio27052025

namespace IndianLaw.Regulators.Trai.Idx.REG_TRAI_directionmetrocastnetwork041220200
noncomputable def pfx0 : String := "/in/reg/trai/REG_TRAI_directionmetrocastnetwork041220200/s"
noncomputable def s_10 : Sec := ⟨pfx0 ++ "10", .inForce, []⟩
noncomputable def s_11 : Sec := ⟨pfx0 ++ "11", .inForce, []⟩
noncomputable def s_12 : Sec := ⟨pfx0 ++ "12", .inForce, []⟩
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, []⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce)]⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("e", .inForce), ("f", .inForce)]⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, []⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, []⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("e", .inForce)]⟩
noncomputable def s_8 : Sec := ⟨pfx0 ++ "8", .inForce, [("2", .inForce), ("3", .inForce), ("4", .inForce)]⟩
noncomputable def s_9 : Sec := ⟨pfx0 ++ "9", .inForce, []⟩
noncomputable def secs0 : List Sec := [s_10, s_11, s_12, s_2, s_3, s_4, s_5, s_6, s_7, s_8, s_9]
noncomputable def groups0 : List Group := [⟨"10", ["10"]⟩, ⟨"11", ["11"]⟩, ⟨"12", ["12"]⟩, ⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Trai.Idx.REG_TRAI_directionmetrocastnetwork041220200

namespace IndianLaw.Regulators.Trai.Idx.REG_TRAI_directionmnp17102019
noncomputable def pfx0 : String := "/in/reg/trai/REG_TRAI_directionmnp17102019/s"
noncomputable def s_10 : Sec := ⟨pfx0 ++ "10", .inForce, []⟩
noncomputable def s_11 : Sec := ⟨pfx0 ++ "11", .inForce, [("i", .inForce), ("i/ii", .inForce), ("i/iii", .inForce), ("i/iv", .inForce), ("i/v", .inForce)]⟩
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, []⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, []⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, []⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, []⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, []⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, []⟩
noncomputable def s_8 : Sec := ⟨pfx0 ++ "8", .inForce, []⟩
noncomputable def s_9 : Sec := ⟨pfx0 ++ "9", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("a", .inForce), ("b", .inForce)]⟩
noncomputable def secs0 : List Sec := [s_10, s_11, s_2, s_3, s_4, s_5, s_6, s_7, s_8, s_9]
noncomputable def groups0 : List Group := [⟨"10", ["10"]⟩, ⟨"11", ["11"]⟩, ⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Trai.Idx.REG_TRAI_directionmnp17102019

namespace IndianLaw.Regulators.Trai.Idx.REG_TRAI_directionmnp171020191
noncomputable def pfx0 : String := "/in/reg/trai/REG_TRAI_directionmnp171020191/s"
noncomputable def s_10 : Sec := ⟨pfx0 ++ "10", .inForce, []⟩
noncomputable def s_11 : Sec := ⟨pfx0 ++ "11", .inForce, [("i", .inForce), ("i/ii", .inForce), ("i/iii", .inForce), ("i/iv", .inForce), ("i/v", .inForce)]⟩
noncomputable def s_2 : Sec := ⟨pfx0 ++ "2", .inForce, []⟩
noncomputable def s_3 : Sec := ⟨pfx0 ++ "3", .inForce, []⟩
noncomputable def s_4 : Sec := ⟨pfx0 ++ "4", .inForce, []⟩
noncomputable def s_5 : Sec := ⟨pfx0 ++ "5", .inForce, []⟩
noncomputable def s_6 : Sec := ⟨pfx0 ++ "6", .inForce, []⟩
noncomputable def s_7 : Sec := ⟨pfx0 ++ "7", .inForce, []⟩
noncomputable def s_8 : Sec := ⟨pfx0 ++ "8", .inForce, []⟩
noncomputable def s_9 : Sec := ⟨pfx0 ++ "9", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("a", .inForce), ("b", .inForce)]⟩
noncomputable def secs0 : List Sec := [s_10, s_11, s_2, s_3, s_4, s_5, s_6, s_7, s_8, s_9]
noncomputable def groups0 : List Group := [⟨"10", ["10"]⟩, ⟨"11", ["11"]⟩, ⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9"]⟩]
noncomputable def part0 : IndexPart := ⟨false, pfx0, "", "", secs0, groups0, by decide +kernel⟩
noncomputable def index : Index := ⟨false, pfx0, [part0], by decide +kernel⟩
end IndianLaw.Regulators.Trai.Idx.REG_TRAI_directionmnp171020191
