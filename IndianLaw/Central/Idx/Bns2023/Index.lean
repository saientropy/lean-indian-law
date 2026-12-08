import IndianLaw.Central.Idx.Bns2023.S0
import IndianLaw.Central.Idx.Bns2023.S1

/-! Complete kernel-verified section Index for The Bharatiya Nyaya Sanhita, 2023 (IND_central_20062, 351 sections across 2 shard(s)). -/

namespace IndianLaw.Central.Idx.Bns2023
open IndianLaw

noncomputable def index : Index := ⟨false, "/in/central/IND_central_20062/s", [S0.part, S1.part], by decide +kernel⟩

end IndianLaw.Central.Idx.Bns2023
