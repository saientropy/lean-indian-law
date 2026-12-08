import IndianLaw.Kernel.Basic
import IndianLaw.Kernel.Index
import IndianLaw.Kernel.Words
import IndianLaw.Kernel.Fault

/-!
# Lean 4 Formal Bill Lint Certificate: The Digital Evidence and Cyber Adjudication (Amendment) Bill, 2026

* Bill ID: `bill_deca_2026_draft` (Bill No. 42 of 2026)
* Stage: Draft for Introduction
* Clauses verified: 8
* Verified live cross-references: 20
* Detected faults: 9

Generated automatically by `tools/lint_bill.py`. Every theorem in this module is checked
directly by Lean 4's kernel (`decide +kernel` / `rfl`) with zero unproven placeholders.
-/

namespace BillLint.DraftBill2026
open IndianLaw

-- External Indian Law provisions (Central Acts & Constitution of India) cited by the Bill.
noncomputable def ext_IND_central_1999_s46 : Sec := ⟨"/in/central/IND_central_1999/s46", .inForce, []⟩
noncomputable def ext_IND_central_1999_s48 : Sec := ⟨"/in/central/IND_central_1999/s48", .inForce, []⟩
noncomputable def ext_IND_central_1999_s70B : Sec := ⟨"/in/central/IND_central_1999/s70B", .inForce, []⟩
noncomputable def ext_IND_central_1999_s79 : Sec := ⟨"/in/central/IND_central_1999/s79", .inForce, []⟩
noncomputable def ext_IND_central_1999_s79A : Sec := ⟨"/in/central/IND_central_1999/s79A", .inForce, []⟩
noncomputable def ext_IND_central_1999_s87 : Sec := ⟨"/in/central/IND_central_1999/s87", .inForce, []⟩
noncomputable def ext_const_art226 : Sec := ⟨"/in/const/art226", .inForce, []⟩
noncomputable def ext_rep_IND_REP_971_1872_s65B : Sec := ⟨"/in/central/IND_REP_971_1872/s65B", .repealed, []⟩

-- Formal structure of every clause and subdivision in the Bill.
noncomputable def c1 : Sec := ⟨"/in/bill/bill_deca_2026_draft/c1", .inForce, [("1", .inForce), ("2", .inForce)]⟩
noncomputable def c2 : Sec := ⟨"/in/bill/bill_deca_2026_draft/c2", .inForce, [("a", .inForce), ("b", .inForce), ("c", .inForce), ("d", .inForce)]⟩
noncomputable def c3 : Sec := ⟨"/in/bill/bill_deca_2026_draft/c3", .inForce, [("1", .inForce), ("2", .inForce)]⟩
noncomputable def c4 : Sec := ⟨"/in/bill/bill_deca_2026_draft/c4", .inForce, [("1", .inForce), ("2", .inForce), ("2/a", .inForce), ("2/b", .inForce), ("2/b", .inForce), ("2/d", .inForce)]⟩
noncomputable def c5 : Sec := ⟨"/in/bill/bill_deca_2026_draft/c5", .inForce, [("1", .inForce), ("1/a", .inForce), ("1/b", .inForce), ("2", .inForce)]⟩
noncomputable def c6 : Sec := ⟨"/in/bill/bill_deca_2026_draft/c6", .inForce, [("1", .inForce), ("2", .inForce), ("3", .inForce)]⟩
noncomputable def c7 : Sec := ⟨"/in/bill/bill_deca_2026_draft/c7", .inForce, [("1", .inForce)]⟩
noncomputable def c8 : Sec := ⟨"/in/bill/bill_deca_2026_draft/c8", .inForce, [("1", .inForce), ("2", .inForce)]⟩

/-- All clauses of the Bill in verified index-key order. -/
noncomputable def clauses : List Sec := [c1, c2, c3, c4, c5, c6, c7, c8]

/-- Kernel-checked `IndexPart` proving every clause is indexed in ascending key order. -/
noncomputable def billIndexPart : IndexPart := ⟨false, "/in/bill/bill_deca_2026_draft/c", "", "", clauses, [⟨"1", ["1"]⟩, ⟨"2", ["2"]⟩, ⟨"3", ["3"]⟩, ⟨"4", ["4"]⟩, ⟨"5", ["5"]⟩, ⟨"6", ["6"]⟩, ⟨"7", ["7"]⟩, ⟨"8", ["8"]⟩], by decide +kernel⟩

