#!/usr/bin/env python3
"""
Generator for the Kernel-Verified Citizen Rights & Authority-Check Engine
in `lean-indian-law`.

Reads:
  - build/lean_meta/central_index.json
  - build/const/const_index.json

Writes:
  - IndianLaw/CitizenRights/Rules.lean
  - IndianLaw/CitizenRights.lean
  - build/citizen/rules_verified.json
  - build/citizen/repealed_lookup.json

Every single statutory and constitutional citation across all 58 citizen
authority checks is resolved to a real compiled `Sec` declaration in
`IndianLaw.Central.*` or `IndianLaw.Const.*` and verified `.inForce` by
Lean 4's kernel (`by decide +kernel`, zero `sorry`, zero `native_decide`,
zero custom axioms).
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
CENTRAL_INDEX_PATH = ROOT / "build" / "lean_meta" / "central_index.json"
CONST_INDEX_PATH = ROOT / "build" / "const" / "const_index.json"

RULES_LEAN_PATH = ROOT / "IndianLaw" / "CitizenRights" / "Rules.lean"
CITIZEN_ROOT_LEAN_PATH = ROOT / "IndianLaw" / "CitizenRights.lean"
OUT_DIR = ROOT / "build" / "citizen"
RULES_JSON_PATH = OUT_DIR / "rules_verified.json"
REPEALED_JSON_PATH = OUT_DIR / "repealed_lookup.json"

# Canonical Act IDs in central_index.json
MV_1988 = "/in/central/IND_central_1798"          # Motor Vehicles Act, 1988
IT_2000 = "/in/central/IND_central_1999"          # Information Technology Act, 2000
PC_1988 = "/in/central/IND_central_1558"          # Prevention of Corruption Act, 1988
PASS_1967 = "/in/central/IND_central_1372"        # Passports Act, 1967
BNS_2023 = "/in/central/IND_central_20062"        # Bharatiya Nyaya Sanhita, 2023
BNSS_2023 = "/in/central/IND_central_20099"       # Bharatiya Nagarik Suraksha Sanhita, 2023
BSA_2023 = "/in/central/IND_central_20063"        # Bharatiya Sakshya Adhiniyam, 2023
REG_1908 = "/in/central/IND_central_2190"         # Registration Act, 1908
AADHAAR_2016 = "/in/central/IND_central_2160"     # Aadhaar Act, 2016
RTI_2005 = "/in/central/IND_central_2065"         # Right to Information Act, 2005
ITAX_1961 = "/in/central/IND_central_2435"        # Income-tax Act, 1961
CGST_2017 = "/in/central/IND_central_15689"       # Central Goods and Services Tax Act, 2017
RBI_1934 = "/in/central/IND_central_2398"         # Reserve Bank of India Act, 1934
BR_1949 = "/in/central/IND_central_1885"          # Banking Regulation Act, 1949
CPA_2019 = "/in/central/IND_central_15256"        # Consumer Protection Act, 2019
ELEC_2003 = "/in/central/IND_central_2058"        # Electricity Act, 2003
CEA_2010 = "/in/central/IND_central_2048"         # Clinical Establishments Act, 2010
DPDP_2023 = "/in/central/IND_central_22037"       # Digital Personal Data Protection Act, 2023
LOKPAL_2013 = "/in/central/IND_central_2122"      # Lokpal and Lokayuktas Act, 2013
TELECOM_2023 = "/in/central/IND_central_20101"    # Telecommunications Act, 2023
COMP_2013 = "/in/central/IND_central_2114"        # Companies Act, 2013
FEMA_1999 = "/in/central/IND_central_1988"        # Foreign Exchange Management Act, 1999
CCI_2002 = "/in/central/IND_central_2010"         # Competition Act, 2002
TPA_1882 = "/in/central/IND_central_2338"         # Transfer of Property Act, 1882
WAGES_2019 = "/in/central/IND_central_15793"      # Code on Wages, 2019
EPF_1952 = "/in/central/IND_central_2152"         # Employees' Provident Funds and Miscellaneous Provisions Act, 1952
CANTON_2006 = "/in/central/IND_central_2066"      # Cantonments Act, 2006

DEPT_LABELS = {
    "rto": "RTO & Traffic Police",
    "passport": "Passport Office (PSK) & Police Verification",
    "police": "Police Station, FIR & Arrest",
    "land": "Municipal, Land, Sub-Registrar, Tehsildar & Cantonments",
    "tax": "Income Tax, GST & Customs",
    "banking": "Banks, RBI, Loan Apps & Recovery Agents",
    "consumer": "Electricity, Telecom, Airlines & Consumer",
    "institutions": "Colleges, Hospitals, Landlords, Employers & Private Aadhaar",
    "corruption": "Bribery, Public Servants & RTI Refusals",
}

RTI_S6 = ("central", f"{RTI_2005}/s6", "1")
RTI_S7 = ("central", f"{RTI_2005}/s7", "1")


def C(act: str, sec: str, sub: str = "") -> tuple[str, str, str]:
    return ("central", f"{act}/s{sec}", sub)


def K(art: str, sub: str = "") -> tuple[str, str, str]:
    return ("const", art, sub)


CHECKS: list[dict[str, Any]] = [
    # =========================================================================
    # 1. RTO & TRAFFIC POLICE (7 checks)
    # =========================================================================
    {
        "id": "rto_01",
        "dept": "rto",
        "verdict": "illegal",
        "claim": "Traffic officer refuses DigiLocker / mParivahan digital Driving Licence or RC and demands physical original",
        "keywords": ["digilocker", "mparivahan", "driving licence", "rc", "traffic police", "digital", "original", "challan"],
        "primary_ref": C(MV_1988, "130", "1"),
        "secondary_refs": [C(IT_2000, "4")],
        "rti_ref": RTI_S6,
        "law_citation": "Motor Vehicles Act, 1988 s. 130 + Information Technology Act, 2000 s. 4 + CMVR Rule 139 (MoRTH Advisory 2018)",
        "statutory_rule": "Under s. 130 of the Motor Vehicles Act, 1988 read with s. 4 of the IT Act, 2000 and amended Rule 139 of the Central Motor Vehicles Rules, 1989, electronic records of DL, RC, Insurance, and PUC stored in DigiLocker or mParivahan are legally at par with original physical documents.",
        "sc_or_regulator_mandate": "MoRTH Standard Operating Procedure (No. RT-11036/64/2017-MVL, Aug/Nov 2018) mandates all State Transport & Traffic Police departments to accept DigiLocker/mParivahan documents and prohibits seizing physical copies when digital records are verifiable.",
        "what_to_say": "Sir, under Rule 139 of CMVR and s. 4 of the IT Act, 2000, my DigiLocker/mParivahan document is legally valid at par with the original. Please verify the QR code on your e-Challan device; if you still wish to fine me, please issue an official e-Challan stating the exact section.",
        "do_not": "Do not hand over cash without a receipt, do not argue aggressively, and do not surrender your phone unlocked—hold the screen up so the officer can scan the QR code.",
        "officer_penalty": "Departmental disciplinary action for violating MoRTH SOP; wrongful challan is quashable in Virtual Traffic Court / Lok Adalat; demanding cash attracts PC Act s. 7 / s. 7A (3–7 years jail).",
        "rti_authority": "Public Information Officer, Office of the Deputy Commissioner of Police (Traffic) / State Transport Commissioner",
        "rti_questions": [
            "Please provide a copy of the latest departmental circular or standing order issued to traffic personnel regarding acceptance of DigiLocker and mParivahan electronic documents under CMVR Rule 139.",
            "Please confirm whether traffic personnel on duty at the specified location and date were equipped with e-Challan / QR verification devices.",
            "Please provide the name, designation, and buckle number of the officer who issued challan / intercepted vehicle at the specified time and location.",
            "Please provide the number of complaints received in the last 12 months regarding refusal of DigiLocker/mParivahan documents and action taken thereon.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "Parivahan e-Challan Grievance / State Traffic Police Portal",
        "escalation_portal_url": "https://echallan.parivahan.gov.in/",
        "bribe_relevant": True,
    },
    {
        "id": "rto_02",
        "dept": "rto",
        "verdict": "illegal",
        "claim": "Traffic cop demands cash on the spot without issuing an official receipt or e-Challan",
        "keywords": ["cash", "bribe", "no receipt", "echallan", "traffic cop", "spot fine", "compounding", "challan"],
        "primary_ref": C(MV_1988, "200", "1"),
        "secondary_refs": [C(PC_1988, "7A"), C(PC_1988, "13")],
        "rti_ref": RTI_S6,
        "law_citation": "Motor Vehicles Act, 1988 s. 200 + Prevention of Corruption Act, 1988 s. 7 / s. 7A / s. 13",
        "statutory_rule": "Under s. 200 of the Motor Vehicles Act, 1988, on-the-spot compounding of traffic offences can ONLY be collected by an authorized officer against an official numbered receipt or digital e-Challan. Collecting cash without an official receipt is illegal gratification / criminal misconduct.",
        "sc_or_regulator_mandate": "State Traffic Police SOPs and MoRTH e-Challan directives mandate cashless/POS or numbered receipt compounding; taking money off-the-record is a cognizable corruption offence under the Prevention of Corruption Act, 1988.",
        "what_to_say": "I am happy to pay the statutory compounding fee, Sir, provided you issue an official e-Challan or numbered government receipt on the spot. Without an official receipt, I will contest or pay online via Parivahan.",
        "do_not": "Do not slip cash into the officer's hand or pocket—paying a voluntary bribe is also an offence under PC Act s. 8 (unless coerced and reported within 7 days).",
        "officer_penalty": "3 to 7 years imprisonment + fine under Prevention of Corruption Act, 1988 s. 7 / s. 7A, plus immediate suspension and dismissal from service.",
        "rti_authority": "Public Information Officer, Office of the DCP (Traffic) & State Anti-Corruption Bureau (ACB)",
        "rti_questions": [
            "Please provide the duty roster showing the names, ranks, and buckle numbers of traffic personnel posted at the specified junction on the specified date and time.",
            "Please provide the total number of e-Challans and manual receipt challans issued at that junction during the specified 2-hour window.",
            "Please provide a copy of the standing order specifying whether traffic personnel are permitted to collect cash without issuing a printed POS / e-Challan receipt.",
            "Please provide the designation and contact details of the supervisory officer responsible for auditing spot-fine collections at that traffic circle.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "CPGRAMS / State Anti-Corruption Bureau (ACB) / Parivahan",
        "escalation_portal_url": "https://pgportal.gov.in/",
        "bribe_relevant": True,
    },
    {
        "id": "rto_03",
        "dept": "rto",
        "verdict": "illegal",
        "claim": "Traffic constable snatches vehicle keys or detains vehicle without a written seizure memo or legal ground",
        "keywords": ["keys", "snatch", "seize", "impound", "detain vehicle", "constable", "seizure memo", "towing"],
        "primary_ref": C(MV_1988, "207", "1"),
        "secondary_refs": [C(MV_1988, "130", "1")],
        "rti_ref": RTI_S6,
        "law_citation": "Motor Vehicles Act, 1988 s. 207 + s. 130",
        "statutory_rule": "Under s. 207 of the Motor Vehicles Act, 1988, a vehicle may be seized/detained ONLY by an authorized officer (not a mere constable) when driven without a valid licence, registration, permit, or in violation of permit conditions—and a formal seizure memo must be issued. Snatching keys from the ignition has zero statutory backing.",
        "sc_or_regulator_mandate": "Multiple High Courts and State Traffic Police standing orders (including Delhi, Bengaluru, Mumbai Traffic Police circulars) explicitly prohibit constables from pulling keys out of vehicles or manhandling motorists.",
        "what_to_say": "Sir, under s. 207 of the Motor Vehicles Act, only an authorized officer can detain a vehicle on specific statutory grounds with a written seizure memo. Please do not pull my keys; please state your rank and issue an e-Challan or formal seizure memo.",
        "do_not": "Do not physically grab the officer or speed away—record the interaction calmly on video from a safe distance and note the officer's name plate/buckle number.",
        "officer_penalty": "Departmental inquiry for abuse of power; wrongful restraint under BNS 2023 s. 126; disobeying law with intent to cause injury under BNS 2023 s. 198 (up to 1 year jail).",
        "rti_authority": "Public Information Officer, Office of the DCP (Traffic) / Superintendent of Police",
        "rti_questions": [
            "Please provide a copy of the state notification specifying the minimum rank of police/transport officers authorized to seize or detain a motor vehicle under s. 207 of the Motor Vehicles Act, 1988.",
            "Please provide a copy of any departmental circular or SOP permitting or prohibiting traffic constables from removing keys from a motorist's vehicle.",
            "Please provide a copy of the seizure memo, if any, recorded for my vehicle registration number on the specified date.",
            "Please provide the CCTV/bodycam footage retention policy for the specified traffic junction and preserve the footage for the specified time window.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "State Police Citizen Portal / CPGRAMS",
        "escalation_portal_url": "https://pgportal.gov.in/",
        "bribe_relevant": True,
    },
    {
        "id": "rto_04",
        "dept": "rto",
        "verdict": "conditional",
        "claim": "Traffic cop below ASI/SI rank tries to issue an on-the-spot compounding fine without state authorization",
        "keywords": ["constable", "head constable", "asi", "si", "rank", "star", "compounding", "challan", "authorized"],
        "primary_ref": C(MV_1988, "200", "1"),
        "secondary_refs": [C(MV_1988, "130", "1")],
        "rti_ref": RTI_S6,
        "law_citation": "Motor Vehicles Act, 1988 s. 200(1)",
        "statutory_rule": "Under s. 200(1) of the Motor Vehicles Act, 1988, ONLY officers specifically authorized by State Government Gazette notification (typically Assistant Sub-Inspector [ASI] / Sub-Inspector [SI] with stars on shoulder, or notified Traffic Head Constables for specified minor offences) can compound traffic offences on the spot. An unauthorized constable can only note the vehicle number or call an authorized officer.",
        "sc_or_regulator_mandate": "State Gazette notifications under s. 200 MV Act strictly limit compounding authority by rank; a challan compounded by an unnotified rank is without jurisdiction (coram non judice).",
        "what_to_say": "Sir, under s. 200 of the Motor Vehicles Act, on-the-spot compounding requires an officer authorized by State Gazette notification. May I politely check your rank/designation, or can an ASI/SI issue the official e-Challan?",
        "do_not": "Do not assume every Head Constable is unauthorized in every state—some states notify Head Constables for select offences; always ask for an official e-Challan showing the issuing officer's ID.",
        "officer_penalty": "Challan issued without jurisdiction is voidable in Traffic Court; unauthorized collection of money is criminal misconduct under PC Act s. 13.",
        "rti_authority": "Public Information Officer, State Transport Department / Office of the DCP (Traffic)",
        "rti_questions": [
            "Please provide a certified copy of the current State Government Gazette notification under s. 200(1) of the Motor Vehicles Act, 1988 specifying the ranks of officers authorized to compound offences.",
            "Please confirm the rank and authorization status under s. 200 MV Act of the officer bearing the specified name/buckle number who issued my challan.",
            "Please provide a certified copy of any departmental circular or standing order specifying whether a Traffic Constable or Home Guard is empowered to collect spot fines or issue compounding challans independently.",
            "Please provide the procedure to contest and cancel a challan issued by an officer lacking s. 200 statutory authorization.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "Parivahan e-Challan Grievance Portal",
        "escalation_portal_url": "https://echallan.parivahan.gov.in/",
        "bribe_relevant": True,
    },
    {
        "id": "rto_05",
        "dept": "rto",
        "verdict": "illegal",
        "claim": "RTO official demands an 'agent / tout fee' or refuses a direct online Parivahan / Sarathi application",
        "keywords": ["rto", "agent", "tout", "broker", "sarathi", "parivahan", "driving licence", "registration", "fee", "bribe"],
        "primary_ref": C(MV_1988, "9", "1"),
        "secondary_refs": [C(MV_1988, "41", "1"), C(PC_1988, "7A")],
        "rti_ref": RTI_S6,
        "law_citation": "Motor Vehicles Act, 1988 s. 9 & s. 41 + Prevention of Corruption Act, 1988 s. 7 / s. 7A",
        "statutory_rule": "Under s. 9 (grant of driving licence) and s. 41 (vehicle registration) of the Motor Vehicles Act, 1988, every citizen has the statutory right to apply directly to the licensing/registering authority on payment of only the prescribed government fee. No law recognizes 'RTO agents' or allows officials to reject direct Parivahan/Sarathi applications.",
        "sc_or_regulator_mandate": "MoRTH Faceless Services (Contactless Parivahan/Sarathi Aadhaar-authenticated services) allow 18+ RTO services online without visiting the RTO; demanding a middleman/tout is a direct offence under PC Act s. 7A (taking undue advantage to influence a public servant).",
        "what_to_say": "I have applied directly on Parivahan/Sarathi and paid the official government fee. Please point out any deficiency in my application in writing on the portal—I will not route my application through any tout or private agent.",
        "do_not": "Do not hand over original documents or cash to touts standing outside the RTO gate—get a printed application acknowledgement number from the official counter or portal.",
        "officer_penalty": "3 to 7 years imprisonment under PC Act s. 7 / s. 7A for both the RTO official and the middleman/tout, plus vigilance inquiry by State Transport Commissioner.",
        "rti_authority": "Public Information Officer, Regional Transport Office (RTO) / State Transport Commissioner",
        "rti_questions": [
            "Please provide the current day-by-day processing status and officer-wise file movement log of my Parivahan/Sarathi application number.",
            "Please state the specific statutory deficiency, if any, recorded in writing for delaying or refusing my application.",
            "Please provide a copy of the Citizen Charter timeline for issuance of Driving Licence / RC / transfer at this RTO.",
            "Please provide a certified copy of the official schedule of government fees applicable to my service and any departmental circular regarding the role of private agents or intermediaries.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "Parivahan Grievance / CPGRAMS / State Transport Vigilance",
        "escalation_portal_url": "https://parivahan.gov.in/",
        "bribe_relevant": True,
    },
    {
        "id": "rto_06",
        "dept": "rto",
        "verdict": "illegal",
        "claim": "Traffic police fines you twice in the same day for the exact same helmet or document offence",
        "keywords": ["twice", "double challan", "same day", "helmet", "duplicate", "fine", "repeat", "receipt"],
        "primary_ref": C(MV_1988, "129"),
        "secondary_refs": [C(MV_1988, "177"), C(MV_1988, "200", "1")],
        "rti_ref": RTI_S6,
        "law_citation": "Motor Vehicles Act, 1988 s. 129, s. 177 & s. 200(2) + State Traffic Police Circulars",
        "statutory_rule": "Under s. 200(2) of the Motor Vehicles Act, 1988, once an offence is compounded, no further proceeding shall be taken against the offender in respect of that same offence. A compounding receipt for a single-day helmet or missing-document violation protects you from being fined repeatedly for the same continuing trip on that calendar day (barring a fresh distinct violation like jumping a red light or speeding).",
        "sc_or_regulator_mandate": "MoRTH / State Traffic Police circulars recognize same-day challan receipts for non-carrying of helmet/documents to allow the motorist to return home/procure the item without repeated harassment.",
        "what_to_say": "Sir, I have already been issued and paid an official challan today for this exact offence—here is the e-Challan receipt with timestamp. Under s. 200(2) MV Act, a compounded offence cannot be penalized again for the same trip.",
        "do_not": "Do not rely on an earlier challan to commit fresh active violations (like signal jumping, wrong-side driving, or overspeeding)—those are separate offences and can be fined again.",
        "officer_penalty": "Duplicate challan is liable to be cancelled via Parivahan Grievance / Virtual Traffic Court; intentional harassment attracts departmental action.",
        "rti_authority": "Public Information Officer, Office of the DCP (Traffic) / State Traffic Police",
        "rti_questions": [
            "Please provide copies of both challans issued to my vehicle registration number on the specified date along with exact timestamps and location coordinates.",
            "Please provide the departmental standing order regarding issuance of multiple challans on the same calendar day for the same helmet/document offence.",
            "Please provide the status of my grievance request for cancellation/refund of the duplicate challan.",
            "Please provide the name and designation of the authority empowered to cancel duplicate e-Challans in this jurisdiction.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "Parivahan e-Challan Grievance / Virtual Traffic Court",
        "escalation_portal_url": "https://echallan.parivahan.gov.in/",
        "bribe_relevant": False,
    },
    {
        "id": "rto_07",
        "dept": "rto",
        "verdict": "illegal",
        "claim": "RTO refuses inter-state vehicle NOC or re-registration within statutory timeline without written reason",
        "keywords": ["noc", "inter-state", "re-registration", "rto", "transfer", "form 28", "road tax", "state"],
        "primary_ref": C(MV_1988, "48", "1"),
        "secondary_refs": [C(MV_1988, "47", "1")],
        "rti_ref": RTI_S6,
        "law_citation": "Motor Vehicles Act, 1988 s. 47 & s. 48",
        "statutory_rule": "Under s. 48(3) of the Motor Vehicles Act, 1988, the registering authority MUST grant or refuse a No Objection Certificate (NOC) within 30 days of receipt of Form 28, and any refusal MUST record reasons in writing. Under s. 48(4), if no communication is received within 30 days, the authority is deemed to have granted the NOC!",
        "sc_or_regulator_mandate": "Section 48(4) MV Act creates a statutory 'deemed grant' after 30 days—an RTO cannot sit silently on an NOC file indefinitely.",
        "what_to_say": "Sir, under s. 48(3) and s. 48(4) of the Motor Vehicles Act, 1988, an NOC must be decided within 30 days with written reasons for any refusal, failing which it is deemed granted. Please update my Vahan application status in writing.",
        "do_not": "Do not pay unofficial 'clearance fees' to speed up NOC verification—always submit Form 28 online via Vahan so your 30-day statutory clock is timestamped.",
        "officer_penalty": "Departmental action for dereliction of statutory duty under State Right to Public Services Act; writ of mandamus before High Court; PC Act s. 7A if bribe demanded.",
        "rti_authority": "Public Information Officer, Regional Transport Office (RTO)",
        "rti_questions": [
            "Please provide the exact date of receipt of my Form 28 NOC / re-registration application and its current file movement status on Vahan.",
            "Please provide a copy of the written order with recorded reasons, if my NOC was refused under s. 48(3) of the Motor Vehicles Act, 1988.",
            "Please provide a certified copy of the file notings and status record showing whether my Form 28 application crossed the 30-day statutory period under s. 48(4) MV Act without a communicated refusal order.",
            "Please provide the name and designation of the officer responsible for pending verification beyond the Citizen Charter timeline.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "Vahan Citizen Portal / CPGRAMS",
        "escalation_portal_url": "https://vahan.parivahan.gov.in/",
        "bribe_relevant": True,
    },

    # =========================================================================
    # 2. PASSPORT OFFICE (PSK) & POLICE VERIFICATION (6 checks)
    # =========================================================================
    {
        "id": "pass_01",
        "dept": "passport",
        "verdict": "illegal",
        "claim": "Police verification officer asks for 'chai-pani' / bribe or asks you to visit the police station with cash",
        "keywords": ["passport", "police verification", "bribe", "chai pani", "cash", "police station", "psk", "mPassport"],
        "primary_ref": C(PASS_1967, "5"),
        "secondary_refs": [C(PC_1988, "7A"), C(PC_1988, "8", "1")],
        "rti_ref": RTI_S6,
        "law_citation": "Passports Act, 1967 s. 5 + Prevention of Corruption Act, 1988 s. 7 / s. 7A / s. 8",
        "statutory_rule": "Under s. 5 of the Passports Act, 1967, police verification is a free statutory duty already covered by the passport application fee paid to MEA. Demanding any money, gift, or 'chai-pani' for submitting a 'Clear' Police Verification Report (PVR) is a non-bailable corruption offence.",
        "sc_or_regulator_mandate": "MEA mPassport Police App guidelines mandate doorstep digital verification at the applicant's address within 5–15 days; zero fee is payable to the verifying police officer.",
        "what_to_say": "Sir, all prescribed passport fees have already been paid online to MEA. All my identity and address documents are ready for your mPassport Police App verification. I cannot pay any cash.",
        "do_not": "Do not pay 'chai-pani' out of fear of an 'Adverse' report—if an officer threatens an adverse report for non-payment, immediately record/document it and report to the State ACB / SP / RPO Grievance Portal.",
        "officer_penalty": "3 to 7 years imprisonment + fine under Prevention of Corruption Act s. 7 / s. 7A; filing a maliciously false adverse PVR attracts BNS 2023 s. 198 (public servant disobeying law to cause injury).",
        "rti_authority": "Public Information Officer, Office of the Superintendent of Police / DCP (Special Branch / Passport Cell) & Regional Passport Officer",
        "rti_questions": [
            "Please provide the exact date on which my Passport File Number was received by the Police Station / Special Branch for verification and the date it was uploaded on the mPassport Police App.",
            "Please provide the name, rank, and buckle number of the police officer assigned to conduct my passport verification.",
            "Please provide a certified copy of the Police Verification Report (PVR) submitted to the Regional Passport Office in my file.",
            "Please confirm whether any fee or charge is legally payable by a passport applicant to the police department during passport verification.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "Passport Seva Grievance / CPGRAMS / State ACB",
        "escalation_portal_url": "https://portal2.passportindia.gov.in/",
        "bribe_relevant": True,
    },
    {
        "id": "pass_02",
        "dept": "passport",
        "verdict": "illegal",
        "claim": "RPO / PSK refuses or impounds passport without recording written reasons or giving a hearing",
        "keywords": ["passport", "impound", "refuse", "revoke", "rpo", "psk", "written reasons", "maneka gandhi", "hearing"],
        "primary_ref": C(PASS_1967, "5", "3"),
        "secondary_refs": [C(PASS_1967, "10", "3"), K("21")],
        "rti_ref": RTI_S6,
        "law_citation": "Passports Act, 1967 s. 5(3) & s. 10(3),(5) + Constitution of India Art. 21",
        "statutory_rule": "Under s. 5(3) and s. 10(5) of the Passports Act, 1967, whenever a passport authority refuses, impounds, or revokes a passport, it MUST record a brief statement of its reasons in writing and furnish a copy to the applicant on demand (except narrow national-security grounds). Verbal refusal at a counter is illegal.",
        "sc_or_regulator_mandate": "In Maneka Gandhi v. Union of India (1978 AIR 597, 7-Judge Constitution Bench), the Supreme Court held that the right to travel abroad is part of personal liberty under Art. 21, and no passport can be impounded or refused without fair procedure, recorded reasons, and an opportunity of hearing (audi alteram partem).",
        "what_to_say": "Under s. 5(3) / s. 10(5) of the Passports Act, 1967 and Art. 21 (Maneka Gandhi v. UOI), I am legally entitled to a written order recording the exact statutory reasons for refusal/impounding and an opportunity to be heard.",
        "do_not": "Do not leave the PSK/RPO accepting an oral 'application rejected'—insist on the printed Acknowledgement / Deficiency Letter or written refusal order.",
        "officer_penalty": "Order without recorded reasons or hearing is quashed by the High Court under Art. 226; statutory appeal lies under Passports Act s. 11 to the Chief Passport Officer.",
        "rti_authority": "Central Public Information Officer (CPIO), Regional Passport Office (RPO), Ministry of External Affairs",
        "rti_questions": [
            "Please provide a certified copy of the written order recording reasons under s. 5(3) or s. 10(5) of the Passports Act, 1967 for refusing/impounding my passport application.",
            "Please provide copies of all file notings, show-cause notices issued, and internal remarks on my Passport File Number.",
            "Please confirm whether an opportunity of personal hearing or written representation was granted prior to the adverse decision.",
            "Please provide the name, designation, and address of the Appellate Authority under s. 11 of the Passports Act, 1967.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "Passport Seva Grievance / MADAD / CPGRAMS",
        "escalation_portal_url": "https://portal2.passportindia.gov.in/",
        "bribe_relevant": False,
    },
    {
        "id": "pass_03",
        "dept": "passport",
        "verdict": "illegal",
        "claim": "PSK demands marriage certificate or husband's NOC / surname change for a married woman's passport",
        "keywords": ["marriage certificate", "married woman", "husband", "noc", "surname", "maiden name", "passport", "psk"],
        "primary_ref": C(PASS_1967, "5"),
        "secondary_refs": [K("14"), K("21")],
        "rti_ref": RTI_S6,
        "law_citation": "Passports Act, 1967 s. 5 + Constitution Art. 14 & Art. 21 + MEA Passport Rules Amendment (Dec 2016)",
        "statutory_rule": "Under MEA's liberalized Passport Rules (Dec 2016) issued under the Passports Act, 1967, married applicants are NOT required to produce a Marriage Certificate or Annexure K, nor is a woman required to change her maiden surname or obtain her husband's consent/NOC to apply for or renew a passport.",
        "sc_or_regulator_mandate": "MEA Official Notification (23 Dec 2016) abolished the requirement of Marriage Certificate/Annexure K for spouse name endorsement and confirmed that divorced/separated women need not provide spouse name or divorce decree to obtain a passport.",
        "what_to_say": "Under MEA's December 2016 Passport Rules notification, neither a marriage certificate nor husband's NOC/surname change is mandatory for a passport. Please check the MEA Document Advisor and process my application under my chosen legal name.",
        "do_not": "Do not submit forged affidavits or rush to change your maiden surname—escalate directly to the Granting Officer / APO inside the PSK.",
        "officer_penalty": "Administrative reprimand by Regional Passport Officer; violation of Art. 14 equality guarantee.",
        "rti_authority": "Central Public Information Officer (CPIO), Regional Passport Office (RPO), MEA",
        "rti_questions": [
            "Please provide a copy of the MEA circular/rule under which the PSK counter officer demanded a marriage certificate / husband's NOC for my Passport File Number.",
            "Please provide a certified copy of MEA's December 2016 Passport Rules notification abolishing mandatory marriage certificates and any subsequent superseding notification on record.",
            "Please provide the exact written deficiency note recorded on my file during my PSK appointment.",
            "Please provide a certified copy of the MEA Citizen Charter processing timeline applicable to my Passport File Number.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "Passport Seva Grievance Portal (MEA)",
        "escalation_portal_url": "https://portal2.passportindia.gov.in/",
        "bribe_relevant": False,
    },
    {
        "id": "pass_04",
        "dept": "passport",
        "verdict": "illegal",
        "claim": "Police verification officer demands extra documents not in the MEA checklist (e.g., landlord affidavit, parents' birth certificates)",
        "keywords": ["extra documents", "landlord", "parents birth certificate", "police verification", "passport", "checklist", "mea"],
        "primary_ref": C(PASS_1967, "5", "2"),
        "secondary_refs": [K("21")],
        "rti_ref": RTI_S6,
        "law_citation": "Passports Act, 1967 s. 5(1) & s. 5(2) + MEA Police Verification Guidelines",
        "statutory_rule": "Under s. 5(2) of the Passports Act, 1967, inquiry is limited to verifying citizenship, identity, current residential address, and absence of disqualifying criminal proceedings under s. 6(2). Police officers cannot invent extra-statutory document demands outside the MEA Document Advisor checklist.",
        "sc_or_regulator_mandate": "MEA and State Police mPassport SOPs restrict police verification to checking applicant's identity, stay at stated address (1 year), and criminal antecedents—not parents' birth certificates or unregistered landlord affidavits.",
        "what_to_say": "Sir, my PSK verification has already cleared my MEA Document Advisor checklist. For police verification, I am showing my valid address proof and two neighbour witnesses. If you require any additional document, please record the requirement in writing on the mPassport app.",
        "do_not": "Do not pay money to 'waive' a bogus document demand—demanding impossible documents is a common pretext to solicit a bribe.",
        "officer_penalty": "Departmental disciplinary action by SP/DCP; if used to extort money, 3–7 years jail under PC Act s. 7 / s. 7A.",
        "rti_authority": "Public Information Officer, Office of the SP / DCP (Passport Verification Cell)",
        "rti_questions": [
            "Please provide the official MEA/State Police checklist of documents that a police verification officer is permitted to demand during passport verification.",
            "Please state the legal provision authorizing the verifying officer to demand landlord affidavits / parents' birth certificates in my Passport File Number.",
            "Please provide a copy of the verification remarks uploaded by the officer in my file.",
            "Please provide the name and contact details of the supervisory officer to whom grievances against arbitrary police verification demands may be escalated.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "Passport Seva Grievance / State Police Vigilance",
        "escalation_portal_url": "https://portal2.passportindia.gov.in/",
        "bribe_relevant": True,
    },
    {
        "id": "pass_05",
        "dept": "passport",
        "verdict": "illegal",
        "claim": "RPO denies passport solely because of a pending FIR where no court has taken cognizance / no criminal case is pending in court",
        "keywords": ["fir", "pending fir", "cognizance", "criminal case", "passport denied", "6(2)(f)", "rpo", "chargesheet"],
        "primary_ref": C(PASS_1967, "6", "2"),
        "secondary_refs": [K("21")],
        "rti_ref": RTI_S6,
        "law_citation": "Passports Act, 1967 s. 6(2)(f) + Constitution Art. 21 + GSR 570(E)",
        "statutory_rule": "Under s. 6(2)(f) of the Passports Act, 1967, a passport can be refused ONLY if 'proceedings in respect of an offence alleged to have been committed by the applicant are pending before a criminal court in India'. A mere FIR at the police investigation stage, where no chargesheet has been filed and no Magistrate has taken cognizance, is NOT a pending criminal court proceeding! However, once a criminal court has taken cognizance / chargesheet is pending in court, s. 6(2)(f) DOES apply and you must obtain prior Court permission / NOC under MEA Notification GSR 570(E) (1993) (typically issued for 1-year validity unless the court specifies a longer period).",
        "sc_or_regulator_mandate": "Consistent High Court & Supreme Court jurisprudence (including Bombay, Madras, Delhi, Telangana HCs and MEA Office Memorandum VI/401/1/5/2019 dated 10 Oct 2019) confirms that mere registration of an FIR without court cognizance does not bar passport issuance/renewal under s. 6(2)(f), while GSR 570(E) provides the statutory court-permission exemption once cognizance is taken.",
        "what_to_say": "Sir, under s. 6(2)(f) of the Passports Act and MEA's Office Memorandum dated 10.10.2019, mere pendency of an FIR without a court taking cognizance does not bar passport issuance (and where court cognizance exists, GSR 570(E) allows issuance with court permission). Please issue my passport or record written reasons under s. 5(3).",
        "do_not": "Do not conceal a pending FIR on the application form (suppression is a separate ground under s. 12)—disclose it transparently and cite MEA OM dated 10.10.2019 (or attach court permission under GSR 570(E) if cognizance has been taken).",
        "officer_penalty": "Refusal order is routinely set aside by High Courts under Art. 226 with directions to issue the passport within 2–4 weeks.",
        "rti_authority": "Central Public Information Officer (CPIO), Regional Passport Office (RPO), MEA",
        "rti_questions": [
            "Please provide a copy of MEA Office Memorandum No. VI/401/1/5/2019 dated 10.10.2019 regarding issuance of passports where only an FIR is pending without court cognizance.",
            "Please confirm whether the RPO has any record showing a criminal court has taken cognizance against me in relation to my Passport File Number.",
            "Please provide a copy of the written order under s. 5(3) recording reasons for holding/refusing my passport application.",
            "Please provide a certified copy of the MEA standard operating procedure and Citizen Charter processing timeline for clearing passport files where no court cognizance is on record.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "Passport Seva Grievance / CPGRAMS",
        "escalation_portal_url": "https://portal2.passportindia.gov.in/",
        "bribe_relevant": False,
    },
    {
        "id": "pass_06",
        "dept": "passport",
        "verdict": "illegal",
        "claim": "Passport office stalls Tatkaal or normal application past the 21-day verification norm with no status update",
        "keywords": ["delay", "stalled", "21 days", "tatkaal", "pending", "passport status", "rpo", "verification"],
        "primary_ref": C(PASS_1967, "5", "2"),
        "secondary_refs": [C(RTI_2005, "6", "1"), C(RTI_2005, "7", "1")],
        "rti_ref": RTI_S6,
        "law_citation": "Passports Act, 1967 s. 5(2) + RTI Act, 2005 s. 6(1) & s. 7(1)",
        "statutory_rule": "Under MEA's Citizen Charter, normal passports are targeted within 30 days (with Police Verification completed within 21 days) and Tatkaal passports within 1–3 working days (post-police verification). Indefinite stalling without written deficiency notice violates statutory fairness and triggers your right to demand file movement records under RTI Act s. 6.",
        "sc_or_regulator_mandate": "MEA Passport Seva Citizen Charter fixes a 21-day norm for police verification; if police fail to report within 21 days, RPO is empowered to escalate directly to SP/DCP or grant post-verification clearance.",
        "what_to_say": "My application has crossed the MEA Citizen Charter timeline without any written deficiency notice. I am filing a formal grievance on CPGRAMS and an RTI under s. 6(1) for the day-by-day file movement log.",
        "do_not": "Do not pay middlemen claiming they can 'push the file at RPO'—filing an online RTI + CPGRAMS grievance typically moves stalled RPO files within 7–15 days.",
        "officer_penalty": "Escalation to Chief Passport Officer via CPGRAMS; PIO faces ₹250/day penalty under RTI Act s. 20 if RTI reply is delayed beyond 30 days.",
        "rti_authority": "Central Public Information Officer (CPIO), Regional Passport Office (RPO), MEA",
        "rti_questions": [
            "Please provide the complete date-wise movement log and current stage of my Passport File Number from submission till date.",
            "Please provide a certified copy of the recorded file notings and written grounds, if any, for non-dispatch of my passport beyond the MEA Citizen Charter timeline.",
            "Please provide the name and designation of the officer currently holding my file for action.",
            "Please provide the date on which the RPO sent a reminder to the Police Department regarding pending Police Verification, if applicable.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "CPGRAMS (Ministry of External Affairs) / Passport Seva",
        "escalation_portal_url": "https://pgportal.gov.in/",
        "bribe_relevant": True,
    },

    # =========================================================================
    # 3. POLICE STATION, FIR & ARREST (7 checks)
    # =========================================================================
    {
        "id": "pol_01",
        "dept": "police",
        "verdict": "illegal",
        "claim": "Police refuses to register an FIR saying the crime happened in another police station's jurisdiction ('Zero FIR')",
        "keywords": ["zero fir", "jurisdiction", "another police station", "fir refused", "bnss 173", "police station"],
        "primary_ref": C(BNSS_2023, "173"),
        "secondary_refs": [C(BNS_2023, "198")],
        "rti_ref": RTI_S6,
        "law_citation": "Bharatiya Nagarik Suraksha Sanhita (BNSS), 2023 s. 173(1) + BNS, 2023 s. 198",
        "statutory_rule": "Under s. 173(1) of BNSS, 2023, information relating to a cognizable offence MUST be recorded by ANY police station 'irrespective of the area where the offence is committed' (statutory Zero FIR) and can also be filed electronically (e-FIR). Turning away a complainant on territorial jurisdiction is strictly illegal.",
        "sc_or_regulator_mandate": "BNSS s. 173(1) codified Zero FIR into primary statutory law (effective 1 July 2024), reinforcing Supreme Court's mandate in Lalita Kumari v. Govt. of UP (2014) and MHA Zero FIR Advisories.",
        "what_to_say": "Sir, under s. 173(1) of BNSS, 2023, any police station is legally bound to register a Zero FIR irrespective of jurisdiction and transfer it to the concerned station. If you refuse, please give me a written endorsement so I may send it to the SP under s. 173(4) BNSS.",
        "do_not": "Do not leave empty-handed—if refused at the desk, immediately send the written complaint by Registered Post / email to the Superintendent of Police (SP) / DCP under BNSS s. 173(4) or file an e-FIR on the State Police CCTNS portal.",
        "officer_penalty": "Up to 1 year imprisonment under BNS s. 198 (public servant disobeying law); for specified offences against women, BNS s. 199 prescribes 6 months to 2 years jail; departmental suspension.",
        "rti_authority": "Public Information Officer, Office of the Superintendent of Police / Deputy Commissioner of Police",
        "rti_questions": [
            "Please provide a certified copy of the General Diary (GD) / Station House Diary entry recording my visit/complaint at the police station on the specified date and time.",
            "Please provide the CCTV footage preservation confirmation for the police station reception area for the specified 1-hour time window (as mandated by Paramvir Singh Saini v. Baljit Singh, 2020 SC).",
            "Please state the action taken on my written complaint sent to the SP/DCP under s. 173(4) BNSS, 2023.",
            "Please provide a copy of the departmental circular issued to SHOs regarding mandatory registration of Zero FIR under s. 173(1) BNSS, 2023.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "State Police CCTNS / e-FIR Portal / SP Office (BNSS s. 173(4))",
        "escalation_portal_url": "https://digitalpolice.gov.in/",
        "bribe_relevant": True,
    },
    {
        "id": "pol_02",
        "dept": "police",
        "verdict": "illegal",
        "claim": "Police refuses to register an FIR for a cognizable offence or refuses to give a free copy of the FIR",
        "keywords": ["fir", "refuse fir", "free copy", "cognizable", "lalita kumari", "bnss 173", "sho", "complaint"],
        "primary_ref": C(BNSS_2023, "173", "2"),
        "secondary_refs": [C(BNS_2023, "198")],
        "rti_ref": RTI_S6,
        "law_citation": "BNSS, 2023 s. 173(1) & s. 173(2) + Lalita Kumari v. Govt. of UP (2014) 2 SCC 1",
        "statutory_rule": "Under s. 173(1) BNSS, registration of an FIR is mandatory whenever information discloses a cognizable offence. Under s. 173(2) BNSS, a copy of the registered FIR MUST be given forthwith, FREE OF COST, to the informant or victim.",
        "sc_or_regulator_mandate": "In Lalita Kumari v. Govt. of UP (2014, 5-Judge Constitution Bench), the Supreme Court held that FIR registration is mandatory for cognizable offences and action must be taken against erring officers who refuse to register an FIR.",
        "what_to_say": "Sir, my complaint discloses a cognizable offence. Under s. 173(1) and (2) of BNSS, 2023 and Lalita Kumari, registration of the FIR and providing a free copy to me forthwith is mandatory. Please stamp a receiving copy of my complaint.",
        "do_not": "Do not accept an informal 'NCR' (Non-Cognizable Report) or 'CSR' receipt when the offence is cognizable (like theft, cheating, assault with weapon, cyber fraud)—escalate to SP under s. 173(4) BNSS and Magistrate under s. 175(3) BNSS.",
        "officer_penalty": "Departmental action per Lalita Kumari; prosecution under BNS s. 198 (up to 1 year jail); Judicial Magistrate can order FIR registration under BNSS s. 175(3).",
        "rti_authority": "Public Information Officer, Office of the SP / DCP",
        "rti_questions": [
            "Please provide the current status and diary number of my written complaint submitted at the police station on the specified date.",
            "Please state the reasons recorded in the General Diary for not registering an FIR under s. 173(1) BNSS, 2023.",
            "Please provide a certified copy of the FIR free of cost as mandated by s. 173(2) BNSS, 2023, if registered.",
            "Please provide the action taken report on my representation sent to the SP/DCP under s. 173(4) BNSS.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "Digital Police / State Police Grievance / Magistrate (BNSS s. 175(3))",
        "escalation_portal_url": "https://digitalpolice.gov.in/",
        "bribe_relevant": True,
    },
    {
        "id": "pol_03",
        "dept": "police",
        "verdict": "illegal",
        "claim": "Police arrests you without a warrant for an offence punishable up to 7 years without a BNSS s. 35(3) notice & written reasons",
        "keywords": ["arrest", "without warrant", "7 years", "41a", "bnss 35", "arnesh kumar", "notice", "bail"],
        "primary_ref": C(BNSS_2023, "35", "1"),
        "secondary_refs": [K("21"), K("22", "1")],
        "rti_ref": RTI_S7,
        "law_citation": "BNSS, 2023 s. 35(1)(a)-(b) & s. 35(3) (formerly CrPC s. 41/41A) + Arnesh Kumar v. State of Bihar (2014) 8 SCC 273",
        "statutory_rule": "Under s. 35(1)(b) and s. 35(3) of BNSS, 2023, for any offence punishable with imprisonment up to 7 years (other than a cognizable offence committed in the police officer's presence under s. 35(1)(a)), police CANNOT arrest mechanically—they must first issue a written Notice of Appearance under s. 35(3). Arrest without warrant is permitted ONLY if the officer records specific written reasons establishing at least one of the 5 statutory necessity grounds under s. 35(1)(b)(ii): (a) preventing further offence, (b) proper investigation of the offence, (c) preventing disappearance or tampering with evidence, (d) preventing inducement, threat, or promise to any witness, or (e) ensuring presence before the Court (preventing absconding).",
        "sc_or_regulator_mandate": "In Arnesh Kumar v. State of Bihar (2014) and Satender Kumar Antil v. CBI (2022), the Supreme Court held that police officers who arrest in violation of s. 41/41A (now BNSS s. 35) face BOTH departmental action AND Contempt of Court proceedings before the High Court.",
        "what_to_say": "Sir, this offence is punishable with up to 7 years. Under BNSS s. 35(3) and the Supreme Court's Arnesh Kumar judgment, I am willing to cooperate with the investigation upon receiving a s. 35(3) notice. Please record written reasons under s. 35(1)(b)(ii) if you still intend to arrest.",
        "do_not": "Do not resist physically or flee—insist calmly that the officer serve the s. 35(3) notice or record written grounds of arrest, and immediately inform your lawyer and family.",
        "officer_penalty": "Contempt of Court proceedings in the High Court + departmental inquiry (Arnesh Kumar v. State of Bihar); illegal detention compensation under Art. 21.",
        "rti_authority": "Public Information Officer, Office of the SP / DCP (mark 'LIFE & LIBERTY — 48 HOURS under s. 7(1) proviso')",
        "rti_questions": [
            "Please provide a certified copy of the written checklist and recorded reasons for arrest prepared under s. 35(1)(b) BNSS, 2023 before effecting the arrest.",
            "Please confirm whether a Notice of Appearance under s. 35(3) BNSS, 2023 was served prior to arrest, and provide a copy thereof.",
            "Please provide the copy of the Arrest Memo showing exact time, place, and witnesses of arrest.",
            "Please provide the General Diary entry recording the departure and return of the arresting team.",
        ],
        "rti_life_liberty": True,
        "escalation_portal_name": "National Human Rights Commission (NHRC) / High Court Legal Services",
        "escalation_portal_url": "https://hrcnet.nic.in/",
        "bribe_relevant": True,
    },
    {
        "id": "pol_04",
        "dept": "police",
        "verdict": "illegal",
        "claim": "Police arrests a woman after sunset and before sunrise without a Magistrate's prior written permission & female officer",
        "keywords": ["woman arrest", "sunset", "sunrise", "night arrest", "female officer", "bnss 43", "magistrate permission"],
        "primary_ref": C(BNSS_2023, "43", "5"),
        "secondary_refs": [K("21")],
        "rti_ref": RTI_S7,
        "law_citation": "BNSS, 2023 s. 43(5) & s. 43(1) proviso + Constitution Art. 21",
        "statutory_rule": "Under s. 43(5) of BNSS, 2023, SAVE IN EXCEPTIONAL CIRCUMSTANCES, NO WOMAN shall be arrested after sunset and before sunrise; and where exceptional circumstances exist, a WOMAN POLICE OFFICER must make a written report and obtain PRIOR PERMISSION of the Judicial Magistrate of the First Class before making the arrest.",
        "sc_or_regulator_mandate": "Under s. 43(1) proviso BNSS, unless circumstances otherwise require, a male police officer shall NOT touch the person of a woman for making her arrest; submission to custody is presumed on oral intimation.",
        "what_to_say": "Under s. 43(5) of BNSS, 2023, a woman cannot be arrested after sunset and before sunrise without a woman police officer and prior written permission from a Judicial Magistrate First Class. Please show me the Magistrate's written permission.",
        "do_not": "Do not accompany male officers alone at night to a police station—call 112 / 181 (Women Helpline), a family member, and a lawyer immediately.",
        "officer_penalty": "Illegal arrest is quashed; compensation awarded against the State; strict disciplinary action and Contempt / NHRC / NCW proceedings against the SHO and arresting officers.",
        "rti_authority": "Public Information Officer, Office of the SP / DCP (mark 'LIFE & LIBERTY — 48 HOURS under s. 7(1) proviso')",
        "rti_questions": [
            "Please provide a certified copy of the written report and the prior written permission obtained from the Judicial Magistrate First Class under s. 43(5) BNSS, 2023.",
            "Please provide the names, ranks, and buckle numbers of the female police officers present at the time of arrest.",
            "Please provide a copy of the Arrest Memo and General Diary entry showing the exact time of arrest and arrival at the police station.",
            "Please preserve and confirm availability of police station CCTV footage for the night in question.",
        ],
        "rti_life_liberty": True,
        "escalation_portal_name": "National Commission for Women (NCW) / NHRC / Emergency 112",
        "escalation_portal_url": "https://ncwapps.nic.in/",
        "bribe_relevant": False,
    },
    {
        "id": "pol_05",
        "dept": "police",
        "verdict": "illegal",
        "claim": "Police holds an arrested person beyond 24 hours without producing them before a Magistrate",
        "keywords": ["24 hours", "magistrate", "illegal detention", "custody", "lockup", "habeas corpus", "art 22", "bnss 58"],
        "primary_ref": K("22"),
        "secondary_refs": [C(BNSS_2023, "58"), K("21")],
        "rti_ref": RTI_S7,
        "law_citation": "Constitution of India Art. 22(2) & Art. 21 + BNSS, 2023 s. 58",
        "statutory_rule": "Under Article 22(2) of the Constitution of India and s. 58 of BNSS, 2023, EVERY person arrested and detained in custody MUST be produced before the nearest Magistrate within 24 hours of arrest (excluding necessary journey time). Holding anyone a single minute beyond 24 hours without a Magistrate's remand order is unconstitutional illegal detention.",
        "sc_or_regulator_mandate": "Fundamental Right enforceable directly via a Writ of Habeas Corpus in the High Court (Art. 226) or Supreme Court (Art. 32); Supreme Court in Rudul Sah & D.K. Basu awarded monetary compensation for unconstitutional detention.",
        "what_to_say": "Article 22(2) of the Constitution and s. 58 BNSS prohibit detention beyond 24 hours without a Magistrate's order. Please record the exact time of detention in the Station Diary and produce the detainee before the Magistrate immediately.",
        "do_not": "Do not wait passively if police keep someone 'for questioning' overnight without an arrest memo—family/lawyer should immediately email the SP, District Legal Services Authority (DLSA), and move a Habeas Corpus / s. 97-100 search warrant.",
        "officer_penalty": "Wrongful confinement under BNS s. 127; constitutional tort damages; suspension & criminal prosecution of SHO.",
        "rti_authority": "Public Information Officer, Office of the SP / DCP (mark 'LIFE & LIBERTY — 48 HOURS under s. 7(1) proviso')",
        "rti_questions": [
            "Please provide certified copies of all General Diary (GD) entries and Lock-up Register entries concerning the detained person from the date/time of picking up till Magistrate production.",
            "Please provide a copy of the Arrest Memo and the Remand Application submitted before the Magistrate.",
            "Please confirm preservation of all police station CCTV camera footage (including entrance, corridors, interrogation room, and lockup) per Paramvir Singh Saini (2020 SC).",
            "Please provide the medical examination report (MLC) conducted under BNSS s. 53.",
        ],
        "rti_life_liberty": True,
        "escalation_portal_name": "NHRC / NALSA Free Legal Aid (15100) / High Court Habeas Corpus",
        "escalation_portal_url": "https://hrcnet.nic.in/",
        "bribe_relevant": True,
    },
    {
        "id": "pol_06",
        "dept": "police",
        "verdict": "illegal",
        "claim": "Police refuses to inform your family/friend of arrest or denies you access to a lawyer during interrogation",
        "keywords": ["lawyer", "advocate", "family", "inform", "dk basu", "arrest memo", "interrogation", "bnss 36", "bnss 38"],
        "primary_ref": K("22", "1"),
        "secondary_refs": [C(BNSS_2023, "36"), C(BNSS_2023, "38")],
        "rti_ref": RTI_S7,
        "law_citation": "Constitution Art. 22(1) + BNSS, 2023 s. 36, s. 38 & s. 48 + D.K. Basu v. State of WB (1997) 1 SCC 416",
        "statutory_rule": "Under Article 22(1) of the Constitution, no arrested person can be denied the right to consult and be defended by a legal practitioner of their choice. Under BNSS s. 36, police MUST prepare an Arrest Memo attested by a family member or respectable local witness; under s. 38, the arrestee has the right to meet an advocate of their choice during interrogation (though not throughout).",
        "sc_or_regulator_mandate": "In D.K. Basu v. State of West Bengal (1997), the Supreme Court laid down 11 binding constitutional safeguards—including mandatory Arrest Memo, informing a friend/relative within 8–12 hours, police name tags, and medical exam—violation of which is punishable as Contempt of Court.",
        "what_to_say": "Under Article 22(1) of the Constitution, BNSS s. 36 & s. 38, and D.K. Basu guidelines, I demand that my family member be informed immediately, an Arrest Memo be signed, and my lawyer be allowed to meet me.",
        "do_not": "Do not sign blank papers or any confession statement—a confession made to a police officer is inadmissible in evidence under BSA 2023 s. 23.",
        "officer_penalty": "Contempt of Court (D.K. Basu) + departmental action + disciplinary proceedings by Police Complaints Authority.",
        "rti_authority": "Public Information Officer, Office of the SP / DCP (mark 'LIFE & LIBERTY — 48 HOURS under s. 7(1) proviso')",
        "rti_questions": [
            "Please provide a certified copy of the Arrest Memo prepared under s. 36 BNSS, 2023 showing the signature of the witness and countersignature of the arrestee.",
            "Please provide proof (call log / GD entry / acknowledgment) of the exact time and mode by which the arrestee's family or nominated person was informed under s. 48 BNSS.",
            "Please provide the log of visits by the arrestee's advocate during interrogation under s. 38 BNSS.",
            "Please confirm whether the arresting officers displayed clear name tags and designations as required by s. 36(a) BNSS.",
        ],
        "rti_life_liberty": True,
        "escalation_portal_name": "NHRC / State Police Complaints Authority / NALSA (15100)",
        "escalation_portal_url": "https://nalsa.gov.in/",
        "bribe_relevant": False,
    },
    {
        "id": "pol_07",
        "dept": "police",
        "verdict": "illegal",
        "claim": "Police threatens you with repealed IPC / CrPC sections or struck-down IT Act s. 66A for a post-July 2024 incident",
        "keywords": ["ipc", "crpc", "66a", "shreya singhal", "repealed", "struck down", "bns", "bnss", "social media"],
        "primary_ref": C(BNS_2023, "358"),
        "secondary_refs": [C(BNSS_2023, "531", "1"), K("19", "1/a")],
        "rti_ref": RTI_S6,
        "law_citation": "BNS, 2023 s. 358 + BNSS, 2023 s. 531 + Shreya Singhal v. UOI (2015) 5 SCC 1 (IT Act s. 66A struck down)",
        "statutory_rule": "The Indian Penal Code, 1860 and CrPC, 1973 were formally REPEALED effective 1 July 2024 by BNS s. 358 and BNSS s. 531 (applicable only to pre-1 July 2024 offences). Section 66A of the IT Act, 2000 was declared wholly unconstitutional and struck down by the Supreme Court in 2015—no FIR or threat can EVER be made under s. 66A.",
        "sc_or_regulator_mandate": "In Shreya Singhal v. UOI (2015) and PUCL v. UOI (2022), the Supreme Court ordered every State DGP to ensure ZERO prosecutions under s. 66A IT Act and warned of contempt action for registering s. 66A cases.",
        "what_to_say": "Sir, IPC and CrPC were repealed on 1 July 2024 by BNS s. 358 and BNSS s. 531, and IT Act s. 66A was struck down as unconstitutional by the Supreme Court in Shreya Singhal (2015). Please cite the exact live BNS/BNSS section in writing.",
        "do_not": "Do not delete lawful public speech or pay 'settlement money' out of fear of a fake s. 66A or repealed-IPC threat—ask for any notice in writing.",
        "officer_penalty": "Contempt of Supreme Court orders (PUCL v. UOI 2022) for invoking s. 66A; FIR under dead law is quashed immediately under BNSS s. 528.",
        "rti_authority": "Public Information Officer, Office of the SP / DCP / Cyber Crime Cell",
        "rti_questions": [
            "Please provide a certified copy of any FIR, notice, or General Diary entry registered against me citing IPC 1860, CrPC 1973, or s. 66A of the IT Act, 2000.",
            "Please provide a copy of the State DGP circular circulated to police stations following the Supreme Court's 2022 order in PUCL v. Union of India banning invocation of s. 66A IT Act.",
            "Please confirm the date of alleged offence and whether BNS 2023 / BNSS 2023 applies under s. 358 BNS and s. 531 BNSS.",
            "Please provide the name and designation of the officer who issued the notice or summons.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "National Cyber Crime / NHRC / High Court Quashing (BNSS s. 528)",
        "escalation_portal_url": "https://hrcnet.nic.in/",
        "bribe_relevant": True,
    },

    # =========================================================================
    # 4. MUNICIPAL, LAND, SUB-REGISTRAR, TEHSILDAR & CANTONMENTS (7 checks)
    # =========================================================================
    {
        "id": "land_01",
        "dept": "land",
        "verdict": "illegal",
        "claim": "Municipal or district authorities threaten to demolish your house/shop without 15-day prior show-cause notice & reasoned order",
        "keywords": ["demolition", "bulldozer", "house", "shop", "municipal", "show cause", "notice", "300a", "illegal demolition"],
        "primary_ref": K("21"),
        "secondary_refs": [K("300A"), K("14")],
        "rti_ref": RTI_S7,
        "law_citation": "Constitution of India Art. 21 & Art. 300A + In Re: Directions in the Matter of Demolition of Structures (2024 SCC OnLine SC 3291)",
        "statutory_rule": "Under Article 21 (right to shelter) and Article 300A (no deprivation of property save by authority of law), NO authority can demolish any residential or commercial structure without strict due process. Being accused or even convicted of a crime is NEVER a ground for demolition. Note: The Supreme Court's 13 Nov 2024 pan-India 15-day guidelines expressly carve out unauthorized structures on public roads, streets, footpaths, railway lines, waterbodies/riverbeds, and demolitions carried out pursuant to a Court order.",
        "sc_or_regulator_mandate": "In its landmark 13 Nov 2024 pan-India judgment (In Re: Demolition of Structures), the Supreme Court mandated: (1) minimum 15-day prior Show Cause Notice via Registered Post + affixation, (2) personal hearing, (3) reasoned final speaking order, (4) 15-day window to appeal/vacate, and (5) full videography of demolition—binding on ALL states under Art. 142 (except encroachments on public roads/footpaths/railway lines/waterbodies or Court-ordered demolitions).",
        "what_to_say": "Under the Supreme Court's binding pan-India judgment dated 13.11.2024 (In Re: Demolition of Structures), demolition requires a 15-day prior registered Show Cause Notice, personal hearing, and a reasoned speaking order with a 15-day appellate window. Any demolition without this is Contempt of the Supreme Court.",
        "do_not": "Do not obstruct officials physically—record video, demand the written speaking order, and immediately move the High Court / District Court for an urgent stay and Contempt petition.",
        "officer_penalty": "Personal Contempt of Supreme Court + criminal prosecution + personal financial liability of the erring officer to pay restitution and rebuild the demolished structure out of their own pocket!",
        "rti_authority": "Public Information Officer, Municipal Corporation / Development Authority / District Collector (mark 'LIFE & LIBERTY — 48 HOURS')",
        "rti_questions": [
            "Please provide a certified copy of the 15-day prior Show Cause Notice, Registered Post dispatch receipt, and affixation panchnama issued for my property.",
            "Please provide a copy of the personal hearing record and the reasoned final speaking order passed prior to scheduling demolition.",
            "Please confirm whether the notice and order were uploaded on the digital portal mandated by the Supreme Court's 13.11.2024 judgment.",
            "Please provide the name and designation of the officer who authorized the demolition drive.",
        ],
        "rti_life_liberty": True,
        "escalation_portal_name": "High Court Urgent Writ (Art. 226) / NHRC / CPGRAMS",
        "escalation_portal_url": "https://hrcnet.nic.in/",
        "bribe_relevant": True,
    },
    {
        "id": "land_02",
        "dept": "land",
        "verdict": "illegal",
        "claim": "Sub-Registrar refuses to register a valid sale deed or property document without recording written refusal reasons",
        "keywords": ["sub-registrar", "sale deed", "property registration", "refuse", "registration act", "s.71", "registry"],
        "primary_ref": C(REG_1908, "71"),
        "secondary_refs": [C(REG_1908, "52", "1")],
        "rti_ref": RTI_S6,
        "law_citation": "Registration Act, 1908 s. 71 & s. 52",
        "statutory_rule": "Under s. 71(1) of the Registration Act, 1908, every Sub-Registrar refusing to register a document MUST make an order of refusal, record his reasons in Book No. 2, endorse 'registration refused' on the document, and furnish a copy of the reasons FREE OF COST to the applicant. Oral refusal or turning away a deed at the counter is illegal.",
        "sc_or_regulator_mandate": "Under s. 72 of the Registration Act, 1908, the written refusal order gives you a statutory right of appeal to the District Registrar within 30 days—which is why corrupt officers try to refuse orally instead of in writing.",
        "what_to_say": "Sir, under s. 52 and s. 71 of the Registration Act, 1908, you are legally bound to accept presentation of the deed and either register it or pass a written refusal order in Book No. 2 with free copy of reasons so I may appeal under s. 72.",
        "do_not": "Do not take your deed back quietly on an oral objection—insist on formal presentation token / written refusal order under s. 71.",
        "officer_penalty": "Appeal order by District Registrar under s. 72 + departmental inquiry by Inspector General of Registration (IGR); if bribe demanded, 3–7 years jail under PC Act s. 7 / s. 7A.",
        "rti_authority": "Public Information Officer, Office of the Sub-Registrar / District Registrar (IGR Department)",
        "rti_questions": [
            "Please provide a certified copy of the refusal order and recorded reasons entered in Book No. 2 under s. 71 of the Registration Act, 1908 for my presented deed.",
            "Please provide the token/appointment log for my online registration slot on the specified date.",
            "Please cite the exact statutory provision or Gazette notification under which registration of my sale deed was objected to.",
            "Please provide the name and office address of the District Registrar (Appellate Authority under s. 72).",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "State IGR / Stamps & Registration Grievance / CPGRAMS",
        "escalation_portal_url": "https://pgportal.gov.in/",
        "bribe_relevant": True,
    },
    {
        "id": "land_03",
        "dept": "land",
        "verdict": "illegal",
        "claim": "Sub-Registrar or Tehsildar demands a 'percentage cut' or speed money for property registration, EC, or land mutation",
        "keywords": ["percentage", "cut", "speed money", "bribe", "mutation", "tehsildar", "sub-registrar", "ec", "registry"],
        "primary_ref": C(REG_1908, "52", "1"),
        "secondary_refs": [C(PC_1988, "7A"), C(PC_1988, "13")],
        "rti_ref": RTI_S6,
        "law_citation": "Registration Act, 1908 s. 52 + Prevention of Corruption Act, 1988 s. 7 / s. 7A / s. 13",
        "statutory_rule": "Under s. 52 of the Registration Act, 1908, once official stamp duty and registration fees are paid via e-Challan/GRAS, the Sub-Registrar MUST endorse and register the deed without any extra fee. Demanding a 'percentage cut' (e.g., 1–2% of property value) or 'speed money' for mutation/dakhil-kharij is a serious corruption felony.",
        "sc_or_regulator_mandate": "All States mandate online payment of Stamp Duty & Registration Fee (e-Stamp / e-GRAS) and auto-mutation triggers; zero cash is payable to any Sub-Registrar, Deed Writer middleman, or Tehsildar clerk.",
        "what_to_say": "I have paid 100% of the statutory Stamp Duty and Registration Fee via official government e-Challan. Please issue my registration receipt under s. 52(1)(b) of the Registration Act—I will not pay any unofficial percentage or cash.",
        "do_not": "Do not let a deed writer collect 'office kharcha' in cash on your behalf—demand itemized official government receipts for every single rupee paid.",
        "officer_penalty": "3 to 7 years rigorous imprisonment + fine under Prevention of Corruption Act s. 7 / s. 7A; trap action by State ACB / Lokayukta.",
        "rti_authority": "Public Information Officer, Office of the Sub-Registrar / Tehsildar / District Collector",
        "rti_questions": [
            "Please provide the official itemized schedule of government fees payable for registration / Encumbrance Certificate / mutation of my property.",
            "Please provide the date-wise file movement and pending status of my mutation (dakhil-kharij) application number.",
            "Please provide a copy of the State Citizen Charter / Right to Public Services timeline for completing uncontested mutation.",
            "Please state the written legal objection, if any, delaying my registration or mutation beyond the statutory timeline.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "State Anti-Corruption Bureau (ACB) / Lokayukta / CPGRAMS",
        "escalation_portal_url": "https://pgportal.gov.in/",
        "bribe_relevant": True,
    },
    {
        "id": "land_04",
        "dept": "land",
        "verdict": "illegal",
        "claim": "Government office denies a welfare benefit due to Aadhaar biometric mismatch or forces physical Aadhaar copy when alternate IDs apply",
        "keywords": ["aadhaar", "biometric", "mismatch", "ration", "pension", "denial", "benefit", "masked aadhaar", "puttaswamy"],
        "primary_ref": C(AADHAAR_2016, "7"),
        "secondary_refs": [C(AADHAAR_2016, "8", "1"), K("21")],
        "rti_ref": RTI_S6,
        "law_citation": "Aadhaar Act, 2016 s. 7 proviso & s. 8 + K.S. Puttaswamy (Aadhaar-5J) v. UOI (2019) 1 SCC 1",
        "statutory_rule": "Under the proviso to s. 7 of the Aadhaar Act, 2016, if an individual does not have Aadhaar or if biometric authentication fails, the government MUST offer alternate and viable means of identification and CANNOT deny any statutory subsidy, ration, pension, or benefit.",
        "sc_or_regulator_mandate": "In K.S. Puttaswamy (Aadhaar, 2018 5-Judge Bench) and UIDAI Circulars, the Supreme Court held that NO genuine beneficiary can be deprived of food, pension, or welfare due to Aadhaar biometric failure, and UIDAI explicitly permits Masked Aadhaar where Aadhaar is shared.",
        "what_to_say": "Under the proviso to s. 7 of the Aadhaar Act, 2016 and the Supreme Court's Puttaswamy judgment, you cannot deny my benefit due to biometric failure—you are legally required to use alternate verification (OTP, iris, or physical register + alternate ID).",
        "do_not": "Do not walk away without a written denial slip—ask the officer to record the biometric failure in the Exception Register as mandated by UIDAI.",
        "officer_penalty": "Departmental action by District Collector / Food & Civil Supplies Dept; UIDAI penalty under Aadhaar Act; Art. 21 compensation.",
        "rti_authority": "Public Information Officer, District Social Welfare / Food & Civil Supplies / Concerned Department",
        "rti_questions": [
            "Please provide a copy of the departmental Exception Handling SOP for beneficiaries whose Aadhaar biometric authentication fails under s. 7 proviso of the Aadhaar Act, 2016.",
            "Please provide a certified copy of the entry in the Exception Register recording the status and recorded grounds for withholding my benefit/ration/service on the specified date.",
            "Please confirm whether Masked Aadhaar or alternate government ID is accepted at your office.",
            "Please provide a certified copy of the official departmental order or Citizen Charter schedule governing release of withheld benefits after exception verification.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "UIDAI Grievance Portal / CPGRAMS",
        "escalation_portal_url": "https://myaadhaar.uidai.gov.in/",
        "bribe_relevant": False,
    },
    {
        "id": "land_05",
        "dept": "land",
        "verdict": "illegal",
        "claim": "Municipal corporation or Gram Panchayat delays Birth/Death certificate or building plan approval past Citizen Charter deadline without written reason",
        "keywords": ["birth certificate", "death certificate", "municipal", "panchayat", "building plan", "citizen charter", "delay"],
        "primary_ref": C(RTI_2005, "6", "1"),
        "secondary_refs": [C(RTI_2005, "7", "1"), C(RTI_2005, "3")],
        "rti_ref": RTI_S6,
        "law_citation": "RTI Act, 2005 s. 3, s. 6(1) & s. 7(1) + State Right to Public Services (RTPS) Act + Registration of Births and Deaths Act, 1969",
        "statutory_rule": "Municipal bodies and Panchayats are public authorities bound by statutory Citizen Charters / State Right to Public Services Acts (typically 7–15 days for Birth/Death certificates and 30–60 days for building plans). Sitting on an application without recorded written objection violates statutory duty and entitles you to file an RTI for officer-wise accountability.",
        "sc_or_regulator_mandate": "Under State RTPS Acts (e.g., Delhi, Maharashtra, Karnataka Sakala, MP, UP, Bihar), designated officers face personal daily monetary penalties (₹250–₹5,000) for unjustified delay beyond notified service timelines.",
        "what_to_say": "My application has crossed the notified Citizen Charter / RTPS deadline without any written deficiency memo. Please give me the written status or I will file an RTPS First Appeal and an RTI under s. 6(1) seeking the officer-wise pendency log.",
        "do_not": "Do not submit applications informally without an online receipt or inward diary number—the timestamped receipt triggers the statutory penalty clock.",
        "officer_penalty": "Personal monetary penalty under State Right to Public Services Act + ₹250/day penalty under RTI Act s. 20 if PIO fails to disclose file status.",
        "rti_authority": "Public Information Officer, Municipal Corporation / Nagar Palika / Block Development Officer",
        "rti_questions": [
            "Please provide the notified Citizen Charter / Right to Public Services timeline for issuing Birth/Death certificate or building plan approval in this body.",
            "Please provide the complete date-wise movement log of my application number showing the name and designation of each officer who held the file and for how many days.",
            "Please provide a copy of any written objection or deficiency recorded on my file.",
            "Please provide the name and designation of the First Appellate Authority under the State Right to Public Services Act.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "State RTPS / e-District Portal / CPGRAMS",
        "escalation_portal_url": "https://pgportal.gov.in/",
        "bribe_relevant": True,
    },
    {
        "id": "land_06",
        "dept": "land",
        "verdict": "illegal",
        "claim": "Tehsildar or Patwari refuses certified copy of land record (Jamabandi / 7/12 / Khatauni) or charges above official fee",
        "keywords": ["patwari", "tehsildar", "jamabandi", "7/12", "khatauni", "land record", "certified copy", "fee", "rti"],
        "primary_ref": C(RTI_2005, "6", "1"),
        "secondary_refs": [C(RTI_2005, "7", "5"), C(PC_1988, "7A")],
        "rti_ref": RTI_S6,
        "law_citation": "RTI Act, 2005 s. 6(1) & s. 7(5) + Prevention of Corruption Act, 1988 s. 7A",
        "statutory_rule": "Land records (Jamabandi, 7/12 extract, Khatauni, Khasra, RoR) are public records. Under s. 6(1) and s. 7(5) of the RTI Act, 2005, every citizen has the legal right to inspect and obtain certified copies on payment of ONLY the prescribed official fee (typically ₹2/page under RTI, or FREE for BPL cardholders).",
        "sc_or_regulator_mandate": "Central/State Information Commissions consistently hold that land revenue records cannot be withheld from citizens, and DILRMP (Digital India Land Records) portals make digitally signed RoR copies downloadable online.",
        "what_to_say": "Land records are public documents. Under RTI Act s. 6(1) & s. 7(5), I am entitled to a certified copy at the exact prescribed government fee. Please issue an official receipt for any fee you collect.",
        "do_not": "Do not pay ₹500–₹2,000 in cash to a Patwari/Lekhpal for a 2-page Khatauni—download it from your State Bhulekh/Mahabhulekh/Bhoomi portal or file a ₹10 RTI.",
        "officer_penalty": "₹250/day penalty up to ₹25,000 under RTI Act s. 20; overcharging/demanding cash attracts PC Act s. 7 / s. 7A (3–7 years jail).",
        "rti_authority": "Public Information Officer, Office of the Tehsildar / Sub-Divisional Magistrate (SDM)",
        "rti_questions": [
            "Please provide a certified copy of the current Record of Rights (Jamabandi / Khatauni / 7/12 extract) and Khasra map for the specified survey/khasra number.",
            "Please provide the official government fee schedule for obtaining a certified copy of land records from the Tehsil office.",
            "Please provide the name and designation of the Patwari/Lekhpal assigned to the specified village/halqa.",
            "Please confirm whether digitally signed copies of this village's land records are available on the State Bhulekh portal.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "State Revenue Portal / State Information Commission / CPGRAMS",
        "escalation_portal_url": "https://pgportal.gov.in/",
        "bribe_relevant": True,
    },
    {
        "id": "land_07",
        "dept": "land",
        "verdict": "illegal",
        "claim": "Cantonment Board issues arbitrary demolition/sealing threat, refuses building plan, or makes illegal demand in any of India's 62 Military Cantonments",
        "keywords": ["cantonment", "cantonment board", "ceo", "defence estates", "demolition", "sealing", "building plan", "appeal", "dgde", "cantt"],
        "primary_ref": C(CANTON_2006, "340", "1"),
        "secondary_refs": [C(CANTON_2006, "320"), C(CANTON_2006, "249", "1"), K("300A")],
        "rti_ref": RTI_S6,
        "law_citation": "Cantonments Act, 2006 s. 249, s. 320 & s. 340 + Constitution Art. 21 & Art. 300A",
        "statutory_rule": "In all 62 Military Cantonments across India, the Cantonment Board and its Chief Executive Officer (CEO) are strictly bound by the Cantonments Act, 2006. No sealing (s. 249) or demolition/stop-work order (s. 320) can be executed without written statutory notice and due process, and EVERY aggrieved resident has a statutory right of appeal under s. 340 within 30 days to the Appellate Authority (Principal Director, Defence Estates / GOC-in-C) with stay power.",
        "sc_or_regulator_mandate": "Supreme Court's 13 Nov 2024 pan-India demolition guidelines (In Re: Demolition of Structures) and High Court rulings bind Cantonment Boards equally—arbitrary sealing, oral refusals of building plans, or speed-money demands by Cantonment staff violate the Cantonments Act, 2006 and PC Act, 1988.",
        "what_to_say": "Under the Cantonments Act, 2006 (s. 249, s. 320 & s. 340), any sealing, demolition, or building-plan refusal requires a written speaking order with a 30-day statutory appeal window to the Appellate Authority. Please serve a formal written order—I will not comply with oral threats or unofficial demands.",
        "do_not": "Do not ignore a written Cantonment Board notice—file your statutory appeal under s. 340 with a stay application within 30 days on eChhawani / before the Principal Director, Defence Estates, and never pay unofficial cash to Cantonment staff.",
        "officer_penalty": "Order without notice/hearing is stayed and quashed under s. 340 appeal or Art. 226 writ; illegal demands attract CBI / CVC action under PC Act s. 7 / s. 7A (3–7 years jail) since Cantonment Boards fall under the Ministry of Defence.",
        "rti_authority": "Central Public Information Officer (CPIO), Office of the Chief Executive Officer (CEO), Concerned Cantonment Board (Ministry of Defence)",
        "rti_questions": [
            "Please provide a certified copy of the written notice, inspection report, and speaking order issued under the Cantonments Act, 2006 for my property / building-plan application.",
            "Please provide the complete date-wise file movement log of my building-plan / mutation / civic-service application on eChhawani / Cantonment Board records.",
            "Please provide the name, designation, and official address of the Appellate Authority under s. 340 of the Cantonments Act, 2006 for this Cantonment.",
            "Please provide a certified copy of the schedule of official Cantonment Board fees applicable to my application.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "eChhawani Portal (MoD / DGDE) / CPGRAMS / CVC",
        "escalation_portal_url": "https://echhawani.gov.in/",
        "bribe_relevant": True,
    },

    # =========================================================================
    # 5. INCOME TAX, GST & CUSTOMS (5 checks)
    # =========================================================================
    {
        "id": "tax_01",
        "dept": "tax",
        "verdict": "illegal",
        "claim": "Income Tax or GST officer sends a notice, summons, or order WITHOUT a verifiable DIN (Document Identification Number)",
        "keywords": ["din", "income tax", "gst", "notice", "summons", "invalid", "non-est", "cbdt", "cbic"],
        "primary_ref": C(CGST_2017, "168", "1"),
        "secondary_refs": [C(ITAX_1961, "282", "1"), C(ITAX_1961, "120", "1")],
        "rti_ref": RTI_S6,
        "law_citation": "CGST Act, 2017 s. 168 + Income-tax Act, 1961 s. 119 / s. 282 + CBDT Circular 19/2019 & CBIC Circular 122/41/2019-GST",
        "statutory_rule": "Under binding CBDT Circular No. 19/2019 (Income Tax) and CBIC Circular No. 122/41/2019-GST & 128/47/2019-GST (issued under s. 168 CGST Act), EVERY communication, notice, summons, search authorization, or order issued by Income Tax or Central GST (CBIC) officers MUST bear a computer-generated DIN (subject only to 5 narrow technical-difficulty exceptions under CBDT Circular 19/2019 requiring prior Chief Commissioner/DGIT written approval and regularization within 15 working days). Any such Income Tax or Central GST communication without a valid DIN is treated as INVALID and 'non-est'. Note: CBIC circulars bind Central GST (CGST) officers; for State GST (SGST) officers, DIN mandatory applicability depends on individual State GST adoption (following the Supreme Court's recommendation in Pradeep Goyal v. UOI, 2022).",
        "sc_or_regulator_mandate": "In Pradeep Goyal v. Union of India (2022) and CIT v. Brandix Mauritius Holdings (Delhi HC 2023), courts strictly enforced that a DIN-less Income Tax/CBIC notice or order is void ab initio and cannot be cured later, and recommended all States implement DIN for State GST (SGST) as well.",
        "what_to_say": "Sir, under CBDT Circular 19/2019 and CBIC Circular 122/2019-GST, any Income Tax or Central GST notice or summons without a verifiable computer-generated DIN is non-est and legally invalid. Please re-issue a valid notice with a DIN verifiable on the e-Filing / CBIC portal.",
        "do_not": "Do not comply with WhatsApp/unofficial notices or pay any money on a DIN-less letter—verify every DIN on incometax.gov.in or esanchar.cbic.gov.in/DIN.",
        "officer_penalty": "Entire assessment/summons proceedings are quashed as void; issuing unofficial notices to intimidate taxpayers attracts departmental vigilance action.",
        "rti_authority": "Central Public Information Officer (CPIO), Principal Commissioner of Income Tax / Central GST Commissionerate",
        "rti_questions": [
            "Please confirm whether the attached notice/summons dated [date] bears a valid computer-generated DIN on the CBDT/CBIC portal.",
            "If issued without a DIN, please provide a copy of the prior written approval of the Chief Commissioner/DGIT recorded under the exceptional clause of CBDT Circular 19/2019 / CBIC Circular 122/2019.",
            "Please confirm whether the communication has been regularized within 15 working days as mandated by the Circular.",
            "Please provide the name and designation of the officer who signed and dispatched the DIN-less communication.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "Income Tax e-Nivaran / CBIC DIN Verification & CPGRAMS",
        "escalation_portal_url": "https://esanchar.cbic.gov.in/DIN/DINSearch",
        "bribe_relevant": True,
    },
    {
        "id": "tax_02",
        "dept": "tax",
        "verdict": "illegal",
        "claim": "GST officer enters business premises for inspection or search without written authorization (Form GST INS-01) or panchnama",
        "keywords": ["gst raid", "inspection", "search", "ins-01", "panchnama", "cgst 67", "authorization", "joint commissioner"],
        "primary_ref": C(CGST_2017, "67", "2"),
        "secondary_refs": [C(CGST_2017, "168", "1")],
        "rti_ref": RTI_S6,
        "law_citation": "CGST Act, 2017 s. 67(1) & s. 67(2) + CGST Rules Form GST INS-01 & INS-02",
        "statutory_rule": "Under s. 67(1) and s. 67(2) of the CGST Act, 2017, NO GST officer can inspect or search business premises unless authorized IN WRITING (Form GST INS-01 with valid DIN) by an officer NOT BELOW THE RANK OF JOINT COMMISSIONER who has recorded 'reasons to believe' tax evasion. Any seizure MUST be recorded in Form GST INS-02 and a signed Panchnama with two independent witnesses.",
        "sc_or_regulator_mandate": "CBIC Instruction No. 01/2020-21 (GST-Investigation) mandates showing identity cards, presenting Form INS-01 with DIN, presence of two independent local witnesses, and giving a signed copy of the Panchnama immediately.",
        "what_to_say": "Sir, under s. 67 of the CGST Act, 2017, I will fully cooperate once you show your official ID card and the written authorization in Form GST INS-01 signed by a Joint Commissioner or above with a verifiable DIN. Please also ensure two independent witnesses sign the Panchnama.",
        "do_not": "Do not obstruct an authorized search, and do not sign an incomplete Panchnama—ensure every seized document, laptop, or cash item is itemized in Form INS-02.",
        "officer_penalty": "Unauthorized search/seizure is quashed by High Court with costs and return of seized goods/cash; officer faces disciplinary action and BNS s. 198 liability.",
        "rti_authority": "Central Public Information Officer (CPIO), Office of the Principal Commissioner of Central GST / State GST Commissioner",
        "rti_questions": [
            "Please provide the DIN and date of Form GST INS-01 authorization issued by the Joint Commissioner or above under s. 67 CGST Act for the inspection/search at my premises.",
            "Please provide a certified copy of Form GST INS-02 (Order of Seizure) and the signed Panchnama prepared during the search.",
            "Please provide the names and designations of all officers who participated in the search team.",
            "Please confirm whether CBIC Instruction No. 01/2020-21 (GST-Inv) guidelines were complied with during the search.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "CBIC Grievance / GST Portal / CPGRAMS",
        "escalation_portal_url": "https://selfservice.gstsystem.in/",
        "bribe_relevant": True,
    },
    {
        "id": "tax_03",
        "dept": "tax",
        "verdict": "illegal",
        "claim": "GST officer forces on-the-spot tax payment via DRC-03 or cash during a late-night search without an adjudication order",
        "keywords": ["drc-03", "forced payment", "gst search", "midnight", "coercion", "recovery", "cgst 67", "cgst 73"],
        "primary_ref": C(CGST_2017, "73", "2"),
        "secondary_refs": [C(CGST_2017, "74", "2"), C(CGST_2017, "67", "2")],
        "rti_ref": RTI_S6,
        "law_citation": "CGST Act, 2017 s. 67, s. 73 & s. 74 + CBIC Instruction No. 01/2022-23 (GST-Investigation) dated 25.05.2022",
        "statutory_rule": "Under s. 73 and s. 74 of the CGST Act, 2017, tax recovery can ONLY follow a formal Show Cause Notice, hearing, and Adjudication Order. During a search or inspection under s. 67, officers have ZERO legal power to force 'voluntary' DRC-03 payments or collect post-dated cheques/cash on the spot.",
        "sc_or_regulator_mandate": "CBIC Instruction No. 01/2022-23 (25 May 2022) and Delhi/Gujarat/Karnataka High Courts (e.g., Vallabh Textiles v. Senior Intelligence Officer, Delhi HC 2022) strictly prohibit coercing DRC-03 payments during search operations and order immediate refund with interest where coerced!",
        "what_to_say": "Sir, under CBIC Instruction No. 01/2022-23 dated 25.05.2022, NO tax recovery can be made during a search/inspection without a Show Cause Notice under s. 73/74. Any DRC-03 payment must be strictly voluntary on my own assessment after consulting my CA.",
        "do_not": "Do not transfer tax via DRC-03 at 2 AM under threat of arrest—if coerced into paying, immediately retract in writing the next morning and file a refund claim / High Court writ citing CBIC Instruction 01/2022-23.",
        "officer_penalty": "CBIC Instruction 01/2022-23 directs STRICT DISCIPLINARY ACTION against any officer forcing DRC-03 recovery during search, plus High Court orders refund with 6–9% interest.",
        "rti_authority": "Central Public Information Officer (CPIO), DGGI / Principal Commissioner of Central GST",
        "rti_questions": [
            "Please provide a copy of CBIC Instruction No. 01/2022-23 (GST-Investigation) dated 25.05.2022 prohibiting recovery during search/inspection.",
            "Please state the exact Show Cause Notice or Adjudication Order number, if any, under s. 73/74 CGST Act existing at the time my DRC-03 payment was made.",
            "Please provide copies of all statements recorded from me during the search under s. 70 CGST Act along with start and end timestamps.",
            "Please state the action taken on my retraction/grievance letter regarding coerced DRC-03 deposit.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "CBIC Vigilance / CPGRAMS / High Court Writ",
        "escalation_portal_url": "https://pgportal.gov.in/",
        "bribe_relevant": True,
    },
    {
        "id": "tax_04",
        "dept": "tax",
        "verdict": "illegal",
        "claim": "GST officer threatens arrest for a minor GST mismatch below the ₹2 crore statutory threshold or without Commissioner's written authorization",
        "keywords": ["gst arrest", "cgst 69", "cgst 132", "2 crore", "threshold", "commissioner", "mismatch", "threat"],
        "primary_ref": C(CGST_2017, "69"),
        "secondary_refs": [C(CGST_2017, "132"), K("21")],
        "rti_ref": RTI_S7,
        "law_citation": "CGST Act, 2017 s. 69 & s. 132 + CBIC Arrest Guidelines (Instruction 02/2022-23 dated 17.08.2022)",
        "statutory_rule": "Under s. 69 read with s. 132 of the CGST Act, 2017, arrest is legally permitted ONLY for specified serious offences (like fake invoicing or tax evasion) exceeding the statutory threshold (₹2 crore; non-bailable only above ₹5 crore) AND ONLY with the PRIOR WRITTEN AUTHORIZATION of the Commissioner recording 'reasons to believe'. Routine ITC mismatches or clerical errors CANNOT lead to arrest!",
        "sc_or_regulator_mandate": "CBIC Instruction No. 02/2022-23 (17 Aug 2022) and Supreme Court in Radhika Agarwal v. UOI (2025) mandate that arrest under s. 69 is a measure of last resort, requires written grounds of arrest served on the arrestee, and cannot be used for technical/interpretational disputes.",
        "what_to_say": "Sir, under s. 69 and s. 132 of the CGST Act and CBIC Instruction 02/2022-23, arrest requires tax evasion exceeding ₹2 crore and the Commissioner's prior written authorization with DIN and written grounds of arrest. Threatening arrest for a routine mismatch is illegal.",
        "do_not": "Do not pay cash or sign a false confessional statement under threat of arrest—demand any summons under s. 70 with a valid DIN and consult a tax advocate immediately.",
        "officer_penalty": "Arrest without Commissioner's recorded reasons is declared illegal by High Courts; officer faces departmental vigilance inquiry and PC Act s. 7A if threatening arrest to extort money.",
        "rti_authority": "Central Public Information Officer (CPIO), Principal Commissioner of Central GST / DGGI",
        "rti_questions": [
            "Please provide a copy of the Commissioner's written authorization with DIN under s. 69(1) CGST Act, if any, issued in my case.",
            "Please provide the quantified tax evasion figure alleged under s. 132 CGST Act and confirm whether it exceeds the ₹2 crore statutory threshold.",
            "Please provide a copy of CBIC Instruction No. 02/2022-23 (GST-Investigation) dated 17.08.2022 on arrest guidelines.",
            "Please provide copies of all DIN-bearing summons issued to me under s. 70 CGST Act.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "CBIC Vigilance / CPGRAMS / Anticipatory Bail (BNSS s. 482)",
        "escalation_portal_url": "https://pgportal.gov.in/",
        "bribe_relevant": True,
    },
    {
        "id": "tax_05",
        "dept": "tax",
        "verdict": "illegal",
        "claim": "Income Tax refund is withheld or adjusted arbitrarily without prior written intimation under s. 245 or statutory interest",
        "keywords": ["income tax refund", "withheld", "adjusted", "s.245", "244a", "interest", "intimation", "cpc"],
        "primary_ref": C(ITAX_1961, "245"),
        "secondary_refs": [C(ITAX_1961, "244A", "1")],
        "rti_ref": RTI_S6,
        "law_citation": "Income-tax Act, 1961 s. 245 & s. 244A",
        "statutory_rule": "Under s. 245 of the Income-tax Act, 1961, the Department CANNOT adjust your tax refund against any alleged past demand without first giving you a PRIOR WRITTEN INTIMATION and an opportunity to respond (typically 30 days). Further, under s. 244A, you are statutorily entitled to 0.5% per month (6% p.a.) simple interest for delayed refunds.",
        "sc_or_regulator_mandate": "Bombay, Delhi, and Karnataka High Courts repeatedly hold that prior intimation under s. 245 is MANDATORY, not directory—any adjustment made without prior notice is illegal and must be refunded with s. 244A interest.",
        "what_to_say": "Under s. 245 of the Income-tax Act, 1961, my refund cannot be adjusted without prior written intimation and hearing. I am filing an e-Nivaran grievance and RTI seeking the s. 245 notice and s. 244A interest calculation.",
        "do_not": "Do not ignore the 'Response to Outstanding Demand' tab on the Income Tax e-Filing portal—always file 'Disagree with Demand' with reasons within 30 days.",
        "officer_penalty": "Department must release refund with mandatory s. 244A interest; CPC/AO accountable via e-Nivaran and CPGRAMS.",
        "rti_authority": "Central Public Information Officer (CPIO), CPC Bengaluru / Jurisdictional Assessing Officer, Income Tax Dept",
        "rti_questions": [
            "Please provide the exact date and DIN of the prior written intimation issued to me under s. 245 of the Income-tax Act, 1961 before withholding/adjusting my refund for the specified Assessment Year.",
            "Please provide the complete computation of statutory refund interest under s. 244A of the Income-tax Act, 1961.",
            "Please provide a certified copy of the file notings, recorded reasons on file, and legal section cited on record for non-payment of my verified refund processed under s. 143(1).",
            "Please provide the action taken on my e-Nivaran grievance ticket number.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "Income Tax e-Nivaran / CPGRAMS",
        "escalation_portal_url": "https://www.incometax.gov.in/",
        "bribe_relevant": False,
    },

    # =========================================================================
    # 6. BANKS, RBI, LOAN APPS & RECOVERY AGENTS (6 checks)
    # =========================================================================
    {
        "id": "bank_01",
        "dept": "banking",
        "verdict": "illegal",
        "claim": "Loan recovery agent calls before 8 AM or after 7 PM, visits your workplace, threatens you, or shames you to contacts",
        "keywords": ["recovery agent", "loan", "harassment", "8 am", "7 pm", "contacts", "loan app", "rbi", "threat"],
        "primary_ref": C(RBI_1934, "45L", "1"),
        "secondary_refs": [C(BR_1949, "36", "1"), K("21")],
        "rti_ref": RTI_S6,
        "law_citation": "RBI Act, 1934 s. 45L + Banking Regulation Act, 1949 s. 35A/s. 36 + RBI Outsourcing of Financial Services & Recovery Agents Circular (12 Aug 2022)",
        "statutory_rule": "Under binding RBI Directions (Circular DOR.ORG.REC.65/21.04.158/2022-23 dated 12 Aug 2022), recovery agents of RBI-regulated Banks and NBFCs CANNOT call or contact borrowers before 8:00 AM or after 7:00 PM, CANNOT intimidate, abuse, or harass verbally/physically, CANNOT contact friends/family/colleagues to shame the borrower, and MUST carry bank authorization & ID. Note: Illegal unregistered loan apps fall outside RBI Ombudsman jurisdiction—report them immediately to National Cyber Crime Portal (cybercrime.gov.in / 1930) and local Police for criminal extortion (BNS s. 308).",
        "sc_or_regulator_mandate": "In ICICI Bank Ltd. v. Prakash Kaur (2007) 2 SCC 711, the Supreme Court condemned recovery by musclemen/goondas and held that banks are vicariously and criminally liable for illegal acts of their recovery agents.",
        "what_to_say": "You are violating RBI's binding 12 Aug 2022 Recovery Agent Guidelines. Calling outside 8 AM–7 PM, threatening me, or contacting my references is illegal. I am recording this call and filing a complaint with the RBI Integrated Ombudsman and Cyber Crime Police.",
        "do_not": "Do not pay cash directly to a recovery agent without an official bank receipt, and never install screen-sharing apps or grant contact permissions to unregulated loan apps.",
        "officer_penalty": "RBI can ban the Bank/NBFC from engaging recovery agents in that area + heavy monetary penalties; agent faces criminal FIR for criminal intimidation (BNS s. 351) and extortion (BNS s. 308).",
        "rti_authority": "Central Public Information Officer (CPIO), Reserve Bank of India (Consumer Education and Protection Department) / Public Sector Bank PIO",
        "rti_questions": [
            "Please provide the name, registration details, and authorization letter of the recovery agency assigned to my loan account.",
            "Please confirm whether the bank/NBFC has verified DRA (Debt Recovery Agent) certification from IIBF for the agent who contacted me.",
            "Please provide the action taken report on my formal complaint regarding violation of RBI's 12 Aug 2022 Recovery Agent Guidelines.",
            "Please provide a copy of the bank's Board-approved Fair Practices Code for loan recovery.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "RBI CMS (Integrated Ombudsman) / Cyber Crime (1930)",
        "escalation_portal_url": "https://cms.rbi.org.in/",
        "bribe_relevant": False,
    },
    {
        "id": "bank_02",
        "dept": "banking",
        "verdict": "illegal",
        "claim": "Bank refuses to reverse unauthorized UPI / credit card / netbanking fraud reported within 3 working days",
        "keywords": ["upi fraud", "unauthorized transaction", "credit card fraud", "zero liability", "3 days", "rbi circular", "bank refund"],
        "primary_ref": C(BR_1949, "36", "1"),
        "secondary_refs": [C(RBI_1934, "45JA", "1"), C(CPA_2019, "2")],
        "rti_ref": RTI_S6,
        "law_citation": "Banking Regulation Act, 1949 s. 35A/s. 36 + RBI Zero Liability Circular (DBR.No.Leg.BC.78/09.07.005/2017-18 dated 06.07.2017)",
        "statutory_rule": "Under RBI's binding 6 July 2017 Customer Protection Circular, a customer has ZERO LIABILITY for any unauthorized electronic banking transaction due to bank negligence OR third-party breach (where neither bank nor customer is at fault) if reported within 3 WORKING DAYS. The bank MUST shadow-credit the disputed amount within 10 WORKING DAYS and resolve within 90 days, and the burden of proving customer negligence lies ON THE BANK. Two key slabs also apply: (a) if the loss is due to customer negligence (e.g., sharing OTP/PIN), the customer bears the entire loss until reported to the bank; (b) reporting a third-party breach within 4 to 7 working days triggers capped limited liability (₹5,000 to ₹25,000 depending on account/card type).",
        "sc_or_regulator_mandate": "RBI Circular dated 06.07.2017 + National Consumer Disputes Redressal Commission (NCDRC) rulings mandate that banks cannot mechanically reject fraud claims without proving the customer willingly shared OTP/PIN.",
        "what_to_say": "Under RBI's binding Circular dated 6 July 2017, since I reported this unauthorized transaction within 3 working days, I have ZERO LIABILITY and you are legally required to credit the amount within 10 working days while investigating.",
        "do_not": "Do not delay reporting—call 1930 (National Cyber Crime Helpline) and block your card/account via bank helpline/email IMMEDIATELY so you have a timestamped complaint number. Note: Private banks (HDFC/ICICI/Axis) are NOT 'Public Authorities' under RTI Act s. 2(h), so file RTI only with Public Sector Banks (SBI/PNB/BoB) or with RBI for your Ombudsman complaint, and use RBI CMS (cms.rbi.org.in) for private banks.",
        "officer_penalty": "RBI Integrated Ombudsman orders full refund + interest + compensation for harassment; Consumer Commission awards damages for deficiency in service.",
        "rti_authority": "Central Public Information Officer (CPIO), Public Sector Bank (PSU banks only; non-PSU lenders are outside RTI s. 2(h) — escalate via RBI CMS) / Reserve Bank of India (RBI)",
        "rti_questions": [
            "Please provide the exact date and time my unauthorized transaction report was logged and a certified copy of the file notings/order recorded on my shadow-reversal request under RBI Circular dated 06.07.2017.",
            "Please provide the complete forensic/transaction audit trail (IP address, device ID, SMS/OTP delivery logs) relied upon by the bank.",
            "Please provide the name and designation of the Nodal Officer who reviewed my zero-liability claim.",
            "Please provide a copy of the bank's Board-approved Customer Compensation Policy for unauthorized electronic transactions.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "RBI Integrated Ombudsman (CMS) / National Cyber Crime (1930)",
        "escalation_portal_url": "https://cms.rbi.org.in/",
        "bribe_relevant": False,
    },
    {
        "id": "bank_03",
        "dept": "banking",
        "verdict": "illegal",
        "claim": "Bank forces you to buy insurance, mutual fund, or a locker as a condition to sanction a loan or open an account",
        "keywords": ["forced insurance", "bundled", "mis-selling", "home loan", "locker", "mutual fund", "tie-in", "unfair trade practice"],
        "primary_ref": C(CPA_2019, "2"),
        "secondary_refs": [C(BR_1949, "21", "1"), C(BR_1949, "36", "1")],
        "rti_ref": RTI_S6,
        "law_citation": "Consumer Protection Act, 2019 s. 2(47) (Unfair Trade Practice) + Banking Regulation Act, 1949 s. 21/s. 36 + RBI & IRDAI Anti-Bundling Guidelines",
        "statutory_rule": "Forcing a borrower or account holder to purchase a third-party insurance policy, ULIP, mutual fund, or safe deposit locker as a precondition for sanctioning a loan or opening an account is an illegal 'tie-in' / Unfair Trade Practice under s. 2(47) of the Consumer Protection Act, 2019 and strictly prohibited by RBI and IRDAI.",
        "sc_or_regulator_mandate": "RBI Master Directions on Mis-selling & Fair Practices Code + IRDAI Regulations explicitly prohibit banks from bundling insurance with loans or refusing to accept an external insurance policy of the customer's choice.",
        "what_to_say": "Under RBI Fair Practices guidelines and s. 2(47) of the Consumer Protection Act, bundling third-party insurance or investment products with my loan/account is an illegal unfair trade practice. Please give me in writing if you claim this policy is mandatory.",
        "do_not": "Do not sign any 'consent form' or blank insurance proposal form bundled inside your loan docket—if already forced, cancel within the 15–30 day IRDAI Free Look Period for a 100% refund!",
        "officer_penalty": "RBI Ombudsman orders full refund of coerced premium/fees + compensation; IRDAI penalizes corporate agent bank; Consumer Forum awards punitive damages.",
        "rti_authority": "Central Public Information Officer (CPIO), Public Sector Bank / Reserve Bank of India (RBI)",
        "rti_questions": [
            "Please confirm whether purchasing the specified insurance policy / mutual fund / locker is a mandatory condition under RBI guidelines for sanctioning my loan / opening my account.",
            "Please provide a copy of the bank's sanction letter and Key Fact Statement (KFS) showing all mandatory vs optional charges.",
            "Please provide the name and employee code of the branch official who insisted on bundling the third-party product.",
            "Please state the status of my Free-Look cancellation and full refund request.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "RBI Integrated Ombudsman (CMS) / IRDAI Bima Bharosa",
        "escalation_portal_url": "https://cms.rbi.org.in/",
        "bribe_relevant": False,
    },
    {
        "id": "bank_04",
        "dept": "banking",
        "verdict": "illegal",
        "claim": "Bank or NBFC fails to return original property title deeds within 30 days of full loan repayment (₹5,000/day compensation!)",
        "keywords": ["property papers", "title deeds", "loan closed", "30 days", "5000 per day", "noc", "rbi", "mortgage"],
        "primary_ref": C(RBI_1934, "45JA", "1"),
        "secondary_refs": [C(BR_1949, "36", "1"), C(CPA_2019, "2")],
        "rti_ref": RTI_S6,
        "law_citation": "RBI Act, 1934 s. 45JA + Banking Regulation Act, 1949 s. 35A/s. 36 + RBI Circular (DOR.MCS.REC.38/01.01.001/2023-24 dated 13.09.2023)",
        "statutory_rule": "Under RBI's binding Circular dated 13 September 2023 (effective 1 Dec 2023), EVERY Bank, NBFC, and Housing Finance Company MUST release all original movable/immovable property documents and remove registry charges within 30 DAYS of full loan repayment. For every day of delay beyond 30 days, the lender MUST pay you ₹5,000 PER DAY as statutory compensation!",
        "sc_or_regulator_mandate": "RBI Circular dated 13.09.2023 further mandates that if original property documents are lost or damaged by the lender, the lender must assist in obtaining certified duplicates at its own cost, gets an extra 30 days (total 60), and then pays ₹5,000/day penalty + damages.",
        "what_to_say": "My loan was fully repaid over 30 days ago. Under RBI's binding Circular dated 13 September 2023, you are legally bound to return my original title deeds immediately AND credit ₹5,000 per day of delay to my account.",
        "do_not": "Do not sign any 'no-claim' waiver forfeiting your ₹5,000/day compensation just to get your papers back—claim both your documents and the RBI compensation via RBI CMS. Note: Private banks/NBFCs are NOT 'Public Authorities' under RTI s. 2(h) (file RTI with Public Sector Banks directly, or escalate private banks via RBI CMS).",
        "officer_penalty": "Mandatory ₹5,000/day compensation payable to borrower by the Bank/NBFC + additional mental agony damages by RBI Ombudsman / Consumer Commission.",
        "rti_authority": "Central Public Information Officer (CPIO), Public Sector Bank (PSU banks only; non-PSU lenders/NBFCs are outside RTI s. 2(h) — escalate via RBI CMS) / Reserve Bank of India",
        "rti_questions": [
            "Please confirm the exact date of full closure of my loan account and the current physical location of my original property title deeds.",
            "Please provide a certified copy of the recorded file notings and official correspondence on record regarding non-return of my original property documents within 30 days under RBI Circular DOR.MCS.REC.38 dated 13.09.2023.",
            "Please provide the calculation of ₹5,000/day statutory compensation accrued to my account from Day 31 onwards.",
            "Please provide a certified copy of the current CERSAI and Sub-Registrar mortgage/hypothecation satisfaction filing record or pending request status for my closed loan account.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "RBI Integrated Ombudsman (CMS)",
        "escalation_portal_url": "https://cms.rbi.org.in/",
        "bribe_relevant": False,
    },
    {
        "id": "bank_05",
        "dept": "banking",
        "verdict": "illegal",
        "claim": "Credit bureau (CIBIL/Experian) or bank fails to fix a wrong credit report entry within 30 days (₹100/day RBI penalty!)",
        "keywords": ["cibil", "credit score", "credit report", "wrong entry", "30 days", "100 per day", "experian", "rbi"],
        "primary_ref": C(RBI_1934, "45JA", "1"),
        "secondary_refs": [C(BR_1949, "36", "1")],
        "rti_ref": RTI_S6,
        "law_citation": "RBI Act, 1934 s. 45JA + Credit Information Companies (Regulation) Act, 2005 + RBI Compensation Circular dated 26.10.2023",
        "statutory_rule": "Under RBI's binding Circular dated 26 October 2023 (effective 26 April 2024), a Credit Institution (Bank/NBFC) has 21 days and a Credit Information Company (CIBIL, Experian, Equifax, CRIF) has 9 days—total 30 CALENDAR DAYS—to resolve a credit report dispute. If unresolved beyond 30 days, the defaulting bank/CIC MUST pay you ₹100 PER DAY compensation!",
        "sc_or_regulator_mandate": "RBI Circular (DoR.FIN.REC.48/20.16.003/2023-24) mandates automatic credit of ₹100/day compensation directly to the complainant's bank account within 5 working days of dispute resolution, plus free full annual credit report.",
        "what_to_say": "Under RBI's binding Circular dated 26 October 2023, my CIBIL/credit dispute must be corrected within 30 calendar days, failing which you owe me ₹100 per day compensation. Please update the record and credit the accrued penalty.",
        "do_not": "Do not pay 'credit repair agencies' claiming they can boost your CIBIL score—raise the dispute directly with both the Bank and the CIC via email so the 30-day clock is formally documented. Note: Private banks and CICs are NOT 'Public Authorities' under RTI s. 2(h) — file RTI with Public Sector Banks directly or escalate private lenders/CICs via RBI CMS.",
        "officer_penalty": "Mandatory ₹100/day penalty payable by Bank/CIC + RBI Ombudsman award for credit defamation / loan rejection damages.",
        "rti_authority": "Central Public Information Officer (CPIO), Public Sector Bank (PSU banks only; non-PSU lenders/CICs are outside RTI s. 2(h) — escalate via RBI CMS) / Reserve Bank of India",
        "rti_questions": [
            "Please provide the exact date on which my credit report dispute was received and the date corrected data was transmitted to CIBIL/Experian/Equifax/CRIF.",
            "Please provide a certified copy of the file notings, dispute log, and official correspondence on record regarding the unresolved credit report entry beyond the 21/30-day deadline under RBI Circular dated 26.10.2023.",
            "Please provide the calculation and payment date of the ₹100/day statutory compensation due to me.",
            "Please provide a copy of the updated credit data confirmation sent to the Credit Information Company.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "RBI Integrated Ombudsman (CMS)",
        "escalation_portal_url": "https://cms.rbi.org.in/",
        "bribe_relevant": False,
    },
    {
        "id": "bank_06",
        "dept": "banking",
        "verdict": "illegal",
        "claim": "Bank refuses to accept/exchange torn or soiled notes, or refuses to open a zero-balance Basic Savings Bank Deposit (BSBD) account",
        "keywords": ["soiled notes", "torn notes", "mutilated", "zero balance", "bsbda", "basic savings", "rbi", "note exchange"],
        "primary_ref": C(RBI_1934, "28"),
        "secondary_refs": [C(BR_1949, "36", "1")],
        "rti_ref": RTI_S6,
        "law_citation": "RBI Act, 1934 s. 28 + RBI (Note Refund) Rules, 2009 + RBI Master Direction on BSBD Accounts",
        "statutory_rule": "Under s. 28 of the RBI Act, 1934 and RBI's Master Direction on Facility for Exchange of Notes and Coins, ALL commercial bank branches are legally bound to exchange soiled and mutilated currency notes even for non-customers free of charge. Similarly, ALL banks MUST offer a zero-balance Basic Savings Bank Deposit (BSBD) account with no minimum balance requirement.",
        "sc_or_regulator_mandate": "RBI imposes ₹10,000 penalty per violation on bank branches refusing to exchange soiled/mutilated notes or coins, and prohibits banks from forcing minimum-balance accounts when a customer asks for a BSBD account.",
        "what_to_say": "Under RBI's Master Direction on Note Exchange (RBI Act s. 28) and BSBDA norms, every bank branch is legally obligated to exchange soiled/mutilated notes and offer a zero-balance BSBD account. Please provide your refusal in writing so I may escalate to RBI CMS.",
        "do_not": "Do not accept a teller's excuse that 'only home branch exchanges notes' or 'zero-balance accounts are closed'—ask for the Branch Manager and note the branch IFSC.",
        "officer_penalty": "RBI monetary penalty (₹10,000+ per instance) + Ombudsman direction against the bank.",
        "rti_authority": "Central Public Information Officer (CPIO), Public Sector Bank / Reserve Bank of India",
        "rti_questions": [
            "Please confirm whether the specified bank branch is authorized and required under RBI Master Directions to exchange soiled/mutilated currency notes for the public.",
            "Please confirm whether the branch offers Basic Savings Bank Deposit (BSBD) zero-balance accounts as mandated by RBI.",
            "Please state the number of BSBD accounts opened at this branch in the last 6 months.",
            "Please provide the name and contact details of the Regional Manager / Principal Nodal Officer for customer grievances.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "RBI Integrated Ombudsman (CMS)",
        "escalation_portal_url": "https://cms.rbi.org.in/",
        "bribe_relevant": False,
    },

    # =========================================================================
    # 7. ELECTRICITY, TELECOM, AIRLINES & CONSUMER (6 checks)
    # =========================================================================
    {
        "id": "cons_01",
        "dept": "consumer",
        "verdict": "illegal",
        "claim": "Electricity DISCOM disconnects your power supply without 15 clear days' prior written notice",
        "keywords": ["electricity", "power cut", "disconnection", "discom", "15 days notice", "electricity act 56", "meter", "bill"],
        "primary_ref": C(ELEC_2003, "56", "1"),
        "secondary_refs": [C(CPA_2019, "2")],
        "rti_ref": RTI_S6,
        "law_citation": "Electricity Act, 2003 s. 56(1) & s. 56(2) + Electricity (Rights of Consumers) Rules, 2020",
        "statutory_rule": "Under s. 56(1) of the Electricity Act, 2003, a distribution licensee (DISCOM) CANNOT cut off your electricity supply for unpaid dues without giving NOT LESS THAN 15 CLEAR DAYS' NOTICE IN WRITING. Further, under s. 56(2), no sum due for more than 2 years can be recovered unless shown continuously as recoverable arrears!",
        "sc_or_regulator_mandate": "Electricity (Rights of Consumers) Rules, 2020 guarantee statutory compensation for wrongful disconnection and require reconnection within 6–24 hours of clearing undisputed dues.",
        "what_to_say": "Under s. 56(1) of the Electricity Act, 2003, you cannot disconnect my electricity without giving 15 clear days' prior written notice. Please show me the dated written notice; otherwise I am filing an urgent complaint with the Consumer Grievance Redressal Forum (CGRF) and Electricity Ombudsman.",
        "do_not": "Do not pay cash to linemen who threaten immediate disconnection—pay undisputed bill amounts only via official DISCOM app/portal and protest disputed arrears in writing under s. 56(1)(b).",
        "officer_penalty": "Mandatory reconnection + statutory compensation under Electricity (Rights of Consumers) Rules + CGRF / Electricity Ombudsman penalty on DISCOM.",
        "rti_authority": "Public Information Officer, Electricity Distribution Company (DISCOM) / State Electricity Regulatory Commission",
        "rti_questions": [
            "Please provide a certified copy and proof of delivery of the mandatory 15 clear days' written notice issued under s. 56(1) of the Electricity Act, 2003 prior to disconnecting my connection.",
            "Please provide the itemized bill and arrears history for my Consumer Number for the last 24 months.",
            "Please provide the name and designation of the Junior Engineer / Executive Engineer who authorized the disconnection.",
            "Please provide the contact details of the Consumer Grievance Redressal Forum (CGRF) and Electricity Ombudsman for this division.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "DISCOM CGRF / Electricity Ombudsman / National Consumer Helpline (1915)",
        "escalation_portal_url": "https://consumerhelpline.gov.in/",
        "bribe_relevant": True,
    },
    {
        "id": "cons_02",
        "dept": "consumer",
        "verdict": "illegal",
        "claim": "Restaurant or hotel forces a mandatory 'Service Charge' on your food bill against your consent",
        "keywords": ["service charge", "restaurant", "hotel", "food bill", "ccpa", "tip", "mandatory", "consumer"],
        "primary_ref": C(CPA_2019, "2"),
        "secondary_refs": [C(CPA_2019, "35")],
        "rti_ref": RTI_S6,
        "law_citation": "Consumer Protection Act, 2019 s. 2(47) (Unfair Trade Practice) + CCPA Guidelines (4 July 2022) upheld by Delhi HC Single Judge (28 March 2025; DB appeal LPA 286/2025)",
        "statutory_rule": "Adding 'Service Charge' automatically or by default to a restaurant/hotel food bill and forcing consumers to pay it is an Unfair Trade Practice under s. 2(47) of the Consumer Protection Act, 2019. A tip or service charge is strictly VOLUNTARY and optional.",
        "sc_or_regulator_mandate": "In NRAI v. Union of India (Delhi High Court Single Judge, 28 March 2025, following earlier 2022 interim stay litigation), the Court UPHELD the Central Consumer Protection Authority (CCPA) Guidelines of 4 July 2022 and imposed ₹1 lakh costs, holding that mandatory collection of service charge (or GST on service charge) is contrary to law; note that NRAI/FHRAI have filed a Division Bench appeal (LPA 286/2025).",
        "what_to_say": "Under CCPA Guidelines upheld by the Delhi High Court in March 2025, Service Charge is strictly optional and cannot be added by default. Please remove the Service Charge and reissue the GST invoice.",
        "do_not": "Do not confuse GST (which is a legal tax) with 'Service Charge' (which goes straight to the restaurant)—pay the food bill + GST, keep the bill photo, and complain on NCH 1915 / e-Daakhil if they refuse to remove it.",
        "officer_penalty": "CCPA penalty up to ₹10 lakh + District Consumer Commission order for refund + compensation for unfair trade practice.",
        "rti_authority": "Central Public Information Officer (CPIO), Central Consumer Protection Authority (CCPA), Department of Consumer Affairs",
        "rti_questions": [
            "Please provide the current status and action taken on my National Consumer Helpline (NCH) / CCPA complaint against the specified restaurant for levying mandatory service charge.",
            "Please provide a copy of the CCPA Guidelines dated 04.07.2022 prohibiting default/mandatory service charge by hotels and restaurants.",
            "Please state the number of penalties imposed by CCPA on restaurants for illegal service charge collection in the past 12 months.",
            "Please confirm the procedure for escalating unresolved NCH complaints to CCPA for class-action enforcement.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "National Consumer Helpline (1915) / e-Jagriti (Consumer Commission)",
        "escalation_portal_url": "https://consumerhelpline.gov.in/",
        "bribe_relevant": False,
    },
    {
        "id": "cons_03",
        "dept": "consumer",
        "verdict": "illegal",
        "claim": "Shop, mall, or cinema charges above printed MRP or refuses to issue a bill / tax invoice",
        "keywords": ["mrp", "overcharging", "above mrp", "bill", "invoice", "cinema", "cooling charge", "consumer"],
        "primary_ref": C(CPA_2019, "2"),
        "secondary_refs": [C(CGST_2017, "168", "1")],
        "rti_ref": RTI_S6,
        "law_citation": "Consumer Protection Act, 2019 s. 2(9) & s. 2(47) + Legal Metrology (Packaged Commodities) Rules, 2011 Rule 18(2)",
        "statutory_rule": "Under Rule 18(2) of the Legal Metrology (Packaged Commodities) Rules, 2011, NO retail dealer or person can sell any pre-packaged commodity at a price EXCEEDING the Maximum Retail Price (MRP), which is inclusive of all taxes (no extra 'cooling charge' or 'carry bag' with brand logo!). Refusing to issue a bill/cash memo is an explicit Unfair Trade Practice under s. 2(47)(vii) of the Consumer Protection Act, 2019.",
        "sc_or_regulator_mandate": "NCDRC and Legal Metrology enforcement strictly penalize overcharging above MRP and charging for brand-logo carry bags; refusing a bill violates consumer rights under s. 2(9) CPA 2019.",
        "what_to_say": "Charging above the printed MRP violates Legal Metrology Rule 18(2), and refusing to issue a bill is an Unfair Trade Practice under s. 2(47) of the Consumer Protection Act, 2019. Please charge the exact MRP and give me a printed receipt.",
        "do_not": "Do not pay cash without proof—pay via UPI/card so the exact overcharged amount and merchant name are recorded, and photograph the product's printed MRP.",
        "officer_penalty": "Fine up to ₹25,000–₹1,00,000 under Legal Metrology Act s. 36 + Consumer Commission compensation + GST tax evasion inquiry for refusing tax invoice.",
        "rti_authority": "Public Information Officer, Controller of Legal Metrology (Weights & Measures) / Department of Consumer Affairs",
        "rti_questions": [
            "Please provide the inspection and action taken report on my complaint against the specified retailer for selling packaged goods above printed MRP.",
            "Please state the statutory penalty prescribed under the Legal Metrology Act, 2009 for selling above MRP.",
            "Please provide the contact details of the Inspector of Legal Metrology having jurisdiction over the specified market/mall.",
            "Please confirm the timeline for completing enforcement action on consumer overcharging complaints.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "National Consumer Helpline (1915) / State Legal Metrology",
        "escalation_portal_url": "https://consumerhelpline.gov.in/",
        "bribe_relevant": False,
    },
    {
        "id": "cons_04",
        "dept": "consumer",
        "verdict": "illegal",
        "claim": "Store or e-commerce seller puts 'No Refund / No Return' on defective goods or deficient services",
        "keywords": ["no refund", "no return", "defective", "exchange", "store policy", "ecommerce", "consumer", "warranty"],
        "primary_ref": C(CPA_2019, "2"),
        "secondary_refs": [C(CPA_2019, "35")],
        "rti_ref": RTI_S6,
        "law_citation": "Consumer Protection Act, 2019 s. 2(47)(viii) + Consumer Protection (E-Commerce) Rules, 2020 Rule 6(3)",
        "statutory_rule": "Under s. 2(47)(viii) of the Consumer Protection Act, 2019, refusing to take back or withdraw DEFECTIVE goods or discontinue DEFICIENT services and refusing to refund the consideration within the bill's stipulated period (or 30 days) is a statutory UNFAIR TRADE PRACTICE. A shop's 'Goods once sold will not be taken back / No Refund' board has ZERO legal validity for defective items!",
        "sc_or_regulator_mandate": "Rule 6(3) of the Consumer Protection (E-Commerce) Rules, 2020 expressly prohibits any e-commerce seller from refusing to take back defective, counterfeit, or late-delivered goods or refusing refund.",
        "what_to_say": "Under s. 2(47)(viii) of the Consumer Protection Act, 2019, a 'No Refund' policy is legally void for defective goods. You are legally required to replace the defective item or refund my full amount within 30 days.",
        "do_not": "Do not accept 'store credit only' if you want a refund for a defective product—keep the original invoice, unboxing video/photos, and written communication.",
        "officer_penalty": "District Consumer Commission orders full refund + interest + compensation for harassment + litigation costs (e-Jagriti online filing requires no lawyer!).",
        "rti_authority": "Central Public Information Officer (CPIO), Department of Consumer Affairs / CCPA",
        "rti_questions": [
            "Please provide the action taken status on my National Consumer Helpline (NCH) docket regarding refusal to refund a defective product.",
            "Please provide a copy of the CCPA advisory prohibiting 'No Return / No Refund' clauses for defective goods.",
            "Please state the designated Grievance Officer details registered with the Ministry for the specified e-commerce platform.",
            "Please confirm the procedure for filing an online complaint on the e-Jagriti / e-Daakhil portal.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "National Consumer Helpline (1915) / e-Jagriti Online Consumer Court",
        "escalation_portal_url": "https://e-jagriti.gov.in/",
        "bribe_relevant": False,
    },
    {
        "id": "cons_05",
        "dept": "consumer",
        "verdict": "illegal",
        "claim": "Airline denies boarding (overbooking) or cancels flight without statutory refund, meals, or DGCA compensation",
        "keywords": ["airline", "flight cancelled", "denied boarding", "dgca", "refund", "compensation", "airsewa", "overbooked"],
        "primary_ref": C(CPA_2019, "2"),
        "secondary_refs": [C(CPA_2019, "35")],
        "rti_ref": RTI_S6,
        "law_citation": "Consumer Protection Act, 2019 s. 2(11) (Deficiency in Service) + DGCA Civil Aviation Requirement (CAR) Section 3, Series M, Part IV",
        "statutory_rule": "Under binding DGCA Passenger Charter (CAR Section 3, Series M, Part IV): (1) For involuntary denied boarding due to overbooking, airline must pay up to ₹20,000 compensation + alternate flight/refund; (2) For cancellation without 2 weeks' prior notice, full refund OR alternate flight + ₹5,000–₹10,000 compensation; (3) For delays >2–6 hours, FREE meals/refreshments and hotel stay (for overnight delays).",
        "sc_or_regulator_mandate": "DGCA CAR mandates cash/bank refund (not forced 'credit shell' vouchers) within 7 working days for credit card bookings and immediately for cash bookings; Consumer Commissions routinely award extra compensation for deficiency in service.",
        "what_to_say": "Under DGCA CAR Section 3, Series M, Part IV, I am entitled to a full cash refund (not a credit voucher) plus statutory compensation/meals/hotel stay. Please give me a written Denial of Boarding / Cancellation Certificate right now.",
        "do_not": "Do not click 'Accept Credit Shell' on the airline app if you want a cash refund—once you accept a voucher voluntarily, airlines claim you waived cash refund.",
        "officer_penalty": "DGCA enforcement penalty on airline + AirSewa escalation + Consumer Commission compensation for deficiency in service.",
        "rti_authority": "Central Public Information Officer (CPIO), Directorate General of Civil Aviation (DGCA), Ministry of Civil Aviation",
        "rti_questions": [
            "Please provide the action taken report on my AirSewa grievance number regarding flight cancellation / denied boarding.",
            "Please confirm whether the airline submitted any 'extraordinary circumstances' justification to DGCA for cancelling the specified flight number and date.",
            "Please provide a copy of the latest DGCA CAR Section 3, Series M, Part IV compensation slab table.",
            "Please state the penalties imposed by DGCA on the specified airline in the last 12 months for Passenger Charter violations.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "AirSewa (DGCA Official Portal) / National Consumer Helpline (1915)",
        "escalation_portal_url": "https://airsewa.gov.in/",
        "bribe_relevant": False,
    },
    {
        "id": "cons_06",
        "dept": "consumer",
        "verdict": "illegal",
        "claim": "Telecom operator blocks Mobile Number Portability (MNP) or activates paid Value Added Services (VAS) without explicit double consent",
        "keywords": ["mnp", "porting", "telecom", "sim", "vas", "trai", "airtel", "jio", "vi", "bsnl", "consent"],
        "primary_ref": C(TELECOM_2023, "32", "1"),
        "secondary_refs": [C(CPA_2019, "2")],
        "rti_ref": RTI_S6,
        "law_citation": "Telecommunications Act, 2023 s. 32 + Consumer Protection Act, 2019 s. 2(47) + TRAI MNP Regulations & Double-Consent VAS Directions",
        "statutory_rule": "Under TRAI Telecommunication Mobile Number Portability Regulations, a telecom operator CANNOT reject your UPC / MNP porting request except on narrow grounds (e.g., <90 days since activation or genuine unpaid postpaid bill)—and under TRAI VAS Directions, NO paid Value Added Service (caller tunes, packs) can be activated without explicit DOUBLE CONSENT. Any unauthorized deduction must be refunded within 24 hours!",
        "sc_or_regulator_mandate": "TRAI imposes financial disincentives up to ₹10,000 per wrongful MNP rejection; s. 32 of the Telecommunications Act, 2023 mandates transparent online grievance redressal for every telecom user.",
        "what_to_say": "Under TRAI MNP Regulations and Double-Consent VAS Directions, blocking my port-out without valid ground or charging for unconsented VAS is illegal. Please issue my complaint docket number and refund the deducted amount within 24 hours, or I am escalating to your Appellate Authority and TRAI/CPGRAMS.",
        "do_not": "Do not let customer care close your ticket orally—always send a written email to the operator's Nodal/Appellate Officer and keep your SMS PORT 1900 screenshot.",
        "officer_penalty": "TRAI financial disincentive up to ₹10,000 per wrongful MNP rejection + full VAS refund + Consumer Commission damages.",
        "rti_authority": "Central Public Information Officer (CPIO), Telecom Regulatory Authority of India (TRAI) / Department of Telecommunications (DoT)",
        "rti_questions": [
            "Please provide the action taken report on my CPGRAMS / DoT / TRAI grievance regarding wrongful MNP rejection or unauthorized VAS activation.",
            "Please confirm the statutory grounds on which a Telecom Service Provider is permitted to reject a Mobile Number Portability request under TRAI Regulations.",
            "Please state the financial disincentives imposed by TRAI on the specified operator in the last 12 months for wrongful MNP rejections.",
            "Please confirm whether the operator produced valid double-consent logs for the disputed VAS charge.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "CPGRAMS (Dept of Telecom) / National Consumer Helpline (1915)",
        "escalation_portal_url": "https://pgportal.gov.in/",
        "bribe_relevant": False,
    },

    # =========================================================================
    # 8. COLLEGES, HOSPITALS, LANDLORDS, EMPLOYERS & PRIVATE AADHAAR (8 checks)
    # =========================================================================
    {
        "id": "inst_01",
        "dept": "institutions",
        "verdict": "illegal",
        "claim": "College or university refuses to return your original marksheets/certificates or refuses UGC-mandated fee refund on withdrawal",
        "keywords": ["college", "university", "original certificates", "marksheet", "fee refund", "ugc", "aicte", "withdrawal"],
        "primary_ref": C(CPA_2019, "2"),
        "secondary_refs": [K("21")],
        "rti_ref": RTI_S6,
        "law_citation": "Consumer Protection Act, 2019 s. 2(42) & s. 2(47) + UGC Fee Refund Policy 2024-25 & UGC Notification on Retention of Original Certificates (Oct 2018)",
        "statutory_rule": "Under binding UGC Notification (Oct 2018) and UGC Fee Refund Policy (12 June 2024), NO Higher Educational Institution (government or private) can take or retain a student's original academic/personal certificates (10th/12th marksheets, TC, migration) in custody! Institutions may only verify originals and return them IMMEDIATELY. On withdrawal within the UGC timeline, 100% fee refund (max ₹1,000 processing fee) is mandatory.",
        "sc_or_regulator_mandate": "UGC and AICTE circulars warn that retaining original certificates or withholding fee refunds invites withdrawal of affiliation, freezing of grants, and debarment from admitting students.",
        "what_to_say": "Under UGC's binding October 2018 Notification and 2024 Fee Refund Policy, retaining my original marksheets/certificates or withholding my refund is strictly illegal. Please return my originals today and process my refund, or I am filing on UGC e-Samadhaan and Consumer Court.",
        "do_not": "Do not hand over original 10th/12th marksheets during admission—submit self-attested photocopies after showing originals for on-the-spot verification.",
        "officer_penalty": "UGC can withdraw recognition/affiliation, withhold grants, and name-and-shame the institution; Consumer Commission awards full fee refund + compensation.",
        "rti_authority": "Central Public Information Officer (CPIO), University Grants Commission (UGC) / AICTE / Public University PIO",
        "rti_questions": [
            "Please provide the action taken report on my UGC e-Samadhaan / AICTE complaint against the specified institution for withholding original certificates / fee refund.",
            "Please provide a certified copy of the UGC Notification on Non-Retention of Original Certificates (Oct 2018) and UGC Fee Refund Policy 2024-25 along with the list of institutions/categories to which they apply.",
            "Please state the punitive action initiated by UGC/AICTE against the institution for violating refund/certificate norms.",
            "Please provide the name and contact details of the University Ombudsperson designated under UGC Redressal of Grievances of Students Regulations, 2023.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "UGC e-Samadhaan Portal / AICTE Grievance / e-Jagriti",
        "escalation_portal_url": "https://samadhaan.ugc.ac.in/",
        "bribe_relevant": False,
    },
    {
        "id": "inst_02",
        "dept": "institutions",
        "verdict": "illegal",
        "claim": "Hospital detains a patient or refuses to release a deceased person's body over unpaid medical bills",
        "keywords": ["hospital", "detain patient", "dead body", "unpaid bill", "discharge", "patient rights", "art 21", "clinical establishments"],
        "primary_ref": K("21"),
        "secondary_refs": [C(CEA_2010, "12", "1")],
        "rti_ref": RTI_S7,
        "law_citation": "Constitution of India Art. 21 + Clinical Establishments Act, 2010 s. 12 (in adopting States/UTs) / State Nursing Homes Acts + MoHFW / NHRC Charter of Patients' Rights",
        "statutory_rule": "A hospital has ZERO legal right to detain a live patient (wrongful confinement under BNS s. 127) OR withhold a deceased patient's body (violation of dignity of the dead under Art. 21) over a disputed or unpaid hospital bill. A hospital's only lawful remedy for unpaid bills is a civil recovery suit—never holding a human being or dead body hostage! Note: The Art. 21 constitutional prohibition applies pan-India; the Clinical Establishments Act, 2010 (an Art. 252 statute) applies in adopting States (~11–12 States) and most UTs, while non-adopting States (e.g., Maharashtra, Tamil Nadu, Karnataka, Kerala, Gujarat, West Bengal, Delhi, MP) enforce equivalent hospital registration duties under their own State Nursing Homes / Clinical Establishments Acts.",
        "sc_or_regulator_mandate": "Bombay High Court (Sanjay Prajapati v. State of Maharashtra), Delhi High Court, and the NHRC/MoHFW Charter of Patients' Rights (Clause 15) explicitly declare detaining a patient or dead body for unpaid bills ILLEGAL and direct police to immediately secure release.",
        "what_to_say": "Detaining a patient or withholding a deceased body over an unpaid bill is illegal wrongful confinement under BNS s. 127 and violates Article 21 and the NHRC Patients' Rights Charter. Release the patient/body immediately and give us the itemized bill, or we are calling Police 112 and the Chief Medical Officer right now.",
        "do_not": "Do not get into a physical scuffle with hospital security—immediately dial 112 (Police) and the District Chief Medical Officer (CMO), and record the refusal on video.",
        "officer_penalty": "Criminal FIR for wrongful confinement (BNS s. 127) + cancellation of hospital registration under Clinical Establishments Act / State Nursing Homes Act + heavy NHRC/Consumer Court damages.",
        "rti_authority": "Public Information Officer, Office of the Chief Medical Officer (CMO) / State Health Department (mark 'LIFE & LIBERTY — 48 HOURS')",
        "rti_questions": [
            "Please provide the registration status and licence validity of the specified hospital under the Clinical Establishments Act / State Nursing Homes Act.",
            "Please provide a copy of the State Health Department directive implementing the NHRC/MoHFW Charter of Patients' Rights prohibiting detention of patients or dead bodies for bills.",
            "Please provide the inquiry and action taken report on my complaint against the hospital.",
            "Please state the statutory itemized-billing rules applicable to private hospitals in this district.",
        ],
        "rti_life_liberty": True,
        "escalation_portal_name": "Emergency Police 112 / NHRC / District CMO / National Consumer Helpline",
        "escalation_portal_url": "https://hrcnet.nic.in/",
        "bribe_relevant": False,
    },
    {
        "id": "inst_03",
        "dept": "institutions",
        "verdict": "illegal",
        "claim": "Private hotel, school, gym, or employer forces you to submit Aadhaar card when you offer another valid ID (Driving Licence/Passport/Voter ID)",
        "keywords": ["private aadhaar", "hotel", "school", "gym", "employer", "aadhaar 57", "puttaswamy", "masked aadhaar", "id proof"],
        "primary_ref": K("21"),
        "secondary_refs": [C(AADHAAR_2016, "7"), C(AADHAAR_2016, "29", "1")],
        "rti_ref": RTI_S6,
        "law_citation": "Constitution of India Art. 21 + Aadhaar Act, 2016 s. 7, s. 29 & s. 4(3) (Aadhaar Amendment Act, 2019; s. 57 struck down in K.S. Puttaswamy 2018)",
        "statutory_rule": "Section 57 of the Aadhaar Act, 2016—which previously allowed private companies to demand Aadhaar—was STRUCK DOWN AS UNCONSTITUTIONAL by the Supreme Court in 2018 and omitted by the 2019 Amendment! No private hotel, school, gym, telecom shop, or private employer can force you to hand over your Aadhaar card when you offer another valid government photo ID (Voter ID, Passport, Driving Licence). Note: Under the Aadhaar and Other Laws (Amendment) Act, 2019 s. 4(3)/(4), banks (under PMLA s. 11A), telecom licensees, and UIDAI-authorized entities may perform Aadhaar authentication ONLY when voluntarily chosen by the citizen—never compulsorily. Even where you voluntarily share Aadhaar, UIDAI permits Masked Aadhaar.",
        "sc_or_regulator_mandate": "In K.S. Puttaswamy (Aadhaar, 2018 5-Judge Bench), the Supreme Court held private entities cannot mandate Aadhaar authentication, and UIDAI's official advisory warns citizens against sharing unmasked Aadhaar photocopies with unlicensed private entities.",
        "what_to_say": "Under the Supreme Court's Puttaswamy judgment (which struck down s. 57 of the Aadhaar Act) and s. 4(3) of the 2019 Amendment, private entities cannot force Aadhaar when I am offering my valid Passport/Driving Licence/Voter ID. If you still note ID, I will only show Masked Aadhaar or an alternate government ID.",
        "do_not": "Do not let private reception desks photocopy or WhatsApp your unmasked 12-digit Aadhaar number—use UIDAI's Masked Aadhaar (last 4 digits only) if you choose to share it.",
        "officer_penalty": "UIDAI penalty up to ₹1 crore under Aadhaar Act for unauthorized collection/use of Aadhaar + privacy tort damages under Art. 21 & DPDP Act 2023.",
        "rti_authority": "Central Public Information Officer (CPIO), Unique Identification Authority of India (UIDAI)",
        "rti_questions": [
            "Please provide a copy of UIDAI's official advisory clarifying that private entities (hotels, schools, employers) cannot mandate Aadhaar or collect unmasked Aadhaar photocopies.",
            "Please confirm whether the specified private entity holds a valid UIDAI licence/KUA authorization to demand Aadhaar.",
            "Please provide the action taken on my grievance regarding unauthorized demand of Aadhaar by a private entity.",
            "Please confirm that Masked Aadhaar downloaded from myAadhaar is legally valid wherever Aadhaar is voluntarily provided.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "UIDAI Grievance Portal (1947) / National Consumer Helpline",
        "escalation_portal_url": "https://myaadhaar.uidai.gov.in/",
        "bribe_relevant": False,
    },
    {
        "id": "inst_04",
        "dept": "institutions",
        "verdict": "illegal",
        "claim": "Company or app collects/shares your personal data without clear consent or refuses your request to erase/delete your data",
        "keywords": ["data privacy", "dpdp", "personal data", "delete data", "consent", "spam", "data breach", "erasure"],
        "primary_ref": C(DPDP_2023, "6"),
        "secondary_refs": [C(DPDP_2023, "12", "1"), K("21")],
        "rti_ref": RTI_S6,
        "law_citation": "Digital Personal Data Protection (DPDP) Act, 2023 s. 1(2), s. 6 & s. 12 + Constitution Art. 21 (Puttaswamy Right to Privacy)",
        "statutory_rule": "Under s. 6 of the DPDP Act, 2023, consent to process personal data MUST be free, specific, informed, unconditional, and unambiguous—and you have the right to WITHDRAW consent as easily as you gave it. Under s. 12, you have the statutory right to correction, completion, updating, and ERASURE of your personal data. Commencement caveat: Under s. 1(2) of the DPDP Act, 2023, substantive enforcement provisions (s. 6, s. 12) and Data Protection Board penalties operate in phases as notified by the Central Government along with the DPDP Rules; until full commencement, citizens can immediately invoke Art. 21 Right to Privacy, IT Act s. 43A / SPDI Rules, and Consumer Protection Act remedies.",
        "sc_or_regulator_mandate": "In Justice K.S. Puttaswamy v. UOI (2017, 9-Judge Bench), the Supreme Court declared Right to Privacy a Fundamental Right under Art. 21; once fully commenced under s. 1(2) & notified Rules, the DPDP Act, 2023 empowers the Data Protection Board of India to levy penalties up to ₹250 crore for breaches.",
        "what_to_say": "Under Article 21 (Right to Privacy) and the statutory principles of s. 6 and s. 12 of the Digital Personal Data Protection Act, 2023, I formally withdraw my consent and demand immediate erasure of my personal data and confirmation from your Data Protection / Grievance Officer.",
        "do_not": "Do not ignore unsolicited data sharing—send a written email to the company's Grievance Officer citing Art. 21 and DPDP Act s. 6(4) & s. 12(3) to create a legally enforceable record.",
        "officer_penalty": "Penalties up to ₹50 crore to ₹250 crore under the Schedule to the DPDP Act, 2023 by the Data Protection Board of India (upon s. 1(2) commencement notification) + immediate Consumer Court & CERT-In / IT Act remedies.",
        "rti_authority": "Central Public Information Officer (CPIO), Ministry of Electronics and Information Technology (MeitY)",
        "rti_questions": [
            "Please provide the current notification status and effective dates of rules under the Digital Personal Data Protection Act, 2023.",
            "Please provide the official portal/mechanism for citizens to lodge complaints with the Data Protection Board of India.",
            "Please confirm the action taken on my grievance regarding unauthorized personal data harvesting/refusal to erase data.",
            "Please provide the applicable CERT-In / MeitY guidelines for reporting personal data breaches by private companies.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "MeitY / CERT-In / National Consumer Helpline (1915)",
        "escalation_portal_url": "https://www.cert-in.org.in/",
        "bribe_relevant": False,
    },
    {
        "id": "inst_05",
        "dept": "institutions",
        "verdict": "illegal",
        "claim": "Hospital refuses emergency stabilizing treatment to an accident or critical patient demanding advance cash deposit or police FIR first",
        "keywords": ["emergency", "accident", "hospital refused", "advance deposit", "stabilize", "parmanand katara", "art 21", "golden hour"],
        "primary_ref": C(CEA_2010, "12", "2"),
        "secondary_refs": [K("21")],
        "rti_ref": RTI_S7,
        "law_citation": "Constitution of India Art. 21 (Pt. Parmanand Katara v. UOI 1989) + Clinical Establishments Act, 2010 s. 12(2) (in adopting States/UTs) / State Nursing Homes Acts",
        "statutory_rule": "Under Article 21 of the Constitution (binding pan-India on EVERY government and private hospital) and s. 12(2) of the Clinical Establishments Act, 2010 (an Art. 252 statute in force in ~11–12 adopting States & most UTs, with equivalent emergency-care duties under State Nursing Homes / Clinical Establishments Acts in non-adopting States such as MH, TN, KA, KL, GJ, WB, DL, MP), EVERY hospital is legally bound to provide immediate emergency medical examination and stabilizing treatment to any person brought in an emergency medical condition—WITHOUT demanding advance payment or waiting for a police FIR!",
        "sc_or_regulator_mandate": "In Pt. Parmanand Katara v. Union of India (1989 AIR 2039), the Supreme Court held that preservation of human life is paramount under Art. 21: EVERY doctor and hospital across India has an absolute professional & constitutional obligation to extend immediate emergency care without procedural/police/payment delays. Also protected by MoRTH Good Samaritan Rules (MV Act s. 134A).",
        "what_to_say": "Under Article 21 (Pt. Parmanand Katara v. UOI) and Clinical Establishments / State Hospital laws, refusing emergency stabilizing treatment for want of an advance deposit or police report is illegal. Stabilize the patient immediately—I am recording this and calling 112 and the District CMO.",
        "do_not": "Do not delay moving a critical patient if a private hospital stubbornly refuses—record the refusal on video for later prosecution/licence cancellation while rushing to the nearest emergency trauma centre (call 108/112).",
        "officer_penalty": "Cancellation of hospital licence + National Medical Commission (NMC) suspension of doctor's licence + criminal negligence liability + heavy Art. 21 compensation.",
        "rti_authority": "Public Information Officer, Office of the Chief Medical Officer (CMO) / State Medical Council (mark 'LIFE & LIBERTY — 48 HOURS')",
        "rti_questions": [
            "Please provide the inquiry and action taken report against the specified hospital for refusing emergency stabilizing treatment under s. 12(2) of the Clinical Establishments Act, 2010 / applicable State Act.",
            "Please provide a copy of the State Health Department circular enforcing Pt. Parmanand Katara (1989 SC) emergency care obligations on private hospitals.",
            "Please confirm the registration/licence number of the hospital and whether show-cause notice for suspension has been issued.",
            "Please provide the emergency casualty register entry for the specified date and time.",
        ],
        "rti_life_liberty": True,
        "escalation_portal_name": "Emergency 112 / NHRC / National Medical Commission (NMC)",
        "escalation_portal_url": "https://hrcnet.nic.in/",
        "bribe_relevant": False,
    },
    {
        "id": "inst_06",
        "dept": "institutions",
        "verdict": "illegal",
        "claim": "Landlord unlawfully withholds your security deposit or threatens forceful eviction / cutting water-electricity without due process",
        "keywords": ["landlord", "security deposit", "rent", "eviction", "tenant", "lease", "notice", "transfer of property", "106", "rent control"],
        "primary_ref": C(TPA_1882, "106"),
        "secondary_refs": [C(TPA_1882, "108", "c"), K("21")],
        "rti_ref": RTI_S6,
        "law_citation": "Transfer of Property Act, 1882 s. 106 & s. 108 + State Rent Control / Tenancy Acts + BNS, 2023 s. 126/s. 329",
        "statutory_rule": "Under s. 106 and s. 108 of the Transfer of Property Act, 1882 read with State Rent Control / Model Tenancy Acts, a landlord CANNOT forcefully evict a tenant, change locks, throw out belongings, or disconnect essential utilities (water/electricity) without due process of law and valid written statutory notice (minimum 15 days for monthly residential leases under s. 106, or as stipulated in the registered rent agreement / State Rent Act). Unlawfully withholding a refundable security deposit without itemized lawful deductions (beyond normal wear and tear) is actionable before the Rent Authority / Civil Court / Consumer Commission.",
        "sc_or_regulator_mandate": "The Supreme Court (S.R. Ejaz v. T.N. Handloom Weavers' Co-op Society; Rame Gowda v. M. Varadappa Naidu) holds that even a landlord cannot take the law into their own hands to dispossess a tenant forcibly—eviction requires a court/Rent Controller decree, and essential services cannot be cut off to coerce vacating.",
        "what_to_say": "Under s. 106 & s. 108 of the Transfer of Property Act, 1882 and State Rent Control law, forceful eviction or cutting water/electricity is illegal, and my security deposit must be refunded with itemized lawful deductions only. Please provide any claim in writing or I will approach the Rent Authority / Police (112) / Civil Court.",
        "do_not": "Do not pay rent or security deposit in undocumented cash—always pay via UPI/bank transfer, keep a signed rent agreement, and take dated move-in and move-out photos/videos of the flat.",
        "officer_penalty": "Rent Authority / Civil Court decree ordering full security deposit refund with interest + damages; forceful dispossession or utility cut attracts criminal FIR (wrongful restraint BNS s. 126 / criminal trespass BNS s. 329) and Rent Controller restoration order.",
        "rti_authority": "Public Information Officer, Office of the Rent Controller / Rent Authority / Concerned Police Station (if forcible eviction complaint filed)",
        "rti_questions": [
            "Please provide the current status and action taken report on my police complaint / Rent Authority application regarding unlawful forceful eviction / utility disconnection.",
            "Please provide a certified copy of the State Rent Control / Tenancy Rules governing security deposit caps and refund timelines in this jurisdiction.",
            "Please provide the name, office address, and jurisdiction of the designated Rent Authority / Rent Controller for this area.",
            "Please provide a copy of the General Diary entry recorded on my emergency 112 / police station complaint on the specified date.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "State Rent Authority / Emergency Police 112 / NALSA Legal Aid (15100)",
        "escalation_portal_url": "https://nalsa.gov.in/",
        "bribe_relevant": False,
    },
    {
        "id": "inst_07",
        "dept": "institutions",
        "verdict": "illegal",
        "claim": "Employer withholds earned salary/wages, delays full-and-final settlement, or makes unauthorized salary deductions",
        "keywords": ["salary", "wages", "employer", "unpaid salary", "full and final", "fnf", "deduction", "labour commissioner", "code on wages", "samadhan"],
        "primary_ref": C(WAGES_2019, "17", "1"),
        "secondary_refs": [C(WAGES_2019, "18", "1"), K("21")],
        "rti_ref": RTI_S6,
        "law_citation": "Code on Wages, 2019 s. 17 & s. 18 (subject to Labour Code commencement; Payment of Wages Act, 1936 & State Shops & Establishments Acts)",
        "statutory_rule": "Under s. 17 of the Code on Wages, 2019 (and corresponding Payment of Wages Act, 1936 / State Shops & Establishments Acts until full Labour Code notification), monthly wages MUST be paid before the expiry of the 7th day of the succeeding month, and on termination/resignation/dismissal, earned wages MUST be paid within 2 working days (under s. 17(2) Code on Wages) or the applicable statutory F&F timeline. Under s. 18, NO deductions from wages are permissible except explicitly authorized statutory deductions (PF, ESI, TDS, authorized absence).",
        "sc_or_regulator_mandate": "Supreme Court and High Courts repeatedly hold that earned salary/wages are property under Art. 300A and livelihood under Art. 21—employers cannot arbitrarily withhold earned salary or force employees to sign away dues.",
        "what_to_say": "Withholding my earned salary or making unauthorized deductions violates statutory wage-payment laws (Code on Wages s. 17–18 / State Shops & Establishments Act). Please clear my earned dues and issue a full payslip/F&F statement in writing within 7 days, failing which I will file a formal claim on the Ministry of Labour SAMADHAN portal and before the Labour Commissioner.",
        "do_not": "Do not resign verbally without an email trail—preserve your offer letter, payslips, attendance/work emails, bank statements, and send a formal written demand email to HR/Management.",
        "officer_penalty": "Labour Authority / Commissioner awards full unpaid wages + statutory compensation up to 10x the deducted/delayed amount + fine up to ₹50,000–₹1,00,000 and imprisonment for repeat offences.",
        "rti_authority": "Central / State Public Information Officer, Office of the Chief Labour Commissioner (Central) / State Labour Commissioner",
        "rti_questions": [
            "Please provide the current status, diary number, and inspection/action taken report on my SAMADHAN / Labour Commissioner wage-recovery complaint against the specified employer.",
            "Please provide the name and designation of the Labour Enforcement Officer / Inspector assigned to my complaint.",
            "Please provide a certified copy of the applicable State Shops & Establishments / Payment of Wages statutory timeline for full-and-final wage settlement.",
            "Please provide the date-wise hearing/conciliation record maintained by the Assistant Labour Commissioner on my claim.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "Ministry of Labour SAMADHAN Portal / State Labour Commissioner",
        "escalation_portal_url": "https://samadhan.labour.gov.in/",
        "bribe_relevant": False,
    },
    {
        "id": "inst_08",
        "dept": "institutions",
        "verdict": "illegal",
        "claim": "Employer deducts PF (EPF) from your salary but fails to deposit it into your EPFO UAN account",
        "keywords": ["pf", "epf", "epfo", "provident fund", "uan", "not deposited", "employer", "criminal breach of trust", "bns 316", "epfiGms"],
        "primary_ref": C(EPF_1952, "14", "1"),
        "secondary_refs": [C(EPF_1952, "14B"), C(BNS_2023, "316", "2")],
        "rti_ref": RTI_S6,
        "law_citation": "Employees' Provident Funds and Miscellaneous Provisions Act, 1952 s. 14 & s. 14B + Bharatiya Nyaya Sanhita (BNS), 2023 s. 316 (Criminal Breach of Trust)",
        "statutory_rule": "Under s. 14 of the EPF & MP Act, 1952, an employer who deducts the employee's Provident Fund share from salary and FAILS to deposit it with EPFO (by the 15th of the next month) commits a serious criminal offence punishable with mandatory imprisonment (1 to 3 years) + fine, AND attracts penal damages up to 100% of arrears under s. 14B plus 12% p.a. statutory interest under s. 7Q! Further, under BNS s. 316 (formerly IPC s. 405/406 Explanation 1), deducting an employee's PF contribution and not depositing it is statutory CRIMINAL BREACH OF TRUST!",
        "sc_or_regulator_mandate": "The Supreme Court (ESI Corp. v. S.K. Aggarwal / Organo Chemical Industries) and EPFO circulars confirm that non-deposit of deducted employee PF is both a statutory prosecution offence under EPF Act s. 14 and cognizable Criminal Breach of Trust, recoverable by EPFO via bank-account attachment (s. 8F).",
        "what_to_say": "My payslips show PF was deducted from my salary but not credited to my EPFO UAN passbook. Non-deposit of deducted PF is a criminal offence under s. 14 of the EPF & MP Act, 1952 and Criminal Breach of Trust under BNS s. 316. Deposit all arrears with interest immediately, or I am filing on EPFiGMS and lodging a police FIR.",
        "do_not": "Do not wait until you leave the job to check your EPFO passbook—check passbook.epfindia.gov.in monthly and download payslips showing PF deductions as documentary proof.",
        "officer_penalty": "1 to 3 years imprisonment + fine under EPF Act s. 14 + up to 3–5 years jail for Criminal Breach of Trust under BNS s. 316 + 12% p.a. interest (s. 7Q) + penal damages (s. 14B) + EPFO attachment of employer's bank accounts.",
        "rti_authority": "Central Public Information Officer (CPIO), Regional Provident Fund Commissioner (RPFC), EPFO",
        "rti_questions": [
            "Please provide the month-wise ECR deposit history recorded by EPFO for my UAN / Establishment ID for the specified period.",
            "Please provide the current status and Enforcement Officer inspection report on my EPFiGMS grievance regarding non-deposit of deducted PF contributions.",
            "Please provide a certified copy of any s. 7A assessment order, s. 14B damages notice, or s. 8F recovery notice issued to the defaulting establishment.",
            "Please provide the name and designation of the Regional Provident Fund Commissioner / Enforcement Officer handling recovery against this establishment.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "EPFiGMS (EPFO Official Grievance Portal) / CPGRAMS",
        "escalation_portal_url": "https://epfigms.gov.in/",
        "bribe_relevant": False,
    },

    # =========================================================================
    # 9. BRIBERY, PUBLIC SERVANTS & RTI REFUSALS (6 checks)
    # =========================================================================
    {
        "id": "corr_01",
        "dept": "corruption",
        "verdict": "illegal",
        "claim": "Public servant demands a bribe, 'speed money', or undue favour for performing an official duty",
        "keywords": ["bribe", "corruption", "speed money", "public servant", "undue advantage", "pc act", "acb", "cbi", "trap"],
        "primary_ref": C(PC_1988, "7A"),
        "secondary_refs": [C(PC_1988, "13"), C(PC_1988, "8", "1")],
        "rti_ref": RTI_S6,
        "law_citation": "Prevention of Corruption Act, 1988 s. 7, s. 7A & s. 13 (as amended in 2018)",
        "statutory_rule": "Under s. 7 and s. 7A of the Prevention of Corruption Act, 1988, ANY public servant who obtains, accepts, OR EVEN ATTEMPTS TO OBTAIN any 'undue advantage' (money, gift, or favour) for performing or expediting an official duty—directly or through an agent/middleman—commits a cognizable, non-bailable felony punishable with 3 to 7 years imprisonment + fine!",
        "sc_or_regulator_mandate": "In Neeraj Dutta v. State (NCT of Delhi) (2022, 5-Judge Constitution Bench), the Supreme Court affirmed that bribery demand can be proved by direct or circumstantial evidence, and State ACBs / CBI Anti-Corruption Branch routinely lay traps on citizen complaints.",
        "what_to_say": "I will pay only the official government fee against a government receipt. Please record any legal objection on my file in writing—I do not pay bribes.",
        "do_not": "Do not hand over cash quietly—if a public servant persists in demanding a bribe, immediately contact your State Anti-Corruption Bureau (ACB) / CBI Anti-Corruption Branch (1064 / 1964) BEFORE paying so they can lay a legal trap.",
        "officer_penalty": "3 to 7 years rigorous imprisonment + fine under PC Act s. 7 / s. 7A; 4 to 10 years for criminal misconduct under s. 13; immediate suspension and forfeiture of pension.",
        "rti_authority": "Public Information Officer, State Anti-Corruption Bureau / Central Vigilance Commission (CVC) / Concerned Department",
        "rti_questions": [
            "Please provide the current status and officer-wise pendency log of my application/file in the concerned office.",
            "Please provide the name, designation, and contact details of the Chief Vigilance Officer (CVO) for this department.",
            "Please provide the action taken report on my vigilance/anti-corruption complaint number.",
            "Please provide the official schedule of prescribed government fees for the service I applied for.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "Central Vigilance Commission (CVC) / CBI / State ACB (Helpline 1064)",
        "escalation_portal_url": "https://portal.cvc.gov.in/",
        "bribe_relevant": True,
    },
    {
        "id": "corr_02",
        "dept": "corruption",
        "verdict": "citizen_right",
        "claim": "You were forced/coerced into paying a bribe — do you get punished if you report it? (7-Day Statutory Immunity!)",
        "keywords": ["forced bribe", "coerced", "immunity", "7 days", "report bribe", "pc act s.8", "proviso", "whistleblower"],
        "primary_ref": C(PC_1988, "8", "1"),
        "secondary_refs": [C(PC_1988, "7A")],
        "rti_ref": RTI_S6,
        "law_citation": "Prevention of Corruption Act, 1988 s. 8(1) First Proviso (inserted by 2018 Amendment)",
        "statutory_rule": "YES, YOU ARE PROTECTED! While s. 8(1) of the Prevention of Corruption Act makes voluntary bribe-giving an offence, the FIRST PROVISO to s. 8(1) grants statutory immunity from prosecution to any person who is COMPELLED/COERCED to give an undue advantage—PROVIDED you report the matter to a law enforcement authority (Police/ACB/CBI) or investigating agency WITHIN 7 DAYS from the date of giving the bribe (note: if contested, factual proof of compulsion—rather than voluntary payment for an illegal favour—is required).",
        "sc_or_regulator_mandate": "Parliament specifically enacted the 7-day immunity proviso in 2018 so harassed citizens forced to pay speed money for urgent services (hospital, passport, land, police) can expose corrupt officials without fear of being prosecuted themselves.",
        "what_to_say": "I am reporting a coerced bribe under the First Proviso to s. 8(1) of the Prevention of Corruption Act, 1988 within 7 days of the incident. I claim statutory immunity as a compelled victim and request registration of a case against the demanding official.",
        "do_not": "Do NOT miss the 7-day statutory window—file your written complaint with ACB/CBI/Police (or email/registered post with timestamp) within 7 calendar days of paying the coerced bribe, preserving any UPI/ATM/call/message evidence.",
        "officer_penalty": "The corrupt public servant faces 3 to 7 years jail under PC Act s. 7 / s. 7A, while YOU receive statutory immunity under s. 8(1) proviso!",
        "rti_authority": "Public Information Officer, State Anti-Corruption Bureau (ACB) / CBI / Office of SP",
        "rti_questions": [
            "Please provide the diary/FIR number and current investigation status of my coerced-bribe complaint filed within 7 days under the First Proviso to s. 8(1) of the Prevention of Corruption Act, 1988.",
            "Please confirm the date and time of receipt of my report for the purpose of the 7-day statutory immunity record.",
            "Please provide the name and designation of the Investigating Officer assigned to my complaint.",
            "Please provide the status of sanction/preliminary inquiry initiated against the named public servant.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "CVC Vigilance Portal / CBI / State ACB (Helpline 1064)",
        "escalation_portal_url": "https://portal.cvc.gov.in/",
        "bribe_relevant": True,
    },
    {
        "id": "corr_03",
        "dept": "corruption",
        "verdict": "illegal",
        "claim": "PIO refuses to accept your RTI application, asks 'why do you want this info?', or demands fees above ₹10",
        "keywords": ["rti", "pio", "refuse rti", "reason", "why", "fee", "10 rupees", "rti s.6", "bpl"],
        "primary_ref": C(RTI_2005, "6", "2"),
        "secondary_refs": [C(RTI_2005, "20")],
        "rti_ref": RTI_S6,
        "law_citation": "Right to Information Act, 2005 s. 6(1), s. 6(2) & s. 20(1)",
        "statutory_rule": "Under s. 6(2) of the RTI Act, 2005, an applicant making a request for information SHALL NOT BE REQUIRED TO GIVE ANY REASON for requesting the information or any personal details except contact information! Application fee is only ₹10 (₹0 for BPL cardholders). Refusing to receive an RTI application is a directly penalizable offence under s. 20(1)!",
        "sc_or_regulator_mandate": "Central & State Information Commissions impose maximum penalties (₹25,000) and disciplinary recommendations on PIOs who refuse to accept RTI applications or interrogate applicants about their motive.",
        "what_to_say": "Under s. 6(2) of the RTI Act, 2005, I am legally NOT required to state any reason for seeking information. Refusing to accept my RTI application attracts a personal penalty of ₹250/day up to ₹25,000 under s. 20(1). Please stamp my receipt, or I will file online on rtionline.gov.in and complain directly to the Information Commission under s. 18.",
        "do_not": "Do not argue in person if a clerk refuses to stamp your paper RTI—file online at rtionline.gov.in (for Central depts) or send via Speed Post + IPO/Court Fee stamp so you have irrefutable postal proof of delivery.",
        "officer_penalty": "Personal penalty of ₹250 per day (up to ₹25,000) deducted from the PIO's OWN SALARY + recommendation for disciplinary action under RTI Act s. 20(1) & (2)!",
        "rti_authority": "Central/State Information Commission (Direct Complaint under s. 18(1)(a)/(b) RTI Act, 2005)",
        "rti_questions": [
            "Please provide the name, designation, and official address of the designated Public Information Officer (PIO) and First Appellate Authority (FAA) of this office.",
            "Please provide the total number of RTI applications received and rejected by this office in the last 12 months.",
            "Please state the statutory rule under which any clerk/PIO demanded a reason or fee above ₹10 for accepting an RTI application.",
            "Please provide the inward diary entry of my RTI application submitted on the specified date.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "RTI Online (Central Govt) / Central Information Commission (CIC)",
        "escalation_portal_url": "https://rtionline.gov.in/",
        "bribe_relevant": False,
    },
    {
        "id": "corr_04",
        "dept": "corruption",
        "verdict": "illegal",
        "claim": "PIO fails to reply to your RTI within 30 days (or 48 hours for life & liberty) or demands copying fee after 30 days",
        "keywords": ["rti delay", "30 days", "48 hours", "life and liberty", "free info", "250 per day", "rti s.7", "rti s.20"],
        "primary_ref": C(RTI_2005, "7", "1"),
        "secondary_refs": [C(RTI_2005, "20"), C(RTI_2005, "19", "1")],
        "rti_ref": RTI_S7,
        "law_citation": "Right to Information Act, 2005 s. 7(1), s. 7(6), s. 19 & s. 20",
        "statutory_rule": "Under s. 7(1) of the RTI Act, 2005, a PIO MUST furnish information within 30 DAYS of receipt—and within 48 HOURS where the information concerns the life or liberty of a person! Under s. 7(6), if the PIO fails to comply within the time limit, the information MUST BE PROVIDED FREE OF CHARGE (zero photocopying fee)! Under s. 20(1), the PIO faces a personal penalty of ₹250/day up to ₹25,000.",
        "sc_or_regulator_mandate": "Under s. 7(2) RTI Act, failure to decide within 30 days is a 'deemed refusal', immediately unlocking your right to file a free First Appeal under s. 19(1) (within 30 days) and a Second Appeal / Penalty Petition before CIC/SIC under s. 19(3) & s. 20.",
        "what_to_say": "30 days have elapsed since my RTI was received. Under s. 7(6) of the RTI Act, you must now provide all pages FREE OF COST, and I am filing a First Appeal under s. 19(1) seeking a s. 20 penalty of ₹250/day against the PIO.",
        "do_not": "Do not pay photocopying charges demanded AFTER the 30-day window has expired—cite s. 7(6) RTI Act in your First Appeal to get every page free.",
        "officer_penalty": "Personal salary deduction of ₹250/day up to ₹25,000 under s. 20(1) + departmental disciplinary action under s. 20(2) + compensation to applicant under s. 19(8)(b).",
        "rti_authority": "First Appellate Authority (FAA) under s. 19(1) / Central or State Information Commission under s. 19(3) & s. 20",
        "rti_questions": [
            "Please provide the exact date of receipt of my original RTI application number and a certified copy of any recorded reasons on file for non-furnishing of reply within 30 days under s. 7(1).",
            "Please supply the complete requested information FREE OF CHARGE as mandated by s. 7(6) of the RTI Act, 2005.",
            "Please provide the name and designation of the PIO responsible for the delay so that penalty proceedings under s. 20(1) may be initiated.",
            "Please provide the First Appellate Authority's speaking order within 30 days as mandated by s. 19(6) RTI Act.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "RTI Online First Appeal / CIC Second Appeal Portal",
        "escalation_portal_url": "https://dsscic.nic.in/online-appeal-application",
        "bribe_relevant": False,
    },
    {
        "id": "corr_05",
        "dept": "corruption",
        "verdict": "illegal",
        "claim": "Public servant knowingly disobeys the law or statutory direction to cause injury or harassment to a citizen",
        "keywords": ["public servant", "disobey law", "harassment", "abuse of power", "bns 198", "ipc 166", "injury"],
        "primary_ref": C(BNS_2023, "198"),
        "secondary_refs": [K("14"), K("21")],
        "rti_ref": RTI_S6,
        "law_citation": "Bharatiya Nyaya Sanhita (BNS), 2023 s. 198 (formerly IPC s. 166) + Constitution Art. 14 & Art. 21",
        "statutory_rule": "Under s. 198 of the Bharatiya Nyaya Sanhita (BNS), 2023, whoever, being a public servant, knowingly disobeys any direction of the law as to the way in which they are to conduct themselves as such public servant, intending to cause (or knowing it to be likely to cause) injury to any person, shall be punished with simple imprisonment up to 1 YEAR, or fine, or BOTH!",
        "sc_or_regulator_mandate": "Public servants do NOT enjoy blanket immunity for mala fide, illegal, or vindictive acts outside official duty—courts routinely permit prosecution and award public-law compensation against erring officers.",
        "what_to_say": "Sir, knowingly disobeying a statutory direction to cause me injury is a criminal offence under s. 198 of the Bharatiya Nyaya Sanhita, 2023 punishable with up to 1 year imprisonment. Please follow the written law and record your order in writing.",
        "do_not": "Do not make unverified allegations—build a clean paper trail (written applications, RTI replies, dated acknowledgements) showing the exact statutory rule the officer knowingly violated.",
        "officer_penalty": "Up to 1 year imprisonment + fine under BNS s. 198 + departmental disciplinary proceedings + adverse entry in Annual Confidential Report (ACR).",
        "rti_authority": "Public Information Officer, Head of Department / Vigilance Wing",
        "rti_questions": [
            "Please provide a certified copy of the written order and file notings recorded on file regarding the non-application of the cited statutory rule/circular in my case.",
            "Please provide the name, designation, and appointing authority of the public servant who passed the impugned order/action.",
            "Please provide the status of my formal complaint against the officer submitted to the Head of Department / Vigilance Wing.",
            "Please provide a copy of the relevant Conduct Rules governing accountability for dereliction of statutory duty.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "CPGRAMS / CVC / Lokpal / State Lokayukta",
        "escalation_portal_url": "https://pgportal.gov.in/",
        "bribe_relevant": True,
    },
    {
        "id": "corr_06",
        "dept": "corruption",
        "verdict": "citizen_right",
        "claim": "Senior official, PSU, or Ministry ignores your corruption complaint — how to escalate directly to Lokpal, Lokayukta, or CVC",
        "keywords": ["lokpal", "lokayukta", "cvc", "cpgrams", "escalate", "senior officer", "ministry", "corruption complaint"],
        "primary_ref": C(LOKPAL_2013, "14"),
        "secondary_refs": [C(PC_1988, "7A"), C(RTI_2005, "6", "1")],
        "rti_ref": RTI_S6,
        "law_citation": "Lokpal and Lokayuktas Act, 2013 s. 14 + Prevention of Corruption Act, 1988 + CVC Act, 2003",
        "statutory_rule": "Under s. 14 of the Lokpal and Lokayuktas Act, 2013, ANY citizen can file a formal corruption complaint directly before the Lokpal of India (online via Lokpal Online!) against Group A, B, C, or D Central Government public servants, PSU officials, Ministers, or MPs—and before the State Lokayukta for State Government officials—independently of the department that ignored you!",
        "sc_or_regulator_mandate": "Lokpal Online (lokpalonline.gov.in) accepts digital complaints with identity protection; CVC's PIDPI (Public Interest Disclosure and Protection of Informers) mechanism keeps whistleblower identity strictly confidential.",
        "what_to_say": "Since my departmental grievance has been ignored, I am escalating this matter directly to the Lokpal of India under s. 14 of the Lokpal and Lokayuktas Act, 2013 and to the Central Vigilance Commission (CVC) with my RTI file-movement evidence attached.",
        "do_not": "Do not file anonymous complaints if you want tracked action—use CVC's PIDPI confidential envelope procedure or Lokpal Online with documentary evidence (RTI replies, receipts, dates).",
        "officer_penalty": "Lokpal can order preliminary inquiry by CBI/Inquiry Wing, attach corruptly acquired assets, recommend suspension/transfer, and sanction criminal prosecution directly.",
        "rti_authority": "Central Public Information Officer (CPIO), Office of the Lokpal of India / Central Vigilance Commission / Department of Administrative Reforms (DARPG)",
        "rti_questions": [
            "Please provide the action taken report and current stage of my CPGRAMS / CVC / Lokpal grievance registration number.",
            "Please provide copies of all remarks/closure reports uploaded by the concerned Ministry/Department on my grievance.",
            "Please state the name and designation of the Chief Vigilance Officer (CVO) to whom my complaint was forwarded.",
            "Please confirm the prescribed timeline for completion of preliminary inquiry on vigilance complaints.",
        ],
        "rti_life_liberty": False,
        "escalation_portal_name": "Lokpal Online / CVC Portal / CPGRAMS",
        "escalation_portal_url": "https://lokpalonline.gov.in/",
        "bribe_relevant": True,
    },
]


# =============================================================================
# ~45 FREQUENTLY MISUSED REPEALED / STRUCK-DOWN LAWS & SECTIONS
# =============================================================================
REPEALED_ENTRIES: list[dict[str, Any]] = [
    # IPC 1860 -> BNS 2023 (16 key sections)
    {"old_law": "IPC 1860 s. 302", "topic": "Punishment for murder", "status": "repealed", "effective_date": "2024-07-01", "successor": "BNS 2023 s. 103", "old_sid": "/in/central/IND_REP_659_1860/s302", "new_sid": f"{BNS_2023}/s103", "note": "IPC repealed by BNS s. 358 on 1 July 2024. Post-July 2024 murder cases must cite BNS s. 103."},
    {"old_law": "IPC 1860 s. 420", "topic": "Cheating and dishonestly inducing delivery of property", "status": "repealed", "effective_date": "2024-07-01", "successor": "BNS 2023 s. 318(4)", "old_sid": "/in/central/IND_REP_659_1860/s420", "new_sid": f"{BNS_2023}/s318", "note": "Classic '420' cheating is now BNS 2023 s. 318(4)."},
    {"old_law": "IPC 1860 s. 376", "topic": "Punishment for rape", "status": "repealed", "effective_date": "2024-07-01", "successor": "BNS 2023 s. 64", "old_sid": "/in/central/IND_REP_659_1860/s376", "new_sid": f"{BNS_2023}/s64", "note": "Replaced by BNS 2023 s. 64 (and s. 65–70 for aggravated forms)."},
    {"old_law": "IPC 1860 s. 498A", "topic": "Cruelty by husband or relatives of husband", "status": "repealed", "effective_date": "2024-07-01", "successor": "BNS 2023 s. 85 & s. 86", "old_sid": "/in/central/IND_REP_659_1860/s498A", "new_sid": f"{BNS_2023}/s85", "note": "Replaced by BNS 2023 s. 85 (offence) and s. 86 (definition of cruelty). Arnesh Kumar / BNSS s. 35(3) notice rule still applies."},
    {"old_law": "IPC 1860 s. 506", "topic": "Criminal intimidation", "status": "repealed", "effective_date": "2024-07-01", "successor": "BNS 2023 s. 351", "old_sid": "/in/central/IND_REP_659_1860/s506", "new_sid": f"{BNS_2023}/s351", "note": "Replaced by BNS 2023 s. 351."},
    {"old_law": "IPC 1860 s. 124A", "topic": "Sedition", "status": "repealed", "effective_date": "2024-07-01", "successor": "Omitted (BNS s. 152 covers acts endangering sovereignty/unity)", "old_sid": "/in/central/IND_REP_659_1860/s124A", "new_sid": f"{BNS_2023}/s152", "note": "Put in abeyance by SC in S.G. Vombatkere (2022) and repealed with IPC on 1 July 2024. 'Sedition' as an offence no longer exists under that name."},
    {"old_law": "IPC 1860 s. 377", "topic": "Consensual same-sex adult relations", "status": "struck_down_and_repealed", "effective_date": "2018-09-06", "successor": "Decriminalized (Navtej Singh Johar v. UOI 2018) & IPC repealed 2024", "old_sid": "/in/central/IND_REP_659_1860/s377", "new_sid": None, "note": "Read down by 5-Judge SC Bench in Navtej Singh Johar (2018) and omitted completely from BNS 2023."},
    {"old_law": "IPC 1860 s. 497", "topic": "Adultery (criminal offence)", "status": "struck_down_and_repealed", "effective_date": "2018-09-27", "successor": "Struck down (Joseph Shine v. UOI 2018) & omitted from BNS 2023", "old_sid": "/in/central/IND_REP_659_1860/s497", "new_sid": None, "note": "Adultery is NOT a crime in India (only a civil ground for divorce). Police cannot register an FIR for adultery."},
    {"old_law": "IPC 1860 s. 307", "topic": "Attempt to murder", "status": "repealed", "effective_date": "2024-07-01", "successor": "BNS 2023 s. 109", "old_sid": "/in/central/IND_REP_659_1860/s307", "new_sid": f"{BNS_2023}/s109", "note": "Replaced by BNS 2023 s. 109."},
    {"old_law": "IPC 1860 s. 304B", "topic": "Dowry death", "status": "repealed", "effective_date": "2024-07-01", "successor": "BNS 2023 s. 80", "old_sid": "/in/central/IND_REP_659_1860/s304B", "new_sid": f"{BNS_2023}/s80", "note": "Replaced by BNS 2023 s. 80."},
    {"old_law": "IPC 1860 s. 323", "topic": "Voluntarily causing hurt", "status": "repealed", "effective_date": "2024-07-01", "successor": "BNS 2023 s. 115(2)", "old_sid": "/in/central/IND_REP_659_1860/s323", "new_sid": f"{BNS_2023}/s115", "note": "Replaced by BNS 2023 s. 115(2)."},
    {"old_law": "IPC 1860 s. 354", "topic": "Assault or criminal force to woman with intent to outrage modesty", "status": "repealed", "effective_date": "2024-07-01", "successor": "BNS 2023 s. 74", "old_sid": "/in/central/IND_REP_659_1860/s354", "new_sid": f"{BNS_2023}/s74", "note": "Replaced by BNS 2023 s. 74."},
    {"old_law": "IPC 1860 s. 406", "topic": "Criminal breach of trust", "status": "repealed", "effective_date": "2024-07-01", "successor": "BNS 2023 s. 316(2)", "old_sid": "/in/central/IND_REP_659_1860/s406", "new_sid": f"{BNS_2023}/s316", "note": "Replaced by BNS 2023 s. 316(2)."},
    {"old_law": "IPC 1860 s. 499 / s. 500", "topic": "Criminal defamation", "status": "repealed", "effective_date": "2024-07-01", "successor": "BNS 2023 s. 356", "old_sid": "/in/central/IND_REP_659_1860/s499", "new_sid": f"{BNS_2023}/s356", "note": "Replaced by BNS 2023 s. 356 (now also allows community service as punishment)."},
    {"old_law": "IPC 1860 s. 509", "topic": "Word, gesture or act intended to insult modesty of a woman", "status": "repealed", "effective_date": "2024-07-01", "successor": "BNS 2023 s. 79", "old_sid": "/in/central/IND_REP_659_1860/s509", "new_sid": f"{BNS_2023}/s79", "note": "Replaced by BNS 2023 s. 79."},
    {"old_law": "IPC 1860 s. 166", "topic": "Public servant disobeying law with intent to cause injury", "status": "repealed", "effective_date": "2024-07-01", "successor": "BNS 2023 s. 198", "old_sid": "/in/central/IND_REP_659_1860/s166", "new_sid": f"{BNS_2023}/s198", "note": "Replaced by BNS 2023 s. 198."},

    # CrPC 1973 -> BNSS 2023 (10 key sections)
    {"old_law": "CrPC 1973 s. 154", "topic": "First Information Report (FIR)", "status": "repealed", "effective_date": "2024-07-01", "successor": "BNSS 2023 s. 173", "old_sid": "/in/central/EXT_REP_CRPC_1973/act", "new_sid": f"{BNSS_2023}/s173", "note": "Replaced by BNSS s. 173, which now explicitly codifies Zero FIR and e-FIR."},
    {"old_law": "CrPC 1973 s. 41 / s. 41A", "topic": "Arrest without warrant & Notice of appearance (Arnesh Kumar)", "status": "repealed", "effective_date": "2024-07-01", "successor": "BNSS 2023 s. 35(1) & s. 35(3)", "old_sid": "/in/central/EXT_REP_CRPC_1973/act", "new_sid": f"{BNSS_2023}/s35", "note": "Merged into BNSS s. 35; mandatory notice for offences <= 7 years continues in full force."},
    {"old_law": "CrPC 1973 s. 144", "topic": "Prohibitory orders in urgent cases of nuisance/apprehended danger", "status": "repealed", "effective_date": "2024-07-01", "successor": "BNSS 2023 s. 163", "old_sid": "/in/central/EXT_REP_CRPC_1973/act", "new_sid": f"{BNSS_2023}/s163", "note": "Replaced by BNSS 2023 s. 163."},
    {"old_law": "CrPC 1973 s. 438", "topic": "Anticipatory bail", "status": "repealed", "effective_date": "2024-07-01", "successor": "BNSS 2023 s. 482", "old_sid": "/in/central/EXT_REP_CRPC_1973/act", "new_sid": f"{BNSS_2023}/s482", "note": "Replaced by BNSS 2023 s. 482."},
    {"old_law": "CrPC 1973 s. 482", "topic": "Inherent powers of High Court to quash FIR/proceedings", "status": "repealed", "effective_date": "2024-07-01", "successor": "BNSS 2023 s. 528", "old_sid": "/in/central/EXT_REP_CRPC_1973/act", "new_sid": f"{BNSS_2023}/s528", "note": "Replaced by BNSS 2023 s. 528."},
    {"old_law": "CrPC 1973 s. 156(3)", "topic": "Magistrate's power to order police investigation / FIR", "status": "repealed", "effective_date": "2024-07-01", "successor": "BNSS 2023 s. 175(3)", "old_sid": "/in/central/EXT_REP_CRPC_1973/act", "new_sid": f"{BNSS_2023}/s175", "note": "Replaced by BNSS 2023 s. 175(3)."},
    {"old_law": "CrPC 1973 s. 164", "topic": "Recording of confessions and statements before Magistrate", "status": "repealed", "effective_date": "2024-07-01", "successor": "BNSS 2023 s. 183", "old_sid": "/in/central/EXT_REP_CRPC_1973/act", "new_sid": f"{BNSS_2023}/s183", "note": "Replaced by BNSS 2023 s. 183."},
    {"old_law": "CrPC 1973 s. 46(4)", "topic": "Prohibition on arresting women after sunset & before sunrise", "status": "repealed", "effective_date": "2024-07-01", "successor": "BNSS 2023 s. 43(5)", "old_sid": "/in/central/EXT_REP_CRPC_1973/act", "new_sid": f"{BNSS_2023}/s43", "note": "Replaced by BNSS 2023 s. 43(5)."},
    {"old_law": "CrPC 1973 s. 57", "topic": "Person arrested not to be detained more than 24 hours", "status": "repealed", "effective_date": "2024-07-01", "successor": "BNSS 2023 s. 58", "old_sid": "/in/central/EXT_REP_CRPC_1973/act", "new_sid": f"{BNSS_2023}/s58", "note": "Replaced by BNSS 2023 s. 58 (enforcing Constitution Art. 22(2))."},
    {"old_law": "CrPC 1973 s. 41B / s. 41D", "topic": "Arrest Memo & right to meet advocate during interrogation", "status": "repealed", "effective_date": "2024-07-01", "successor": "BNSS 2023 s. 36 & s. 38", "old_sid": "/in/central/EXT_REP_CRPC_1973/act", "new_sid": f"{BNSS_2023}/s36", "note": "Replaced by BNSS 2023 s. 36 & s. 38."},

    # IEA 1872 -> BSA 2023 (4 key sections)
    {"old_law": "Indian Evidence Act, 1872 s. 65B", "topic": "Admissibility of electronic records / certificate", "status": "repealed", "effective_date": "2024-07-01", "successor": "BSA 2023 s. 63", "old_sid": "/in/central/IND_REP_971_1872/s65B", "new_sid": f"{BSA_2023}/s63", "note": "Replaced by Bharatiya Sakshya Adhiniyam, 2023 s. 63 (now includes hash value certification)."},
    {"old_law": "Indian Evidence Act, 1872 s. 25", "topic": "Confession to police officer not to be proved", "status": "repealed", "effective_date": "2024-07-01", "successor": "BSA 2023 s. 23(1)", "old_sid": "/in/central/IND_REP_971_1872/s25", "new_sid": f"{BSA_2023}/s23", "note": "Replaced by BSA 2023 s. 23(1); police confessions remain inadmissible."},
    {"old_law": "Indian Evidence Act, 1872 s. 27", "topic": "How much of information received from accused may be proved", "status": "repealed", "effective_date": "2024-07-01", "successor": "BSA 2023 s. 23(2) proviso", "old_sid": "/in/central/IND_REP_971_1872/s27", "new_sid": f"{BSA_2023}/s23", "note": "Merged into the proviso to BSA 2023 s. 23(2)."},
    {"old_law": "Indian Evidence Act, 1872 s. 113B", "topic": "Presumption as to dowry death", "status": "repealed", "effective_date": "2024-07-01", "successor": "BSA 2023 s. 118", "old_sid": "/in/central/IND_REP_971_1872/s113B", "new_sid": f"{BSA_2023}/s118", "note": "Replaced by BSA 2023 s. 118."},

    # Supreme Court Struck-Down Provisions (6 landmarks)
    {"old_law": "IT Act, 2000 s. 66A", "topic": "Punishment for sending 'offensive' online messages", "status": "struck_down", "effective_date": "2015-03-24", "successor": "NONE — Struck down wholly unconstitutional (Shreya Singhal v. UOI 2015)", "old_sid": None, "new_sid": None, "note": "Wholly void under Art. 19(1)(a). Police invoking s. 66A commit Contempt of Supreme Court (PUCL v. UOI 2022)."},
    {"old_law": "Aadhaar Act, 2016 s. 57", "topic": "Private companies / body corporates demanding Aadhaar", "status": "struck_down", "effective_date": "2018-09-26", "successor": "NONE — Struck down (K.S. Puttaswamy v. UOI 2018) & omitted by 2019 Amendment", "old_sid": None, "new_sid": f"{AADHAAR_2016}/s7", "note": "Private hotels, schools, gyms, and employers CANNOT force Aadhaar. Note: Aadhaar Amendment Act, 2019 s. 4(3) allows voluntary Aadhaar authentication by banks (PMLA s. 11A), telecom licensees, and UIDAI-authorized entities only when voluntarily chosen by the citizen."},
    {"old_law": "Electoral Bonds Scheme (RPA s. 29C / Companies Act s. 182 amendments)", "topic": "Anonymous corporate political funding via Electoral Bonds", "status": "struck_down", "effective_date": "2024-02-15", "successor": "NONE — Struck down wholly unconstitutional (ADR v. UOI 2024 5-Judge Bench)", "old_sid": None, "new_sid": None, "note": "Unanimously struck down as violating citizens' Right to Information under Art. 19(1)(a)."},
    {"old_law": "Aadhaar Act, 2016 s. 33(2) (unamended)", "topic": "Disclosure of Aadhaar data by Joint Secretary on national security", "status": "struck_down", "effective_date": "2018-09-26", "successor": "Amended to require Secretary-rank approval + Oversight Committee (Puttaswamy 2018)", "old_sid": None, "new_sid": f"{AADHAAR_2016}/s33", "note": "Struck down in Puttaswamy (2018) and replaced with higher-level safeguard."},
    {"old_law": "Constitution Art. 31 & Art. 19(1)(f)", "topic": "Fundamental Right to Property", "status": "omitted", "effective_date": "1979-06-20", "successor": "Constitution Art. 300A (Constitutional & Human Right to Property)", "old_sid": None, "new_sid": None, "note": "Omitted by 44th Amendment; property protection now lives in Art. 300A (and Art. 21 shelter right)."},
    {"old_law": "IPC 1860 s. 303", "topic": "Mandatory death sentence for life-convict committing murder", "status": "struck_down_and_repealed", "effective_date": "1983-04-07", "successor": "Struck down in Mithu v. State of Punjab (1983) & omitted from BNS 2023", "old_sid": "/in/central/IND_REP_659_1860/s303", "new_sid": f"{BNS_2023}/s103", "note": "Mandatory death penalty held unconstitutional under Art. 14 & Art. 21."},

    # Major Repealed Central Statutes Still Cited By Officials (9 Acts)
    {"old_law": "Indian Telegraph Act, 1885", "topic": "Telecom licensing, interception & right of way", "status": "phased_repeal", "effective_date": "2024-06-26", "successor": "Telecommunications Act, 2023 (phased commencement)", "old_sid": "/in/central/EXT_REP_ITA_1885/act", "new_sid": f"{TELECOM_2023}/s1", "note": "Being replaced in phases by the Telecommunications Act, 2023 (partial commencement began 2024-06-26; s. 62 full repeal is notified in phases, and existing Telegraph Act rules/licences continue until superseded)."},
    {"old_law": "Companies Act, 1956", "topic": "Incorporation, governance & winding up of companies", "status": "repealed", "effective_date": "2013-08-30", "successor": "Companies Act, 2013", "old_sid": None, "new_sid": f"{COMP_2013}/s1", "note": "Replaced by the Companies Act, 2013 (s. 465 repeal)."},
    {"old_law": "FERA 1973 (Foreign Exchange Regulation Act)", "topic": "Foreign exchange offences (draconian criminalized regime)", "status": "repealed", "effective_date": "2000-06-01", "successor": "FEMA 1999 (Foreign Exchange Management Act — civil compoundable regime)", "old_sid": "/in/central/EXT_REP_FERA_1973/act", "new_sid": f"{FEMA_1999}/s1", "note": "Repealed in 2000; FEMA decriminalized most forex violations into civil penalties."},
    {"old_law": "MRTP Act, 1969", "topic": "Monopolies and Restrictive Trade Practices", "status": "repealed", "effective_date": "2009-09-01", "successor": "Competition Act, 2002 (CCI)", "old_sid": "/in/central/EXT_REP_MRTP_1969/act", "new_sid": f"{CCI_2002}/s1", "note": "Repealed and replaced by the Competition Act, 2002."},
    {"old_law": "Consumer Protection Act, 1986", "topic": "Consumer rights & District/State/National Consumer Forums", "status": "repealed", "effective_date": "2020-07-20", "successor": "Consumer Protection Act, 2019 (adds CCPA, e-commerce, product liability)", "old_sid": "/in/central/EXT_REP_CPA_1986/act", "new_sid": f"{CPA_2019}/s2", "note": "Replaced by Consumer Protection Act, 2019; District Commission jurisdiction raised to ₹50 lakh and e-filing enabled."},
    {"old_law": "Land Acquisition Act, 1894", "topic": "Colonial land acquisition without consent/rehabilitation", "status": "repealed", "effective_date": "2014-01-01", "successor": "RFCTLARR Act, 2013 (Fair Compensation & Transparency in Land Acquisition)", "old_sid": "/in/central/EXT_REP_LAA_1894/act", "new_sid": None, "note": "Repealed; 2013 Act mandates 2x–4x market value compensation, Social Impact Assessment, and consent."},
    {"old_law": "Prevention of Corruption Act, 1947", "topic": "Legacy anti-corruption statute", "status": "repealed", "effective_date": "1988-09-09", "successor": "Prevention of Corruption Act, 1988 (as amended in 2018)", "old_sid": "/in/central/EXT_REP_PCA_1947/act", "new_sid": f"{PC_1988}/s7A", "note": "Repealed by s. 30 of the Prevention of Corruption Act, 1988."},
    {"old_law": "Indian Electricity Act, 1910 & Electricity (Supply) Act, 1948", "topic": "Legacy electricity supply & disconnection rules", "status": "repealed", "effective_date": "2003-06-10", "successor": "Electricity Act, 2003 (s. 56 15-day notice rule)", "old_sid": "/in/central/EXT_REP_IEA_1910/act", "new_sid": f"{ELEC_2003}/s56", "note": "Repealed by s. 185 of the Electricity Act, 2003."},
    {"old_law": "POTA 2002 (Prevention of Terrorism Act)", "topic": "Anti-terrorism preventive detention statute", "status": "repealed", "effective_date": "2004-09-21", "successor": "Repealed by POTA (Repeal) Act, 2004", "old_sid": "/in/central/EXT_REP_POTA_2002/act", "new_sid": None, "note": "Repealed in 2004; no new case can be registered under POTA."},
]


def lean_str(s: str) -> str:
    return (
        s.replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\n", "\\n")
    )


def resolve_ref(
    ref: tuple[str, str, str],
    ci: dict[str, Any],
    coi: dict[str, Any],
) -> dict[str, Any]:
    kind, target, sub_path = ref
    if kind == "central":
        info = ci.get(target)
        if not info:
            raise ValueError(f"Missing central section in central_index.json: {target}")
        if info["status"] != "in-force":
            raise ValueError(f"Central section is NOT in-force ({info['status']}): {target}")
        lean_name = info["name"]
        mod = info["mod"]
        subs = info.get("subs", [])
    elif kind == "const":
        info = coi["articles"].get(target)
        if not info:
            raise ValueError(f"Missing Constitution article in const_index.json: {target}")
        if info["status"] != "in-force":
            raise ValueError(f"Constitution article is NOT in-force ({info['status']}): Art. {target}")
        lean_name = info["lean_name"]
        mod = info["module"]
        subs = info.get("subs", [])
    else:
        raise ValueError(f"Unknown ref kind: {kind}")

    idx: int | None = None
    if sub_path != "":
        found_idx = None
        for i, pair in enumerate(subs):
            if pair[0] == sub_path and pair[1] == "in-force":
                found_idx = i
                break
        if found_idx is None:
            raise ValueError(
                f"Subdivision '{sub_path}' (in-force) not found in {target}; available={subs[:15]}"
            )
        idx = found_idx

    return {
        "kind": kind,
        "target": target,
        "sub_path": sub_path,
        "idx": idx,
        "lean_name": lean_name,
        "mod": mod,
    }


def fmt_loc(r: dict[str, Any]) -> str:
    idx_s = "none" if r["idx"] is None else f"some {r['idx']}"
    return f'{{ sec := {r["lean_name"]}, path := "{lean_str(r["sub_path"])}", idx := {idx_s} }}'


def main() -> None:
    ci = json.loads(CENTRAL_INDEX_PATH.read_text(encoding="utf-8"))
    coi = json.loads(CONST_INDEX_PATH.read_text(encoding="utf-8"))

    assert len(CHECKS) == 58, f"Expected 58 checks, got {len(CHECKS)}"

    imports: set[str] = {"IndianLaw.Kernel.Basic"}
    resolved_checks: list[dict[str, Any]] = []

    for chk in CHECKS:
        prim = resolve_ref(chk["primary_ref"], ci, coi)
        secs = [resolve_ref(r, ci, coi) for r in chk["secondary_refs"]]
        rti = resolve_ref(chk["rti_ref"], ci, coi)

        imports.add(prim["mod"])
        for s in secs:
            imports.add(s["mod"])
        imports.add(rti["mod"])

        resolved_checks.append({
            "raw": chk,
            "primary": prim,
            "secondaries": secs,
            "rti": rti,
        })

    # 1. Emit IndianLaw/CitizenRights/Rules.lean
    RULES_LEAN_PATH.parent.mkdir(parents=True, exist_ok=True)
    lines: list[str] = []
    for imp in sorted(imports):
        lines.append(f"import {imp}")
    lines.append("")
    lines.append("/-!")
    lines.append("# Kernel-Verified Citizen Rights & Authority-Check Rules")
    lines.append("")
    lines.append("Auto-generated by `tools/gen_citizen_rights.py`. Every single one of the 58")
    lines.append("real-world Indian citizen authority checks across 9 government & private")
    lines.append("departments resolves to real compiled `Sec` declarations in `IndianLaw.Central.*`")
    lines.append("and `IndianLaw.Const.*`, and `all_checks_live` proves in Lean 4's kernel that")
    lines.append("every primary, secondary, and RTI statutory citation exists and is `.inForce`.")
    lines.append("-/")
    lines.append("")
    lines.append("namespace IndianLaw.CitizenRights")
    lines.append("")
    lines.append("/-- The 9 everyday departments covered by the Citizen Authority-Check engine. -/")
    lines.append("inductive Dept where")
    lines.append("  | rto | passport | police | land | tax | banking | consumer | institutions | corruption")
    lines.append("  deriving DecidableEq, Repr, Inhabited")
    lines.append("")
    lines.append("/-- Complete roster of all 9 departments. -/")
    lines.append("def Dept.all : List Dept :=")
    lines.append("  [.rto, .passport, .police, .land, .tax, .banking, .consumer, .institutions, .corruption]")
    lines.append("")
    lines.append("/-- Legal verdict for an official or institutional demand. -/")
    lines.append("inductive Verdict where")
    lines.append("  | illegal")
    lines.append("  | conditional")
    lines.append("  | citizenRight")
    lines.append("  deriving DecidableEq, Repr, Inhabited")
    lines.append("")
    lines.append("/-- A kernel-verified citizen authority check linking a real-world demand to live Indian law. -/")
    lines.append("structure AuthorityCheck where")
    lines.append("  id : String")
    lines.append("  dept : Dept")
    lines.append("  verdict : Verdict")
    lines.append("  claim : String")
    lines.append("  primaryLoc : Loc")
    lines.append("  secondaryLocs : List Loc")
    lines.append("  rtiLoc : Loc")
    lines.append("  summary : String")
    lines.append("  officerPenalty : String")
    lines.append("  deriving DecidableEq, Repr, Inhabited")
    lines.append("")
    lines.append("/-- True iff primary, every secondary, and RTI statutory citations all exist and are `.inForce`. -/")
    lines.append("def AuthorityCheck.ok (c : AuthorityCheck) : Bool :=")
    lines.append("  c.primaryLoc.inForce && c.secondaryLocs.all Loc.inForce && c.rtiLoc.inForce")
    lines.append("")
    lines.append("/-- Soundness bridge: `AuthorityCheck.ok` implies every cited section/subdivision is `.live`. -/")
    lines.append("theorem AuthorityCheck.ok_sound {c : AuthorityCheck} (h : c.ok = true) :")
    lines.append("    c.primaryLoc.sec.live c.primaryLoc.path = true ∧")
    lines.append("    (∀ l ∈ c.secondaryLocs, l.sec.live l.path = true) ∧")
    lines.append("    c.rtiLoc.sec.live c.rtiLoc.path = true := by")
    lines.append("  simp only [AuthorityCheck.ok, Bool.and_eq_true, List.all_eq_true] at h")
    lines.append("  exact ⟨Loc.inForce_live h.1.1, fun l hl => Loc.inForce_live (h.1.2 l hl), Loc.inForce_live h.2⟩")
    lines.append("")
    lines.append("/-- Pairwise-distinctness check on check IDs. -/")
    lines.append("def hasUniqueIds : List String → Bool")
    lines.append("  | [] => true")
    lines.append("  | x :: xs => !(xs.contains x) && hasUniqueIds xs")
    lines.append("")


    verdict_map = {
        "illegal": ".illegal",
        "conditional": ".conditional",
        "citizen_right": ".citizenRight",
    }

    lines.append("/-- All 58 kernel-verified Indian Citizen Rights & Authority Checks. -/")
    lines.append("noncomputable def allChecks : List AuthorityCheck := [")
    for idx_c, item in enumerate(resolved_checks):
        chk = item["raw"]
        prim_s = fmt_loc(item["primary"])
        secs_s = "[" + ", ".join(fmt_loc(s) for s in item["secondaries"]) + "]"
        rti_s = fmt_loc(item["rti"])
        comma = "," if idx_c + 1 < len(resolved_checks) else ""
        lines.append("  {")
        lines.append(f'    id := "{lean_str(chk["id"])}",')
        lines.append(f'    dept := .{chk["dept"]},')
        lines.append(f'    verdict := {verdict_map[chk["verdict"]]},')
        lines.append(f'    claim := "{lean_str(chk["claim"])}",')
        lines.append(f'    primaryLoc := {prim_s},')
        lines.append(f'    secondaryLocs := {secs_s},')
        lines.append(f'    rtiLoc := {rti_s},')
        lines.append(f'    summary := "{lean_str(chk["statutory_rule"])}",')
        lines.append(f'    officerPenalty := "{lean_str(chk["officer_penalty"])}"')
        lines.append(f"  }}{comma}")
    lines.append("]")
    lines.append("")
    lines.append("/-- Exact count of verified citizen authority checks: 58. -/")
    lines.append("theorem count_checks : allChecks.length = 58 := rfl")
    lines.append("")
    lines.append("/-- Kernel proof that every primary, secondary, and RTI citation in all 58 checks is `.inForce`. -/")
    lines.append("theorem all_checks_live : allChecks.all AuthorityCheck.ok = true := by decide +kernel")
    lines.append("")
    lines.append("/-- Soundness corollary: every check in `allChecks` points to live statutory/constitutional provisions. -/")
    lines.append("theorem all_checks_sound :")
    lines.append("    ∀ c ∈ allChecks,")
    lines.append("      c.primaryLoc.sec.live c.primaryLoc.path = true ∧")
    lines.append("      (∀ l ∈ c.secondaryLocs, l.sec.live l.path = true) ∧")
    lines.append("      c.rtiLoc.sec.live c.rtiLoc.path = true :=")
    lines.append("  fun c hc => AuthorityCheck.ok_sound (List.all_eq_true.1 all_checks_live c hc)")
    lines.append("")
    lines.append("/-- Kernel proof that all 9 departments have at least one verified check. -/")
    lines.append("theorem all_depts_covered :")
    lines.append("    Dept.all.all (fun d => allChecks.any (fun c => c.dept == d)) = true := by decide +kernel")
    lines.append("")
    lines.append("/-- Kernel proof that all 58 check IDs are unique. -/")
    lines.append("theorem all_ids_unique :")
    lines.append("    hasUniqueIds (allChecks.map AuthorityCheck.id) = true := by decide +kernel")
    lines.append("")
    lines.append("end IndianLaw.CitizenRights")
    lines.append("")

    RULES_LEAN_PATH.write_text("\n".join(lines), encoding="utf-8")

    # 2. Emit IndianLaw/CitizenRights.lean
    root_lines = [
        "import IndianLaw.CitizenRights.Rules",
        "",
        "/-!",
        "# Citizen Rights & Authority-Check Engine (`IndianLaw.CitizenRights`)",
        "",
        "Root module re-exporting the 58 kernel-verified Indian Citizen Authority Checks",
        "covering 9 departments (`rto`, `passport`, `police`, `land`, `tax`, `banking`,",
        "`consumer`, `institutions`, `corruption`) plus summary count theorems.",
        "-/",
        "",
        "namespace IndianLaw.CitizenRights",
        "",
        "/-- Number of verified checks for a given department. -/",
        "noncomputable def deptCount (d : Dept) : Nat :=",
        "  (allChecks.filter (fun c => c.dept == d)).length",
        "",
        "/-- Number of checks where the official/institutional demand is outright `.illegal`. -/",
        "noncomputable def illegalCount : Nat :=",
        "  (allChecks.filter (fun c => c.verdict == .illegal)).length",
        "",
        "/-- Number of checks where the verdict is `.conditional`. -/",
        "noncomputable def conditionalCount : Nat :=",
        "  (allChecks.filter (fun c => c.verdict == .conditional)).length",
        "",
        "/-- Number of checks highlighting an affirmative `.citizenRight`. -/",
        "noncomputable def citizenRightCount : Nat :=",
        "  (allChecks.filter (fun c => c.verdict == .citizenRight)).length",
        "",
        "theorem count_verdicts_partition :",
        "    illegalCount + conditionalCount + citizenRightCount = allChecks.length := by decide +kernel",
        "",
        "end IndianLaw.CitizenRights",
        "",
    ]
    CITIZEN_ROOT_LEAN_PATH.write_text("\n".join(root_lines), encoding="utf-8")

    # 3. Export build/citizen/rules_verified.json
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    dept_counts: dict[str, int] = {}
    verdict_counts: dict[str, int] = {}
    json_rules: list[dict[str, Any]] = []

    for item in resolved_checks:
        chk = item["raw"]
        prim = item["primary"]
        secs = item["secondaries"]
        rti = item["rti"]

        dept_counts[chk["dept"]] = dept_counts.get(chk["dept"], 0) + 1
        verdict_counts[chk["verdict"]] = verdict_counts.get(chk["verdict"], 0) + 1

        json_rules.append({
            "id": chk["id"],
            "dept": chk["dept"],
            "dept_label": DEPT_LABELS[chk["dept"]],
            "verdict": chk["verdict"],
            "claim": chk["claim"],
            "keywords": chk["keywords"],
            "law_citation": chk["law_citation"],
            "lean_decl": prim["lean_name"],
            "lean_secondary_decls": [s["lean_name"] for s in secs],
            "lean_rti_decl": rti["lean_name"],
            "lean_theorem": "IndianLaw.CitizenRights.all_checks_live",
            "statutory_rule": chk["statutory_rule"],
            "sc_or_regulator_mandate": chk["sc_or_regulator_mandate"],
            "what_to_say": chk["what_to_say"],
            "do_not": chk["do_not"],
            "officer_penalty": chk["officer_penalty"],
            "rti_authority": chk["rti_authority"],
            "rti_questions": chk["rti_questions"],
            "rti_life_liberty": chk["rti_life_liberty"],
            "escalation_portal_name": chk["escalation_portal_name"],
            "escalation_portal_url": chk["escalation_portal_url"],
            "bribe_relevant": chk["bribe_relevant"],
        })

    rules_payload = {
        "schema_version": "1.0",
        "lean_module": "IndianLaw.CitizenRights.Rules",
        "lean_theorems": [
            "IndianLaw.CitizenRights.count_checks",
            "IndianLaw.CitizenRights.all_checks_live",
            "IndianLaw.CitizenRights.all_checks_sound",
            "IndianLaw.CitizenRights.all_depts_covered",
            "IndianLaw.CitizenRights.all_ids_unique",
        ],
        "total_checks": len(json_rules),
        "departments": [
            {"id": k, "label": v, "count": dept_counts.get(k, 0)}
            for k, v in DEPT_LABELS.items()
        ],
        "verdict_counts": verdict_counts,
        "rules": json_rules,
    }
    RULES_JSON_PATH.write_text(json.dumps(rules_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # 4. Export build/citizen/repealed_lookup.json
    repealed_out: list[dict[str, Any]] = []
    for entry in REPEALED_ENTRIES:
        old_info = ci.get(entry["old_sid"]) if entry["old_sid"] else None
        new_info = ci.get(entry["new_sid"]) if entry["new_sid"] else None
        repealed_out.append({
            "old_law": entry["old_law"],
            "topic": entry["topic"],
            "status": entry["status"],
            "effective_date": entry["effective_date"],
            "successor": entry["successor"],
            "lean_old_decl": old_info["name"] if old_info else None,
            "lean_old_status": old_info["status"] if old_info else entry["status"],
            "lean_new_decl": new_info["name"] if new_info else None,
            "lean_new_status": new_info["status"] if new_info else None,
            "note": entry["note"],
        })

    repealed_payload = {
        "schema_version": "1.0",
        "total_entries": len(repealed_out),
        "entries": repealed_out,
    }
    REPEALED_JSON_PATH.write_text(json.dumps(repealed_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"Generated {RULES_LEAN_PATH} ({len(json_rules)} checks, {len(imports)} imports)")
    print(f"Generated {CITIZEN_ROOT_LEAN_PATH}")
    print(f"Generated {RULES_JSON_PATH} ({len(json_rules)} rules across {len(dept_counts)} departments: {dept_counts})")
    print(f"Generated {REPEALED_JSON_PATH} ({len(repealed_out)} repealed/struck-down lookup entries)")


if __name__ == "__main__":
    main()
