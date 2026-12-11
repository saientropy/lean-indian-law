/* ============================================================================
 * Is It Legal? India — Off-Main-Thread Search, Plain-English Translator &
 * Persistent IndexedDB Shard Engine (docs/assets/search-worker.js)
 *
 * Pure zero-dependency Web Worker (also Node.js-importable for unit testing).
 * Handles all 1,191,373+ Lean-verified Indian legal rules across 50 shards
 * without ever blocking the main UI thread.
 * ============================================================================ */

"use strict";

const DB_NAME = "lean-indian-law-v2";
const DB_VERSION = 1;
const DB_STORE = "shards";
const DB_META_STORE = "shard_meta";
const GLOBAL_INDEX_KEY = "__global_index__";
const REMOTE_BASE_URL = "https://saientropy.github.io/lean-indian-law/";
const MAX_MEMORY_SHARDS = 6;
const DEFAULT_PAGE_SIZE = 40;

const SHARD_TO_JURIS = {
  "constitution": "CENTRAL",
  "central": "CENTRAL",
  "state-andaman-nicobar": "AN",
  "state-andhra-pradesh": "AP",
  "state-arunachal-pradesh": "AR",
  "state-assam": "AS",
  "state-bihar": "BR",
  "state-chandigarh": "CH",
  "state-chhattisgarh": "CG",
  "state-dadra-nagar-haveli": "DN",
  "state-delhi": "DL",
  "state-goa": "GA",
  "state-gujarat": "GJ",
  "state-haryana": "HR",
  "state-himachal-pradesh": "HP",
  "state-jammu-kashmir": "JK",
  "state-jharkhand": "JH",
  "state-karnataka": "KA",
  "state-kerala": "KL",
  "state-ladakh": "LA",
  "state-lakshadweep": "LD",
  "state-madhya-pradesh": "MP",
  "state-maharashtra": "MH",
  "state-manipur": "MN",
  "state-meghalaya": "ML",
  "state-mizoram": "MZ",
  "state-nagaland": "NL",
  "state-odisha": "OR",
  "state-puducherry": "PY",
  "state-punjab": "PB",
  "state-rajasthan": "RJ",
  "state-sikkim": "SK",
  "state-tamil-nadu": "TN",
  "state-telangana": "TG",
  "state-tripura": "TR",
  "state-uttar-pradesh": "UP",
  "state-uttarakhand": "UK",
  "state-west-bengal": "WB"
};

const REGULATOR_PORTALS = {
  "reg-rbi": { name: "RBI Ombudsman (CMS)", url: "https://cms.rbi.org.in/", forum: "RBI" },
  "reg-sebi": { name: "SEBI SCORES Portal", url: "https://scores.sebi.gov.in/", forum: "CPGRAMS" },
  "reg-irdai": { name: "IRDAI Bima Bharosa", url: "https://bimabharosa.irdai.gov.in/", forum: "CPGRAMS" },
  "reg-trai": { name: "TRAI / Telecom Grievance", url: "https://pgportal.gov.in/", forum: "CPGRAMS" },
  "reg-cbic": { name: "CBIC GST / Customs Portal", url: "https://selfservice.gstsystem.in/", forum: "CVC" },
  "reg-state-gst": { name: "GST Grievance Portal", url: "https://selfservice.gstsystem.in/", forum: "ACB" },
  "reg-mca": { name: "MCA Corporate Portal", url: "https://www.mca.gov.in/", forum: "CPGRAMS" },
  "reg-dgft": { name: "DGFT Helpdesk", url: "https://www.dgft.gov.in/", forum: "CPGRAMS" },
  "reg-dfs": { name: "Dept. of Financial Services", url: "https://pgportal.gov.in/", forum: "RBI" },
  "reg-cpcb": { name: "CPCB Pollution Control", url: "https://cpcb.nic.in/", forum: "CPGRAMS" },
  "reg-moefcc": { name: "MoEFCC Environment Portal", url: "https://pgportal.gov.in/", forum: "CPGRAMS" },
  "reg-law-commission": { name: "Law Commission of India", url: "https://lawcommissionofindia.nic.in/", forum: "CPGRAMS" }
};

const MIL_KIND_ORDER = [
  "prohibition", "right", "penalty", "duty", "exemption", "power",
  "permission", "procedure", "appropriation", "definition", "effect",
  "establishment", "purpose", "other"
];

const DEFAULT_MANIFEST_KINDS = [
  "duty", "prohibition", "permission", "power", "right", "exemption",
  "definition", "penalty", "effect", "establishment", "appropriation",
  "procedure", "purpose", "other"
];

// Verdict classes align with the Indian Civic Gazette design system:
// verdict-ban | verdict-right | verdict-duty | verdict-cond | verdict-neutral
const KIND_PLAIN = {
  prohibition: {
    dropdown: "Not Allowed / Banned",
    badge: "NOT ALLOWED",
    vClass: "verdict-ban",
    rank: 0,
    takeaway: "This is a strict legal ban. Neither an official nor any person is allowed to do this.",
    prefix: "Not allowed: "
  },
  right: {
    dropdown: "Your Legal Right",
    badge: "YOUR LEGAL RIGHT",
    vClass: "verdict-right",
    rank: 1,
    takeaway: "This gives you (or the named person) a protected legal right that authorities must respect.",
    prefix: "Your legal right: "
  },
  penalty: {
    dropdown: "Fine or Jail Punishment",
    badge: "FINE OR JAIL",
    vClass: "verdict-ban",
    rank: 2,
    takeaway: "Breaking this rule carries an official fine or jail punishment under Indian law.",
    prefix: "Punishment rule: "
  },
  duty: {
    dropdown: "Must Do (Mandatory Rule)",
    badge: "MANDATORY DUTY",
    vClass: "verdict-duty",
    rank: 3,
    takeaway: "This is a mandatory legal duty — it is not optional.",
    prefix: "Mandatory rule: "
  },
  exemption: {
    dropdown: "Exception / Not Required",
    badge: "LEGAL EXCEPTION",
    vClass: "verdict-right",
    rank: 4,
    takeaway: "This sets out an official exception where a general rule or requirement does not apply.",
    prefix: "Exception: "
  },
  power: {
    dropdown: "What Authorities Can Do",
    badge: "AUTHORITY POWER",
    vClass: "verdict-cond",
    rank: 5,
    takeaway: "This explains what an authority is legally allowed to do — and sets the exact limit of that power.",
    prefix: "Authority power: "
  },
  permission: {
    dropdown: "Allowed by Law",
    badge: "ALLOWED BY LAW",
    vClass: "verdict-duty",
    rank: 6,
    takeaway: "This explicitly permits the action described here, subject to the written conditions.",
    prefix: "Allowed by law: "
  },
  procedure: {
    dropdown: "Official Steps / Process",
    badge: "OFFICIAL PROCESS",
    vClass: "verdict-cond",
    rank: 7,
    takeaway: "This lays down the required official process. Skipping these steps can make an official action invalid.",
    prefix: "Official process: "
  },
  appropriation: {
    dropdown: "Govt Money / Budget Rule",
    badge: "PUBLIC MONEY RULE",
    vClass: "verdict-cond",
    rank: 8,
    takeaway: "This governs how public money, funds, or taxes may be collected or spent.",
    prefix: "Public money rule: "
  },
  definition: {
    dropdown: "What a Word Means",
    badge: "LEGAL DEFINITION",
    vClass: "verdict-neutral",
    rank: 9,
    takeaway: "This gives the exact official legal meaning of a term used in this law.",
    prefix: ""
  },
  effect: {
    dropdown: "How This Law Applies",
    badge: "HOW THIS APPLIES",
    vClass: "verdict-neutral",
    rank: 10,
    takeaway: "This explains when this rule takes effect or how it interacts with other rules.",
    prefix: ""
  },
  establishment: {
    dropdown: "Govt Body Created",
    badge: "PUBLIC BODY",
    vClass: "verdict-neutral",
    rank: 11,
    takeaway: "This officially creates a government board, court, authority, or public body.",
    prefix: ""
  },
  purpose: {
    dropdown: "About This Law",
    badge: "ABOUT THIS LAW",
    vClass: "verdict-neutral",
    rank: 12,
    takeaway: "This states the title, start date, or overall goal of this law.",
    prefix: ""
  },
  other: {
    dropdown: "Other Legal Rules",
    badge: "LEGAL RULE",
    vClass: "verdict-neutral",
    rank: 13,
    takeaway: "Part of the active statutory text verified in Indian law.",
    prefix: ""
  }
};

// 85+ ordered Indian statutory legalese -> plain-English replacements
// Longest and most specific multi-word phrases come first.
const LEGALESE_MAP = [
  [/\bnotwithstanding anything contained in any other law for the time being in force\b/gi, "even if another active law says something different"],
  [/\bnotwithstanding anything in any other law for the time being in force\b/gi, "even if another active law says something different"],
  [/\bnotwithstanding anything contained in this act\b/gi, "even if another part of this law says something different"],
  [/\bnotwithstanding anything in this act\b/gi, "even if another part of this law says something different"],
  [/\bnotwithstanding anything contained in\b/gi, "even if it conflicts with"],
  [/\bnotwithstanding anything in\b/gi, "even if it conflicts with"],
  [/\bnotwithstanding anything to the contrary\b/gi, "even if another rule says the opposite"],
  [/\bfor the time being in force\b/gi, "currently active"],
  [/\bfor the avoidance of doubt,?\s*it is hereby declared that\b/gi, "To make it clear,"],
  [/\bwithout prejudice to the generality of the foregoing\b/gi, "without limiting the general rule above"],
  [/\bwithout prejudice to the provisions contained in\b/gi, "without taking away the rules in"],
  [/\bwithout prejudice to\b/gi, "without taking away"],
  [/\bsubject to the provisions of\b/gi, "following the rules of"],
  [/\bsave as otherwise provided\b/gi, "unless stated otherwise"],
  [/\bsave as expressly provided\b/gi, "unless clearly stated otherwise"],
  [/\bprovided further that[,:\s]*/gi, "Extra condition: "],
  [/\bprovided also that[,:\s]*/gi, "Extra condition: "],
  [/\bprovided always that[,:\s]*/gi, "Important condition: "],
  [/\bprovided that[,:\s]*/gi, "Note (exception): "],
  [/\bshall be punishable with imprisonment for a term which may extend to\b/gi, "can be punished with jail up to"],
  [/\bimprisonment for a term which may extend to\b/gi, "jail up to"],
  [/\bimprisonment for a term which shall not be less than\b/gi, "mandatory jail of at least"],
  [/\bwith fine which may extend to\b/gi, "with a fine up to"],
  [/\bfine which may extend to\b/gi, "a fine up to"],
  [/\bshall be punishable with\b/gi, "can be punished with"],
  [/\bshall be liable to\b/gi, "can face"],
  [/\bshall not be deemed to be an offence\b/gi, "is NOT treated as a crime"],
  [/\bshall not be an offence\b/gi, "is NOT a crime (legally permitted)"],
  [/\bshall be an offence\b/gi, "is a crime"],
  [/\bnothing is an offence which is done\b/gi, "it is NOT a crime if done"],
  [/\bnothing is an offence\b/gi, "it is NOT a crime"],
  [/\bshall not be punishable\b/gi, "cannot be punished"],
  [/\bshall not be liable\b/gi, "is NOT legally liable"],
  [/\bshall not be guilty\b/gi, "is NOT guilty"],
  [/\bshall not be deemed to be\b/gi, "will NOT count as"],
  [/\bshall be deemed to be\b/gi, "is legally treated as"],
  [/\bbe deemed to be\b/gi, "count as"],
  [/\bshall be entitled to\b/gi, "has the legal right to"],
  [/\bshall not be entitled to\b/gi, "is not entitled to"],
  [/\bshall not be disqualified\b/gi, "cannot be disqualified"],
  [/\bno suit(?:,?\s*prosecution)?(?:,?\s*or other legal proceedings?)?\s+shall lie\b/gi, "no court case can be filed"],
  [/\bshall not subsist\b/gi, "does not apply"],
  [/\bshall not carry (any )?interest\b/gi, "does not earn $1interest"],
  [/\bshall not be eligible\b/gi, "is not eligible"],
  [/\bshall not affect\b/gi, "does not affect"],
  [/\bshall not apply\b/gi, "does not apply"],
  [/\bshall not exceed\b/gi, "cannot exceed"],
  [/\bshall not be called in question\b/gi, "cannot be challenged"],
  [/\bshall not be valid\b/gi, "is not valid"],
  [/\bshall not be construed\b/gi, "should not be read"],
  [/\bshall not be required\b/gi, "is not required"],
  [/\bshall not be less than\b/gi, "cannot be less than"],
  [/\bnothing in (this [a-zA-Z\-]{2,20}|any [a-zA-Z\-]{2,20}(?:\s+[a-zA-Z\-]{2,20}){0,2})\s+shall\b/gi, "nothing in $1 can"],
  [/\bno person shall\b/gi, "nobody is allowed to"],
  [/\bno citizen shall\b/gi, "no citizen can"],
  [/\bno ([a-zA-Z\-]{2,25}(?:\s+[a-zA-Z\-]{1,20}){0,3})\s+shall\b/gi, "no $1 can"],
  [/\bshall not\b/gi, "must NOT"],
  [/\bshall\b/gi, "must"],
  [/\bmay,\s*by notification in the official gazette,\s*/gi, "can officially announce and "],
  [/\bby notification in the official gazette\b/gi, "by official government notice"],
  [/\bas may be prescribed by (?:the )?rules\b/gi, "as set out in the official rules"],
  [/\bas may be prescribed\b/gi, "as set out in the official rules"],
  [/\bhereinafter referred to as\b/gi, "called"],
  [/\bin contravention of\b/gi, "breaking"],
  [/\bcontravention\b/gi, "breaking the rule"],
  [/\bcontravenes\b/gi, "breaks"],
  [/\bin pursuance of\b/gi, "following"],
  [/\bin accordance with\b/gi, "following"],
  [/\bby virtue of\b/gi, "under"],
  [/\bin lieu of\b/gi, "instead of"],
  [/\bin respect of\b/gi, "for"],
  [/\bin relation to\b/gi, "about"],
  [/\bwith effect from\b/gi, "starting from"],
  [/\bin the event of\b/gi, "if there is"],
  [/\bfor the purposes of\b/gi, "for"],
  [/\bwith a view to\b/gi, "in order to"],
  [/\bprior to\b/gi, "before"],
  [/\bsubsequent to\b/gi, "after"],
  [/\bforthwith\b/gi, "immediately"],
  [/\bwhatsoever\b/gi, "of any kind"],
  [/\bnotwithstanding\b/gi, "despite"],
  [/\bthereunder\b/gi, "under it"],
  [/\bthereof\b/gi, "of it"],
  [/\btherein\b/gi, "in it"],
  [/\bthereto\b/gi, "to it"],
  [/\btherefor\b/gi, "for it"],
  [/\bthereby\b/gi, "as a result"],
  [/\btherefrom\b/gi, "from it"],
  [/\bthereon\b/gi, "on it"],
  [/\bthereupon\b/gi, "after that"],
  [/\bhereinbefore\b/gi, "earlier in this law"],
  [/\bhereinafter\b/gi, "later in this law"],
  [/\bhereunder\b/gi, "under this"],
  [/\bhereto\b/gi, "to this"],
  [/\bhereby\b/gi, "officially"],
  [/\bherein\b/gi, "here"],
  [/\bwhereby\b/gi, "by which"],
  [/\bwherein\b/gi, "in which"],
  [/\bwhereof\b/gi, "of which"],
  [/\baforementioned\b/gi, "mentioned above"],
  [/\baforesaid\b/gi, "mentioned above"],
  [/\bforegoing\b/gi, "earlier"],
  [/\bsuo motu\b/gi, "on its own without a complaint"],
  [/\bprima facie\b/gi, "at first look"],
  [/\binter alia\b/gi, "among other things"],
  [/\bmutatis mutandis\b/gi, "with the needed small changes"],
  [/\bex parte\b/gi, "without the other side present"],
  [/\bbona fide\b/gi, "in good faith"],
  [/\bmala fide\b/gi, "in bad faith"],
  [/\bab initio\b/gi, "from the very start"],
  [/\bipso facto\b/gi, "automatically"],
  [/\bde novo\b/gi, "from the beginning"],
  [/\bultra vires\b/gi, "beyond legal authority"],
  [/\bin camera\b/gi, "in private"],
  [/\bex-officio(?=\s+[a-zA-Z])/gi, "official-post"],
  [/\bex-officio\b/gi, "by holding that official post"],
  [/\bpro rata\b/gi, "in proportion"],
  [/\bmutually\b/gi, "together"]
];

