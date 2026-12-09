#!/usr/bin/env python3
"""
Adversarial Audit Suite for the Citizen-Facing Web App (`docs/index.html`,
`https://saientropy.github.io/lean-indian-law/`, `IndianLaw/CitizenRights/Rules.lean`,
`build/citizen/rules_verified.json`, `build/citizen/repealed_lookup.json`).

Outputs structured audit report to `tests/results_citizen_webapp.json`.
"""

import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path("/home/antigravity/lean-indian-law")
DOCS_HTML = ROOT / "docs" / "index.html"
RULES_JSON = ROOT / "build" / "citizen" / "rules_verified.json"
REPEALED_JSON = ROOT / "build" / "citizen" / "repealed_lookup.json"
RULES_LEAN = ROOT / "IndianLaw" / "CitizenRights" / "Rules.lean"
RESULTS_OUT = ROOT / "tests" / "results_citizen_webapp.json"
LIVE_URL = "https://saientropy.github.io/lean-indian-law/"


def extract_script_from_html(html: str) -> str:
    m = re.search(r"<script>([\s\S]*?)</script>", html)
    if not m:
        raise RuntimeError("Could not locate <script> block in docs/index.html")
    return m.group(1)


def extract_jurisdictions(script: str) -> list:
    m = re.search(r"const JURISDICTIONS = (\[.*?\]);", script)
    if not m:
        raise RuntimeError("Could not locate JURISDICTIONS in docs/index.html")
    return json.loads(m.group(1))


