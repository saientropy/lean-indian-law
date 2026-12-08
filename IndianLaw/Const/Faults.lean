import IndianLaw.Kernel.Fault
import IndianLaw.Const.Text
import IndianLaw.Const.Schedules
import IndianLaw.Const.Index

/-! Kernel-verified internal faults in the official bare text of the Constitution of India (21 faults: references to omitted/repealed articles & clauses, plus Supreme Court struck-down provisions still printed in force). -/

namespace IndianLaw.Const.Faults
open IndianLaw IndianLaw.Const

/-- /in/const/art312A/3/b cites /in/const/art314, which is repealed. -/
noncomputable def f_5337a55816a9 : Fault := { id := "5337a55816a9", kind := .refToInactive, site := ⟨«a312A», "3/b", (some 7)⟩, words := "spect of any right, liability or obligation under article 314 as originally enacted.", evidence := .inactive «a314» "", note := "/in/const/art312A/3/b cites /in/const/art314, which is repealed." }
theorem f_5337a55816a9_ok : f_5337a55816a9.ok = true := by decide +kernel

/-- /in/const/art312A/4 cites /in/const/art314, which is repealed. -/
noncomputable def f_d1b760d441b9 : Fault := { id := "d1b760d441b9", kind := .refToInactive, site := ⟨«a312A», "4", (some 8)⟩, words := "cle shall have effect notwithstanding anything in article 314 as originally enacted or in any other provision o", evidence := .inactive «a314» "", note := "/in/const/art312A/4 cites /in/const/art314, which is repealed." }
theorem f_d1b760d441b9_ok : f_d1b760d441b9.ok = true := by decide +kernel

/-- /in/const/art323B/2/f cites /in/const/art329A, which is omitted. -/
noncomputable def f_73743af3fa6b : Fault := { id := "73743af3fa6b", kind := .refToInactive, site := ⟨«a323B», "2/f", (some 7)⟩, words := "a State, but excluding the matters referred to in article 329 and article 329A;", evidence := .inactive «a329A» "", note := "/in/const/art323B/2/f cites /in/const/art329A, which is omitted." }
theorem f_73743af3fa6b_ok : f_73743af3fa6b.ok = true := by decide +kernel

/-- /in/const/art370/1/a cites /in/const/art238, which is repealed. -/
noncomputable def f_52251e53c11f : Fault := { id := "52251e53c11f", kind := .refToInactive, site := ⟨«a370», "1/a", (some 1)⟩, words := "(a) the provisions of article 238 shall not apply in relation to the State of Jammu", evidence := .inactive «a238» "", note := "/in/const/art370/1/a cites /in/const/art238, which is repealed." }
theorem f_52251e53c11f_ok : f_52251e53c11f.ok = true := by decide +kernel

/-- /in/const/art372/3/explanationiv cites /in/const/art382, which is repealed. -/
noncomputable def f_e8f0e6e2eb90 : Fault := { id := "e8f0e6e2eb90", kind := .refToInactive, site := ⟨«a372», "3/explanationiv", (some 8)⟩, words := "islative Assembly of that State functioning under clause (1) of article 382, and nothing in this article shall be construed a", evidence := .inactive «a382» "", note := "/in/const/art372/3/explanationiv cites /in/const/art382, which is repealed." }
theorem f_e8f0e6e2eb90_ok : f_e8f0e6e2eb90.ok = true := by decide +kernel

/-- /in/const/art392/3 cites /in/const/art391, which is repealed. -/
noncomputable def f_a69335742e19 : Fault := { id := "a69335742e19", kind := .refToInactive, site := ⟨«a392», "3", (some 3)⟩, words := "article 324, by clause (3) of article 367 and by article 391 shall, before the commencement of this Constituti", evidence := .inactive «a391» "", note := "/in/const/art392/3 cites /in/const/art391, which is repealed." }
theorem f_a69335742e19_ok : f_a69335742e19.ok = true := by decide +kernel