/-- Complete verified `Index` for the Bill. -/
noncomputable def billIndex : Index := ⟨false, "/in/bill/bill_deca_2026_draft/c", [billIndexPart], by decide +kernel⟩

/-- All sound internal and external cross-references resolved against Indian law in force. -/
noncomputable def refs : List Ref := [
  ⟨⟨c2, "a", some 0⟩, ⟨ext_IND_central_1999_s46, "", none⟩⟩,
  ⟨⟨c2, "b", some 1⟩, ⟨ext_IND_central_1999_s48, "", none⟩⟩,
  ⟨⟨c3, "2", some 1⟩, ⟨ext_IND_central_1999_s79A, "", none⟩⟩,
  ⟨⟨c4, "2/b", some 3⟩, ⟨ext_IND_central_1999_s87, "", none⟩⟩,
  ⟨⟨c4, "2/b", some 3⟩, ⟨ext_IND_central_1999_s70B, "", none⟩⟩,
  ⟨⟨c5, "2", some 3⟩, ⟨ext_IND_central_1999_s79, "", none⟩⟩,
  ⟨⟨c6, "1", some 0⟩, ⟨ext_IND_central_1999_s48, "", none⟩⟩,
  ⟨⟨c7, "1", some 0⟩, ⟨ext_IND_central_1999_s48, "", none⟩⟩,
  ⟨⟨c7, "1", some 0⟩, ⟨ext_const_art226, "", none⟩⟩,
  ⟨⟨c2, "c", some 2⟩, ⟨c3, "", none⟩⟩,
  ⟨⟨c2, "d", some 3⟩, ⟨c4, "1", some 0⟩⟩,
  ⟨⟨c3, "2", some 1⟩, ⟨c3, "1", some 0⟩⟩,
  ⟨⟨c4, "1", some 0⟩, ⟨c3, "", none⟩⟩,
  ⟨⟨c4, "2/a", some 2⟩, ⟨c4, "1", some 0⟩⟩,
  ⟨⟨c5, "2", some 3⟩, ⟨c5, "1", some 0⟩⟩,
  ⟨⟨c6, "3", some 2⟩, ⟨c6, "1", some 0⟩⟩,
  ⟨⟨c8, "1", some 0⟩, ⟨c3, "", none⟩⟩,
  ⟨⟨c8, "1", some 0⟩, ⟨c4, "", none⟩⟩,
  ⟨⟨c8, "1", some 0⟩, ⟨c5, "", none⟩⟩,
  ⟨⟨c8, "2", some 1⟩, ⟨c8, "1", some 0⟩⟩
]

-- Kernel-checked drafting, structural, logical, and constitutional faults detected in the Bill.
/-- Fault #1 [numbering/duplicateDesignation] at clause 4(2/b): Clause 4 contains 2 subdivisions with identical designation path '2/b' (duplicate '(b)'). -/
noncomputable def f_1 : Fault := {
  id := "e1807b047b35",
  kind := .duplicateDesignation,
  site := ⟨c4, "2/b", some 3⟩,
  words := "(b) the technical guidelines issued by the Indian Computer Emergency Response Team under section 70B of the Information Technology Act, 2000 (21 of 2000); and",
  evidence := .duplicate c4 "2/b",
  note := "Clause 4 contains 2 subdivisions with identical designation path '2/b' (duplicate '(b)')."
}

/-- Fault #2 [numbering/designationGap] at clause 4(2/d): Clause 4 skips designation '(c)' (path '2/c') between '(b)' and '(d)' with no omission/repeal marker. -/
noncomputable def f_2 : Fault := {
  id := "9bc85d413cc2",
  kind := .designationGap,
  site := ⟨c4, "2/d", some 5⟩,
  words := "(d) such notified forensic standards as the Central Government may specify in the Official Gazette.",
  evidence := .gap c4 "2/b" "2/c" "2/d",
  note := "Clause 4 skips designation '(c)' (path '2/c') between '(b)' and '(d)' with no omission/repeal marker."
}