# ============================================================================
# 1. LEGAL ACCURACY & NUANCE AUDIT (54 RULES + 45 REPEALED LAWS + WEBAPP COPY)
# ============================================================================
def audit_legal_accuracy(rules_data: dict, repealed_data: dict, html_text: str, lean_text: str) -> dict:
    rules = rules_data["rules"]
    repealed = repealed_data["entries"]
    rules_by_id = {r["id"]: r for r in rules}
    findings = []

    def add_finding(target_id, severity, category, issue, evidence):
        findings.append({
            "id": target_id,
            "severity": severity,
            "category": category,
            "issue": issue,
            "evidence": evidence,
        })

    # Check 1.1: Restaurant service charge (cons_02)
    r = rules_by_id["cons_02"]
    text = f"{r['law_citation']} {r['statutory_rule']} {r['sc_or_regulator_mandate']}"
    has_hc_2025 = "28 march 2025" in text.lower() or "nrai" in text.lower()
    has_appeal_caveat = any(w in text.lower() for w in ["appeal", "division bench", "lpa", "stay", "sub-judice", "challenge"])
    if has_hc_2025 and not has_appeal_caveat:
        add_finding(
            "cons_02", "MEDIUM", "missing_litigation_caveat",
            "Cites Delhi HC Single Judge ruling (28 March 2025, NRAI v. UOI) upholding CCPA guidelines, but omits appellate/litigation nuance (NRAI/FHRAI Division Bench appeal LPA 286/2025 & prior 2022 interim stay context).",
            r["sc_or_regulator_mandate"],
        )

    # Check 1.2: Cash traffic challan (rto_02)
    r = rules_by_id["rto_02"]
    distinguishes_receipt = ("without" in r["claim"].lower() and "receipt" in r["statutory_rule"].lower()
                             and "authorized officer" in r["statutory_rule"].lower())
    # Accurate if it distinguishes without-receipt vs lawful receipted compounding
    if not distinguishes_receipt:
        add_finding(
            "rto_02", "HIGH", "legal_overstatement",
            "Does not properly distinguish cash without receipt from lawful receipted compounding by an authorized officer.",
            r["statutory_rule"],
        )

    # Check 1.3: Passport pending FIR (pass_05)
    r = rules_by_id["pass_05"]
    body = f"{r['statutory_rule']} {r['sc_or_regulator_mandate']} {r['what_to_say']} {r['do_not']}"
    if "gsr 570(e)" in r["law_citation"].lower() and "gsr 570" not in body.lower() and "court permission" not in body.lower():
        add_finding(
            "pass_05", "MEDIUM", "missing_statutory_nuance",
            "Cites GSR 570(E) in law_citation but never explains its actual rule: once a criminal court takes cognizance / chargesheet is filed, s. 6(2)(f) DOES apply and the applicant must obtain prior Court permission/NOC under GSR 570(E) (1993) (typically for 1-year validity unless court specifies otherwise).",
            f"law_citation={r['law_citation']}",
        )

    # Check 1.4: Police arrest <= 7 years (pol_03)
    r = rules_by_id["pol_03"]
    body = f"{r['statutory_rule']} {r['sc_or_regulator_mandate']}"
    has_in_presence = "presence" in body.lower() or "35(1)(a)" in body.lower()
    has_all_5_grounds = ("witness" in body.lower() or "inducement" in body.lower()) and "proper investigation" in body.lower()
    if not has_in_presence or not has_all_5_grounds:
        add_finding(
            "pol_03", "MEDIUM", "incomplete_statutory_exceptions",
            "States police 'must first issue a written Notice of Appearance under s. 35(3)' and lists only 3 of the 5 arrest-necessity grounds under BNSS s. 35(1)(b)(ii) (omits proper investigation & preventing witness inducement/threat) and omits s. 35(1)(a) (cognizable offence committed in police officer's presence).",
            r["statutory_rule"],
        )

    # Check 1.5: Demolition 15-day rule (land_01)
    r = rules_by_id["land_01"]
    body = f"{r['statutory_rule']} {r['sc_or_regulator_mandate']} {r['do_not']}"
    has_sc_exceptions = any(w in body.lower() for w in ["railway", "waterbod", "river", "public road", "footpath", "court order"])
    if not has_sc_exceptions:
        add_finding(
            "land_01", "HIGH", "critical_missing_exception",
            "Omits explicit Supreme Court carve-outs in In Re: Demolition of Structures (13 Nov 2024): the 15-day pan-India guidelines DO NOT apply to unauthorized structures on public roads, streets, footpaths, railway lines, waterbodies/riverbeds, or demolitions pursuant to a Court order.",
            r["sc_or_regulator_mandate"],
        )

    # Check 1.6: PC Act s. 8(1) proviso 7-day immunity (corr_02)
    r = rules_by_id["corr_02"]
    body = f"{r['statutory_rule']} {r['sc_or_regulator_mandate']} {r['do_not']}"
    has_compelled = "compelled" in body.lower()
    has_7_days = "7 days" in body.lower()
    if not (has_compelled and has_7_days):
        add_finding(
            "corr_02", "HIGH", "legal_inaccuracy",
            "Missing exact statutory conditions of PC Act s. 8(1) first & second provisos (compelled + reported within 7 days).",
            r["statutory_rule"],
        )
    elif "complete statutory immunity" in body.lower():
        add_finding(
            "corr_02", "LOW", "minor_overstatement",
            "Phrases PC Act s. 8(1) proviso as 'COMPLETE STATUTORY IMMUNITY' without noting that factual proof of compulsion (not voluntary payment for an illegal favour) is required if contested.",
            r["statutory_rule"],
        )

    # Check 1.7: RBI Zero Liability 3-day rule (bank_02)
    r = rules_by_id["bank_02"]
    body = f"{r['statutory_rule']} {r['sc_or_regulator_mandate']} {r['do_not']}"
    mentions_cust_negligence_loss = "entire loss" in body.lower() or "bears the loss" in body.lower()
    mentions_4_to_7_days = "4 to 7" in body.lower() or "4–7" in body.lower() or "limited liability" in body.lower()
    if not mentions_cust_negligence_loss or not mentions_4_to_7_days:
        add_finding(
            "bank_02", "MEDIUM", "missing_statutory_nuance",
            "Correctly states zero liability for bank negligence / third-party breach reported within 3 working days, but omits two key RBI 06.07.2017 slabs: (a) if loss is due to customer negligence (sharing OTP/PIN), customer bears full loss until reported; (b) reporting a third-party breach in 4–7 working days triggers capped limited liability (Rs 5,000–25,000).",
            r["statutory_rule"],
        )

    # Check 1.8: Aadhaar Act s. 57 struck down (inst_03)
    r = rules_by_id["inst_03"]
    body = f"{r['law_citation']} {r['statutory_rule']} {r['sc_or_regulator_mandate']}"
    has_2019_amend = "2019" in body or "4(3)" in body
    if not has_2019_amend:
        add_finding(
            "inst_03", "MEDIUM", "missing_statutory_nuance",
            "Cites Puttaswamy (2018) striking down s. 57, but omits Aadhaar and Other Laws (Amendment) Act, 2019 s. 4(3)/(4) which allows voluntary Aadhaar authentication by banks (PMLA s. 11A), telecom licensees, and UIDAI-authorized entities when chosen voluntarily by the citizen.",
            r["statutory_rule"],
        )

    # Check 1.9: Clinical Establishments Act 2010 pan-India overstatement (inst_02, inst_05)
    for rid in ("inst_02", "inst_05"):
        r = rules_by_id[rid]
        body = f"{r['statutory_rule']} {r['sc_or_regulator_mandate']}"
        if "clinical establishments act, 2010" in r["law_citation"].lower() and "adopted" not in body.lower() and "state" not in r["statutory_rule"].lower():
            add_finding(
                rid, "HIGH", "federalism_overstatement",
                "Cites Clinical Establishments Act, 2010 s. 12 as if universally applicable to every hospital across India; in reality CEA 2010 (Art. 252 statute) applies only in ~11-12 adopting States & most UTs—major states (MH, TN, KA, KL, GJ, WB, DL, MP) have separate State laws. (Art. 21 SC mandate is pan-India, but CEA 2010 is not.)",
                f"law_citation={r['law_citation']} | statutory_rule={r['statutory_rule'][:160]}",
            )

    # Check 1.10: DPDP Act 2023 commencement / enforceability overstatement (inst_04)
    r = rules_by_id["inst_04"]
    body = f"{r['statutory_rule']} {r['sc_or_regulator_mandate']} {r['officer_penalty']}"
    if "not yet" not in body.lower() and "commencement" not in body.lower() and "notified" not in body.lower():
        add_finding(
            "inst_04", "HIGH", "commencement_overstatement",
            "Presents DPDP Act, 2023 s. 6, s. 12 & Data Protection Board Rs 250 cr penalties as immediately enforceable, without warning that substantive provisions & Board require Central Government commencement notification under s. 1(2) and notified DPDP Rules (contradicted by its own RTI Q1 asking for notification status!).",
            r["statutory_rule"],
        )

    # Check 1.11: Art. 20(2) double jeopardy overstatement on traffic challan (rto_06)
    r = rules_by_id["rto_06"]
    if "art. 20(2)" in r["law_citation"].lower():
        add_finding(
            "rto_06", "MEDIUM", "constitutional_misapplication",
            "Cites Constitution Art. 20(2) (Double Jeopardy) for duplicate traffic challans. Settled SC law (Maqbool Hussain, S.A. Venkataraman) holds Art. 20(2) applies ONLY to prosecution & punishment before a court/judicial tribunal, NOT police/administrative compounding. The valid ground is MV Act s. 200(2) and state traffic circulars.",
            r["law_citation"],
        )

    # Check 1.12: GST DIN Central vs State GST caveat (tax_01)
    r = rules_by_id["tax_01"]
    body = f"{r['statutory_rule']} {r['sc_or_regulator_mandate']}"
    if "state gst" not in body.lower() and "sgst" not in body.lower():
        add_finding(
            "tax_01", "MEDIUM", "missing_federalism_caveat",
            "Claims DIN is mandatory for GST notices without clarifying CBIC Circulars 122/2019 & 128/2019 bind Central GST (CBIC) officers, whereas State GST (SGST) applicability depends on individual State adoption (despite SC recommendation in Pradeep Goyal v. UOI 2022). Also omits the 5 narrow CBDT Circular 19/2019 exceptions in statutory_rule.",
            r["statutory_rule"],
        )

    # Check 1.13: Unregistered predatory loan apps vs RBI jurisdiction (bank_01)
    r = rules_by_id["bank_01"]
    if "loan app" in r["dept_label"].lower() or "loan" in r["claim"].lower():
        if "unregistered" not in r["statutory_rule"].lower() and "cybercrime" not in r["escalation_portal_name"].lower():
            add_finding(
                "bank_01", "LOW", "jurisdiction_gap",
                "Department label includes 'Loan Apps' and rule addresses recovery agents under RBI 2022 circular, but does not distinguish illegal unregistered loan apps (outside RBI Ombudsman jurisdiction—requiring cybercrime.gov.in / Police FIR) from RBI-regulated Banks/NBFCs.",
                r["escalation_portal_name"],
            )

    # Check 1.14: BNS s. 199 vs s. 198 bug in docs/index.html complaint generator!
    if "Section 199 (Public servant disobeying direction of law with intent to cause injury" in html_text:
        add_finding(
            "webapp_cor_template", "CRITICAL", "wrong_statutory_section",
            "docs/index.html complaint generator (line ~1568) cites 'Bharatiya Nyaya Sanhita, 2023 Section 199 (Public servant disobeying direction of law with intent to cause injury — punishable with imprisonment up to 1 year)'. WRONG SECTION! That offence and 1-year penalty is BNS Section 198 (formerly IPC s. 166). BNS Section 199 (formerly IPC s. 166A) covers specific offences against women/failure to record FIR (6 months–2 years).",
            "Bharatiya Nyaya Sanhita, 2023 Section 199 (Public servant disobeying direction of law with intent to cause injury — punishable with imprisonment up to 1 year)",
        )

    # Check 1.15: Duplicate declarations in lean_secondary_decls
    dup_lean_decls = []
    for r in rules:
        all_decls = [r["lean_decl"]] + list(r.get("lean_secondary_decls", []))
        if len(all_decls) != len(set(all_decls)):
            dup_lean_decls.append({"id": r["id"], "primary": r["lean_decl"], "secondary": r["lean_secondary_decls"]})
    if dup_lean_decls:
        add_finding(
            "lean_decls_duplication", "LOW", "data_hygiene",
            f"{len(dup_lean_decls)} rules repeat their primary lean_decl inside lean_secondary_decls (redundant citation proof).",
            dup_lean_decls,
        )

    # Check 1.16: Repealed laws audit (45 entries)
    for idx, e in enumerate(repealed, 1):
        if "Indian Telegraph Act, 1885" in e["old_law"]:
            if "phase" not in e["note"].lower() and "partial" not in e["note"].lower():
                add_finding(
                    f"repealed_{idx}", "MEDIUM", "repeal_commencement_nuance",
                    "Marks Indian Telegraph Act, 1885 as fully repealed on 2024-06-26. In reality, Telecommunications Act, 2023 is being notified in phases; s. 62 (full repeal) was not brought into force on 2024-06-26 and existing Telegraph Act rules/licences continue until superseded.",
                    e,
                )
        if "Aadhaar Act, 2016 s. 57" in e["old_law"] and "4(3)" not in e["note"]:
            add_finding(
                f"repealed_{idx}", "LOW", "missing_statutory_nuance",
                "Omits Aadhaar Amendment Act 2019 s. 4(3) allowing voluntary Aadhaar authentication by banks/telecoms/authorized entities.",
                e,
            )

    # Verify Lean Rules.lean count matches rules_verified.json
    lean_ids = re.findall(r'id := "([^"]+)"', lean_text)
    json_ids = [r["id"] for r in rules]
    lean_sync_ok = (lean_ids == json_ids and len(lean_ids) == 54)
    if not lean_sync_ok:
        add_finding(
            "lean_json_sync", "CRITICAL", "sync_mismatch",
            f"Mismatch between Rules.lean ({len(lean_ids)} rules) and rules_verified.json ({len(json_ids)} rules).",
            {"lean_count": len(lean_ids), "json_count": len(json_ids)},
        )

    severity_counts = {}
    for f in findings:
        severity_counts[f["severity"]] = severity_counts.get(f["severity"], 0) + 1

    return {
        "total_rules_audited": len(rules),
        "total_repealed_audited": len(repealed),
        "lean_json_sync_ok": lean_sync_ok,
        "findings_count": len(findings),
        "severity_counts": severity_counts,
        "findings": findings,
    }


