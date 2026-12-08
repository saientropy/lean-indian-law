import IndianLaw.Kernel.Basic
import IndianLaw.Kernel.Index
import IndianLaw.Kernel.Words
import IndianLaw.Kernel.Fault

/-!
# Lean 4 Formal Bill Lint Certificate: The Digital Personal Data Protection Act, 2023

* Bill ID: `ind_central_22037` (Act (2023))
* Stage: Enacted Central Act
* Clauses verified: 44
* Verified live cross-references: 80
* Detected faults: 1

Generated automatically by `tools/lint_bill.py`. Every theorem in this module is checked
directly by Lean 4's kernel (`decide +kernel` / `rfl`) with zero unproven placeholders.
-/

namespace BillLint.DpdpAct2023
open IndianLaw

-- External Indian Law provisions (Central Acts & Constitution of India) cited by the Bill.
noncomputable def ext_IND_central_1929_s14 : Sec := ⟨"/in/central/IND_central_1929/s14", .inForce, []⟩
noncomputable def ext_IND_central_1929_s16 : Sec := ⟨"/in/central/IND_central_1929/s16", .inForce, []⟩
noncomputable def ext_IND_central_1929_s18 : Sec := ⟨"/in/central/IND_central_1929/s18", .inForce, []⟩
noncomputable def ext_IND_central_2045_s2 : Sec := ⟨"/in/central/IND_central_2045/s2", .inForce, []⟩
noncomputable def ext_IND_central_2065_s8 : Sec := ⟨"/in/central/IND_central_2065/s8", .inForce, []⟩
noncomputable def ext_IND_central_2154_s3 : Sec := ⟨"/in/central/IND_central_2154/s3", .inForce, []⟩
noncomputable def ext_const_art12 : Sec := ⟨"/in/const/art12", .inForce, []⟩
noncomputable def ext_rep_IND_REP_659_1860_s21 : Sec := ⟨"/in/central/IND_REP_659_1860/s21", .repealed, []⟩

