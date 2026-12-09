import IndianLaw.CitizenRights.Rules

/-!
# Citizen Rights & Authority-Check Engine (`IndianLaw.CitizenRights`)

Root module re-exporting the 58 kernel-verified Indian Citizen Authority Checks
covering 9 departments (`rto`, `passport`, `police`, `land`, `tax`, `banking`,
`consumer`, `institutions`, `corruption`) plus summary count theorems.
-/

namespace IndianLaw.CitizenRights

/-- Number of verified checks for a given department. -/
noncomputable def deptCount (d : Dept) : Nat :=
  (allChecks.filter (fun c => c.dept == d)).length

/-- Number of checks where the official/institutional demand is outright `.illegal`. -/
noncomputable def illegalCount : Nat :=
  (allChecks.filter (fun c => c.verdict == .illegal)).length

/-- Number of checks where the verdict is `.conditional`. -/
noncomputable def conditionalCount : Nat :=
  (allChecks.filter (fun c => c.verdict == .conditional)).length

/-- Number of checks highlighting an affirmative `.citizenRight`. -/
noncomputable def citizenRightCount : Nat :=
  (allChecks.filter (fun c => c.verdict == .citizenRight)).length

theorem count_verdicts_partition :
    illegalCount + conditionalCount + citizenRightCount = allChecks.length := by decide +kernel

end IndianLaw.CitizenRights