# ============================================================================
# 2. RTI ACT 2005 NON-REJECTABILITY AUDIT
# ============================================================================
def audit_rti_questions(rules_data: dict) -> dict:
    rules = rules_data["rules"]
    total_questions = 0
    s2f_violations = []
    s8_1_j_risks = []
    s8_1_h_risks = []
    s2h_private_authority_risks = []
    life_liberty_audit = []

    # Patterns that hostile PIOs legally reject under s. 2(f) (CBSE v. Aditya Bandopadhyay 2011)
    s2f_patterns = [
        (r"\bwhy\b", "Asks 'why' (PIO not obliged to provide explanations/justifications under s. 2(f))"),
        (r"\bexplain\b|\bexplaining\b", "Asks PIO to 'explain' (opinion/explanation not 'information' under s. 2(f))"),
        (r"\breason\b|\breasons\b", "Asks PIO to state 'reason(s)' rather than copy of recorded reasons on file (s. 2(f) risk)"),
        (r"\bclarify\b", "Asks PIO to 'clarify' (legal interpretation/clarification rejectable under s. 2(f))"),
        (r"\bdate by which\b|\btimeline for clearing my file\b", "Asks for future commitment/prediction (non-existent future info rejectable under s. 2(f))"),
        (r"\bconfirm whether\b.*\b(remains in force|has taken effect|is legally valid|is legally required|is bound by|is permitted)\b",
         "Asks PIO for legal opinion/confirmation rather than certified copy of a circular/order (s. 2(f) risk)"),
    ]

    # Patterns triggering s. 8(1)(j) personal privacy (Girish Ramchandra Deshpande v. CIC 2013)
    s8j_patterns = [
        (r"\baction taken\b.*\b(against|officer|hospital|institution|retailer|restaurant|bank)\b|\bpunitive action\b|\bshow-cause notice\b.*\bsuspension\b",
         "Seeks disciplinary/punitive action details against named officer/third-party — PIOs invoke s. 8(1)(j) (Girish Ramchandra Deshpande) unless larger public interest is explicitly invoked"),
    ]

    # Patterns triggering s. 8(1)(h) pending investigation
    s8h_patterns = [
        (r"\binvestigation status\b|\bpreliminary inquiry\b|\bsanction/preliminary\b|\binquiry and action taken report\b|\bvigilance/anti-corruption complaint\b",
         "Seeks details of active criminal/vigilance investigation — hostile PIOs routinely invoke s. 8(1)(h) ('impede investigation')"),
    ]

    # Life & liberty justification map (strict CIC standard: imminent threat to life or physical liberty)
    strict_life_liberty_ids = {"pol_03", "pol_04", "pol_05", "pol_06", "land_01", "land_04", "inst_02", "inst_05"}
    questionable_life_liberty_reasons = {
        "pass_02": "Passport refusal/impounding: MEA CPIOs routinely reject 48-hr s. 7(1) proviso unless imminent life-saving medical/humanitarian travel is shown (ordinary travel is not imminent threat to life/liberty under CIC rulings).",
        "pass_05": "Passport denied over pending FIR: Not an imminent threat to physical liberty/life under strict CIC s. 7(1) proviso precedent; hostile CPIO will reject 48-hr claim.",
        "pol_01": "Zero FIR refusal: Only qualifies for 48-hr proviso if ongoing imminent threat to life/physical safety; routine property/theft Zero FIR refusal will be rejected for 48-hr timeline.",
        "pol_07": "Threatened with repealed IPC/CrPC/66A: Unless currently arrested/detained, mere threat/notice does not automatically qualify for 48-hr proviso under CIC standards.",
        "tax_04": "GST arrest threat: Only qualifies for 48-hr proviso if person is actually detained/arrested; mere verbal threat during audit is typically rejected under s. 7(1) proviso.",
        "cons_01": "Electricity disconnection: Borderline—CIC/SICs routinely reject 48-hr Life & Liberty claims for utility disconnections unless medical life-support dependency or extreme vulnerability is documented.",
    }

    for r in rules:
        rid = r["id"]
        # Check s. 2(h) private authority risk in rti_authority
        auth = r["rti_authority"]
        if any(p in auth.lower() for p in ["private bank", "nodal officer", "bank's"]):
            s2h_private_authority_risks.append({
                "rule_id": rid,
                "rti_authority": auth,
                "issue": "Private banks/entities are NOT 'Public Authorities' under RTI Act s. 2(h); RTI can only be filed with Public Sector Banks (SBI/PNB/BoB etc.) or RBI/regulator.",
            })
        elif r["dept"] == "banking" and "public sector" not in auth.lower() and "rbi" in auth.lower():
            # Check if questions ask bank-specific internal logs that RBI doesn't hold!
            for qi, q in enumerate(r["rti_questions"], 1):
                if any(k in q.lower() for k in ["bank's board-approved", "my original property", "forensic/transaction audit trail", "nodal officer who reviewed"]):
                    s2h_private_authority_risks.append({
                        "rule_id": rid,
                        "q_num": qi,
                        "rti_authority": auth,
                        "question": q,
                        "issue": "Question asks for internal customer-account records of a bank; if citizen's bank is a PRIVATE bank (HDFC/ICICI/Axis/NBFC), it is NOT a Public Authority under RTI Act s. 2(h), and RBI does NOT hold individual branch audit trails/property deed locations!",
                    })

        # Check life & liberty flag
        if r.get("rti_life_liberty"):
            status = "JUSTIFIED" if rid in strict_life_liberty_ids else "OVERBROAD_RISK"
            life_liberty_audit.append({
                "rule_id": rid,
                "claim": r["claim"],
                "status": status,
                "note": questionable_life_liberty_reasons.get(rid, "Directly implicates physical detention, survival welfare, emergency healthcare, or imminent shelter destruction."),
            })

        # Audit each question
        for qi, q in enumerate(r["rti_questions"], 1):
            total_questions += 1
            ql = q.lower()

            # Allow "recorded reasons" / "recording reasons" / "written reasons" / "reasons recorded" / "demanded a reason"
            is_recorded_reason = bool(re.search(r"(recorded|recording|written)\s+reason|reasons?\s+recorded|demanded\s+a\s+reason", ql))

            for pat, msg in s2f_patterns:
                if pat.startswith(r"\breason") and is_recorded_reason:
                    continue
                if re.search(pat, ql):
                    s2f_violations.append({
                        "rule_id": rid,
                        "q_num": qi,
                        "question": q,
                        "trigger": msg,
                    })
                    break  # record primary s. 2(f) trigger per question

            for pat, msg in s8j_patterns:
                if re.search(pat, ql):
                    s8_1_j_risks.append({
                        "rule_id": rid,
                        "q_num": qi,
                        "question": q,
                        "trigger": msg,
                    })

            for pat, msg in s8h_patterns:
                if re.search(pat, ql):
                    s8_1_h_risks.append({
                        "rule_id": rid,
                        "q_num": qi,
                        "question": q,
                        "trigger": msg,
                    })

    # Check if any rule that SHOULD have rti_life_liberty=True is missing it (e.g., pol_02 FIR refusal for violent crime?)
    overbroad_ll = [x for x in life_liberty_audit if x["status"] == "OVERBROAD_RISK"]

    return {
        "total_questions_audited": total_questions,
        "s2f_violation_count": len(s2f_violations),
        "s2f_clean_pct": round(100.0 * (total_questions - len(s2f_violations)) / total_questions, 2),
        "s2f_violations": s2f_violations,
        "s8_1_j_risk_count": len(s8_1_j_risks),
        "s8_1_j_risks": s8_1_j_risks,
        "s8_1_h_risk_count": len(s8_1_h_risks),
        "s8_1_h_risks": s8_1_h_risks,
        "s2h_private_authority_risk_count": len(s2h_private_authority_risks),
        "s2h_private_authority_risks": s2h_private_authority_risks,
        "life_liberty_flagged_total": len(life_liberty_audit),
        "life_liberty_overbroad_count": len(overbroad_ll),
        "life_liberty_audit": life_liberty_audit,
    }