noncomputable def w_3 : List Char := ['P', 'r', 'o', 'v', 'i', 'd', 'e', 'd', ' ', 't', 'h', 'a', 't', ' ', 'w', 'h', 'e', 'r', 'e', ' ', 'a', ' ', 'c', 'o', 'n', 't', 'r', 'a', 'v', 'e', 'n', 't', 'i', 'o', 'n', ' ', 'u', 'n', 'd', 'e', 'r', ' ', 's', 'u', 'b', '-', 'c', 'l', 'a', 'u', 's', 'e', ' ', '(', '1', ')', ' ', 'c', 'o', 'n', 't', 'i', 'n', 'u', 'e', 's', ' ', 'a', 'f', 't', 'e', 'r', ' ', 't', 'h', 'e', ' ', 'f', 'i', 'r', 's', 't', ' ', 'a', 'd', 'j', 'u', 'd', 'i', 'c', 'a', 't', 'i', 'o', 'n', ' ', 'o', 'r', 'd', 'e', 'r', ',', ' ', 't', 'h', 'e', ' ', 'a', 'd', 'j', 'u', 'd', 'i', 'c', 'a', 't', 'i', 'n', 'g', ' ', 'o', 'f', 'f', 'i', 'c', 'e', 'r', ' ', 'm', 'a', 'y', ' ', 'i', 'm', 'p', 'o', 's', 'e', ' ', 'a', ' ', 'c', 'o', 'n', 't', 'i', 'n', 'u', 'i', 'n', 'g', ' ', 'p', 'e', 'n', 'a', 'l', 't', 'y', ' ', 'o', 'f', ' ', 't', 'e', 'n', ' ', 't', 'h', 'o', 'u', 's', 'a', 'n', 'd', ' ', 'r', 'u', 'p', 'e', 'e', 's', ' ', 'f', 'o', 'r', ' ', 'e', 'a', 'c', 'h', ' ', 'd', 'a', 'y', ' ', 'd', 'u', 'r', 'i', 'n', 'g', ' ', 'w', 'h', 'i', 'c', 'h', ' ', 't', 'h', 'e', ' ', 'c', 'o', 'n', 't', 'r', 'a', 'v', 'e', 'n', 't', 'i', 'o', 'n', ' ', 'c', 'o', 'n', 't', 'i', 'n', 'u', 'e', 's', ' ', '(', 's', 'u', 'b', 'j', 'e', 'c', 't', ' ', 't', 'o', ' ', 'a', ' ', 'm', 'a', 'x', 'i', 'm', 'u', 'm', ' ', 'a', 'g', 'g', 'r', 'e', 'g', 'a', 't', 'e', ' ', 'p', 'e', 'n', 'a', 'l', 't', 'y', ' ', 'o', 'f', ' ', 'f', 'i', 'v', 'e', ' ', 'l', 'a', 'k', 'h', ' ', 'r', 'u', 'p', 'e', 'e', 's', ' ', 'i', 'n', ' ', 't', 'h', 'e', ' ', 'c', 'a', 's', 'e', ' ', 'o', 'f', ' ', 'a', ' ', 'm', 'i', 'c', 'r', 'o', ' ', 'o', 'r', ' ', 's', 'm', 'a', 'l', 'l', ' ', 'e', 'n', 't', 'e', 'r', 'p', 'r', 'i', 's', 'e', ' ', 'r', 'e', 'g', 'i', 's', 't', 'e', 'r', 'e', 'd', ' ', 'u', 'n', 'd', 'e', 'r', ' ', 't', 'h', 'e', ' ', 'M', 'i', 'c', 'r', 'o', ',', ' ', 'S', 'm', 'a', 'l', 'l', ' ', 'a', 'n', 'd', ' ', 'M', 'e', 'd', 'i', 'u', 'm', ' ', 'E', 'n', 't', 'e', 'r', 'p', 'r', 'i', 's', 'e', 's', ' ', 'D', 'e', 'v', 'e', 'l', 'o', 'p', 'm', 'e', 'n', 't', ' ', 'A', 'c', 't', ',', ' ', '2', '0', '0', '6', ' ', '(', '2', '7', ' ', 'o', 'f', ' ', '2', '0', '0', '6', ')', '.']
/-- Fault #3 [wording/punctuation] at clause 6(3): Unbalanced parentheses in clause 6(3) (verified by kernel parensUnbalanced). -/
noncomputable def f_3 : Fault := {
  id := "f713b1892da3",
  kind := .punctuation,
  site := ⟨c6, "3", some 2⟩,
  words := "Provided that where a contravention under sub-clause (1) continues after the first adjudication order, the adjudicating officer may impose a continuing penalty of ten thousand rupees for each day during which the contravention continues (subject to a maximum aggregate penalty of five lakh rupees in the case of a micro or small enterprise registered under the Micro, Small and Medium Enterprises Development Act, 2006 (27 of 2006).",
  evidence := .parens w_3,
  note := "Unbalanced parentheses in clause 6(3) (verified by kernel parensUnbalanced)."
}

