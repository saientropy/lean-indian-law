import IndianLaw.Central.Idx.Ibc2016.S0
import IndianLaw.Central.Idx.Ibc2016.S1

/-! Complete kernel-verified section Index for The Insolvency and Bankruptcy Code, 2016. (IND_central_2154, 268 sections across 2 shard(s)). -/

namespace IndianLaw.Central.Idx.Ibc2016
open IndianLaw

noncomputable def index : Index := ⟨false, "/in/central/IND_central_2154/s", [S0.part, S1.part], by decide +kernel⟩

end IndianLaw.Central.Idx.Ibc2016
