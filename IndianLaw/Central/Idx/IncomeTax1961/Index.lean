import IndianLaw.Central.Idx.IncomeTax1961.S0
import IndianLaw.Central.Idx.IncomeTax1961.S1
import IndianLaw.Central.Idx.IncomeTax1961.S2

/-! Complete kernel-verified section Index for The Income-tax Act, 1961 (IND_central_2435, 561 sections across 3 shard(s)). -/

namespace IndianLaw.Central.Idx.IncomeTax1961
open IndianLaw

noncomputable def index : Index := ⟨false, "/in/central/IND_central_2435/s", [S0.part, S1.part, S2.part], by decide +kernel⟩

end IndianLaw.Central.Idx.IncomeTax1961