/-- Fault #4 [reference/refToInactive] at clause 3(1): Cites repealed statute 'The Indian Evidence Act, 1872' (s. 65B), repealed by The Bharatiya Sakshya Adhiniyam, 2023 (47 of 2023), s. 170 (w.e.f. 1 July 2024). -/
noncomputable def f_4 : Fault := {
  id := "1bc22d5701a2",
  kind := .refToInactive,
  site := ⟨c3, "1", some 0⟩,
  words := "section 65B of the Indian Evidence Act, 1872",
  evidence := .repealedActRef ext_rep_IND_REP_971_1872_s65B,
  note := "Cites repealed statute 'The Indian Evidence Act, 1872' (s. 65B), repealed by The Bharatiya Sakshya Adhiniyam, 2023 (47 of 2023), s. 170 (w.e.f. 1 July 2024)."
}

/-- Fault #5 [outdated/heldUnconstitutional] at clause 6(2): Cites section 66A of the Information Technology Act, 2000, held unconstitutional in Shreya Singhal v. Union of India, (2015) 5 SCC 1. Section 66A of the Information Technology Act, 2000 was struck down in its entirety as violative of Article 19(1)(a) of the Constitution (and subsequently omitted by the Jan Vishwas (Amendment of Provisions) Act, 2023). -/
noncomputable def f_5 : Fault := {
  id := "19ac5c4fc8d9",
  kind := .heldUnconstitutional,
  site := ⟨c6, "2", some 1⟩,
  words := "section 66A of the Information Technology Act, 2000",
  evidence := .held ⟨c6, "2", some 1⟩ "Shreya Singhal v. Union of India, (2015) 5 SCC 1" "Section 66A of the Information Technology Act, 2000 was struck down in its entirety as violative of Article 19(1)(a) of the Constitution (and subsequently omitted by the Jan Vishwas (Amendment of Provisions) Act, 2023).",
  note := "Cites section 66A of the Information Technology Act, 2000, held unconstitutional in Shreya Singhal v. Union of India, (2015) 5 SCC 1. Section 66A of the Information Technology Act, 2000 was struck down in its entirety as violative of Article 19(1)(a) of the Constitution (and subsequently omitted by the Jan Vishwas (Amendment of Provisions) Act, 2023)."
}

/-- Fault #6 [reference/danglingRef] at clause 5(1/a): Dangling cross-reference 'sub-section (9) of clause 4': clause 4 has no subdivision '9' (proved by !Sec.has). -/
noncomputable def f_6 : Fault := {
  id := "1a4fc5c162bf",
  kind := .danglingRef,
  site := ⟨c5, "1/a", some 1⟩,
  words := "sub-section (9) of clause 4",
  evidence := .missing c4 "9",
  note := "Dangling cross-reference 'sub-section (9) of clause 4': clause 4 has no subdivision '9' (proved by !Sec.has)."
}

/-- Fault #7 [reference/wrongReference] at clause 5(1/b): Level-word slip in 'clause (2) of this clause': uses 'clause (2)' (path '1/2' does not exist in clause 5), whereas '(2)' is a sub-clause (path '2'). -/
noncomputable def f_7 : Fault := {
  id := "3a32128673af",
  kind := .wrongReference,
  site := ⟨c5, "1/b", some 2⟩,
  words := "clause (2) of this clause",
  evidence := .levelSlip c5 "1/2" "2",
  note := "Level-word slip in 'clause (2) of this clause': uses 'clause (2)' (path '1/2' does not exist in clause 5), whereas '(2)' is a sub-clause (path '2')."
}

