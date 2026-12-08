import IndianLaw.Central.Idx.Ipc1860.S0
import IndianLaw.Central.Idx.Ipc1860.S1
import IndianLaw.Central.Idx.Ipc1860.S2

/-! Complete kernel-verified section Index for The Indian Penal Code, 45 of 1860 (Rep., Act 45 of 2023) (IND_REP_659_1860, 533 sections across 3 shard(s)). -/

namespace IndianLaw.Central.Idx.Ipc1860
open IndianLaw

noncomputable def index : Index := ⟨false, "/in/central/IND_REP_659_1860/s", [S0.part, S1.part, S2.part], by decide +kernel⟩

end IndianLaw.Central.Idx.Ipc1860
