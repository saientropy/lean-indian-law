import IndianLaw.Kernel.Fault
import IndianLaw.Central.Idx.Act1929.S0
import IndianLaw.Central.Idx.Companies2013.S1
import IndianLaw.Regulators.Mca.Idx.I3
import IndianLaw.Regulators.Trai.S4

/-! Fault proof shard `IndianLaw.Faults.Regulators.ConflictingDefinition.F0` (2 `conflictingDefinition` fault(s)). -/

namespace IndianLaw.Faults.Regulators.ConflictingDefinition.F0
open IndianLaw

/-- /in/reg/trai/REG_TRAI_crtcpr28032025/s2/m: Regulator term "service provider" (TRAI) diverges from parent Central Act (The Telecom Regulatory Authority of India Act, 1997 s.2) exhaustive definition (ov -/
noncomputable def f_6cf75266c2a8 : Fault := { id := "6cf75266c2a8", kind := .conflictingDefinition, site := ⟨IndianLaw.Regulators.Trai.S4.REG_TRAI_crtcpr28032025_s_2, "m", some 20⟩, words := "\"service provider\" means a licensee to whom these regulations apply; -", evidence := .overlap ⟨IndianLaw.Central.Idx.Act1929.S0.«s2», "1/j", some 10⟩ "service provider" "Regulator term \"service provider\" (TRAI) diverges from parent Central Act (The Telecom Regulatory Authority of India Act, 1997 s.2) exhaustive definition (overlap 0.14).", note := "Regulator term \"service provider\" (TRAI) diverges from parent Central Act (The Telecom Regulatory Authority of India Act, 1997 s.2) exhaustive definition (overlap 0.14)." }
/-- /in/reg/mca/REG_MCA_mcanotifications14122gsr716e/s2/9: Regulator term "certified" (MCA) diverges from parent Central Act (The Companies Act, 2013 s.386) exhaustive definition (overlap 0.10). -/
noncomputable def f_c15b5803dd8f : Fault := { id := "c15b5803dd8f", kind := .conflictingDefinition, site := ⟨IndianLaw.Regulators.Mca.Idx.REG_MCA_mcanotifications14122gsr716e.s_2, "9", some 25⟩, words := "\"certified\" means in relation to a copy of a document as hereunder;- -", evidence := .overlap ⟨IndianLaw.Central.Idx.Companies2013.S1.«s386», "a", some 0⟩ "certified" "Regulator term \"certified\" (MCA) diverges from parent Central Act (The Companies Act, 2013 s.386) exhaustive definition (overlap 0.10).", note := "Regulator term \"certified\" (MCA) diverges from parent Central Act (The Companies Act, 2013 s.386) exhaustive definition (overlap 0.10)." }

theorem ok0 : [f_6cf75266c2a8, f_c15b5803dd8f].all Fault.ok = true := by decide +kernel
noncomputable def all : List Fault := [f_6cf75266c2a8, f_c15b5803dd8f]
theorem current : all.all (fun f => f.kind.current) = true := by decide +kernel

end IndianLaw.Faults.Regulators.ConflictingDefinition.F0
