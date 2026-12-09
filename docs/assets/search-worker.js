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
  [/\bfor the avoidance of doubt,?\s*it is hereby declared that\b/gi, "to make it clear,"],
  [/\bwithout prejudice to the generality of the foregoing\b/gi, "without limiting the general rule above"],
  [/\bwithout prejudice to the provisions contained in\b/gi, "without taking away the rules in"],
  [/\bwithout prejudice to\b/gi, "without taking away"],
  [/\bsubject to the provisions of\b/gi, "following the rules of"],
  [/\bsave as otherwise provided\b/gi, "unless stated otherwise"],
  [/\bsave as expressly provided\b/gi, "unless clearly stated otherwise"],
  [/\bprovided further that\b/gi, "Extra condition:"],
  [/\bprovided also that\b/gi, "Extra condition:"],
  [/\bprovided always that\b/gi, "Important condition:"],
  [/\bprovided that\b/gi, "Exception / condition:"],
  [/\bshall be punishable with imprisonment for a term which may extend to\b/gi, "can be punished with jail up to"],
  [/\bimprisonment for a term which may extend to\b/gi, "jail up to"],
  [/\bimprisonment for a term which shall not be less than\b/gi, "mandatory jail of at least"],
  [/\bwith fine which may extend to\b/gi, "with a fine up to"],
  [/\bfine which may extend to\b/gi, "a fine up to"],
  [/\bshall be punishable with\b/gi, "can be punished with"],
  [/\bshall be liable to\b/gi, "can face"],
  [/\bshall not be deemed to be\b/gi, "will NOT count as"],
  [/\bshall be deemed to be\b/gi, "is legally treated as"],
  [/\bbe deemed to be\b/gi, "count as"],
  [/\bshall be entitled to\b/gi, "has the legal right to"],
  [/\bshall not be disqualified\b/gi, "cannot be disqualified"],
  [/\bnothing in (this [a-zA-Z\-]{2,20}|any [a-zA-Z\-]{2,20}(?:\s+[a-zA-Z\-]{2,20}){0,2})\s+shall\b/gi, "nothing in $1 can"],
  [/\bno person shall\b/gi, "nobody is allowed to"],
  [/\bno citizen shall\b/gi, "no citizen can"],
  [/\bno ([a-zA-Z\-]{2,25}(?:\s+[a-zA-Z\-]{1,20}){0,3})\s+shall\b/gi, "no $1 can"],
  [/\bshall not\b/gi, "must NOT"],
  [/\bshall\b/gi, "must"],
  [/\bmay,\s*by notification in the official gazette,\s*/gi, "can officially announce and "],
  [/\bby notification in the official gazette\b/gi, "by official government notice"],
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
  [/\bthereby\b/gi, "by doing that"],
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
  [/\bex-officio\b/gi, "by holding that official post"],
  [/\bpro rata\b/gi, "in proportion"],
  [/\bmutually\b/gi, "together"]
];

