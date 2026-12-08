import IndianLaw.Kernel.Fault
import States.AS.Idx.I0
import States.CH.S10
import States.KL.Idx.I6
import States.MH.Idx.I1
import States.MH.Idx.I10
import States.MH.Idx.I5
import States.MH.S10
import States.ML.S3
import States.MP.S6
import States.PB.S4
import States.PY.S1
import States.WB.Idx.I0
import States.WB.S1
import States.WB.S6
import States.WB.S7

/-! Fault proof shard `States.Faults.DanglingRef.F78` (20 `danglingRef` fault(s)). -/

namespace States.Faults.DanglingRef.F78
open IndianLaw

/-- /in/state/assam/IND_state_14778/s26: Cites "sub-section (5)", but this section only has sub-sections (1)–(3). -/
noncomputable def f_da7d3fa199c9 : Fault := { id := "da7d3fa199c9", kind := .danglingRef, site := ⟨States.AS.Idx.IND_state_14778.s_26, "", none⟩, words := "sub-section (5)", evidence := .missing States.AS.Idx.IND_state_14778.s_26 "5", note := "Cites \"sub-section (5)\", but this section only has sub-sections (1)–(3)." }
/-- /in/state/assam/IND_state_14778/s6: Cites "sub-section (5)", but this section only has sub-sections (1)–(3). -/
noncomputable def f_70ebafd9dd7b : Fault := { id := "70ebafd9dd7b", kind := .danglingRef, site := ⟨States.AS.Idx.IND_state_14778.s_6, "", none⟩, words := "sub-section (5)", evidence := .missing States.AS.Idx.IND_state_14778.s_6 "5", note := "Cites \"sub-section (5)\", but this section only has sub-sections (1)–(3)." }
/-- /in/state/assam/IND_state_3076/s26: Cites "sub-section (5)", but this section only has sub-sections (1)–(3). -/
noncomputable def f_dc74b8a91db1 : Fault := { id := "dc74b8a91db1", kind := .danglingRef, site := ⟨States.AS.Idx.IND_state_3076.s_26, "", none⟩, words := "sub-section (5)", evidence := .missing States.AS.Idx.IND_state_3076.s_26 "5", note := "Cites \"sub-section (5)\", but this section only has sub-sections (1)–(3)." }
/-- /in/state/chandigarh/IND_state_21815/s7: Cites "sub-section (7)", but this section only has sub-sections (1)–(5). -/
noncomputable def f_21000bc6ab6e : Fault := { id := "21000bc6ab6e", kind := .danglingRef, site := ⟨States.CH.S10.IND_state_21815_s_7, "", none⟩, words := "sub-section (7)", evidence := .missing States.CH.S10.IND_state_21815_s_7 "7", note := "Cites \"sub-section (7)\", but this section only has sub-sections (1)–(5)." }
/-- /in/state/kerala/IND_state_17250/s61: Cites "sub-section (30)", but this section only has sub-sections (1)–(4). -/
noncomputable def f_6756a57db371 : Fault := { id := "6756a57db371", kind := .danglingRef, site := ⟨States.KL.Idx.IND_state_17250.s_61, "", none⟩, words := "sub-section (30)", evidence := .missing States.KL.Idx.IND_state_17250.s_61 "30", note := "Cites \"sub-section (30)\", but this section only has sub-sections (1)–(4)." }
/-- /in/state/maharashtra/IND_state_16067/s14: Cites "sub-section (8)", but this section only has sub-sections (1)–(7). -/
noncomputable def f_80b8735c5259 : Fault := { id := "80b8735c5259", kind := .danglingRef, site := ⟨States.MH.Idx.IND_state_16067.s_14, "", none⟩, words := "sub-section (8)", evidence := .missing States.MH.Idx.IND_state_16067.s_14 "8", note := "Cites \"sub-section (8)\", but this section only has sub-sections (1)–(7)." }
/-- /in/state/maharashtra/IND_state_20548/s24: Cites "sub-section (6)", but this section only has sub-sections (1)–(2). -/
noncomputable def f_d3ff190660a8 : Fault := { id := "d3ff190660a8", kind := .danglingRef, site := ⟨States.MH.Idx.IND_state_20548.s_24, "", none⟩, words := "sub-section (6)", evidence := .missing States.MH.Idx.IND_state_20548.s_24 "6", note := "Cites \"sub-section (6)\", but this section only has sub-sections (1)–(2)." }
/-- /in/state/maharashtra/IND_state_20997/s13: Cites "sub-section (3)", but this section only has sub-sections (1)–(2). -/
noncomputable def f_32679ad9ecd1 : Fault := { id := "32679ad9ecd1", kind := .danglingRef, site := ⟨States.MH.Idx.IND_state_20997.s_13, "", none⟩, words := "sub-section (3)", evidence := .missing States.MH.Idx.IND_state_20997.s_13 "3", note := "Cites \"sub-section (3)\", but this section only has sub-sections (1)–(2)." }
/-- /in/state/maharashtra/IND_state_19820/s33: Cites "Sub-section (7)", but this section only has sub-sections (1)–(5). -/
noncomputable def f_a880e75c3936 : Fault := { id := "a880e75c3936", kind := .danglingRef, site := ⟨States.MH.Idx.IND_state_19820.s_33, "", none⟩, words := "Sub-section (7)", evidence := .missing States.MH.Idx.IND_state_19820.s_33 "7", note := "Cites \"Sub-section (7)\", but this section only has sub-sections (1)–(5)." }
/-- /in/state/maharashtra/IND_state_17296/s7: Cites "sub-section (3)", but this section only has sub-sections (1)–(2). -/
noncomputable def f_6e91d6fc62fc : Fault := { id := "6e91d6fc62fc", kind := .danglingRef, site := ⟨States.MH.S10.IND_state_17296_s_7, "", none⟩, words := "sub-section (3)", evidence := .missing States.MH.S10.IND_state_17296_s_7 "3", note := "Cites \"sub-section (3)\", but this section only has sub-sections (1)–(2)." }
/-- /in/state/meghalaya/IND_state_17756/s32: Cites "sub-section (11)", but this section only has sub-sections (1)–(5). -/
noncomputable def f_3042fd77ae9e : Fault := { id := "3042fd77ae9e", kind := .danglingRef, site := ⟨States.ML.S3.IND_state_17756_s_32, "", none⟩, words := "sub-section (11)", evidence := .missing States.ML.S3.IND_state_17756_s_32 "11", note := "Cites \"sub-section (11)\", but this section only has sub-sections (1)–(5)." }
/-- /in/state/madhya-pradesh/IND_state_4291/s206: Cites "sub-section (3)", but this section only has sub-sections (1)–(2). -/
noncomputable def f_b1025c0fa504 : Fault := { id := "b1025c0fa504", kind := .danglingRef, site := ⟨States.MP.S6.IND_state_4291_s_206, "", none⟩, words := "sub-section (3)", evidence := .missing States.MP.S6.IND_state_4291_s_206 "3", note := "Cites \"sub-section (3)\", but this section only has sub-sections (1)–(2)." }
/-- /in/state/punjab/IND_state_21750/s32: Cites "sub-section (7)", but this section only has sub-sections (1)–(5). -/
noncomputable def f_9c15d5e09733 : Fault := { id := "9c15d5e09733", kind := .danglingRef, site := ⟨States.PB.S4.IND_state_21750_s_32, "", none⟩, words := "sub-section (7)", evidence := .missing States.PB.S4.IND_state_21750_s_32 "7", note := "Cites \"sub-section (7)\", but this section only has sub-sections (1)–(5)." }
/-- /in/state/puducherry/IND_state_6536/s7: Cites "sub-section (4)", but this section only has sub-sections (1)–(3). -/
noncomputable def f_aa85b0d2e265 : Fault := { id := "aa85b0d2e265", kind := .danglingRef, site := ⟨States.PY.S1.IND_state_6536_s_7, "", none⟩, words := "sub-section (4)", evidence := .missing States.PY.S1.IND_state_6536_s_7 "4", note := "Cites \"sub-section (4)\", but this section only has sub-sections (1)–(3)." }
/-- /in/state/west-bengal/IND_state_14330/s36: Cites "sub-section (4)", but this section only has sub-sections (1)–(3). -/
noncomputable def f_463ce6103bc9 : Fault := { id := "463ce6103bc9", kind := .danglingRef, site := ⟨States.WB.Idx.IND_state_14330.s_36, "", none⟩, words := "sub-section (4)", evidence := .missing States.WB.Idx.IND_state_14330.s_36 "4", note := "Cites \"sub-section (4)\", but this section only has sub-sections (1)–(3)." }
/-- /in/state/west-bengal/IND_state_14330/s6: Cites "sub-section (4)", but this section only has sub-sections (1)–(3). -/
noncomputable def f_75372ecc08f5 : Fault := { id := "75372ecc08f5", kind := .danglingRef, site := ⟨States.WB.Idx.IND_state_14330.s_6, "", none⟩, words := "sub-section (4)", evidence := .missing States.WB.Idx.IND_state_14330.s_6 "4", note := "Cites \"sub-section (4)\", but this section only has sub-sections (1)–(3)." }
/-- /in/state/west-bengal/IND_state_14208/s115: Cites "sub-section (6)", but this section only has sub-sections (1)–(5). -/
noncomputable def f_76286ee68e89 : Fault := { id := "76286ee68e89", kind := .danglingRef, site := ⟨States.WB.S1.IND_state_14208_s_115, "", none⟩, words := "sub-section (6)", evidence := .missing States.WB.S1.IND_state_14208_s_115 "6", note := "Cites \"sub-section (6)\", but this section only has sub-sections (1)–(5)." }
/-- /in/state/west-bengal/IND_state_14362/s23: Cites "sub-section (4)", but this section only has sub-sections (1)–(3). -/
noncomputable def f_254e9a853e5a : Fault := { id := "254e9a853e5a", kind := .danglingRef, site := ⟨States.WB.S6.IND_state_14362_s_23, "", none⟩, words := "sub-section (4)", evidence := .missing States.WB.S6.IND_state_14362_s_23 "4", note := "Cites \"sub-section (4)\", but this section only has sub-sections (1)–(3)." }
/-- /in/state/west-bengal/IND_state_14362/s23: Cites "sub-section (7)", but this section only has sub-sections (1)–(3). -/
noncomputable def f_6db86af44032 : Fault := { id := "6db86af44032", kind := .danglingRef, site := ⟨States.WB.S6.IND_state_14362_s_23, "", none⟩, words := "sub-section (7)", evidence := .missing States.WB.S6.IND_state_14362_s_23 "7", note := "Cites \"sub-section (7)\", but this section only has sub-sections (1)–(3)." }
/-- /in/state/west-bengal/IND_state_14398/s32: Cites "sub-section (4)", but this section only has sub-sections (1)–(3). -/
noncomputable def f_ebbaacfd8da0 : Fault := { id := "ebbaacfd8da0", kind := .danglingRef, site := ⟨States.WB.S7.IND_state_14398_s_32, "", none⟩, words := "sub-section (4)", evidence := .missing States.WB.S7.IND_state_14398_s_32 "4", note := "Cites \"sub-section (4)\", but this section only has sub-sections (1)–(3)." }

