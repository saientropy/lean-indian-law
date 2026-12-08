import IndianLaw.Const.P0
import IndianLaw.Const.P1
import IndianLaw.Const.P2
import IndianLaw.Const.P3

/-! Constitution of India — Preamble and Complete Article Text Layer (506 Articles, up to 106th Amendment Act, 2023). -/

namespace IndianLaw.Const
open IndianLaw

/-- The Preamble of the Constitution of India (as amended by the 42nd Amendment Act, 1976). -/
noncomputable def preamble : Sec := ⟨"/in/const/preamble", .inForce, []⟩

/-- Total number of Articles indexed (in force and omitted/repealed combined): 506. -/
noncomputable def allArticles : List Sec := P0.secs ++ P1.secs ++ P2.secs ++ P3.secs

theorem allArticles_length : allArticles.length = 506 := by
  simp [allArticles, List.length_append, P0.secs_length, P1.secs_length, P2.secs_length, P3.secs_length]

end IndianLaw.Const
