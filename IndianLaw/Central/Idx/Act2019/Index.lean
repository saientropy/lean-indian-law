import IndianLaw.Central.Idx.Act2019.S0

/-! Complete kernel-verified section Index for The University of Allahabad Act, 2005 (IND_central_2019, 42 sections across 1 shard(s)). -/

namespace IndianLaw.Central.Idx.Act2019
open IndianLaw

noncomputable def index : Index := ⟨false, "/in/central/IND_central_2019/s", [S0.part], by decide +kernel⟩

end IndianLaw.Central.Idx.Act2019
