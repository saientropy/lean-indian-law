import IndianLaw.Kernel.Basic
import IndianLaw.Kernel.Index
import IndianLaw.Kernel.Fault
import IndianLaw.Kernel.Norm

/-!
# Parliamentary Procedure, Anti-Defection Rules, Supreme Court Rules & Ordinance Lifecycle

Formalizes India's constitutional procedural law outside bare Acts:
* Art. 118(1) Lok Sabha & Rajya Sabha Rules of Procedure + Art. 118(3) Joint Sittings Rules
* Tenth Schedule Anti-Defection Disqualification Rules (1985) & *Kihoto Hollohan* audit
* Art. 145 Supreme Court Rules, 2013 (55 Orders incl. Curative Petitions Order XLVIII)
* Arts. 123 & 213 Presidential and Governor Ordinance Constitutional Lifecycle State Machine
-/

namespace IndianLaw.Instruments.ParliamentRules

inductive ProceduralDomain where
  | parliamentaryProcedure
  | antiDefection
  | judicialProcedure
  | ordinanceRegime
  deriving DecidableEq, Repr, Inhabited

structure ProceduralInstrument where
  order : String
  code : String
  title : String
  enablingArticle : String
  domain : ProceduralDomain
  ruleOrOrderCount : Nat
  year : Nat
  keyRules : List String
  deriving DecidableEq, Repr, Inhabited

def ProceduralInstrument.toSec (p : ProceduralInstrument) : Sec :=
  { id := "IN/ProcRule/" ++ p.order
    status := .inForce
    subs := [(p.code, .inForce)] }