const FLAGSHIP_CITIZEN_ACT_RE = /(bharatiya nagarik suraksha|bharatiya nyaya sanhita|bharatiya sakshya|right to information|motor vehicles act|passports act|consumer protection act|prevention of corruption|aadhaar|domestic violence|digital personal data|income-tax|goods and services tax|electricity act|code on wages|minimum wages|maternity benefit|free and compulsory education|real estate \(regulation|negotiable instruments|indian contract act|transfer of property|maintenance and welfare of parents|payment of gratuity|sexual harassment|protection of children from sexual|food safety and standards)/i;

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

  return s.replace(/\s+/g, " ").trim();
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
    .replace(/([,;:])([A-Za-z])/g, "$1 $2")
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
  if (!str || str.length <= maxLen) return str;
  const cut = str.slice(0, maxLen);
  const sp = cut.lastIndexOf(" ");
  return (sp > maxLen * 0.55 ? cut.slice(0, sp) : cut).replace(/[,;:\-—\s]+$/, "") + "…";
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

  const kp = KIND_PLAIN[kind] || KIND_PLAIN.other;
  const citation = formatLawCitation(actTitle, secNum, pathStr, slug);
  const jp = getJurisAndPortal(slug, meta || getShardMeta(slug));

  const rawWhat = String(what || "").trim();
  const rawQuote = String(quote || "").trim();
  const bestRaw = (rawQuote.length >= rawWhat.length && rawQuote.length > 15)
    ? rawQuote
    : (rawWhat || rawQuote || actTitle);
  const exactQuote = rawQuote || rawWhat || actTitle;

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
  } else if (kind === "prohibition") {
    whatToSay = `Sir/Ma'am, under ${citation}, this is not allowed by active Indian law. If you believe an exception applies, please show me the written rule or give me your order in writing with your name and designation.`;
  } else if (kind === "right") {
    whatToSay = `Sir/Ma'am, ${citation} gives me a clear legal right here. Please process this as per law, or give me a written refusal stating the exact legal reason so I can review it.`;
  } else if (kind === "duty" || kind === "procedure") {
    whatToSay = `Sir/Ma'am, ${citation} sets a mandatory legal rule and process that must be followed. Could you please give me an acknowledgement receipt or put any objection in writing?`;
  } else if (kind === "penalty") {
    whatToSay = `Sir/Ma'am, ${citation} sets a specific legal penalty — please issue an official written notice or receipt citing the exact section and your name and ID. I will not pay anything without an official receipt.`;
  } else if (kind === "power") {
    whatToSay = `Sir/Ma'am, I respect your authority under ${citation}, which defines the exact limits of this power. Please provide the written order or official record showing how this rule applies to my case.`;
  } else if (kind === "exemption") {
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
  if (data._rowDictKeys) return;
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

  const rowDict = new Map();
  for (let pos = 0; pos < n; pos++) {
    const i = order ? order[pos] : pos;
    const r = rows[i];
    ordAct[pos] = r[0] || 0;
    ordKind[pos] = r[3] || 0;
    ordFlags[pos] = r[8] || 0;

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

  const rowDictKeys = new Array(rowDict.size);
  const rowDictVals = new Array(rowDict.size);
  let kIdx = 0;
  for (const [k, v] of rowDict) {
    rowDictKeys[kIdx] = k;
    rowDictVals[kIdx] = v;
    kIdx++;
  }

  const actDictKeys = new Array(actDict.size);
  const actDictVals = new Array(actDict.size);
  kIdx = 0;
  for (const [k, v] of actDict) {
    actDictKeys[kIdx] = k;
    actDictVals[kIdx] = v;
    kIdx++;
  }

  data._ordAct = ordAct;
  data._ordKind = ordKind;
  data._ordFlags = ordFlags;
  data._rowDictKeys = rowDictKeys;
  data._rowDictVals = rowDictVals;
  data._actDictKeys = actDictKeys;
  data._actDictVals = actDictVals;
  data._posMarkBuf = new Uint8Array(n);
  data._actHitBuf = new Uint8Array(acts.length);
}

function precomputeShardOrder(data, slug) {
  const rows = (data && data.rows) || [];
  const acts = (data && data.acts) || [];
  const kinds = getManifestKinds();
  const resolvedSlug = slug || (data && data.slug) || "";

  if (!data._actsLower || data._actsLower.length !== acts.length) {
    const actsLower = new Array(acts.length);
    for (let a = 0; a < acts.length; a++) {
      actsLower[a] = String(acts[a] || "").toLowerCase();
    }
    data._actsLower = actsLower;
  }

  const actBoost = new Int32Array(acts.length);
  if (resolvedSlug === "central") {
    for (let a = 0; a < acts.length; a++) {
      if (FLAGSHIP_CITIZEN_ACT_RE.test(acts[a] || "")) {
        actBoost[a] = -1500;
      }
    }
  }

  const n = rows.length;
  const scores = new Int32Array(n);

  for (let i = 0; i < n; i++) {
    const r = rows[i];
    const k = kinds[r[3]] || "other";
    const kp = KIND_PLAIN[k] || KIND_PLAIN.other;
    let score = kp.rank * 100 + (actBoost[r[0]] || 0);
    const text = r[6] || r[5] || "";

    if (text.length < 40) score += 800;
    if (/^(1\.\s*Short title|Short title|2\.\s*Definitions|In this Act, unless|Amendment of)/i.test(text)) {
      score += 1200;
    }

    if (resolvedSlug === "constitution") {
      const m = String(r[1] || "").match(/^(\d+)/);
      const art = m ? parseInt(m[1], 10) : 999;
      if (art >= 14 && art <= 32) {
        score -= 2000;
        score += art * 2;
      } else if (art >= 12 && art <= 51) {
        score -= 1000;
      }
    }
    scores[i] = score;
  }

  const order = new Int32Array(n);
  for (let i = 0; i < n; i++) order[i] = i;
  order.sort((a, b) => scores[a] - scores[b] || a - b);

  data._order = order;
  buildShardSearchIndex(data);
  return data;
}

function rowMatchesExactTokens(r, actL, tokens) {
  const secL = String(r[1] || "").toLowerCase();
  const whoL = String(r[4] || "").toLowerCase();
  const whatL = String(r[5] || "").toLowerCase();
  const quoteL = String(r[6] || "").toLowerCase();
  for (let t = 0; t < tokens.length; t++) {
    const tok = tokens[t];
    if (
      actL.indexOf(tok) === -1 &&
      secL.indexOf(tok) === -1 &&
      whoL.indexOf(tok) === -1 &&
      whatL.indexOf(tok) === -1 &&
      quoteL.indexOf(tok) === -1
    ) {
      return false;
    }
  }
  return true;
}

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
  const q = String(query || "").trim().toLowerCase();
  const tokens = q ? q.split(/\s+/).filter(Boolean) : [];
  const tokLen = tokens.length;
  const matched = [];
  const rawKindCounts = new Int32Array(kinds.length);
  let totalAll = 0;

  if (tokLen === 0) {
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
  } else if (shardData._rowDictKeys) {
    // Ultra-fast exact-substring inverted word dictionary lookup (< 15ms across 137k rows)
    const ordAct = shardData._ordAct;
    const ordKind = shardData._ordKind;
    const ordFlags = shardData._ordFlags;
    const rowDictKeys = shardData._rowDictKeys;
    const rowDictVals = shardData._rowDictVals;
    const actDictKeys = shardData._actDictKeys;
    const actDictVals = shardData._actDictVals;
    const posMarkBuf = shardData._posMarkBuf;
    const actHitBuf = shardData._actHitBuf;

    let usedIndex = false;
    let expectedCount = 0;
    let needExactVerify = false;
    posMarkBuf.fill(0);

    for (let t = 0; t < tokLen; t++) {
      const tok = tokens[t];
      const parts = tok.match(/[a-z0-9]{2,}/g);
      if (!parts || !parts.length || expectedCount >= 250) {
        needExactVerify = true;
        continue;
      }
      if (parts.length > 1 || parts[0].length !== tok.length) {
        needExactVerify = true;
      }

      // Narrow using the longest alphanumeric substring of this token
      let bestPart = parts[0];
      for (let p = 1; p < parts.length; p++) {
        if (parts[p].length > bestPart.length) bestPart = parts[p];
      }

      const prevExpected = expectedCount;
      expectedCount++;
      usedIndex = true;

      // 1) Mark matching Act indices
      actHitBuf.fill(0);
      let anyActHit = false;
      for (let k = 0; k < actDictKeys.length; k++) {
        if (actDictKeys[k].indexOf(bestPart) !== -1) {
          const list = actDictVals[k];
          for (let j = 0; j < list.length; j++) actHitBuf[list[j]] = 1;
          anyActHit = true;
        }
      }

      // 2) Mark matching ordered row positions from row dictionary
      for (let k = 0; k < rowDictKeys.length; k++) {
        if (rowDictKeys[k].indexOf(bestPart) !== -1) {
          const list = rowDictVals[k];
          if (prevExpected === 0) {
            for (let j = 0; j < list.length; j++) posMarkBuf[list[j]] = 1;
          } else {
            for (let j = 0; j < list.length; j++) {
              const p = list[j];
              if (posMarkBuf[p] === prevExpected) posMarkBuf[p] = expectedCount;
            }
          }
        }
      }

      // 3) Upgrade rows whose Act title matched this token
      if (anyActHit) {
        if (prevExpected === 0) {
          for (let pos = 0; pos < n; pos++) {
            if (actHitBuf[ordAct[pos]]) posMarkBuf[pos] = 1;
          }
        } else {
          for (let pos = 0; pos < n; pos++) {
            if (posMarkBuf[pos] === prevExpected && actHitBuf[ordAct[pos]]) {
              posMarkBuf[pos] = expectedCount;
            }
          }
        }
      }
    }

    for (let pos = 0; pos < n; pos++) {
      if (usedIndex && posMarkBuf[pos] !== expectedCount) continue;
      const fl = ordFlags[pos];
      if (provisoOnly && (fl & 2) === 0) continue;
      if (nonObstanteOnly && (fl & 4) === 0) continue;

      const i = order ? order[pos] : pos;
      if (needExactVerify) {
        const actL = actsLower[ordAct[pos]] || "";
        if (!rowMatchesExactTokens(rows[i], actL, tokens)) continue;
      }

      const rk = ordKind[pos];
      totalAll++;
      if (rk < rawKindCounts.length) rawKindCounts[rk]++;
      if (kindIdx === -1 || rk === kindIdx) matched.push(i);
    }
  } else {
    // Fallback if shard was passed raw without precomputeShardOrder
    for (let pos = 0; pos < n; pos++) {
      const i = order ? order[pos] : pos;
      const r = rows[i];
      const fl = r[8] || 0;
      if (provisoOnly && (fl & 2) === 0) continue;
      if (nonObstanteOnly && (fl & 4) === 0) continue;

      const actL = actsLower[r[0]] || "";
      if (!rowMatchesExactTokens(r, actL, tokens)) continue;

      const rk = r[3];
      totalAll++;
      if (rk >= 0 && rk < rawKindCounts.length) rawKindCounts[rk]++;
      if (kindIdx === -1 || rk === kindIdx) matched.push(i);
    }
  }

  kindCounts.all = totalAll;
  for (let k = 0; k < kinds.length; k++) {
    kindCounts[kinds[k]] = rawKindCounts[k];
  }

  return { matched, kindCounts };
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

  const q = String(query || "").trim().toLowerCase();
  if (!q || q.length < 2) {
    return { jurisdictions: [], acts: [] };
  }

  const rawTokens = q.split(/\s+/).filter(t => t.length >= 2);
  if (!rawTokens.length) {
    return { jurisdictions: [], acts: [] };
  }

  const shards = globalIndex.shards;
  const numShards = shards.length;
  const keywords = globalIndex.keywords || {};
  const keywordKeys = globalIndex._keywordKeys || Object.keys(keywords);
  const acts = globalIndex.acts || [];
  const actsLower = globalIndex._actsLower || acts.map(a => String((a && a[1]) || "").toLowerCase());

  const kwMatchedTokens = new Uint16Array(numShards);
  const kwCountMin = new Int32Array(numShards);
  const kwCountSum = new Int32Array(numShards);
  const actNormCounts = new Int32Array(numShards);
  const actHitCounts = new Int32Array(numShards);

  // 1) Inverted keyword index lookup across all 50 shards
  for (let t = 0; t < rawTokens.length; t++) {
    const clean = rawTokens[t].replace(/^[^a-z0-9]+|[^a-z0-9]+$/g, "");
    if (clean.length < 2) continue;

    let postings = keywords[clean];
    if (!postings) {
      const stemmed = stemToken(clean);
      if (stemmed !== clean && keywords[stemmed]) {
        postings = keywords[stemmed];
      }
    }
    if (!postings && clean.length >= 4) {
      // Prefix fallback for partial words like "corrupt" -> "corruption"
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
        } else if (cnt < kwCountMin[sIdx]) {
          kwCountMin[sIdx] = cnt;
        }
        kwCountSum[sIdx] += cnt;
        kwMatchedTokens[sIdx]++;
      }
    }
  }

  // 2) Full Act-title scan across all 50 shards (AND match on all query tokens)
  const matchedActs = [];
  const firstTok = rawTokens[0];
  for (let a = 0; a < acts.length; a++) {
    const titleL = actsLower[a];
    if (titleL.indexOf(firstTok) === -1) continue;
    let allOk = true;
    for (let t = 1; t < rawTokens.length; t++) {
      if (titleL.indexOf(rawTokens[t]) === -1) {
        allOk = false;
        break;
      }
    }
    if (!allOk) continue;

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

  matchedActs.sort((a, b) =>
    (b.binding ? 1 : 0) - (a.binding ? 1 : 0) ||
    tierRank(a.tier) - tierRank(b.tier) ||
    b.normCount - a.normCount
  );

  // 3) Rank jurisdictions combining keyword + Act title evidence
  const jurisdictions = [];
  for (let sIdx = 0; sIdx < numShards; sIdx++) {
    const sh = shards[sIdx];
    if (!sh) continue;
    if (excludeSlug && sh.slug === excludeSlug) continue;
    const kwToks = kwMatchedTokens[sIdx];
    const actHits = actHitCounts[sIdx];
    if (kwToks === 0 && actHits === 0) continue;

    const estKwCount = kwToks > 0 ? kwCountMin[sIdx] : 0;
    const count = Math.max(estKwCount, actNormCounts[sIdx], actHits);
    const binding = sh.binding !== false;

    jurisdictions.push({
      slug: sh.slug,
      label: sh.label,
      tier: sh.tier || "other",
      binding,
      count,
      actHits,
      _kwToks: kwToks,
      _kwSum: kwCountSum[sIdx]
    });
  }

  jurisdictions.sort((a, b) =>
    (b.binding ? 1 : 0) - (a.binding ? 1 : 0) ||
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
