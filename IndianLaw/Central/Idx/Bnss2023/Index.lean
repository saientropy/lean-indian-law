import IndianLaw.Central.Idx.Bnss2023.S0
import IndianLaw.Central.Idx.Bnss2023.S1
import IndianLaw.Central.Idx.Bnss2023.S2

/-! Complete kernel-verified section Index for The Bharatiya Nagarik Suraksha Sanhita, 2023 (IND_central_20099, 526 sections across 3 shard(s)). -/

namespace IndianLaw.Central.Idx.Bnss2023
open IndianLaw

noncomputable def index : Index := ⟨false, "/in/central/IND_central_20099/s", [S0.part, S1.part, S2.part], by decide +kernel⟩

end IndianLaw.Central.Idx.Bnss2023