def allProceduralInstruments : List ProceduralInstrument :=
  [
    { order := "01"
      code := "LS-RULES-1952"
      title := "Rules of Procedure and Conduct of Business in Lok Sabha (16th Ed., 389 Rules / 27 Chapters)"
      enablingArticle := "Art. 118(1)"
      domain := .parliamentaryProcedure
      ruleOrOrderCount := 389
      year := 1952
      keyRules := ["Rule 32-54 (Questions & Question Hour)", "Rule 56 (Adjournment Motion)", "Rule 198 (No-Confidence Motion in Council of Ministers)", "Rule 222 (Breach of Privilege & Contempt)", "Rule 331C (Departmentally Related Standing Committees)", "Rule 377 (Matters of Urgent Public Importance)"] },
    { order := "02"
      code := "RS-RULES-1964"
      title := "Rules of Procedure and Conduct of Business in the Council of States (Rajya Sabha, 267 Rules)"
      enablingArticle := "Art. 118(1)"
      domain := .parliamentaryProcedure
      ruleOrOrderCount := 267
      year := 1964
      keyRules := ["Rule 38-59 (Questions)", "Rule 176 (Short Duration Discussion)", "Rule 180A (Special Mentions)", "Rule 256 (Suspension of Member)", "Rule 267 (Motion for Suspension of Rules)"] },
    { order := "03"
      code := "JOINT-SITTING-1952"
      title := "The Houses of Parliament (Joint Sittings and Communications) Rules, 1952"
      enablingArticle := "Art. 118(3) & Art. 108"
      domain := .parliamentaryProcedure
      ruleOrOrderCount := 15
      year := 1952
      keyRules := ["Rule 3 (Summons to Members for Joint Sitting)", "Rule 5 (Speaker of Lok Sabha presides under Art. 118(4))", "Historical invocations: Dowry Prohibition Bill 1961, Banking Service Commission Repeal Bill 1978, POTA 2002"] },
    { order := "04"
      code := "LS-DEFECTION-1985"
      title := "The Members of Lok Sabha (Disqualification on Ground of Defection) Rules, 1985"
      enablingArticle := "Tenth Schedule Para 8 (52nd Amendment, 1985)"
      domain := .antiDefection
      ruleOrOrderCount := 9
      year := 1985
      keyRules := ["Rule 3 (Information to be furnished by Leader of Legislature Party)", "Rule 6 (References by Petition to Speaker)", "Rule 7 (Procedure & Natural Justice before Speaker acting as Tribunal)", "Tenth Schedule Para 2 (Voluntarily giving up membership / voting contrary to whip)", "Tenth Schedule Para 4 (2/3rd merger exception; Para 3 1/3rd split omitted by 91st Amendment 2003)"] },
    { order := "05"
      code := "RS-DEFECTION-1985"
      title := "The Members of Rajya Sabha (Disqualification on Ground of Defection) Rules, 1985"
      enablingArticle := "Tenth Schedule Para 8 (52nd Amendment, 1985)"
      domain := .antiDefection
      ruleOrOrderCount := 9
      year := 1985
      keyRules := ["Rule 6 (Petition to Chairman of Rajya Sabha)", "Rule 7 (Reference to Committee of Privileges / Hearing)", "Rule 8 (Decision on Disqualification amenable to Art. 136 / Art. 226 judicial review per Kihoto Hollohan)"] },
    { order := "06"
      code := "SC-RULES-2013"
      title := "The Supreme Court Rules, 2013 (55 Orders across Parts I-V)"
      enablingArticle := "Art. 145"
      domain := .judicialProcedure
      ruleOrOrderCount := 55
      year := 2013
      keyRules := ["Order IV (Advocates-on-Record exclusive filing regime)", "Order XXI (Special Leave Petitions under Art. 136)", "Order XXXVIII (Writ Petitions under Art. 32)", "Order XLVII (Review Petitions under Art. 137)", "Order XLVIII (Curative Petitions codified per Rupa Ashok Hurra v. Ashok Hurra (2002) 4 SCC 388)"] },
    { order := "07"
      code := "ART-123-UNION-ORD"
      title := "Article 123 Presidential Ordinance-Making Power (Union Legislative Recess Lawmaking)"
      enablingArticle := "Art. 123"
      domain := .ordinanceRegime
      ruleOrOrderCount := 4
      year := 1950
      keyRules := ["Art. 123(1) (Either House not in session; immediate action necessary)", "Art. 123(2)(a) (Mandatory laying before both Houses; ceases 6 weeks from reassembly or earlier disapproval)", "Art. 123(2)(b) (Withdrawal at any time by President)", "Art. 123(3) (Co-extensive with Parliament's legislative competence)"] },
    { order := "08"
      code := "ART-213-STATE-ORD"
      title := "Article 213 Governor Ordinance-Making Power (State Legislative Recess Lawmaking)"
      enablingArticle := "Art. 213"
      domain := .ordinanceRegime
      ruleOrOrderCount := 4
      year := 1950
      keyRules := ["Art. 213(1) (Assembly/either House not in session; Presidential instructions proviso for Art. 200/304 matters)", "Art. 213(2)(a) (Mandatory laying before State Legislature; ceases 6 weeks from reassembly)", "D.C. Wadhwa (1987) & Krishna Kumar Singh (2017) 7-judge bench: re-promulgation without placing before Legislature is a fraud on the Constitution"] }
  ]

def proceduralSecs : List Sec := allProceduralInstruments.map ProceduralInstrument.toSec

def parliamentRulesIndexPart : IndexPart :=
  { isReg := false
    pfx := "IN/ProcRule/"
    prev := ""
    next := ""
    secs := proceduralSecs
    groups := [{ key := "01", nums := ["01"] }, { key := "02", nums := ["02"] }, { key := "03", nums := ["03"] }, { key := "04", nums := ["04"] }, { key := "05", nums := ["05"] }, { key := "06", nums := ["06"] }, { key := "07", nums := ["07"] }, { key := "08", nums := ["08"] }]
    ok := by decide +kernel }

def parliamentRulesIndex : Index :=
  { isReg := false
    pfx := "IN/ProcRule/"
    parts := [parliamentRulesIndexPart]
    ok := by decide +kernel }

/-! ### Formal Constitutional Ordinance Lifecycle (Arts. 123 & 213) -/

inductive OrdinanceAuthority where
  | presidentArt123
  | governorArt213
  deriving DecidableEq, Repr, Inhabited

