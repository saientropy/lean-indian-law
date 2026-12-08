import IndianLaw.Central.Idx.Act2385.S0
import IndianLaw.Central.Idx.Act2385.S1

/-! Complete kernel-verified section Index for The Indian Succession Act, 1925 (IND_central_2385, 390 sections across 2 shard(s)). -/

namespace IndianLaw.Central.Idx.Act2385
open IndianLaw

noncomputable def index : Index := ⟨false, "/in/central/IND_central_2385/s", [S0.part, S1.part], by decide +kernel⟩

end IndianLaw.Central.Idx.Act2385