# ============================================================================
# 3. STREET-LEVEL SEARCH RECALL STRESS TEST (50 REAL CITIZEN QUERIES VIA NODE)
# ============================================================================
CITIZEN_QUERIES_50 = [
    # (query, expected_rule_or_repealed_ids_or_topic, panel)
    ("police took my bike key", ["rto_03"], "rules"),
    ("rto asking bribe", ["rto_05", "corr_01"], "rules"),
    ("cop wants 500 cash", ["rto_02"], "rules"),
    ("passport verification guy asking money", ["pass_01"], "rules"),
    ("police not filing fir", ["pol_01", "pol_02"], "rules"),
    ("hospital not giving dead body", ["inst_02"], "rules"),
    ("college not returning original marksheet", ["inst_01"], "rules"),
    ("loan app calling my contacts", ["bank_01"], "rules"),
    ("bank not giving property papers", ["bank_04"], "rules"),
    ("light cut without notice", ["cons_01"], "rules"),
    ("hotel asking aadhaar", ["inst_03"], "rules"),
    ("gst officer no din", ["tax_01"], "rules"),
    ("bulldozer notice", ["land_01"], "rules"),
    ("service charge restaurant", ["cons_02"], "rules"),
    ("mrp extra charge", ["cons_03"], "rules"),
    ("flight cancelled", ["cons_05"], "rules"),
    ("landlord deposit", [], "rules"),  # coverage gap test (rent/tenancy)
    ("employer not paying salary", [], "rules"),  # coverage gap test (labour/wages)
    ("pf not deposited", [], "rules"),  # coverage gap test (EPFO)
    ("panchayat bribe", ["land_05", "corr_01"], "rules"),
    ("tehsildar mutation", ["land_03"], "rules"),
    ("patwari", ["land_06"], "rules"),
    ("cantonment", [], "rules"),  # coverage gap test
    ("traffic challan twice", ["rto_06"], "rules"),
    ("women arrest night", ["pol_04"], "rules"),
    ("digilocker not accepted", ["rto_01"], "rules"),
    ("constable taking fine", ["rto_04", "rto_02"], "rules"),
    ("noc for car transfer", ["rto_07"], "rules"),
    ("married woman passport husband name", ["pass_03"], "rules"),
    ("passport stuck 21 days", ["pass_06"], "rules"),
    ("pending fir passport", ["pass_05"], "rules"),
    ("arrested more than 24 hours", ["pol_05"], "rules"),
    ("police not allowing lawyer", ["pol_06"], "rules"),
    ("sub registrar bribe", ["land_03"], "rules"),
    ("ration denied aadhaar fingerprint", ["land_04"], "rules"),
    ("birth certificate delay", ["land_05"], "rules"),
    ("gst raid no warrant", ["tax_02"], "rules"),
    ("gst officer forcing drc 03", ["tax_03"], "rules"),
    ("income tax refund adjusted", ["tax_05"], "rules"),
    ("upi fraud bank not refunding", ["bank_02"], "rules"),
    ("bank forcing insurance with loan", ["bank_03"], "rules"),
    ("cibil score wrong not fixing", ["bank_05"], "rules"),
    ("torn note bank refusing", ["bank_06"], "rules"),
    ("no return no refund defective", ["cons_04"], "rules"),
    ("jio airtel blocking port", ["cons_06"], "rules"),
    ("accident emergency hospital asking advance", ["inst_05"], "rules"),
    ("forced to pay bribe 7 days", ["corr_02"], "rules"),
    ("rti reply not received 30 days", ["corr_04"], "rules"),
    ("ipc 420", ["IPC 1860 s. 420"], "repealed"),
    ("66a", ["IT Act, 2000 s. 66A"], "repealed"),
]