theorem ok0 : [f_da7d3fa199c9, f_70ebafd9dd7b, f_dc74b8a91db1, f_21000bc6ab6e, f_6756a57db371, f_80b8735c5259, f_d3ff190660a8, f_32679ad9ecd1, f_a880e75c3936, f_6e91d6fc62fc].all Fault.ok = true := by decide +kernel
theorem ok1 : [f_3042fd77ae9e, f_b1025c0fa504, f_9c15d5e09733, f_aa85b0d2e265, f_463ce6103bc9, f_75372ecc08f5, f_76286ee68e89, f_254e9a853e5a, f_6db86af44032, f_ebbaacfd8da0].all Fault.ok = true := by decide +kernel
noncomputable def all : List Fault := [f_da7d3fa199c9, f_70ebafd9dd7b, f_dc74b8a91db1, f_21000bc6ab6e, f_6756a57db371, f_80b8735c5259, f_d3ff190660a8, f_32679ad9ecd1, f_a880e75c3936, f_6e91d6fc62fc, f_3042fd77ae9e, f_b1025c0fa504, f_9c15d5e09733, f_aa85b0d2e265, f_463ce6103bc9, f_75372ecc08f5, f_76286ee68e89, f_254e9a853e5a, f_6db86af44032, f_ebbaacfd8da0]
theorem current : all.all (fun f => f.kind.current) = true := by decide +kernel
theorem proved : [f_da7d3fa199c9, f_70ebafd9dd7b, f_dc74b8a91db1, f_21000bc6ab6e, f_6756a57db371, f_80b8735c5259, f_d3ff190660a8, f_32679ad9ecd1, f_a880e75c3936, f_6e91d6fc62fc, f_3042fd77ae9e, f_b1025c0fa504, f_9c15d5e09733, f_aa85b0d2e265, f_463ce6103bc9, f_75372ecc08f5, f_76286ee68e89, f_254e9a853e5a, f_6db86af44032, f_ebbaacfd8da0].all (fun f => f.evidence.proves) = true := by decide +kernel

end States.Faults.DanglingRef.F78
