import IndianLaw.Kernel.Fault
import States.AR.Idx.I0
import States.KA.Idx.I16
import States.KA.S2
import States.MZ.S0

/-! Fault proof shard `States.Faults.FigureSlip.F0` (5 `figureSlip` fault(s)). -/

namespace States.Faults.FigureSlip.F0
open IndianLaw

/-- /in/state/arunachal-pradesh/IND_state_11346/s16: Words-vs-numerals mismatch: words "two" (2) disagree with numeral "60" (60). -/
noncomputable def f_1332a0363a8b : Fault := { id := "1332a0363a8b", kind := .figureSlip, site := ⟨States.AR.Idx.IND_state_11346.s_16, "", none⟩, words := "two months (60)", evidence := .reading "two months (60)" "Words-vs-numerals mismatch: words \"two\" (2) disagree with numeral \"60\" (60).", note := "Words-vs-numerals mismatch: words \"two\" (2) disagree with numeral \"60\" (60)." }
/-- /in/state/karnataka/IND_state_8129/s321: Words-vs-numerals mismatch: words "twenty five" (25) disagree with numeral "3" (3). -/
noncomputable def f_8b5bff483706 : Fault := { id := "8b5bff483706", kind := .figureSlip, site := ⟨States.KA.Idx.IND_state_8129.s_321, "", none⟩, words := "twenty five percent. (3)", evidence := .reading "twenty five percent. (3)" "Words-vs-numerals mismatch: words \"twenty five\" (25) disagree with numeral \"3\" (3).", note := "Words-vs-numerals mismatch: words \"twenty five\" (25) disagree with numeral \"3\" (3)." }
/-- /in/state/karnataka/IND_state_17244/s144: Words-vs-numerals mismatch: words "five" (5) disagree with numeral "3" (3). -/
noncomputable def f_2390bfbb3410 : Fault := { id := "2390bfbb3410", kind := .figureSlip, site := ⟨States.KA.S2.IND_state_17244_s_144, "", none⟩, words := "five percent. (3)", evidence := .reading "five percent. (3)" "Words-vs-numerals mismatch: words \"five\" (5) disagree with numeral \"3\" (3).", note := "Words-vs-numerals mismatch: words \"five\" (5) disagree with numeral \"3\" (3)." }
/-- /in/state/mizoram/IND_state_13818/s3: Words-vs-numerals mismatch: words "Eight" (8) disagree with numeral "3" (3). -/
noncomputable def f_9d6f2f4a6cba : Fault := { id := "9d6f2f4a6cba", kind := .figureSlip, site := ⟨States.MZ.S0.IND_state_13818_s_3, "", none⟩, words := "Eight rupees (3)", evidence := .reading "Eight rupees (3)" "Words-vs-numerals mismatch: words \"Eight\" (8) disagree with numeral \"3\" (3).", note := "Words-vs-numerals mismatch: words \"Eight\" (8) disagree with numeral \"3\" (3)." }
/-- /in/state/mizoram/IND_state_13818/s3: Words-vs-numerals mismatch: words "Seven" (7) disagree with numeral "4" (4). -/
noncomputable def f_a3c080e71d89 : Fault := { id := "a3c080e71d89", kind := .figureSlip, site := ⟨States.MZ.S0.IND_state_13818_s_3, "", none⟩, words := "Seven rupees (4)", evidence := .reading "Seven rupees (4)" "Words-vs-numerals mismatch: words \"Seven\" (7) disagree with numeral \"4\" (4).", note := "Words-vs-numerals mismatch: words \"Seven\" (7) disagree with numeral \"4\" (4)." }

theorem ok0 : [f_1332a0363a8b, f_8b5bff483706, f_2390bfbb3410, f_9d6f2f4a6cba, f_a3c080e71d89].all Fault.ok = true := by decide +kernel
noncomputable def all : List Fault := [f_1332a0363a8b, f_8b5bff483706, f_2390bfbb3410, f_9d6f2f4a6cba, f_a3c080e71d89]
theorem current : all.all (fun f => f.kind.current) = true := by decide +kernel

end States.Faults.FigureSlip.F0