/-- /in/const/art394 cites /in/const/art379, which is repealed. -/
noncomputable def f_1dcd42c77357 : Fault := { id := "1dcd42c77357", kind := .refToInactive, site := ⟨«a394», "", none⟩, words := "This article and articles 5, 6, 7, 8, 9, 60, 324, 366, 367, 379, 380, 388, 391, 392 and 393 shall come into force at once, and the remaining", evidence := .inactive «a379» "", note := "/in/const/art394 cites /in/const/art379, which is repealed." }
theorem f_1dcd42c77357_ok : f_1dcd42c77357.ok = true := by decide +kernel

/-- /in/const/art394 cites /in/const/art380, which is repealed. -/
noncomputable def f_865e95d94733 : Fault := { id := "865e95d94733", kind := .refToInactive, site := ⟨«a394», "", none⟩, words := "This article and articles 5, 6, 7, 8, 9, 60, 324, 366, 367, 379, 380, 388, 391, 392 and 393 shall come into force at once, and the remaining", evidence := .inactive «a380» "", note := "/in/const/art394 cites /in/const/art380, which is repealed." }
theorem f_865e95d94733_ok : f_865e95d94733.ok = true := by decide +kernel

/-- /in/const/art394 cites /in/const/art388, which is repealed. -/
noncomputable def f_252bfecbd59a : Fault := { id := "252bfecbd59a", kind := .refToInactive, site := ⟨«a394», "", none⟩, words := "This article and articles 5, 6, 7, 8, 9, 60, 324, 366, 367, 379, 380, 388, 391, 392 and 393 shall come into force at once, and the remaining", evidence := .inactive «a388» "", note := "/in/const/art394 cites /in/const/art388, which is repealed." }
theorem f_252bfecbd59a_ok : f_252bfecbd59a.ok = true := by decide +kernel

/-- /in/const/art394 cites /in/const/art391, which is repealed. -/
noncomputable def f_86a2343f0376 : Fault := { id := "86a2343f0376", kind := .refToInactive, site := ⟨«a394», "", none⟩, words := "This article and articles 5, 6, 7, 8, 9, 60, 324, 366, 367, 379, 380, 388, 391, 392 and 393 shall come into force at once, and the remaining", evidence := .inactive «a391» "", note := "/in/const/art394 cites /in/const/art391, which is repealed." }
theorem f_86a2343f0376_ok : f_86a2343f0376.ok = true := by decide +kernel

/-- Struck down in Minerva Mills Ltd. v. Union of India, (1980) 3 SCC 625 yet still printed in official bare text. -/
noncomputable def f_0336a3ff9c4b : Fault := { id := "0336a3ff9c4b", kind := .heldUnconstitutional, site := ⟨«a368», "4", (some 9)⟩, words := "(4) No amendment of this Constitution (including the provisions of Part III) made or purporting to have been made under this article whether before or after the commencement of section 55 of the Constitution (Forty-second Amendment) Act, 1976] shall be called in question in any c", evidence := .held ⟨«a368», "4", (some 9)⟩ "Minerva Mills Ltd. v. Union of India, (1980) 3 SCC 625" "Clause (4) of Article 368 (inserted by the 42nd Amendment Act, 1976, s. 55) barring judicial review of constitutional amendments was struck down as violating the Basic Structure of the Constitution, yet remains printed in official Ministry of Law and Justice bare editions.", note := "Struck down in Minerva Mills Ltd. v. Union of India, (1980) 3 SCC 625 yet still printed in official bare text." }
theorem f_0336a3ff9c4b_ok : f_0336a3ff9c4b.ok = true := by decide +kernel

/-- Struck down in Minerva Mills Ltd. v. Union of India, (1980) 3 SCC 625 yet still printed in official bare text. -/
noncomputable def f_ba25b27fa98f : Fault := { id := "ba25b27fa98f", kind := .heldUnconstitutional, site := ⟨«a368», "5", (some 10)⟩, words := "(5) For the removal of doubts, it is hereby declared that there shall be no limitation whatever on the constituent power of Parliament to amend by way of addition, variation or repeal the provisions of this Constitution under this article.]", evidence := .held ⟨«a368», "5", (some 10)⟩ "Minerva Mills Ltd. v. Union of India, (1980) 3 SCC 625" "Clause (5) of Article 368 (inserted by the 42nd Amendment Act, 1976, s. 55) declaring unlimited constituent power of Parliament was struck down as violating the Basic Structure — Parliament cannot use a limited amending power to convert it into an unlimited one — yet remains printed in official bare editions.", note := "Struck down in Minerva Mills Ltd. v. Union of India, (1980) 3 SCC 625 yet still printed in official bare text." }
theorem f_ba25b27fa98f_ok : f_ba25b27fa98f.ok = true := by decide +kernel

