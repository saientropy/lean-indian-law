import IndianLaw.Central.Idx.Act2018.S0

/-! Complete kernel-verified section Index for The State Financial Corporations Act, 1951 (IND_central_2018, 50 sections across 1 shard(s)). -/

namespace IndianLaw.Central.Idx.Act2018
open IndianLaw

noncomputable def index : Index := ⟨false, "/in/central/IND_central_2018/s", [S0.part], by decide +kernel⟩

end IndianLaw.Central.Idx.Act2018
