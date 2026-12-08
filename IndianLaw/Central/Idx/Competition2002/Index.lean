import IndianLaw.Central.Idx.Competition2002.S0

/-! Complete kernel-verified section Index for The Competition Act, 2002 (IND_central_2010, 56 sections across 1 shard(s)). -/

namespace IndianLaw.Central.Idx.Competition2002
open IndianLaw

noncomputable def index : Index := ⟨false, "/in/central/IND_central_2010/s", [S0.part], by decide +kernel⟩

end IndianLaw.Central.Idx.Competition2002