inductive OrdinanceOutcome where
  | validPromulgation
  | invalidBothHousesInSession
  | invalidRepromulgationFraud
  | invalidMissingPresidentialInstruction
  | lapsedAfterSixWeeks
  | disapprovedByLegislature
  | enactedIntoAct
  deriving DecidableEq, Repr, Inhabited

/-- Constitutional preconditions for promulgating an Ordinance under Art. 123 or Art. 213. -/
structure OrdinanceProposal where
  authority : OrdinanceAuthority
  eitherHouseNotInSession : Bool
  immediateActionSatisfied : Bool
  isRepromulgationWithoutLaying : Bool
  requiresPresidentialInstruction : Bool
  hasPresidentialInstruction : Bool
  deriving DecidableEq, Repr, Inhabited

/-- Evaluate constitutional validity of an Ordinance promulgation under Arts. 123/213,
*D.C. Wadhwa* (1987) 1 SCC 378, and *Krishna Kumar Singh* (2017) 3 SCC 1. -/
def checkOrdinancePromulgation (p : OrdinanceProposal) : OrdinanceOutcome :=
  if !p.eitherHouseNotInSession then .invalidBothHousesInSession
  else if p.isRepromulgationWithoutLaying then .invalidRepromulgationFraud
  else if p.authority == .governorArt213 && p.requiresPresidentialInstruction && !p.hasPresidentialInstruction then
    .invalidMissingPresidentialInstruction
  else if p.immediateActionSatisfied then .validPromulgation
  else .lapsedAfterSixWeeks

/-- Maximum legislative recess between sessions (Art. 85(1) / Art. 174(1)): 6 months. -/
def maxRecessMonths : Nat := 6

/-- Maximum survival after reassembly of Legislature (Art. 123(2)(a) / Art. 213(2)(a)): 6 weeks (42 days). -/
def maxPostReassemblyWeeks : Nat := 6
def maxPostReassemblyDays : Nat := 42

/-! ### Parliamentary & Constitutional Procedural Fault Certificates -/

def secTenthSched_Para7 : Sec :=
  { id := "IN/Const/Sched10/Para7", status := .inForce, subs := [] }

def secTenthSched_Para3 : Sec :=
  { id := "IN/Const/Sched10/Para3", status := .omitted, subs := [] }

def secTenthSched_Para4 : Sec :=
  { id := "IN/Const/Sched10/Para4", status := .inForce, subs := [("1", .inForce), ("2", .inForce)] }

def secArt213_Repromulgation : Sec :=
  { id := "IN/Const/Art213", status := .inForce, subs := [("1", .inForce), ("2/a", .inForce)] }

def parliamentRulesFaults : List Fault :=
  [ { id := "PARL-FAULT-01-TENTH-SCHED-PARA7-KIHOTO-HOLLOHAN"
      kind := .heldUnconstitutional
      site := { sec := secTenthSched_Para7, path := "", idx := none }
      words := "Paragraph 7 of the Tenth Schedule: Notwithstanding anything in this Constitution, no court shall have any jurisdiction in respect of any matter connected with the disqualification of a member of a House under this Schedule."
      evidence := .held { sec := secTenthSched_Para7, path := "", idx := none }
        "Kihoto Hollohan v. Zachillhu (1992) Supp (2) SCC 651 (5-judge Constitution Bench)"
        "Para 7 curtailed High Court/Supreme Court jurisdiction without Art. 368(2) proviso State ratification and violated judicial review; severed and struck down while upholding Speaker tribunal role."
      note := "Speaker/Chairman orders under Tenth Schedule are subject to judicial review on jurisdictional error, mala fides, and perversity." },
    { id := "PARL-FAULT-02-TENTH-SCHED-PARA3-SPLIT-OMITTED"
      kind := .refToInactive
      site := { sec := secTenthSched_Para4, path := "1", idx := some 0 }
      words := "Paragraph 3 of the Tenth Schedule (1/3rd split exemption) omitted by Constitution (Ninety-first Amendment) Act, 2003 s. 5 w.e.f. 1 Jan 2004."
      evidence := .repealedActRef secTenthSched_Para3
      note := "Only 2/3rd merger under Para 4 survives; legacy references to Para 3 split defence are inactive." },
    { id := "PARL-FAULT-03-ART213-SERIAL-REPROMULGATION"
      kind := .heldUnconstitutional
      site := { sec := secArt213_Repromulgation, path := "2/a", idx := some 1 }
      words := "Re-promulgation of Ordinances without placing them before the Legislature under Art. 213(2)(a) / Art. 123(2)(a)"
      evidence := .held { sec := secArt213_Repromulgation, path := "2/a", idx := some 1 }
        "D.C. Wadhwa v. State of Bihar (1987) 1 SCC 378 & Krishna Kumar Singh v. State of Bihar (2017) 3 SCC 1 (7-judge bench)"
        "Failure to place an Ordinance before the Legislature is a constitutional violation; serial re-promulgation is a fraud on the Constitution."
      note := "Mandatory laying rule enforced in checkOrdinancePromulgation above." } ]

