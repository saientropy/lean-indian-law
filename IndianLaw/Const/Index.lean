import IndianLaw.Const.P0
import IndianLaw.Const.P1
import IndianLaw.Const.P2
import IndianLaw.Const.P3
import IndianLaw.Const.Schedules

/-! Complete kernel-verified Indices for all 506 Articles and all 12 Schedules of the Constitution of India. -/

namespace IndianLaw.Const.Idx
open IndianLaw

noncomputable def index : Index := ⟨false, "/in/const/art", [IndianLaw.Const.P0.index, IndianLaw.Const.P1.index, IndianLaw.Const.P2.index, IndianLaw.Const.P3.index], by decide +kernel⟩

noncomputable def scheduleIndex : Index := ⟨false, "/in/const/sch", [IndianLaw.Const.Schedules.indexPart], by decide +kernel⟩

end IndianLaw.Const.Idx