def run_search_recall_node(script: str) -> dict:
    node_code = r"""
const fs = require('fs');
const html = fs.readFileSync(process.argv[1], 'utf8');
const scriptMatch = html.match(/<script>([\s\S]*?)<\/script>/);
const script = scriptMatch[1];

const rulesMatch = script.match(/const RULES_DATA = (\{[\s\S]*?\});\n/);
const repMatch = script.match(/const REPEALED_DATA = (\{[\s\S]*?\});\n/);
const RULES = JSON.parse(rulesMatch[1]).rules;
const REPEALED = JSON.parse(repMatch[1]).entries;

// Exact search logic copied verbatim from docs/index.html lines 1229-1240 & 1588-1594
function searchRules(query) {
  const q = (query || "").trim().toLowerCase();
  const terms = q ? q.split(/\s+/).filter(Boolean) : [];
  return RULES.filter(r => {
    if (!terms.length) return true;
    const hay = [
      r.claim, r.dept_label, r.law_citation, r.statutory_rule,
      r.sc_or_regulator_mandate, (r.keywords || []).join(" ")
    ].join(" ").toLowerCase();
    return terms.every(t => hay.includes(t));
  }).map(r => r.id);
}

function searchRepealed(query) {
  const q = (query || "").trim().toLowerCase();
  const terms = q ? q.split(/\s+/).filter(Boolean) : [];
  return REPEALED.filter(e => {
    if (!terms.length) return true;
    const hay = [e.old_law, e.topic, e.status, e.successor, e.note].join(" ").toLowerCase();
    return terms.every(t => hay.includes(t));
  }).map(e => e.old_law);
}

const queries = JSON.parse(process.argv[2]);
const out = queries.map(([q, expected, panel]) => {
  const hits = panel === "repealed" ? searchRepealed(q) : searchRules(q);
  const expectedFound = expected.length === 0 ? null : expected.some(e => hits.includes(e));
  return { query: q, panel, expected, hits, hit_count: hits.length, expected_found: expectedFound };
});
console.log(JSON.stringify(out));
"""
    res = subprocess.run(
        ["node", "-e", node_code, str(DOCS_HTML), json.dumps(CITIZEN_QUERIES_50)],
        capture_output=True, text=True, check=True,
    )
    results = json.loads(res.stdout)

    total = len(results)
    any_hit = sum(1 for r in results if r["hit_count"] > 0)
    zero_hits = [r for r in results if r["hit_count"] == 0]
    in_scope = [r for r in results if r["expected"]]
    in_scope_hits = [r for r in in_scope if r["expected_found"]]
    in_scope_zero = [r for r in in_scope if r["hit_count"] == 0]
    out_of_scope_gaps = [r["query"] for r in results if not r["expected"] and r["hit_count"] == 0]

    return {
        "total_queries": total,
        "any_hit_count": any_hit,
        "overall_nonzero_recall_pct": round(100.0 * any_hit / total, 2),
        "in_scope_queries": len(in_scope),
        "in_scope_expected_matched": len(in_scope_hits),
        "in_scope_recall_pct": round(100.0 * len(in_scope_hits) / len(in_scope), 2),
        "zero_hit_count": len(zero_hits),
        "zero_hit_queries": [r["query"] for r in zero_hits],
        "in_scope_zero_hit_queries": [
            {"query": r["query"], "expected": r["expected"]} for r in in_scope_zero
        ],
        "domain_coverage_gap_queries": out_of_scope_gaps,
        "detailed_results": results,
    }


