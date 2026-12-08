import IndianLaw.Kernel.Fault
import States.KA.Idx.I5

/-! Fault proof shard `States.Faults.Expired.F0` (1 `expired` fault(s)). -/

namespace States.Faults.Expired.F0
open IndianLaw

/-- /in/state/karnataka/IND_state_7740/s66: Live mandatory statutory deadline "31st day of December 1974" has long expired (year 1974). -/
noncomputable def f_d5da11111e1f : Fault := { id := "d5da11111e1f", kind := .expired, site := ⟨States.KA.Idx.IND_state_7740.s_66, "", none⟩, words := "but not having any irrigation facilities from a source of water belonging to the State Government, shall on or before the 31st day of December 1974][2] ; - (b) every person who acquires land in excess of the extent specified in clause (a) in any", evidence := .reading "but not having any irrigation facilities from a source of water belonging to the State Government, shall on or before the 31st day of December 1974][2] ; - (b) every person who acquires land in excess of the extent specified in clause (a) in any" "Live mandatory statutory deadline \"31st day of December 1974\" has long expired (year 1974).", note := "Live mandatory statutory deadline \"31st day of December 1974\" has long expired (year 1974)." }

theorem ok0 : [f_d5da11111e1f].all Fault.ok = true := by decide +kernel
noncomputable def all : List Fault := [f_d5da11111e1f]
theorem current : all.all (fun f => f.kind.current) = true := by decide +kernel

end States.Faults.Expired.F0
