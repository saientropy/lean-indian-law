import BasicStructure.Readings.Constitution1971

/-!
# The Constitution of India in Force (Post-44th through 106th Amendments, 2026)

Formal reading of the contemporary Constitution of India after:
* **44th Amendment Act (1978)**:
  - Replaced `"internal disturbance"` with `"armed rebellion"` in Art. 352(1);
  - Inserted Art. 352(3) requiring written communication of the Union Cabinet's decision before proclaiming Emergency;
  - Raised parliamentary approval of Emergency to the Art. 368(2) special majority (`Quota.specialArt368`);
  - Amended Art. 359(1) to make **Articles 20 and 21 permanently non-suspendable** even during an Emergency;
  - Restored Lok Sabha's 5-year term (Art. 83(2)) and omitted the Fundamental Right to property (Art. 19(1)(f), Art. 31).
* ***Minerva Mills* (1980)**: Struck down Art. 368(4)–(5), restoring Basic Structure judicial review and limited
  amending power.
* **52nd Amendment (1985), *Kihoto Hollohan* (1992), & 91st Amendment (2003)**: Added the Tenth Schedule
  Anti-Defection Law (binding party whips with 2/3 merger exemption under Para 4, adjudicated by the Speaker under
  Para 6, subject to judicial review after *Kihoto Hollohan* struck down Para 7).
* **86th Amendment (2002)** (Art. 21A), **101st Amendment (2016)** (GST / Art. 246A), **106th Amendment (2023)**
  (Women's Reservation / Art. 330A, 332A).
-/

namespace BasicStructure.Const2026

/-- Post-44th Amendment Part XVIII Emergency regime (Art. 352 & Art. 359 in force today):
1. Grounds restricted to war, external aggression, or armed rebellion (`internalDisturbance` abolished);
2. Mandatory written communication of the Union Cabinet's decision (Art. 352(3));
3. Approval requires Art. 368(2) double special majority in both Houses (Art. 352(4));
4. Articles 20 and 21 (life, personal liberty, habeas corpus, ex post facto, double jeopardy, self-incrimination)
   are constitutionally **non-suspendable** under Art. 359(1). -/
def emergencyPost44th : EmergencyRegime :=
  { grounds := [.war, .externalAggression, .armedRebellion]
  , requiresWrittenCabinet := true
  , approvalQuota := Quota.specialArt368
  , nonSuspendableRights := [.depriveLifeLiberty, .exPostFacto, .doubleJeopardy, .selfIncrimination] }

/-- Tenth Schedule Anti-Defection regime in force after the 91st Amendment (2003) and *Kihoto Hollohan* (1992). -/
def tenthSchedule : AntiDefectionRule :=
  { bindsWhip := true
  , mergerThreshold := .single 2 3 false .totalMembership
  , adjudicator := .speaker
  , judicialReviewBarred := false }

/-- Structural clauses of the Constitution of India in force in 2026. -/
def rules : Rules :=
  (Const1971.rules.filter (fun c =>
    -- Omit Art. 19(1)(f) and Art. 31 repealed by the 44th Amendment (1978)
    c.loc != ⟨.part 3, 19, "", 1, 6⟩ && c.loc != ⟨.part 3, 31, "", 0, 0⟩)).map (fun c =>
    -- Upgrade Part XVIII Emergency regime to post-44th Amendment Art. 352 / Art. 359
    if c.loc == ⟨.part 18, 352, "", 1, 0⟩ then
      { c with prov := .emergency emergencyPost44th }
    else
      c) ++
  [ -- Art. 21A (86th Amendment, 2002): Right to Education within Part III
    ⟨⟨.part 3, 21, "A", 0, 0⟩, .right .citizens .other⟩
    -- Tenth Schedule (52nd Amendment 1985; 91st Amendment 2003; *Kihoto Hollohan* 1992)
  , ⟨⟨.schedule 10, 2, "", 1, 0⟩, .antiDefection tenthSchedule⟩
  , ⟨⟨.schedule 10, 6, "", 0, 0⟩, .grant .disqualifyDefectors [[⟨.speaker, .disqualify, Quota.all⟩]]⟩ ]

end BasicStructure.Const2026