-- Formal structure of every clause and subdivision in the Bill.
noncomputable def c1 : Sec := ⟨"/in/bill/ind_central_22037/c1", .inForce, [("1", .inForce), ("2", .inForce)]⟩
noncomputable def c2 : Sec := ⟨"/in/bill/ind_central_22037/c2", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("e", .inForce), ("f", .inForce), ("g", .inForce), ("h", .inForce), ("i", .inForce), ("j", .inForce), ("j/i", .inForce), ("j/ii", .inForce), ("k", .inForce), ("l", .inForce), ("m", .inForce), ("n", .inForce), ("o", .inForce), ("o/i", .inForce), ("o/ii", .inForce), ("p", .inForce), ("p/i", .inForce), ("p/ii", .inForce), ("q", .inForce), ("r", .inForce), ("s", .inForce), ("s/i", .inForce), ("s/ii", .inForce), ("s/iii", .inForce), ("s/iv", .inForce), ("s/v", .inForce), ("s/vi", .inForce), ("s/vii", .inForce), ("t", .inForce), ("u", .inForce), ("v", .inForce), ("w", .inForce), ("x", .inForce), ("y", .inForce), ("z", .inForce), ("za", .inForce), ("zb", .inForce)]⟩
noncomputable def c3 : Sec := ⟨"/in/bill/ind_central_22037/c3", .inForce, [("a", .inForce), ("a/i", .inForce), ("a/ii", .inForce), ("b", .inForce), ("c", .inForce), ("c/i", .inForce), ("c/ii", .inForce), ("A", .inForce), ("B", .inForce)]⟩
noncomputable def c4 : Sec := ⟨"/in/bill/ind_central_22037/c4", .inForce, [("1", .inForce), ("1/a", .inForce), ("1/b", .inForce), ("2", .inForce)]⟩
noncomputable def c5 : Sec := ⟨"/in/bill/ind_central_22037/c5", .inForce, [("1", .inForce), ("1/i", .inForce), ("1/ii", .inForce), ("1/iii", .inForce), ("2", .inForce), ("2/a", .inForce), ("2/a/i", .inForce), ("2/a/ii", .inForce), ("2/a/iii", .inForce), ("2/b", .inForce), ("3", .inForce)]⟩
noncomputable def c6 : Sec := ⟨"/in/bill/ind_central_22037/c6", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce), ("5", .inForce), ("6", .inForce), ("7", .inForce), ("8", .inForce), ("9", .inForce), ("10", .inForce)]⟩
noncomputable def c7 : Sec := ⟨"/in/bill/ind_central_22037/c7", .inForce, [("a", .inForce), ("I", .inForce), ("II", .inForce), ("b", .inForce), ("b/i", .inForce), ("b/ii", .inForce), ("c", .inForce), ("d", .inForce), ("e", .inForce), ("f", .inForce), ("g", .inForce), ("h", .inForce), ("i", .inForce)]⟩
noncomputable def c8 : Sec := ⟨"/in/bill/ind_central_22037/c8", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce), ("3/a", .inForce), ("3/b", .inForce), ("4", .inForce), ("5", .inForce), ("6", .inForce), ("7", .inForce), ("7/a", .inForce), ("7/b", .inForce), ("7/b/I", .inForce), ("7/b/II", .inForce), ("8", .inForce), ("8/b", .inForce), ("9", .inForce), ("10", .inForce), ("11", .inForce)]⟩
noncomputable def c9 : Sec := ⟨"/in/bill/ind_central_22037/c9", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce), ("5", .inForce)]⟩
noncomputable def c10 : Sec := ⟨"/in/bill/ind_central_22037/c10", .inForce, [("1", .inForce), ("1/a", .inForce), ("1/b", .inForce), ("1/c", .inForce), ("1/d", .inForce), ("1/e", .inForce), ("1/f", .inForce), ("2", .inForce), ("2/a", .inForce), ("2/a/i", .inForce), ("2/a/ii", .inForce), ("2/a/iii", .inForce), ("2/a/iv", .inForce), ("2/b", .inForce), ("2/c", .inForce), ("2/c/i", .inForce), ("2/c/ii", .inForce), ("2/c/iii", .inForce)]⟩
noncomputable def c11 : Sec := ⟨"/in/bill/ind_central_22037/c11", .inForce, [("1", .inForce), ("1/a", .inForce), ("1/b", .inForce), ("1/c", .inForce), ("2", .inForce)]⟩
noncomputable def c12 : Sec := ⟨"/in/bill/ind_central_22037/c12", .inForce, [("1", .inForce), ("2", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("2/c", .inForce), ("3", .inForce)]⟩
noncomputable def c13 : Sec := ⟨"/in/bill/ind_central_22037/c13", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce)]⟩
noncomputable def c14 : Sec := ⟨"/in/bill/ind_central_22037/c14", .inForce, [("1", .inForce), ("2", .inForce)]⟩
noncomputable def c15 : Sec := ⟨"/in/bill/ind_central_22037/c15", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce), ("e", .inForce)]⟩
noncomputable def c16 : Sec := ⟨"/in/bill/ind_central_22037/c16", .inForce, [("1", .inForce), ("2", .inForce)]⟩
noncomputable def c17 : Sec := ⟨"/in/bill/ind_central_22037/c17", .inForce, [("1", .inForce), ("1/a", .inForce), ("1/b", .inForce), ("1/c", .inForce), ("1/d", .inForce), ("1/e", .inForce), ("1/f", .inForce), ("2", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("3", .inForce), ("4", .inForce), ("5", .inForce)]⟩
noncomputable def c18 : Sec := ⟨"/in/bill/ind_central_22037/c18", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce)]⟩
noncomputable def c19 : Sec := ⟨"/in/bill/ind_central_22037/c19", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce)]⟩
noncomputable def c20 : Sec := ⟨"/in/bill/ind_central_22037/c20", .inForce, [("1", .inForce), ("2", .inForce)]⟩
noncomputable def c21 : Sec := ⟨"/in/bill/ind_central_22037/c21", .inForce, [("1", .inForce), ("1/a", .inForce), ("1/b", .inForce), ("1/c", .inForce), ("1/d", .inForce), ("1/e", .inForce), ("2", .inForce)]⟩
noncomputable def c22 : Sec := ⟨"/in/bill/ind_central_22037/c22", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce)]⟩
noncomputable def c23 : Sec := ⟨"/in/bill/ind_central_22037/c23", .inForce, [("1", .inForce), ("2", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("2/c", .inForce), ("3", .inForce)]⟩
noncomputable def c24 : Sec := ⟨"/in/bill/ind_central_22037/c24", .inForce, []⟩
noncomputable def c25 : Sec := ⟨"/in/bill/ind_central_22037/c25", .inForce, []⟩
noncomputable def c26 : Sec := ⟨"/in/bill/ind_central_22037/c26", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce)]⟩
noncomputable def c27 : Sec := ⟨"/in/bill/ind_central_22037/c27", .inForce, [("1", .inForce), ("1/a", .inForce), ("1/b", .inForce), ("1/c", .inForce), ("1/d", .inForce), ("1/e", .inForce), ("2", .inForce), ("3", .inForce)]⟩
noncomputable def c28 : Sec := ⟨"/in/bill/ind_central_22037/c28", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce), ("5", .inForce), ("6", .inForce), ("7", .inForce), ("7/a", .inForce), ("7/b", .inForce), ("7/c", .inForce), ("7/d", .inForce), ("8", .inForce), ("9", .inForce), ("10", .inForce), ("11", .inForce), ("12", .inForce)]⟩
noncomputable def c29 : Sec := ⟨"/in/bill/ind_central_22037/c29", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce), ("5", .inForce), ("6", .inForce), ("7", .inForce), ("8", .inForce), ("9", .inForce), ("10", .inForce)]⟩
noncomputable def c30 : Sec := ⟨"/in/bill/ind_central_22037/c30", .inForce, [("1", .inForce), ("2", .inForce)]⟩
noncomputable def c31 : Sec := ⟨"/in/bill/ind_central_22037/c31", .inForce, []⟩
noncomputable def c32 : Sec := ⟨"/in/bill/ind_central_22037/c32", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce), ("4", .inForce), ("5", .inForce)]⟩
noncomputable def c33 : Sec := ⟨"/in/bill/ind_central_22037/c33", .inForce, [("1", .inForce), ("2", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("2/c", .inForce), ("2/d", .inForce), ("2/e", .inForce), ("2/f", .inForce), ("2/g", .inForce)]⟩
noncomputable def c34 : Sec := ⟨"/in/bill/ind_central_22037/c34", .inForce, []⟩
noncomputable def c35 : Sec := ⟨"/in/bill/ind_central_22037/c35", .inForce, []⟩
noncomputable def c36 : Sec := ⟨"/in/bill/ind_central_22037/c36", .inForce, []⟩
noncomputable def c37 : Sec := ⟨"/in/bill/ind_central_22037/c37", .inForce, [("1", .inForce), ("1/a", .inForce), ("1/b", .inForce), ("2", .inForce), ("3", .inForce)]⟩
noncomputable def c38 : Sec := ⟨"/in/bill/ind_central_22037/c38", .inForce, [("1", .inForce), ("2", .inForce)]⟩
noncomputable def c39 : Sec := ⟨"/in/bill/ind_central_22037/c39", .inForce, []⟩
noncomputable def c40 : Sec := ⟨"/in/bill/ind_central_22037/c40", .inForce, [("1", .inForce), ("2", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("2/c", .inForce), ("2/d", .inForce), ("2/e", .inForce), ("2/f", .inForce), ("2/g", .inForce), ("2/h", .inForce), ("2/i", .inForce), ("2/j", .inForce), ("2/k", .inForce), ("2/l", .inForce), ("2/m", .inForce), ("2/n", .inForce), ("2/o", .inForce), ("2/p", .inForce), ("2/q", .inForce), ("2/r", .inForce), ("2/s", .inForce), ("2/t", .inForce), ("2/u", .inForce), ("2/v", .inForce), ("2/w", .inForce), ("2/x", .inForce), ("2/y", .inForce), ("2/z", .inForce)]⟩
noncomputable def c41 : Sec := ⟨"/in/bill/ind_central_22037/c41", .inForce, []⟩
noncomputable def c42 : Sec := ⟨"/in/bill/ind_central_22037/c42", .inForce, [("1", .inForce), ("2", .inForce)]⟩
noncomputable def c43 : Sec := ⟨"/in/bill/ind_central_22037/c43", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce)]⟩
noncomputable def c44 : Sec := ⟨"/in/bill/ind_central_22037/c44", .inForce, [("1", .inForce), ("1/ii", .inForce), ("1/iii", .inForce), ("2", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("2/c", .inForce), ("3", .inForce)]⟩

/-- All clauses of the Bill in verified index-key order. -/
noncomputable def clauses : List Sec := [c1, c10, c11, c12, c13, c14, c15, c16, c17, c18, c19, c2, c20, c21, c22, c23, c24, c25, c26, c27, c28, c29, c3, c30, c31, c32, c33, c34, c35, c36, c37, c38, c39, c4, c40, c41, c42, c43, c44, c5, c6, c7, c8, c9]

/-- Kernel-checked `IndexPart` proving every clause is indexed in ascending key order. -/
noncomputable def billIndexPart : IndexPart := ⟨false, "/in/bill/ind_central_22037/c", "", "", clauses, [⟨"1", ["1"]⟩, ⟨"10", ["10"]⟩, ⟨"11", ["11"]⟩, ⟨"12", ["12"]⟩, ⟨"13", ["13"]⟩, ⟨"14", ["14"]⟩, ⟨"15", ["15"]⟩, ⟨"16", ["16"]⟩, ⟨"17", ["17"]⟩, ⟨"18", ["18"]⟩, ⟨"19", ["19"]⟩, ⟨"2", ["2"]⟩, ⟨"20", ["20"]⟩, ⟨"21", ["21"]⟩, ⟨"22", ["22"]⟩, ⟨"23", ["23"]⟩, ⟨"24", ["24"]⟩, ⟨"25", ["25"]⟩, ⟨"26", ["26"]⟩, ⟨"27", ["27"]⟩, ⟨"28", ["28"]⟩, ⟨"29", ["29"]⟩, ⟨"3", ["3"]⟩, ⟨"30", ["30"]⟩, ⟨"31", ["31"]⟩, ⟨"32", ["32"]⟩, ⟨"33", ["33"]⟩, ⟨"34", ["34"]⟩, ⟨"35", ["35"]⟩, ⟨"36", ["36"]⟩, ⟨"37", ["37"]⟩, ⟨"38", ["38"]⟩, ⟨"39", ["39"]⟩, ⟨"4", ["4"]⟩, ⟨"40", ["40"]⟩, ⟨"41", ["41"]⟩, ⟨"42", ["42"]⟩, ⟨"43", ["43"]⟩, ⟨"44", ["44"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩, ⟨"9", ["9"]⟩], by decide +kernel⟩

/-- Complete verified `Index` for the Bill. -/
noncomputable def billIndex : Index := ⟨false, "/in/bill/ind_central_22037/c", [billIndexPart], by decide +kernel⟩

/-- All sound internal and external cross-references resolved against Indian law in force. -/
noncomputable def refs : List Ref := [
  ⟨⟨c2, "a", some 0⟩, ⟨ext_IND_central_1929_s14, "", none⟩⟩,
  ⟨⟨c2, "zb", some 40⟩, ⟨ext_const_art12, "", none⟩⟩,
  ⟨⟨c7, "h", some 11⟩, ⟨ext_IND_central_2045_s2, "", none⟩⟩,
  ⟨⟨c17, "1/f", some 6⟩, ⟨ext_IND_central_2154_s3, "", none⟩⟩,
  ⟨⟨c29, "8", some 7⟩, ⟨ext_IND_central_1929_s16, "", none⟩⟩,
  ⟨⟨c29, "9", some 8⟩, ⟨ext_IND_central_1929_s18, "", none⟩⟩,
  ⟨⟨c44, "1", some 0⟩, ⟨ext_IND_central_1929_s14, "", none⟩⟩,
  ⟨⟨c44, "3", some 7⟩, ⟨ext_IND_central_2065_s8, "", none⟩⟩,
  ⟨⟨c2, "c", some 2⟩, ⟨c18, "", none⟩⟩,
  ⟨⟨c2, "d", some 3⟩, ⟨c7, "", none⟩⟩,
  ⟨⟨c2, "l", some 13⟩, ⟨c10, "2/a", some 8⟩⟩,
  ⟨⟨c2, "z", some 38⟩, ⟨c10, "", none⟩⟩,
  ⟨⟨c5, "1", some 0⟩, ⟨c6, "", none⟩⟩,
  ⟨⟨c5, "1/ii", some 2⟩, ⟨c6, "4", some 3⟩⟩,
  ⟨⟨c5, "1/ii", some 2⟩, ⟨c13, "", none⟩⟩,
  ⟨⟨c5, "2/a/ii", some 7⟩, ⟨c6, "4", some 3⟩⟩,
  ⟨⟨c5, "2/a/ii", some 7⟩, ⟨c13, "", none⟩⟩,
  ⟨⟨c6, "2", some 1⟩, ⟨c6, "1", some 0⟩⟩,
  ⟨⟨c6, "5", some 4⟩, ⟨c6, "4", some 3⟩⟩,
  ⟨⟨c6, "6", some 5⟩, ⟨c6, "5", some 4⟩⟩,
  ⟨⟨c8, "8", some 13⟩, ⟨c8, "7/a", some 9⟩⟩,
  ⟨⟨c11, "1", some 0⟩, ⟨c7, "a", some 0⟩⟩,
  ⟨⟨c11, "2", some 4⟩, ⟨c11, "1/b", some 2⟩⟩,
  ⟨⟨c11, "2", some 4⟩, ⟨c11, "1/c", some 3⟩⟩,
  ⟨⟨c12, "1", some 0⟩, ⟨c7, "a", some 0⟩⟩,
  ⟨⟨c13, "2", some 1⟩, ⟨c13, "1", some 0⟩⟩,
  ⟨⟨c17, "1", some 0⟩, ⟨c8, "", none⟩⟩,
  ⟨⟨c17, "1", some 0⟩, ⟨c16, "", none⟩⟩,
  ⟨⟨c17, "3", some 10⟩, ⟨c5, "", none⟩⟩,
  ⟨⟨c17, "3", some 10⟩, ⟨c8, "", none⟩⟩,
  ⟨⟨c17, "4", some 11⟩, ⟨c8, "7", some 8⟩⟩,
  ⟨⟨c17, "4", some 11⟩, ⟨c12, "3", some 5⟩⟩,
  ⟨⟨c17, "4", some 11⟩, ⟨c12, "2", some 1⟩⟩,
  ⟨⟨c27, "1/a", some 1⟩, ⟨c8, "6", some 7⟩⟩,
  ⟨⟨c27, "1/e", some 5⟩, ⟨c37, "2", some 3⟩⟩,
  ⟨⟨c27, "3", some 7⟩, ⟨c27, "1", some 0⟩⟩,
  ⟨⟨c27, "3", some 7⟩, ⟨c27, "2", some 6⟩⟩,
  ⟨⟨c28, "2", some 1⟩, ⟨c27, "1", some 0⟩⟩,
  ⟨⟨c28, "11", some 14⟩, ⟨c33, "", none⟩⟩,
  ⟨⟨c29, "2", some 1⟩, ⟨c29, "1", some 0⟩⟩,
  ⟨⟨c29, "3", some 2⟩, ⟨c29, "2", some 1⟩⟩,
  ⟨⟨c29, "4", some 3⟩, ⟨c29, "1", some 0⟩⟩,
  ⟨⟨c29, "6", some 5⟩, ⟨c29, "1", some 0⟩⟩,
  ⟨⟨c29, "7", some 6⟩, ⟨c29, "6", some 5⟩⟩,
  ⟨⟨c30, "2", some 1⟩, ⟨c30, "1", some 0⟩⟩,
  ⟨⟨c32, "1", some 0⟩, ⟨c28, "", none⟩⟩,
  ⟨⟨c32, "2", some 1⟩, ⟨c32, "1", some 0⟩⟩,
  ⟨⟨c32, "4", some 3⟩, ⟨c32, "5", some 4⟩⟩,
  ⟨⟨c32, "5", some 4⟩, ⟨c33, "", none⟩⟩,
  ⟨⟨c33, "2", some 1⟩, ⟨c33, "1", some 0⟩⟩,
  ⟨⟨c37, "2", some 3⟩, ⟨c37, "1", some 0⟩⟩,
  ⟨⟨c40, "2/a", some 2⟩, ⟨c5, "1", some 0⟩⟩,
  ⟨⟨c40, "2/b", some 3⟩, ⟨c5, "2", some 4⟩⟩,
  ⟨⟨c40, "2/c", some 4⟩, ⟨c6, "8", some 7⟩⟩,
  ⟨⟨c40, "2/d", some 5⟩, ⟨c6, "9", some 8⟩⟩,
  ⟨⟨c40, "2/e", some 6⟩, ⟨c7, "b", some 3⟩⟩,
  ⟨⟨c40, "2/f", some 7⟩, ⟨c8, "6", some 7⟩⟩,
  ⟨⟨c40, "2/g", some 8⟩, ⟨c8, "8", some 13⟩⟩,
  ⟨⟨c40, "2/h", some 9⟩, ⟨c8, "9", some 15⟩⟩,
  ⟨⟨c40, "2/i", some 10⟩, ⟨c9, "1", some 0⟩⟩,
  ⟨⟨c40, "2/j", some 11⟩, ⟨c9, "4", some 3⟩⟩,
  ⟨⟨c40, "2/k", some 12⟩, ⟨c10, "2/c", some 14⟩⟩,
  ⟨⟨c40, "2/l", some 13⟩, ⟨c10, "2/c", some 14⟩⟩,
  ⟨⟨c40, "2/m", some 14⟩, ⟨c11, "1", some 0⟩⟩,
  ⟨⟨c40, "2/n", some 15⟩, ⟨c12, "3", some 5⟩⟩,
  ⟨⟨c40, "2/o", some 16⟩, ⟨c13, "2", some 1⟩⟩,
  ⟨⟨c40, "2/p", some 17⟩, ⟨c14, "1", some 0⟩⟩,
  ⟨⟨c40, "2/q", some 18⟩, ⟨c17, "2/b", some 9⟩⟩,
  ⟨⟨c40, "2/r", some 19⟩, ⟨c19, "2", some 1⟩⟩,
  ⟨⟨c40, "2/s", some 20⟩, ⟨c20, "1", some 0⟩⟩,
  ⟨⟨c40, "2/t", some 21⟩, ⟨c23, "1", some 0⟩⟩,
  ⟨⟨c40, "2/u", some 22⟩, ⟨c24, "", none⟩⟩,
  ⟨⟨c40, "2/v", some 23⟩, ⟨c28, "1", some 0⟩⟩,
  ⟨⟨c40, "2/w", some 24⟩, ⟨c28, "7/d", some 10⟩⟩,
  ⟨⟨c40, "2/x", some 25⟩, ⟨c29, "2", some 1⟩⟩,
  ⟨⟨c40, "2/y", some 26⟩, ⟨c29, "8", some 7⟩⟩,
  ⟨⟨c41, "", none⟩, ⟨c16, "", none⟩⟩,
  ⟨⟨c41, "", none⟩, ⟨c42, "", none⟩⟩,
  ⟨⟨c42, "2", some 1⟩, ⟨c42, "1", some 0⟩⟩,
  ⟨⟨c43, "2", some 1⟩, ⟨c43, "1", some 0⟩⟩
]

-- Kernel-checked drafting, structural, logical, and constitutional faults detected in the Bill.
/-- Fault #1 [reference/refToInactive] at clause 25(): Cites repealed statute 'The Indian Penal Code, 1860' (s. 21), repealed by The Bharatiya Nyaya Sanhita, 2023 (45 of 2023), s. 358 (w.e.f. 1 July 2024). -/
noncomputable def f_1 : Fault := {
  id := "ffad869bcd91",
  kind := .refToInactive,
  site := ⟨c25, "", none⟩,
  words := "section 21 of the Indian Penal Code",
  evidence := .repealedActRef ext_rep_IND_REP_659_1860_s21,
  note := "Cites repealed statute 'The Indian Penal Code, 1860' (s. 21), repealed by The Bharatiya Nyaya Sanhita, 2023 (45 of 2023), s. 358 (w.e.f. 1 July 2024)."
}

noncomputable def faults : List Fault := [f_1]

/-- Sound non-faulty cross-references in the draft Bill are still individually verified. -/
theorem valid_refs_sound : refs.all Ref.ok = true := by decide +kernel

/-- Exact number of detected faults in this draft Bill (1). -/
theorem fault_count : faults.length = 1 := rfl

/-- Every detected fault sits on an existing Bill provision and its evidence passes Lean's kernel checker. -/
theorem all_faults_ok : faults.all Fault.ok = true := by decide +kernel

theorem f_1_ok : f_1.ok = true := by decide +kernel

/-- Every fault kind belongs to the canonical 19-kind taxonomy. -/
theorem all_faults_current : faults.all (fun f => f.kind.current) = true := by decide +kernel

/-- Number of mechanically kernel-proved structural faults (`Evidence.proves = true`). -/
theorem proved_fault_count : (faults.filter (fun f => f.evidence.proves)).length = 1 := by decide +kernel

end BillLint.DpdpAct2023