def secParliamentCharter : Sec :=
  { id := "IN/ProcRule/Charter", status := .inForce, subs := [("1", .inForce), ("2", .inForce), ("3", .inForce)] }

def parliamentRulesCoverage : Coverage :=
  { sec := secParliamentCharter
    worded := [some 0, some 1, some 2]
    items := [
      { loc := { sec := secParliamentCharter, path := "1", idx := some 0 }
        rules := [
          { kind := .procedure
            who := "Each House of Parliament (Lok Sabha & Rajya Sabha)"
            what := "Makes rules under Art. 118(1) regulating legislative procedure, motions, committees, and parliamentary privilege"
            refs := [{ sec := secTenthSched_Para4, path := "", idx := none }]
            quote := "Each House of Parliament may make rules for regulating, subject to the provisions of this Constitution, its procedure and the conduct of its business (Art. 118(1))." }] },
      { loc := { sec := secParliamentCharter, path := "2", idx := some 1 }
        rules := [
          { kind := .duty
            who := "Speaker of Lok Sabha / Chairman of Rajya Sabha / State Speakers"
            what := "Adjudicate Tenth Schedule disqualification petitions as a tribunal within a reasonable timeframe (outer limit 3 months per Keisham Meghachandra Singh 2020)"
            refs := [{ sec := secTenthSched_Para7, path := "", idx := none }]
            quote := "The Speaker acts as a tribunal under the Tenth Schedule whose decisions are amenable to judicial review under Arts. 136, 226 and 227." }] },
      { loc := { sec := secParliamentCharter, path := "3", idx := some 2 }
        rules := [
          { kind := .prohibition
            who := "President (Art. 123) and State Governors (Art. 213)"
            what := "May not promulgate an Ordinance while both Houses are in session or re-promulgate without mandatory legislative laying"
            refs := [{ sec := secArt213_Repromulgation, path := "2/a", idx := some 1 }]
            quote := "Re-promulgation of Ordinances is a fraud on the Constitution and a subversion of democratic legislative processes (Krishna Kumar Singh, 2017)." }] }
    ] }

/-! ### Kernel-Checked Theorems -/

theorem procedural_instrument_count : allProceduralInstruments.length = 8 := rfl

theorem both_houses_in_session_bars_ordinance (p : OrdinanceProposal)
    (h : p.eitherHouseNotInSession = false) :
    checkOrdinancePromulgation p = .invalidBothHousesInSession := by
  simp [checkOrdinancePromulgation, h]

theorem repromulgation_is_constitutional_fraud (p : OrdinanceProposal)
    (h1 : p.eitherHouseNotInSession = true)
    (h2 : p.isRepromulgationWithoutLaying = true) :
    checkOrdinancePromulgation p = .invalidRepromulgationFraud := by
  simp [checkOrdinancePromulgation, h1, h2]

theorem ordinance_post_reassembly_exact : maxPostReassemblyWeeks * 7 = maxPostReassemblyDays := rfl

theorem all_parliament_faults_ok : parliamentRulesFaults.all Fault.ok = true := by decide +kernel

theorem parliament_coverage_ok : parliamentRulesCoverage.ok = true := rfl

theorem parliament_coverage_complete : parliamentRulesCoverage.complete = true := rfl

end IndianLaw.Instruments.ParliamentRules