const FLAGSHIP_CITIZEN_ACT_RE = /(constitution of india|bharatiya nagarik suraksha|bharatiya nyaya sanhita|bharatiya sakshya|right to information act|the motor vehicles act|passports act|consumer protection act|prevention of corruption act|information technology act, 2000|digital personal data protection|aadhaar|domestic violence act|dowry prohibition act|hindu marriage act|special marriage act|divorce act|code on wages|industrial disputes act, 1947|industrial relations code|minimum wages|maternity benefit|payment of gratuity|free and compulsory education|real estate \(regulation|negotiable instruments act|indian contract act|transfer of property act|delhi rent control act|public premises \(eviction|electricity act, 2003|environment \(protection\) act|air \(prevention and control of pollution\)|water \(prevention and control of pollution\)|maintenance and welfare of parents|sexual harassment of women at workplace|protection of children from sexual|prohibition of child marriage|prevention of cruelty to animals|copyright act|trade marks act|patents act|central goods and services tax act, 2017|income-tax act|food safety and standards|juvenile justice|mental healthcare act|transgender persons|rights of persons with disabilities|prevention of money-laundering|arbitration and conciliation|companies act, 2013|insolvency and bankruptcy code|banking regulation act|payment and settlement systems|clinical establishments|university grants commission|securities and exchange board|lokpal and lokayuktas|narcotic drugs and psychotropic|arms act, 1959|occupational safety, health|carriage by air|bharatiya vayuyan)/i;

const FLAGSHIP_ACT_EXCLUDE_RE = /(institutes of information technology|motor vehicles taxation|extension to jammu|banking and insurance companies)/i;

const STATE_EVERYDAY_ACT_RE = /\b(rent|tenancy|shops and establishments|shops & establishments|police|municipal|municipality|municipal corporation|electricity|housing|apartment|lokayukta|clinical establishments|land revenue|consumer|motor vehicles|registration|stamp|fire|co-?operative|education|capitation|public health|town planning|slum|water supply|labour|minimum wages|moneylenders?|debt relief)\b/i;

const STATE_ACT_EXCLUDE_RE = /\b(prisons?|salaries|allowances|disqualification|devaswom|fishermen|university|school of economics|statue of unity|tourism|irrigation|kaginele|legislative assembly|opposition|forest act|telegraph act)\b/i;

const RBI_EVERYDAY_ACT_RE = /\b(upi|digital payment|payment|recovery agent|kyc|know your customer|credit card|debit card|atm|ombudsman|savings|cheque|customer|fair practice|basic savings|grievance|unauthorised|unauthorized|fraud|housing finance|microfinance|prepaid|wallet|neft|rtgs|imps|bharat bill|banking regulation)\b/i;

const RBI_ACT_EXCLUDE_RE = /\b(asset reconstruction|securitisation|chief executive|managing director|whole-time director|statutory central auditor|core investment|standalone primary dealer)\b/i;

const NICHE_MILITARY_SCHEDULE_ACT_RE = /\b(cantonments?|navy act|army act|air force|armed forces|coast guard|border security force|assam rifles|sashastra seema bal|indo-tibetan border|special protection group|intelligence organisations|national security guard|territorial army|reserve and auxiliary|military|naval|reorganisation act|land revenue and land reforms|extension of laws|assimilation of laws|repealing and amending|appropriation act|finance act|antarctic act|export \(quality control|validation act)\b/i;

const ILLUSTRATION_WORD_RE = /\billustrations?\b/i;
const ILLUSTRATION_PARTY_RE = /(?:^\s*(?:-\s*)?(?:\([a-z]{1,2}\)\s+)?(?:But\s+if\s+)?(?:[AZ]\s*,\s*(?:a\s+|by\s+|in\s+good|knowing|intending|not\s+intending|being|having|who)|[ABZ]\s+(?:attempts|threatens|says|fires|shoots|strikes|beats|enters|draws|points|is\s+asked|kills|steals|puts|tenders|pledges|instigates|lays\s+hold|gives|takes|commits|writes|publishes|agrees|contracts|promises|sells|buys|breaks|pulls|pushes|throws|cuts|finds|meets|lives|goes|comes|dies|has\s+committed|is\s+guilty))|^\s*(?:-\s*)?\([a-z]{1,2}\)\s+(?:[^.]{0,120}\bA\b[^.]{1,100}\bZ\b|[^.]{0,120}\bZ\b[^.]{1,100}\bA\b))/;

const BOILERPLATE_TEXT_RE = /^(?:CHAPTER\s+[IVXLC]+\s+[A-Z\s]{0,30})?(?:1\.\s*Short title|Short title(?:,\s*extent)?\s+and\s+commencement|2\.\s*Definitions|In this Act,\s*unless|Amendment of\s+section|Substitution of\s+(?:new\s+)?section|Insertion of\s+(?:new\s+)?section|Omission of\s+section|Repeal and savings?)|\b(?:The Bill seeks to achieve|Statement of Objects and Reasons|This Act may be called|shall be deemed to have come into force on)\b/i;

const LEGAL_EXCEPTION_CLAUSE_RE = /\b(nothing is an offence|shall not be an offence|shall not be deemed to be an offence|shall not be punishable)\b/i;
const PRIVATE_DEFENCE_RIGHT_RE = /\bright of private defence\b/i;
const NO_PRIVATE_DEFENCE_RE = /\b(no right of private defence|acts against which there is no right of private defence)\b/i;

const OCR_DIACRITIC_RE = /[\u00C0-\u024F]/;
const OCR_BROKEN_BRACKET_RE = /\]\s*\[|[a-zA-Z]\[[a-zA-Z]|\]\s+_[a-zA-Z]/;
const OCR_NOISE_CHARS_RE = /[~\\<>|^]|:\d+:/;
const OCR_LEADING_JUNK_RE = /^\s*[&·•~|_\\<>]/;
const OCR_DIGIT_IN_WORD_RE = /\b(?:[a-z]{2,}\d+[a-z]*|[a-z]+\d+[a-z]{2,})\b/i;
const OCR_LEGAL_ALNUM_OK_RE = /^(?:498a|14a|194[a-z]|143a|25[a-z]|65b|66[a-z]|376[a-z]+|354[a-z]|153a|295a|124a|120b|304[ab]|s\d+[a-z]?|sec\d+|art\d+|u\d+)$/i;
const OCR_DOT_IN_WORD_RE = /\b[a-z]{1,4}\.[a-z]{3,}\b/;
const OCR_STRAY_STAR_OR_L_RE = /\s\*\s|\(\s*l\s*\)|\biJ\b|\b[A-Z],\s*[a-z]{4,}\b|(?:^|\s)_[A-Za-z]|!'|to"\s|\b(?:a11|0f|1n|th1s)\b/i;
const OCR_MID_WORD_CAP_RE = /\b[a-z]{2,}[A-Z][a-z]+\b/;
const OCR_CAMEL_OK_RE = /^(?:iPhone|iPad|WhatsApp|DigiLocker|eCourts|eChallan|eFiling|eSign|mParivahan|uIdai|McDonald)$/i;

function computeOcrNoiseScore(text) {
  const s = String(text || "");
  if (!s) return 0;
  let noise = 0;
  if (OCR_BROKEN_BRACKET_RE.test(s)) noise += 3000;
  if (OCR_NOISE_CHARS_RE.test(s)) noise += 2500;
  if (OCR_LEADING_JUNK_RE.test(s)) noise += 2500;
  if (OCR_DIACRITIC_RE.test(s)) noise += 2500;
  if (OCR_DOT_IN_WORD_RE.test(s)) noise += 2500;
  if (OCR_STRAY_STAR_OR_L_RE.test(s)) noise += 2500;
  if (OCR_MID_WORD_CAP_RE.test(s)) {
    const cm = s.match(/\b[a-z]{2,}[A-Z][a-z]+\b/g);
    if (cm) {
      for (let i = 0; i < cm.length; i++) {
        if (!OCR_CAMEL_OK_RE.test(cm[i])) {
          noise += 2500;
          break;
        }
      }
    }
  }
  if (OCR_DIGIT_IN_WORD_RE.test(s)) {
    const matches = s.match(/\b(?:[a-z]{2,}\d+[a-z]*|[a-z]+\d+[a-z]{2,})\b/gi);
    if (matches) {
      for (let i = 0; i < matches.length; i++) {
        if (!OCR_LEGAL_ALNUM_OK_RE.test(matches[i])) {
          noise += 2500;
          break;
        }
      }
    }
  }
  // Detect unbalanced brackets left over after removing numeric footnote markers [1], [2]
  const stripped = s.replace(/\[\d+\]/g, "");
  let opens = 0, closes = 0;
  for (let i = 0; i < stripped.length; i++) {
    const ch = stripped.charCodeAt(i);
    if (ch === 91) opens++;
    else if (ch === 93) closes++;
  }
  if (opens >= 3 || closes >= 3 || Math.abs(opens - closes) >= 2) {
    noise += 2000;
  }
  return noise >= 2000 ? 5000 : noise;
}

const NON_PROHIBITION_RIGHT_RE = /\b(shall be entitled to|has the (?:legal )?right to|right to (?:change|reside|receive|obtain|appeal|information|education|equality|freedom|self-perceived))\b/i;
const NON_PROHIBITION_EFFECT_RE = /\b(copyright shall not subsist|shall not subsist|capital shall not carry|shall not carry (?:any )?interest|no suit(?:,?\s*prosecution)?(?:,?\s*or other legal proceedings?)?\s+shall lie|shall not affect|shall not apply|shall not be construed|shall not be called in question)\b/i;
const NON_PROHIBITION_ADMIN_RE = /\b(shall be appointed|shall be nominated|shall be elected|shall be paid|salary and allowances|term of office|shall hold office|shall not be eligible|disqualified for being|quorum|meeting of the)\b/i;
const TRUE_PROHIBITION_RE = /\b(no person shall|nobody is allowed|shall be punishable|imprisonment|with fine|offence|prohibit|unlawful|illegal)\b/i;

function inferEffectiveKind(kind, rawCheck, isBinding) {
  let effectiveKind = kind || "other";
  if (!isBinding) return effectiveKind;
  const s = String(rawCheck || "");
  const isNoCrimeException = LEGAL_EXCEPTION_CLAUSE_RE.test(s);
  const isPrivateDefenceRight = PRIVATE_DEFENCE_RIGHT_RE.test(s) && !NO_PRIVATE_DEFENCE_RE.test(s);
  if (isPrivateDefenceRight && (effectiveKind === "prohibition" || effectiveKind === "other" || effectiveKind === "permission" || isNoCrimeException)) {
    return "right";
  }
  if (isNoCrimeException) {
    return "exemption";
  }
  if (effectiveKind === "prohibition") {
    if (NON_PROHIBITION_RIGHT_RE.test(s) && !/\bno person shall\b/i.test(s)) {
      return "right";
    }
    if (NON_PROHIBITION_EFFECT_RE.test(s) && !/\bshall be punishable\b/i.test(s)) {
      return /\bno suit\b/i.test(s) ? "exemption" : "effect";
    }
    if (NON_PROHIBITION_ADMIN_RE.test(s) && !TRUE_PROHIBITION_RE.test(s)) {
      return "procedure";
    }
  }
  return effectiveKind;
}

// ============================================================================
// UK <-> US SPELLING CANONICALIZER & EVERYDAY INDIAN LEGAL CONCEPT EXPANDER
// ============================================================================

const US_TO_UK_SPELLING = {
  defense: "defence",
  defenses: "defences",
  offense: "offence",
  offenses: "offences",
  license: "licence",
  licenses: "licences",
  labor: "labour",
  labors: "labours",
  laborer: "labourer",
  laborers: "labourers",
  judgment: "judgement",
  judgments: "judgements",
  favor: "favour",
  favors: "favours",
  favorable: "favourable",
  unfavorable: "unfavourable",
  color: "colour",
  colors: "colours",
  colored: "coloured",
  behavior: "behaviour",
  behaviors: "behaviours",
  behavioral: "behavioural",
  center: "centre",
  centers: "centres",
  unauthorized: "unauthorised",
  authorize: "authorise",
  authorized: "authorised",
  authorizing: "authorising",
  authorization: "authorisation",
  organization: "organisation",
  organizations: "organisations",
  organize: "organise",
  organized: "organised",
  motorized: "motorised",
  penalize: "penalise",
  penalized: "penalised",
  penalizing: "penalising",
  recognize: "recognise",
  recognized: "recognised",
  utilize: "utilise",
  utilized: "utilised",
  utilization: "utilisation",
  realize: "realise",
  realized: "realised",
  realization: "realisation",
  analyze: "analyse",
  analyzed: "analysed",
  analyzer: "analyser",
  breathalyzer: "breathalyser",
  dishonor: "dishonour",
  dishonored: "dishonoured",
  honor: "honour",
  honors: "honours",
  honorable: "honourable",
  harbor: "harbour",
  harbors: "harbours",
  harboring: "harbouring",
  neighbor: "neighbour",
  neighbors: "neighbours",
  neighborhood: "neighbourhood",
  rumor: "rumour",
  rumors: "rumours",
  program: "programme",
  programs: "programmes",
  traveling: "travelling",
  traveler: "traveller",
  travelers: "travellers",
  canceled: "cancelled",
  canceling: "cancelling",
  counselor: "counsellor",
  counseling: "counselling",
  enroll: "enrol",
  enrollment: "enrolment",
  fulfill: "fulfil",
  fulfillment: "fulfilment",
  installment: "instalment",
  installments: "instalments",
  jewelry: "jewellery",
  kidnaped: "kidnapped",
  kidnaping: "kidnapping",
  pretense: "pretence",
  privatize: "privatise",
  regularize: "regularise",
  standardize: "standardise",
  subsidize: "subsidise",
  summarize: "summarise",
  commercialize: "commercialise",
  nationalize: "nationalise",
  computerize: "computerise",
  finalize: "finalise",
  legalize: "legalise",
  modernize: "modernise",
  prioritize: "prioritise",
  publicize: "publicise",
  terrorize: "terrorise",
  victimize: "victimise",
  willful: "wilful",
  willfully: "wilfully",
  skillful: "skilful",
  aadhar: "aadhaar",
  checkbook: "chequebook",
  catalog: "catalogue",
  dialog: "dialogue",
  gray: "grey",
  theater: "theatre",
  theaters: "theatres",
  tire: "tyre",
  tires: "tyres",
  aging: "ageing",
  artifact: "artefact",
  pediatric: "paediatric",
  maneuver: "manoeuvre",
  plow: "plough",
  sulfur: "sulphur",
  vigor: "vigour",
  valor: "valour"
};

const BANKING_CHEQUE_CONTEXT_RE = /\b(bounce|bounced|bouncing|dishonou?r|dishonou?red|bank|banking|account|138|negotiable|drawer|payee|funds|insufficient|payment|clear(?:ed|ance)?|post\s*dated|pdc|return(?:ed)?|stop(?:ped)?)\b/i;

const QUERY_STOPWORDS = new Set([
  "a", "an", "the", "of", "to", "in", "on", "at", "for", "by", "with", "from",
  "is", "are", "am", "was", "were", "be", "been", "being", "and", "or",
  "i", "me", "my", "we", "our", "you", "your", "he", "she", "it", "its", "they", "them", "their",
  "can", "could", "may", "might", "should", "would", "will", "do", "does", "did",
  "has", "have", "had",
  "what", "when", "where", "why", "how", "which", "who", "if", "that", "this", "these", "those",
  "not", "no", "without", "against", "someone", "asking", "ask",
  "took", "take", "taking", "giving", "given", "give", "returning", "return",
  "paying", "pay", "paid", "forcing", "force", "file", "filed", "filing",
  "wrong", "sent", "send", "check", "checking",
  "about", "into", "over", "under", "after", "before", "now",
  "please", "help", "tell", "want", "need", "get", "got", "make", "made",
  "law", "laws", "legal", "illegal", "india", "indian", "rule", "rules", "act"
]);

const CONSTITUTIONAL_QUERY_RE = /\b(free speech|freedom of speech|freedom of expression|censorship|online criticism|right to privacy|privacy|equality|equal rights|discrimination|untouchability|fundamental rights?|life and personal liberty|right to life|personal liberty|freedom of religion|religious freedom|secular|minority rights|habeas corpus|mandamus|writ|constitutional|preamble|directive principles|right to education|citizenship)\b/i;

const USER_MILITARY_QUERY_RE = /\b(cantonment|navy|naval|army|air force|armed forces|military|coast guard|bsf|border security|assam rifles|itbp|spg|reorganisation|antarctic)\b/i;

const BNS_ACT_RE = /bharatiya nyaya sanhita/i;
const BNSS_ACT_RE = /bharatiya nagarik suraksha/i;
const BSA_ACT_RE = /bharatiya sakshya/i;
const CONSTI_ACT_RE = /constitution of india/i;
const MV_ACT_RE = /\bthe motor vehicles act\b/i;
const IT_ACT_RE = /\bthe information technology act\b/i;
const DPDP_ACT_RE = /digital personal data protection/i;
const CONSUMER_ACT_RE = /consumer protection act/i;
const NI_ACT_RE = /negotiable instruments act/i;
const PC_ACT_RE = /prevention of corruption act/i;
const PASSPORT_ACT_RE = /passports act/i;
const RTI_ACT_RE = /right to information act/i;
const AADHAAR_ACT_RE = /aadhaar/i;
const DV_ACT_RE = /domestic violence act/i;
const DOWRY_ACT_RE = /dowry prohibition act/i;
const HMA_ACT_RE = /hindu marriage act/i;
const SMA_ACT_RE = /special marriage act/i;
const IRC_ACT_RE = /industrial relations code/i;
const IDA_ACT_RE = /industrial disputes act, 1947/i;
const WAGES_ACT_RE = /code on wages/i;
const DRC_ACT_RE = /delhi rent control act/i;
const PP_EVICT_ACT_RE = /public premises \(eviction/i;
const TPA_ACT_RE = /transfer of property act/i;
const ENV_ACT_RE = /environment \(protection\) act/i;
const AIR_ACT_RE = /air \(prevention and control of pollution\)/i;
const WATER_ACT_RE = /water \(prevention and control of pollution\)/i;
const DELHI_POLICE_ACT_RE = /delhi police act/i;
const POLICE_ACT_RE = /\bpolice act\b/i;
const POCSO_ACT_RE = /protection of children from sexual/i;
const POSH_ACT_RE = /sexual harassment of women at workplace/i;
const PCA_ANIMAL_ACT_RE = /prevention of cruelty to animals/i;
const CONTRACT_ACT_RE = /indian contract act/i;
const RERA_ACT_RE = /real estate \(regulation/i;
const ELEC_ACT_RE = /electricity act, 2003/i;
const CGST_ACT_RE = /central goods and services tax act, 2017/i;
const ITX_ACT_RE = /income-tax act/i;
const COPYRIGHT_ACT_RE = /copyright act/i;
const TRADEMARK_ACT_RE = /trade marks act/i;
const PATENT_ACT_RE = /patents act/i;
const RTE_ACT_RE = /free and compulsory education/i;
const UGC_ACT_RE = /university grants commission/i;
const SENIOR_ACT_RE = /maintenance and welfare of parents/i;
const NDPS_ACT_RE = /narcotic drugs and psychotropic/i;
const ARMS_ACT_RE = /\bthe arms act\b/i;
const FSSAI_ACT_RE = /food safety and standards/i;
const DRUGS_ACT_RE = /drugs and cosmetics/i;
const MENTAL_ACT_RE = /mental healthcare act/i;
const TRANS_ACT_RE = /transgender persons/i;
const RPWD_ACT_RE = /persons with disabilities/i;
const JJ_ACT_RE = /juvenile justice/i;
const CHILD_MARRIAGE_ACT_RE = /prohibition of child marriage/i;
const SEBI_ACT_RE = /securities and exchange board/i;
const IBC_ACT_RE = /insolvency and bankruptcy code/i;
const PMLA_ACT_RE = /prevention of money-laundering/i;
const FEMA_ACT_RE = /foreign exchange management/i;
const ARB_ACT_RE = /arbitration and conciliation/i;
const LOKPAL_ACT_RE = /lokpal and lokayuktas/i;
const PRESS_ACT_RE = /press council act/i;
const PSS_ACT_RE = /payment and settlement systems/i;
const BANKING_REG_ACT_RE = /banking regulation act/i;
const CLINICAL_EST_ACT_RE = /clinical establishments/i;
const CARRIAGE_AIR_ACT_RE = /carriage by air/i;
const VAYUYAN_ACT_RE = /bharatiya vayuyan|airports authority/i;
const COOP_ACT_RE = /co-?operative societies/i;

// 73 real everyday-English / Hinglish -> Indian statutory concept mappings
const LEGAL_CONCEPT_EXPANSIONS = [
  {
    id: "private_defence",
    triggers: [
      "self defence", "self defense", "private defence", "private defense",
      "defend myself", "defend ourselves", "fight back", "protect myself",
      "protect my family", "atma raksha", "atmaraksha", "right to defend",
      "self protection", "kill in self defence"
    ],
    branches: [["private", "defence"]],
    phrases: [
      "right of private defence",
      "things done in private defence",
      "exercise of the right of private defence",
      "private defence"
    ],
    anchors: [
      { actRe: BNS_ACT_RE, sections: new Set(["34", "35"]), boost: 3400 },
      { actRe: BNS_ACT_RE, sections: new Set(["38", "40", "41"]), boost: 2800 },
      { actRe: BNS_ACT_RE, sections: new Set(["37", "36", "39", "42", "43", "44"]), boost: 2200 }
    ],
    actBoostRe: BNS_ACT_RE,
    globalKeywords: ["crime", "criminal", "offence", "assault"]
  },
  {
    id: "free_speech",
    triggers: [
      "free speech", "freedom of speech", "freedom of expression", "censorship",
      "online criticism", "social media post", "criticise government", "criticize government",
      "press freedom", "freedom of press", "speak freely", "gag order", "website blocking", "takedown"
    ],
    branches: [
      ["freedom", "speech"],
      ["speech", "expression"],
      ["69a", "blocking"],
      ["freedom", "press"]
    ],
    phrases: [
      "freedom of speech and expression",
      "freedom of speech",
      "blocking for public access",
      "preserve the freedom of the press"
    ],
    anchors: [
      { actRe: CONSTI_ACT_RE, sections: new Set(["19"]), boost: 2800 },
      { actRe: IT_ACT_RE, sections: new Set(["69A"]), boost: 2400 },
      { actRe: PRESS_ACT_RE, sections: new Set(["13"]), boost: 2000 }
    ],
    preferConstitution: true,
    globalKeywords: ["fundamental", "press", "publication", "internet"]
  },
  {
    id: "privacy",
    triggers: [
      "right to privacy", "privacy", "phone search", "search my phone",
      "data privacy", "personal data", "hidden camera", "secretly recording",
      "spy cam", "phone tapping", "wiretap", "data breach", "data leak", "private photos"
    ],
    branches: [
      ["privacy"],
      ["personal", "liberty"],
      ["66e"],
      ["personal", "data"]
    ],
    phrases: [
      "punishment for violation of privacy",
      "violation of privacy",
      "breach of confidentiality and privacy",
      "right to privacy",
      "life or personal liberty",
      "personal liberty",
      "right to access information about personal data",
      "right to correction and erasure of personal data"
    ],
    anchors: [
      { actRe: CONSTI_ACT_RE, sections: new Set(["21"]), boost: 2800 },
      { actRe: IT_ACT_RE, sections: new Set(["66E", "72", "72A"]), boost: 2900 },
      { actRe: DPDP_ACT_RE, sections: new Set(["11", "12", "4", "5", "7", "13"]), boost: 2400 },
      { actRe: AADHAAR_ACT_RE, sections: new Set(["29", "30", "33"]), boost: 1800 }
    ],
    preferConstitution: true,
    globalKeywords: ["privacy", "data", "fundamental", "surveillance", "interception"]
  },
  {
    id: "drunk_driving",
    triggers: [
      "drunk driving", "drink and drive", "drink driving", "drunken driving",
      "dui", "dwi", "breathalyser", "breathalyzer", "alcohol driving",
      "blood alcohol", "bac limit", "sharab driving", "daaru driving"
    ],
    branches: [
      ["drunken"],
      ["185", "motor"],
      ["breath", "test"],
      ["203", "motor"]
    ],
    phrases: [
      "driving by a drunken person",
      "drunken person",
      "alcohol in his blood",
      "breath test"
    ],
    anchors: [
      { actRe: MV_ACT_RE, sections: new Set(["185"]), boost: 2800 },
      { actRe: MV_ACT_RE, sections: new Set(["203", "204", "205"]), boost: 2000 }
    ],
    actBoostRe: MV_ACT_RE,
    globalKeywords: ["driving", "alcohol", "motor", "vehicle", "traffic"]
  },
  {
    id: "hit_and_run",
    triggers: [
      "hit and run", "road accident", "car accident", "bike accident",
      "good samaritan", "rash driving", "negligent driving", "run over",
      "accident help", "accident compensation"
    ],
    branches: [
      ["106", "negligence"],
      ["rash", "negligent", "driving"],
      ["good", "samaritan"],
      ["134a"],
      ["161", "hit"],
      ["134", "accident"]
    ],
    phrases: [
      "escapes without reporting",
      "hit and run motor accident",
      "rash and negligent driving",
      "causing death by negligence",
      "good samaritan",
      "duty of driver in case of accident"
    ],
    anchors: [
      { actRe: BNS_ACT_RE, sections: new Set(["106", "281"]), boost: 2900 },
      { actRe: MV_ACT_RE, sections: new Set(["161", "134A", "134", "184"]), boost: 2700 }
    ],
    globalKeywords: ["accident", "driving", "motor", "vehicle", "compensation"]
  },
  {
    id: "anticipatory_bail",
    triggers: [
      "anticipatory bail", "pre arrest bail", "bail before arrest", "apprehending arrest"
    ],
    branches: [
      ["482", "bail"],
      ["apprehending", "arrest"],
      ["482"],
      ["bail"]
    ],
    phrases: [
      "grant of bail to person apprehending arrest",
      "person apprehending arrest",
      "anticipatory bail"
    ],
    anchors: [
      { actRe: BNSS_ACT_RE, sections: new Set(["482"]), boost: 3000 },
      { actRe: BNSS_ACT_RE, sections: new Set(["478", "480", "483"]), boost: 1800 }
    ],
    actBoostRe: BNSS_ACT_RE,
    globalKeywords: ["bail", "arrest", "warrant", "criminal"]
  },
  {
    id: "bail_arrest",
    triggers: [
      "bail", "regular bail", "default bail", "arrest warrant", "police arrest",
      "arrest without warrant", "wrongful arrest", "handcuff", "handcuffing",
      "remand", "zamanat", "giraftari"
    ],
    branches: [
      ["bail"],
      ["478"],
      ["482"],
      ["arrest", "warrant"],
      ["35", "arrest"]
    ],
    phrases: [
      "in what cases bail to be taken",
      "grant of bail to person apprehending arrest",
      "when police may arrest without warrant",
      "arrest without warrant",
      "protection against arrest and detention"
    ],
    anchors: [
      { actRe: BNSS_ACT_RE, sections: new Set(["478", "480", "482", "483", "35", "43", "47", "48", "58"]), boost: 2200 },
      { actRe: CONSTI_ACT_RE, sections: new Set(["22"]), boost: 2200 }
    ],
    globalKeywords: ["bail", "arrest", "warrant", "remand", "custody", "police", "handcuff"]
  },
  {
    id: "blackmail",
    triggers: [
      "blackmail", "blackmailing", "sextortion", "ransom",
      "threatening for money", "vasooli", "extort", "extortion"
    ],
    branches: [
      ["extortion"],
      ["308", "extortion"],
      ["351", "intimidation"]
    ],
    phrases: [
      "extortion",
      "puts any person in fear of any injury",
      "criminal intimidation"
    ],
    anchors: [
      { actRe: BNS_ACT_RE, sections: new Set(["308"]), boost: 2800 },
      { actRe: BNS_ACT_RE, sections: new Set(["351"]), boost: 1800 }
    ],
    actBoostRe: BNS_ACT_RE,
    globalKeywords: ["extortion", "crime", "criminal", "offence"]
  },
  {
    id: "stalking",
    triggers: [
      "stalking", "stalker", "cyber stalking", "cyberstalking", "picha karna", "following me"
    ],
    branches: [
      ["stalking"],
      ["78", "stalking"],
      ["voyeurism"]
    ],
    phrases: [
      "offence of stalking",
      "stalking",
      "follows a woman",
      "voyeurism"
    ],
    anchors: [
      { actRe: BNS_ACT_RE, sections: new Set(["78"]), boost: 3400 },
      { actRe: BNS_ACT_RE, sections: new Set(["77", "75"]), boost: 1800 }
    ],
    actBoostRe: BNS_ACT_RE,
    globalKeywords: ["stalking", "harassment", "women", "offence", "crime"]
  },
  {
    id: "sexual_harassment",
    triggers: [
      "eve teasing", "catcalling", "cyber bullying", "cyberbullying",
      "online harassment", "sexual harassment", "workplace harassment",
      "posh", "voyeurism", "peeping", "chedkhani", "harassment"
    ],
    branches: [
      ["sexual", "harassment"],
      ["voyeurism"],
      ["stalking"]
    ],
    phrases: [
      "sexual harassment",
      "voyeurism",
      "outrage her modesty",
      "stalking"
    ],
    anchors: [
      { actRe: BNS_ACT_RE, sections: new Set(["75", "77", "78", "74", "79"]), boost: 2600 },
      { actRe: POSH_ACT_RE, sections: new Set(["3", "4", "9", "11"]), boost: 2400 }
    ],
    globalKeywords: ["harassment", "stalking", "women", "offence", "crime"]
  },
  {
    id: "cyber_fraud",
    triggers: [
      "scam", "upi fraud", "cyber fraud", "online fraud", "phishing",
      "otp scam", "otp fraud", "fake call", "digital arrest", "identity theft",
      "hacking", "cyber crime", "cybercrime", "bank fraud", "credit card fraud",
      "investment scam", "crypto scam", "dhokadhadi", "cheating", "420"
    ],
    branches: [
      ["66d"],
      ["66c"],
      ["cheating", "personation"],
      ["318", "cheating"],
      ["cheating"]
    ],
    phrases: [
      "punishment for cheating by personation",
      "cheating by personation",
      "punishment for identity theft",
      "identity theft",
      "cheating",
      "computer resource"
    ],
    anchors: [
      { actRe: IT_ACT_RE, sections: new Set(["66D"]), boost: 3400 },
      { actRe: IT_ACT_RE, sections: new Set(["66C", "66", "43"]), boost: 2900 },
      { actRe: BNS_ACT_RE, sections: new Set(["318", "319"]), boost: 2600 }
    ],
    globalKeywords: ["cyber", "fraud", "cheating", "upi", "bank", "computer", "electronic"]
  },
  {
    id: "defamation",
    triggers: [
      "defamation", "slander", "libel", "false accusation", "fake review",
      "reputation damage", "maan hani", "maanhani", "defame"
    ],
    branches: [
      ["defamation"],
      ["356", "defamation"]
    ],
    phrases: [
      "defamation",
      "punishment for defamation",
      "harm the reputation"
    ],
    anchors: [
      { actRe: BNS_ACT_RE, sections: new Set(["356"]), boost: 2800 },
      { actRe: BNSS_ACT_RE, sections: new Set(["222"]), boost: 1800 }
    ],
    actBoostRe: BNS_ACT_RE,
    globalKeywords: ["defamation", "crime", "publication", "press"]
  },
  {
    id: "alimony_maintenance",
    triggers: [
      "alimony", "child support", "maintenance", "guzara bhatta",
      "spousal support", "wife maintenance", "parents maintenance", "senior citizen maintenance"
    ],
    branches: [
      ["maintenance"],
      ["144", "maintenance"],
      ["alimony"]
    ],
    phrases: [
      "order for maintenance of wives, children and parents",
      "permanent alimony and maintenance",
      "maintenance pendente lite",
      "maintenance"
    ],
    anchors: [
      { actRe: BNSS_ACT_RE, sections: new Set(["144", "145", "146"]), boost: 2600 },
      { actRe: HMA_ACT_RE, sections: new Set(["24", "25"]), boost: 2400 },
      { actRe: SENIOR_ACT_RE, sections: new Set(["4", "5", "9"]), boost: 2200 }
    ],
    globalKeywords: ["maintenance", "alimony", "marriage", "divorce", "senior", "elderly"]
  },
  {
    id: "divorce",
    triggers: [
      "divorce", "talaq", "mutual divorce", "judicial separation",
      "annulment", "break marriage", "khula", "end marriage"
    ],
    branches: [
      ["divorce"],
      ["dissolution", "marriage"]
    ],
    phrases: [
      "divorce by mutual consent",
      "divorce",
      "dissolution of marriage",
      "judicial separation"
    ],
    anchors: [
      { actRe: HMA_ACT_RE, sections: new Set(["13", "13B", "10", "11", "12"]), boost: 2600 },
      { actRe: SMA_ACT_RE, sections: new Set(["27", "28"]), boost: 2400 }
    ],
    globalKeywords: ["divorce", "marriage", "alimony", "custody", "maintenance"]
  },
  {
    id: "domestic_violence_dowry",
    triggers: [
      "domestic violence", "dowry", "dahej", "stridhan", "husband beating",
      "in laws harassment", "dowry death", "wife beating",
      "cruelty by husband", "marital abuse", "shared household"
    ],
    branches: [
      ["domestic", "violence"],
      ["dowry"],
      ["cruelty", "husband"],
      ["85", "cruelty"]
    ],
    phrases: [
      "definition of domestic violence",
      "domestic violence",
      "right to reside in a shared household",
      "protection orders",
      "dowry death",
      "husband or relative of husband"
    ],
    anchors: [
      { actRe: DV_ACT_RE, sections: new Set(["3", "17", "18", "19", "20", "12"]), boost: 2600 },
      { actRe: DOWRY_ACT_RE, sections: new Set(["3", "4", "6"]), boost: 2400 },
      { actRe: BNS_ACT_RE, sections: new Set(["85", "80", "86"]), boost: 2400 }
    ],
    globalKeywords: ["domestic", "violence", "dowry", "women", "cruelty", "marriage"]
  },
  {
    id: "job_termination",
    triggers: [
      "fired", "layoff", "lay off", "laid off", "wrongful termination",
      "sacked", "terminated", "severance", "retrenchment",
      "dismissal", "naukri se nikala"
    ],
    branches: [
      ["retrenchment"],
      ["termination", "worker"],
      ["lay", "off"]
    ],
    phrases: [
      "conditions precedent to retrenchment of workers",
      "conditions precedent to retrenchment of workmen",
      "retrenchment of workers",
      "retrenchment",
      "termination of individual worker"
    ],
    anchors: [
      { actRe: IRC_ACT_RE, sections: new Set(["70", "77", "79", "65", "67"]), boost: 3200 },
      { actRe: IDA_ACT_RE, sections: new Set(["25F", "25N", "25G", "25C"]), boost: 3000 }
    ],
    globalKeywords: ["retrenchment", "termination", "layoff", "dismissal", "employee", "worker", "labour"]
  },
  {
    id: "unpaid_salary_wages",
    triggers: [
      "salary", "wages", "salary unpaid", "unpaid salary", "not paying salary",
      "pending salary", "salary delay", "gratuity",
      "pf not paid", "epf", "overtime pay", "minimum wage", "boss not paying", "tankhwah"
    ],
    branches: [
      ["wages", "payment"],
      ["time", "limit", "wages"],
      ["gratuity"],
      ["minimum", "wages"]
    ],
    phrases: [
      "time limit for payment of wages",
      "payment of minimum rate of wages",
      "payment of wages",
      "payment of gratuity"
    ],
    anchors: [
      { actRe: WAGES_ACT_RE, sections: new Set(["17", "5", "15", "16", "18"]), boost: 3000 }
    ],
    actBoostRe: WAGES_ACT_RE,
    globalKeywords: ["wages", "salary", "gratuity", "overtime", "pf", "epfo", "employee", "labour"]
  },
  {
    id: "eviction_rent_landlord",
    triggers: [
      "eviction", "evicted", "landlord", "tenant", "security deposit",
      "rent", "kiraya", "makaan malik", "house owner", "vacate house",
      "kicked out of house", "rent agreement", "sublet", "pg owner"
    ],
    branches: [
      ["tenant", "eviction"],
      ["eviction"],
      ["tenant", "rent"],
      ["lessor", "lessee"]
    ],
    phrases: [
      "protection of tenant against eviction",
      "eviction of unauthorised occupants",
      "control of eviction of tenants",
      "rights and liabilities of lessor and lessee",
      "determination of lease"
    ],
    anchors: [
      { actRe: DRC_ACT_RE, sections: new Set(["14", "14A", "15", "19", "27"]), boost: 2800 },
      { actRe: PP_EVICT_ACT_RE, sections: new Set(["4", "5", "10", "11"]), boost: 2200 },
      { actRe: TPA_ACT_RE, sections: new Set(["106", "108", "111"]), boost: 2200 },
      { actRe: DV_ACT_RE, sections: new Set(["17"]), boost: 1800 }
    ],
    globalKeywords: ["eviction", "tenant", "landlord", "rent", "tenancy", "lease", "property", "housing"]
  },
  {
    id: "bribe_corruption",
    triggers: [
      "bribe", "bribery", "corruption", "kickback", "rishwat", "ghoos", "ghus",
      "under the table", "officer asking money", "police asking money", "hafta",
      "corrupt officer", "grease money", "lokpal", "vigilance", "acb"
    ],
    branches: [
      ["undue", "advantage"],
      ["bribed"],
      ["bribing"],
      ["gratification"],
      ["corruption"],
      ["bribe"]
    ],
    phrases: [
      "offence relating to public servant being bribed",
      "offence relating to bribing of a public servant",
      "public servant being bribed",
      "bribing of a public servant",
      "undue advantage",
      "criminal misconduct by a public servant",
      "illegal gratification"
    ],
    anchors: [
      { actRe: PC_ACT_RE, sections: new Set(["7", "7A", "8", "9", "12", "13"]), boost: 3000 },
      { actRe: LOKPAL_ACT_RE, sections: new Set(["14", "20"]), boost: 1800 }
    ],
    actBoostRe: PC_ACT_RE,
    globalKeywords: ["bribe", "corruption", "vigilance", "lokpal", "lokayukta", "misconduct"]
  },
  {
    id: "murder_homicide",
    triggers: [
      "murder", "homicide", "killing", "manslaughter", "hatya", "khoon",
      "attempt to murder", "302", "307", "culpable homicide", "mob lynching", "lynching"
    ],
    branches: [
      ["murder"],
      ["culpable", "homicide"],
      ["103", "murder"]
    ],
    phrases: [
      "punishment for murder",
      "culpable homicide",
      "attempt to murder",
      "murder"
    ],
    anchors: [
      { actRe: BNS_ACT_RE, sections: new Set(["101", "103", "100", "105", "109"]), boost: 2800 }
    ],
    actBoostRe: BNS_ACT_RE,
    globalKeywords: ["murder", "crime", "criminal", "offence", "imprisonment"]
  },
  {
    id: "theft_robbery_snatching",
    triggers: [
      "theft", "stealing", "stolen", "robbery", "dacoity", "snatching",
      "chain snatching", "phone stolen", "pickpocket", "burglary", "chori", "loot", "shoplifting"
    ],
    branches: [
      ["theft"],
      ["robbery"],
      ["snatching"],
      ["dacoity"]
    ],
    phrases: [
      "punishment for theft",
      "snatching",
      "robbery",
      "dacoity",
      "theft"
    ],
    anchors: [
      { actRe: BNS_ACT_RE, sections: new Set(["303", "304", "305", "309", "310"]), boost: 2600 }
    ],
    actBoostRe: BNS_ACT_RE,
    globalKeywords: ["theft", "robbery", "crime", "property", "offence"]
  },
  {
    id: "rape_sexual_assault",
    triggers: [
      "rape", "sexual assault", "molestation", "outraging modesty",
      "gang rape", "marital rape", "sexual violence", "balatkar", "376", "354"
    ],
    branches: [
      ["rape"],
      ["assault", "modesty"],
      ["64", "rape"]
    ],
    phrases: [
      "punishment for rape",
      "rape",
      "outrage her modesty",
      "gang rape",
      "sexual assault"
    ],
    anchors: [
      { actRe: BNS_ACT_RE, sections: new Set(["63", "64", "65", "66", "69", "70", "74"]), boost: 2800 },
      { actRe: POCSO_ACT_RE, sections: new Set(["3", "4", "7", "8"]), boost: 2200 }
    ],
    globalKeywords: ["assault", "harassment", "women", "crime", "offence", "child"]
  },
  {
    id: "trespass_encroachment",
    triggers: [
      "trespass", "trespassing", "encroachment", "house breaking",
      "illegal occupation", "land grabbing", "kabza", "ghuspaith"
    ],
    branches: [
      ["trespass"],
      ["encroachment"],
      ["329", "trespass"]
    ],
    phrases: [
      "criminal trespass and house-trespass",
      "criminal trespass",
      "house-trespass",
      "encroachment"
    ],
    anchors: [
      { actRe: BNS_ACT_RE, sections: new Set(["329", "330", "331", "332", "333"]), boost: 2600 },
      { actRe: PP_EVICT_ACT_RE, sections: new Set(["4", "5", "11"]), boost: 2000 }
    ],
    globalKeywords: ["trespass", "encroachment", "property", "land", "eviction"]
  },
  {
    id: "kidnapping_abduction",
    triggers: [
      "kidnapping", "kidnap", "abduction", "abduct", "apharan",
      "missing child", "human trafficking", "trafficking", "wrongful confinement", "hostage"
    ],
    branches: [
      ["kidnapping"],
      ["abduction"],
      ["trafficking"]
    ],
    phrases: [
      "kidnapping",
      "abduction",
      "kidnapping for ransom",
      "trafficking of person",
      "wrongful confinement"
    ],
    anchors: [
      { actRe: BNS_ACT_RE, sections: new Set(["137", "138", "139", "140", "143", "127"]), boost: 2600 }
    ],
    actBoostRe: BNS_ACT_RE,
    globalKeywords: ["kidnapping", "trafficking", "child", "crime", "offence"]
  },
  {
    id: "consumer_refund",
    triggers: [
      "consumer refund", "defective product", "service charge", "consumer complaint",
      "refund refused", "no return", "no refund", "fake product", "overcharging",
      "mrp overcharge", "damaged product", "warranty", "consumer court",
      "ecommerce scam", "flight refund", "misleading ad", "dark pattern"
    ],
    branches: [
      ["consumer", "refund"],
      ["defective", "goods"],
      ["deficiency", "service"],
      ["unfair", "trade", "practice"],
      ["39", "defect"],
      ["consumer", "rights"]
    ],
    phrases: [
      "refusing, after selling goods or rendering services, to take back or withdraw defective goods",
      "return to the complainant the price",
      "deficiency",
      "unfair trade practice",
      "consumer rights",
      "defective goods",
      "findings of district commission"
    ],
    anchors: [
      { actRe: CONSUMER_ACT_RE, sections: new Set(["39", "2", "17", "20", "35", "84", "85", "86"]), boost: 2800 }
    ],
    actBoostRe: CONSUMER_ACT_RE,
    globalKeywords: ["consumer", "refund", "defect", "deficiency", "warranty", "misleading", "complaint"]
  },
  {
    id: "noise_pollution",
    triggers: [
      "noise pollution", "loudspeaker", "loudspeakers", "loud music",
      "dj noise", "honking", "horn noise", "late night noise",
      "noise complaint", "sound pollution", "shor", "cracker noise"
    ],
    branches: [
      ["noise", "pollution"],
      ["noise"],
      ["loudspeaker"],
      ["loudspeakers"]
    ],
    phrases: [
      "environmental pollutants (including noise)",
      "air pollutant",
      "control of noise",
      "continuance of music, sound or noise",
      "use of loudspeakers",
      "noise"
    ],
    anchors: [
      { actRe: ENV_ACT_RE, sections: new Set(["6", "15"]), boost: 3000 },
      { actRe: AIR_ACT_RE, sections: new Set(["2", "19", "37"]), boost: 2900 },
      { actRe: DELHI_POLICE_ACT_RE, sections: new Set(["32", "29"]), boost: 2200 },
      { actRe: MV_ACT_RE, sections: new Set(["190", "110"]), boost: 1800 }
    ],
    actBoostRe: AIR_ACT_RE,
    globalKeywords: ["noise", "pollution", "environment", "nuisance", "municipal"]
  },
  {
    id: "cheque_bounce",
    triggers: [
      "cheque bounce", "cheque bounced", "check bounce", "check bounced",
      "bounced cheque", "bounced check", "dishonour", "dishonoured", "dishonor", "dishonored",
      "dishonour of cheque", "dishonor of check", "cheque dishonoured",
      "138 ni act", "section 138", "insufficient funds"
    ],
    branches: [
      ["dishonour", "cheque"],
      ["138", "cheque"],
      ["138", "negotiable"]
    ],
    phrases: [
      "dishonour of cheque for insufficiency",
      "dishonour of cheque",
      "insufficiency, etc., of funds"
    ],
    anchors: [
      { actRe: NI_ACT_RE, sections: new Set(["138"]), boost: 3200 },
      { actRe: NI_ACT_RE, sections: new Set(["139", "141", "142", "143A"]), boost: 2200 }
    ],
    actBoostRe: NI_ACT_RE,
    globalKeywords: ["cheque", "bank", "payment", "debt", "recovery"]
  },
  {
    id: "passport",
    triggers: [
      "passport", "police verification", "passport impounded",
      "passport renewal", "tatkal passport", "travel document"
    ],
    branches: [
      ["passport"],
      ["travel", "document"]
    ],
    phrases: [
      "passport or travel document for departure from india",
      "refusal of passports",
      "variation, impounding and revocation of passports",
      "applications for passports",
      "issue of passports"
    ],
    anchors: [
      { actRe: PASSPORT_ACT_RE, sections: new Set(["3", "5", "6", "10", "11", "12"]), boost: 2600 }
    ],
    actBoostRe: PASSPORT_ACT_RE,
    globalKeywords: ["passport", "visa", "foreign", "emigration"]
  },
  {
    id: "fir_police",
    triggers: [
      "fir", "zero fir", "e-fir", "efir", "police complaint",
      "police refusing fir", "register fir", "lodge fir", "cognizable offence", "police report", "thana"
    ],
    branches: [
      ["first", "information"],
      ["173", "police"],
      ["173", "cognizable"],
      ["cognizable", "information"]
    ],
    phrases: [
      "information in cognizable cases",
      "first information",
      "electronic communication",
      "information to the police"
    ],
    anchors: [
      { actRe: BNSS_ACT_RE, sections: new Set(["173", "174", "175", "176"]), boost: 2800 }
    ],
    actBoostRe: BNSS_ACT_RE,
    globalKeywords: ["fir", "police", "cognizable", "complaint", "crime"]
  },
  {
    id: "rti",
    triggers: [
      "rti", "right to information", "public authority", "pio", "cic",
      "file rti", "rti penalty", "rti deadline", "30 days rti", "information officer"
    ],
    branches: [
      ["right", "information"],
      ["information", "public", "authority"],
      ["public", "information", "officer"]
    ],
    phrases: [
      "right to information",
      "request for obtaining information",
      "disposal of request",
      "obligations of public authorities"
    ],
    anchors: [
      { actRe: RTI_ACT_RE, sections: new Set(["3", "4", "6", "7", "8", "18", "19", "20"]), boost: 2800 }
    ],
    actBoostRe: RTI_ACT_RE,
    globalKeywords: ["rti", "information", "transparency", "disclosure", "appeal"]
  },
  {
    id: "aadhaar_pan",
    triggers: [
      "aadhaar", "aadhar", "uidai", "aadhaar mandatory", "aadhaar link",
      "biometric", "pan card", "pan aadhaar"
    ],
    branches: [
      ["aadhaar"],
      ["uidai"],
      ["permanent", "account", "number"]
    ],
    phrases: [
      "aadhaar number",
      "biometric information",
      "permanent account number",
      "restriction on sharing information"
    ],
    anchors: [
      { actRe: AADHAAR_ACT_RE, sections: new Set(["3", "4", "7", "8", "29", "30", "33", "37"]), boost: 2600 },
      { actRe: ITX_ACT_RE, sections: new Set(["139AA", "139A"]), boost: 2200 }
    ],
    globalKeywords: ["aadhaar", "biometric", "kyc", "privacy", "tax"]
  },
  {
    id: "gst_tax",
    triggers: [
      "gst", "income tax", "tax refund", "tds", "gst refund", "tax evasion",
      "it return", "itr", "cgst", "igst", "gst invoice", "input tax credit"
    ],
    branches: [
      ["goods", "services", "tax"],
      ["income", "tax"],
      ["gst"],
      ["refund", "tax"]
    ],
    phrases: [
      "refund of tax",
      "goods and services tax",
      "input tax credit",
      "income-tax"
    ],
    anchors: [
      { actRe: CGST_ACT_RE, sections: new Set(["9", "16", "31", "54", "122", "132"]), boost: 2400 },
      { actRe: ITX_ACT_RE, sections: new Set(["139", "192", "194", "237", "276C"]), boost: 2200 }
    ],
    globalKeywords: ["gst", "tax", "income", "tds", "refund", "evasion", "assessment"]
  },
  {
    id: "ragging_education",
    triggers: [
      "ragging", "college fees", "school fees", "capitation fee", "ugc",
      "anti ragging", "student rights", "rte", "free education", "school admission", "hostel ragging"
    ],
    branches: [
      ["ragging"],
      ["university", "fees"],
      ["capitation", "fee"],
      ["free", "compulsory", "education"]
    ],
    phrases: [
      "ragging",
      "capitation fee",
      "free and compulsory education",
      "right of child to free and compulsory education"
    ],
    anchors: [
      { actRe: RTE_ACT_RE, sections: new Set(["3", "12", "13", "17"]), boost: 2400 },
      { actRe: UGC_ACT_RE, sections: new Set(["12", "12A", "22", "26"]), boost: 2200 }
    ],
    globalKeywords: ["ragging", "college", "university", "school", "education", "student", "fees", "tuition"]
  },
  {
    id: "copyright",
    triggers: ["copyright", "plagiarism", "piracy", "fair use", "fair dealing"],
    branches: [["copyright"], ["fair", "dealing"]],
    phrases: ["infringement of copyright", "meaning of copyright", "copyright"],
    anchors: [{ actRe: COPYRIGHT_ACT_RE, sections: new Set(["13", "14", "51", "52", "63"]), boost: 2600 }],
    actBoostRe: COPYRIGHT_ACT_RE,
    globalKeywords: ["copyright", "publication", "design"]
  },
  {
    id: "trademark",
    triggers: ["trademark", "trade mark", "logo copy", "brand copy", "counterfeit brand"],
    branches: [["trade", "mark"], ["trademark"]],
    phrases: ["infringement of registered trade marks", "trade mark"],
    anchors: [{ actRe: TRADEMARK_ACT_RE, sections: new Set(["28", "29", "103"]), boost: 2600 }],
    actBoostRe: TRADEMARK_ACT_RE,
    globalKeywords: ["trademark", "trade", "design"]
  },
  {
    id: "patent",
    triggers: ["patent", "invention rights", "patent infringement", "intellectual property"],
    branches: [["patent"]],
    phrases: ["rights of patentees", "inventions not patentable", "patent"],
    anchors: [{ actRe: PATENT_ACT_RE, sections: new Set(["3", "48", "104"]), boost: 2600 }],
    actBoostRe: PATENT_ACT_RE,
    globalKeywords: ["patent", "copyright", "trademark", "design"]
  },
  {
    id: "child_labour_pocso",
    triggers: [
      "child labour", "child labor", "pocso", "child abuse", "child marriage",
      "bal vivah", "bal mazdoori", "minor employment", "child sexual abuse"
    ],
    branches: [
      ["child", "labour"],
      ["child", "sexual"],
      ["child", "marriage"],
      ["employment", "children"]
    ],
    phrases: [
      "prohibition of employment of children",
      "penetrative sexual assault",
      "sexual assault",
      "child marriage"
    ],
    anchors: [
      { actRe: POCSO_ACT_RE, sections: new Set(["3", "4", "7", "8", "11", "12", "19"]), boost: 2600 },
      { actRe: CHILD_MARRIAGE_ACT_RE, sections: new Set(["3", "9", "10", "11"]), boost: 2400 },
      { actRe: CONSTI_ACT_RE, sections: new Set(["24"]), boost: 2600 },
      { actRe: JJ_ACT_RE, sections: new Set(["75", "79"]), boost: 2200 }
    ],
    globalKeywords: ["child", "labour", "juvenile", "minor", "marriage", "offence"]
  },
  {
    id: "animal_cruelty",
    triggers: [
      "animal cruelty", "stray dog", "feeding stray dogs", "dog bite",
      "pet rights", "beating dog", "cruelty to animals", "animal abuse", "poaching"
    ],
    branches: [
      ["cruelty", "animals"],
      ["treating", "animals", "cruelly"],
      ["wild", "animal"]
    ],
    phrases: [
      "treating animals cruelly",
      "prevention of cruelty to animals",
      "cruelty to animals"
    ],
    anchors: [
      { actRe: PCA_ANIMAL_ACT_RE, sections: new Set(["11", "3", "28", "38"]), boost: 2800 },
      { actRe: BNS_ACT_RE, sections: new Set(["325"]), boost: 2200 }
    ],
    actBoostRe: PCA_ANIMAL_ACT_RE,
    globalKeywords: ["animal", "cruelty", "wildlife", "cattle", "sanctuary"]
  },
  {
    id: "equality_discrimination",
    triggers: [
      "equality", "equal rights", "discrimination", "caste discrimination",
      "untouchability", "sc st act", "atrocity", "reservation", "gender discrimination"
    ],
    branches: [
      ["equality", "law"],
      ["prohibition", "discrimination"],
      ["untouchability"],
      ["equality", "opportunity"]
    ],
    phrases: [
      "equality before the law",
      "equality before law",
      "prohibition of discrimination",
      "abolition of untouchability",
      "equality of opportunity"
    ],
    anchors: [
      { actRe: CONSTI_ACT_RE, sections: new Set(["14"]), boost: 3200 },
      { actRe: CONSTI_ACT_RE, sections: new Set(["15", "16", "17"]), boost: 2800 }
    ],
    preferConstitution: true,
    globalKeywords: ["fundamental", "caste", "untouchability", "reservation", "atrocity"]
  },
  {
    id: "fundamental_rights",
    triggers: [
      "fundamental right", "fundamental rights", "constitutional right",
      "habeas corpus", "mandamus", "certiorari", "writ", "pil", "public interest litigation"
    ],
    branches: [
      ["fundamental", "rights"],
      ["habeas", "corpus"],
      ["enforcement", "rights"]
    ],
    phrases: [
      "fundamental rights",
      "remedies for enforcement of rights",
      "habeas corpus"
    ],
    anchors: [
      { actRe: CONSTI_ACT_RE, sections: new Set(["12", "13", "14", "19", "21", "32", "226"]), boost: 2800 }
    ],
    preferConstitution: true,
    globalKeywords: ["fundamental", "writ", "habeas", "mandamus", "certiorari", "pil"]
  },
  {
    id: "life_personal_liberty",
    triggers: [
      "life and personal liberty", "right to life", "personal liberty",
      "due process", "custodial death", "custodial torture", "police brutality",
      "illegal detention", "preventive detention"
    ],
    branches: [
      ["life", "personal", "liberty"],
      ["arrest", "detention"]
    ],
    phrases: [
      "protection of life and personal liberty",
      "life or personal liberty",
      "protection against arrest and detention"
    ],
    anchors: [
      { actRe: CONSTI_ACT_RE, sections: new Set(["21", "22", "20"]), boost: 2800 }
    ],
    preferConstitution: true,
    globalKeywords: ["fundamental", "detention", "arrest", "custody", "police"]
  },
  {
    id: "freedom_religion",
    triggers: [
      "freedom of religion", "religious freedom", "conversion",
      "minority rights", "secular", "temple entry", "waqf"
    ],
    branches: [
      ["freedom", "conscience", "religion"],
      ["minorities"],
      ["religion"]
    ],
    phrases: [
      "freedom of conscience",
      "practice and propagation of religion",
      "rights of minorities"
    ],
    anchors: [
      { actRe: CONSTI_ACT_RE, sections: new Set(["25", "26", "27", "28", "29", "30"]), boost: 2600 }
    ],
    preferConstitution: true,
    globalKeywords: ["religion", "minority", "temple", "waqf", "fundamental"]
  },
  {
    id: "traffic_challan_helmet",
    triggers: [
      "helmet", "seatbelt", "seat belt",
      "overspeeding", "speeding", "red light", "driving licence", "driving license",
      "triple riding", "no parking", "towing", "rc book", "puc"
    ],
    branches: [
      ["protective", "headgear"],
      ["driving", "licence"],
      ["183", "speed"],
      ["129", "motor"],
      ["177", "motor"]
    ],
    phrases: [
      "wearing of protective headgear",
      "necessity for driving licence",
      "driving at excessive speed"
    ],
    anchors: [
      { actRe: MV_ACT_RE, sections: new Set(["3", "129", "130", "177", "181", "183", "194B", "194D", "196"]), boost: 2600 }
    ],
    actBoostRe: MV_ACT_RE,
    globalKeywords: ["traffic", "challan", "helmet", "driving", "motor", "vehicle", "licence", "rto"]
  },
  {
    id: "police_search_seizure",
    triggers: [
      "house search", "search warrant", "police raid", "seizure",
      "panchnama", "frisking", "stop and search", "police entering house"
    ],
    branches: [
      ["search", "warrant"],
      ["103", "search"],
      ["185", "search"]
    ],
    phrases: [
      "search-warrant",
      "search by police officer",
      "persons in charge of closed place to allow search"
    ],
    anchors: [
      { actRe: BNSS_ACT_RE, sections: new Set(["96", "103", "105", "185"]), boost: 2600 }
    ],
    actBoostRe: BNSS_ACT_RE,
    globalKeywords: ["search", "warrant", "seizure", "police", "criminal"]
  },
  {
    id: "women_night_arrest",
    triggers: [
      "arrest woman at night", "woman arrested after sunset", "female police", "sunset arrest"
    ],
    branches: [
      ["woman", "sunset", "sunrise"],
      ["43", "arrest"]
    ],
    phrases: ["after sunset and before sunrise", "arrest how made"],
    anchors: [{ actRe: BNSS_ACT_RE, sections: new Set(["43"]), boost: 2800 }],
    actBoostRe: BNSS_ACT_RE,
    globalKeywords: ["arrest", "women", "police"]
  },
  {
    id: "forgery_breach_trust",
    triggers: [
      "forgery", "fake document", "forged signature", "breach of trust",
      "embezzlement", "misappropriation", "counterfeit", "fake currency", "nakli note"
    ],
    branches: [
      ["forgery"],
      ["criminal", "breach", "trust"],
      ["counterfeit"]
    ],
    phrases: ["forgery", "criminal breach of trust", "counterfeiting coin"],
    anchors: [{ actRe: BNS_ACT_RE, sections: new Set(["316", "336", "338", "340", "178"]), boost: 2600 }],
    actBoostRe: BNS_ACT_RE,
    globalKeywords: ["forgery", "fraud", "currency", "crime", "offence"]
  },
  {
    id: "assault_hurt_acid",
    triggers: [
      "assault", "beating", "slap", "grievous hurt", "acid attack",
      "marpeet", "maarpeet", "battery", "mob violence", "rioting", "unlawful assembly"
    ],
    branches: [
      ["voluntarily", "causing", "hurt"],
      ["grievous", "hurt"],
      ["acid", "attack"],
      ["rioting"]
    ],
    phrases: ["voluntarily causing hurt", "grievous hurt", "throwing acid", "rioting"],
    anchors: [{ actRe: BNS_ACT_RE, sections: new Set(["115", "117", "118", "124", "131", "189", "191"]), boost: 2600 }],
    actBoostRe: BNS_ACT_RE,
    globalKeywords: ["assault", "violence", "crime", "offence"]
  },
  {
    id: "criminal_intimidation",
    triggers: [
      "death threat", "threat", "threatening", "intimidation", "dhamki", "verbal abuse"
    ],
    branches: [["criminal", "intimidation"], ["351"]],
    phrases: ["criminal intimidation", "intentional insult with intent to provoke breach"],
    anchors: [{ actRe: BNS_ACT_RE, sections: new Set(["351", "352"]), boost: 2600 }],
    actBoostRe: BNS_ACT_RE,
    globalKeywords: ["crime", "offence", "harassment"]
  },
  {
    id: "suicide_mental_health",
    triggers: [
      "suicide", "abetment of suicide", "attempt to suicide", "mental health", "mental illness"
    ],
    branches: [["abetment", "suicide"], ["mental", "healthcare"], ["suicide"]],
    phrases: ["abetment of suicide", "presumption of severe stress in case of attempt to commit suicide"],
    anchors: [
      { actRe: BNS_ACT_RE, sections: new Set(["108"]), boost: 2600 },
      { actRe: MENTAL_ACT_RE, sections: new Set(["115", "18"]), boost: 2600 }
    ],
    globalKeywords: ["mental", "health", "abetment", "crime"]
  },
  {
    id: "drugs_narcotics",
    triggers: [
      "drugs", "ganja", "weed", "marijuana", "cannabis", "cocaine",
      "ndps", "narcotics", "charas", "mdma", "drug possession"
    ],
    branches: [["narcotic", "psychotropic"], ["cannabis"], ["psychotropic", "substance"]],
    phrases: ["narcotic drug or psychotropic substance", "cannabis plant"],
    anchors: [{ actRe: NDPS_ACT_RE, sections: new Set(["8", "20", "21", "22", "27"]), boost: 2600 }],
    actBoostRe: NDPS_ACT_RE,
    globalKeywords: ["drug", "narcotic", "offence", "crime"]
  },
  {
    id: "weapons_arms",
    triggers: [
      "gun", "gun licence", "gun license", "pistol", "firearm", "arms act", "weapon"
    ],
    branches: [["firearms", "ammunition"], ["arms", "licence"]],
    phrases: ["licence for acquisition and possession of firearms", "firearms or ammunition"],
    anchors: [{ actRe: ARMS_ACT_RE, sections: new Set(["3", "5", "13", "25", "27"]), boost: 2600 }],
    actBoostRe: ARMS_ACT_RE,
    globalKeywords: ["arms", "firearm", "licence", "explosive"]
  },
  {
    id: "gambling_betting",
    triggers: [
      "gambling", "betting", "satta", "online betting", "fantasy sports", "lottery", "casino", "matka", "juwa"
    ],
    branches: [["gambling"], ["betting"], ["lottery"], ["gaming"]],
    phrases: ["gambling", "lottery", "betting"],
    globalKeywords: ["gambling", "lottery", "crime"]
  },
  {
    id: "alcohol_liquor",
    triggers: [
      "alcohol", "liquor", "drinking age", "dry day", "public drinking", "bootlegging", "sharab"
    ],
    branches: [["liquor"], ["intoxicating", "drink"], ["alcohol"]],
    phrases: ["intoxicating drinks", "liquor", "prohibition"],
    globalKeywords: ["alcohol", "liquor", "excise", "prohibition"]
  },
  {
    id: "smoking_tobacco",
    triggers: [
      "smoking", "cigarette", "vape", "e-cigarette", "ecigarette", "tobacco", "gutka", "pan masala", "public smoking"
    ],
    branches: [["smoking", "public"], ["tobacco"], ["electronic", "cigarettes"]],
    phrases: ["prohibition of smoking in a public place", "tobacco products", "electronic cigarettes"],
    globalKeywords: ["smoking", "tobacco", "health", "prohibition"]
  },
  {
    id: "maternity_paternity",
    triggers: [
      "maternity leave", "pregnancy leave", "pregnant fired", "maternity benefit", "paternity leave", "creche"
    ],
    branches: [["maternity", "benefit"], ["dismissal", "pregnancy"]],
    phrases: ["maternity benefit", "dismissal during absence of pregnancy"],
    globalKeywords: ["maternity", "leave", "women", "employee", "wages"]
  },
  {
    id: "property_rera",
    triggers: [
      "builder", "builder delay", "builder delayed", "flat delay", "flat possession",
      "rera", "builder fraud", "possession delay", "apartment",
      "carpet area", "home buyer", "real estate", "sale deed", "stamp duty", "property registration"
    ],
    coTriggers: [
      ["builder", "flat"],
      ["builder", "delay"],
      ["builder", "possession"]
    ],
    branches: [["promoter", "allottee"], ["real", "estate"], ["18", "return", "amount"], ["transfer", "property"]],
    phrases: ["return of amount and compensation", "functions and duties of promoter", "rights and duties of allottees"],
    anchors: [
      { actRe: RERA_ACT_RE, sections: new Set(["11", "14", "18", "19", "31"]), boost: 3000 },
      { actRe: TPA_ACT_RE, sections: new Set(["54", "55"]), boost: 2200 }
    ],
    actBoostRe: RERA_ACT_RE,
    globalKeywords: ["rera", "builder", "apartment", "housing", "property", "stamp", "registration"]
  },
  {
    id: "inheritance_will",
    triggers: [
      "will", "inheritance", "ancestral property", "daughter right", "coparcener",
      "succession", "probate", "legal heir", "property share", "partition", "vasiyat"
    ],
    branches: [["succession"], ["coparcenary"], ["probate"], ["inheritance"]],
    phrases: ["devolution of interest in coparcenary property", "general rules of succession", "probate"],
    globalKeywords: ["inheritance", "succession", "will", "probate", "partition", "property"]
  },
  {
    id: "marriage_interfaith",
    triggers: [
      "marry", "marriage", "parents permission", "without parents",
      "court marriage", "interfaith marriage", "love marriage", "special marriage",
      "marriage registration", "bigamy", "second marriage", "legal age of marriage"
    ],
    coTriggers: [
      ["marry", "parent"],
      ["marry", "parents"],
      ["marriage", "permission"]
    ],
    branches: [["special", "marriage"], ["solemnization", "marriage"], ["hindu", "marriage"], ["bigamy"]],
    phrases: ["conditions relating to solemnization of special marriages", "conditions for a hindu marriage", "marrying again during lifetime"],
    anchors: [
      { actRe: SMA_ACT_RE, sections: new Set(["4", "5", "15"]), boost: 2800 },
      { actRe: HMA_ACT_RE, sections: new Set(["5", "7", "8", "17"]), boost: 2600 },
      { actRe: BNS_ACT_RE, sections: new Set(["82"]), boost: 2200 }
    ],
    actBoostRe: SMA_ACT_RE,
    globalKeywords: ["marriage", "registration", "divorce"]
  },
  {
    id: "child_custody_adoption",
    triggers: [
      "child custody", "custody", "guardianship", "visitation", "adoption", "surrogacy", "god lena"
    ],
    branches: [["custody", "children"], ["guardian", "minor"], ["adoption"], ["surrogacy"]],
    phrases: ["custody of children", "eligibility of prospective adoptive parents", "adoption"],
    anchors: [
      { actRe: HMA_ACT_RE, sections: new Set(["26"]), boost: 2400 },
      { actRe: JJ_ACT_RE, sections: new Set(["56", "57", "58"]), boost: 2400 }
    ],
    globalKeywords: ["custody", "adoption", "guardian", "guardianship", "surrogacy", "child"]
  },
  {
    id: "contract_bond",
    triggers: [
      "contract", "breach of contract",
      "non compete", "nda", "void agreement", "minor contract", "force majeure"
    ],
    branches: [["restraint", "trade"], ["void", "agreement"], ["breach", "contract"]],
    phrases: ["agreement in restraint of trade, void", "compensation for loss or damage caused by breach of contract", "what agreements are contracts"],
    anchors: [{ actRe: CONTRACT_ACT_RE, sections: new Set(["10", "11", "23", "27", "56", "73", "74"]), boost: 2600 }],
    actBoostRe: CONTRACT_ACT_RE,
    globalKeywords: ["contract", "compensation", "commercial", "employment"]
  },
  {
    id: "loan_recovery",
    triggers: [
      "recovery agent", "loan harassment", "emi default", "bank harassment",
      "npa", "sarfaesi", "foreclosure", "cibil", "debt recovery", "loan shark", "moneylender"
    ],
    branches: [["criminal", "intimidation"], ["enforcement", "security", "interest"], ["borrower", "default"], ["recovery", "debts"]],
    phrases: ["criminal intimidation", "enforcement of security interest", "non-performing asset", "recovery of debts"],
    anchors: [
      { actRe: BNS_ACT_RE, sections: new Set(["351", "352"]), boost: 3000 },
      { actRe: /securitisation and reconstruction/i, sections: new Set(["13", "14", "17"]), boost: 2800 },
      { actRe: BANKING_REG_ACT_RE, sections: new Set(["35A", "21"]), boost: 2600 }
    ],
    actBoostRe: /securitisation and reconstruction|bharatiya nyaya sanhita/i,
    globalKeywords: ["loan", "borrower", "lender", "bank", "debt", "recovery", "npa", "foreclosure", "moneylender"]
  },
  {
    id: "upi_digital_payment",
    triggers: [
      "upi", "wrong account", "upi transfer", "upi money", "upi fraud", "wrong upi",
      "digital payment", "electronic funds transfer", "neft", "imps", "chargeback"
    ],
    coTriggers: [
      ["upi", "account"],
      ["upi", "wrong"],
      ["upi", "money"],
      ["wrong", "account"]
    ],
    branches: [["payment", "settlement"], ["electronic", "funds", "transfer"], ["payment", "system"], ["unfair", "trade", "practice"]],
    phrases: ["payment and settlement systems", "electronic funds transfer", "payment system", "system participant"],
    anchors: [
      { actRe: PSS_ACT_RE, sections: new Set(["4", "18", "20", "23", "25", "26"]), boost: 3000 },
      { actRe: CONSUMER_ACT_RE, sections: new Set(["2", "35"]), boost: 2200 }
    ],
    actBoostRe: PSS_ACT_RE,
    globalKeywords: ["upi", "payment", "rbi", "bank", "transfer", "settlement", "ombudsman"]
  },
  {
    id: "bank_min_balance",
    triggers: [
      "minimum balance", "min balance", "bank penalty", "bank charge", "savings account",
      "unauthorised transaction", "unauthorized transaction", "bank account freeze", "frozen account",
      "atm failed", "kyc", "rbi ombudsman"
    ],
    coTriggers: [
      ["bank", "balance"],
      ["bank", "penalty"],
      ["bank", "charge"]
    ],
    branches: [["banking", "company"], ["banking", "regulation"], ["depositors"], ["deficiency", "service"]],
    phrases: ["banking company", "power of reserve bank to give directions", "interest of depositors", "banking regulation"],
    anchors: [
      { actRe: BANKING_REG_ACT_RE, sections: new Set(["21", "35A", "36", "45ZA"]), boost: 3000 },
      { actRe: CONSUMER_ACT_RE, sections: new Set(["2", "35"]), boost: 2200 }
    ],
    actBoostRe: BANKING_REG_ACT_RE,
    globalKeywords: ["bank", "rbi", "kyc", "savings", "balance", "depositor", "ombudsman"]
  },
  {
    id: "pmla_money_laundering",
    triggers: [
      "money laundering", "pmla", "hawala", "proceeds of crime"
    ],
    branches: [["money", "laundering"], ["proceeds", "crime"]],
    phrases: ["offence of money-laundering", "punishment for money-laundering"],
    anchors: [{ actRe: PMLA_ACT_RE, sections: new Set(["3", "4", "5"]), boost: 2600 }],
    actBoostRe: PMLA_ACT_RE,
    globalKeywords: ["laundering", "pmla", "crime", "attachment"]
  },
  {
    id: "insurance_claim",
    triggers: [
      "insurance claim", "claim rejected", "health insurance", "car insurance",
      "motor insurance", "third party insurance", "mediclaim", "irdai"
    ],
    branches: [["insurance", "policy"], ["third", "party", "risks"], ["insurer", "claim"]],
    phrases: ["necessity for insurance against third party risk", "policy of insurance"],
    anchors: [{ actRe: MV_ACT_RE, sections: new Set(["146", "147", "149"]), boost: 2200 }],
    globalKeywords: ["insurance", "policy", "policyholder", "irdai", "claim", "premium"]
  },
  {
    id: "sebi_stock_insolvency",
    triggers: [
      "insider trading", "stock scam", "share market fraud", "sebi", "demat",
      "mutual fund", "broker fraud", "ponzi", "chit fund", "insolvency", "bankruptcy"
    ],
    branches: [["insider", "trading"], ["securities", "fraudulent"], ["insolvency", "resolution"]],
    phrases: ["prohibition of manipulative and deceptive devices, insider trading", "corporate insolvency resolution process"],
    anchors: [
      { actRe: SEBI_ACT_RE, sections: new Set(["11", "12A", "15G", "15HA"]), boost: 2600 },
      { actRe: IBC_ACT_RE, sections: new Set(["7", "9", "14"]), boost: 2400 }
    ],
    globalKeywords: ["sebi", "insider", "securities", "shares", "stock", "insolvency", "bankruptcy", "broker"]
  },
  {
    id: "electricity_bill",
    triggers: [
      "electricity bill", "power cut", "electricity theft", "meter tampering",
      "disconnection", "bijli", "solar net metering"
    ],
    branches: [["theft", "electricity"], ["disconnection", "supply"], ["electricity", "meter"]],
    phrases: ["theft of electricity", "disconnection of supply in default of payment", "duty to supply on request"],
    anchors: [{ actRe: ELEC_ACT_RE, sections: new Set(["43", "56", "126", "135"]), boost: 2600 }],
    actBoostRe: ELEC_ACT_RE,
    globalKeywords: ["electricity", "meter", "tariff", "solar", "power"]
  },
  {
    id: "food_drug_safety",
    triggers: [
      "food poisoning", "adulteration", "expired food", "fssai", "stale food",
      "restaurant hygiene", "fake medicine", "spurious drug", "expiry date"
    ],
    branches: [["unsafe", "food"], ["adulterant"], ["food", "safety"], ["spurious", "drugs"]],
    phrases: ["punishment for unsafe food", "food safety", "spurious drugs", "adulterated"],
    anchors: [
      { actRe: FSSAI_ACT_RE, sections: new Set(["26", "50", "51", "59"]), boost: 2600 },
      { actRe: DRUGS_ACT_RE, sections: new Set(["17B", "27"]), boost: 2400 }
    ],
    globalKeywords: ["food", "fssai", "adulteration", "drug", "medicine", "restaurant", "health"]
  },
  {
    id: "medical_negligence",
    triggers: [
      "medical negligence", "doctor negligence", "hospital overcharging",
      "refused treatment", "emergency treatment", "organ donation", "abortion", "mtp"
    ],
    branches: [["medical", "termination", "pregnancy"], ["clinical", "establishments"], ["negligence", "medical"], ["human", "organs"]],
    phrases: ["medical termination of pregnancy", "causing death by negligence", "deficiency"],
    anchors: [{ actRe: BNS_ACT_RE, sections: new Set(["106"]), boost: 2200 }],
    globalKeywords: ["medical", "doctor", "hospital", "patient", "clinic", "abortion", "organ"]
  },
  {
    id: "environment_pollution",
    triggers: [
      "air pollution", "water pollution", "tree cutting", "deforestation",
      "factory smoke", "sewage", "waste dumping", "plastic ban", "ngt", "green tribunal", "stubble burning"
    ],
    branches: [["air", "pollution"], ["water", "pollution"], ["environmental", "pollutant"], ["hazardous", "substance"]],
    phrases: ["environmental pollutant", "prevention and control of air pollution", "prevention and control of water pollution"],
    anchors: [
      { actRe: ENV_ACT_RE, sections: new Set(["3", "6", "7", "15"]), boost: 2600 },
      { actRe: AIR_ACT_RE, sections: new Set(["21", "37"]), boost: 2400 },
      { actRe: WATER_ACT_RE, sections: new Set(["24", "43"]), boost: 2400 }
    ],
    globalKeywords: ["pollution", "environment", "water", "waste", "sewage", "forest", "emission", "effluent"]
  },
  {
    id: "elections_voting",
    triggers: [
      "voting", "voter id", "election", "evm", "model code of conduct",
      "booth capturing", "electoral roll", "election fraud"
    ],
    branches: [["electoral", "roll"], ["corrupt", "practices"], ["elections"]],
    phrases: ["superintendence, direction and control of elections", "adult suffrage", "corrupt practices"],
    anchors: [{ actRe: CONSTI_ACT_RE, sections: new Set(["324", "325", "326"]), boost: 2400 }],
    globalKeywords: ["election", "vote", "voter", "ballot", "candidate", "constituency"]
  },
  {
    id: "citizenship_fema_customs",
    triggers: [
      "citizenship", "oci", "overstay visa", "deportation", "foreigner",
      "fema", "forex", "customs", "airport customs", "gold smuggling"
    ],
    branches: [["citizenship"], ["overseas", "citizen"], ["foreign", "exchange"], ["customs", "duty"]],
    phrases: ["citizenship by birth", "overseas citizen of india", "dealing in foreign exchange"],
    anchors: [
      { actRe: FEMA_ACT_RE, sections: new Set(["3", "13"]), boost: 2400 },
      { actRe: CONSTI_ACT_RE, sections: new Set(["5", "6", "9", "11"]), boost: 2200 }
    ],
    globalKeywords: ["citizenship", "foreign", "foreigner", "visa", "fema", "forex", "customs", "smuggling"]
  },
  {
    id: "whistleblower_legal_aid",
    triggers: [
      "whistleblower", "whistle blower", "witness protection", "false evidence",
      "perjury", "contempt of court", "free legal aid", "lok adalat", "mediation", "arbitration"
    ],
    branches: [["whistle", "blowers"], ["false", "evidence"], ["legal", "aid"], ["arbitration"], ["contempt", "court"]],
    phrases: ["giving false evidence", "free legal aid", "arbitration agreement", "contempt of court"],
    anchors: [
      { actRe: BNS_ACT_RE, sections: new Set(["227", "229"]), boost: 2400 },
      { actRe: ARB_ACT_RE, sections: new Set(["7", "8", "34"]), boost: 2400 }
    ],
    globalKeywords: ["whistleblower", "witness", "perjury", "contempt", "arbitration", "mediation", "aid"]
  },
  {
    id: "transgender_disability_senior",
    triggers: [
      "transgender", "lgbtq", "disability", "disabled", "divyang",
      "wheelchair access", "senior citizen", "old age", "elderly abuse"
    ],
    branches: [["transgender", "person"], ["persons", "disabilities"], ["senior", "citizens"]],
    phrases: ["prohibition against discrimination", "right to equality and non-discrimination", "maintenance of parents and senior citizens"],
    anchors: [
      { actRe: TRANS_ACT_RE, sections: new Set(["3", "4", "18"]), boost: 2600 },
      { actRe: RPWD_ACT_RE, sections: new Set(["3", "40"]), boost: 2600 },
      { actRe: SENIOR_ACT_RE, sections: new Set(["4", "5", "23"]), boost: 2600 }
    ],
    globalKeywords: ["transgender", "disability", "senior", "elderly", "pension", "welfare"]
  },
  {
    id: "telecom_sim_internet",
    triggers: [
      "spam calls", "dnd", "sim swap", "call drop", "internet shutdown",
      "telecom", "trai", "mobile tower", "broadband"
    ],
    branches: [["telecommunication"], ["telecom", "regulatory"], ["interception"]],
    phrases: ["telecommunication", "interception", "telecom"],
    globalKeywords: ["telecom", "trai", "broadband", "internet", "spectrum", "interception"]
  },
  {
    id: "railway_airline_highway",
    triggers: [
      "train ticket", "railway", "without ticket", "chain pulling",
      "toll tax", "fastag"
    ],
    branches: [["railway", "passenger"], ["alarm", "chain"], ["national", "highway"]],
    phrases: ["travelling without proper pass or ticket", "needlessly interfering with means of communication"],
    globalKeywords: ["railway", "highway", "toll", "transport"]
  },
  {
    id: "flight_airline",
    triggers: [
      "flight", "airline", "airport", "flight cancelled", "flight cancel",
      "flight delay", "baggage lost", "boarding denied", "air ticket"
    ],
    coTriggers: [
      ["flight", "refund"],
      ["flight", "cancel"],
      ["airline", "refund"]
    ],
    branches: [["carriage", "air"], ["air", "carrier"], ["deficiency", "service"], ["unfair", "trade", "practice"], ["aircraft"]],
    phrases: ["carriage by air", "deficiency in service", "unfair trade practice", "liability of carrier", "consumer protection"],
    anchors: [
      { actRe: CARRIAGE_AIR_ACT_RE, sections: new Set(["3", "4", "4A", "5"]), boost: 3000 },
      { actRe: CONSUMER_ACT_RE, sections: new Set(["2", "35", "39"]), boost: 2800 },
      { actRe: VAYUYAN_ACT_RE, sections: new Set(["3", "5", "10"]), boost: 2400 }
    ],
    actBoostRe: CARRIAGE_AIR_ACT_RE,
    globalKeywords: ["flight", "airline", "airport", "aviation", "carriage", "refund", "consumer"]
  },
  {
    id: "evidence_recording",
    triggers: [
      "call recording", "voice recording", "whatsapp screenshot", "cctv",
      "electronic evidence", "65b", "section 63", "confession", "police confession", "dying declaration"
    ],
    branches: [["electronic", "record", "admissibility"], ["confession", "police"], ["63", "electronic"]],
    phrases: ["admissibility of electronic records", "confession to police officer", "electronic or digital record"],
    anchors: [{ actRe: BSA_ACT_RE, sections: new Set(["23", "26", "61", "63"]), boost: 2800 }],
    actBoostRe: BSA_ACT_RE,
    globalKeywords: ["evidence", "electronic", "confession", "witness", "trial"]
  },
  {
    id: "sedition_hate_speech",
    triggers: [
      "sedition", "124a", "hate speech", "communal", "religious insult",
      "blasphemy", "295a", "fake news", "uapa", "terrorism"
    ],
    branches: [["sovereignty", "unity", "integrity"], ["promoting", "enmity"], ["religious", "feelings"], ["152"], ["196"], ["299"]],
    phrases: ["act endangering sovereignty, unity and integrity of india", "promoting enmity between different groups", "deliberate and malicious acts"],
    anchors: [{ actRe: BNS_ACT_RE, sections: new Set(["152", "196", "197", "299", "353"]), boost: 2800 }],
    actBoostRe: BNS_ACT_RE,
    globalKeywords: ["sedition", "crime", "religion", "publication", "offence"]
  },
  {
    id: "municipal_public_nuisance",
    triggers: [
      "garbage", "sewage overflow", "illegal construction", "demolition",
      "bulldozer", "building permit", "municipal", "panchayat", "ration card", "pds"
    ],
    branches: [["public", "nuisance"], ["unauthorised", "construction"], ["food", "security"], ["panchayat"]],
    phrases: ["public nuisance", "national food security", "gram sabha"],
    anchors: [{ actRe: BNS_ACT_RE, sections: new Set(["270"]), boost: 2200 }],
    globalKeywords: ["nuisance", "municipal", "municipality", "demolition", "panchayat", "ration", "sanitation"]
  },
  {
    id: "phone_privacy",
    triggers: [
      "check phone", "check my phone", "phone check", "unlock phone", "whatsapp", "phone search"
    ],
    coTriggers: [
      ["phone", "police"],
      ["mobile", "police"],
      ["whatsapp", "police"],
      ["phone", "check"]
    ],
    branches: [
      ["privacy", "violation"],
      ["personal", "data"],
      ["summons", "produce", "document"],
      ["search", "seizure", "audio"],
      ["personal", "liberty"]
    ],
    phrases: [
      "punishment for violation of privacy",
      "summons to produce document or other thing",
      "recording of search and seizure",
      "protection of life and personal liberty",
      "personal data"
    ],
    anchors: [
      { actRe: IT_ACT_RE, sections: new Set(["66E", "69", "72"]), boost: 3000 },
      { actRe: BNSS_ACT_RE, sections: new Set(["94", "105", "185"]), boost: 2800 },
      { actRe: DPDP_ACT_RE, sections: new Set(["4", "6", "7"]), boost: 2600 },
      { actRe: CONSTI_ACT_RE, sections: new Set(["21"]), boost: 3000 }
    ],
    actBoostRe: IT_ACT_RE,
    preferConstitution: true,
    globalKeywords: ["privacy", "phone", "police", "search", "seizure", "data", "liberty"]
  },
  {
    id: "traffic_keys_challan",
    triggers: [
      "bike keys", "vehicle keys", "car keys", "keys", "challan", "traffic challan", "traffic police"
    ],
    coTriggers: [
      ["traffic", "police"],
      ["bike", "key"],
      ["bike", "keys"],
      ["vehicle", "key"],
      ["vehicle", "keys"],
      ["challan", "proof"]
    ],
    branches: [
      ["produce", "licence", "certificate"],
      ["power", "detain", "vehicles"],
      ["power", "impound", "document"],
      ["composition", "certain", "offences"],
      ["general", "provision", "punishment", "offences"]
    ],
    phrases: [
      "duty to produce licence and certificate of registration",
      "power to detain vehicles",
      "power of police officer to impound document",
      "composition of certain offences",
      "general provision for punishment of offences"
    ],
    anchors: [
      { actRe: MV_ACT_RE, sections: new Set(["130", "206", "207", "200", "177", "183"]), boost: 3200 }
    ],
    actBoostRe: MV_ACT_RE,
    globalKeywords: ["traffic", "challan", "police", "vehicle", "licence", "impound", "detain"]
  },
  {
    id: "college_marksheet",
    triggers: [
      "marksheet", "mark sheet", "original certificate", "original marksheet", "original documents"
    ],
    coTriggers: [
      ["college", "original"],
      ["college", "marksheet"],
      ["college", "certificate"],
      ["university", "certificate"]
    ],
    branches: [
      ["university", "grants", "commission"],
      ["unfair", "trade", "practice"],
      ["deficiency", "service"],
      ["higher", "education", "fees"]
    ],
    phrases: [
      "university grants commission",
      "unfair trade practice",
      "deficiency in service",
      "prohibition of capitation"
    ],
    anchors: [
      { actRe: UGC_ACT_RE, sections: new Set(["12", "12A", "26"]), boost: 3000 },
      { actRe: CONSUMER_ACT_RE, sections: new Set(["2", "35"]), boost: 2800 }
    ],
    actBoostRe: UGC_ACT_RE,
    globalKeywords: ["college", "university", "ugc", "marksheet", "certificate", "student", "consumer"]
  },
  {
    id: "hospital_body",
    triggers: [
      "dead body", "hospital bill", "detain body", "hospital detaining"
    ],
    coTriggers: [
      ["hospital", "body"],
      ["hospital", "dead"],
      ["hospital", "bill"]
    ],
    branches: [
      ["clinical", "establishment"],
      ["deficiency", "service"],
      ["wrongful", "restraint"],
      ["hospital", "patient"]
    ],
    phrases: [
      "clinical establishment",
      "minimum standards",
      "deficiency in service",
      "wrongful restraint"
    ],
    anchors: [
      { actRe: CLINICAL_EST_ACT_RE, sections: new Set(["12", "40", "41"]), boost: 3000 },
      { actRe: CONSUMER_ACT_RE, sections: new Set(["2", "35"]), boost: 2800 }
    ],
    actBoostRe: CLINICAL_EST_ACT_RE,
    globalKeywords: ["hospital", "clinical", "medical", "patient", "bill", "consumer"]
  },
  {
    id: "record_police",
    triggers: [
      "record police", "film police", "video police", "filming police", "recording police"
    ],
    coTriggers: [
      ["record", "police"],
      ["film", "police"],
      ["video", "police"]
    ],
    branches: [
      ["right", "information"],
      ["freedom", "speech", "expression"],
      ["duties", "police", "officers"],
      ["public", "authority", "records"]
    ],
    phrases: [
      "right to information",
      "freedom of speech and expression",
      "duties of police officers",
      "public authority"
    ],
    anchors: [
      { actRe: RTI_ACT_RE, sections: new Set(["3", "4", "6"]), boost: 3000 },
      { actRe: CONSTI_ACT_RE, sections: new Set(["19", "21"]), boost: 3000 },
      { actRe: POLICE_ACT_RE, sections: new Set(["23", "29", "59", "60"]), boost: 2600 }
    ],
    actBoostRe: RTI_ACT_RE,
    preferConstitution: true,
    globalKeywords: ["police", "record", "video", "rti", "speech", "information", "public"]
  },
  {
    id: "school_books",
    triggers: [
      "school books", "school uniform", "school fee", "school fees", "buy books"
    ],
    coTriggers: [
      ["school", "book"],
      ["school", "books"],
      ["school", "uniform"],
      ["school", "shop"]
    ],
    branches: [
      ["capitation", "fee"],
      ["unfair", "trade", "practice"],
      ["elementary", "education"],
      ["restrictive", "trade", "practice"]
    ],
    phrases: [
      "no capitation fee",
      "unfair trade practice",
      "restrictive trade practice",
      "free and compulsory education"
    ],
    anchors: [
      { actRe: RTE_ACT_RE, sections: new Set(["13", "12", "3"]), boost: 3000 },
      { actRe: CONSUMER_ACT_RE, sections: new Set(["2", "35"]), boost: 2800 }
    ],
    actBoostRe: RTE_ACT_RE,
    globalKeywords: ["school", "books", "uniform", "fee", "education", "rte", "consumer"]
  },
  {
    id: "landlord_entry",
    triggers: [
      "landlord enter", "landlord entering", "enter flat", "enter without permission"
    ],
    coTriggers: [
      ["landlord", "enter"],
      ["landlord", "permission"],
      ["flat", "permission"],
      ["owner", "enter"]
    ],
    branches: [
      ["criminal", "trespass"],
      ["house", "trespass"],
      ["quiet", "enjoyment"],
      ["landlord", "tenant"]
    ],
    phrases: [
      "criminal trespass and house-trespass",
      "criminal trespass",
      "house-trespass",
      "rights and liabilities of lessor and lessee"
    ],
    anchors: [
      { actRe: BNS_ACT_RE, sections: new Set(["329", "330", "331"]), boost: 3400 },
      { actRe: TPA_ACT_RE, sections: new Set(["108"]), boost: 2800 },
      { actRe: DRC_ACT_RE, sections: new Set(["45", "14"]), boost: 2200 }
    ],
    actBoostRe: BNS_ACT_RE,
    globalKeywords: ["landlord", "tenant", "trespass", "flat", "privacy", "rent"]
  },
  {
    id: "false_498a",
    triggers: [
      "498a", "false 498a", "dowry harassment", "false dowry", "section 498a"
    ],
    branches: [
      ["husband", "relative", "cruelty"],
      ["when", "police", "may", "arrest", "without", "warrant"],
      ["direction", "grant", "bail", "person", "apprehending", "arrest"],
      ["85", "cruelty"]
    ],
    phrases: [
      "husband or relative of husband of a woman subjecting her to cruelty",
      "when police may arrest without warrant",
      "direction for grant of bail to person apprehending arrest"
    ],
    anchors: [
      { actRe: BNS_ACT_RE, sections: new Set(["85", "86"]), boost: 3400 },
      { actRe: BNSS_ACT_RE, sections: new Set(["35", "482"]), boost: 3200 }
    ],
    actBoostRe: BNS_ACT_RE,
    globalKeywords: ["498a", "cruelty", "dowry", "arrest", "bail", "anticipatory"]
  },
  {
    id: "notice_period_bond",
    triggers: [
      "notice period", "employment bond", "service bond", "resign", "resignation", "3 months notice"
    ],
    coTriggers: [
      ["notice", "period"],
      ["employer", "notice"],
      ["employer", "bond"],
      ["resign", "bond"]
    ],
    branches: [
      ["restraint", "trade", "void"],
      ["compensation", "breach", "contract", "penalty"],
      ["time", "limit", "payment", "wages"]
    ],
    phrases: [
      "agreement in restraint of trade, void",
      "compensation for breach of contract where penalty stipulated for",
      "time limit for payment of wages"
    ],
    anchors: [
      { actRe: CONTRACT_ACT_RE, sections: new Set(["27", "74", "73"]), boost: 3400 },
      { actRe: WAGES_ACT_RE, sections: new Set(["17"]), boost: 2800 }
    ],
    actBoostRe: CONTRACT_ACT_RE,
    globalKeywords: ["notice", "bond", "contract", "resign", "employer", "wages", "restraint"]
  },
  {
    id: "pepper_spray",
    triggers: [
      "pepper spray", "self defence spray", "self defense spray"
    ],
    branches: [
      ["arms", "ammunition", "licence"],
      ["private", "defence", "body"],
      ["licence", "acquisition", "possession", "firearms"]
    ],
    phrases: [
      "licence for acquisition and possession of firearms",
      "right of private defence",
      "things done in private defence"
    ],
    anchors: [
      { actRe: ARMS_ACT_RE, sections: new Set(["2", "3", "4"]), boost: 3400 },
      { actRe: BNS_ACT_RE, sections: new Set(["34", "35", "36", "37", "38"]), boost: 3000 }
    ],
    actBoostRe: ARMS_ACT_RE,
    globalKeywords: ["arms", "weapon", "licence", "defence", "self"]
  },
  {
    id: "society_bachelor",
    triggers: [
      "bachelor", "bachelors", "society flat", "housing society", "rwa", "society ban"
    ],
    coTriggers: [
      ["bachelor", "society"],
      ["bachelor", "flat"],
      ["society", "tenant"]
    ],
    branches: [
      ["prohibition", "discrimination"],
      ["freedom", "reside", "settle"],
      ["transfer", "property", "lease"],
      ["co-operative", "societies"]
    ],
    phrases: [
      "prohibition of discrimination on grounds of religion",
      "reside and settle in any part of the territory of india",
      "rights and liabilities of lessor and lessee",
      "co-operative societies"
    ],
    anchors: [
      { actRe: CONSTI_ACT_RE, sections: new Set(["15", "19", "21"]), boost: 3200 },
      { actRe: TPA_ACT_RE, sections: new Set(["10", "105", "108"]), boost: 2800 },
      { actRe: COOP_ACT_RE, sections: new Set(["4", "25", "43"]), boost: 2600 }
    ],
    actBoostRe: TPA_ACT_RE,
    preferConstitution: true,
    globalKeywords: ["society", "bachelor", "tenant", "housing", "discrimination", "property", "cooperative"]
  }
];

const QUERY_STEM_OVERRIDES = {
  bounced: "bounce", bouncing: "bounce",
  delayed: "delay", delaying: "delay",
  harassing: "harass", harassed: "harass",
  refusing: "refuse", refused: "refuse",
  charging: "charge", charged: "charge",
  beating: "beat", beaten: "beat",
  playing: "play", played: "play",
  snatched: "snatch", snatching: "snatch",
  cancelled: "cancel", canceled: "cancel", cancelling: "cancel", canceling: "cancel",
  forcing: "force", forced: "force",
  asking: "ask", asked: "ask",
  taking: "take", took: "take", taken: "take",
  giving: "give", given: "give", gave: "give",
  returning: "return", returned: "return",
  paying: "pay", paid: "pay",
  filing: "file", filed: "file",
  checking: "check", checked: "check",
  blackmailing: "blackmail", blackmailed: "blackmail",
  recording: "record", recorded: "record",
  filming: "film", filmed: "film",
  entering: "enter", entered: "enter",
  marrying: "marry", married: "marry",
  resigning: "resign", resigned: "resign",
  stopping: "stop", stopped: "stop",
  sending: "send", sent: "send",
  feeding: "feed", fed: "feed",
  biting: "bite", bitten: "bite",
  buying: "buy", bought: "buy",
  selling: "sell", sold: "sell",
  dishonoured: "dishonour", dishonored: "dishonour",
  books: "book", keys: "key", photos: "photo", parents: "parent",
  bachelors: "bachelor", agents: "agent", officers: "officer",
  neighbours: "neighbour", neighbors: "neighbour",
  dogs: "dog", fees: "fee", wages: "wage", charges: "charge"
};

function stemQueryToken(tok) {
  const w = String(tok || "").toLowerCase();
  if (w.length < 3) return w;
  if (Object.prototype.hasOwnProperty.call(QUERY_STEM_OVERRIDES, w)) {
    return QUERY_STEM_OVERRIDES[w];
  }
  if (w.length >= 6 && w.endsWith("ing")) {
    const base = w.slice(0, -3);
    if (base.length >= 3 && base[base.length - 1] === base[base.length - 2] && !/[lsz]$/.test(base)) {
      return base.slice(0, -1);
    }
    return base;
  }
  if (w.length >= 5 && w.endsWith("ied")) return w.slice(0, -3) + "y";
  if (w.length >= 5 && w.endsWith("ies")) return w.slice(0, -3) + "y";
  if (w.length >= 5 && w.endsWith("ed") && !w.endsWith("eed")) {
    const base = w.slice(0, -2);
    if (base.length >= 3 && base[base.length - 1] === base[base.length - 2] && !/[lsz]$/.test(base)) {
      return base.slice(0, -1);
    }
    return base;
  }
  if (w.length >= 5 && w.endsWith("es") && /(?:shes|ches|xes|zes|sses)$/.test(w)) {
    return w.slice(0, -2);
  }
  if (w.length >= 4 && w.endsWith("s") && !/(?:ss|us|is|ous)$/.test(w)) {
    return w.slice(0, -1);
  }
  return w;
}

// Precompute O(1) n-gram trigger Map & co-occurrence triggers once at worker startup
const CONCEPT_TRIGGER_MAP = new Map();
const CONCEPT_COTRIGGERS = [];
let MAX_CONCEPT_TRIGGER_WORDS = 1;
for (let i = 0; i < LEGAL_CONCEPT_EXPANSIONS.length; i++) {
  const c = LEGAL_CONCEPT_EXPANSIONS[i];
  const registerTrigger = (rawTr) => {
    const cleanTr = String(rawTr || "")
      .toLowerCase()
      .replace(/[^\w\s]/g, " ")
      .replace(/_/g, " ")
      .replace(/\s+/g, " ")
      .trim();
    if (!cleanTr) return;
    const words = cleanTr.split(" ");
    if (words.length > MAX_CONCEPT_TRIGGER_WORDS) MAX_CONCEPT_TRIGGER_WORDS = words.length;
    const addKey = (key, wArr) => {
      let list = CONCEPT_TRIGGER_MAP.get(key);
      if (!list) {
        list = [];
        CONCEPT_TRIGGER_MAP.set(key, list);
      }
      for (let x = 0; x < list.length; x++) {
        if (list[x].concept === c) return;
      }
      list.push({ concept: c, words: wArr });
    };
    addKey(cleanTr, words);
    const stemmedWords = words.map(stemQueryToken);
    const stemmedKey = stemmedWords.join(" ");
    if (stemmedKey !== cleanTr) addKey(stemmedKey, stemmedWords);
  };
  for (let t = 0; t < c.triggers.length; t++) {
    registerTrigger(c.triggers[t]);
  }
  if (Array.isArray(c.coTriggers)) {
    for (let k = 0; k < c.coTriggers.length; k++) {
      const pair = c.coTriggers[k].map(w => stemQueryToken(String(w || "").toLowerCase()));
      if (pair.length >= 2) {
        CONCEPT_COTRIGGERS.push({ concept: c, words: pair });
      }
    }
  }
}

function normalizeLegalQuery(rawQuery) {
  let q = String(rawQuery || "").toLowerCase();
  if (!q.trim()) return "";
  // Normalize smart quotes, slashes, hyphens, and stray punctuation into clean spaces
  q = q
    .replace(/[\u2018\u2019']/g, "'")
    .replace(/\bcheck[\s\-]?bounced?\b/g, "cheque bounce")
    .replace(/\bself[\s\-]defen[cs]e\b/g, "self defence")
    .replace(/\be[\s\-]fir\b/g, "efir")
    .replace(/\bpre[\s\-]arrest\b/g, "pre arrest")
    .replace(/\bhit\s*&\s*run\b/g, "hit and run")
    .replace(/[^\w\s]/g, " ")
    .replace(/_/g, " ")
    .replace(/\s+/g, " ")
    .trim();

  if (!q) return "";
  const hasBankingContext = BANKING_CHEQUE_CONTEXT_RE.test(q);
  const parts = q.split(" ");
  const out = new Array(parts.length);
  for (let i = 0; i < parts.length; i++) {
    const w = parts[i];
    if (hasBankingContext && (w === "check" || w === "checks")) {
      out[i] = w === "checks" ? "cheques" : "cheque";
    } else if (Object.prototype.hasOwnProperty.call(US_TO_UK_SPELLING, w)) {
      out[i] = US_TO_UK_SPELLING[w];
    } else {
      out[i] = w;
    }
  }
  return out.join(" ").replace(/\s+/g, " ").trim();
}

function tokenizeCleanQuery(str) {
  return String(str || "")
    .toLowerCase()
    .replace(/[^\w\s]/g, " ")
    .replace(/_/g, " ")
    .split(/\s+/)
    .filter(Boolean);
}

function stripQueryStopwords(tokens) {
  const kept = [];
  for (let i = 0; i < tokens.length; i++) {
    const t = tokens[i];
    if (t.length >= 2 && !QUERY_STOPWORDS.has(t)) kept.push(t);
  }
  return kept.length ? kept : tokens.filter(t => t.length >= 2);
}

function expandLegalQuery(rawQuery) {
  const raw = String(rawQuery || "").trim();
  const rawLower = raw.toLowerCase();
  const normalized = normalizeLegalQuery(raw);
  const originalTokens = tokenizeCleanQuery(rawLower);
  const normalizedTokens = normalized ? normalized.split(" ").filter(Boolean) : [];
  const stemmedTokens = normalizedTokens.map(stemQueryToken);
  const contentNormTokens = stripQueryStopwords(normalizedTokens);
  const contentStemTokens = stripQueryStopwords(stemmedTokens);
  const contentOrigTokens = stripQueryStopwords(originalTokens);

  const branches = [];
  const branchKinds = []; // "direct" | "fallback" | "concept" | "concept_qualified"
  const branchSeen = new Set();
  const addBranch = (toks, kind) => {
    const clean = [];
    for (let i = 0; i < toks.length; i++) {
      const t = String(toks[i] || "").trim().toLowerCase();
      if (t.length >= 2 && clean.indexOf(t) === -1) clean.push(t);
    }
    if (!clean.length) return;
    const key = clean.join(" ");
    if (branchSeen.has(key)) return;
    branchSeen.add(key);
    branches.push(clean);
    branchKinds.push(kind);
  };

  const phrases = [];
  const phraseSeen = new Set();
  const addPhrase = (p) => {
    const s = String(p || "").trim().toLowerCase();
    if (s.length >= 3 && !phraseSeen.has(s)) {
      phraseSeen.add(s);
      phrases.push(s);
    }
  };

  const matchedConcepts = [];
  const anchors = [];
  const actBoostRes = [];
  const globalKeywords = [];
  const gkSeen = new Set();
  const addGlobalKw = (k) => {
    const s = String(k || "").trim().toLowerCase();
    if (s.length >= 2 && !gkSeen.has(s)) {
      gkSeen.add(s);
      globalKeywords.push(s);
    }
  };

  let preferConstitution = CONSTITUTIONAL_QUERY_RE.test(normalized) || CONSTITUTIONAL_QUERY_RE.test(rawLower);
  const matchedTriggerWords = new Set();

  if (normalized) {
    // 1) O(1) n-gram Map lookup across normalized + stemmed + original tokens
    const bestByConcept = new Map();
    const scanTokenList = (tokArr) => {
      const tLen = tokArr.length;
      const maxSpan = Math.min(tLen, MAX_CONCEPT_TRIGGER_WORDS);
      for (let i = 0; i < tLen; i++) {
        let phrase = tokArr[i];
        for (let span = 1; span <= maxSpan && i + span <= tLen; span++) {
          if (span > 1) phrase += " " + tokArr[i + span - 1];
          const entries = CONCEPT_TRIGGER_MAP.get(phrase);
          if (entries) {
            for (let e = 0; e < entries.length; e++) {
              const ent = entries[e];
              const prev = bestByConcept.get(ent.concept);
              if (!prev || ent.words.length > prev.words.length) {
                bestByConcept.set(ent.concept, ent);
              }
            }
          }
        }
      }
    };

    scanTokenList(normalizedTokens);
    if (stemmedTokens.length && stemmedTokens.join(" ") !== normalized) {
      scanTokenList(stemmedTokens);
    }
    if (originalTokens.length && originalTokens.join(" ") !== normalized) {
      scanTokenList(originalTokens);
    }

    // 1b) Bag-of-words co-occurrence triggers (matches non-adjacent query words like "builder delayed my flat possession")
    const tokBag = new Set();
    for (let i = 0; i < normalizedTokens.length; i++) {
      tokBag.add(normalizedTokens[i]);
      tokBag.add(stemmedTokens[i]);
    }
    for (let i = 0; i < originalTokens.length; i++) {
      tokBag.add(originalTokens[i]);
      tokBag.add(stemQueryToken(originalTokens[i]));
    }
    for (let k = 0; k < CONCEPT_COTRIGGERS.length; k++) {
      const ct = CONCEPT_COTRIGGERS[k];
      let allPresent = true;
      for (let w = 0; w < ct.words.length; w++) {
        if (!tokBag.has(ct.words[w])) {
          allPresent = false;
          break;
        }
      }
      if (allPresent) {
        const prev = bestByConcept.get(ct.concept);
        if (!prev || ct.words.length >= prev.words.length) {
          bestByConcept.set(ct.concept, { concept: ct.concept, words: ct.words });
        }
      }
    }

    const conceptsHit = Array.from(bestByConcept.values());
    if (conceptsHit.length > 1) {
      // Longest (most specific) phrase/co-trigger first (e.g. "landlord"+"enter" before "landlord")
      conceptsHit.sort((a, b) => b.words.length - a.words.length);
    }
    for (let h = 0; h < conceptsHit.length; h++) {
      const wArr = conceptsHit[h].words;
      for (let w = 0; w < wArr.length; w++) {
        matchedTriggerWords.add(wArr[w]);
        matchedTriggerWords.add(stemQueryToken(wArr[w]));
      }
    }

    // Determine leftover qualifier words user typed outside matched concept triggers
    const leftoverTokens = [];
    for (let i = 0; i < contentNormTokens.length; i++) {
      const tok = contentNormTokens[i];
      if (!matchedTriggerWords.has(tok) && !matchedTriggerWords.has(stemQueryToken(tok))) {
        leftoverTokens.push(tok);
      }
    }

    // Emit concept branches first: ALWAYS include bare concept.branches[b] so leftover conversational words NEVER poison AND matching (SW-BUG-1)
    for (let h = 0; h < conceptsHit.length && h < 4; h++) {
      const concept = conceptsHit[h].concept;
      matchedConcepts.push(concept.id);
      if (concept.preferConstitution) preferConstitution = true;
      if (concept.actBoostRe) actBoostRes.push(concept.actBoostRe);
      if (concept.anchors) {
        for (let a = 0; a < concept.anchors.length; a++) anchors.push(concept.anchors[a]);
      }
      if (concept.phrases) {
        for (let p = 0; p < concept.phrases.length; p++) addPhrase(concept.phrases[p]);
      }
      if (concept.globalKeywords) {
        for (let g = 0; g < concept.globalKeywords.length; g++) addGlobalKw(concept.globalKeywords[g]);
      }
      for (let b = 0; b < concept.branches.length; b++) {
        if (leftoverTokens.length > 0 && leftoverTokens.length <= 2) {
          addBranch(leftoverTokens.concat(concept.branches[b]), "concept_qualified");
        }
        addBranch(concept.branches[b], "concept");
      }
    }

    // 2) Add normalized query branch + stemmed & original spelling fallback branches
    if (contentNormTokens.length) {
      addBranch(contentNormTokens, "direct");
    } else if (normalizedTokens.length) {
      addBranch(normalizedTokens, "direct");
    }
    if (contentStemTokens.length && contentStemTokens.join(" ") !== contentNormTokens.join(" ")) {
      addBranch(contentStemTokens, "fallback");
    }
    if (contentOrigTokens.length && contentOrigTokens.join(" ") !== contentNormTokens.join(" ")) {
      addBranch(contentOrigTokens, "fallback");
    } else if (originalTokens.length && originalTokens.join(" ") !== normalizedTokens.join(" ")) {
      addBranch(originalTokens, "fallback");
    }

    // Add full normalized query as a phrase candidate when >= 2 words
    if (normalizedTokens.length >= 2) {
      addPhrase(normalized);
    }
    if (contentNormTokens.length >= 2) {
      addPhrase(contentNormTokens.join(" "));
    }
  }

  for (let i = 0; i < contentNormTokens.length; i++) addGlobalKw(contentNormTokens[i]);
  for (let i = 0; i < contentStemTokens.length; i++) addGlobalKw(contentStemTokens[i]);
  for (let i = 0; i < contentOrigTokens.length; i++) addGlobalKw(contentOrigTokens[i]);

  return {
    raw,
    normalized,
    originalTokens,
    normalizedTokens,
    stemmedTokens,
    contentTokens: contentNormTokens,
    contentStemTokens,
    branches,
    branchKinds,
    phrases,
    anchors,
    actBoostRes,
    matchedConcepts,
    preferConstitution,
    globalKeywords,
    isMilitaryQuery: USER_MILITARY_QUERY_RE.test(normalized) || USER_MILITARY_QUERY_RE.test(rawLower)
  };
}

function isFlagshipCitizenAct(actTitle, slug) {
  if (slug === "constitution") return true;
  if (!actTitle) return false;
  if (FLAGSHIP_ACT_EXCLUDE_RE.test(actTitle)) return false;
  return FLAGSHIP_CITIZEN_ACT_RE.test(actTitle);
}

function isIllustrationText(text) {
  if (!text) return false;
  return ILLUSTRATION_WORD_RE.test(text) || ILLUSTRATION_PARTY_RE.test(text);
}

function computeSectionHeadingEnd(text) {
  const s = String(text || "");
  if (!s) return 0;
  // Find first em-dash / statutory heading delimiter within first 160 chars
  const scan = s.length > 170 ? s.slice(0, 170) : s;
  const m = scan.match(/\.\s*(?:[—–―]|--|-)\s*/);
  if (m && m.index >= 4 && m.index <= 155) {
    return m.index + m[0].length;
  }
  const dashIdx = scan.indexOf("—");
  if (dashIdx >= 4 && dashIdx <= 120) return dashIdx;
  const dotIdx = scan.indexOf(".");
  if (dotIdx >= 10 && dotIdx <= 95) return dotIdx;
  return Math.min(85, s.length);
}


// ============================================================================
// WORKER RUNTIME STATE
// ============================================================================
const STATE = {
  manifest: null,
  jurisdictions: [],
  jurisMap: new Map(),
  shardMetaMap: new Map(),
  baseUrl: "",
  version: "v2",
  shardCache: new Map(),        // LRU Map<slug, hydratedShard>
  inFlightLoads: new Map(),     // Map<slug, Promise<{ shard, source }>>
  globalIndex: null,
  globalIndexPromise: null,
  idbPromise: null,
  idbDisabled: false
};

function computeManifestVersion(manifest) {
  if (!manifest) return "v2";
  if (manifest.version) return String(manifest.version);
  const shards = manifest.shards || [];
  let hash = 2166136261;
  const sig = `${manifest.total_binding || 0}|${manifest.total_all || 0}|${shards.length}|` +
    shards.map(s => `${s.slug}:${s.norms || 0}:${s.bytes_gz || 0}`).join(",");
  for (let i = 0; i < sig.length; i++) {
    hash ^= sig.charCodeAt(i);
    hash = Math.imul(hash, 16777619) >>> 0;
  }
  return "v2-" + hash.toString(16).padStart(8, "0");
}

function setState(patch) {
  if (patch.manifest !== undefined) {
    STATE.manifest = patch.manifest;
    STATE.shardMetaMap.clear();
    const shards = (patch.manifest && patch.manifest.shards) || [];
    for (let i = 0; i < shards.length; i++) {
      STATE.shardMetaMap.set(shards[i].slug, shards[i]);
    }
  }
  if (patch.jurisdictions !== undefined) {
    STATE.jurisdictions = Array.isArray(patch.jurisdictions) ? patch.jurisdictions : [];
    STATE.jurisMap.clear();
    for (let i = 0; i < STATE.jurisdictions.length; i++) {
      const j = STATE.jurisdictions[i];
      if (j && j.code) STATE.jurisMap.set(j.code, j);
    }
  }
  if (patch.baseUrl !== undefined) {
    STATE.baseUrl = String(patch.baseUrl || "");
  }
  if (patch.version !== undefined) {
    STATE.version = String(patch.version || computeManifestVersion(STATE.manifest));
  } else if (patch.manifest !== undefined) {
    STATE.version = computeManifestVersion(STATE.manifest);
  }
  if (patch.globalIndex !== undefined) {
    STATE.globalIndex = prepareGlobalIndex(patch.globalIndex);
  }
}

function getState() {
  return STATE;
}

function getShardMeta(slug) {
  return STATE.shardMetaMap.get(slug) || null;
}

function getManifestKinds() {
  return (STATE.manifest && Array.isArray(STATE.manifest.kinds) && STATE.manifest.kinds.length)
    ? STATE.manifest.kinds
    : DEFAULT_MANIFEST_KINDS;
}

// ============================================================================
// PLAIN-ENGLISH TRANSLATOR & CARD FORMATTER
// ============================================================================

function cleanRawLegalText(text) {
  let s = String(text || "").replace(/\s+/g, " ").trim();
  if (!s) return "";

  // Strip Indian statutory amendment footnote markers:
  // e.g. "[1] [India International ...]", "[1][3. Salary...", "1 [(a)", "2[word", "[2]", "1*"
  s = s.replace(/\[\d+\]\s*\[([^\]]+)\]/g, " $1 ");
  s = s.replace(/\[\d+\]\s*\[/g, " ");
  s = s.replace(/(^|[\s.;,(\-])\d{1,2}\s*\[(?=[A-Za-z0-9(])/g, "$1");
  s = s.replace(/\[\d+\]/g, "");
  s = s.replace(/\b\d{1,2}\*(?=\s|$|[.,;:])/g, "");
  // Clean stray OCR asterisk and (l) markers
  s = s.replace(/\s+\*\s+/g, " ");
  s = s.replace(/\(\s*l\s*\)/g, "(1)");

  // Clean stray closing brackets left when an amendment block started before or truncated mid-quote
  if (s.indexOf("[") === -1 && s.indexOf("]") !== -1) {
    s = s.replace(/\]/g, "");
  }

  // Normalize statutory punctuation noise ("--" -> " — ", ",," -> ",")
  s = s.replace(/,{2,}/g, ",");
  s = s.replace(/\s*--\s*/g, " — ");

  // Remove leading bullet / clause / section numbering like "*(a)", "(1)", "(a)", "- (i)", "14.", "10A."
  s = s.replace(/^[*†‡\-–—•\s]+/, "");
  s = s.replace(/^\(\s*[0-9A-Za-zivxIVX]{1,4}\s*\)\s*/, "");
  s = s.replace(/^\d+[A-Za-z]?\.\s*/, "");
  s = s.replace(/^[*†‡\-–—•\s]+/, "");

  s = s.replace(/\s+/g, " ").trim();

  // Repair trailing mid-word chop from hard-sliced shard quotes (e.g. "Copyrig…", "of th…", "to be i")
  if (s.length > 40) {
    if (/[A-Za-z](?:…|\.{3})$/.test(s)) {
      const noEll = s.replace(/(?:…|\.{3})$/, "");
      const lastSp = noEll.lastIndexOf(" ");
      if (lastSp > 25) {
        const lastTok = noEll.slice(lastSp + 1);
        // Trim back to last complete word if the final token before "…" looks chopped
        if (lastTok.length <= 2 || !/[aeiouy]/i.test(lastTok) || /[^a-zA-Z]/.test(lastTok) || noEll.length >= 115) {
          s = noEll.slice(0, lastSp).replace(/[,;:\-—\s]+$/, "") + "…";
        }
      }
    } else if (!/[.!?;:…"\u201D)]$/.test(s)) {
      // Strip dangling 1-letter lowercase chop (e.g. "to be i", "vote o") or hard-sliced trailing partial word
      if (/\s+[b-hj-z]$/.test(s)) {
        s = s.replace(/\s+[b-hj-z]$/, "").replace(/[,;:\-—\s]+$/, "") + "…";
      } else if (s.length >= 145) {
        const lastSp = s.lastIndexOf(" ");
        if (lastSp > 90) {
          const lastTok = s.slice(lastSp + 1);
          if (lastTok.length <= 3 && !/^(?:act|law|tax|fee|day|age|pay|use|end|may|not|for|and|the|any|all|one|two|six|ten|who|his|her|its|our|out|off|non|new|old|own|due|per|sub|pro|pre)$/i.test(lastTok)) {
            s = s.slice(0, lastSp).replace(/[,;:\-—\s]+$/, "") + "…";
          }
        }
      }
    }
  }

  return s;
}

function simplifyLegalese(text) {
  let s = cleanRawLegalText(text);
  if (!s) return "";
  for (let i = 0; i < LEGALESE_MAP.length; i++) {
    s = s.replace(LEGALESE_MAP[i][0], LEGALESE_MAP[i][1]);
  }
  s = s
    .replace(/\s+/g, " ")
    .replace(/\s+([,.;:])/g, "$1")
    .replace(/:\s*,/g, ":")
    .replace(/([,;:])([A-Za-z])/g, "$1 $2")
    .replace(/([.!?]\s+)([a-z])/g, (_, p1, p2) => p1 + p2.toUpperCase())
    .trim();
  if (s.length > 0) {
    s = s.charAt(0).toUpperCase() + s.slice(1);
    if (!/[.!?;:…"\u201D)]$/.test(s) && s.length > 35) {
      s = s.replace(/[,:\-—\s]+$/, "") + "…";
    }
  }
  return s;
}

function truncateWords(str, maxLen) {
  if (!str) return "";
  if (str.length <= maxLen) return str;
  const cut = str.slice(0, maxLen);
  const sp = cut.lastIndexOf(" ");
  const trimmed = (sp > maxLen * 0.5 ? cut.slice(0, sp) : cut).replace(/[,;:\-—\s]+$/, "");
  return trimmed.endsWith("…") ? trimmed : trimmed + "…";
}

function formatLawCitation(actTitle, secNum, pathStr, slug) {
  const cleanAct = String(actTitle || "Indian Law").trim();
  const sec = String(secNum || "").trim();
  const path = String(pathStr || "").trim();
  if (slug === "constitution") {
    if (sec.toLowerCase() === "preamble") return "Constitution of India — Preamble";
    const clause = path ? ` · Clause (${path.replace(/\//g, ")(")})` : "";
    if (/Art\.\s*\d+/i.test(cleanAct)) return `${cleanAct}${clause}`;
    return `${cleanAct}${sec ? ` — Article ${sec}` : ""}${clause}`;
  }
  const sub = path ? `(${path.replace(/\//g, ")(")})` : "";
  if (sec) return `${cleanAct} — Section ${sec}${sub}`;
  return sub ? `${cleanAct} — Clause ${sub}` : cleanAct;
}

function isGoodWho(who) {
  const w = String(who || "").trim();
  if (!w || w.length < 3 || w.length > 55) return false;
  const low = w.toLowerCase();
  if (
    low === "person / authority" ||
    low === "any other" ||
    low === "any non" ||
    low === "interest" ||
    low === "such" ||
    low === "none"
  ) {
    return false;
  }
  if (/^[\d\W]+$/.test(w)) return false;
  return true;
}

function getJurisAndPortal(slug, meta, jurisdictionsList) {
  const jurisCode = SHARD_TO_JURIS[slug] || "CENTRAL";
  let j = STATE.jurisMap.get(jurisCode);
  if (!j && Array.isArray(jurisdictionsList)) {
    j = jurisdictionsList.find(x => x && x.code === jurisCode) || jurisdictionsList[0];
  }
  if (!j) {
    j = STATE.jurisdictions[0] || {
      code: jurisCode,
      name: jurisCode === "CENTRAL" ? "Central Government" : jurisCode,
      rti_portal: "https://rtionline.gov.in/"
    };
  }
  const reg = REGULATOR_PORTALS[slug];
  if (reg) {
    return {
      jurisCode,
      jurisObj: j,
      portalName: reg.name,
      portalUrl: reg.url,
      defaultForum: reg.forum,
      placeTag: meta ? meta.label : reg.name
    };
  }
  const placeTag = slug === "constitution"
    ? "Constitution of India"
    : slug === "central"
      ? "Central Law (All India)"
      : (meta && meta.label ? meta.label : j.name);
  const shortJurisName = jurisCode === "CENTRAL" ? "Central Govt" : j.name;
  return {
    jurisCode,
    jurisObj: j,
    portalName: `${shortJurisName} RTI Portal`,
    portalUrl: j.rti_portal || "https://rtionline.gov.in/",
    defaultForum: jurisCode === "CENTRAL" ? "CPGRAMS" : "ACB",
    placeTag
  };
}

function buildPlainCardData(shard, rowIdx, meta, slugOverride) {
  const slug = slugOverride || (shard && shard.slug) || (meta && meta.slug) || "constitution";
  const r = shard.rows[rowIdx];
  const kinds = getManifestKinds();
  const actTitle = (shard.acts && shard.acts[r[0]]) || "Indian Law";
  const secNum = r[1] || "";
  const pathStr = r[2] || "";
  const kind = kinds[r[3]] || "other";
  const who = r[4] || "";
  const what = r[5] || "";
  const quote = r[6] || "";
  const leanDecl = r[7] || "";
  const flags = r[8] || 0;

  const isBinding = (flags & 1) !== 0;
  const hasProviso = (flags & 2) !== 0;
  const hasNonObstante = (flags & 4) !== 0;

  const rawWhat = String(what || "").trim();
  const rawQuote = String(quote || "").trim();
  const bestRaw = (rawQuote.length >= rawWhat.length && rawQuote.length > 15)
    ? rawQuote
    : (rawWhat || rawQuote || actTitle);
  const exactQuote = rawQuote || rawWhat || actTitle;

  const rawCheck = `${rawQuote} ${rawWhat}`;
  const effectiveKind = inferEffectiveKind(kind, rawCheck, isBinding);

  const kp = KIND_PLAIN[effectiveKind] || KIND_PLAIN.other;
  const citation = formatLawCitation(actTitle, secNum, pathStr, slug);
  const jp = getJurisAndPortal(slug, meta || getShardMeta(slug));

  const plainBody = simplifyLegalese(bestRaw);

  let headline = "";
  if (kind === "definition" && isGoodWho(who)) {
    headline = `What "${who}" legally means in ${truncateWords(actTitle, 62)}`;
  } else {
    headline = truncateWords(plainBody, 148);
  }
  if (!headline || headline.length < 10) {
    headline = `${actTitle}${secNum ? ` (Section ${secNum})` : ""}`;
  }

  const extraNotes = [];
  if (!isBinding) {
    extraNotes.push("This is a Law Commission recommendation for reform, not an active binding law.");
  } else {
    extraNotes.push(kp.takeaway);
  }
  if (isGoodWho(who) && kind !== "definition") {
    extraNotes.push(`Applies to: ${who}.`);
  }
  if (hasProviso) {
    extraNotes.push('Includes a written exception or special condition ("Provided that…").');
  }
  if (hasNonObstante) {
    extraNotes.push("Strong rule: overrides conflicting rules in other laws.");
  }

  let whatToSay = "";
  if (!isBinding) {
    whatToSay = `Note: ${citation} is a Law Commission recommendation for reference and research — check active binding rules before citing it to an officer.`;
  } else if (effectiveKind === "prohibition") {
    whatToSay = `Sir/Ma'am, under ${citation}, this is not allowed by active Indian law. If you believe an exception applies, please show me the written rule or give me your order in writing with your name and designation.`;
  } else if (effectiveKind === "right") {
    whatToSay = `Sir/Ma'am, ${citation} gives me a clear legal right here. Please process this as per law, or give me a written refusal stating the exact legal reason so I can review it.`;
  } else if (effectiveKind === "duty" || effectiveKind === "procedure") {
    whatToSay = `Sir/Ma'am, ${citation} sets a mandatory legal rule and process that must be followed. Could you please give me an acknowledgement receipt or put any objection in writing?`;
  } else if (effectiveKind === "penalty") {
    whatToSay = `Sir/Ma'am, ${citation} sets a specific legal penalty — please issue an official written notice or receipt citing the exact section and your name and ID. I will not pay anything without an official receipt.`;
  } else if (effectiveKind === "power") {
    whatToSay = `Sir/Ma'am, I respect your authority under ${citation}, which defines the exact limits of this power. Please provide the written order or official record showing how this rule applies to my case.`;
  } else if (effectiveKind === "exemption") {
    whatToSay = `Sir/Ma'am, ${citation} provides a clear legal exception here. Please check this rule and give me any refusal in writing so I can seek official clarification.`;
  } else {
    whatToSay = `Sir/Ma'am, could you please confirm in writing how ${citation} applies to my case, along with a copy of the relevant rule or circular?`;
  }

  const doNot = !isBinding
    ? "Do not tell an official this Law Commission recommendation is an active binding law — use it for research, petitions, or policy arguments instead."
    : "Do not shout, get physical, pay cash without an official receipt, or sign blank papers. Stay calm, note the date, time, and officer name, and ask for any demand or refusal in writing.";

  const whatToDo = !isBinding
    ? "Switch to Central Laws, Constitution, your State, or a Regulator (RBI, SEBI, etc.) above to find the active binding law on this topic."
    : "1) Use 'Write an RTI for This' below to file a ₹10 RTI demanding the written rule and file notings (30-day deadline; officer faces ₹250/day personal fine up to ₹25,000 under RTI Act s. 20). 2) If someone demands a bribe, use 'File Bribe Complaint' — reporting within 7 days protects you under Prevention of Corruption Act s. 8.";

  return {
    rowIdx,
    verdictBadge: !isBinding ? "SUGGESTION ONLY" : kp.badge,
    verdictClass: !isBinding ? "verdict-cond" : kp.vClass,
    placeTag: jp.placeTag,
    isBinding,
    hasProviso,
    hasNonObstante,
    headline,
    citation,
    plainBody,
    extraNotes: extraNotes.join(" "),
    exactQuote,
    whatToSay,
    doNot,
    whatToDo,
    leanDecl,
    portalName: jp.portalName,
    portalUrl: jp.portalUrl,
    jurisCode: jp.jurisCode,
    defaultForum: jp.defaultForum,
    actTitle,
    secNum,
    pathStr,
    kind
  };
}

// ============================================================================
// SHARD INDEXING, PRIORITY ORDERING & ULTRA-FAST SEARCH
// ============================================================================

function indexAlnumWords(str, targetId, dict) {
  const len = str.length;
  let start = -1;
  for (let c = 0; c <= len; c++) {
    const ch = c < len ? str.charCodeAt(c) : 0;
    const isAlnum = (ch >= 97 && ch <= 122) || (ch >= 48 && ch <= 57);
    if (isAlnum) {
      if (start === -1) start = c;
    } else if (start !== -1) {
      if (c - start >= 2) {
        const w = str.slice(start, c);
        let arr = dict.get(w);
        if (arr === undefined) {
          dict.set(w, [targetId]);
        } else if (arr[arr.length - 1] !== targetId) {
          arr.push(targetId);
        }
      }
      start = -1;
    }
  }
}

function buildShardSearchIndex(data) {
  if (data._rowDictKeys && data._rowDictMap) return;
  const rows = data.rows || [];
  const acts = data.acts || [];
  const actsLower = data._actsLower || acts.map(a => String(a || "").toLowerCase());
  const order = data._order;
  const n = rows.length;

  const ordAct = new Int32Array(n);
  const ordKind = new Uint8Array(n);
  const ordFlags = new Uint8Array(n);

  const actDict = new Map();
  for (let a = 0; a < actsLower.length; a++) {
    indexAlnumWords(actsLower[a], a, actDict);
  }

  const actToPositions = new Array(acts.length);
  for (let a = 0; a < acts.length; a++) actToPositions[a] = [];

  const rowDict = new Map();
  for (let pos = 0; pos < n; pos++) {
    const i = order ? order[pos] : pos;
    const r = rows[i];
    const aIdx = r[0] || 0;
    ordAct[pos] = aIdx;
    ordKind[pos] = r[3] || 0;
    ordFlags[pos] = r[8] || 0;
    if (aIdx >= 0 && aIdx < acts.length) actToPositions[aIdx].push(pos);

    if (r[1]) indexAlnumWords(String(r[1]).toLowerCase(), pos, rowDict);
    if (r[4]) indexAlnumWords(String(r[4]).toLowerCase(), pos, rowDict);

    const w = r[5] ? String(r[5]) : "";
    const q = r[6] ? String(r[6]) : "";
    if (q && w && q.indexOf(w) !== -1) {
      indexAlnumWords(q.toLowerCase(), pos, rowDict);
    } else if (w && q && w.indexOf(q) !== -1) {
      indexAlnumWords(w.toLowerCase(), pos, rowDict);
    } else {
      if (w) indexAlnumWords(w.toLowerCase(), pos, rowDict);
      if (q) indexAlnumWords(q.toLowerCase(), pos, rowDict);
    }
  }

  const rowDictKeys = Array.from(rowDict.keys()).sort();
  const rowDictVals = new Array(rowDictKeys.length);
  for (let k = 0; k < rowDictKeys.length; k++) {
    rowDictVals[k] = rowDict.get(rowDictKeys[k]);
  }

  const actDictKeys = Array.from(actDict.keys()).sort();
  const actDictVals = new Array(actDictKeys.length);
  for (let k = 0; k < actDictKeys.length; k++) {
    actDictVals[k] = actDict.get(actDictKeys[k]);
  }

  data._ordAct = ordAct;
  data._ordKind = ordKind;
  data._ordFlags = ordFlags;
  data._actToPositions = actToPositions;
  data._rowDictKeys = rowDictKeys;
  data._rowDictVals = rowDictVals;
  data._rowDictMap = rowDict;
  data._actDictKeys = actDictKeys;
  data._actDictVals = actDictVals;
  data._actDictMap = actDict;
  data._posMarkBuf = new Uint8Array(n);
  data._unionMarkBuf = new Uint8Array(n);
  data._actHitBuf = new Uint8Array(acts.length);
  data._matchedRowBuf = new Int32Array(n);
  data._matchedPosBuf = new Int32Array(n);
  data._matchedMaskBuf = new Uint8Array(n);
}

const DEFAULT_BROWSE_KIND_RANK = {
  right: 0,
  prohibition: 15,
  penalty: 30,
  duty: 45,
  exemption: 60,
  permission: 80,
  power: 120,
  procedure: 160,
  appropriation: 220,
  definition: 320,
  effect: 360,
  establishment: 400,
  purpose: 440,
  other: 480
};

function precomputeShardOrder(data, slug) {
  const rows = (data && data.rows) || [];
  const acts = (data && data.acts) || [];
  const kinds = getManifestKinds();
  const resolvedSlug = slug || (data && data.slug) || "";
  data._slug = resolvedSlug;

  if (!data._actsLower || data._actsLower.length !== acts.length) {
    const actsLower = new Array(acts.length);
    for (let a = 0; a < acts.length; a++) {
      actsLower[a] = String(acts[a] || "").toLowerCase();
    }
    data._actsLower = actsLower;
  }

  const isStateShard = resolvedSlug.startsWith("state-");
  const isRbiShard = resolvedSlug === "reg-rbi";
  const actIsFlagship = new Uint8Array(acts.length);
  const actIsNiche = new Uint8Array(acts.length);
  const actBoost = new Int32Array(acts.length);
  for (let a = 0; a < acts.length; a++) {
    const title = acts[a] || "";
    if (isFlagshipCitizenAct(title, resolvedSlug)) {
      actIsFlagship[a] = 1;
      if (resolvedSlug === "central") actBoost[a] = -1500;
    }
    if (isStateShard) {
      if (STATE_ACT_EXCLUDE_RE.test(title)) {
        actBoost[a] = 1200;
      } else if (STATE_EVERYDAY_ACT_RE.test(title)) {
        actIsFlagship[a] = 1;
        actBoost[a] = -1800;
      }
    } else if (isRbiShard) {
      if (RBI_ACT_EXCLUDE_RE.test(title)) {
        actBoost[a] = 1200;
      } else if (RBI_EVERYDAY_ACT_RE.test(title)) {
        actIsFlagship[a] = 1;
        actBoost[a] = -1800;
      }
    }
    if (resolvedSlug !== "constitution" && NICHE_MILITARY_SCHEDULE_ACT_RE.test(title)) {
      actIsNiche[a] = 1;
    }
  }
  data._actIsFlagship = actIsFlagship;
  data._actIsNiche = actIsNiche;

  const n = rows.length;
  const scores = new Int32Array(n);
  const rowMetaFlags = new Uint8Array(n); // 1=illustration, 2=boilerplate, 4=tiny, 8=topLevel, 16=constiFR, 32=ocrNoise, 64=secZero
  const rowHeadEnd = new Uint16Array(n);
  const rowEffKind = new Array(n);

  for (let i = 0; i < n; i++) {
    const r = rows[i];
    const k = kinds[r[3]] || "other";
    const isBinding = ((r[8] || 0) & 1) !== 0;
    const rawQuote = r[6] ? String(r[6]) : "";
    const rawWhat = r[5] ? String(r[5]) : "";
    const text = rawQuote.length >= rawWhat.length ? rawQuote : rawWhat;
    const effKind = inferEffectiveKind(k, rawQuote || rawWhat, isBinding);
    rowEffKind[i] = effKind;

    const kRank = Object.prototype.hasOwnProperty.call(DEFAULT_BROWSE_KIND_RANK, effKind)
      ? DEFAULT_BROWSE_KIND_RANK[effKind]
      : 480;
    let score = kRank + (actBoost[r[0]] || 0);

    let mf = 0;
    let isConstiFR = false;
    const secStr = String(r[1] || "").trim();
    if (resolvedSlug === "constitution") {
      const m = secStr.match(/^(\d+)/);
      const art = m ? parseInt(m[1], 10) : 999;
      if (art >= 14 && art <= 32) {
        score -= 2000;
        score += art * 2;
        isConstiFR = true;
        mf |= 16;
      } else if (art >= 12 && art <= 51) {
        score -= 1000;
      }
    } else if (secStr === "0") {
      mf |= 64;
      score += 5000;
    }

    const ocrPenalty = computeOcrNoiseScore(text);
    if (ocrPenalty >= 2000) {
      mf |= 32;
      score += 5000;
    } else if (ocrPenalty > 0) {
      score += ocrPenalty;
    }

    if (isIllustrationText(text)) {
      mf |= 1;
      score += 1500;
    }
    if (BOILERPLATE_TEXT_RE.test(text)) {
      mf |= 2;
      score += 1200;
    }
    if (text.length < 45 && !isConstiFR) {
      mf |= 4;
      score += 800;
    }
    const pStr = r[2] ? String(r[2]) : "";
    if (!pStr || pStr === "1") {
      mf |= 8;
    }

    rowMetaFlags[i] = mf;
    rowHeadEnd[i] = computeSectionHeadingEnd(text);
    scores[i] = score;
  }

  data._rowMetaFlags = rowMetaFlags;
  data._rowHeadEnd = rowHeadEnd;

  const order = new Int32Array(n);
  for (let i = 0; i < n; i++) order[i] = i;
  order.sort((a, b) => scores[a] - scores[b] || a - b);

  // Per-Act Diversity Cap & Kind Interleaving on top default rows (top 40 drawn from top 2500 candidates)
  if (n > 10) {
    const poolLimit = Math.min(n, 2500);
    const targetTop = Math.min(n, 40);
    const chosen = [];
    const usedPos = new Uint8Array(poolLimit);
    const actCount = new Map();
    const seenSnippets = new Set();

    // Count how many distinct clean acts exist in poolLimit
    const distinctActs = new Set();
    for (let p = 0; p < poolLimit; p++) {
      const ri = order[p];
      if ((rowMetaFlags[ri] & (32 | 64)) !== 0) continue;
      distinctActs.add(rows[ri][0]);
      if (distinctActs.size >= 15) break;
    }
    const maxPerActTop10 = distinctActs.size >= 10 ? 1 : (distinctActs.size >= 5 ? 2 : 10);
    const maxPerActTop40 = distinctActs.size >= 10 ? 2 : (distinctActs.size >= 5 ? 4 : 40);

    const tryPick = (p, maxActCap, requireKind) => {
      if (usedPos[p]) return false;
      const ri = order[p];
      if (requireKind && rowEffKind[ri] !== requireKind) return false;
      const aIdx = rows[ri][0];
      const curA = actCount.get(aIdx) || 0;
      if (curA >= maxActCap) return false;
      const rawQ = rows[ri][6] ? String(rows[ri][6]) : (rows[ri][5] ? String(rows[ri][5]) : "");
      const snip = rawQ.toLowerCase().replace(/\s+/g, " ").trim().slice(0, 80);
      if (snip.length >= 25 && seenSnippets.has(snip)) return false;
      usedPos[p] = 1;
      actCount.set(aIdx, curA + 1);
      if (snip.length >= 25) seenSnippets.add(snip);
      chosen.push(ri);
      return true;
    };

    // Round-robin interleave right, prohibition, duty, penalty so default page 1 has mixed verdicts & diverse Acts
    const kindCycle = ["right", "prohibition", "duty", "penalty", "exemption", "right", "duty", "prohibition", "penalty", "power"];
    const kindCursor = { right: 0, prohibition: 0, duty: 0, penalty: 0, exemption: 0, power: 0 };

    for (let slot = 0; slot < targetTop; slot++) {
      const cap = slot < 10 ? maxPerActTop10 : maxPerActTop40;
      const desiredKind = kindCycle[slot % kindCycle.length];
      let picked = false;
      let startP = kindCursor[desiredKind] || 0;
      for (let p = startP; p < poolLimit; p++) {
        if (tryPick(p, cap, desiredKind)) {
          kindCursor[desiredKind] = p + 1;
          picked = true;
          break;
        }
      }
      if (!picked) {
        // Fallback to any clean non-duplicate row respecting Act cap
        for (let p = 0; p < poolLimit; p++) {
          if (tryPick(p, cap, null)) {
            picked = true;
            break;
          }
        }
      }
      if (!picked) break;
    }

    if (chosen.length > 0) {
      const newOrder = new Int32Array(n);
      let outIdx = 0;
      for (let i = 0; i < chosen.length; i++) newOrder[outIdx++] = chosen[i];
      for (let p = 0; p < poolLimit; p++) {
        if (!usedPos[p]) newOrder[outIdx++] = order[p];
      }
      for (let p = poolLimit; p < n; p++) newOrder[outIdx++] = order[p];
      data._order = newOrder;
      buildShardSearchIndex(data);
      return data;
    }
  }

  data._order = order;
  buildShardSearchIndex(data);
  return data;
}

function lowerBoundSorted(arr, target) {
  let lo = 0;
  let hi = arr.length;
  while (lo < hi) {
    const mid = (lo + hi) >>> 1;
    if (arr[mid] < target) lo = mid + 1;
    else hi = mid;
  }
  return lo;
}

function collectPrefixPostings(sortedKeys, vals, prefix, outLists) {
  let idx = lowerBoundSorted(sortedKeys, prefix);
  const len = sortedKeys.length;
  while (idx < len && sortedKeys[idx].startsWith(prefix)) {
    outLists.push(vals[idx]);
    idx++;
  }
}

function lookupDictPostingsForToken(sortedKeys, vals, exactMap, part, allowSubstring) {
  const out = [];
  if (!part || part.length < 2) return out;
  const hasDigit = /\d/.test(part);

  if (hasDigit || part.length <= 2) {
    const exact = exactMap.get(part);
    if (exact) out.push(exact);
    return out;
  }

  if (part.length === 3) {
    const e0 = exactMap.get(part);
    if (e0) out.push(e0);
    const e1 = exactMap.get(part + "s");
    if (e1) out.push(e1);
    const e2 = exactMap.get(part + "es");
    if (e2) out.push(e2);
    return out;
  }

  if (allowSubstring) {
    for (let k = 0; k < sortedKeys.length; k++) {
      if (sortedKeys[k].indexOf(part) !== -1) out.push(vals[k]);
    }
    return out;
  }

  // O(log K) prefix scan + clean English legal morphology
  collectPrefixPostings(sortedKeys, vals, part, out);

  if (part.endsWith("e") && part.length >= 5) {
    const stem = part.slice(0, -1);
    const variants = [stem + "ing", stem + "ed", stem + "er", stem + "ers", stem + "al", stem + "ation", stem + "ory"];
    for (let v = 0; v < variants.length; v++) {
      const hit = exactMap.get(variants[v]);
      if (hit) out.push(hit);
    }
  } else if (part.endsWith("y") && part.length >= 5) {
    collectPrefixPostings(sortedKeys, vals, part.slice(0, -1) + "ie", out);
  } else if (part.endsWith("s") && !part.endsWith("ss") && !part.endsWith("us") && !part.endsWith("is") && part.length >= 5) {
    const sing = stemToken(part);
    if (sing.length >= 4 && sing !== part) {
      const exactSing = exactMap.get(sing);
      if (exactSing) out.push(exactSing);
    }
  } else if (part.endsWith("ing") && part.length >= 6) {
    const base = part.slice(0, -3);
    if (base.length >= 4) {
      const variants = [base, base + "e", base + "ed", base + "s", base + "es"];
      for (let v = 0; v < variants.length; v++) {
        const hit = exactMap.get(variants[v]);
        if (hit) out.push(hit);
      }
    }
  }

  return out;
}

function tokenMatchesTextWordAware(textL, tok) {
  if (!textL || !tok) return false;
  const idx = textL.indexOf(tok);
  if (idx === -1) return false;
  if (tok.length >= 4 && !/\d/.test(tok)) {
    // Require word-start boundary so "bail" does not match "available" and "rent" does not match "different"
    let pos = idx;
    while (pos !== -1) {
      const prev = pos === 0 ? 0 : textL.charCodeAt(pos - 1);
      const prevAlnum = (prev >= 97 && prev <= 122) || (prev >= 48 && prev <= 57);
      if (!prevAlnum) return true;
      pos = textL.indexOf(tok, pos + 1);
    }
    return false;
  }
  // Short (<=3) or numeric tokens: require full word boundaries (allowing s/es for 3-char alpha)
  let pos = idx;
  const isAlpha3 = tok.length === 3 && !/\d/.test(tok);
  while (pos !== -1) {
    const prev = pos === 0 ? 0 : textL.charCodeAt(pos - 1);
    const prevAlnum = (prev >= 97 && prev <= 122) || (prev >= 48 && prev <= 57);
    if (!prevAlnum) {
      const end = pos + tok.length;
      const next = end >= textL.length ? 0 : textL.charCodeAt(end);
      const nextAlnum = (next >= 97 && next <= 122) || (next >= 48 && next <= 57);
      if (!nextAlnum) return true;
      if (isAlpha3 && next === 115) {
        const afterS = end + 1 >= textL.length ? 0 : textL.charCodeAt(end + 1);
        if (!((afterS >= 97 && afterS <= 122) || (afterS >= 48 && afterS <= 57))) return true;
      }
    }
    pos = textL.indexOf(tok, pos + 1);
  }
  return false;
}

function rowMatchesExactTokens(r, actL, tokens) {
  const secL = String(r[1] || "").toLowerCase();
  const whoL = String(r[4] || "").toLowerCase();
  const whatL = String(r[5] || "").toLowerCase();
  const quoteL = String(r[6] || "").toLowerCase();
  for (let t = 0; t < tokens.length; t++) {
    const tok = tokens[t];
    if (
      !tokenMatchesTextWordAware(actL, tok) &&
      !tokenMatchesTextWordAware(secL, tok) &&
      !tokenMatchesTextWordAware(whoL, tok) &&
      !tokenMatchesTextWordAware(whatL, tok) &&
      !tokenMatchesTextWordAware(quoteL, tok)
    ) {
      return false;
    }
  }
  return true;
}

function rowMatchesBranchFallback(r, actL, branches) {
  for (let b = 0; b < branches.length; b++) {
    if (rowMatchesExactTokens(r, actL, branches[b])) return b + 1;
  }
  return 0;
}

function scoreRowRelevance(ctx, rowIdx, branchMask) {
  const r = ctx.rows[rowIdx];
  const actIdx = r[0] || 0;
  const actL = ctx.actsLower[actIdx] || "";
  const secStr = String(r[1] || "").trim();
  const secUpper = secStr.toUpperCase();
  const pathStr = r[2] ? String(r[2]).trim() : "";
  const rawQuote = r[6] ? String(r[6]) : "";
  const rawWhat = r[5] ? String(r[5]) : "";
  const quoteIsPrimary = rawQuote.length >= rawWhat.length;
  const textRaw = quoteIsPrimary ? rawQuote : rawWhat;
  const otherRaw = quoteIsPrimary ? rawWhat : rawQuote;
  const textL = textRaw.toLowerCase();
  const otherL = (otherRaw && otherRaw !== textRaw) ? otherRaw.toLowerCase() : "";

  let mf = 0;
  let headEnd = 0;
  let isFlagship = false;
  let isNiche = false;

  if (ctx.rowMetaFlags) {
    mf = ctx.rowMetaFlags[rowIdx];
    headEnd = ctx.rowHeadEnd[rowIdx];
    isFlagship = ctx.actIsFlagship[actIdx] === 1;
    isNiche = ctx.actIsNiche[actIdx] === 1;
  } else {
    const actTitle = ctx.acts[actIdx] || "";
    isFlagship = isFlagshipCitizenAct(actTitle, ctx.slug);
    isNiche = ctx.slug !== "constitution" && NICHE_MILITARY_SCHEDULE_ACT_RE.test(actTitle);
    const isConstiFR = ctx.slug === "constitution" && (() => {
      const m = secStr.match(/^(\d+)/);
      const art = m ? parseInt(m[1], 10) : 999;
      return art >= 14 && art <= 32;
    })();
    if (isIllustrationText(textRaw)) mf |= 1;
    if (BOILERPLATE_TEXT_RE.test(textRaw)) mf |= 2;
    if (textRaw.length < 45 && !isConstiFR) mf |= 4;
    if (!pathStr || pathStr === "1") mf |= 8;
    if (isConstiFR) mf |= 16;
    headEnd = computeSectionHeadingEnd(textRaw);
  }

  const isIllustration = (mf & 1) !== 0;
  const isBoilerplate = (mf & 2) !== 0;
  const isTinyFragment = (mf & 4) !== 0;
  const isTopLevel = (mf & 8) !== 0;
  const isConstiFR = (mf & 16) !== 0;

  const headSourceL = (!quoteIsPrimary && otherL) ? otherL : textL;
  const headSliceEnd = Math.min(headSourceL.length, Math.max(85, (!quoteIsPrimary && otherL) ? 160 : headEnd));
  const headL = headSourceL.slice(0, headSliceEnd);

  let score = 0;

  // 1) +6000 exact canonical phrase match in quote/what
  let hasPhraseInText = false;
  let hasPhraseInHead = false;
  let hasPhraseInAct = false;
  const phrases = ctx.phrases;
  for (let p = 0; p < phrases.length; p++) {
    const ph = phrases[p];
    if (!hasPhraseInText && (textL.indexOf(ph) !== -1 || (otherL && otherL.indexOf(ph) !== -1))) {
      hasPhraseInText = true;
      if (headL.indexOf(ph) !== -1) hasPhraseInHead = true;
    }
    if (!hasPhraseInAct && actL.indexOf(ph) !== -1) {
      hasPhraseInAct = true;
    }
    if (hasPhraseInText && hasPhraseInHead && hasPhraseInAct) break;
  }

  if (hasPhraseInText) {
    score += 6000;
  } else if (hasPhraseInAct) {
    score += 3200;
  }

  // 2) +2500 flagship live citizen statute
  if (isFlagship) {
    score += 2500;
  }

  // 3) +2200 match in section heading (first 85..headEnd chars before em-dash/period)
  if (!isIllustration) {
    if (hasPhraseInHead) {
      score += 2200;
    } else {
      let headFullMatch = false;
      const branches = ctx.branches;
      for (let b = 0; b < branches.length; b++) {
        const br = branches[b];
        let allInHead = true;
        for (let t = 0; t < br.length; t++) {
          if (!tokenMatchesTextWordAware(headL, br[t])) {
            allInHead = false;
            break;
          }
        }
        if (allInHead) {
          headFullMatch = true;
          break;
        }
      }
      if (headFullMatch) {
        score += 2200;
      } else {
        // Partial heading hit on key tokens
        let headTokHits = 0;
        const keyToks = ctx.keyTokens;
        for (let t = 0; t < keyToks.length; t++) {
          if (tokenMatchesTextWordAware(headL, keyToks[t])) headTokHits++;
        }
        if (headTokHits > 0) {
          score += Math.min(1800, headTokHits * 900);
        }
      }
    }
  }

  // 4) +1200 match in Act title
  if (hasPhraseInAct) {
    score += 1200;
  } else if (ctx.actTitleHit[actIdx] === 1) {
    score += 1200;
  }

  // Concept-specific flagship Act boost
  if (ctx.actConceptBoost && ctx.actConceptBoost[actIdx] === 1) {
    score += 900;
  }

  // 5) +1800+ concept-anchored primary sections (e.g. BNS ss. 34-44 for private defence!)
  const anchorList = ctx.actAnchors.get(actIdx);
  let anchorHit = false;
  if (anchorList) {
    let bestAnchorBoost = 0;
    for (let a = 0; a < anchorList.length; a++) {
      const anc = anchorList[a];
      if (anc.sections.has(secStr) || anc.sections.has(secUpper)) {
        const b = anc.boost || 1800;
        if (b > bestAnchorBoost) bestAnchorBoost = b;
      }
    }
    if (bestAnchorBoost > 0) {
      score += bestAnchorBoost;
      anchorHit = true;
    }
  }

  // Top-level primary section boost (beats deep sub-clauses like (2)(i)(iv))
  if (isTopLevel && !isIllustration && !isBoilerplate) {
    score += anchorHit ? 750 : 450;
  }

  // Constitution Fundamental Rights Art. 14-32 boost
  if (isConstiFR) {
    score += 900;
  }

  // Direct query token coverage & branch match bonus
  if ((branchMask & 8) !== 0) {
    score += 500;
  }
  if ((branchMask & 2) !== 0) {
    score += 450;
  }
  const userToks = ctx.userTokens;
  if (userToks && userToks.length) {
    let userTextHits = 0;
    let userHeadHits = 0;
    for (let t = 0; t < userToks.length; t++) {
      const ut = userToks[t];
      const stemUt = stemQueryToken(ut);
      const hitText = tokenMatchesTextWordAware(textL, ut) || (stemUt !== ut && tokenMatchesTextWordAware(textL, stemUt)) || tokenMatchesTextWordAware(actL, ut);
      if (hitText) {
        userTextHits++;
        if (!isIllustration && (tokenMatchesTextWordAware(headL, ut) || (stemUt !== ut && tokenMatchesTextWordAware(headL, stemUt)))) {
          userHeadHits++;
        }
      }
    }
    if (userTextHits > 0) {
      if (ctx.relaxedOrFallback) {
        score += userTextHits * 1500;
      } else {
        score += Math.min(1200, userTextHits * 600);
      }
      if (userHeadHits > 0) score += Math.min(600, userHeadHits * 350);
    }
  }
  let textTokHits = 0;
  const keyToks = ctx.keyTokens;
  for (let t = 0; t < keyToks.length; t++) {
    if (tokenMatchesTextWordAware(textL, keyToks[t])) textTokHits++;
  }
  score += Math.min(750, textTokHits * 150);

  // Substantive-clause polish: slightly prefer operative rules (penalty/right/prohibition/duty) over definition stubs
  const rk = r[3];
  if (rk === 7 || rk === 4 || rk === 1) {
    score += 220;
  } else if (rk === 6 && !ctx.wantsDefinition) {
    score -= 350;
  }

  // 6) Penalties: Section 0 stubs (-5000), OCR noise (-3500), Illustrations (-2800), boilerplate / tiny fragments / military-niche (-2500)
  const isOcrNoise = (mf & 32) !== 0;
  const isSecZero = (mf & 64) !== 0 || (ctx.slug !== "constitution" && secStr === "0");
  if (isSecZero) {
    score -= 5000;
  }
  if (isOcrNoise) {
    score -= 3500;
  }
  if (isIllustration) {
    score -= 2800;
  }
  if (isBoilerplate) {
    score -= 2500;
  }
  if (isTinyFragment && !hasPhraseInText && !isConstiFR) {
    score -= 2500;
  }
  if (isNiche && ctx.anyFlagshipMatched && !ctx.isMilitaryQuery) {
    score -= 2500;
  }

  return score;
}

const MAX_RELEVANCE_SORT = 5000;

function filterMillionWithFacets(shardData, query, kindName, provisoOnly, nonObstanteOnly) {
  const kinds = getManifestKinds();
  const kindCounts = { all: 0 };
  for (let k = 0; k < kinds.length; k++) {
    kindCounts[kinds[k]] = 0;
  }

  if (!shardData || !Array.isArray(shardData.rows)) {
    return { matched: [], kindCounts };
  }

  const rows = shardData.rows;
  const n = rows.length;
  const order = shardData._order;
  const acts = shardData.acts || [];
  const actsLower = shardData._actsLower || acts.map(a => String(a || "").toLowerCase());
  const kindIdx = (kindName && kindName !== "all") ? kinds.indexOf(kindName) : -1;
  const rawQueryStr = String(query || "").trim();
  const rawKindCounts = new Int32Array(kinds.length);
  let totalAll = 0;

  if (!rawQueryStr) {
    const matched = [];
    const ordKind = shardData._ordKind;
    const ordFlags = shardData._ordFlags;
    if (ordKind && ordFlags && order) {
      for (let pos = 0; pos < n; pos++) {
        const fl = ordFlags[pos];
        if (provisoOnly && (fl & 2) === 0) continue;
        if (nonObstanteOnly && (fl & 4) === 0) continue;
        const rk = ordKind[pos];
        totalAll++;
        if (rk < rawKindCounts.length) rawKindCounts[rk]++;
        if (kindIdx === -1 || rk === kindIdx) matched.push(order[pos]);
      }
    } else {
      for (let pos = 0; pos < n; pos++) {
        const i = order ? order[pos] : pos;
        const r = rows[i];
        const fl = r[8] || 0;
        if (provisoOnly && (fl & 2) === 0) continue;
        if (nonObstanteOnly && (fl & 4) === 0) continue;
        const rk = r[3];
        totalAll++;
        if (rk >= 0 && rk < rawKindCounts.length) rawKindCounts[rk]++;
        if (kindIdx === -1 || rk === kindIdx) matched.push(i);
      }
    }
    kindCounts.all = totalAll;
    for (let k = 0; k < kinds.length; k++) kindCounts[kinds[k]] = rawKindCounts[k];
    return { matched, kindCounts };
  }

  const expansion = expandLegalQuery(rawQueryStr);
  const branches = expansion.branches;
  if (!branches.length) {
    return { matched: [], kindCounts };
  }

  const matchedRows = shardData._matchedRowBuf || new Int32Array(n);
  const matchedPos = shardData._matchedPosBuf || new Int32Array(n);
  const matchedMasks = shardData._matchedMaskBuf || new Uint8Array(n);
  let mLen = 0;
  let anyFlagshipMatched = false;
  let relaxedOrFallback = false;
  const actIsFlagship = shardData._actIsFlagship || null;
  const resolvedSlug = shardData._slug || shardData.slug || "";

  if (shardData._rowDictKeys && shardData._rowDictMap) {
    const ordAct = shardData._ordAct;
    const ordKind = shardData._ordKind;
    const ordFlags = shardData._ordFlags;
    const actToPositions = shardData._actToPositions;
    const rowDictKeys = shardData._rowDictKeys;
    const rowDictVals = shardData._rowDictVals;
    const rowDictMap = shardData._rowDictMap;
    const actDictKeys = shardData._actDictKeys;
    const actDictVals = shardData._actDictVals;
    const actDictMap = shardData._actDictMap;
    const posMarkBuf = shardData._posMarkBuf;
    const unionMarkBuf = shardData._unionMarkBuf;

    const runBranches = (allowSubstring) => {
      const tokenRowCache = new Map();
      const tokenActCache = new Map();
      const unionPositions = [];
      let unionDense = false;
      let anyUnionHit = false;

      const maxBranches = Math.min(branches.length, 24);
      for (let b = 0; b < maxBranches; b++) {
        const toks = branches[b];
        if (!toks.length) continue;
        const bKind = expansion.branchKinds[b];
        const maskBit = bKind === "concept_qualified" ? 8 : (bKind === "direct" ? 2 : (bKind === "fallback" ? 4 : 1));

        let expectedCount = 0;
        let branchPossible = true;
        let sparse = true;
        let activePositions = null;
        const dirtyPositions = [];

        for (let t = 0; t < toks.length; t++) {
          const part = toks[t];
          if (!part || part.length < 2) continue;

          let actLists = tokenActCache.get(part);
          if (actLists === undefined) {
            actLists = lookupDictPostingsForToken(actDictKeys, actDictVals, actDictMap, part, allowSubstring);
            tokenActCache.set(part, actLists);
          }

          let rowLists = tokenRowCache.get(part);
          if (rowLists === undefined) {
            rowLists = lookupDictPostingsForToken(rowDictKeys, rowDictVals, rowDictMap, part, allowSubstring);
            tokenRowCache.set(part, rowLists);
          }

          if (!actLists.length && !rowLists.length) {
            branchPossible = false;
            break;
          }

          const prevExpected = expectedCount;
          expectedCount++;
          let nextActive = sparse ? [] : null;
          let stepHitCount = 0;

          for (let r = 0; r < rowLists.length; r++) {
            const list = rowLists[r];
            if (prevExpected === 0) {
              if (sparse) {
                for (let j = 0; j < list.length; j++) {
                  const p = list[j];
                  if (posMarkBuf[p] === 0) {
                    posMarkBuf[p] = 1;
                    stepHitCount++;
                    if (sparse) {
                      dirtyPositions.push(p);
                      nextActive.push(p);
                      if (dirtyPositions.length > 4096) {
                        sparse = false;
                        nextActive = null;
                      }
                    }
                  }
                }
              } else {
                for (let j = 0; j < list.length; j++) {
                  const p = list[j];
                  if (posMarkBuf[p] === 0) {
                    posMarkBuf[p] = 1;
                    stepHitCount++;
                  }
                }
              }
            } else if (sparse) {
              for (let j = 0; j < list.length; j++) {
                const p = list[j];
                if (posMarkBuf[p] === prevExpected) {
                  posMarkBuf[p] = expectedCount;
                  stepHitCount++;
                  nextActive.push(p);
                }
              }
            } else {
              for (let j = 0; j < list.length; j++) {
                const p = list[j];
                if (posMarkBuf[p] === prevExpected) {
                  posMarkBuf[p] = expectedCount;
                  stepHitCount++;
                }
              }
            }
          }

          if (actLists.length && actToPositions) {
            for (let a = 0; a < actLists.length; a++) {
              const actIdxList = actLists[a];
              for (let j = 0; j < actIdxList.length; j++) {
                const posList = actToPositions[actIdxList[j]];
                if (!posList || !posList.length) continue;
                if (prevExpected === 0) {
                  for (let k = 0; k < posList.length; k++) {
                    const p = posList[k];
                    if (posMarkBuf[p] === 0) {
                      posMarkBuf[p] = 1;
                      stepHitCount++;
                      if (sparse) {
                        dirtyPositions.push(p);
                        nextActive.push(p);
                        if (dirtyPositions.length > 4096) {
                          sparse = false;
                          nextActive = null;
                        }
                      }
                    }
                  }
                } else if (sparse) {
                  for (let k = 0; k < posList.length; k++) {
                    const p = posList[k];
                    if (posMarkBuf[p] === prevExpected) {
                      posMarkBuf[p] = expectedCount;
                      stepHitCount++;
                      nextActive.push(p);
                    }
                  }
                } else {
                  for (let k = 0; k < posList.length; k++) {
                    const p = posList[k];
                    if (posMarkBuf[p] === prevExpected) {
                      posMarkBuf[p] = expectedCount;
                      stepHitCount++;
                    }
                  }
                }
              }
            }
          }

          if (stepHitCount === 0) {
            branchPossible = false;
            break;
          }
          activePositions = nextActive;
        }

        if (branchPossible && expectedCount > 0) {
          if (sparse && activePositions && activePositions.length) {
            for (let j = 0; j < activePositions.length; j++) {
              const p = activePositions[j];
              if (unionMarkBuf[p] === 0 && !unionDense) {
                unionPositions.push(p);
                if (unionPositions.length > 4096) unionDense = true;
              }
              unionMarkBuf[p] |= maskBit;
              anyUnionHit = true;
            }
          } else if (!sparse) {
            for (let pos = 0; pos < n; pos++) {
              if (posMarkBuf[pos] === expectedCount) {
                if (unionMarkBuf[pos] === 0 && !unionDense) {
                  unionPositions.push(pos);
                  if (unionPositions.length > 4096) unionDense = true;
                }
                unionMarkBuf[pos] |= maskBit;
                anyUnionHit = true;
              }
            }
          }
        }

        if (sparse) {
          for (let j = 0; j < dirtyPositions.length; j++) {
            posMarkBuf[dirtyPositions[j]] = 0;
          }
        } else {
          posMarkBuf.fill(0);
        }
      }
      return { anyUnionHit, unionDense, unionPositions };
    };

    let resRun = runBranches(false);
    // Graceful substring fallback ONLY if strict prefix/exact/concept matching returned 0 hits
    if (!resRun.anyUnionHit && expansion.matchedConcepts.length === 0) {
      resRun = runBranches(true);
    }

    // Relaxed Partial-Match OR Fallback: if strict multi-token AND still returned 0 hits on >=2 content tokens,
    // collect rows matching >=1 of the rarest content tokens (ranked by multi-token overlap in scoreRowRelevance).
    if (!resRun.anyUnionHit && expansion.contentTokens.length >= 2) {
      const candToks = [];
      const seenCand = new Set();
      for (let i = 0; i < expansion.contentTokens.length; i++) {
        const t = expansion.contentTokens[i];
        if (t.length >= 2 && !seenCand.has(t)) {
          seenCand.add(t);
          candToks.push(t);
        }
        const st = stemQueryToken(t);
        if (st.length >= 2 && !seenCand.has(st)) {
          seenCand.add(st);
          candToks.push(st);
        }
      }
      const tokenStats = [];
      for (let i = 0; i < candToks.length; i++) {
        const part = candToks[i];
        const rowLists = lookupDictPostingsForToken(rowDictKeys, rowDictVals, rowDictMap, part, false);
        const actLists = lookupDictPostingsForToken(actDictKeys, actDictVals, actDictMap, part, false);
        let est = 0;
        for (let r = 0; r < rowLists.length; r++) est += rowLists[r].length;
        for (let a = 0; a < actLists.length; a++) {
          const al = actLists[a];
          for (let j = 0; j < al.length; j++) {
            const pl = actToPositions && actToPositions[al[j]];
            if (pl) est += pl.length;
          }
        }
        if (est > 0) tokenStats.push({ part, rowLists, actLists, est });
      }
      if (tokenStats.length > 0) {
        tokenStats.sort((a, b) => a.est - b.est);
        // Take the rarest content tokens (up to 3, stopping once union grows large)
        const unionPositions = [];
        let unionDense = false;
        let anyUnionHit = false;
        const maxOrToks = Math.min(tokenStats.length, 3);
        for (let ti = 0; ti < maxOrToks; ti++) {
          const ts = tokenStats[ti];
          if (ti > 0 && (unionDense || unionPositions.length > 1500)) break;
          for (let r = 0; r < ts.rowLists.length; r++) {
            const list = ts.rowLists[r];
            for (let j = 0; j < list.length; j++) {
              const p = list[j];
              if (unionMarkBuf[p] === 0 && !unionDense) {
                unionPositions.push(p);
                if (unionPositions.length > 4096) unionDense = true;
              }
              unionMarkBuf[p] |= 4;
              anyUnionHit = true;
            }
          }
          if (ts.actLists.length && actToPositions) {
            for (let a = 0; a < ts.actLists.length; a++) {
              const al = ts.actLists[a];
              for (let j = 0; j < al.length; j++) {
                const posList = actToPositions[al[j]];
                if (!posList) continue;
                for (let k = 0; k < posList.length; k++) {
                  const p = posList[k];
                  if (unionMarkBuf[p] === 0 && !unionDense) {
                    unionPositions.push(p);
                    if (unionPositions.length > 4096) unionDense = true;
                  }
                  unionMarkBuf[p] |= 4;
                  anyUnionHit = true;
                }
              }
            }
          }
        }
        if (anyUnionHit) {
          resRun = { anyUnionHit, unionDense, unionPositions };
          relaxedOrFallback = true;
        }
      }
    }

    if (resRun.anyUnionHit) {
      if (resRun.unionDense) {
        // Linear TypedArray scan is O(n) (~0.2ms) and already sorted by default shard priority pos
        for (let pos = 0; pos < n; pos++) {
          const bm = unionMarkBuf[pos];
          if (bm === 0) continue;
          unionMarkBuf[pos] = 0;
          const fl = ordFlags[pos];
          if (provisoOnly && (fl & 2) === 0) continue;
          if (nonObstanteOnly && (fl & 4) === 0) continue;

          const rk = ordKind[pos];
          totalAll++;
          if (rk < rawKindCounts.length) rawKindCounts[rk]++;
          if (kindIdx === -1 || rk === kindIdx) {
            const i = order ? order[pos] : pos;
            matchedRows[mLen] = i;
            matchedPos[mLen] = pos;
            matchedMasks[mLen] = bm;
            mLen++;
            if (!anyFlagshipMatched && actIsFlagship && actIsFlagship[ordAct[pos]] === 1) {
              anyFlagshipMatched = true;
            }
          }
        }
      } else {
        const unionPositions = resRun.unionPositions;
        if (unionPositions.length > 1) {
          unionPositions.sort((a, b) => a - b);
        }
        for (let u = 0; u < unionPositions.length; u++) {
          const pos = unionPositions[u];
          const bm = unionMarkBuf[pos];
          unionMarkBuf[pos] = 0;
          if (bm === 0) continue;
          const fl = ordFlags[pos];
          if (provisoOnly && (fl & 2) === 0) continue;
          if (nonObstanteOnly && (fl & 4) === 0) continue;

          const rk = ordKind[pos];
          totalAll++;
          if (rk < rawKindCounts.length) rawKindCounts[rk]++;
          if (kindIdx === -1 || rk === kindIdx) {
            const i = order ? order[pos] : pos;
            matchedRows[mLen] = i;
            matchedPos[mLen] = pos;
            matchedMasks[mLen] = bm;
            mLen++;
            if (!anyFlagshipMatched && actIsFlagship && actIsFlagship[ordAct[pos]] === 1) {
              anyFlagshipMatched = true;
            }
          }
        }
      }
    }
  } else {
    // Fallback if shard was passed raw without precomputeShardOrder
    for (let pos = 0; pos < n; pos++) {
      const i = order ? order[pos] : pos;
      const r = rows[i];
      const fl = r[8] || 0;
      if (provisoOnly && (fl & 2) === 0) continue;
      if (nonObstanteOnly && (fl & 4) === 0) continue;

      const actIdx = r[0] || 0;
      const actL = actsLower[actIdx] || "";
      const hitIdx = rowMatchesBranchFallback(r, actL, branches);
      if (hitIdx === 0) continue;

      const bKind = expansion.branchKinds[hitIdx - 1];
      const bm = bKind === "direct" ? 2 : (bKind === "fallback" ? 4 : 1);
      const rk = r[3];
      totalAll++;
      if (rk >= 0 && rk < rawKindCounts.length) rawKindCounts[rk]++;
      if (kindIdx === -1 || rk === kindIdx) {
        matchedRows[mLen] = i;
        matchedPos[mLen] = pos;
        matchedMasks[mLen] = bm;
        mLen++;
        if (!anyFlagshipMatched && isFlagshipCitizenAct(acts[actIdx] || "", resolvedSlug)) {
          anyFlagshipMatched = true;
        }
      }
    }
  }

  kindCounts.all = totalAll;
  for (let k = 0; k < kinds.length; k++) {
    kindCounts[kinds[k]] = rawKindCounts[k];
  }

  if (mLen === 0) {
    return { matched: [], kindCounts };
  }
  if (mLen === 1) {
    return { matched: [matchedRows[0]], kindCounts };
  }

  // Precompute per-Act relevance metadata ONCE for acts appearing in matched rows
  const keyTokSet = new Set();
  for (let b = 0; b < branches.length && b < 4; b++) {
    for (let t = 0; t < branches[b].length; t++) keyTokSet.add(branches[b][t]);
  }
  const keyTokens = Array.from(keyTokSet);

  const actTitleHit = new Uint8Array(acts.length);
  const actConceptBoost = expansion.actBoostRes.length ? new Uint8Array(acts.length) : null;
  const actAnchors = new Map();
  const seenActs = new Uint8Array(acts.length);

  for (let idx = 0; idx < mLen; idx++) {
    const aIdx = rows[matchedRows[idx]][0] || 0;
    if (seenActs[aIdx] === 1) continue;
    seenActs[aIdx] = 1;
    const title = acts[aIdx] || "";
    const titleL = actsLower[aIdx] || "";

    for (let t = 0; t < keyTokens.length; t++) {
      if (tokenMatchesTextWordAware(titleL, keyTokens[t])) {
        actTitleHit[aIdx] = 1;
        break;
      }
    }

    if (actConceptBoost) {
      for (let r = 0; r < expansion.actBoostRes.length; r++) {
        if (expansion.actBoostRes[r].test(title)) {
          actConceptBoost[aIdx] = 1;
          break;
        }
      }
    }

    if (expansion.anchors.length) {
      let list = null;
      for (let a = 0; a < expansion.anchors.length; a++) {
        if (expansion.anchors[a].actRe.test(title)) {
          if (!list) list = [];
          list.push(expansion.anchors[a]);
        }
      }
      if (list) actAnchors.set(aIdx, list);
    }
  }

  const scoreCtx = {
    rows,
    acts,
    actsLower,
    slug: resolvedSlug,
    rowMetaFlags: shardData._rowMetaFlags || null,
    rowHeadEnd: shardData._rowHeadEnd || null,
    actIsFlagship: actIsFlagship,
    actIsNiche: shardData._actIsNiche || null,
    phrases: expansion.phrases,
    branches,
    keyTokens,
    userTokens: expansion.contentTokens,
    wantsDefinition: /\b(define|definition|meaning|means)\b/i.test(expansion.normalized),
    actTitleHit,
    actConceptBoost,
    actAnchors,
    anyFlagshipMatched,
    isMilitaryQuery: expansion.isMilitaryQuery,
    relaxedOrFallback
  };

  if (mLen <= MAX_RELEVANCE_SORT) {
    const scores = new Int32Array(mLen);
    const idxs = new Int32Array(mLen);
    for (let k = 0; k < mLen; k++) {
      scores[k] = scoreRowRelevance(scoreCtx, matchedRows[k], matchedMasks[k]);
      idxs[k] = k;
    }
    idxs.sort((a, b) => scores[b] - scores[a] || matchedPos[a] - matchedPos[b]);
    const sorted = new Array(mLen);
    for (let k = 0; k < mLen; k++) {
      sorted[k] = matchedRows[idxs[k]];
    }
    return { matched: sorted, kindCounts };
  }

  // Smart O(M) zero-churn cap when > 5000 hits: score top 1500 prioritized candidates (< 25ms even on 100k hits)
  const CAP_POOL_LIMIT = 1500;
  const headPool = new Int32Array(CAP_POOL_LIMIT);
  const inHead = new Uint8Array(mLen);
  let hLen = 0;
  const rmFlags = shardData._rowMetaFlags || null;
  const hasAnchorsOrBoost = actAnchors.size > 0 || actConceptBoost !== null;

  // Tier 0: anchored or concept-boosted non-boilerplate
  if (hasAnchorsOrBoost) {
    for (let k = 0; k < mLen && hLen < CAP_POOL_LIMIT; k++) {
      const ri = matchedRows[k];
      if (rmFlags && (rmFlags[ri] & 3) !== 0) continue;
      const aIdx = rows[ri][0] || 0;
      if (actAnchors.has(aIdx) || (actConceptBoost && actConceptBoost[aIdx] === 1)) {
        headPool[hLen++] = k;
        inHead[k] = 1;
      }
    }
  }
  // Tier 1: flagship non-boilerplate direct-match
  if (actIsFlagship && hLen < CAP_POOL_LIMIT) {
    for (let k = 0; k < mLen && hLen < CAP_POOL_LIMIT; k++) {
      if (inHead[k] === 1) continue;
      const ri = matchedRows[k];
      if (rmFlags && (rmFlags[ri] & 3) !== 0) continue;
      const aIdx = rows[ri][0] || 0;
      if (actIsFlagship[aIdx] === 1 && (matchedMasks[k] & 2) !== 0) {
        headPool[hLen++] = k;
        inHead[k] = 1;
      }
    }
  }
  // Tier 2: flagship remaining
  if (actIsFlagship && hLen < CAP_POOL_LIMIT) {
    for (let k = 0; k < mLen && hLen < CAP_POOL_LIMIT; k++) {
      if (inHead[k] === 1) continue;
      const ri = matchedRows[k];
      if (rmFlags && (rmFlags[ri] & 3) !== 0) continue;
      if (actIsFlagship[rows[ri][0] || 0] === 1) {
        headPool[hLen++] = k;
        inHead[k] = 1;
      }
    }
  }
  // Tier 3: remaining in _order
  for (let k = 0; k < mLen && hLen < CAP_POOL_LIMIT; k++) {
    if (inHead[k] === 0) {
      headPool[hLen++] = k;
      inHead[k] = 1;
    }
  }

  const hScores = new Int32Array(hLen);
  const hIdxs = new Int32Array(hLen);
  for (let k = 0; k < hLen; k++) {
    const origIdx = headPool[k];
    hScores[k] = scoreRowRelevance(scoreCtx, matchedRows[origIdx], matchedMasks[origIdx]);
    hIdxs[k] = k;
  }
  hIdxs.sort((a, b) => hScores[b] - hScores[a] || matchedPos[headPool[a]] - matchedPos[headPool[b]]);

  const sorted = new Array(mLen);
  for (let k = 0; k < hLen; k++) {
    sorted[k] = matchedRows[headPool[hIdxs[k]]];
  }
  let outPos = hLen;
  for (let k = 0; k < mLen; k++) {
    if (inHead[k] === 0) sorted[outPos++] = matchedRows[k];
  }
  return { matched: sorted, kindCounts };
}

function filterMillion(shardData, query, kindName, provisoOnly, nonObstanteOnly) {
  return filterMillionWithFacets(shardData, query, kindName, provisoOnly, nonObstanteOnly).matched;
}

// ============================================================================
// GLOBAL CROSS-JURISDICTION INDEX SEARCH
// ============================================================================

function prepareGlobalIndex(raw) {
  if (!raw || typeof raw !== "object") return null;
  const acts = Array.isArray(raw.acts) ? raw.acts : [];
  const actsLower = new Array(acts.length);
  for (let i = 0; i < acts.length; i++) {
    actsLower[i] = String((acts[i] && acts[i][1]) || "").toLowerCase();
  }
  raw._actsLower = actsLower;
  raw._keywordKeys = raw.keywords ? Object.keys(raw.keywords) : [];
  return raw;
}

function stemToken(tok) {
  if (tok.length <= 3) return tok;
  if (tok.endsWith("ies") && tok.length > 4) return tok.slice(0, -3) + "y";
  if (tok.endsWith("es") && (tok.endsWith("xes") || tok.endsWith("ches") || tok.endsWith("shes") || tok.endsWith("sses"))) {
    return tok.slice(0, -2);
  }
  if (tok.endsWith("s") && !tok.endsWith("ss") && !tok.endsWith("us") && !tok.endsWith("is")) {
    return tok.slice(0, -1);
  }
  return tok;
}

function searchGlobalIndex(globalIndex, query, options) {
  const opts = options || {};
  const excludeSlug = opts.excludeSlug || "";
  const jurisLimit = opts.jurisLimit || opts.limit || 12;
  const actsLimit = opts.actsLimit || 20;

  if (!globalIndex || !Array.isArray(globalIndex.shards)) {
    return { jurisdictions: [], acts: [] };
  }

  const rawQ = String(query || "").trim();
  if (!rawQ || rawQ.length < 2) {
    return { jurisdictions: [], acts: [] };
  }

  const expansion = expandLegalQuery(rawQ);
  const branches = expansion.branches;
  if (!branches.length && !expansion.globalKeywords.length) {
    return { jurisdictions: [], acts: [] };
  }

  const shards = globalIndex.shards;
  const numShards = shards.length;
  const keywords = globalIndex.keywords || {};
  const keywordKeys = globalIndex._keywordKeys || Object.keys(keywords);
  const acts = globalIndex.acts || [];
  const actsLower = globalIndex._actsLower || acts.map(a => String((a && a[1]) || "").toLowerCase());

  const kwMatchedTokens = new Uint16Array(numShards);
  const kwWeightedScore = new Int32Array(numShards);
  const kwCountMin = new Int32Array(numShards);
  const kwCountMax = new Int32Array(numShards);
  const kwCountSum = new Int32Array(numShards);
  const actNormCounts = new Int32Array(numShards);
  const actHitCounts = new Int32Array(numShards);

  // Build weighted deduplicated keyword token list (direct/normalized + expanded concept keywords)
  const kwCandidates = [];
  const kwSeen = new Set();
  const addKwCand = (tok, weight) => {
    const clean = String(tok || "").replace(/^[^a-z0-9]+|[^a-z0-9]+$/g, "").toLowerCase();
    if (clean.length < 2 || kwSeen.has(clean)) return;
    kwSeen.add(clean);
    kwCandidates.push({ token: clean, weight });
  };

  for (let i = 0; i < expansion.contentTokens.length; i++) addKwCand(expansion.contentTokens[i], 3);
  for (let i = 0; i < expansion.originalTokens.length; i++) addKwCand(expansion.originalTokens[i], 2);
  for (let b = 0; b < branches.length && b < 6; b++) {
    for (let t = 0; t < branches[b].length; t++) addKwCand(branches[b][t], 2);
  }
  for (let g = 0; g < expansion.globalKeywords.length; g++) addKwCand(expansion.globalKeywords[g], 2);

  // 1) Inverted keyword index lookup across all 50 shards
  for (let t = 0; t < kwCandidates.length; t++) {
    const clean = kwCandidates[t].token;
    const weight = kwCandidates[t].weight;

    let postings = keywords[clean];
    if (!postings) {
      const stemmed = stemToken(clean);
      if (stemmed !== clean && keywords[stemmed]) {
        postings = keywords[stemmed];
      }
    }
    if (!postings && clean.length >= 4 && !/\d/.test(clean)) {
      const merged = new Map();
      let prefixMatches = 0;
      for (let k = 0; k < keywordKeys.length && prefixMatches < 6; k++) {
        const key = keywordKeys[k];
        if (key.startsWith(clean)) {
          prefixMatches++;
          const list = keywords[key];
          for (let j = 0; j < list.length; j++) {
            const sIdx = list[j][0];
            const cnt = list[j][1] || 0;
            merged.set(sIdx, (merged.get(sIdx) || 0) + cnt);
          }
        }
      }
      if (merged.size > 0) {
        postings = Array.from(merged.entries());
      }
    }

    if (postings && postings.length) {
      for (let p = 0; p < postings.length; p++) {
        const sIdx = postings[p][0];
        const cnt = postings[p][1] || 0;
        if (sIdx < 0 || sIdx >= numShards || cnt <= 0) continue;
        if (kwMatchedTokens[sIdx] === 0) {
          kwCountMin[sIdx] = cnt;
          kwCountMax[sIdx] = cnt;
        } else {
          if (cnt < kwCountMin[sIdx]) kwCountMin[sIdx] = cnt;
          if (cnt > kwCountMax[sIdx]) kwCountMax[sIdx] = cnt;
        }
        kwCountSum[sIdx] += cnt;
        kwMatchedTokens[sIdx]++;
        kwWeightedScore[sIdx] += weight * 100;
      }
    }
  }

  // 2) Fast full Act-title scan across all 50 shards (multi-branch OR of AND-token branches)
  const matchedActs = [];
  const scanBranches = branches.slice(0, 5);
  const sbLen = scanBranches.length;
  for (let a = 0; a < acts.length; a++) {
    const titleL = actsLower[a];
    let matched = false;
    for (let b = 0; b < sbLen; b++) {
      const br = scanBranches[b];
      if (titleL.indexOf(br[0]) === -1) continue;
      let allOk = tokenMatchesTextWordAware(titleL, br[0]);
      for (let t = 1; allOk && t < br.length; t++) {
        if (titleL.indexOf(br[t]) === -1 || !tokenMatchesTextWordAware(titleL, br[t])) {
          allOk = false;
        }
      }
      if (allOk) {
        matched = true;
        break;
      }
    }
    if (!matched) continue;

    const entry = acts[a];
    const sIdx = entry[0];
    if (sIdx < 0 || sIdx >= numShards) continue;
    const normCount = entry[2] || 1;
    actNormCounts[sIdx] += normCount;
    actHitCounts[sIdx]++;

    const sh = shards[sIdx];
    matchedActs.push({
      slug: sh.slug,
      label: sh.label,
      tier: sh.tier || "other",
      binding: sh.binding !== false,
      actTitle: entry[1],
      normCount
    });
  }

  const tierRank = (tier) => {
    if (tier === "constitution") return 0;
    if (tier === "central") return 1;
    if (tier === "regulator") return 2;
    if (tier === "state") return 3;
    return 4;
  };

  const preferConstitution = expansion.preferConstitution;

  matchedActs.sort((a, b) =>
    (preferConstitution ? ((b.slug === "constitution" ? 1 : 0) - (a.slug === "constitution" ? 1 : 0)) : 0) ||
    (b.binding ? 1 : 0) - (a.binding ? 1 : 0) ||
    tierRank(a.tier) - tierRank(b.tier) ||
    b.normCount - a.normCount
  );

  // 3) Rank jurisdictions combining keyword + Act title evidence + Constitution boost
  const jurisdictions = [];
  for (let sIdx = 0; sIdx < numShards; sIdx++) {
    const sh = shards[sIdx];
    if (!sh) continue;
    if (excludeSlug && sh.slug === excludeSlug) continue;
    const kwToks = kwMatchedTokens[sIdx];
    const actHits = actHitCounts[sIdx];
    const isConstiBoosted = preferConstitution && sh.slug === "constitution";
    if (kwToks === 0 && actHits === 0 && !isConstiBoosted) continue;

    const estKwCount = kwToks > 0 ? kwCountMin[sIdx] : 0;
    const count = isConstiBoosted && actNormCounts[sIdx] > 0
      ? actNormCounts[sIdx]
      : Math.max(estKwCount, actNormCounts[sIdx], actHits, isConstiBoosted ? 1 : 0);
    const binding = sh.binding !== false;

    jurisdictions.push({
      slug: sh.slug,
      label: sh.label,
      tier: sh.tier || "other",
      binding,
      count,
      actHits,
      _constiBoost: isConstiBoosted ? 1 : 0,
      _kwScore: kwWeightedScore[sIdx],
      _kwToks: kwToks,
      _kwSum: kwCountSum[sIdx]
    });
  }

  jurisdictions.sort((a, b) =>
    b._constiBoost - a._constiBoost ||
    (b.binding ? 1 : 0) - (a.binding ? 1 : 0) ||
    b._kwScore - a._kwScore ||
    b._kwToks - a._kwToks ||
    (b.count + b.actHits * 40) - (a.count + a.actHits * 40) ||
    tierRank(a.tier) - tierRank(b.tier)
  );

  const cleanJurisdictions = jurisdictions.slice(0, jurisLimit).map(j => ({
    slug: j.slug,
    label: j.label,
    tier: j.tier,
    binding: j.binding,
    count: j.count,
    actHits: j.actHits
  }));

  return {
    jurisdictions: cleanJurisdictions,
    acts: matchedActs.slice(0, actsLimit)
  };
}

function findCrossJurisdictionMatches(globalIndex, query, excludeSlug, limit) {
  return searchGlobalIndex(globalIndex, query, {
    excludeSlug: excludeSlug || "",
    jurisLimit: limit || 6,
    actsLimit: 0
  }).jurisdictions;
}

// ============================================================================
// INDEXEDDB PERSISTENT SHARD CACHE (WITH GRACEFUL FALLBACK)
// ============================================================================

function openShardDB() {
  if (STATE.idbDisabled) return Promise.resolve(null);
  if (STATE.idbPromise) return STATE.idbPromise;

  if (typeof indexedDB === "undefined" || !indexedDB || typeof indexedDB.open !== "function") {
    STATE.idbDisabled = true;
    return Promise.resolve(null);
  }

  STATE.idbPromise = new Promise((resolve) => {
    let settled = false;
    const finish = (db) => {
      if (settled) return;
      settled = true;
      if (!db) {
        STATE.idbDisabled = true;
        STATE.idbPromise = null;
      }
      resolve(db);
    };

    const timer = setTimeout(() => finish(null), 3000);

    try {
      const req = indexedDB.open(DB_NAME, DB_VERSION);
      req.onupgradeneeded = (ev) => {
        try {
          const db = ev.target.result;
          if (!db.objectStoreNames.contains(DB_STORE)) {
            db.createObjectStore(DB_STORE, { keyPath: "slug" });
          }
          if (!db.objectStoreNames.contains(DB_META_STORE)) {
            db.createObjectStore(DB_META_STORE, { keyPath: "slug" });
          }
        } catch (_) {
          // Ignore upgrade errors; handled in onerror
        }
      };
      req.onsuccess = () => {
        clearTimeout(timer);
        const db = req.result;
        db.onversionchange = () => {
          try { db.close(); } catch (_) {}
          STATE.idbPromise = null;
        };
        finish(db);
      };
      req.onerror = () => {
        clearTimeout(timer);
        finish(null);
      };
      req.onblocked = () => {
        clearTimeout(timer);
        finish(null);
      };
    } catch (_) {
      clearTimeout(timer);
      finish(null);
    }
  });

  return STATE.idbPromise;
}

async function idbGetRecord(slug, expectedVersion) {
  const db = await openShardDB();
  if (!db) return null;

  return new Promise((resolve) => {
    try {
      const tx = db.transaction(DB_STORE, "readonly");
      const req = tx.objectStore(DB_STORE).get(slug);
      req.onsuccess = () => {
        const rec = req.result || null;
        if (rec && expectedVersion && rec.version && rec.version !== expectedVersion) {
          // Version mismatch -> stale entry, prune asynchronously
          idbDeleteRecord(slug).catch(() => {});
          resolve(null);
          return;
        }
        resolve(rec);
      };
      req.onerror = () => resolve(null);
    } catch (_) {
      resolve(null);
    }
  });
}

async function idbDeleteRecord(slug) {
  const db = await openShardDB();
  if (!db) return;
  return new Promise((resolve) => {
    try {
      const stores = db.objectStoreNames.contains(DB_META_STORE)
        ? [DB_STORE, DB_META_STORE]
        : [DB_STORE];
      const tx = db.transaction(stores, "readwrite");
      tx.objectStore(DB_STORE).delete(slug);
      if (db.objectStoreNames.contains(DB_META_STORE)) {
        tx.objectStore(DB_META_STORE).delete(slug);
      }
      tx.oncomplete = () => resolve();
      tx.onerror = () => resolve();
      tx.onabort = () => resolve();
    } catch (_) {
      resolve();
    }
  });
}

async function idbPutRecord(slug, rawData, version, normsCount) {
  const db = await openShardDB();
  if (!db) return false;

  // Store only raw serializable payload (never runtime typed arrays / caches)
  const cleanData = slug === GLOBAL_INDEX_KEY
    ? {
        version: rawData.version,
        total_binding: rawData.total_binding,
        total_all: rawData.total_all,
        shards: rawData.shards,
        acts: rawData.acts,
        keywords: rawData.keywords
      }
    : {
        slug: rawData.slug || slug,
        acts: rawData.acts || [],
        rows: rawData.rows || []
      };

  const cachedAt = Date.now();
  const rec = { slug, version: version || STATE.version, cachedAt, data: cleanData };
  const metaRec = {
    slug,
    version: version || STATE.version,
    cachedAt,
    norms: typeof normsCount === "number" ? normsCount : ((cleanData.rows && cleanData.rows.length) || 0)
  };

  return new Promise((resolve) => {
    try {
      const hasMeta = db.objectStoreNames.contains(DB_META_STORE);
      const stores = hasMeta ? [DB_STORE, DB_META_STORE] : [DB_STORE];
      const tx = db.transaction(stores, "readwrite");
      tx.objectStore(DB_STORE).put(rec);
      if (hasMeta && slug !== GLOBAL_INDEX_KEY) {
        tx.objectStore(DB_META_STORE).put(metaRec);
      }
      tx.oncomplete = () => resolve(true);
      tx.onerror = () => resolve(false);
      tx.onabort = () => resolve(false);
    } catch (_) {
      resolve(false);
    }
  });
}

async function idbPruneStaleAndGetStatus(activeVersion) {
  const db = await openShardDB();
  if (!db) {
    return getMemoryOnlyCacheStatus();
  }

  return new Promise((resolve) => {
    try {
      const hasMeta = db.objectStoreNames.contains(DB_META_STORE);
      if (!hasMeta) {
        // Fallback: inspect keys only
        const tx = db.transaction(DB_STORE, "readonly");
        const req = tx.objectStore(DB_STORE).getAllKeys();
        req.onsuccess = () => {
          const keys = (req.result || []).filter(k => k !== GLOBAL_INDEX_KEY);
          let totalChecks = 0;
          for (let i = 0; i < keys.length; i++) {
            const m = getShardMeta(keys[i]);
            totalChecks += (m && m.norms) || 0;
          }
          resolve({ cachedSlugs: keys, totalCachedChecks: totalChecks });
        };
        req.onerror = () => resolve(getMemoryOnlyCacheStatus());
        return;
      }

      const tx = db.transaction([DB_STORE, DB_META_STORE], "readwrite");
      const metaStore = tx.objectStore(DB_META_STORE);
      const shardStore = tx.objectStore(DB_STORE);
      const req = metaStore.getAll();
      const validSlugs = [];
      let totalChecks = 0;

      req.onsuccess = () => {
        const list = req.result || [];
        for (let i = 0; i < list.length; i++) {
          const item = list[i];
          if (!item || !item.slug || item.slug === GLOBAL_INDEX_KEY) continue;
          if (activeVersion && item.version && item.version !== activeVersion) {
            metaStore.delete(item.slug);
            shardStore.delete(item.slug);
            continue;
          }
          validSlugs.push(item.slug);
          const meta = getShardMeta(item.slug);
          totalChecks += item.norms || (meta && meta.norms) || 0;
        }
      };

      tx.oncomplete = () => resolve({ cachedSlugs: validSlugs, totalCachedChecks: totalChecks });
      tx.onerror = () => resolve(getMemoryOnlyCacheStatus());
      tx.onabort = () => resolve(getMemoryOnlyCacheStatus());
    } catch (_) {
      resolve(getMemoryOnlyCacheStatus());
    }
  });
}

function getMemoryOnlyCacheStatus() {
  const cachedSlugs = Array.from(STATE.shardCache.keys());
  let totalCachedChecks = 0;
  for (let i = 0; i < cachedSlugs.length; i++) {
    const sh = STATE.shardCache.get(cachedSlugs[i]);
    totalCachedChecks += (sh && sh.rows && sh.rows.length) || 0;
  }
  return { cachedSlugs, totalCachedChecks };
}

async function idbClearAll() {
  STATE.shardCache.clear();
  const db = await openShardDB();
  if (!db) return true;

  return new Promise((resolve) => {
    try {
      const hasMeta = db.objectStoreNames.contains(DB_META_STORE);
      const stores = hasMeta ? [DB_STORE, DB_META_STORE] : [DB_STORE];
      const tx = db.transaction(stores, "readwrite");
      tx.objectStore(DB_STORE).clear();
      if (hasMeta) tx.objectStore(DB_META_STORE).clear();
      tx.oncomplete = () => resolve(true);
      tx.onerror = () => resolve(false);
      tx.onabort = () => resolve(false);
    } catch (_) {
      resolve(false);
    }
  });
}

// ============================================================================
// MEMORY LRU CACHE MANAGEMENT
// ============================================================================

function getFromMemoryCache(slug) {
  if (!STATE.shardCache.has(slug)) return null;
  const shard = STATE.shardCache.get(slug);
  // Refresh LRU recency
  STATE.shardCache.delete(slug);
  STATE.shardCache.set(slug, shard);
  return shard;
}

function putInMemoryCache(slug, shard) {
  if (STATE.shardCache.has(slug)) {
    STATE.shardCache.delete(slug);
  }
  STATE.shardCache.set(slug, shard);
  // Evict oldest non-constitution shard if exceeding memory cap (data stays in IDB)
  while (STATE.shardCache.size > MAX_MEMORY_SHARDS) {
    let victim = null;
    for (const key of STATE.shardCache.keys()) {
      if (key !== "constitution" && key !== slug) {
        victim = key;
        break;
      }
    }
    if (!victim) break;
    STATE.shardCache.delete(victim);
  }
}

// ============================================================================
// RESILIENT FETCH + NATIVE GZIP DECOMPRESSION
// ============================================================================

function resolveAssetUrls(relPath) {
  const cleanRel = String(relPath || "").replace(/^\.?\//, "");
  const remoteUrl = new URL(cleanRel, REMOTE_BASE_URL).href;
  const urls = [];

  if (STATE.baseUrl && /^https?:\/\//i.test(STATE.baseUrl)) {
    try {
      const normalizedBase = STATE.baseUrl.endsWith("/")
        ? STATE.baseUrl
        : new URL("./", STATE.baseUrl).href;
      const primary = new URL(cleanRel, normalizedBase).href;
      urls.push(primary);
    } catch (_) {
      // Ignore malformed baseUrl
    }
  } else if (typeof self !== "undefined" && self.location && /^https?:$/i.test(self.location.protocol)) {
    try {
      // Worker script lives at <site>/assets/search-worker.js, so ../ resolves to <site>/
      const siteRoot = new URL("../", self.location.href).href;
      urls.push(new URL(cleanRel, siteRoot).href);
    } catch (_) {
      // Ignore
    }
  }

  if (urls.indexOf(remoteUrl) === -1) {
    urls.push(remoteUrl);
  }
  return urls;
}

async function decompressJsonBuffer(buf) {
  const bytes = buf instanceof Uint8Array ? buf : new Uint8Array(buf);
  if (bytes.length >= 2 && bytes[0] === 0x1f && bytes[1] === 0x8b) {
    if (typeof DecompressionStream !== "function") {
      throw new Error("Your browser does not support built-in gzip decompression. Please use a modern Chrome, Safari, Edge, or Firefox browser.");
    }
    const ds = new DecompressionStream("gzip");
    const stream = new Blob([bytes]).stream().pipeThrough(ds);
    const text = await new Response(stream).text();
    return JSON.parse(text);
  }
  const text = new TextDecoder("utf-8").decode(bytes);
  return JSON.parse(text);
}

async function fetchGzipJson(relPath) {
  const urls = resolveAssetUrls(relPath);
  let lastError = null;

  for (let i = 0; i < urls.length; i++) {
    try {
      const resp = await fetch(urls[i]);
      if (!resp || !resp.ok) {
        lastError = new Error(`HTTP ${resp ? resp.status : "error"} while fetching ${relPath}`);
        continue;
      }
      const buf = await resp.arrayBuffer();
      return await decompressJsonBuffer(buf);
    } catch (err) {
      lastError = err;
    }
  }
  throw lastError || new Error(`Failed to fetch ${relPath}`);
}

async function ensureGlobalIndexLoaded(emit) {
  if (STATE.globalIndex) return STATE.globalIndex;
  if (STATE.globalIndexPromise) return STATE.globalIndexPromise;

  STATE.globalIndexPromise = (async () => {
    try {
      const cached = await idbGetRecord(GLOBAL_INDEX_KEY, STATE.version);
      if (cached && cached.data && Array.isArray(cached.data.shards)) {
        STATE.globalIndex = prepareGlobalIndex(cached.data);
        if (emit) {
          emit({
            type: "global-index-ready",
            version: STATE.globalIndex.version || STATE.version,
            totalActs: (STATE.globalIndex.acts || []).length,
            totalKeywords: (STATE.globalIndex._keywordKeys || []).length,
            source: "indexeddb"
          });
        }
        return STATE.globalIndex;
      }
    } catch (_) {
      // Ignore cache lookup failure
    }

    try {
      const raw = await fetchGzipJson("data/global-index.json.gz");
      STATE.globalIndex = prepareGlobalIndex(raw);
      idbPutRecord(GLOBAL_INDEX_KEY, raw, STATE.version, 0).catch(() => {});
      if (emit) {
        emit({
          type: "global-index-ready",
          version: STATE.globalIndex.version || STATE.version,
          totalActs: (STATE.globalIndex.acts || []).length,
          totalKeywords: (STATE.globalIndex._keywordKeys || []).length,
          source: "network"
        });
      }
      return STATE.globalIndex;
    } catch (_) {
      // Non-fatal: cross-jurisdiction suggestions remain optional if offline without index
      return null;
    } finally {
      STATE.globalIndexPromise = null;
    }
  })();

  return STATE.globalIndexPromise;
}

async function ensureShardLoaded(slug, reqId, emit) {
  const mem = getFromMemoryCache(slug);
  if (mem) {
    return { shard: mem, source: "memory" };
  }

  if (STATE.inFlightLoads.has(slug)) {
    return STATE.inFlightLoads.get(slug);
  }

  const loadPromise = (async () => {
    const meta = getShardMeta(slug);
    const relPath = (meta && meta.file) ? meta.file : `data/shards/${slug}.json.gz`;

    // 1) Try IndexedDB cache
    if (emit) emit({ type: "shard-progress", reqId, slug, stage: "cache" });
    const cached = await idbGetRecord(slug, STATE.version);
    if (cached && cached.data && Array.isArray(cached.data.rows)) {
      if (emit) emit({ type: "shard-progress", reqId, slug, stage: "indexing" });
      const hydrated = precomputeShardOrder(cached.data, slug);
      putInMemoryCache(slug, hydrated);
      return { shard: hydrated, source: "indexeddb" };
    }

    // 2) Fetch over network (or Service Worker Cache-First) + gunzip
    if (emit) emit({ type: "shard-progress", reqId, slug, stage: "downloading" });
    const raw = await fetchGzipJson(relPath);
    if (!raw || !Array.isArray(raw.rows)) {
      throw new Error(`Invalid shard format for "${slug}"`);
    }

    // 3) Persist raw JSON to IndexedDB asynchronously (non-blocking) + precompute search index
    if (emit) emit({ type: "shard-progress", reqId, slug, stage: "indexing" });
    idbPutRecord(slug, raw, STATE.version, raw.rows.length).catch(() => {});
    const hydrated = precomputeShardOrder(raw, slug);
    putInMemoryCache(slug, hydrated);
    return { shard: hydrated, source: "network" };
  })();

  STATE.inFlightLoads.set(slug, loadPromise);
  try {
    return await loadPromise;
  } finally {
    STATE.inFlightLoads.delete(slug);
  }
}

// ============================================================================
// WORKER MESSAGE PROTOCOL DISPATCHER
// ============================================================================

function nowMs() {
  return (typeof performance !== "undefined" && typeof performance.now === "function")
    ? performance.now()
    : Date.now();
}

async function handleMessage(msg, emit) {
  if (!msg || typeof msg !== "object") return;
  const reqId = msg.reqId !== undefined ? msg.reqId : null;
  const type = msg.type;

  try {
    if (type === "init") {
      const prevVersion = STATE.version;
      const patch = {
        manifest: msg.manifest || STATE.manifest,
        jurisdictions: msg.jurisdictions || STATE.jurisdictions,
        baseUrl: msg.baseUrl !== undefined ? msg.baseUrl : STATE.baseUrl,
        version: msg.version !== undefined ? msg.version : undefined
      };
      if (msg.globalIndex !== undefined) {
        patch.globalIndex = msg.globalIndex;
      }
      setState(patch);

      if (prevVersion && STATE.version && prevVersion !== STATE.version) {
        STATE.shardCache.clear();
        if (msg.globalIndex === undefined) STATE.globalIndex = null;
      }

      const status = await idbPruneStaleAndGetStatus(STATE.version);

      // Non-blocking background load of global cross-jurisdiction index
      if (!STATE.globalIndex) {
        ensureGlobalIndexLoaded(emit).catch(() => {});
      }

      emit({
        type: "ready",
        reqId,
        version: STATE.version,
        cachedSlugs: status.cachedSlugs,
        totalCachedChecks: status.totalCachedChecks,
        idbAvailable: !STATE.idbDisabled
      });
      return;
    }

    if (type === "load-shard") {
      const t0 = nowMs();
      const slug = String(msg.slug || "constitution");
      const { shard, source } = await ensureShardLoaded(slug, reqId, emit);
      const meta = getShardMeta(slug);
      emit({
        type: "shard-loaded",
        reqId,
        slug,
        count: (shard.rows || []).length,
        source,
        meta,
        elapsedMs: Math.round((nowMs() - t0) * 10) / 10
      });
      return;
    }

    if (type === "query") {
      const t0 = nowMs();
      const slug = String(msg.slug || "constitution");
      const query = String(msg.query || "");
      const kind = String(msg.kind || "all");
      const provisoOnly = Boolean(msg.provisoOnly);
      const nonObstanteOnly = Boolean(msg.nonObstanteOnly);
      const pageSize = Math.max(1, Math.min(200, parseInt(msg.pageSize, 10) || DEFAULT_PAGE_SIZE));
      const requestedPage = Math.max(1, parseInt(msg.page, 10) || 1);

      const { shard } = await ensureShardLoaded(slug, reqId, emit);
      const meta = getShardMeta(slug);
      const { matched, kindCounts } = filterMillionWithFacets(
        shard,
        query,
        kind,
        provisoOnly,
        nonObstanteOnly
      );

      const total = matched.length;
      const totalShard = (shard.rows || []).length;
      const totalPages = Math.max(1, Math.ceil(total / pageSize));
      const page = Math.min(totalPages, requestedPage);
      const startIdx = (page - 1) * pageSize;
      const endIdx = Math.min(total, startIdx + pageSize);

      const items = new Array(endIdx - startIdx);
      for (let i = startIdx; i < endIdx; i++) {
        items[i - startIdx] = buildPlainCardData(shard, matched[i], meta, slug);
      }

      const crossMatches = (query.trim().length >= 2 && STATE.globalIndex)
        ? findCrossJurisdictionMatches(STATE.globalIndex, query, slug, 6)
        : [];

      emit({
        type: "query-result",
        reqId,
        slug,
        query,
        kind,
        total,
        totalShard,
        page,
        pageSize,
        totalPages,
        items,
        kindCounts,
        crossMatches,
        meta,
        elapsedMs: Math.round((nowMs() - t0) * 10) / 10
      });
      return;
    }

    if (type === "get-card") {
      const slug = String(msg.slug || "constitution");
      const rowIdx = parseInt(msg.rowIdx, 10);
      const { shard } = await ensureShardLoaded(slug, reqId, emit);
      if (!Number.isInteger(rowIdx) || rowIdx < 0 || rowIdx >= (shard.rows || []).length) {
        emit({
          type: "error",
          reqId,
          forType: "get-card",
          slug,
          message: `Rule row ${msg.rowIdx} was not found in "${slug}".`
        });
        return;
      }
      const meta = getShardMeta(slug);
      const card = buildPlainCardData(shard, rowIdx, meta, slug);
      emit({
        type: "card-detail",
        reqId,
        slug,
        rowIdx,
        meta,
        card
      });
      return;
    }

    if (type === "global-search") {
      const t0 = nowMs();
      const query = String(msg.query || "");
      const limit = Math.max(1, Math.min(50, parseInt(msg.limit, 10) || 12));
      const idx = await ensureGlobalIndexLoaded(emit);
      const res = idx
        ? searchGlobalIndex(idx, query, { jurisLimit: limit, actsLimit: 20 })
        : { jurisdictions: [], acts: [] };
      emit({
        type: "global-search-result",
        reqId,
        query,
        jurisdictions: res.jurisdictions,
        acts: res.acts,
        elapsedMs: Math.round((nowMs() - t0) * 10) / 10
      });
      return;
    }

    if (type === "cache-status") {
      const status = await idbPruneStaleAndGetStatus(STATE.version);
      emit({
        type: "cache-status",
        reqId,
        version: STATE.version,
        cachedSlugs: status.cachedSlugs,
        memorySlugs: Array.from(STATE.shardCache.keys()),
        totalCachedChecks: status.totalCachedChecks,
        idbAvailable: !STATE.idbDisabled
      });
      return;
    }

    if (type === "clear-cache") {
      const cleared = await idbClearAll();
      emit({
        type: "cache-cleared",
        reqId,
        cleared,
        cachedSlugs: [],
        totalCachedChecks: 0
      });
      return;
    }

    emit({
      type: "error",
      reqId,
      forType: type,
      message: `Unknown worker message type: "${type}"`
    });
  } catch (err) {
    emit({
      type: "error",
      reqId,
      forType: type,
      slug: msg.slug,
      message: (err && err.message) ? err.message : String(err)
    });
  }
}

function handleWorkerMessage(event) {
  handleMessage(event && event.data, (payload) => self.postMessage(payload));
}

if (
  typeof self !== "undefined" &&
  typeof self.onmessage !== "undefined" &&
  typeof self.postMessage === "function"
) {
  self.onmessage = handleWorkerMessage;
}

if (typeof module !== "undefined" && module.exports) {
  module.exports = {
    DB_NAME,
    DB_VERSION,
    DB_STORE,
    DB_META_STORE,
    REMOTE_BASE_URL,
    DEFAULT_PAGE_SIZE,
    SHARD_TO_JURIS,
    REGULATOR_PORTALS,
    MIL_KIND_ORDER,
    KIND_PLAIN,
    LEGALESE_MAP,
    FLAGSHIP_CITIZEN_ACT_RE,
    US_TO_UK_SPELLING,
    LEGAL_CONCEPT_EXPANSIONS,
    normalizeLegalQuery,
    expandLegalQuery,
    scoreRowRelevance,
    computeManifestVersion,
    cleanRawLegalText,
    simplifyLegalese,
    truncateWords,
    formatLawCitation,
    isGoodWho,
    getJurisAndPortal,
    precomputeShardOrder,
    buildPlainCardData,
    filterMillion,
    filterMillionWithFacets,
    prepareGlobalIndex,
    searchGlobalIndex,
    findCrossJurisdictionMatches,
    decompressJsonBuffer,
    resolveAssetUrls,
    setState,
    getState,
    handleMessage
  };
}

