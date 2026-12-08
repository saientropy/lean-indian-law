import IndianLaw.Kernel.Fault
import IndianLaw.Regulators.StateGst.Idx.I0
import IndianLaw.Regulators.StateGst.Idx.I11

/-! Fault proof shard `IndianLaw.Faults.Regulators.DanglingRef.F57` (2 `danglingRef` fault(s)). -/

namespace IndianLaw.Faults.Regulators.DanglingRef.F57
open IndianLaw

/-- /in/reg/state-gst/REG_TRIB_APTEL_004petro2/s43: Cites "sub-section (7)", but this section only has sub-sections (1)–(3). -/
noncomputable def f_cd97fd84bf08 : Fault := { id := "cd97fd84bf08", kind := .danglingRef, site := ⟨IndianLaw.Regulators.StateGst.Idx.REG_TRIB_APTEL_004petro2.s_43, "", none⟩, words := "sub-section (7)", evidence := .missing IndianLaw.Regulators.StateGst.Idx.REG_TRIB_APTEL_004petro2.s_43 "7", note := "Cites \"sub-section (7)\", but this section only has sub-sections (1)–(3)." }
/-- /in/reg/state-gst/REG_TRIB_GST_AAR_puducherrysgst/s37: Cites "sub-section (4)", but this section only has sub-sections (1)–(3). -/
noncomputable def f_23fcb2c2b2ae : Fault := { id := "23fcb2c2b2ae", kind := .danglingRef, site := ⟨IndianLaw.Regulators.StateGst.Idx.REG_TRIB_GST_AAR_puducherrysgst.s_37, "", none⟩, words := "sub-section (4)", evidence := .missing IndianLaw.Regulators.StateGst.Idx.REG_TRIB_GST_AAR_puducherrysgst.s_37 "4", note := "Cites \"sub-section (4)\", but this section only has sub-sections (1)–(3)." }

theorem ok0 : [f_cd97fd84bf08, f_23fcb2c2b2ae].all Fault.ok = true := by decide +kernel
noncomputable def all : List Fault := [f_cd97fd84bf08, f_23fcb2c2b2ae]
theorem current : all.all (fun f => f.kind.current) = true := by decide +kernel
theorem proved : [f_cd97fd84bf08, f_23fcb2c2b2ae].all (fun f => f.evidence.proves) = true := by decide +kernel

end IndianLaw.Faults.Regulators.DanglingRef.F57
