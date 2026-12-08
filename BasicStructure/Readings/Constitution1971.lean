import BasicStructure.Readings.Constitution1950

/-!
# The Constitution of India after the Twenty-fourth Amendment Act, 1971

Enacted on 5 November 1971 in direct parliamentary response to *I.C. Golaknath v. State of Punjab* (1967),
the Twenty-fourth Amendment:
1. Inserted **Article 13(4)** and **Article 368(3)** declaring that nothing in Article 13 shall apply to any
   amendment made under Article 368;
2. Inserted **Article 368(1)** affirming Parliament's "constituent power" to amend by way of addition, variation,
   or repeal any provision of the Constitution;
3. Amended **Article 368(2)** to replace discretionary Presidential assent with **mandatory** Presidential assent
   (`"who shall give his assent to the Bill"`).

Note: The Twenty-fourth Amendment left Part XVIII (Art. 352 & Art. 359) unchanged — it was THIS text that stood
in force on 24 April 1973 (*Kesavananda Bharati*) and on 25 June 1975 (proclamation of the Internal Emergency).
-/

namespace BasicStructure.Const1971

/-- Art. 368(2) standard amendment route post-24th Amendment: Presidential assent is mandatory. -/
def standardRoute : Route :=
  [ ⟨.lokSabha, .pass, Quota.specialArt368⟩
  , ⟨.rajyaSabha, .pass, Quota.specialArt368⟩
  , ⟨.president, .mandatoryAssent, Quota.all⟩ ]

/-- Art. 368(2) federal proviso route post-24th Amendment: Presidential assent is mandatory. -/
def federalRoute : Route :=
  [ ⟨.lokSabha, .pass, Quota.specialArt368⟩
  , ⟨.rajyaSabha, .pass, Quota.specialArt368⟩
  , ⟨.stateLegislatures, .ratify, Quota.halfStates⟩
  , ⟨.president, .mandatoryAssent, Quota.all⟩ ]

/-- Structural clauses of the Constitution of India in force after the 24th Amendment (1971–1976). -/
def rules : Rules :=
  Const1950.rules.map (fun c =>
    if c.loc == art368Loc then
      { c with prov := .grant .amend [standardRoute, federalRoute] }
    else
      c) ++
  [ ⟨⟨.part 3, 13, "", 4, 0⟩, .art13ExemptsArt368⟩
  , ⟨⟨.part 20, 368, "", 3, 0⟩, .art13ExemptsArt368⟩ ]

end BasicStructure.Const1971