# ============================================================================
# 4. FUNCTIONAL, SECURITY (XSS), DEADLINE EDGE-CASE & LIVE DEPLOYMENT AUDIT
# ============================================================================
def run_functional_xss_and_deadline_node() -> dict:
    node_harness = r"""
const fs = require('fs');
const vm = require('vm');

const html = fs.readFileSync(process.argv[1], 'utf8');
const scriptMatch = html.match(/<script>([\s\S]*?)<\/script>/);
const scriptSrc = scriptMatch[1];

// Minimal DOM mock capable of executing all JS in docs/index.html
function makeMockEnv() {
  const elements = new Map();
  function makeEl(id, tag = 'div') {
    const el = {
      id, tagName: tag.toUpperCase(),
      value: '', checked: false, textContent: '', innerHTML: '',
      children: [],
      classList: {
        _set: new Set(),
        add(c) { this._set.add(c); },
        remove(c) { this._set.delete(c); },
        toggle(c, force) {
          if (force === undefined) { if (this._set.has(c)) this._set.delete(c); else this._set.add(c); }
          else if (force) this._set.add(c); else this._set.delete(c);
        },
        contains(c) { return this._set.has(c); }
      },
      appendChild(child) { this.children.push(child); if (!this.value && child.value) this.value = child.value; },
      querySelector() { return makeEl('sub'); },
      select() {}, remove() {}, click() {}
    };
    return el;
  }
  const document = {
    getElementById(id) {
      if (!elements.has(id)) elements.set(id, makeEl(id));
      return elements.get(id);
    },
    createElement(tag) { return makeEl('', tag); },
    querySelectorAll() { return []; },
    body: { appendChild() {} },
    execCommand() {}
  };
  const ctx = {
    document,
    window: { scrollTo() {}, print() {} },
    navigator: { clipboard: { writeText: () => Promise.resolve() } },
    URL: { createObjectURL: () => 'blob:mock', revokeObjectURL() {} },
    Blob: class { constructor(parts) { this.parts = parts; } },
    setTimeout, clearTimeout, Date, Math, JSON, Set, Map, String, Array, Object, RegExp, console
  };
  vm.createContext(ctx);
  vm.runInContext(scriptSrc, ctx);
  return { ctx, document, elements };
}

const { ctx, document } = makeMockEnv();

// 4A. XSS Stress Test
const xssPayloads = [
  '<script>alert(1)<\/script>',
  '" onmouseover="alert(1)',
  '</textarea><svg onload=alert(1)>',
  '<img src=x onerror=alert(1)>',
  "' onclick='alert(1)"
];

const xssFindings = [];
for (const payload of xssPayloads) {
  // 1. Rule search (no-match branch interpolates q into innerHTML via esc(q))
  document.getElementById('search-input').value = payload;
  ctx.renderRules();
  const rulesHtml = document.getElementById('rules-list').innerHTML;
  if (rulesHtml.includes(payload)) {
    xssFindings.push({ surface: 'rules-list (search)', payload, unescaped: true });
  }

  // 2. Repealed search
  document.getElementById('rep-search').value = payload;
  ctx.renderRepealed();
  const repHtml = document.getElementById('rep-tbody').innerHTML;
  if (repHtml.includes(payload)) {
    xssFindings.push({ surface: 'rep-tbody (repealed search)', payload, unescaped: true });
  }

  // 3. RTI fields
  ['rti-authority', 'rti-name', 'rti-phone', 'rti-address', 'rti-ref', 'rti-officer', 'rti-questions'].forEach(id => {
    document.getElementById(id).value = payload;
  });
  ctx.updateRtiLetter();
  const rtiBannerHtml = document.getElementById('rti-portal-banner').innerHTML;
  if (rtiBannerHtml.includes(payload)) {
    xssFindings.push({ surface: 'rti-portal-banner', payload, unescaped: true });
  }
  // rti-preview uses textContent (safe against HTML injection)

  // 4. Corruption fields
  ['cor-name', 'cor-contact', 'cor-office', 'cor-amount', 'cor-evidence', 'cor-facts'].forEach(id => {
    document.getElementById(id).value = payload;
  });
  ctx.updateCorruptionDoc();
  const corBannerHtml = document.getElementById('cor-portal-banner').innerHTML;
  if (corBannerHtml.includes(payload)) {
    xssFindings.push({ surface: 'cor-portal-banner', payload, unescaped: true });
  }
}

// 4B. Check HTML/UI Runtime Bugs in rendered markup
document.getElementById('search-input').value = '';
ctx.renderRules();
const allCardsHtml = document.getElementById('rules-list').innerHTML;
// Bug check: onclick="copyRaw("...", 'Script copied')" -> broken double-quote attribute!
const brokenCopyButtons = (allCardsHtml.match(/onclick="copyRaw\("/g) || []).length;

// Bug check: renderRepealed() single-underscore replace & null lean_old_decl
document.getElementById('rep-search').value = '';
ctx.renderRepealed();
const allRepHtml = document.getElementById('rep-tbody').innerHTML;
const brokenUnderscoreStatuses = (allRepHtml.match(/struck down_and_repealed/g) || []).length;
const blankLeanOldDecls = (allRepHtml.match(/Lean:  \(/g) || []).length;

// 4C. 7-day PC Act s. 8(1) deadline calculator edge cases
const deadlineCases = [];
const todayIso = new Date().toISOString().slice(0, 10);
const [ty, tm, td] = todayIso.split('-').map(Number);
const todayPlus7 = new Date(Date.UTC(ty, tm - 1, td + 7)).toISOString().slice(0, 10);
const testDates = [
  { label: 'leap_year', input: '2024-02-25', expected_deadline: '2024-03-03' },
  { label: 'year_boundary', input: '2026-12-28', expected_deadline: '2027-01-04' },
  { label: 'past_date', input: '2020-01-01', expected_deadline: '2020-01-08' },
  { label: 'today', input: todayIso, expected_deadline: todayPlus7 },
  { label: 'empty_after_valid', input: '', expected_deadline: null }
];

for (const tc of testDates) {
  document.getElementById('bribe-date').value = tc.input;
  ctx.updateCorruptionDoc();
  const pillText = document.getElementById('bribe-deadline-pill').textContent;
  const dateMatch = pillText.match(/(\d{4}-\d{2}-\d{2})/);
  const actualDate = dateMatch ? dateMatch[1] : null;
  let passed = true;
  if (tc.expected_deadline && actualDate !== tc.expected_deadline) passed = false;
  if (tc.label === 'empty_after_valid' && dateMatch !== null) passed = false;
  deadlineCases.push({
    tz: process.env.TZ || 'system',
    label: tc.label,
    input: tc.input,
    expected_deadline: tc.expected_deadline,
    actual_deadline: actualDate,
    pill_text: pillText,
    passed
  });
}

console.log(JSON.stringify({
  xss_payloads_tested: xssPayloads.length,
  xss_injections_found: xssFindings.length,
  xss_findings: xssFindings,
  runtime_ui_bugs: {
    broken_copy_script_buttons_count: brokenCopyButtons,
    broken_underscore_status_count: brokenUnderscoreStatuses,
    blank_lean_old_decl_count: blankLeanOldDecls
  },
  deadline_cases: deadlineCases
}));
"""
    # Run in BOTH UTC and Asia/Kolkata (IST = UTC+05:30)!
    env_utc = os.environ.copy()
    env_utc["TZ"] = "UTC"
    res_utc = subprocess.run(
        ["node", "-e", node_harness, str(DOCS_HTML)],
        capture_output=True, text=True, check=True, env=env_utc,
    )
    data_utc = json.loads(res_utc.stdout)

    env_ist = os.environ.copy()
    env_ist["TZ"] = "Asia/Kolkata"
    res_ist = subprocess.run(
        ["node", "-e", node_harness, str(DOCS_HTML)],
        capture_output=True, text=True, check=True, env=env_ist,
    )
    data_ist = json.loads(res_ist.stdout)

    return {
        "xss_payloads_tested": data_utc["xss_payloads_tested"],
        "xss_injections_found": data_utc["xss_injections_found"],
        "xss_findings": data_utc["xss_findings"],
        "runtime_ui_bugs": data_utc["runtime_ui_bugs"],
        "deadline_calculator_utc": data_utc["deadline_cases"],
        "deadline_calculator_ist": data_ist["deadline_cases"],
    }