/-- Struck down in L. Chandra Kumar v. Union of India, (1997) 3 SCC 261 yet still printed in official bare text. -/
noncomputable def f_728c4e643c54 : Fault := { id := "728c4e643c54", kind := .heldUnconstitutional, site := ⟨«a323A», "2/d", (some 5)⟩, words := "(d) exclude the jurisdiction of all courts, except the jurisdiction of the Supreme Court under article 136, with respect to the disputes or complaints referred to in clause (1);", evidence := .held ⟨«a323A», "2/d", (some 5)⟩ "L. Chandra Kumar v. Union of India, (1997) 3 SCC 261" "Sub-clause (d) of clause (2) of Article 323A was struck down to the extent it excluded the writ jurisdiction of High Courts under Articles 226/227 and the Supreme Court under Article 32 (part of the Basic Structure), yet remains printed in full in official bare editions.", note := "Struck down in L. Chandra Kumar v. Union of India, (1997) 3 SCC 261 yet still printed in official bare text." }
theorem f_728c4e643c54_ok : f_728c4e643c54.ok = true := by decide +kernel

/-- Struck down in L. Chandra Kumar v. Union of India, (1997) 3 SCC 261 yet still printed in official bare text. -/
noncomputable def f_14c85e7a13b9 : Fault := { id := "14c85e7a13b9", kind := .heldUnconstitutional, site := ⟨«a323B», "3/d", (some 16)⟩, words := "(d) exclude the jurisdiction of all courts, except the jurisdiction of the Supreme Court under article 136, with respect to all or any of the matters falling within the jurisdiction of the said tribunals;", evidence := .held ⟨«a323B», "3/d", (some 16)⟩ "L. Chandra Kumar v. Union of India, (1997) 3 SCC 261" "Sub-clause (d) of clause (3) of Article 323B was struck down to the extent it excluded the writ jurisdiction of High Courts under Articles 226/227 and the Supreme Court under Article 32 (part of the Basic Structure), yet remains printed in full in official bare editions.", note := "Struck down in L. Chandra Kumar v. Union of India, (1997) 3 SCC 261 yet still printed in official bare text." }
theorem f_14c85e7a13b9_ok : f_14c85e7a13b9.ok = true := by decide +kernel

/-- Struck down in Supreme Court Advocates-on-Record Association v. Union of India, (2016) 5 SCC 1 yet still printed in official bare text. -/
noncomputable def f_0679b39615a6 : Fault := { id := "0679b39615a6", kind := .heldUnconstitutional, site := ⟨«a124A», "", none⟩, words := "(1) There shall be a Commission to be known as the National Judicial Appointments Commission consisting of the following, namely:–– (a) the Chief Justice of India, Chairperson, ex officio; (b) two other senior Judges of the Supreme Court next to the Chief Justice of India ––Membe", evidence := .held ⟨«a124A», "", none⟩ "Supreme Court Advocates-on-Record Association v. Union of India, (2016) 5 SCC 1" "Article 124A (National Judicial Appointments Commission, inserted by the 99th Amendment Act, 2014) was struck down in its entirety (4:1) on 16 October 2015 as violating judicial independence and the Basic Structure, yet remains printed in official bare editions.", note := "Struck down in Supreme Court Advocates-on-Record Association v. Union of India, (2016) 5 SCC 1 yet still printed in official bare text." }
theorem f_0679b39615a6_ok : f_0679b39615a6.ok = true := by decide +kernel

