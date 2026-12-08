import BasicStructure.Kernel.Syntax

/-!
# The Constitution of India as Enacted on 26 January 1950

Formal reading of the original text of the Constitution of India on commencement (26 January 1950),
prior to the First Amendment (1951), the Twenty-fourth Amendment (1971), *Kesavananda Bharati* (1973),
the Forty-second Amendment (1976), and the Forty-fourth Amendment (1978).

Key structural features of the original 1950 text:
* **Article 368**: Standard special-majority route (Lok Sabha + Rajya Sabha double threshold + President's assent)
  and federal proviso route (adding ratification by not less than one-half of State Legislatures for clauses (a)–(e),
  including State representation in Parliament and Article 368 itself).
* **Article 13(2)**: Bars the State from making any "law" taking away or abridging Part III Fundamental Rights
  (silent on whether an Article 368 constitutional amendment is a "law").
* **Part XVIII (Articles 352 & 359)**: National Emergency permitted on `"internal disturbance"`, with no requirement
  of written Union Cabinet advice, and Art. 359 permitting suspension of enforcement of *any* Part III right,
  including Articles 20 and 21.
-/

namespace BasicStructure.Const1950

/-- Art. 368(2) standard amendment route (1950 text: discretionary Presidential assent). -/
def standardRoute : Route :=
  [ ⟨.lokSabha, .pass, Quota.specialArt368⟩
  , ⟨.rajyaSabha, .pass, Quota.specialArt368⟩
  , ⟨.president, .assent, Quota.all⟩ ]

/-- Art. 368(2) federal proviso route (required for clauses (a)–(e), including Art. 368 itself). -/
def federalRoute : Route :=
  [ ⟨.lokSabha, .pass, Quota.specialArt368⟩
  , ⟨.rajyaSabha, .pass, Quota.specialArt368⟩
  , ⟨.stateLegislatures, .ratify, Quota.halfStates⟩
  , ⟨.president, .assent, Quota.all⟩ ]

/-- Original 1950 Part XVIII Emergency regime (Art. 352 & Art. 359): permits `"internal disturbance"`,
requires no written Cabinet decision, simple parliamentary approval, and leaves NO Part III rights exempt
from Art. 359 suspension. -/
def emergency1950 : EmergencyRegime :=
  { grounds := [.war, .externalAggression, .internalDisturbance]
  , requiresWrittenCabinet := false
  , approvalQuota := Quota.simplePresent
  , nonSuspendableRights := [] }

/-- Structural clauses of the Constitution of India in force on 26 January 1950. -/
def rules : Rules :=
  [ -- Part III: Fundamental Rights (Articles 13–32)
    ⟨⟨.part 3, 13, "", 2, 0⟩, .limit .parliament .abridgeConstitutionalRemedies⟩
  , ⟨⟨.part 3, 14, "", 0, 0⟩, .right .persons .denyEquality⟩
  , ⟨⟨.part 3, 15, "", 1, 0⟩, .limit .parliament .discriminateReligion⟩
  , ⟨⟨.part 3, 19, "", 1, 1⟩, .right .citizens .abridgeSpeech⟩
  , ⟨⟨.part 3, 19, "", 1, 2⟩, .right .citizens .abridgeAssembly⟩
  , ⟨⟨.part 3, 19, "", 1, 6⟩, .right .citizens .depriveProperty⟩
  , ⟨⟨.part 3, 20, "", 1, 0⟩, .right .persons .exPostFacto⟩
  , ⟨⟨.part 3, 20, "", 2, 0⟩, .right .persons .doubleJeopardy⟩
  , ⟨⟨.part 3, 20, "", 3, 0⟩, .right .persons .selfIncrimination⟩
  , ⟨⟨.part 3, 21, "", 0, 0⟩, .right .persons .depriveLifeLiberty⟩
  , ⟨⟨.part 3, 22, "", 0, 0⟩, .right .persons .arbitraryDetention⟩
  , ⟨⟨.part 3, 25, "", 0, 0⟩, .right .persons .abridgeReligion⟩
  , ⟨⟨.part 3, 31, "", 0, 0⟩, .right .persons .depriveProperty⟩
  , ⟨⟨.part 3, 32, "", 1, 0⟩, .right .persons .abridgeConstitutionalRemedies⟩
  , ⟨⟨.part 3, 32, "", 2, 0⟩, .grant .judicialReview [[⟨.supremeCourt, .review, Quota.all⟩]]⟩

    -- Part V: The Union Executive, Parliament, and Judiciary
  , ⟨⟨.part 5, 52, "", 0, 0⟩, .office ⟨.president, .one, .electedBy .parliament, .years 5⟩⟩
  , ⟨⟨.part 5, 53, "", 0, 0⟩, .grant .execute [[⟨.president, .act, Quota.all⟩, ⟨.councilOfMinisters, .advise, Quota.all⟩]]⟩
  , ⟨⟨.part 5, 61, "", 0, 0⟩, .removal .president [[⟨.lokSabha, .impeach, Quota.twoThirdsTotal⟩, ⟨.rajyaSabha, .impeach, Quota.twoThirdsTotal⟩]]⟩
  , ⟨⟨.part 5, 63, "", 0, 0⟩, .office ⟨.vicePresident, .one, .electedBy .parliament, .years 5⟩⟩
  , ⟨⟨.part 5, 74, "", 1, 0⟩, .office ⟨.councilOfMinisters, .unstated, .appointedBy .president (some .primeMinister), .atPleasure⟩⟩
  , ⟨⟨.part 5, 75, "", 1, 0⟩, .office ⟨.primeMinister, .one, .appointedBy .president (some .lokSabha), .years 5⟩⟩
  , ⟨⟨.part 5, 80, "", 0, 0⟩, .office ⟨.rajyaSabha, .byStateAllocation, .electedBy .stateLegislatures, .permanentBody⟩⟩
  , ⟨⟨.part 5, 81, "", 0, 0⟩, .office ⟨.lokSabha, .apportioned, .electedBy .people, .years 5⟩⟩
  , ⟨⟨.part 5, 93, "", 0, 0⟩, .office ⟨.speaker, .one, .chosenBy .lokSabha, .years 5⟩⟩
  , ⟨⟨.part 5, 100, "", 3, 1⟩, .quorum .lokSabha Quota.oneTenth⟩
  , ⟨⟨.part 5, 100, "", 3, 2⟩, .quorum .rajyaSabha Quota.oneTenth⟩
  , ⟨⟨.part 5, 107, "", 0, 0⟩, .grant .legislate [[⟨.lokSabha, .pass, Quota.simplePresent⟩, ⟨.rajyaSabha, .pass, Quota.simplePresent⟩, ⟨.president, .assent, Quota.all⟩]]⟩
  , ⟨⟨.part 5, 110, "", 0, 0⟩, .grant .moneyBill [[⟨.lokSabha, .pass, Quota.simplePresent⟩, ⟨.president, .assent, Quota.all⟩]]⟩
  , ⟨⟨.part 5, 123, "", 0, 0⟩, .grant .ordinance [[⟨.councilOfMinisters, .advise, Quota.all⟩, ⟨.president, .act, Quota.all⟩]]⟩
  , ⟨⟨.part 5, 124, "", 1, 0⟩, .office ⟨.supremeCourt, .unstated, .appointedBy .president (some .chiefJustice), .goodBehaviour⟩⟩
  , ⟨⟨.part 5, 124, "", 4, 0⟩, .removal .supremeCourt [[⟨.lokSabha, .pass, Quota.specialArt368⟩, ⟨.rajyaSabha, .pass, Quota.specialArt368⟩, ⟨.president, .act, Quota.all⟩]]⟩
  , ⟨⟨.part 5, 136, "", 0, 0⟩, .grant .judge [[⟨.supremeCourt, .act, Quota.all⟩]]⟩
  , ⟨⟨.part 5, 148, "", 0, 0⟩, .office ⟨.cag, .one, .appointedBy .president none, .years 6⟩⟩
  , ⟨⟨.part 5, 149, "", 0, 0⟩, .grant .audit [[⟨.cag, .act, Quota.all⟩]]⟩

    -- Part VI & Part XI: The States, High Courts, and Seventh Schedule Federalism
  , ⟨⟨.part 6, 153, "", 0, 0⟩, .office ⟨.governors, .unstated, .appointedBy .president none, .years 5⟩⟩
  , ⟨⟨.part 6, 168, "", 0, 0⟩, .office ⟨.stateLegislatures, .apportioned, .electedBy .people, .years 5⟩⟩
  , ⟨⟨.part 6, 214, "", 0, 0⟩, .office ⟨.highCourts, .unstated, .appointedBy .president (some .chiefJustice), .goodBehaviour⟩⟩
  , ⟨⟨.part 6, 226, "", 0, 0⟩, .grant .judicialReview [[⟨.highCourts, .review, Quota.all⟩]]⟩
  , ⟨⟨.part 11, 246, "", 3, 0⟩, .grant .stateLegislate [[⟨.stateLegislatures, .pass, Quota.simplePresent⟩, ⟨.governors, .assent, Quota.all⟩]]⟩

    -- Part XV: Elections (Election Commission & Adult Suffrage)
  , ⟨⟨.part 15, 324, "", 1, 0⟩, .office ⟨.electionCommission, .unstated, .appointedBy .president none, .goodBehaviour⟩⟩
  , ⟨⟨.part 15, 324, "", 2, 0⟩, .grant .conductElections [[⟨.electionCommission, .act, Quota.all⟩]]⟩
  , ⟨⟨.part 15, 326, "", 0, 0⟩, .right .citizens .denyAdultSuffrage⟩

    -- Part XVIII: Emergency Provisions (1950–1978 text)
  , ⟨⟨.part 18, 352, "", 1, 0⟩, .emergency emergency1950⟩

    -- Part XX: Amendment of the Constitution (Article 368)
  , ⟨art368Loc, .grant .amend [standardRoute, federalRoute]⟩
  , ⟨⟨.part 20, 368, "", 2, 1⟩, .entrench ⟨.stateRepresentation, none, some .stateLegislatures⟩⟩
  , ⟨⟨.part 20, 368, "", 2, 2⟩, .entrench ⟨.art368Ratification, none, some .stateLegislatures⟩⟩
  ]

end BasicStructure.Const1950