def audit_live_deployment() -> dict:
    local_bytes = DOCS_HTML.read_bytes()
    local_sha = hashlib.sha256(local_bytes).hexdigest()
    try:
        req = urllib.request.Request(LIVE_URL, headers={"User-Agent": "lean-indian-law-auditor/1.0"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            status = resp.status
            live_bytes = resp.read()
        live_sha = hashlib.sha256(live_bytes).hexdigest()
        return {
            "url": LIVE_URL,
            "http_status": status,
            "local_sha256": local_sha,
            "live_sha256": live_sha,
            "byte_for_byte_match": (local_sha == live_sha and len(local_bytes) == len(live_bytes)),
            "local_bytes": len(local_bytes),
            "live_bytes": len(live_bytes),
        }
    except Exception as e:
        return {
            "url": LIVE_URL,
            "http_status": None,
            "local_sha256": local_sha,
            "live_sha256": None,
            "byte_for_byte_match": False,
            "error": str(e),
        }


def audit_portal_urls(jurisdictions: list, rules_data: dict) -> dict:
    url_issues = []
    generic_homepages = []
    valid_gov_suffixes = (".gov.in", ".nic.in", ".org.in")

    for j in jurisdictions:
        url = j.get("rti_portal", "")
        parsed = urllib.parse.urlparse(url)
        if parsed.scheme != "https" or not parsed.netloc:
            url_issues.append({"code": j["code"], "name": j["name"], "url": url, "issue": "Not valid HTTPS URL"})
        elif not parsed.netloc.endswith(valid_gov_suffixes):
            url_issues.append({"code": j["code"], "name": j["name"], "url": url, "issue": "Unexpected non-gov/nic domain"})
        if not any(k in parsed.netloc for k in ["rti", "jaankari", "tsic", "wbic"]):
            generic_homepages.append({"code": j["code"], "name": j["name"], "url": url})

    rule_portal_issues = []
    for r in rules_data["rules"]:
        url = r.get("escalation_portal_url", "")
        parsed = urllib.parse.urlparse(url)
        if parsed.scheme != "https" or not parsed.netloc:
            rule_portal_issues.append({"rule_id": r["id"], "url": url, "issue": "Invalid HTTPS URL"})

    return {
        "total_jurisdictions": len(jurisdictions),
        "invalid_jurisdiction_urls": len(url_issues),
        "jurisdiction_url_issues": url_issues,
        "generic_state_homepages_not_dedicated_rti": generic_homepages,
        "total_rule_escalation_urls": len(rules_data["rules"]),
        "invalid_rule_escalation_urls": len(rule_portal_issues),
        "rule_portal_issues": rule_portal_issues,
    }


def main():
    rules_data = json.loads(RULES_JSON.read_text(encoding="utf-8"))
    repealed_data = json.loads(REPEALED_JSON.read_text(encoding="utf-8"))
    html_text = DOCS_HTML.read_text(encoding="utf-8")
    lean_text = RULES_LEAN.read_text(encoding="utf-8")
    script = extract_script_from_html(html_text)
    jurisdictions = extract_jurisdictions(script)

    print("[1/5] Running Legal Accuracy & Nuance Audit (54 rules + 45 repealed + webapp)...")
    legal = audit_legal_accuracy(rules_data, repealed_data, html_text, lean_text)

    print("[2/5] Running RTI Act 2005 Non-Rejectability Audit (~216 questions)...")
    rti = audit_rti_questions(rules_data)

    print("[3/5] Running Street-Level Search Recall Stress Test (50 citizen queries in Node)...")
    search = run_search_recall_node(script)

    print("[4/5] Running XSS, UI Runtime Bugs & 7-Day Deadline Edge-Case Tests (UTC + IST)...")
    func_sec = run_functional_xss_and_deadline_node()

    print("[5/5] Verifying Live GitHub Pages Deployment & Auditing 37 Jurisdiction RTI URLs...")
    live = audit_live_deployment()
    urls = audit_portal_urls(jurisdictions, rules_data)

    report = {
        "auditor": "pt-citizen-webapp",
        "summary": {
            "legal_findings_total": legal["findings_count"],
            "legal_severity_counts": legal["severity_counts"],
            "lean_json_sync_ok": legal["lean_json_sync_ok"],
            "rti_questions_total": rti["total_questions_audited"],
            "rti_s2f_violations": rti["s2f_violation_count"],
            "rti_s2f_clean_pct": rti["s2f_clean_pct"],
            "rti_s8_1_j_risks": rti["s8_1_j_risk_count"],
            "rti_s8_1_h_risks": rti["s8_1_h_risk_count"],
            "rti_s2h_private_entity_risks": rti["s2h_private_authority_risk_count"],
            "rti_life_liberty_overbroad": rti["life_liberty_overbroad_count"],
            "search_50_overall_recall_pct": search["overall_nonzero_recall_pct"],
            "search_in_scope_recall_pct": search["in_scope_recall_pct"],
            "search_zero_hit_count": search["zero_hit_count"],
            "xss_injections_found": func_sec["xss_injections_found"],
            "broken_copy_script_buttons": func_sec["runtime_ui_bugs"]["broken_copy_script_buttons_count"],
            "broken_underscore_status_rows": func_sec["runtime_ui_bugs"]["broken_underscore_status_count"],
            "blank_lean_old_decl_rows": func_sec["runtime_ui_bugs"]["blank_lean_old_decl_count"],
            "deadline_utc_failures": sum(1 for c in func_sec["deadline_calculator_utc"] if not c["passed"]),
            "deadline_ist_failures": sum(1 for c in func_sec["deadline_calculator_ist"] if not c["passed"]),
            "live_http_200": live.get("http_status") == 200,
            "live_sha256_match": live.get("byte_for_byte_match"),
            "invalid_jurisdiction_urls": urls["invalid_jurisdiction_urls"],
            "generic_state_homepages": len(urls["generic_state_homepages_not_dedicated_rti"]),
        },
        "audit_1_legal_accuracy": legal,
        "audit_2_rti_non_rejectability": rti,
        "audit_3_search_recall_50": search,
        "audit_4_functional_xss_deadline": func_sec,
        "audit_5_live_deployment": live,
        "audit_6_portal_urls": urls,
    }

    RESULTS_OUT.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("\n=== AUDIT SUMMARY ===")
    print(json.dumps(report["summary"], indent=2))
    print(f"\nFull structured report written to {RESULTS_OUT}")


if __name__ == "__main__":
    main()