/-- Struck down in Supreme Court Advocates-on-Record Association v. Union of India, (2016) 5 SCC 1 yet still printed in official bare text. -/
noncomputable def f_b5d24e6f3b8b : Fault := { id := "b5d24e6f3b8b", kind := .heldUnconstitutional, site := ⟨«a124B», "", none⟩, words := "It shall be the duty of the National Judicial Appointments Commission to— (a) recommend persons for appointment as Chief Justice of India, Judges of the Supreme Court, Chief Justices of High Courts and other Judges of High Courts; (b) recommend transfer of Chief Justices and othe", evidence := .held ⟨«a124B», "", none⟩ "Supreme Court Advocates-on-Record Association v. Union of India, (2016) 5 SCC 1" "Article 124B (Functions of NJAC, inserted by the 99th Amendment Act, 2014) was struck down in its entirety alongside the 99th Amendment as violating judicial independence and the Basic Structure, yet remains printed in official bare editions.", note := "Struck down in Supreme Court Advocates-on-Record Association v. Union of India, (2016) 5 SCC 1 yet still printed in official bare text." }
theorem f_b5d24e6f3b8b_ok : f_b5d24e6f3b8b.ok = true := by decide +kernel

/-- Struck down in Supreme Court Advocates-on-Record Association v. Union of India, (2016) 5 SCC 1 yet still printed in official bare text. -/
noncomputable def f_c270699284ad : Fault := { id := "c270699284ad", kind := .heldUnconstitutional, site := ⟨«a124C», "", none⟩, words := "Parliament may, by law, regulate the procedure for the appointment of Chief Justice of India and other Judges of the Supreme Court and Chief Justices and other Judges of High Courts and empower the Commission to lay down by regulations the procedure for the discharge of its funct", evidence := .held ⟨«a124C», "", none⟩ "Supreme Court Advocates-on-Record Association v. Union of India, (2016) 5 SCC 1" "Article 124C (Power of Parliament to make law regulating NJAC, inserted by the 99th Amendment Act, 2014) was struck down in its entirety alongside the 99th Amendment as violating judicial independence and the Basic Structure, yet remains printed in official bare editions.", note := "Struck down in Supreme Court Advocates-on-Record Association v. Union of India, (2016) 5 SCC 1 yet still printed in official bare text." }
theorem f_c270699284ad_ok : f_c270699284ad.ok = true := by decide +kernel

/-- Struck down in Kihoto Hollohan v. Zachillhu, 1992 Supp (2) SCC 651 yet still printed in official bare text. -/
noncomputable def f_b6739e23c996 : Fault := { id := "b6739e23c996", kind := .heldUnconstitutional, site := ⟨«sch10», "7", (some 30)⟩, words := "*7. Bar of jurisdiction of courts.—Notwithstanding anything in this Constitution, no court shall have any jurisdiction in respect of any matter connected with the disqualification of a member of a House under this Schedule.", evidence := .held ⟨«sch10», "7", (some 30)⟩ "Kihoto Hollohan v. Zachillhu, 1992 Supp (2) SCC 651" "Paragraph 7 of the Tenth Schedule (barring all court jurisdiction over Speaker/Chairman disqualification decisions) was declared invalid for want of State ratification under the proviso to Article 368(2), yet remains printed in official bare editions.", note := "Struck down in Kihoto Hollohan v. Zachillhu, 1992 Supp (2) SCC 651 yet still printed in official bare text." }
theorem f_b6739e23c996_ok : f_b6739e23c996.ok = true := by decide +kernel

/-- Struck down in P. Sambamurthy v. State of Andhra Pradesh, (1987) 1 SCC 362 yet still printed in official bare text. -/
noncomputable def f_81d8181391a0 : Fault := { id := "81d8181391a0", kind := .heldUnconstitutional, site := ⟨«a371D», "5/proviso", (some 20)⟩, words := "Provided that the State Government may, by special order made in writing and for reasons to be specified therein, modify or annul any order of the Administrative Tribunal before it becomes effective and in such a case, the order of the Administrative Tribunal shall have effect on", evidence := .held ⟨«a371D», "5/proviso", (some 20)⟩ "P. Sambamurthy v. State of Andhra Pradesh, (1987) 1 SCC 362" "Clause (5) together with its proviso in Article 371D (empowering the State Government to modify or annul final orders of the Administrative Tribunal) was struck down as violating the rule of law and Basic Structure, yet remains printed in official bare editions.", note := "Struck down in P. Sambamurthy v. State of Andhra Pradesh, (1987) 1 SCC 362 yet still printed in official bare text." }
theorem f_81d8181391a0_ok : f_81d8181391a0.ok = true := by decide +kernel

