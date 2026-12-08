import IndianLaw.Central.Idx.Sebi1992.S0

/-! Complete kernel-verified section Index for The Securities and Exchange Board of India Act, 1992 (IND_central_1890, 66 sections across 1 shard(s)). -/

namespace IndianLaw.Central.Idx.Sebi1992
open IndianLaw

noncomputable def index : Index := ⟨false, "/in/central/IND_central_1890/s", [S0.part], by decide +kernel⟩

end IndianLaw.Central.Idx.Sebi1992
