import IndianLaw.Central.Idx.Companies2013.S0
import IndianLaw.Central.Idx.Companies2013.S1

/-! Complete kernel-verified section Index for The Companies Act, 2013 (IND_central_2114, 453 sections across 2 shard(s)). -/

namespace IndianLaw.Central.Idx.Companies2013
open IndianLaw

noncomputable def index : Index := ⟨false, "/in/central/IND_central_2114/s", [S0.part, S1.part], by decide +kernel⟩

end IndianLaw.Central.Idx.Companies2013