/-- Struck down in Kesavananda Bharati v. State of Kerala, (1973) 4 SCC 225; Minerva Mills Ltd. v. Union of India, (1980) 3 SCC 625 yet still printed in official bare text. -/
noncomputable def f_99d37579499c : Fault := { id := "99d37579499c", kind := .heldUnconstitutional, site := ⟨«a31C», "", none⟩, words := "Notwithstanding anything contained in article 13, no law giving effect to the policy of the State towards securing all or any of the principles laid down in Part IV shall be deemed to be void on the ground that it is inconsistent with, or takes away or abridges any of the rights", evidence := .held ⟨«a31C», "", none⟩ "Kesavananda Bharati v. State of Kerala, (1973) 4 SCC 225; Minerva Mills Ltd. v. Union of India, (1980) 3 SCC 625" "The concluding declaration in Article 31C barring judicial review of nexus was struck down in Kesavananda Bharati (1973), and the 42nd Amendment expansion to all Part IV Directive Principles was struck down in Minerva Mills (1980) (reaffirmed by 9-judge bench in Property Owners Association, 2024), yet the expanded text remains printed in official bare editions.", note := "Struck down in Kesavananda Bharati v. State of Kerala, (1973) 4 SCC 225; Minerva Mills Ltd. v. Union of India, (1980) 3 SCC 625 yet still printed in official bare text." }
theorem f_99d37579499c_ok : f_99d37579499c.ok = true := by decide +kernel

/-- Struck down in Union of India v. Rajendra N. Shah, (2021) SCC OnLine SC 474 yet still printed in official bare text. -/
noncomputable def f_0c31593b56d3 : Fault := { id := "0c31593b56d3", kind := .heldUnconstitutional, site := ⟨«a243ZI», "", none⟩, words := "Subject to the provisions of this Part, the Legislature of a State may, by law, make provisions with respect to the incorporation, regulation and winding up of co-operative societies based on the principles of voluntary formation, democratic member-control, member-economic partic", evidence := .held ⟨«a243ZI», "", none⟩ "Union of India v. Rajendra N. Shah, (2021) SCC OnLine SC 474" "Part IXB (Articles 243ZH to 243ZT, inserted by the 97th Amendment Act, 2011) was struck down in part insofar as it applies to State co-operative societies (Entry 32, List II) for want of ratification by half the States under Article 368(2) proviso; survives only for multi-State co-operative societies.", note := "Struck down in Union of India v. Rajendra N. Shah, (2021) SCC OnLine SC 474 yet still printed in official bare text." }
theorem f_0c31593b56d3_ok : f_0c31593b56d3.ok = true := by decide +kernel

noncomputable def allFaults : List Fault := [f_5337a55816a9, f_d1b760d441b9, f_73743af3fa6b, f_52251e53c11f, f_e8f0e6e2eb90, f_a69335742e19, f_1dcd42c77357, f_865e95d94733, f_252bfecbd59a, f_86a2343f0376, f_0336a3ff9c4b, f_ba25b27fa98f, f_728c4e643c54, f_14c85e7a13b9, f_0679b39615a6, f_b5d24e6f3b8b, f_c270699284ad, f_b6739e23c996, f_81d8181391a0, f_99d37579499c, f_0c31593b56d3]
theorem allFaults_length : allFaults.length = 21 := by decide +kernel
theorem allFaults_ok : allFaults.all Fault.ok = true := by
  simp only [allFaults, List.all_cons, List.all_nil, Bool.and_true, f_5337a55816a9_ok, f_d1b760d441b9_ok, f_73743af3fa6b_ok, f_52251e53c11f_ok, f_e8f0e6e2eb90_ok, f_a69335742e19_ok, f_1dcd42c77357_ok, f_865e95d94733_ok, f_252bfecbd59a_ok, f_86a2343f0376_ok, f_0336a3ff9c4b_ok, f_ba25b27fa98f_ok, f_728c4e643c54_ok, f_14c85e7a13b9_ok, f_0679b39615a6_ok, f_b5d24e6f3b8b_ok, f_c270699284ad_ok, f_b6739e23c996_ok, f_81d8181391a0_ok, f_99d37579499c_ok, f_0c31593b56d3_ok]

theorem allFaults_current : allFaults.all (fun f => f.kind.current) = true := by decide +kernel

end IndianLaw.Const.Faults
