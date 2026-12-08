import IndianLaw.Kernel.Fault
import IndianLaw.Regulators.LawCommission.S11
import IndianLaw.Regulators.Sebi.S8
import IndianLaw.Regulators.Trai.S7

/-! Fault proof shard `IndianLaw.Faults.Regulators.FigureSlip.F0` (3 `figureSlip` fault(s)). -/

namespace IndianLaw.Faults.Regulators.FigureSlip.F0
open IndianLaw

/-- /in/reg/law-commission/REG_LAW_COMMISSION_2023060174/s3: Words-vs-numerals mismatch: words "Fifty Thousand" (50,000) disagree with numeral "50,0001" (500,001). -/
noncomputable def f_b88c384d41dc : Fault := { id := "b88c384d41dc", kind := .figureSlip, site := ⟨IndianLaw.Regulators.LawCommission.S11.REG_LAW_COMMISSION_2023060174_s_3, "", none⟩, words := "Rs.50,0001 (Rupees Fifty Thousand only)", evidence := .reading "Rs.50,0001 (Rupees Fifty Thousand only)" "Words-vs-numerals mismatch: words \"Fifty Thousand\" (50,000) disagree with numeral \"50,0001\" (500,001).", note := "Words-vs-numerals mismatch: words \"Fifty Thousand\" (50,000) disagree with numeral \"50,0001\" (500,001)." }
/-- /in/reg/sebi/REG_SEBI_sebiregulations38840securitiesandexchang/s3: Words-vs-numerals mismatch: words "ten" (10) disagree with numeral "300" (300). -/
noncomputable def f_e69b61f7c12c : Fault := { id := "e69b61f7c12c", kind := .figureSlip, site := ⟨IndianLaw.Regulators.Sebi.S8.REG_SEBI_sebiregulations38840securitiesandexchang_s_3, "", none⟩, words := "ten months (300 days)", evidence := .reading "ten months (300 days)" "Words-vs-numerals mismatch: words \"ten\" (10) disagree with numeral \"300\" (300).", note := "Words-vs-numerals mismatch: words \"ten\" (10) disagree with numeral \"300\" (300)." }
/-- /in/reg/trai/REG_TRAI_directiontatasky17012020/s6: Words-vs-numerals mismatch: words "one" (1) disagree with numeral "21" (21). -/
noncomputable def f_96654cd7fcc1 : Fault := { id := "96654cd7fcc1", kind := .figureSlip, site := ⟨IndianLaw.Regulators.Trai.S7.REG_TRAI_directiontatasky17012020_s_6, "", none⟩, words := "one (21) days", evidence := .reading "one (21) days" "Words-vs-numerals mismatch: words \"one\" (1) disagree with numeral \"21\" (21).", note := "Words-vs-numerals mismatch: words \"one\" (1) disagree with numeral \"21\" (21)." }

theorem ok0 : [f_b88c384d41dc, f_e69b61f7c12c, f_96654cd7fcc1].all Fault.ok = true := by decide +kernel
noncomputable def all : List Fault := [f_b88c384d41dc, f_e69b61f7c12c, f_96654cd7fcc1]
theorem current : all.all (fun f => f.kind.current) = true := by decide +kernel

end IndianLaw.Faults.Regulators.FigureSlip.F0
