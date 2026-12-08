import BasicStructure.Readings.Constitution1971

/-!
# The Constitution of India after the Forty-second Amendment Act, 1976

Enacted during the Emergency on 18 December 1976 (often called the "Mini-Constitution"), Section 55 of the
Forty-second Amendment directly attempted to overturn *Kesavananda Bharati* (1973) by inserting:
* **Article 368(4)** (`.barJudicialReview`): *"No amendment of this Constitution (including the provisions of
  Part III) made or purporting to have been made under this article shall be called in question in any court on
  any ground."*
* **Article 368(5)** (`.unlimitedConstituentPower`): *"For the removal of doubts, it is hereby declared that
  there shall be no limitation whatever on the constituent power of Parliament to amend by way of addition,
  variation or repeal the provisions of this Constitution under this article."*

Section 17 also extended the Lok Sabha term under Article 83(2) from 5 years to 6 years.

In *Minerva Mills Ltd. v. Union of India* (1980), the Supreme Court struck down Articles 368(4) and 368(5) as
unconstitutional for destroying the Basic Structure of the Constitution.
-/

namespace BasicStructure.Const1976

/-- Structural clauses of the Constitution of India immediately following the 42nd Amendment Act (1976). -/
def rules : Rules :=
  Const1971.rules.map (fun c =>
    if c.loc == ⟨.part 5, 81, "", 0, 0⟩ then
      { c with prov := .office ⟨.lokSabha, .apportioned, .electedBy .people, .years 6⟩ }
    else
      c) ++
  [ ⟨⟨.part 20, 368, "", 4, 0⟩, .barJudicialReview⟩
  , ⟨⟨.part 20, 368, "", 5, 0⟩, .unlimitedConstituentPower⟩ ]

end BasicStructure.Const1976
