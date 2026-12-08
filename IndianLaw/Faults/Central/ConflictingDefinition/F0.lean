import IndianLaw.Kernel.Fault
import IndianLaw.Central.Idx.IncomeTax1961.S1
import IndianLaw.Central.Idx.IncomeTax1961.S2
import IndianLaw.Central.S22
import IndianLaw.Central.S25

/-! Fault proof shard `IndianLaw.Faults.Central.ConflictingDefinition.F0` (4 `conflictingDefinition` fault(s)). -/

namespace IndianLaw.Faults.Central.ConflictingDefinition.F0
open IndianLaw

/-- /in/central/IND_central_2435/s70/4/b: Term "unabsorbed depreciation" given incompatible exhaustive "means" definitions in overlapping scopes: s.70 (act) vs s.72AA (unknown) (token overlap 0.18). -/
noncomputable def f_cc8d1737e4a9 : Fault := { id := "cc8d1737e4a9", kind := .conflictingDefinition, site := ⟨IndianLaw.Central.Idx.IncomeTax1961.S1.«s70», "4/b", some 13⟩, words := "\"unabsorbed depreciation\" means so much of the allowance for depreciation of the predecessor firm or the proprietary concern or the private company or unlisted public company before conversion into limited liability partnership or the amalgamating company or the demerged", evidence := .overlap ⟨IndianLaw.Central.Idx.IncomeTax1961.S2.«s72AA», "i/iv", some 3⟩ "unabsorbed depreciation" "Term \"unabsorbed depreciation\" given incompatible exhaustive \"means\" definitions in overlapping scopes: s.70 (act) vs s.72AA (unknown) (token overlap 0.18).", note := "Term \"unabsorbed depreciation\" given incompatible exhaustive \"means\" definitions in overlapping scopes: s.70 (act) vs s.72AA (unknown) (token overlap 0.18)." }
/-- /in/central/IND_central_2435/s70/4/b: Term "unabsorbed depreciation" given incompatible exhaustive "means" definitions in overlapping scopes: s.70 (act) vs s.72AB (unknown) (token overlap 0.16). -/
noncomputable def f_737ce41e7682 : Fault := { id := "737ce41e7682", kind := .conflictingDefinition, site := ⟨IndianLaw.Central.Idx.IncomeTax1961.S1.«s70», "4/b", some 13⟩, words := "\"unabsorbed depreciation\" means so much of the allowance for depreciation of the predecessor firm or the proprietary concern or the private company or unlisted public company before conversion into limited liability partnership or the amalgamating company or the demerged", evidence := .overlap ⟨IndianLaw.Central.Idx.IncomeTax1961.S2.«s72AB», "2/b", some 5⟩ "unabsorbed depreciation" "Term \"unabsorbed depreciation\" given incompatible exhaustive \"means\" definitions in overlapping scopes: s.70 (act) vs s.72AB (unknown) (token overlap 0.16).", note := "Term \"unabsorbed depreciation\" given incompatible exhaustive \"means\" definitions in overlapping scopes: s.70 (act) vs s.72AB (unknown) (token overlap 0.16)." }
/-- /in/central/IND_central_1531/s151/a: Term "holding" given incompatible exhaustive "means" definitions in overlapping scopes: s.151 (chapter) vs s.2 (act) (token overlap 0.10). -/
noncomputable def f_a994c352f3c3 : Fault := { id := "a994c352f3c3", kind := .conflictingDefinition, site := ⟨IndianLaw.Central.S22.«IND_central_1531__s151», "a", some 0⟩, words := "\"holding\" means the aggregate area of land held by a person as a landowner; -", evidence := .overlap ⟨IndianLaw.Central.S22.«IND_central_1531__s2», "k", some 10⟩ "holding" "Term \"holding\" given incompatible exhaustive \"means\" definitions in overlapping scopes: s.151 (chapter) vs s.2 (act) (token overlap 0.10).", note := "Term \"holding\" given incompatible exhaustive \"means\" definitions in overlapping scopes: s.151 (chapter) vs s.2 (act) (token overlap 0.10)." }
/-- /in/central/IND_central_1564/s179/a: Term "holding" given incompatible exhaustive "means" definitions in overlapping scopes: s.179 (chapter) vs s.2 (act) (token overlap 0.10). -/
noncomputable def f_3af0f2188c63 : Fault := { id := "3af0f2188c63", kind := .conflictingDefinition, site := ⟨IndianLaw.Central.S25.«IND_central_1564__s179», "a", some 0⟩, words := "\"holding\" means the aggregate area of land held by a person as a raiyat; -", evidence := .overlap ⟨IndianLaw.Central.S25.«IND_central_1564__s2», "j", some 9⟩ "holding" "Term \"holding\" given incompatible exhaustive \"means\" definitions in overlapping scopes: s.179 (chapter) vs s.2 (act) (token overlap 0.10).", note := "Term \"holding\" given incompatible exhaustive \"means\" definitions in overlapping scopes: s.179 (chapter) vs s.2 (act) (token overlap 0.10)." }

theorem ok0 : [f_cc8d1737e4a9, f_737ce41e7682, f_a994c352f3c3, f_3af0f2188c63].all Fault.ok = true := by decide +kernel
noncomputable def all : List Fault := [f_cc8d1737e4a9, f_737ce41e7682, f_a994c352f3c3, f_3af0f2188c63]
theorem current : all.all (fun f => f.kind.current) = true := by decide +kernel

end IndianLaw.Faults.Central.ConflictingDefinition.F0