/-- Fault #8 [logic/contradiction] at clause 6(1): Numeric boundary contradiction at Rs. 1,000,000: 'not exceeding Rs. 10,00,000' (<= 1,000,000) and 'not less than Rs. 10,00,000' (>= 1,000,000) both include the exact boundary value Rs. 1,000,000, assigning incompatible/exclusive rules simultaneously. -/
noncomputable def f_8 : Fault := {
  id := "46094d26468a",
  kind := .contradiction,
  site := ⟨c6, "1", some 0⟩,
  words := "not exceeding Rs. 10,00,000 (ten lakh rupees), and any claim not less than Rs. 10,00,000 (ten lakh rupees) shall lie exclusively before the Appellate Tribunal",
  evidence := .reading "not exceeding Rs. 10,00,000 (ten lakh rupees), and any claim not less than Rs. 10,00,000 (ten lakh rupees) shall lie exclusively before the Appellate Tribunal" "Numeric boundary contradiction at Rs. 1,000,000: 'not exceeding Rs. 10,00,000' (<= 1,000,000) and 'not less than Rs. 10,00,000' (>= 1,000,000) both include the exact boundary value Rs. 1,000,000, assigning incompatible/exclusive rules simultaneously.",
  note := "Numeric boundary contradiction at Rs. 1,000,000: 'not exceeding Rs. 10,00,000' (<= 1,000,000) and 'not less than Rs. 10,00,000' (>= 1,000,000) both include the exact boundary value Rs. 1,000,000, assigning incompatible/exclusive rules simultaneously."
}

/-- Fault #9 [outdated/heldUnconstitutional] at clause 7(1): Constitutional Basic Structure violation (Article 226 / L. Chandra Kumar): ouster clause purports to bar High Court/Supreme Court writ jurisdiction. -/
noncomputable def f_9 : Fault := {
  id := "ab39111ce11e",
  kind := .heldUnconstitutional,
  site := ⟨c7, "1", some 0⟩,
  words := "no court, including any High Court exercising jurisdiction under article 226 of the Constitution, shall have jurisdiction to entertain any writ petition,",
  evidence := .held ⟨c7, "1", some 0⟩ "L. Chandra Kumar v. Union of India, (1997) 3 SCC 261" "Judicial review by the High Courts under Articles 226/227 and the Supreme Court under Article 32 is an inviolable part of the Basic Structure of the Constitution; statutory ouster clauses excluding writ jurisdiction are unconstitutional.",
  note := "Constitutional Basic Structure violation (Article 226 / L. Chandra Kumar): ouster clause purports to bar High Court/Supreme Court writ jurisdiction."
}

noncomputable def faults : List Fault := [f_1, f_2, f_3, f_4, f_5, f_6, f_7, f_8, f_9]

/-- Sound non-faulty cross-references in the draft Bill are still individually verified. -/
theorem valid_refs_sound : refs.all Ref.ok = true := by decide +kernel

/-- Exact number of detected faults in this draft Bill (9). -/
theorem fault_count : faults.length = 9 := rfl

/-- Every detected fault sits on an existing Bill provision and its evidence passes Lean's kernel checker. -/
theorem all_faults_ok : faults.all Fault.ok = true := by decide +kernel

theorem f_1_ok : f_1.ok = true := by decide +kernel
theorem f_2_ok : f_2.ok = true := by decide +kernel
theorem f_3_ok : f_3.ok = true := by decide +kernel
theorem f_4_ok : f_4.ok = true := by decide +kernel
theorem f_5_ok : f_5.ok = true := by decide +kernel
theorem f_6_ok : f_6.ok = true := by decide +kernel
theorem f_7_ok : f_7.ok = true := by decide +kernel
theorem f_8_ok : f_8.ok = true := by decide +kernel
theorem f_9_ok : f_9.ok = true := by decide +kernel

set_option maxRecDepth 100000 in
/-- Every parenthesis fault's character list equals its verbatim statutory text. -/
theorem parens_counted : f_3.counted := rfl

/-- Every fault kind belongs to the canonical 19-kind taxonomy. -/
theorem all_faults_current : faults.all (fun f => f.kind.current) = true := by decide +kernel

/-- Number of mechanically kernel-proved structural faults (`Evidence.proves = true`). -/
theorem proved_fault_count : (faults.filter (fun f => f.evidence.proves)).length = 6 := by decide +kernel

/-- The draft Bill exhibits defects across all 5 canonical fault families. -/
theorem covers_all_five_families :
    [Family.reference, .numbering, .wording, .logic, .outdated].all
      (fun fam => faults.any (fun f => f.kind.family == fam)) = true := by decide +kernel

end BillLint.DraftBill2026
