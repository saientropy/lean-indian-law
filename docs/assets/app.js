/* ============================================================================
 * Is It Legal? India — Production Frontend Application Controller
 * (docs/assets/app.js)
 *
 * Zero-dependency, strictly escaped, event-delegated controller powering:
 *   - Dual-view Anduril Router (landing <-> workspace + deep-link hashes)
 *   - Hero Command Search + 6 Top Rights + Mobile '+' Fullscreen Drawer
 *   - Panel 1: Common Traps (Lean-verified checks, 100%-recall synonym search)
 *   - Panel 2: Every Law in India (1,162,516+ binding + 28,857 advisory via Worker)
 *   - Panel 3: File RTI (s. 6(1) & s. 19(1) + 1-Click UPI Payment & QR Engine)
 *   - Panel 4: Bribe Shield (Timezone-safe 7-day PC Act s. 8(1) & 7 forums)
 *   - Panel 5: Old & Struck-Down Laws (45 repealed provisions, mobile stacked)
 * ============================================================================ */

(function () {
  "use strict";

  const REMOTE_BASE_URL = "https://saientropy.github.io/lean-indian-law/";
  const WORKER_SCRIPT = "assets/search-worker.js?v=02c0f33e";
  const AI_WORKER_SCRIPT = "assets/ai-worker.js?v=02c0f33e";
  const LEAN_RULES_PROOF_URL = "https://github.com/saientropy/lean-indian-law/blob/main/IndianLaw/CitizenRights/Rules.lean";
  const LEAN_MILLION_PROOF_URL = "https://github.com/saientropy/lean-indian-law/blob/main/IndianLaw/Rules/MillionChecks.lean";

  const MIL_PAGE_SIZE = 40;
  const PANELS = ["checker", "million", "rti", "corruption", "repealed"];
  const TOOL_TITLES = {
    checker: "Common Traps",
    million: "Every Law in India",
    rti: "File a ₹10 RTI",
    corruption: "Bribe Shield",
    repealed: "Old & Struck-Down Laws"
  };

  const IN_PAGE_ANCHORS = new Set(["main-content", "rti-doc-col", "rti-form-col"]);

  const RTI_DRAFT_KEY = "lil_rti_draft_v2";
  const COR_DRAFT_KEY = "lil_cor_draft_v2";

  const DEFAULT_CENTRAL_RTI_AUTHORITY = "Central Public Information Officer (CPIO), Ministry / Central Dept.";
  const DEFAULT_STATE_RTI_AUTHORITY = "Regional Transport Office (RTO) / Municipal Corporation";
  const DEFAULT_RTI_AUTHORITY = DEFAULT_CENTRAL_RTI_AUTHORITY;
  const DEFAULT_RTI_QUESTIONS = [
    "Certified copy of the Citizen Charter / statutory timeline governing this service or action.",
    "Certified copy of all file notings, inspection reports, and orders recorded on my application / matter from submission till date.",
    "Name, designation, and official contact of the officer(s) responsible for handling this matter and the First Appellate Authority.",
    "Certified copy of the specific rule, notification, or circular under which the oral demand / refusal was made."
  ];

  const DEPT_ORDER = [
    ["all", "All Departments"],
    ["rto", "RTO & Traffic"],
    ["passport", "Passport & Police Verif."],
    ["police", "Police, FIR & Arrest"],
    ["land", "Municipal, Land & Registry"],
    ["tax", "Income Tax & GST"],
    ["banking", "Banks & Recovery Agents"],
    ["consumer", "Electricity, Telecom & Consumer"],
    ["institutions", "Colleges, Hospitals & Aadhaar"],
    ["corruption", "Bribery & RTI Refusals"]
  ];

  const MIL_KIND_ORDER = [
    "prohibition", "right", "penalty", "duty", "exemption", "power",
    "permission", "procedure", "appropriation", "definition", "effect",
    "establishment", "purpose", "other"
  ];

  const MIL_KIND_LABELS = {
    prohibition: "Not Allowed / Banned",
    right: "Your Legal Right",
    penalty: "Fine or Jail Punishment",
    duty: "Must Do (Mandatory Rule)",
    exemption: "Exception / Not Required",
    power: "What Authorities Can Do",
    permission: "Allowed by Law",
    procedure: "Official Steps / Process",
    appropriation: "Govt Money / Budget Rule",
    definition: "What a Word Means",
    effect: "How This Law Applies",
    establishment: "Govt Body Created",
    purpose: "About This Law",
    other: "Other Legal Rules"
  };

  const JURIS_SHORT_LABELS = {
    constitution: "Constitution of India",
    central: "Central Acts",
    "state-andaman-nicobar": "Andaman & Nicobar",
    "state-dadra-nagar-haveli": "DNH & DD",
    "state-delhi": "Delhi",
    "state-jammu-kashmir": "Jammu & Kashmir",
    "reg-rbi": "RBI",
    "reg-sebi": "SEBI",
    "reg-cbic": "CBIC",
    "reg-state-gst": "State GST",
    "reg-mca": "MCA",
    "reg-irdai": "IRDAI",
    "reg-trai": "TRAI",
    "reg-dgft": "DGFT",
    "reg-cpcb": "CPCB",
    "reg-dfs": "DFS",
    "reg-moefcc": "MoEFCC",
    "reg-law-commission": "Law Commission"
  };

  const REGULATOR_ORDER = [
    "reg-rbi", "reg-sebi", "reg-cbic", "reg-state-gst", "reg-mca", "reg-irdai",
    "reg-trai", "reg-dgft", "reg-cpcb", "reg-dfs", "reg-moefcc", "reg-law-commission"
  ];

  const US_TO_UK_SPELLING = {
    defense: "defence",
    defenses: "defences",
    offense: "offence",
    offenses: "offences",
    license: "licence",
    licenses: "licences",
    labor: "labour",
    breathalyzer: "breathalyser",
    breathalyzers: "breathalysers",
    unauthorized: "unauthorised",
    judgment: "judgement",
    judgments: "judgements",
    aadhar: "aadhaar",
    favor: "favour",
    favors: "favours",
    behavior: "behaviour",
    behaviors: "behaviours",
    center: "centre",
    color: "colour",
    organization: "organisation",
    penalize: "penalise"
  };

  const UK_TO_US_SPELLING = Object.keys(US_TO_UK_SPELLING).reduce(function (acc, us) {
    acc[US_TO_UK_SPELLING[us]] = us;
    return acc;
  }, {});

  const TRAP_PHRASE_MAP = [
    { phrases: ["self defence", "self defense", "private defence", "private defense", "fight back", "defend myself", "protect myself"], ruleIds: ["pol_15"] },
    { phrases: ["free speech", "freedom of speech", "online criticism", "social media criticism", "article 19", "19(1)(a)"], ruleIds: ["pol_16"] },
    { phrases: ["record police", "film police", "video police", "filming police", "recording police", "record cops", "film cops"], ruleIds: ["pol_09"] },
    { phrases: ["right to privacy", "privacy", "phone search", "phone unlock", "browse phone", "check phone", "check my phone", "checking my phone", "whatsapp check", "puttaswamy"], ruleIds: ["pol_17"] },
    { phrases: ["anticipatory bail", "pre arrest bail", "automatic arrest", "arnesh kumar", "bnss 482", "crpc 438"], ruleIds: ["pol_18"] },
    { phrases: ["drunk driving", "drink and drive", "drinking and driving", "dui", "dwi", "breathalyser", "breathalyzer"], ruleIds: ["rto_12"] },
    { phrases: ["hit and run", "good samaritan", "road accident", "accident victim", "help accident"], ruleIds: ["rto_13"] },
    { phrases: ["stalking", "cyber stalking", "cyberstalking", "voyeurism", "online harassment", "eve teasing"], ruleIds: ["pol_19"] },
    { phrases: ["blackmail", "sextortion", "extortion", "deepfake", "morphed photos", "loan app blackmail"], ruleIds: ["pol_20"] },
    { phrases: ["defamation", "honest review", "google review", "truthful review", "customer review", "bad review", "review"], ruleIds: ["cons_17"] },
    { phrases: ["domestic violence", "stridhan", "streedhan", "shared household", "marital home", "pwdva"], ruleIds: ["pol_21"] },
    { phrases: ["cheque bounce", "cheque bounced", "bounced cheque", "dishonoured cheque", "dishonored cheque", "section 138", "ni act 138"], ruleIds: ["bank_10"] },
    { phrases: ["wrong upi", "upi wrong", "wrong account", "upi money sent to wrong", "sent to wrong account"], ruleIds: ["bank_11"] },
    { phrases: ["minimum balance", "min balance", "mab penalty", "zero balance", "bsbd"], ruleIds: ["bank_12"] },
    { phrases: ["school forcing", "buy books", "school books", "school uniform", "tied shop"], ruleIds: ["inst_22"] },
    { phrases: ["marry without parents", "without parents permission", "adult marriage", "love marriage", "interfaith marriage", "inter caste marriage", "special marriage"], ruleIds: ["pol_22"] },
    { phrases: ["landlord enter", "landlord entering", "enter my flat", "entered my flat", "without permission flat"], ruleIds: ["inst_23"] },
    { phrases: ["false 498a", "498a", "bns 85", "false dowry"], ruleIds: ["pol_23"] },
    { phrases: ["pepper spray", "chilli spray", "self defence spray"], ruleIds: ["pol_24"] },
    { phrases: ["notice period", "employment bond", "service bond", "3 months notice", "3 month notice"], ruleIds: ["inst_24"] },
    { phrases: ["stray dog", "dog feeding", "street dog", "abc rules"], ruleIds: ["inst_25"] },
    { phrases: ["file rti", "how to rti", "rti against", "rti application", "rti municipality"], ruleIds: ["corr_03", "corr_04", "corr_08"] }
  ];

  const CONSTITUTIONAL_QUERY_RE = /\b(?:free\s+speech|freedom\s+of\s+speech|right\s+to\s+privacy|right\s+to\s+equality|right\s+to\s+life|personal\s+liberty|fundamental\s+rights?|constitution(?:al)?|preamble|writ\s+petition|habeas\s+corpus|mandamus|article\s*\d+|art\.?\s*\d+)\b/i;

  // Precision stopwords & synonym dictionary for Common Traps
  const SEARCH_STOPWORDS = new Set([
    "a", "an", "the", "is", "are", "am", "was", "were", "be", "been",
    "not", "no", "dont", "don't", "won't", "wont", "my", "me", "i",
    "you", "your", "they", "them", "their", "he", "she", "guy", "man", "person",
    "officer", "official", "to", "for", "of", "in", "on", "at", "by",
    "from", "with", "without", "against", "about", "into", "over", "under",
    "after", "before", "during", "than", "more", "if", "when", "who", "why",
    "where", "which", "what", "how", "can", "could", "should", "would", "will",
    "may", "might", "must", "cant", "can't", "cannot", "won",
    "do", "does", "did", "has", "have", "had", "and", "or", "it", "this", "that",
    "legal", "illegal", "india", "indian", "law", "laws", "rule", "allowed",
    "someone", "somebody", "anyone", "asked", "asking", "told", "telling",
    "want", "wants", "taking", "took", "giving", "give", "given", "getting",
    "refused", "refusing", "returning", "paying", "forcing", "file", "filed",
    "wrong", "sent", "check", "now", "help", "please", "3"
  ]);

  const SEARCH_SYNONYMS = {
    cop: ["police", "traffic", "constable"],
    constable: ["constable", "police", "traffic"],
    thana: ["police", "station", "fir"],
    sho: ["police", "sho", "fir"],
    bike: ["vehicle", "rto", "traffic"],
    car: ["vehicle", "rto"],
    scooter: ["vehicle", "rto"],
    auto: ["vehicle", "rto"],
    key: ["keys", "snatch"],
    keys: ["keys", "snatch"],
    money: ["bribe", "cash"],
    "500": ["bribe", "cash", "spot fine"],
    "1000": ["bribe", "cash"],
    "2000": ["bribe", "cash"],
    chai: ["bribe", "chai pani"],
    pani: ["bribe", "chai pani"],
    light: ["electricity", "power"],
    power: ["electricity", "power"],
    current: ["electricity", "power"],
    bijli: ["electricity", "power"],
    cut: ["disconnection", "disconnects", "power cut"],
    papers: ["property papers", "title deeds", "documents"],
    deeds: ["title deeds", "property papers"],
    registry: ["registry", "sub-registrar", "sale deed"],
    marksheet: ["marksheet", "certificates", "original"],
    marksheets: ["marksheet", "certificates", "original"],
    tc: ["marksheet", "certificates", "original"],
    degree: ["certificates", "college", "university"],
    original: ["original", "certificates"],
    jio: ["telecom", "mnp", "jio"],
    airtel: ["telecom", "mnp", "airtel"],
    vi: ["telecom", "mnp"],
    bsnl: ["telecom", "mnp"],
    sim: ["telecom", "sim", "mnp"],
    port: ["mnp", "porting"],
    porting: ["mnp", "porting"],
    ration: ["ration", "aadhaar", "biometric"],
    fingerprint: ["biometric", "aadhaar"],
    biometric: ["biometric", "aadhaar"],
    raid: ["search", "inspection", "gst raid"],
    drc: ["drc-03"],
    "03": ["drc-03"],
    upi: ["upi", "unauthorized", "unauthorised"],
    fraud: ["fraud", "unauthorized", "unauthorised"],
    scam: ["fraud", "unauthorized", "unauthorised"],
    cibil: ["cibil", "credit"],
    credit: ["credit", "cibil"],
    night: ["sunset", "night"],
    evening: ["sunset", "night"],
    sunset: ["sunset", "night"],
    women: ["woman", "female"],
    woman: ["woman", "female"],
    "24": ["24", "24 hours"],
    hours: ["hours", "24 hours"],
    lawyer: ["lawyer", "advocate"],
    advocate: ["advocate", "lawyer"],
    dead: ["dead body", "deceased"],
    body: ["dead body", "deceased"],
    deceased: ["deceased", "dead body"],
    advance: ["advance", "emergency"],
    deposit: ["deposit", "security deposit", "advance"],
    salary: ["salary", "wages"],
    wages: ["wages", "salary"],
    paying: ["salary", "wages"],
    pf: ["pf", "epf", "provident"],
    epf: ["epf", "pf", "provident"],
    provident: ["provident", "pf", "epf"],
    deposited: ["deposited", "pf", "epf"],
    landlord: ["landlord", "rent", "eviction"],
    rent: ["rent", "landlord", "security deposit"],
    eviction: ["eviction", "landlord"],
    cantonment: ["cantonment", "cantt"],
    filing: ["fir", "register"],
    stuck: ["stalled", "delay", "pending"],
    "21": ["21 days"],
    "30": ["30 days"],
    reply: ["reply", "rti"],
    received: ["rti", "delay"],
    calling: ["calls", "recovery", "harassment"],
    accepted: ["digilocker", "accept"],
    warrant: ["authorization", "warrant", "ins-01"],
    forcing: ["forces", "forced", "coercion"],
    blocking: ["blocks", "mnp"],
    allowing: ["lawyer", "access"],
    returning: ["return", "original"],
    refunding: ["refund", "reverse"],
    fixing: ["fix", "wrong", "credit"],
    defence: ["defence", "defense", "private defence", "self defence"],
    defense: ["defence", "defense", "private defence", "self defence"],
    fight: ["fight back", "self defence", "private defence"],
    speech: ["free speech", "article 19", "criticism"],
    privacy: ["privacy", "phone unlock", "puttaswamy"],
    bail: ["anticipatory bail", "bail", "bnss 482"],
    dui: ["drunk driving", "breathalyser", "alcohol"],
    dwi: ["drunk driving", "breathalyser", "alcohol"],
    drunk: ["drunk driving", "breathalyser", "alcohol"],
    samaritan: ["good samaritan", "hit and run", "accident"],
    stalking: ["stalking", "cyber stalking", "voyeurism"],
    cyberstalking: ["cyber stalking", "stalking", "harassment"],
    blackmail: ["blackmail", "sextortion", "extortion"],
    sextortion: ["sextortion", "blackmail", "extortion"],
    deepfake: ["deepfake", "morphed photos", "sextortion"],
    defamation: ["defamation", "honest review", "truthful review"],
    review: ["google review", "honest review", "defamation"],
    stridhan: ["stridhan", "streedhan", "domestic violence"],
    streedhan: ["stridhan", "streedhan", "domestic violence"]
  };

  // ==========================================================================
  // APPLICATION STATE
  // ==========================================================================
  const STATE = {
    booted: false,
    dataLoaded: false,
    view: "landing",
    activeMode: "checker",
    drawerOpen: false,
    rules: [],
    rulesById: new Map(),
    repealed: [],
    jurisdictions: [],
    manifest: null,
    activeDept: "all",
    openCards: new Set(),
    activeMilSlug: "constitution",
    milPage: 1,
    milTotalPages: 1,
    milTotal: 0,
    milOpenCards: new Set(),
    milCurrentItems: new Map(),
    milPinnedCard: null,
    milInitialized: false,
    milDebounceTimer: null,
    pendingMilRow: null,
    rtiDocMode: "s6",
    currentUpiUri: "",
    lastFeeInfo: null,
    lastPortalSanitized: null,
    customCorCitation: "",
    worker: null,
    workerFailed: false,
    reqSeq: 0,
    latestQueryReqId: 0,
    latestCrossReqId: 0,
    pendingCardCallbacks: new Map(),
    swReady: false,
    toastTimer: null,
    suppressHashSync: false,
    aiClient: null,
    aiCaps: null,
    aiSelectedModel: "instant",
    aiBusyPanel: null,
    aiHasCachedWeights: false,
    aiSemanticRuleIds: null,
    aiSemanticQuery: "",
    lastCheckerMatches: [],
    lastMilItems: [],
    advisorScenarioId: "",
    advisorAnswers: {},
    advisorLastResult: null
  };

  // ==========================================================================
  // PURE UTILITIES, UPI / LOCAL AI / ADVISOR BRIDGES & SECURITY HELPERS
  // ==========================================================================
  function $(id) {
    return typeof document !== "undefined" ? document.getElementById(id) : null;
  }

  function getUpiApi() {
    if (typeof window !== "undefined" && window.IndianRtiUpi) {
      return window.IndianRtiUpi;
    }
    if (typeof globalThis !== "undefined" && globalThis.IndianRtiUpi) {
      return globalThis.IndianRtiUpi;
    }
    if (typeof require === "function") {
      try {
        return require("./upi-rti.js");
      } catch (_) {
        return null;
      }
    }
    return null;
  }

  function getLocalAiApi() {
    if (typeof window !== "undefined" && window.IndianLawLocalAI) {
      return window.IndianLawLocalAI;
    }
    if (typeof globalThis !== "undefined" && globalThis.IndianLawLocalAI) {
      return globalThis.IndianLawLocalAI;
    }
    if (typeof require === "function") {
      try {
        return require("./local-ai.js");
      } catch (_) {
        return null;
      }
    }
    return null;
  }

  function getAdvisorApi() {
    if (typeof window !== "undefined" && window.IndianLawAdvisor) {
      return window.IndianLawAdvisor;
    }
    if (typeof globalThis !== "undefined" && globalThis.IndianLawAdvisor) {
      return globalThis.IndianLawAdvisor;
    }
    if (typeof require === "function") {
      try {
        return require("./context-advisor.js");
      } catch (_) {
        return null;
      }
    }
    return null;
  }

  function getScrollBehavior() {
    if (typeof window !== "undefined" && typeof window.matchMedia === "function") {
      try {
        if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
          return "auto";
        }
      } catch (_) {}
    }
    return "smooth";
  }

  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      if (c === "&") return "&amp;";
      if (c === "<") return "&lt;";
      if (c === ">") return "&gt;";
      if (c === '"') return "&quot;";
      return "&#39;";
    });
  }

  function safeHref(url) {
    const raw = String(url || "").trim();
    if (/^https?:\/\//i.test(raw) || raw.startsWith("#")) {
      return esc(raw);
    }
    return "https://pgportal.gov.in/";
  }

  function safeUpiHref(uri) {
    const upi = getUpiApi();
    if (upi && typeof upi.safeUpiHref === "function") {
      return upi.safeUpiHref(uri);
    }
    return "";
  }

  function svgIcon(id, cls) {
    const safeId = String(id || "").replace(/[^a-z0-9\-]/gi, "");
    const safeCls = String(cls || "icon-svg-sm").replace(/[^a-z0-9\-\s]/gi, "");
    return `<svg class="${safeCls}" aria-hidden="true"><use href="#${safeId}"/></svg>`;
  }

  function getTodayLocalISO(nowDate) {
    const now = nowDate instanceof Date ? nowDate : new Date();
    const y = now.getFullYear();
    const m = String(now.getMonth() + 1).padStart(2, "0");
    const d = String(now.getDate()).padStart(2, "0");
    return `${y}-${m}-${d}`;
  }

  function computeManifestVersion(manifest) {
    if (!manifest) return "v3";
    if (manifest.version) return String(manifest.version);
    const shards = manifest.shards || [];
    let hash = 2166136261;
    const sig = `${manifest.total_binding || 0}|${manifest.total_all || 0}|${shards.length}|` +
      shards.map(function (s) {
        return `${s.slug}:${s.norms || 0}:${s.bytes_gz || 0}`;
      }).join(",");
    for (let i = 0; i < sig.length; i++) {
      hash ^= sig.charCodeAt(i);
      hash = Math.imul(hash, 16777619) >>> 0;
    }
    return "v3-" + hash.toString(16).padStart(8, "0");
  }

  function nextReqId() {
    STATE.reqSeq += 1;
    return STATE.reqSeq;
  }

  function getShardMeta(slug) {
    const shards = (STATE.manifest && STATE.manifest.shards) || [];
    for (let i = 0; i < shards.length; i++) {
      if (shards[i].slug === slug) return shards[i];
    }
    return null;
  }

  function formatRepealedStatus(s) {
    return String(s || "").replace(/_/g, " ").trim();
  }

  function verdictInfo(v) {
    if (v === "illegal") {
      return { badge: "ILLEGAL", vClass: "verdict-ban" };
    }
    if (v === "citizen_right") {
      return { badge: "YOUR RIGHT", vClass: "verdict-right" };
    }
    return { badge: "CONDITIONAL", vClass: "verdict-cond" };
  }

  function normalizeMilVerdict(card, slug) {
    const isAdvisory = card.isBinding === false || slug === "reg-law-commission";
    if (isAdvisory) {
      return { badge: "ADVISORY", vClass: "verdict-cond" };
    }
    const kind = String(card.kind || "").toLowerCase();
    const rawBadge = String(card.verdictBadge || "").toUpperCase();
    const rawCls = String(card.verdictClass || "");

    if (kind === "prohibition" || kind === "penalty" || rawCls === "verdict-ban" || rawBadge === "NOT ALLOWED" || rawBadge === "FINE OR JAIL") {
      return { badge: "ILLEGAL", vClass: "verdict-ban" };
    }
    if (kind === "right" || kind === "exemption" || rawCls === "verdict-right" || rawBadge === "YOUR LEGAL RIGHT" || rawBadge === "LEGAL EXCEPTION") {
      return { badge: "YOUR RIGHT", vClass: "verdict-right" };
    }
    if (kind === "duty" || kind === "permission" || rawCls === "verdict-duty" || rawBadge === "MANDATORY DUTY" || rawBadge === "ALLOWED BY LAW") {
      return { badge: "MANDATORY", vClass: "verdict-duty" };
    }
    if (kind === "power" || kind === "procedure" || kind === "appropriation" || rawCls === "verdict-cond") {
      return { badge: "CONDITIONAL", vClass: "verdict-cond" };
    }
    if (rawBadge === "SUGGESTION ONLY" || rawBadge === "ADVISORY") {
      return { badge: "ADVISORY", vClass: "verdict-cond" };
    }
    return { badge: "STATUTE", vClass: "verdict-neutral" };
  }

  function showToast(msg) {
    const t = $("toast");
    if (!t) return;
    t.textContent = String(msg || "");
    t.classList.add("show");
    clearTimeout(STATE.toastTimer);
    STATE.toastTimer = setTimeout(function () {
      t.classList.remove("show");
    }, 2800);
  }

  function copyRaw(txt, msg) {
    const text = String(txt || "");
    if (typeof navigator !== "undefined" && navigator.clipboard && typeof navigator.clipboard.writeText === "function") {
      navigator.clipboard.writeText(text).then(function () {
        showToast(msg);
      }).catch(function () {
        fallbackCopy(text, msg);
      });
    } else {
      fallbackCopy(text, msg);
    }
  }

  function fallbackCopy(text, msg) {
    if (typeof document === "undefined" || !document.body) return;
    try {
      const ta = document.createElement("textarea");
      ta.value = text;
      ta.setAttribute("readonly", "");
      ta.style.position = "fixed";
      ta.style.left = "-9999px";
      document.body.appendChild(ta);
      ta.select();
      document.execCommand("copy");
      ta.remove();
      showToast(msg);
    } catch (_) {
      showToast("Could not copy automatically — select text to copy");
    }
  }

  function downloadText(elId, filename) {
    const el = $(elId);
    if (!el || typeof Blob === "undefined" || typeof URL === "undefined") return;
    const txt = el.textContent || "";
    const blob = new Blob([txt], { type: "text/plain;charset=utf-8" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(function () {
      try { URL.revokeObjectURL(a.href); } catch (_) {}
    }, 500);
    showToast("Downloaded " + filename);
  }

  function readStorage(key) {
    try {
      if (typeof localStorage === "undefined") return null;
      const raw = localStorage.getItem(key);
      return raw ? JSON.parse(raw) : null;
    } catch (_) {
      return null;
    }
  }

  function writeStorage(key, obj) {
    try {
      if (typeof localStorage === "undefined") return;
      localStorage.setItem(key, JSON.stringify(obj));
    } catch (_) {}
  }

  function removeStorage(key) {
    try {
      if (typeof localStorage === "undefined") return;
      localStorage.removeItem(key);
    } catch (_) {}
  }

  // ==========================================================================
  // DE-BOXED ANDURIL HAIRLINE RULE ROWS (PANELS 1 & 2)
  // Zero boxed cards, zero pill walls, strict Lean verification honesty
  // ==========================================================================
  function renderRuleRow(spec) {
    const isOpen = Boolean(spec.isOpen);
    const isVerifiedBinding = spec.isBinding === true && spec.slug !== "reg-law-commission";

    const proofStripHtml = isVerifiedBinding
      ? `<div class="proof-strip">` +
          `<span class="lean-mark on-light sm"><span>Verified by</span><img src="assets/lean-logo.svg" alt="Lean" class="lean-logo-img" width="48" height="18" decoding="async"></span>` +
          (spec.proofCode ? `<code class="mono-code proof-strip__decl">${esc(spec.proofCode)}</code>` : "") +
          `<a class="link-underline" href="${safeHref(spec.proofUrl)}" target="_blank" rel="noopener">Inspect Proof${svgIcon("ic-ext", "arrow-diag")}</a>` +
        `</div>`
      : `<div class="proof-strip proof-strip--advisory" role="note">` +
          `<span>Advisory only — Law Commission recommendation (not active binding law; excluded from Lean verification)</span>` +
        `</div>`;

    const redditSources = Array.isArray(spec.redditSources)
      ? spec.redditSources.filter(function (u) { return typeof u === "string" && /^https?:\/\//i.test(u); }).slice(0, 4)
      : [];
    const communityHtml = redditSources.length
      ? `<div class="editorial-links"><span>Community reports</span>` +
          redditSources.map(function (url, idx) {
            const m = url.match(/\/(r\/[A-Za-z0-9_]+)\//i);
            const label = m ? `${m[1]} (${idx + 1})` : `Report ${idx + 1}`;
            return `<a href="${safeHref(url)}" target="_blank" rel="noopener">${esc(label)}${svgIcon("ic-ext", "arrow-diag")}</a>`;
          }).join("") +
        `</div>`
      : "";

    const extraNotesHtml = spec.leftDetailSub
      ? `<span class="mono-sub">${esc(spec.leftDetailSub)}</span>`
      : "";

    return (
      `<article class="rule-row${isOpen ? " open" : ""}" id="${esc(spec.domId)}" ${spec.dataAttrs}>` +
        `<button type="button" class="row-head" aria-expanded="${isOpen ? "true" : "false"}" aria-controls="${esc(spec.bodyId)}" data-action="toggle-card">` +
          `<div>` +
            `<span class="verdict-mark ${esc(spec.verdictClass)}">${esc(spec.verdictBadge)}</span>` +
            `<p class="row-place">${esc(spec.placeTag)}</p>` +
            (spec.alertFlagsHtml || "") +
          `</div>` +
          `<div>` +
            `<h3 class="row-title">${esc(spec.title)}</h3>` +
            (spec.plainAnswer ? `<p class="row-plain">${esc(spec.plainAnswer)}</p>` : "") +
            `<p class="row-citation">${esc(spec.citation)}</p>` +
          `</div>` +
          `<span class="row-plus" aria-hidden="true">${isOpen ? "\u2212" : "+"}</span>` +
        `</button>` +
        `<div class="row-body" id="${esc(spec.bodyId)}"${isOpen ? "" : " hidden"}>` +
          `<div class="detail-2col">` +
            `<div>` +
              `<div class="section-kicker">${esc(spec.leftDetailLabel)}</div>` +
              `<p>${esc(spec.leftDetailBody)}</p>` +
              extraNotesHtml +
            `</div>` +
            `<div>` +
              `<div class="section-kicker">${esc(spec.rightDetailLabel)}</div>` +
              `<p>${esc(spec.rightDetailBody)}</p>` +
            `</div>` +
          `</div>` +
          `<div class="script-band">` +
            `<div>` +
              `<div class="section-kicker">What to Say on the Spot</div>` +
              `<p class="script-quote">&ldquo;${esc(spec.whatToSay)}&rdquo;</p>` +
            `</div>` +
            `<button type="button" class="btn-secondary" data-action="copy-script">${svgIcon("ic-copy", "icon-svg-sm")}Copy Script</button>` +
          `</div>` +
          `<div class="detail-2col">` +
            `<div>` +
              `<div class="section-kicker guidance-warn">Do NOT Do This</div>` +
              `<p>${esc(spec.doNot)}</p>` +
            `</div>` +
            `<div>` +
              `<div class="section-kicker guidance-ok">${esc(spec.rightGuidanceLabel)}</div>` +
              `<p>${esc(spec.rightGuidanceBody)}</p>` +
            `</div>` +
          `</div>` +
          communityHtml +
          proofStripHtml +
          `<div class="row-actions">` +
            `<button type="button" class="btn-primary" data-action="launch-rti">Draft ₹10 RTI</button>` +
            `<button type="button" class="btn-danger" data-action="launch-corruption">Bribe Complaint</button>` +
            `<a class="btn-secondary" href="${safeHref(spec.portalUrl)}" target="_blank" rel="noopener" title="${esc(spec.portalName)}" aria-label="Official Portal: ${esc(spec.portalName)}">Official Portal${svgIcon("ic-ext", "arrow-diag")}</a>` +
            `<button type="button" class="btn-ghost" data-action="copy-link">${svgIcon("ic-link", "icon-svg-sm")}Copy Link</button>` +
          `</div>` +
        `</div>` +
      `</article>`
    );
  }

  function renderRuleCardHtml(r, isOpen) {
    const vi = verdictInfo(r.verdict);
    let alertFlags = "";
    if (r.bribe_relevant) {
      alertFlags += `<span class="row-flag">Bribe Trap</span>`;
    }
    if (r.rti_life_liberty) {
      alertFlags += `<span class="row-flag">48h Urgent RTI</span>`;
    }
    return renderRuleRow({
      domId: "card-" + r.id,
      bodyId: "card-body-" + r.id,
      dataAttrs: `data-rule-id="${esc(r.id)}"`,
      slug: "citizen-rights",
      isOpen: isOpen,
      isBinding: true,
      verdictClass: vi.vClass,
      verdictBadge: vi.badge,
      placeTag: r.dept_label || r.dept || "",
      alertFlagsHtml: alertFlags,
      title: r.claim || "",
      plainAnswer: r.plain_answer || "",
      citation: r.law_citation || "",
      leftDetailLabel: "What the Law Actually Says",
      leftDetailBody: r.statutory_rule || "",
      leftDetailSub: "",
      rightDetailLabel: "Supreme Court / Regulator Mandate",
      rightDetailBody: r.sc_or_regulator_mandate || "",
      whatToSay: r.what_to_say || "",
      doNot: r.do_not || "",
      rightGuidanceLabel: "Legal Penalty on the Official",
      rightGuidanceBody: r.officer_penalty || "",
      redditSources: r.reddit_sources || [],
      proofCode: r.lean_decl || "",
      proofUrl: LEAN_RULES_PROOF_URL,
      portalName: r.escalation_portal_name || "Official Grievance Portal",
      portalUrl: r.escalation_portal_url || "https://pgportal.gov.in/"
    });
  }

  function renderMilCardHtml(c, slug, isOpen) {
    const isBinding = c.isBinding !== false && slug !== "reg-law-commission";
    const norm = normalizeMilVerdict(c, slug);
    let alertFlags = "";
    if (!isBinding) {
      alertFlags += `<span class="row-flag">Not Binding Law</span>`;
    }
    if (c.hasProviso) {
      alertFlags += `<span class="row-flag">Has Exception</span>`;
    }
    if (c.hasNonObstante) {
      alertFlags += `<span class="row-flag">Overrides Other Laws</span>`;
    }
    return renderRuleRow({
      domId: "mil-card-" + c.rowIdx,
      bodyId: "mil-card-body-" + c.rowIdx,
      dataAttrs: `data-row-idx="${esc(c.rowIdx)}" data-slug="${esc(slug)}"`,
      slug: slug,
      isOpen: isOpen,
      isBinding: isBinding,
      verdictClass: norm.vClass,
      verdictBadge: norm.badge,
      placeTag: c.placeTag || slug,
      alertFlagsHtml: alertFlags,
      title: c.headline || "",
      citation: c.citation || "",
      leftDetailLabel: "In Simple English",
      leftDetailBody: c.plainBody || "",
      leftDetailSub: c.extraNotes || "",
      rightDetailLabel: "Exact Official Wording",
      rightDetailBody: c.exactQuote || "",
      whatToSay: c.whatToSay || "",
      doNot: c.doNot || "",
      rightGuidanceLabel: "Legal Penalty / What You Can Do",
      rightGuidanceBody: c.whatToDo || "",
      proofCode: isBinding ? (c.leanDecl || "") : "",
      proofUrl: LEAN_MILLION_PROOF_URL,
      portalName: c.portalName || "Official Portal",
      portalUrl: c.portalUrl || "https://rtionline.gov.in/"
    });
  }

  // ==========================================================================
  // PANEL 1: COMMON TRAPS — US<->UK SPELLING + SYNONYM + SEMANTIC SEARCH
  // ==========================================================================
  function normalizeTrapSpelling(str) {
    return String(str || "")
      .toLowerCase()
      .replace(/[a-z]+/g, function (word) {
        return US_TO_UK_SPELLING[word] || word;
      });
  }

  function pickBestMillionShard(query) {
    const q = String(query || "").trim();
    if (!q) return "central";
    return CONSTITUTIONAL_QUERY_RE.test(q) ? "constitution" : "central";
  }

  function stemToken(t) {
    if (t.length >= 6 && t.endsWith("ing")) return t.slice(0, -3);
    if (t.length >= 5 && t.endsWith("ed")) return t.slice(0, -2);
    if (t.length >= 5 && t.endsWith("es")) return t.slice(0, -2);
    if (t.length >= 4 && t.endsWith("s") && !t.endsWith("ss")) return t.slice(0, -1);
    return t;
  }

  function tokenizeField(str) {
    const clean = String(str || "").toLowerCase().replace(/[^a-z0-9]+/g, " ").trim();
    const parts = clean ? clean.split(" ") : [];
    const words = new Set();
    for (let i = 0; i < parts.length; i++) {
      const w = parts[i];
      words.add(w);
      const st = stemToken(w);
      if (st.length >= 3) words.add(st);
    }
    return { words: words, padded: " " + clean + " " };
  }

  function fieldMatchesCandidate(field, cand) {
    const c = String(cand || "").toLowerCase().replace(/[^a-z0-9]+/g, " ").trim();
    if (!c) return false;
    if (c.indexOf(" ") !== -1) {
      return field.padded.indexOf(" " + c + " ") !== -1;
    }
    if (field.words.has(c)) return true;
    const st = stemToken(c);
    return st.length >= 3 && field.words.has(st);
  }

  function searchRulesList(query, deptFilter, rulesList) {
    const source = Array.isArray(rulesList) ? rulesList : STATE.rules;
    const dept = deptFilter || "all";
    const q = String(query || "").trim().toLowerCase();
    const pool = dept === "all" ? source : source.filter(function (r) { return r.dept === dept; });
    if (!q) return pool;

    const qNorm = normalizeTrapSpelling(q);
    const qClean = q.replace(/[^a-z0-9]+/g, " ").trim();
    const qNormClean = qNorm.replace(/[^a-z0-9]+/g, " ").trim();
    const qPadded = " " + qClean + " ";
    const qNormPadded = " " + qNormClean + " ";

    const rawTokens = qClean ? qClean.split(" ") : [];
    let tokens = rawTokens.filter(function (t) { return t.length >= 2 && !SEARCH_STOPWORDS.has(t); });
    if (!tokens.length) tokens = rawTokens;

    const boostedRank = new Map();
    for (let pi = 0; pi < TRAP_PHRASE_MAP.length; pi++) {
      const entry = TRAP_PHRASE_MAP[pi];
      let matchedPhrase = false;
      for (let pj = 0; pj < entry.phrases.length; pj++) {
        const ph = entry.phrases[pj].replace(/[^a-z0-9]+/g, " ").trim();
        if (
          qClean === ph ||
          qNormClean === ph ||
          qPadded.indexOf(" " + ph + " ") !== -1 ||
          qNormPadded.indexOf(" " + ph + " ") !== -1
        ) {
          matchedPhrase = true;
          break;
        }
      }
      if (matchedPhrase) {
        for (let ri = 0; ri < entry.ruleIds.length; ri++) {
          const rid = entry.ruleIds[ri];
          const bScore = ri === 0 ? 260 : 190;
          if ((boostedRank.get(rid) || 0) < bScore) boostedRank.set(rid, bScore);
        }
      }
    }

    const scenarioBoost = new Map();
    const advisorApi = getAdvisorApi();
    if (advisorApi && typeof advisorApi.detectScenario === "function") {
      try {
        const scen = advisorApi.detectScenario(q, []);
        if (scen && !scen.isUniversal && Array.isArray(scen.linkedRuleIds)) {
          for (let si = 0; si < scen.linkedRuleIds.length; si++) {
            const rid = scen.linkedRuleIds[si];
            const bScore = si === 0 ? 35 : 25;
            if ((scenarioBoost.get(rid) || 0) < bScore) scenarioBoost.set(rid, bScore);
          }
        }
      } catch (_) {}
    }

    const scored = [];

    for (let i = 0; i < pool.length; i++) {
      const r = pool[i];
      const claimF = tokenizeField((r.claim || "") + " " + (r.plain_answer || ""));
      const kwsF = tokenizeField((r.keywords || []).concat(r.search_tags || []).join(" "));
      const metaF = tokenizeField((r.dept_label || "") + " " + (r.law_citation || ""));
      const bodyF = tokenizeField((r.statutory_rule || "") + " " + (r.sc_or_regulator_mandate || ""));

      let score = 0;
      let matchedTokens = 0;
      const boostVal = boostedRank.get(r.id) || 0;
      const scenVal = scenarioBoost.get(r.id) || 0;
      const isBoosted = boostVal > 0;

      if (isBoosted) {
        score += boostVal;
      } else if (scenVal > 0) {
        score += scenVal;
      }

      if (qClean.length >= 3) {
        if (fieldMatchesCandidate(claimF, qClean) || fieldMatchesCandidate(claimF, qNormClean)) {
          score += 100;
        } else if (fieldMatchesCandidate(kwsF, qClean) || fieldMatchesCandidate(kwsF, qNormClean)) {
          score += 80;
        } else if (fieldMatchesCandidate(bodyF, qClean) || fieldMatchesCandidate(bodyF, qNormClean)) {
          score += 45;
        }
      }

      for (let ti = 0; ti < tokens.length; ti++) {
        const tok = tokens[ti];
        const cands = new Set([tok]);
        const uk = US_TO_UK_SPELLING[tok];
        const us = UK_TO_US_SPELLING[tok];
        if (uk) cands.add(uk);
        if (us) cands.add(us);

        const st = stemToken(tok);
        if (st.length >= 3) {
          cands.add(st);
          if (US_TO_UK_SPELLING[st]) cands.add(US_TO_UK_SPELLING[st]);
          if (UK_TO_US_SPELLING[st]) cands.add(UK_TO_US_SPELLING[st]);
        }

        const synSources = [tok];
        if (uk) synSources.push(uk);
        if (us) synSources.push(us);
        for (let ss = 0; ss < synSources.length; ss++) {
          const syns = SEARCH_SYNONYMS[synSources[ss]];
          if (syns) {
            for (let si = 0; si < syns.length; si++) cands.add(syns[si]);
          }
        }

        let bestTokScore = 0;
        cands.forEach(function (c) {
          let ts = 0;
          if (fieldMatchesCandidate(kwsF, c)) ts = 26;
          else if (fieldMatchesCandidate(claimF, c)) ts = 22;
          else if (fieldMatchesCandidate(metaF, c)) ts = 14;
          else if (fieldMatchesCandidate(bodyF, c)) ts = 8;
          if (ts > 0) {
            if (c === tok || c === uk) ts += 4;
            if (ts > bestTokScore) bestTokScore = ts;
          }
        });

        if (bestTokScore > 0) {
          matchedTokens += 1;
          score += bestTokScore;
        }
      }

      if (isBoosted && matchedTokens < tokens.length) {
        matchedTokens = tokens.length;
      }

      if (matchedTokens > 0 || (scenVal > 0 && tokens.length <= 2)) {
        if (matchedTokens === tokens.length) score += 60;
        else score += Math.round((matchedTokens / Math.max(1, tokens.length)) * 30);
        scored.push({ rule: r, score: score, matchedTokens: matchedTokens, isBoosted: isBoosted });
      }
    }

    scored.sort(function (a, b) {
      if (b.isBoosted !== a.isBoosted) return b.isBoosted ? 1 : -1;
      return (b.matchedTokens - a.matchedTokens) || (b.score - a.score);
    });

    // Precision threshold: when multi-token query has strong matches, drop noisy 1-token tail
    if (tokens.length >= 2 && scored.length > 0) {
      const hasStrong = scored[0].isBoosted || scored[0].matchedTokens >= 2;
      if (hasStrong) {
        const minTok = Math.min(2, tokens.length);
        const filtered = scored.filter(function (x) {
          return x.isBoosted || x.matchedTokens >= minTok || x.score >= 45;
        });
        if (filtered.length > 0) {
          return filtered.slice(0, 10).map(function (x) { return x.rule; });
        }
      }
    }

    return scored.map(function (x) { return x.rule; });
  }

  const filterRules = searchRulesList;

  function buildDeptBar() {
    const bar = $("dept-bar");
    if (!bar) return;
    const counts = {};
    for (let i = 0; i < STATE.rules.length; i++) {
      const d = STATE.rules[i].dept;
      counts[d] = (counts[d] || 0) + 1;
    }
    bar.innerHTML = DEPT_ORDER.map(function (entry) {
      const key = entry[0];
      const label = entry[1];
      const n = key === "all" ? STATE.rules.length : (counts[key] || 0);
      const isActive = key === STATE.activeDept;
      return `<button type="button" class="rail-tab${isActive ? " active" : ""}" data-dept="${esc(key)}" aria-pressed="${isActive ? "true" : "false"}">${esc(label)} <span class="tnum">${n}</span></button>`;
    }).join("");
  }

  function updateDeptButtons() {
    const bar = $("dept-bar");
    if (!bar) return;
    const btns = bar.querySelectorAll("[data-dept]");
    for (let i = 0; i < btns.length; i++) {
      const isActive = btns[i].getAttribute("data-dept") === STATE.activeDept;
      btns[i].classList.toggle("active", isActive);
      btns[i].setAttribute("aria-pressed", isActive ? "true" : "false");
    }
  }

  function setDept(dept, opts) {
    const valid = DEPT_ORDER.some(function (entry) { return entry[0] === dept; });
    STATE.activeDept = valid ? dept : "all";
    STATE.aiSemanticRuleIds = null;
    updateDeptButtons();
    renderRules(false);
    if (!opts || !opts.skipHash) syncUrlHash();
  }

  function updateCheckerCrossPromoLink(qRaw, totalBinding) {
    const promoLink = $("cross-promo-link");
    if (!promoLink) return;
    const q = String(qRaw || "").trim();
    if (q) {
      const bestShard = pickBestMillionShard(q);
      promoLink.textContent = `Also search all ${totalBinding.toLocaleString()} statutes for '${q}'`;
      promoLink.setAttribute("href", "#" + buildHashString({ view: "million", place: bestShard, q: q }));
    } else {
      promoLink.textContent = "Search every Central, State & Regulator law";
      promoLink.setAttribute("href", "#view=million");
    }
  }

  function renderRules(autoExpandFirst) {
    const searchEl = $("search-input");
    const qRaw = searchEl ? searchEl.value.trim() : "";
    const totalBinding = (STATE.manifest && STATE.manifest.total_binding) || 1162516;

    let filtered = searchRulesList(qRaw, STATE.activeDept, STATE.rules);
    let usedSemantic = false;

    if (
      Array.isArray(STATE.aiSemanticRuleIds) &&
      STATE.aiSemanticRuleIds.length > 0 &&
      qRaw &&
      STATE.aiSemanticQuery === qRaw
    ) {
      const semRules = [];
      for (let i = 0; i < STATE.aiSemanticRuleIds.length; i++) {
        const rule = STATE.rulesById.get(STATE.aiSemanticRuleIds[i]);
        if (rule) semRules.push(rule);
      }
      if (semRules.length > 0) {
        filtered = semRules;
        usedSemantic = true;
      }
    }

    STATE.lastCheckerMatches = filtered.slice();
    updateCheckerCrossPromoLink(qRaw, totalBinding);
    renderAdvisorForPanel("checker", qRaw, filtered, []);

    if (autoExpandFirst && filtered.length > 0) {
      STATE.openCards.add(filtered[0].id);
    }

    const countEl = $("results-count");
    if (countEl) {
      countEl.textContent = usedSemantic
        ? `Smart Meaning Match found ${filtered.length} closest of ${STATE.rules.length} checks`
        : `${filtered.length} of ${STATE.rules.length} checks · ${totalBinding.toLocaleString()} total laws`;
    }

    const list = $("rules-list");
    if (!list) return;

    if (!filtered.length) {
      list.innerHTML =
        `<div class="empty-state">` +
          `<h3>No common trap guide matched &ldquo;${esc(qRaw)}&rdquo;.</h3>` +
          `<p>Search across all <strong>${totalBinding.toLocaleString()} active Indian laws</strong> (Central, Constitution, 36 States &amp; UTs, and Regulators), run Smart Meaning Match, or draft a custom ₹10 RTI.</p>` +
          `<div class="row-actions">` +
            `<button type="button" class="btn-primary" data-action="jump-million">Search All ${totalBinding.toLocaleString()} Laws${svgIcon("ic-arrow-r", "arrow-right")}</button>` +
            `<button type="button" class="btn-secondary" data-action="try-semantic-ai">Try Smart Meaning Match</button>` +
            `<button type="button" class="btn-secondary" data-action="switch-rti">Write a Custom ₹10 RTI</button>` +
          `</div>` +
        `</div>`;
      return;
    }

    list.innerHTML = filtered.map(function (r) {
      return renderRuleCardHtml(r, STATE.openCards.has(r.id));
    }).join("");
  }

  function toggleRuleCard(ruleId) {
    const isNowOpen = !STATE.openCards.has(ruleId);
    if (isNowOpen) STATE.openCards.add(ruleId);
    else STATE.openCards.delete(ruleId);

    const cardEl = $("card-" + ruleId);
    if (cardEl) {
      cardEl.classList.toggle("open", isNowOpen);
      const headBtn = cardEl.querySelector(".row-head");
      if (headBtn) headBtn.setAttribute("aria-expanded", isNowOpen ? "true" : "false");
      const plusEl = cardEl.querySelector(".row-plus");
      if (plusEl) plusEl.textContent = isNowOpen ? "\u2212" : "+";
      const bodyEl = $("card-body-" + ruleId);
      if (bodyEl) bodyEl.hidden = !isNowOpen;
    }
  }

  function openRuleById(ruleId) {
    if (!ruleId) return;
    if ($("search-input")) $("search-input").value = "";
    STATE.activeDept = "all";
    STATE.aiSemanticRuleIds = null;
    updateDeptButtons();
    STATE.openCards.add(ruleId);
    if (STATE.dataLoaded) renderRules(false);
    switchMode("checker", { skipScroll: true, skipHash: true });
    if (typeof window !== "undefined" && window.history && typeof window.history.replaceState === "function") {
      try {
        window.history.replaceState(null, "", "#" + buildHashString({ view: "checker", id: ruleId }));
      } catch (_) {}
    }
    scrollToElementId("card-" + ruleId);
  }

  function jumpToMillionFromChecker() {
    const searchEl = $("search-input");
    const q = searchEl ? searchEl.value.trim() : "";
    const milSearch = $("mil-search");
    if (milSearch && q) milSearch.value = q;
    if (q) {
      const bestShard = pickBestMillionShard(q);
      STATE.activeMilSlug = bestShard;
      const sel = $("mil-shard");
      if (sel) sel.value = bestShard;
      updateMilQuickButtons();
    }
    STATE.milPage = 1;
    STATE.milPinnedCard = null;
    STATE.milInitialized = true;
    switchMode("million", { skipQuery: true });
    dispatchMilQuery();
  }

  // ==========================================================================
  // INTERACTIVE "IS IT LEGAL?" CONTEXT-GATHERING ANSWER CARD
  // ==========================================================================
  function advisorVerdictClass(vType) {
    if (vType === "illegal") return "verdict-ban";
    if (vType === "legal") return "verdict-right";
    return "verdict-cond";
  }

  function buildAdvisorCardHtml(scenario, res, answers, panel) {
    if (!scenario || !res) return "";
    const ans = answers && typeof answers === "object" ? answers : {};
    const vClass = advisorVerdictClass(res.verdictType);
    const qs = Array.isArray(scenario.questions) ? scenario.questions : [];
    const qsHtml = qs.length
      ? `<div class="adv-qs">` +
          `<div class="section-kicker">Clarify your situation (tap to update answer)</div>` +
          qs.map(function (q) {
            const curVal = ans[q.id];
            const optsHtml = (q.options || []).map(function (opt) {
              const val = opt.value !== undefined ? opt.value : opt.val;
              const isSel = curVal === val;
              return (
                `<button type="button" class="adv-opt${isSel ? " active" : ""}" ` +
                  `data-adv-action="answer" data-adv-qid="${esc(q.id)}" data-adv-val="${esc(val)}" ` +
                  `aria-pressed="${isSel ? "true" : "false"}">${esc(opt.label)}</button>`
              );
            }).join("");
            return `<div class="adv-q"><span class="adv-ql">${esc(q.prompt || q.label || "")}</span><div class="adv-opts" role="group" aria-label="${esc(q.prompt || q.id)}">${optsHtml}</div></div>`;
          }).join("") +
        `</div>`
      : "";

    const steps = Array.isArray(res.actionSteps) ? res.actionSteps : [];
    const stepsHtml = steps.length
      ? `<div><div class="section-kicker">Action Steps</div><ol class="adv-steps">${steps.map(function (s) { return `<li>${esc(s)}</li>`; }).join("")}</ol></div>`
      : "";

    const helps = Array.isArray(res.helplines) ? res.helplines : [];
    const helpsHtml = helps.length
      ? `<div class="adv-helps"><span class="t-meta">Toll-Free Helplines</span>` +
          helps.map(function (h) {
            const numClean = String(h.number || "").replace(/[^0-9+]/g, "");
            if (!numClean) return "";
            return `<a class="adv-tel" href="tel:${esc(numClean)}">${esc(h.label)}: ${esc(h.number)}</a>`;
          }).join("") +
        `</div>`
      : "";

    const whatToSayHtml = res.whatToSay
      ? `<div class="script-band">` +
          `<div><div class="section-kicker">What to Say Right Now</div><p class="script-quote">&ldquo;${esc(res.whatToSay)}&rdquo;</p></div>` +
          `<button type="button" class="btn-secondary" data-adv-action="copy-script">${svgIcon("ic-copy", "icon-svg-sm")}Copy Script</button>` +
        `</div>`
      : "";

    const doNotHtml = res.doNot
      ? `<div><div class="section-kicker guidance-warn">Do NOT Do This</div><p class="adv-exp">${esc(res.doNot)}</p></div>`
      : "";

    return (
      `<article class="adv-card" data-adv-panel="${esc(panel || "checker")}" data-adv-scenario="${esc(res.scenarioId || scenario.id || "")}">` +
        `<div class="adv-head">` +
          `<span class="verdict-mark ${esc(vClass)}">${esc(res.verdictLabel || "IT DEPENDS - CHECK CONDITIONS")}</span>` +
          `<span class="t-meta">${esc(res.scenarioTitle || scenario.title || "Legal Context Check")}</span>` +
        `</div>` +
        `<h3 class="adv-h">${esc(res.headline || "")}</h3>` +
        qsHtml +
        `<div>` +
          `<p class="adv-exp">${esc(res.explanation || "")}</p>` +
          (res.keyLaw ? `<p class="adv-law">Exact Law: ${esc(res.keyLaw)}</p>` : "") +
        `</div>` +
        whatToSayHtml +
        stepsHtml +
        doNotHtml +
        helpsHtml +
        `<div class="row-actions">` +
          `<button type="button" class="btn-primary" data-adv-action="draft-rti">Draft ₹10 RTI</button>` +
          `<button type="button" class="btn-danger" data-adv-action="bribe-shield">Bribe Shield</button>` +
        `</div>` +
      `</article>`
    );
  }

  function renderAdvisorForPanel(panel, query, matchedRules, matchedStatutes) {
    const p = panel === "million" ? "million" : "checker";
    const mountId = p === "million" ? "advisor-mount-mil" : "advisor-mount";
    const mount = $(mountId);
    const q = String(query || "").trim();
    if (!q) {
      if (mount) mount.innerHTML = "";
      if (STATE.advisorLastResult && STATE.advisorLastResult.panel === p) {
        STATE.advisorLastResult = null;
      }
      return null;
    }

    const advisorApi = getAdvisorApi();
    if (!advisorApi || typeof advisorApi.detectScenario !== "function" || typeof advisorApi.evaluateAdvisor !== "function") {
      return null;
    }

    const rulesArr = Array.isArray(matchedRules) ? matchedRules : [];
    const statArr = Array.isArray(matchedStatutes) ? matchedStatutes : [];
    const scenario = advisorApi.detectScenario(q, rulesArr);
    if (!scenario) return null;

    if (scenario.id !== STATE.advisorScenarioId) {
      STATE.advisorScenarioId = scenario.id;
      STATE.advisorAnswers = {};
    }

    const res = advisorApi.evaluateAdvisor(q, STATE.advisorAnswers, rulesArr, statArr);
    STATE.advisorLastResult = {
      panel: p,
      query: q,
      scenario: scenario,
      res: res,
      matchedRules: rulesArr,
      matchedStatutes: statArr
    };

    if (mount) {
      mount.innerHTML = buildAdvisorCardHtml(scenario, res, STATE.advisorAnswers, p);
      bindAdvisorMountEvents(p);
    }
    return res;
  }

  function getAdvisorContextSummary(panel) {
    const cur = STATE.advisorLastResult;
    const advisorApi = getAdvisorApi();
    if (!cur || !cur.scenario || !advisorApi || typeof advisorApi.formatContextSummary !== "function") {
      return "";
    }
    if (panel && cur.panel !== panel) return "";
    return advisorApi.formatContextSummary(cur.scenario, STATE.advisorAnswers) || "";
  }

  function launchRtiFromAdvisor(res) {
    if (!res) {
      switchMode("rti");
      return;
    }
    const firstRuleId = Array.isArray(res.linkedRuleIds)
      ? res.linkedRuleIds.find(function (id) { return STATE.rulesById.has(id); })
      : null;
    const jCode = res.defaultJuris || "CENTRAL";

    if (firstRuleId) {
      const sel = $("rti-template");
      if (sel) sel.value = firstRuleId;
      applyRtiTemplate();
      if ($("rti-jurisdiction")) {
        $("rti-jurisdiction").value = jCode;
        syncRtiAuthorityDefault(jCode);
      }
      updateRtiLetter();
      saveRtiDraft();
      switchMode("rti");
      showToast("RTI pre-filled from your situation");
      return;
    }

    if ($("rti-template")) $("rti-template").value = "";
    if ($("rti-jurisdiction")) {
      $("rti-jurisdiction").value = jCode;
      syncRtiAuthorityDefault(jCode);
    }
    if ($("rti-questions")) {
      $("rti-questions").value = [
        `Certified copy of the rules, notifications, or SOPs governing: ${res.scenarioTitle || "this matter"} (${res.keyLaw || "applicable Indian law"}).`,
        "Certified copy of all file notings, action-taken reports, and orders recorded on my complaint or application.",
        "Name, designation, and official contact of the responsible officer and the First Appellate Authority."
      ].join("\n");
    }
    updateRtiLetter();
    saveRtiDraft();
    switchMode("rti");
    showToast("RTI pre-filled from your situation");
  }

  function launchCorruptionFromAdvisor(res) {
    if (!res) {
      switchMode("corruption");
      return;
    }
    const firstRuleId = Array.isArray(res.linkedRuleIds)
      ? res.linkedRuleIds.find(function (id) { return STATE.rulesById.has(id); })
      : null;
    const jCode = res.defaultJuris || "CENTRAL";

    if (firstRuleId) {
      const sel = $("cor-rule");
      if (sel) sel.value = firstRuleId;
      applyCorTemplate();
    } else {
      STATE.customCorCitation = res.keyLaw || "";
      if ($("cor-rule")) $("cor-rule").value = "";
      if ($("cor-facts")) {
        $("cor-facts").value = `${res.headline || ""} Statutory basis: ${res.keyLaw || "Applicable Indian law"}.`;
      }
    }
    if ($("cor-jurisdiction")) {
      $("cor-jurisdiction").value = jCode;
      syncCorForumDefault(jCode);
    }
    updateCorruptionDoc();
    saveCorDraft();
    switchMode("corruption");
    showToast("Bribe Shield pre-filled from your situation");
  }

  function bindAdvisorMountEvents(panel) {
    const p = panel === "million" ? "million" : "checker";
    const mount = $(p === "million" ? "advisor-mount-mil" : "advisor-mount");
    if (!mount || mount.getAttribute("data-adv-bound") === "1") return;
    mount.setAttribute("data-adv-bound", "1");

    mount.addEventListener("click", function (e) {
      const actEl = e.target && e.target.closest ? e.target.closest("[data-adv-action]") : null;
      if (!actEl) return;
      const action = actEl.getAttribute("data-adv-action");
      const cur = STATE.advisorLastResult;

      if (action === "answer") {
        const qId = actEl.getAttribute("data-adv-qid");
        const val = actEl.getAttribute("data-adv-val");
        if (!qId || !cur) return;
        STATE.advisorAnswers[qId] = val;
        renderAdvisorForPanel(cur.panel, cur.query, cur.matchedRules, cur.matchedStatutes);
        return;
      }
      if (action === "copy-script" && cur && cur.res && cur.res.whatToSay) {
        copyRaw(cur.res.whatToSay, "Polite legal script copied");
        return;
      }
      if (action === "draft-rti") {
        launchRtiFromAdvisor(cur ? cur.res : null);
        return;
      }
      if (action === "bribe-shield") {
        launchCorruptionFromAdvisor(cur ? cur.res : null);
      }
    });
  }

  function initHeroExamples() {
    if (typeof document === "undefined") return;
    const box = $("hero-examples");
    if (!box) return;
    const advisorApi = getAdvisorApi();
    const examples = (advisorApi && Array.isArray(advisorApi.HERO_EXAMPLES) && advisorApi.HERO_EXAMPLES.length)
      ? advisorApi.HERO_EXAMPLES
      : [
          "Police checking my phone",
          "Traffic cop took bike keys",
          "Landlord keeping deposit",
          "Can I fight back in self-defence?",
          "Employer not paying salary",
          "Cheque bounced - what now?"
        ];
    box.innerHTML = examples.map(function (ex) {
      return `<button type="button" class="hero-chip" data-hero-example="${esc(ex)}">${esc(ex)}</button>`;
    }).join("");
    if (box.getAttribute("data-examples-bound") !== "1") {
      box.setAttribute("data-examples-bound", "1");
      box.addEventListener("click", function (e) {
        const chip = e.target && e.target.closest ? e.target.closest("[data-hero-example]") : null;
        if (!chip) return;
        const q = chip.getAttribute("data-hero-example") || "";
        const heroIn = $("hero-search-input");
        if (heroIn) heroIn.value = q;
        handleHeroSearchSubmit();
      });
    }
  }

  // ==========================================================================
  // ON-DEVICE LOCAL AI ASSISTANT (PANELS 1 & 2, ZERO STARTUP COST, AS-10 HONEST)
  // ==========================================================================
  function hasPromptApi(caps) {
    if (!caps || typeof caps !== "object") return false;
    if (caps.hasPromptAPI) return true;
    return Boolean(caps.chromeBuiltIn && (caps.chromeBuiltIn.available || caps.chromeBuiltIn.downloadable));
  }

  function getAiModelLabel(modelKey, fallback) {
    const aiApi = getLocalAiApi();
    if (aiApi && aiApi.MODELS && aiApi.MODELS[modelKey] && aiApi.MODELS[modelKey].name) {
      return aiApi.MODELS[modelKey].name;
    }
    return fallback;
  }

  function buildAiModelOptionsHtml(caps, selectedModel) {
    const sel = selectedModel || "instant";
    const opts = [
      ["instant", getAiModelLabel("instant", "Quick Answer (Instant, 0 MB)")]
    ];
    if (hasPromptApi(caps)) {
      opts.push(["chrome-builtin", getAiModelLabel("chrome-builtin", "Browser Built-in AI (Free, 0 MB)")]);
    }
    opts.push(
      ["semantic", getAiModelLabel("semantic", "Smart Meaning Match (~21 MB, Free)")],
      ["smollm2-135m", getAiModelLabel("smollm2-135m", "Private On-Device AI - Fast (~112 MB)")],
      ["smollm2-360m", getAiModelLabel("smollm2-360m", "Private On-Device AI - Detailed (~259 MB)")]
    );
    return opts.map(function (item) {
      const val = item[0];
      const lbl = item[1];
      return `<option value="${esc(val)}"${val === sel ? " selected" : ""}>${esc(lbl)}</option>`;
    }).join("");
  }

  function buildAiBarHtml(panel, caps) {
    const p = panel === "million" ? "million" : "checker";
    const statusTxt = STATE.aiSelectedModel === "instant"
      ? "0 MB Instant"
      : "Ready · Private";
    return (
      `<div class="ai-bar" data-ai-panel="${esc(p)}">` +
        `<div class="ai-bar-head">` +
          `<div class="ai-title-grp">` +
            `<span class="t-meta ai-label">On-Device AI</span>` +
            `<span class="ai-meta">Local · Free · Private</span>` +
            `<span class="ai-meta" id="ai-status-${esc(p)}" role="status">${esc(statusTxt)}</span>` +
          `</div>` +
          `<div class="ai-controls">` +
            `<label class="sr-only" for="ai-model-${esc(p)}">On-device AI mode</label>` +
            `<select class="ai-select" id="ai-model-${esc(p)}" data-ai-action="select-model">` +
              buildAiModelOptionsHtml(caps, STATE.aiSelectedModel) +
            `</select>` +
            `<button type="button" class="btn-secondary ai-run-btn" id="ai-run-${esc(p)}" data-ai-action="run">Explain with Local AI</button>` +
            `<button type="button" class="btn-ghost" id="ai-clear-${esc(p)}" data-ai-action="clear-cache"${STATE.aiHasCachedWeights ? "" : " hidden"}>Clear AI Cache</button>` +
          `</div>` +
        `</div>` +
        `<div id="ai-progress-wrap-${esc(p)}" hidden>` +
          `<div class="ai-progress"><div class="ai-progress-fill" id="ai-progress-fill-${esc(p)}"></div></div>` +
          `<p class="ai-meta" id="ai-progress-note-${esc(p)}">Cached locally in your browser — never downloads twice</p>` +
        `</div>` +
        `<div class="ai-drawer" id="ai-drawer-${esc(p)}" hidden>` +
          `<div class="ai-output" id="ai-output-${esc(p)}" aria-live="polite"></div>` +
          `<div class="ai-sources" id="ai-sources-${esc(p)}"></div>` +
          `<p class="ai-meta ai-foot">On-device summary grounded in verified sections below · Not a Lean proof · Privacy: query never leaves your browser</p>` +
        `</div>` +
      `</div>`
    );
  }

  function setAiStatus(panel, text) {
    const el = $("ai-status-" + panel);
    if (el) el.textContent = String(text || "");
  }

  function syncAiClearButtons() {
    ["checker", "million"].forEach(function (p) {
      const btn = $("ai-clear-" + p);
      if (btn) btn.hidden = !STATE.aiHasCachedWeights;
    });
  }

  function syncAiModelSelects(modelKey) {
    STATE.aiSelectedModel = modelKey || "instant";
    ["checker", "million"].forEach(function (p) {
      const sel = $("ai-model-" + p);
      if (sel && sel.value !== STATE.aiSelectedModel) {
        sel.value = STATE.aiSelectedModel;
      }
      if (STATE.aiBusyPanel !== p) {
        if (STATE.aiSelectedModel === "instant") {
          setAiStatus(p, "0 MB Instant");
        } else {
          setAiStatus(p, "Ready · Private");
        }
      }
    });
  }

  function setAiBusyState(panel, busy) {
    STATE.aiBusyPanel = busy ? panel : null;
    const btn = $("ai-run-" + panel);
    if (btn) {
      btn.textContent = busy ? "Stop" : "Explain with Local AI";
      btn.setAttribute("data-running", busy ? "true" : "false");
    }
  }

  function hideAiProgress(panel) {
    const wrap = $("ai-progress-wrap-" + panel);
    const fill = $("ai-progress-fill-" + panel);
    if (wrap) wrap.hidden = true;
    if (fill) fill.style.width = "0%";
  }

  function updateAiProgress(panel, evt) {
    if (!evt) return;
    const wrap = $("ai-progress-wrap-" + panel);
    const fill = $("ai-progress-fill-" + panel);
    const note = $("ai-progress-note-" + panel);
    const pctRaw = typeof evt.overallProgress === "number"
      ? evt.overallProgress
      : (typeof evt.progress === "number" ? evt.progress : null);
    const pct = pctRaw !== null ? Math.max(0, Math.min(100, Math.round(pctRaw))) : null;

    STATE.aiHasCachedWeights = true;
    syncAiClearButtons();

    if (wrap) wrap.hidden = false;
    if (fill && pct !== null) fill.style.width = pct + "%";

    let mbPart = "";
    if (typeof evt.loaded === "number" && typeof evt.total === "number" && evt.total > 0) {
      const loadedMb = (evt.loaded / (1024 * 1024)).toFixed(1);
      const totalMb = (evt.total / (1024 * 1024)).toFixed(1);
      mbPart = ` (${loadedMb} / ${totalMb} MB)`;
    }
    if (pct !== null) {
      setAiStatus(panel, `Downloading ${pct}%${mbPart}`);
    } else {
      setAiStatus(panel, "Loading local model…");
    }
    if (note) {
      note.textContent = pct !== null
        ? `Downloading ${pct}%${mbPart} · Cached locally in your browser — never downloads twice`
        : "Cached locally in your browser — never downloads twice";
    }
  }

  function collapseAiDrawer(panel) {
    const drawer = $("ai-drawer-" + panel);
    if (drawer) drawer.hidden = true;
    hideAiProgress(panel);
  }

  function renderAiSources(panel, matches) {
    const box = $("ai-sources-" + panel);
    if (!box) return;
    if (!Array.isArray(matches) || matches.length === 0) {
      box.innerHTML = "";
      return;
    }
    box.innerHTML = matches.map(function (m) {
      const labelPrefix = m.isBinding === false ? "Inspect Advisory Item" : "Inspect Verified Rule";
      const citeShort = String(m.citation || m.headline || "Rule").slice(0, 64);
      return (
        `<button type="button" class="ai-src-link" ` +
          `data-ai-action="inspect-source" ` +
          `data-ai-ref-type="${esc(m.refType || panel)}" ` +
          `data-ai-ref-id="${esc(m.refId || "")}" ` +
          `data-ai-ref-slug="${esc(m.slug || "")}">` +
          `${esc(labelPrefix)}: ${esc(citeShort)}` +
        `</button>`
      );
    }).join("");
  }

  function mapRuleToAiMatch(r) {
    return {
      refType: "checker",
      refId: r.id,
      slug: "citizen-rights",
      citation: r.law_citation || "",
      verdict: r.verdict || "",
      headline: r.claim || "",
      summary: r.statutory_rule || "",
      mandate: r.sc_or_regulator_mandate || "",
      whatToSay: r.what_to_say || "",
      doNot: r.do_not || "",
      officerPenalty: r.officer_penalty || "",
      leanDecl: r.lean_decl || "",
      isBinding: true
    };
  }

  function mapMilCardToAiMatch(c, slug) {
    const isBinding = c.isBinding !== false && slug !== "reg-law-commission";
    return {
      refType: "million",
      refId: String(c.rowIdx),
      slug: slug,
      citation: c.citation || "",
      verdict: isBinding ? (c.verdictBadge || c.kind || "statute") : "advisory",
      headline: c.headline || "",
      summary: c.plainBody || c.exactQuote || "",
      whatToSay: c.whatToSay || "",
      doNot: c.doNot || "",
      officerPenalty: c.whatToDo || "",
      leanDecl: isBinding ? (c.leanDecl || "") : "",
      isBinding: isBinding
    };
  }

  function collectGroundedMatches(panel) {
    if (panel === "checker") {
      const q = $("search-input") ? $("search-input").value.trim() : "";
      const list = STATE.lastCheckerMatches.length
        ? STATE.lastCheckerMatches
        : searchRulesList(q, STATE.activeDept, STATE.rules);
      return list.slice(0, 3).map(mapRuleToAiMatch);
    }
    const slug = STATE.activeMilSlug;
    const pool = [];
    if (STATE.milPinnedCard) pool.push(STATE.milPinnedCard);
    for (let i = 0; i < STATE.lastMilItems.length && pool.length < 3; i++) {
      const item = STATE.lastMilItems[i];
      if (!pool.some(function (p) { return p.rowIdx === item.rowIdx; })) {
        pool.push(item);
      }
    }
    return pool.slice(0, 3).map(function (c) {
      return mapMilCardToAiMatch(c, slug);
    });
  }

  function ensureLocalAiClient() {
    if (STATE.aiClient) return STATE.aiClient;
    const aiApi = getLocalAiApi();
    if (!aiApi || typeof aiApi.createLocalAiClient !== "function") return null;
    STATE.aiClient = aiApi.createLocalAiClient({
      workerUrl: AI_WORKER_SCRIPT,
      onProgress: function (evt) {
        if (STATE.aiBusyPanel) {
          updateAiProgress(STATE.aiBusyPanel, evt);
        }
      },
      onStatus: function (evt) {
        if (!evt || !STATE.aiBusyPanel) return;
        if (evt.status === "ready") {
          hideAiProgress(STATE.aiBusyPanel);
          setAiStatus(STATE.aiBusyPanel, "Ready · Private");
        }
      }
    });
    return STATE.aiClient;
  }

  function formatBackendLabel(backend, modelKey) {
    if (modelKey === "instant" || backend === "local-js") return "0 MB Instant";
    return "Ready · Private";
  }

  async function runLocalAi(panel, forcedModelKey) {
    const p = panel === "million" ? "million" : "checker";
    const aiApi = getLocalAiApi();
    if (!aiApi) {
      showToast("Local AI module unavailable");
      return;
    }

    if (STATE.aiBusyPanel === p) {
      if (STATE.aiClient) STATE.aiClient.abort();
      setAiBusyState(p, false);
      hideAiProgress(p);
      setAiStatus(p, "Stopped");
      return;
    }

    if (STATE.aiBusyPanel && STATE.aiClient) {
      STATE.aiClient.abort();
      setAiBusyState(STATE.aiBusyPanel, false);
    }

    const selEl = $("ai-model-" + p);
    const modelKey = forcedModelKey || (selEl ? selEl.value : STATE.aiSelectedModel) || "instant";
    if (forcedModelKey) {
      syncAiModelSelects(forcedModelKey);
    }

    const q = p === "checker"
      ? ($("search-input") ? $("search-input").value.trim() : "")
      : ($("mil-search") ? $("mil-search").value.trim() : "");

    const drawer = $("ai-drawer-" + p);
    const outputEl = $("ai-output-" + p);

    if (!q) {
      if (drawer) drawer.hidden = false;
      if (outputEl) {
        outputEl.textContent = "Type your question above first (e.g. 'can police check my phone') so the on-device assistant can answer it.";
      }
      renderAiSources(p, []);
      setAiStatus(p, "Ready · Private");
      const targetIn = p === "checker" ? $("search-input") : $("mil-search");
      if (targetIn && typeof targetIn.focus === "function") targetIn.focus();
      return;
    }

    if (drawer) drawer.hidden = false;
    if (outputEl) outputEl.textContent = modelKey === "instant" ? "" : "Preparing on-device explanation…";

    setAiBusyState(p, true);
    hideAiProgress(p);

    const contextSummary = getAdvisorContextSummary(p);

    try {
      const client = ensureLocalAiClient();
      if (!client) throw new Error("On-device AI client unavailable");

      let matches = collectGroundedMatches(p);

      // Smart Meaning Match: rank rules/cards locally on device (~21 MB) and surface hits!
      if (modelKey === "semantic") {
        setAiStatus(p, "Matching locally…");
        const queryForSem = q;
        if (p === "checker" && STATE.rules.length > 0) {
          const ruleDocs = STATE.rules.map(function (r) {
            return {
              id: r.id,
              text: [
                r.claim || "",
                r.law_citation || "",
                (r.keywords || []).join(" "),
                r.statutory_rule || ""
              ].join(" ")
            };
          });
          const semRes = await client.semanticRank(queryForSem, ruleDocs, {
            topK: 5,
            onProgress: function (evt) { updateAiProgress(p, evt); }
          });
          hideAiProgress(p);
          STATE.aiHasCachedWeights = true;
          syncAiClearButtons();

          const rankedIds = (semRes && Array.isArray(semRes.matches) ? semRes.matches : [])
            .filter(function (m) { return m.score > 0.12; })
            .map(function (m) { return m.id; });
          const topIds = rankedIds.length
            ? rankedIds
            : (semRes && Array.isArray(semRes.matches) ? semRes.matches.slice(0, 3).map(function (m) { return m.id; }) : []);

          if (topIds.length > 0) {
            STATE.aiSemanticRuleIds = topIds;
            STATE.aiSemanticQuery = q;
            STATE.openCards.add(topIds[0]);
            renderRules(false);
            matches = topIds.slice(0, 3)
              .map(function (id) { return STATE.rulesById.get(id); })
              .filter(Boolean)
              .map(mapRuleToAiMatch);
          }
        } else if (p === "million" && STATE.lastMilItems.length > 0) {
          const slug = STATE.activeMilSlug;
          const milDocs = STATE.lastMilItems.map(function (c) {
            return {
              id: String(c.rowIdx),
              text: [c.headline || "", c.citation || "", c.plainBody || c.exactQuote || ""].join(" ")
            };
          });
          const semMil = await client.semanticRank(queryForSem, milDocs, {
            topK: 3,
            onProgress: function (evt) { updateAiProgress(p, evt); }
          });
          hideAiProgress(p);
          STATE.aiHasCachedWeights = true;
          syncAiClearButtons();

          const milRanked = (semMil && Array.isArray(semMil.matches) ? semMil.matches : [])
            .map(function (m) {
              const idx = parseInt(m.id, 10);
              return STATE.milCurrentItems.get(idx);
            })
            .filter(Boolean)
            .slice(0, 3);
          if (milRanked.length > 0) {
            matches = milRanked.map(function (c) { return mapMilCardToAiMatch(c, slug); });
          }
        }

        const semBrief = aiApi.buildDeterministicBrief(q, matches, contextSummary);
        if (outputEl) outputEl.textContent = semBrief.text;
        renderAiSources(p, matches);
        setAiStatus(p, "Ready · Private");
        return;
      }

      // Deterministic 0 MB Quick Answer / Browser Built-in / Private On-Device AI
      const res = await client.explain(q, matches, {
        modelKey: modelKey,
        contextSummary: contextSummary,
        onProgress: function (evt) {
          updateAiProgress(p, evt);
        },
        onToken: function (tokEvt) {
          if (STATE.aiBusyPanel !== p) return;
          hideAiProgress(p);
          if (outputEl && tokEvt && typeof tokEvt.fullText === "string") {
            outputEl.textContent = tokEvt.fullText;
          }
        }
      });

      hideAiProgress(p);
      if (modelKey === "smollm2-135m" || modelKey === "smollm2-360m") {
        STATE.aiHasCachedWeights = true;
        syncAiClearButtons();
      }

      let finalText = (res && res.text) || "";
      let usedFallback = Boolean(res && res.fallbackUsed);

      if (modelKey !== "instant" && matches.length > 0 && !usedFallback) {
        const check = aiApi.validateGroundedOutput(finalText, matches);
        if (!check || !check.valid) {
          finalText = aiApi.buildDeterministicBrief(q, matches, contextSummary).text;
          usedFallback = true;
        } else if (check.cleanedText) {
          finalText = check.cleanedText;
        }
      }

      if (outputEl) outputEl.textContent = finalText;
      renderAiSources(p, matches);

      if (res && res.aborted) {
        setAiStatus(p, "Stopped · Verified summary shown");
      } else if (usedFallback && modelKey !== "instant") {
        setAiStatus(p, "Verified fallback shown to keep citations exact");
      } else {
        setAiStatus(p, formatBackendLabel(res && res.backend, modelKey));
      }
    } catch (_) {
      hideAiProgress(p);
      const fallbackMatches = collectGroundedMatches(p);
      const fallbackBrief = aiApi.buildDeterministicBrief(q, fallbackMatches, contextSummary);
      if (outputEl) outputEl.textContent = fallbackBrief.text;
      renderAiSources(p, fallbackMatches);
      setAiStatus(p, "Verified fallback shown to keep citations exact");
    } finally {
      setAiBusyState(p, false);
    }
  }

  async function handleClearAiCache() {
    const aiApi = getLocalAiApi();
    try {
      if (STATE.aiClient && typeof STATE.aiClient.clearCache === "function") {
        await STATE.aiClient.clearCache();
      } else if (typeof caches !== "undefined" && typeof caches.keys === "function") {
        const names = await caches.keys();
        for (let i = 0; i < names.length; i++) {
          if (names[i] === "transformers-cache" || /transformers|huggingface|onnx/i.test(names[i])) {
            await caches.delete(names[i]);
          }
        }
      }
    } catch (_) {}
    STATE.aiHasCachedWeights = false;
    syncAiClearButtons();
    ["checker", "million"].forEach(function (p) {
      setAiStatus(p, STATE.aiSelectedModel === "instant" ? "0 MB Instant" : "Ready · Private");
    });
    if (aiApi) showToast("Local AI model cache cleared");
  }

  function inspectAiSource(refType, refId, refSlug) {
    if (!refId) return;
    if (refType === "checker") {
      STATE.openCards.add(refId);
      const cardEl = $("card-" + refId);
      if (cardEl) {
        cardEl.classList.add("open");
        const headBtn = cardEl.querySelector(".row-head");
        if (headBtn) headBtn.setAttribute("aria-expanded", "true");
        const plusEl = cardEl.querySelector(".row-plus");
        if (plusEl) plusEl.textContent = "\u2212";
        const bodyEl = $("card-body-" + refId);
        if (bodyEl) bodyEl.hidden = false;
        scrollToElementId("card-" + refId);
      } else {
        openRuleById(refId);
      }
      return;
    }
    const rowIdx = parseInt(refId, 10);
    if (!Number.isInteger(rowIdx)) return;
    const slug = refSlug || STATE.activeMilSlug;
    STATE.milOpenCards.add(slug + ":" + rowIdx);
    const milCardEl = $("mil-card-" + rowIdx);
    if (milCardEl) {
      milCardEl.classList.add("open");
      const headBtn = milCardEl.querySelector(".row-head");
      if (headBtn) headBtn.setAttribute("aria-expanded", "true");
      const plusEl = milCardEl.querySelector(".row-plus");
      if (plusEl) plusEl.textContent = "\u2212";
      const bodyEl = $("mil-card-body-" + rowIdx);
      if (bodyEl) bodyEl.hidden = false;
      scrollToElementId("mil-card-" + rowIdx);
    }
  }

  function bindAiMountEvents(panel) {
    const mount = $("ai-mount-" + panel);
    if (!mount || mount.getAttribute("data-ai-bound") === "1") return;
    mount.setAttribute("data-ai-bound", "1");

    mount.addEventListener("change", function (e) {
      const sel = e.target && e.target.closest ? e.target.closest('[data-ai-action="select-model"]') : null;
      if (!sel) return;
      syncAiModelSelects(sel.value);
    });

    mount.addEventListener("click", function (e) {
      const actEl = e.target && e.target.closest ? e.target.closest("[data-ai-action]") : null;
      if (!actEl) return;
      const action = actEl.getAttribute("data-ai-action");
      if (action === "run") {
        runLocalAi(panel);
      } else if (action === "clear-cache") {
        handleClearAiCache();
      } else if (action === "inspect-source") {
        inspectAiSource(
          actEl.getAttribute("data-ai-ref-type"),
          actEl.getAttribute("data-ai-ref-id"),
          actEl.getAttribute("data-ai-ref-slug")
        );
      }
    });
  }

  function initLocalAiMounts() {
    if (typeof document === "undefined") return;
    const aiApi = getLocalAiApi();
    if (!aiApi) return;

    ["checker", "million"].forEach(function (panel) {
      const mount = $("ai-mount-" + panel);
      if (!mount) return;
      mount.innerHTML = buildAiBarHtml(panel, STATE.aiCaps);
      bindAiMountEvents(panel);
    });

    // Purely local capability & Cache API detection (ZERO network calls, ZERO worker spawns)
    if (typeof aiApi.detectCapabilities === "function") {
      Promise.resolve(aiApi.detectCapabilities()).then(function (caps) {
        STATE.aiCaps = caps;
        if (hasPromptApi(caps)) {
          ["checker", "million"].forEach(function (panel) {
            const sel = $("ai-model-" + panel);
            if (sel && !sel.querySelector('option[value="chrome-builtin"]')) {
              const opt = document.createElement("option");
              opt.value = "chrome-builtin";
              opt.textContent = getAiModelLabel("chrome-builtin", "Browser Built-in AI (Free, 0 MB)");
              sel.insertBefore(opt, sel.options[1] || null);
            }
          });
        }
      }).catch(function () {});
    }

    if (typeof caches !== "undefined" && typeof caches.keys === "function") {
      caches.keys().then(function (names) {
        const hasCached = Array.isArray(names) && names.some(function (n) {
          return n === "transformers-cache" || /transformers|huggingface|onnx/i.test(n);
        });
        if (hasCached) {
          STATE.aiHasCachedWeights = true;
          syncAiClearButtons();
        }
      }).catch(function () {});
    }
  }

  // ==========================================================================
  // PANEL 2: EVERY LAW IN INDIA (1,162,516+ VIA WEB WORKER)
  // ==========================================================================
  function updateMilAdvisoryVisibility(slug, meta) {
    const isAdvisory = slug === "reg-law-commission" || Boolean(meta && meta.binding === false);
    const advBanner = $("mil-advisory-banner");
    if (advBanner) advBanner.hidden = !isAdvisory;
    const proofMark = $("mil-proof-mark");
    if (proofMark) proofMark.hidden = isAdvisory;
  }

  function getJurisShortLabel(shard) {
    if (!shard) return "";
    return JURIS_SHORT_LABELS[shard.slug] || shard.label || shard.slug;
  }

  function renderJurisdictionDirectory() {
    const grid = $("mil-juris-grid");
    if (!grid || !STATE.manifest) return;
    const shards = Array.isArray(STATE.manifest.shards) ? STATE.manifest.shards : [];
    if (!shards.length) {
      grid.innerHTML = "";
      return;
    }

    const unionShards = shards
      .filter(function (s) { return s.tier === "constitution" || s.tier === "central"; })
      .sort(function (a, b) {
        return (a.slug === "constitution" ? 0 : 1) - (b.slug === "constitution" ? 0 : 1);
      });

    const stateShards = shards
      .filter(function (s) { return s.tier === "state"; })
      .sort(function (a, b) {
        return String(a.label || a.slug).localeCompare(String(b.label || b.slug));
      });

    const utShards = shards
      .filter(function (s) { return s.tier === "ut"; })
      .sort(function (a, b) {
        return String(a.slug || "").localeCompare(String(b.slug || ""));
      });

    const regShards = shards
      .filter(function (s) { return s.tier === "regulator"; })
      .sort(function (a, b) {
        const ia = REGULATOR_ORDER.indexOf(a.slug);
        const ib = REGULATOR_ORDER.indexOf(b.slug);
        if (ia !== -1 && ib !== -1) return ia - ib;
        if (ia !== -1) return -1;
        if (ib !== -1) return 1;
        return String(a.label || a.slug).localeCompare(String(b.label || b.slug));
      });

    const regBindCnt = regShards.filter(function (s) {
      return s.binding !== false && s.slug !== "reg-law-commission";
    }).length;
    const regAdvCnt = regShards.length - regBindCnt;
    const regTitle = regAdvCnt > 0
      ? `${regShards.length} Regulators (${regBindCnt} Binding · ${regAdvCnt} Advisory)`
      : `${regShards.length} Regulators`;

    const sections = [
      { key: "union", title: `Union & Constitution (${unionShards.length})`, items: unionShards },
      { key: "states", title: `${stateShards.length} States`, items: stateShards },
      { key: "uts", title: `${utShards.length} Union Territories`, items: utShards },
      { key: "regulators", title: regTitle, items: regShards }
    ];

    grid.innerHTML = sections.map(function (sec) {
      if (!sec.items.length) return "";
      let bindingSum = 0;
      let advisorySum = 0;
      for (let i = 0; i < sec.items.length; i++) {
        const n = sec.items[i].norms || 0;
        if (sec.items[i].binding === false || sec.items[i].slug === "reg-law-commission") {
          advisorySum += n;
        } else {
          bindingSum += n;
        }
      }
      const metaSummary = advisorySum > 0
        ? `${bindingSum.toLocaleString()} active · ${advisorySum.toLocaleString()} advisory`
        : `${bindingSum.toLocaleString()} rules`;

      const itemsHtml = sec.items.map(function (s) {
        const isActive = s.slug === STATE.activeMilSlug;
        const isAdvisory = s.binding === false || s.slug === "reg-law-commission";
        const shortName = getJurisShortLabel(s);
        const titleAttr = isAdvisory
          ? `${s.label || shortName} — Advisory only (not active binding law)`
          : (s.label || shortName);
        const advTag = isAdvisory ? ` <em class="juris-adv">Advisory</em>` : "";
        return (
          `<a class="juris-item${isActive ? " active" : ""}${isAdvisory ? " juris-item--adv" : ""}" ` +
            `href="#view=million&amp;place=${esc(s.slug)}" ` +
            `data-shard="${esc(s.slug)}" ` +
            `title="${esc(titleAttr)}"` +
            `${isActive ? ' aria-current="true"' : ""}>` +
            `<span class="juris-name">${esc(shortName)}${advTag}</span>` +
            `<span class="juris-cnt tnum">${(s.norms || 0).toLocaleString()}</span>` +
          `</a>`
        );
      }).join("");

      return (
        `<div class="juris-group" data-juris-group="${esc(sec.key)}">` +
          `<div class="juris-group-hd"><span>${esc(sec.title)}</span><span class="tnum">${esc(metaSummary)}</span></div>` +
          `<div class="juris-list">${itemsHtml}</div>` +
        `</div>`
      );
    }).join("");
  }

  function initMillionExplorer() {
    if (!STATE.manifest) return;
    const shards = STATE.manifest.shards || [];
    const totalSections = shards.reduce(function (acc, s) {
      return acc + (s.sections || 0);
    }, 0);
    const totalBinding = STATE.manifest.total_binding || 1162516;

    const elBinding = $("mil-stat-binding");
    const elJuris = $("mil-stat-juris");
    const elSections = $("mil-stat-sections");
    const elHeroCount = $("hero-rule-count");
    if (elBinding) elBinding.textContent = totalBinding.toLocaleString();
    if (elJuris) elJuris.textContent = String(STATE.manifest.total_jurisdictions || shards.length);
    if (elSections) elSections.textContent = totalSections.toLocaleString();
    if (elHeroCount) elHeroCount.textContent = totalBinding.toLocaleString();

    const sel = $("mil-shard");
    if (sel) {
      sel.innerHTML = "";
      const groups = [
        ["Constitution of India (Your Basic Rights)", shards.filter(function (s) { return s.tier === "constitution"; })],
        ["All-India Central Laws (Parliament)", shards.filter(function (s) { return s.tier === "central"; })],
        ["28 States", shards.filter(function (s) { return s.tier === "state"; })],
        ["8 Union Territories", shards.filter(function (s) { return s.tier === "ut"; })],
        ["Regulators (Banks, Stocks, Tax, Insurance, Telecom & More)", shards.filter(function (s) { return s.tier === "regulator"; })]
      ];
      groups.forEach(function (grp) {
        const label = grp[0];
        const list = grp[1];
        if (!list.length) return;
        const og = document.createElement("optgroup");
        og.label = label;
        list.forEach(function (s) {
          const opt = document.createElement("option");
          opt.value = s.slug;
          const suffix = s.binding === false ? " — Advisory Only (Not Active Law)" : "";
          opt.textContent = `${s.label}${suffix} (${(s.norms || 0).toLocaleString()} rules)`;
          og.appendChild(opt);
        });
        sel.appendChild(og);
      });
      sel.value = STATE.activeMilSlug;
    }

    const kindSel = $("mil-kind");
    if (kindSel) {
      const prevVal = kindSel.value || "all";
      kindSel.innerHTML = "";
      const allOpt = document.createElement("option");
      allOpt.value = "all";
      allOpt.textContent = "All Types";
      kindSel.appendChild(allOpt);

      const manifestKinds = STATE.manifest.kinds || MIL_KIND_ORDER;
      MIL_KIND_ORDER.forEach(function (k) {
        if (manifestKinds.indexOf(k) !== -1) {
          const opt = document.createElement("option");
          opt.value = k;
          opt.textContent = MIL_KIND_LABELS[k] || k;
          kindSel.appendChild(opt);
        }
      });
      kindSel.value = prevVal;
    }

    renderJurisdictionDirectory();
    updateMilQuickButtons();
    updateMilAdvisoryVisibility(STATE.activeMilSlug, getShardMeta(STATE.activeMilSlug));
  }

  function initMillionControls() {
    initMillionExplorer();
  }

  function updateMilQuickButtons() {
    ["mil-quick-bar", "mil-juris-grid"].forEach(function (id) {
      const box = $(id);
      if (!box) return;
      const links = box.querySelectorAll("[data-shard]");
      for (let i = 0; i < links.length; i++) {
        const isActive = links[i].getAttribute("data-shard") === STATE.activeMilSlug;
        links[i].classList.toggle("active", isActive);
        if (isActive) links[i].setAttribute("aria-current", "true");
        else links[i].removeAttribute("aria-current");
      }
    });
  }

  function setMilStatus(text, stateClass) {
    const el = $("mil-shard-status");
    if (!el) return;
    el.textContent = text;
    el.classList.remove("is-loading", "is-ready", "is-error");
    if (stateClass) el.classList.add(stateClass);
  }

  function updateKindFacetCounts(kindCounts) {
    const kindSel = $("mil-kind");
    if (!kindSel || !kindCounts) return;
    const opts = kindSel.options;
    for (let i = 0; i < opts.length; i++) {
      const opt = opts[i];
      const val = opt.value;
      if (val === "all") {
        opt.textContent = `All Types (${(kindCounts.all || 0).toLocaleString()})`;
      } else {
        const base = MIL_KIND_LABELS[val] || val;
        const cnt = kindCounts[val] || 0;
        opt.textContent = `${base} (${cnt.toLocaleString()})`;
      }
    }
  }

  function renderCrossHits(crossMatches) {
    const bar = $("mil-cross-hits");
    if (!bar) return;
    if (!Array.isArray(crossMatches) || crossMatches.length === 0) {
      bar.innerHTML = "";
      bar.hidden = true;
      return;
    }
    const itemsHtml = crossMatches.map(function (m) {
      return (
        `<button type="button" class="editorial-link-btn" data-cross-shard="${esc(m.slug)}">` +
        `${esc(m.label)} <span class="tnum">${(m.count || 0).toLocaleString()}</span>` +
        `</button>`
      );
    }).join("");
    bar.innerHTML = `<span>Also matched in</span>${itemsHtml}`;
    bar.hidden = false;
  }

  function initSearchWorker() {
    if (STATE.worker || STATE.workerFailed) return;
    if (typeof Worker !== "function") {
      STATE.workerFailed = true;
      return;
    }
    try {
      const w = new Worker(WORKER_SCRIPT);
      w.onmessage = function (ev) {
        onWorkerMessage(ev && ev.data);
      };
      w.onerror = function (err) {
        STATE.workerFailed = true;
        setMilStatus("Search worker error", "is-error");
        const resultsEl = $("mil-results");
        if (resultsEl && STATE.activeMode === "million") {
          resultsEl.innerHTML =
            `<div class="error-strip">` +
              `${svgIcon("ic-alert", "icon-svg")} ` +
              `<strong>Background search worker could not start:</strong> ${esc((err && err.message) || "Please reload the page over HTTPS.")}` +
            `</div>`;
        }
      };

      const isHttp = typeof window !== "undefined" && window.location && /^https?:$/i.test(window.location.protocol);
      const baseUrl = isHttp ? new URL("./", window.location.href).href : REMOTE_BASE_URL;
      const version = computeManifestVersion(STATE.manifest);

      STATE.worker = w;
      w.postMessage({
        type: "init",
        reqId: nextReqId(),
        manifest: STATE.manifest,
        jurisdictions: STATE.jurisdictions,
        baseUrl: baseUrl,
        version: version
      });
    } catch (_) {
      STATE.workerFailed = true;
    }
  }

  function dispatchMilQuery() {
    const slug = STATE.activeMilSlug;
    const meta = getShardMeta(slug);
    updateMilAdvisoryVisibility(slug, meta);

    if (!STATE.worker) {
      initSearchWorker();
    }

    const resultsEl = $("mil-results");
    if (!STATE.worker) {
      setMilStatus("Unavailable", "is-error");
      if (resultsEl) {
        resultsEl.innerHTML =
          `<div class="error-strip">` +
            `${svgIcon("ic-alert", "icon-svg")} ` +
            `<strong>Offline search engine requires HTTPS or localhost.</strong> Open this site on GitHub Pages or via a local web server to search all 1,162,516+ rules.` +
          `</div>`;
      }
      return;
    }

    const query = ($("mil-search") ? $("mil-search").value : "") || "";
    const kind = ($("mil-kind") ? $("mil-kind").value : "all") || "all";
    const provisoOnly = Boolean($("mil-proviso") && $("mil-proviso").checked);
    const nonObstanteOnly = Boolean($("mil-nonobstante") && $("mil-nonobstante").checked);

    const reqId = nextReqId();
    STATE.latestQueryReqId = reqId;

    setMilStatus("Searching…", "is-loading");
    if (resultsEl && !STATE.milCurrentItems.size) {
      resultsEl.innerHTML = `<p class="loading-line">Searching rules…</p>`;
    }

    STATE.worker.postMessage({
      type: "query",
      reqId: reqId,
      slug: slug,
      query: query,
      kind: kind,
      provisoOnly: provisoOnly,
      nonObstanteOnly: nonObstanteOnly,
      page: STATE.milPage,
      pageSize: MIL_PAGE_SIZE
    });
  }

  function requestCardDetail(slug, rowIdx, callback) {
    if (!STATE.worker) {
      if (callback) callback(null, new Error("Search worker unavailable"));
      return;
    }
    const reqId = nextReqId();
    STATE.pendingCardCallbacks.set(reqId, callback);
    STATE.worker.postMessage({
      type: "get-card",
      reqId: reqId,
      slug: slug,
      rowIdx: rowIdx
    });
  }

  function onWorkerMessage(msg) {
    if (!msg || typeof msg !== "object") return;

    if (msg.type === "ready") {
      return;
    }

    if (msg.type === "global-index-ready") {
      const milSearch = $("mil-search");
      const crossEl = $("mil-cross-hits");
      const q = milSearch ? milSearch.value.trim() : "";
      if (STATE.view === "workspace" && STATE.activeMode === "million" && q.length >= 2 && crossEl && crossEl.hidden && STATE.worker) {
        const reqId = nextReqId();
        STATE.latestCrossReqId = reqId;
        STATE.worker.postMessage({
          type: "global-search",
          reqId: reqId,
          query: q,
          limit: 7
        });
      }
      return;
    }

    if (msg.type === "global-search-result") {
      if (msg.reqId !== STATE.latestCrossReqId) return;
      const curQ = ($("mil-search") ? $("mil-search").value : "").trim();
      if (curQ.length < 2) return;
      const filtered = (msg.jurisdictions || []).filter(function (j) {
        return j.slug !== STATE.activeMilSlug;
      }).slice(0, 6);
      renderCrossHits(filtered);
      return;
    }

    if (msg.type === "shard-progress") {
      if (msg.reqId !== STATE.latestQueryReqId) return;
      const resultsEl = $("mil-results");
      if (msg.stage === "cache") {
        setMilStatus("Checking cache…", "is-loading");
      } else if (msg.stage === "downloading") {
        setMilStatus("Downloading rules…", "is-loading");
        if (resultsEl) resultsEl.innerHTML = `<p class="loading-line">Downloading statutory shard…</p>`;
      } else if (msg.stage === "indexing") {
        setMilStatus("Indexing rules…", "is-loading");
      }
      return;
    }

    if (msg.type === "card-detail") {
      const cb = STATE.pendingCardCallbacks.get(msg.reqId);
      STATE.pendingCardCallbacks.delete(msg.reqId);
      if (cb) cb(msg.card, null);
      return;
    }

    if (msg.type === "query-result") {
      if (msg.reqId !== STATE.latestQueryReqId) return;
      STATE.latestCrossReqId = 0;
      renderMilQueryResult(msg);
      return;
    }

    if (msg.type === "error") {
      if (STATE.pendingCardCallbacks.has(msg.reqId)) {
        const cb = STATE.pendingCardCallbacks.get(msg.reqId);
        STATE.pendingCardCallbacks.delete(msg.reqId);
        if (cb) cb(null, new Error(msg.message || "Worker error"));
        return;
      }
      if (msg.reqId && msg.reqId !== STATE.latestQueryReqId) return;
      setMilStatus("Could not load", "is-error");
      const pagerTop = $("mil-pager-top");
      const pagerBot = $("mil-pager-bot");
      if (pagerTop) pagerTop.hidden = true;
      if (pagerBot) pagerBot.hidden = true;
      const resultsEl = $("mil-results");
      if (resultsEl) {
        const meta = getShardMeta(msg.slug || STATE.activeMilSlug);
        resultsEl.innerHTML =
          `<div class="error-strip">` +
            `<p>${svgIcon("ic-alert", "icon-svg")} <strong>Could not load rules for &ldquo;${esc(meta ? meta.label : STATE.activeMilSlug)}&rdquo;:</strong> ${esc(msg.message || "Network or decompression error.")}</p>` +
            `<div class="row-actions"><button type="button" class="btn-secondary" data-action="retry-mil">Retry</button></div>` +
          `</div>`;
      }
    }
  }

  function renderMilQueryResult(msg) {
    const slug = msg.slug || STATE.activeMilSlug;
    const meta = msg.meta || getShardMeta(slug);
    const placeName = meta ? meta.label : slug;

    STATE.milPage = msg.page || 1;
    STATE.milTotalPages = msg.totalPages || 1;
    STATE.milTotal = msg.total || 0;
    STATE.milCurrentItems.clear();

    const items = Array.isArray(msg.items) ? msg.items : [];
    STATE.lastMilItems = items.slice();
    for (let i = 0; i < items.length; i++) {
      STATE.milCurrentItems.set(items[i].rowIdx, items[i]);
    }

    setMilStatus(`${(msg.totalShard || 0).toLocaleString()} rules ready`, "is-ready");
    updateKindFacetCounts(msg.kindCounts);
    renderCrossHits(msg.crossMatches || []);
    updateMilAdvisoryVisibility(slug, meta);

    const startIdx = (STATE.milPage - 1) * (msg.pageSize || MIL_PAGE_SIZE);
    const endIdx = Math.min(STATE.milTotal, startIdx + items.length);
    const metaText = STATE.milTotal === 0
      ? `0 matching rules in ${placeName} (${(msg.totalShard || 0).toLocaleString()} total)`
      : `Showing ${(startIdx + 1).toLocaleString()}–${endIdx.toLocaleString()} of ${STATE.milTotal.toLocaleString()} rules in ${placeName}`;
    const pageText = `Page ${STATE.milPage.toLocaleString()} of ${STATE.milTotalPages.toLocaleString()}`;

    const elMetaTop = $("mil-results-meta");
    const elMetaBot = $("mil-results-meta-bot");
    const elPageTop = $("mil-page-top");
    const elPageBot = $("mil-page-bot");
    if (elMetaTop) elMetaTop.textContent = metaText;
    if (elMetaBot) elMetaBot.textContent = metaText;
    if (elPageTop) elPageTop.textContent = pageText;
    if (elPageBot) elPageBot.textContent = pageText;

    const prevDisabled = STATE.milPage <= 1;
    const nextDisabled = STATE.milPage >= STATE.milTotalPages;
    ["mil-prev-top", "mil-prev-bot"].forEach(function (id) {
      const b = $(id);
      if (b) b.disabled = prevDisabled;
    });
    ["mil-next-top", "mil-next-bot"].forEach(function (id) {
      const b = $(id);
      if (b) b.disabled = nextDisabled;
    });

    const pagerTop = $("mil-pager-top");
    const pagerBot = $("mil-pager-bot");
    if (pagerTop) pagerTop.hidden = false;
    if (pagerBot) pagerBot.hidden = STATE.milTotal === 0;

    let scrollToRowIdx = null;
    if (STATE.pendingMilRow !== null) {
      const targetRow = STATE.pendingMilRow;
      STATE.pendingMilRow = null;
      if (STATE.milCurrentItems.has(targetRow)) {
        STATE.milOpenCards.add(slug + ":" + targetRow);
        scrollToRowIdx = targetRow;
      } else {
        requestCardDetail(slug, targetRow, function (card) {
          if (!card || STATE.activeMilSlug !== slug) return;
          STATE.milPinnedCard = card;
          STATE.milCurrentItems.set(card.rowIdx, card);
          STATE.milOpenCards.add(slug + ":" + card.rowIdx);
          renderMilCardsList(slug, items, placeName);
          scrollToElementId("mil-card-" + card.rowIdx);
        });
      }
    }

    renderMilCardsList(slug, items, placeName);
    const milQ = $("mil-search") ? $("mil-search").value.trim() : "";
    renderAdvisorForPanel("million", milQ, milQ ? searchRulesList(milQ, "all", STATE.rules) : [], items);
    if (scrollToRowIdx !== null) {
      scrollToElementId("mil-card-" + scrollToRowIdx);
    }
  }

  function renderMilCardsList(slug, items, placeName) {
    const resultsEl = $("mil-results");
    if (!resultsEl) return;

    const htmlParts = [];
    if (STATE.milPinnedCard && !items.some(function (it) { return it.rowIdx === STATE.milPinnedCard.rowIdx; })) {
      const pc = STATE.milPinnedCard;
      STATE.milCurrentItems.set(pc.rowIdx, pc);
      htmlParts.push(renderMilCardHtml(pc, slug, STATE.milOpenCards.has(slug + ":" + pc.rowIdx)));
    }

    if (items.length === 0 && htmlParts.length === 0) {
      const q = ($("mil-search") ? $("mil-search").value : "") || "";
      resultsEl.innerHTML =
        `<div class="empty-state">` +
          `<h3>No rules matched ${q ? "&ldquo;" + esc(q) + "&rdquo;" : "these filters"} in ${esc(placeName)}.</h3>` +
          `<p>Try switching to <strong>Central Laws (All India)</strong>, <strong>RBI (Banks)</strong>, or another jurisdiction above — or reset filters.</p>` +
          `<div class="row-actions">` +
            (slug !== "central"
              ? `<button type="button" class="btn-primary" data-action="jump-central">Search Central Laws</button>`
              : "") +
            `<button type="button" class="btn-secondary" data-action="reset-mil">Reset Filters</button>` +
          `</div>` +
        `</div>`;
      return;
    }

    for (let i = 0; i < items.length; i++) {
      const c = items[i];
      const isOpen = STATE.milOpenCards.has(slug + ":" + c.rowIdx);
      htmlParts.push(renderMilCardHtml(c, slug, isOpen));
    }
    resultsEl.innerHTML = htmlParts.join("");
  }

  function selectMilShard(slug, opts) {
    const valid = getShardMeta(slug);
    if (!valid) return;
    STATE.activeMilSlug = slug;
    STATE.milOpenCards.clear();
    STATE.milPinnedCard = null;
    STATE.milCurrentItems.clear();
    STATE.lastMilItems = [];
    STATE.milPage = 1;
    collapseAiDrawer("million");
    const sel = $("mil-shard");
    if (sel) sel.value = slug;
    updateMilQuickButtons();
    updateMilAdvisoryVisibility(slug, valid);
    if (!opts || !opts.skipHash) syncUrlHash();
    dispatchMilQuery();
  }

  function resetMilFilters() {
    const searchEl = $("mil-search");
    const kindEl = $("mil-kind");
    const provEl = $("mil-proviso");
    const nonObsEl = $("mil-nonobstante");
    if (searchEl) searchEl.value = "";
    if (kindEl) kindEl.value = "all";
    if (provEl) provEl.checked = false;
    if (nonObsEl) nonObsEl.checked = false;
    STATE.milPage = 1;
    STATE.milPinnedCard = null;
    collapseAiDrawer("million");
    syncUrlHash();
    dispatchMilQuery();
  }

  function milStepPage(delta) {
    const next = Math.min(STATE.milTotalPages, Math.max(1, STATE.milPage + delta));
    if (next === STATE.milPage) return;
    STATE.milPage = next;
    STATE.milPinnedCard = null;
    syncUrlHash();
    dispatchMilQuery();
    const panel = $("panel-million");
    if (panel && typeof panel.scrollIntoView === "function") {
      panel.scrollIntoView({ behavior: getScrollBehavior(), block: "start" });
    }
  }

  function toggleMilCard(rowIdx) {
    const key = STATE.activeMilSlug + ":" + rowIdx;
    const isNowOpen = !STATE.milOpenCards.has(key);
    if (isNowOpen) STATE.milOpenCards.add(key);
    else STATE.milOpenCards.delete(key);

    const cardEl = $("mil-card-" + rowIdx);
    if (cardEl) {
      cardEl.classList.toggle("open", isNowOpen);
      const headBtn = cardEl.querySelector(".row-head");
      if (headBtn) headBtn.setAttribute("aria-expanded", isNowOpen ? "true" : "false");
      const plusEl = cardEl.querySelector(".row-plus");
      if (plusEl) plusEl.textContent = isNowOpen ? "\u2212" : "+";
      const bodyEl = $("mil-card-body-" + rowIdx);
      if (bodyEl) bodyEl.hidden = !isNowOpen;
    }
  }

  function withMilCard(rowIdx, fn) {
    const cached = STATE.milCurrentItems.get(rowIdx);
    if (cached) {
      fn(cached);
      return;
    }
    requestCardDetail(STATE.activeMilSlug, rowIdx, function (card) {
      if (card) {
        STATE.milCurrentItems.set(rowIdx, card);
        fn(card);
      }
    });
  }

  function scrollToElementId(id) {
    const doScroll = function () {
      const el = $(id);
      if (el && typeof el.scrollIntoView === "function") {
        el.scrollIntoView({ behavior: getScrollBehavior(), block: "start" });
      }
    };
    if (typeof requestAnimationFrame === "function") {
      requestAnimationFrame(doScroll);
    } else {
      doScroll();
    }
  }

  // ==========================================================================
  // PANEL 3: RTI ACT 2005 BUILDER + 1-CLICK UPI PAYMENT & QR ENGINE
  // ==========================================================================
  function getRtiFeeInfoSafe(jCode, bpl, docMode, tier) {
    const upi = getUpiApi();
    if (upi && typeof upi.getFeeInfo === "function") {
      return upi.getFeeInfo(jCode, { bpl: Boolean(bpl), docMode: docMode === "s19" ? "s19" : "s6", tier: tier });
    }
    const isExempt = Boolean(bpl) || docMode === "s19";
    const amount = isExempt ? 0 : 10;
    return {
      code: jCode || "CENTRAL",
      name: "Central Government",
      docMode: docMode === "s19" ? "s19" : "s6",
      amount: amount,
      displayAmount: "\u20B9" + amount,
      exempt: isExempt,
      exemptReason: bpl
        ? "Exempt under Section 7(5) proviso (Below Poverty Line card holder)."
        : (docMode === "s19" ? "No statutory fee for Section 19(1) First Appeal." : ""),
      feeRuleNote: "RTI Rules, 2012 — Rs. 10 via rtionline.gov.in (SBI ePay UPI) or India Post e-IPO.",
      portalUrl: docMode === "s19" ? "https://rtionline.gov.in/appeal/appeal.php" : "https://rtionline.gov.in/request/request.php",
      portalHomeUrl: "https://rtionline.gov.in/",
      portalSupportsUpi: true,
      hasSlabs: false,
      ipoCaveat: false,
      eipoUrl: "https://www.epostoffice.gov.in/",
      eipoNote: "Buy India Post e-IPO payable to the Accounts Officer."
    };
  }

  function buildRtiLetterText(params) {
    const j = params.jurisdiction || { code: "CENTRAL", name: "Central Government" };
    const jCode = params.jurisCode || j.code || "CENTRAL";
    const auth = params.authority || "[Name of Public Authority]";
    const name = params.name || "[YOUR FULL NAME]";
    const phone = params.phone || "[PHONE / EMAIL]";
    const addr = params.address || "[YOUR POSTAL ADDRESS WITH PIN]";
    const dt = params.date || getTodayLocalISO();
    const ref = params.ref || "";
    const officer = params.officer || "";
    const urgent = Boolean(params.urgent);
    const bpl = Boolean(params.bpl);
    const rawQs = Array.isArray(params.questions) ? params.questions : [];
    const selRule = params.selectedRule || null;
    const docMode = params.docMode === "s19" ? "s19" : "s6";
    const todayStr = params.todayStr || getTodayLocalISO();
    const tier = params.tier !== undefined ? params.tier : 10;
    const feeInfo = params.feeInfo || getRtiFeeInfoSafe(jCode, bpl, docMode, tier);

    const qBlock = rawQs.map(function (q, i) {
      return `  ${i + 1}. ${q}`;
    }).join("\n");

    const feeSentenceS6 = feeInfo.exempt
      ? `Rs. 0/- (${feeInfo.exemptReason})`
      : `Rs. ${feeInfo.amount}/- (${feeInfo.displayAmount}) statutory application fee (${feeInfo.name}) paid via Official Online RTI Portal UPI / Indian Postal Order (IPO) / Treasury Challan / Demand Draft.`;

    const feeSentenceS19 = feeInfo.exempt
      ? `Rs. 0/- (${feeInfo.exemptReason})`
      : `Rs. ${feeInfo.amount}/- (${feeInfo.displayAmount}) statutory First Appeal fee (${feeInfo.name}).`;

    if (docMode === "s6") {
      return (
`APPLICATION FOR INFORMATION UNDER SECTION 6(1) OF THE RIGHT TO INFORMATION ACT, 2005
${urgent ? "URGENT: CONCERNING LIFE OR LIBERTY — 48-HOUR MANDATORY REPLY UNDER SECTION 7(1) PROVISO" : ""}
Date: ${todayStr}

To,
The Central / State Public Information Officer (CPIO / SPIO),
${auth}
Jurisdiction: ${j.name}

Subject: Request for certified copies of official records under Section 6(1) read with Section 2(f) & 2(j) of the Right to Information Act, 2005${ref ? " (Ref: " + ref + ")" : ""}.

Sir / Madam,

I, ${name}, am a citizen of India and hereby seek the following information/records held by or under the control of your Public Authority under the Right to Information Act, 2005:

1. PARTICULARS OF APPLICANT:
   Name: ${name}
   Address: ${addr}
   Contact: ${phone}

2. CONTEXT OF RECORDS SOUGHT:
   Date of Incident / Interaction: ${dt}${ref ? "\n   Reference / Application / FIR / Vehicle No.: " + ref : ""}${officer ? "\n   Concerned Officer / Counter / Station: " + officer : ""}${selRule ? "\n   Relevant Statutory Framework: " + selRule.law_citation : ""}

3. SPECIFIC INFORMATION / CERTIFIED RECORDS REQUESTED (Section 2(f) & 2(j)):
${qBlock}

4. STATUTORY TIMELINE & FEE:
   - Fee: ${feeSentenceS6}
   - Under Section 6(2) of the RTI Act, 2005, an applicant is not required to give any reason for requesting the information.
   - If any part of this application pertains to another Public Authority, kindly transfer it under Section 6(3) within 5 days under intimation to me.
   - Kindly furnish the certified information within ${urgent ? "48 HOURS (Section 7(1) proviso — concerns life or liberty)" : "30 DAYS (Section 7(1))"} failing which Section 7(6) (information free of charge) and Section 20(1) penalty (Rs. 250/day up to Rs. 25,000) shall be attracted.
   - Please also state the Name, Designation, and Address of the First Appellate Authority under Section 7(8)(iii).

Yours faithfully,

${name}
${addr}
${phone}`
      );
    }

    return (
`FIRST APPEAL UNDER SECTION 19(1) OF THE RIGHT TO INFORMATION ACT, 2005

Date: ${todayStr}

To,
The First Appellate Authority (FAA),
${auth}
Jurisdiction: ${j.name}

Subject: First Appeal under Section 19(1) of the RTI Act, 2005 against non-receipt / deemed refusal / incomplete reply by CPIO/SPIO.

Sir / Madam,

1. APPELLANT DETAILS:
   Name: ${name}
   Address: ${addr}
   Contact: ${phone}

2. PARTICULARS OF ORIGINAL RTI APPLICATION:
   Date of Original RTI Filing: ${dt}
   RTI Registration / Tracking No.: ${ref || "[INSERT RTI REGISTRATION NUMBER]"}
   Public Authority / CPIO: ${auth}

3. GROUNDS OF APPEAL:
   (a) More than ${urgent ? "48 hours (Section 7(1) proviso)" : "30 days (Section 7(1))"} have elapsed since submission of the RTI application, and no complete point-wise certified information has been furnished — amounting to deemed refusal under Section 7(2).
   (b) The information sought consists strictly of existing official records, circulars, file notings, and action-taken reports under Section 2(f) & 2(j), none of which falls under Section 8(1) exemptions.
   (c) Under Section 7(6), where a Public Authority fails to comply with the time limit, the information must now be provided FREE OF CHARGE.
   (d) Statutory Appeal Fee: ${feeSentenceS19}

4. PRAYER / RELIEF SOUGHT:
   (i) Direct the CPIO/SPIO to provide complete, point-wise certified copies of all records requested in the original RTI application free of cost under Section 7(6) within 7 days.
   (ii) Grant an opportunity of personal / video hearing before deciding this appeal.
   (iii) Record the unexplained delay for penalty proceedings under Section 20(1) (Rs. 250/day up to Rs. 25,000) and disciplinary recommendation under Section 20(2) before the Information Commission if non-compliance persists.

Yours faithfully,

${name}
${addr}
${phone}`
    );
  }

  function findJurisdiction(code) {
    for (let i = 0; i < STATE.jurisdictions.length; i++) {
      if (STATE.jurisdictions[i].code === code) return STATE.jurisdictions[i];
    }
    return STATE.jurisdictions[0] || {
      code: "CENTRAL",
      name: "Central Government",
      rti_portal: "https://rtionline.gov.in/",
      acb: "CBI Anti-Corruption / CVC",
      rtps: "CPGRAMS (pgportal.gov.in)"
    };
  }

  function getRtiFormContext() {
    const jCode = $("rti-jurisdiction") ? $("rti-jurisdiction").value : "CENTRAL";
    const j = findJurisdiction(jCode);
    const tierEl = $("rti-aptg-tier");
    const tier = tierEl && tierEl.value !== "" ? Number(tierEl.value) : 10;
    const auth = ($("rti-authority") ? $("rti-authority").value.trim() : "") || "[Name of Public Authority]";
    const name = ($("rti-name") ? $("rti-name").value.trim() : "") || "[YOUR FULL NAME]";
    const phone = ($("rti-phone") ? $("rti-phone").value.trim() : "") || "[PHONE / EMAIL]";
    const addr = ($("rti-address") ? $("rti-address").value.trim() : "") || "[YOUR POSTAL ADDRESS WITH PIN]";
    const dt = ($("rti-date") && $("rti-date").value) || getTodayLocalISO();
    const ref = $("rti-ref") ? $("rti-ref").value.trim() : "";
    const officer = $("rti-officer") ? $("rti-officer").value.trim() : "";
    const urgent = Boolean($("rti-urgent") && $("rti-urgent").checked);
    const bpl = Boolean($("rti-bpl") && $("rti-bpl").checked);
    const rawQs = ($("rti-questions") ? $("rti-questions").value : "")
      .split("\n")
      .map(function (s) { return s.trim(); })
      .filter(Boolean);
    const selRule = STATE.rulesById.get($("rti-template") ? $("rti-template").value : "") || null;
    const feeInfo = getRtiFeeInfoSafe(jCode, bpl, STATE.rtiDocMode, tier);
    return {
      jCode: jCode,
      jurisdiction: j,
      tier: tier,
      auth: auth,
      name: name,
      phone: phone,
      addr: addr,
      dt: dt,
      ref: ref,
      officer: officer,
      urgent: urgent,
      bpl: bpl,
      rawQs: rawQs,
      selRule: selRule,
      feeInfo: feeInfo
    };
  }

  function updateDirectUpiSection(feeInfo, ctx) {
    const upi = getUpiApi();
    const details = $("rti-upi-details");
    const vpaInput = $("rti-vpa-input");
    const pnInput = $("rti-upi-pn");
    const vpaError = $("rti-vpa-error");
    const output = $("rti-upi-output");
    const qrSlot = $("rti-qr-slot");

    if (feeInfo.exempt || feeInfo.amount <= 0) {
      STATE.currentUpiUri = "";
      if (details) {
        details.open = false;
        details.hidden = true;
      }
      if (vpaInput) {
        vpaInput.disabled = true;
        vpaInput.removeAttribute("aria-invalid");
      }
      if (pnInput) pnInput.disabled = true;
      if (output) output.hidden = true;
      if (qrSlot) qrSlot.innerHTML = "";
      if (vpaError) {
        vpaError.classList.remove("is-error", "is-valid");
        vpaError.textContent = "No payment required (₹0) — Exempt under RTI Act. Do not pay any fee.";
      }
      return;
    }

    if (details) details.hidden = false;
    if (vpaInput) vpaInput.disabled = false;
    if (pnInput) pnInput.disabled = false;

    const rawVpa = vpaInput ? vpaInput.value.trim() : "";
    if (!rawVpa) {
      STATE.currentUpiUri = "";
      if (vpaInput) vpaInput.removeAttribute("aria-invalid");
      if (vpaError) {
        vpaError.classList.remove("is-error", "is-valid");
        vpaError.textContent = "Enter a valid official UPI ID for app links and QR.";
      }
      if (output) output.hidden = true;
      if (qrSlot) qrSlot.innerHTML = "";
      return;
    }

    if (!upi || typeof upi.validateVpaDetailed !== "function") {
      return;
    }

    const check = upi.validateVpaDetailed(rawVpa);
    if (!check.valid) {
      STATE.currentUpiUri = "";
      if (vpaInput) vpaInput.setAttribute("aria-invalid", "true");
      if (vpaError) {
        vpaError.classList.remove("is-valid");
        vpaError.classList.add("is-error");
        vpaError.textContent = check.error;
      }
      if (output) output.hidden = true;
      if (qrSlot) qrSlot.innerHTML = "";
      return;
    }

    const customPn = pnInput ? pnInput.value.trim() : "";
    const payeeName = customPn || ("Accounts Officer " + (ctx.auth || "")).slice(0, 40);
    const note = ("RTI " + STATE.rtiDocMode + " " + feeInfo.code + (ctx.ref ? " " + ctx.ref : "")).slice(0, 50);

    const res = upi.buildUpiLinks({
      vpa: check.vpa,
      payeeName: payeeName,
      amount: feeInfo.amount,
      note: note
    });

    if (!res || !res.valid) {
      STATE.currentUpiUri = "";
      if (vpaInput) vpaInput.setAttribute("aria-invalid", "true");
      if (vpaError) {
        vpaError.classList.remove("is-valid");
        vpaError.classList.add("is-error");
        vpaError.textContent = (res && res.error) || "Could not construct safe UPI link.";
      }
      if (output) output.hidden = true;
      if (qrSlot) qrSlot.innerHTML = "";
      return;
    }

    const anyHref = upi.safeUpiHref(res.apps.generic);
    const gpayHref = upi.safeUpiHref(res.apps.gpay);
    const phonepeHref = upi.safeUpiHref(res.apps.phonepe);
    const paytmHref = upi.safeUpiHref(res.apps.paytm);
    const bhimHref = upi.safeUpiHref(res.apps.bhim);

    if (!anyHref) {
      STATE.currentUpiUri = "";
      if (output) output.hidden = true;
      if (qrSlot) qrSlot.innerHTML = "";
      return;
    }

    STATE.currentUpiUri = anyHref;

    const linkAny = $("upi-link-any");
    const linkGpay = $("upi-link-gpay");
    const linkPhonepe = $("upi-link-phonepe");
    const linkPaytm = $("upi-link-paytm");
    const linkBhim = $("upi-link-bhim");

    if (linkAny) {
      linkAny.setAttribute("href", anyHref);
      linkAny.textContent = `Open UPI App (${feeInfo.displayAmount})`;
    }
    if (linkGpay) linkGpay.setAttribute("href", gpayHref || anyHref);
    if (linkPhonepe) linkPhonepe.setAttribute("href", phonepeHref || anyHref);
    if (linkPaytm) linkPaytm.setAttribute("href", paytmHref || anyHref);
    if (linkBhim) linkBhim.setAttribute("href", bhimHref || anyHref);

    if (qrSlot && typeof upi.generateQrSvg === "function") {
      try {
        qrSlot.innerHTML = upi.generateQrSvg(anyHref, {
          size: 176,
          ariaLabel: `UPI QR code for ${feeInfo.displayAmount} to ${res.vpa}`
        });
      } catch (_) {
        qrSlot.textContent = "QR unavailable for this URI length.";
      }
    }

    if (vpaInput) vpaInput.setAttribute("aria-invalid", "false");
    if (vpaError) {
      vpaError.classList.remove("is-error");
      vpaError.classList.add("is-valid");
      vpaError.textContent = `Ready: ${feeInfo.displayAmount} to ${res.vpa} (official VPA format verified).`;
    }
    if (output) output.hidden = false;
  }

  function updateRtiPaymentRail(ctx) {
    const upi = getUpiApi();
    const feeInfo = ctx.feeInfo;
    STATE.lastFeeInfo = feeInfo;

    const jurLabel = $("rti-jur-label");
    const feeReadout = $("rti-fee-readout");
    const feeNote = $("rti-fee-note");
    const aptgWrap = $("rti-aptg-wrap");
    const charMeter = $("rti-char-meter");
    const stripNote = $("rti-strip-note");
    const portalBtn = $("rti-upi-portal-btn");
    const mobilePayBtn = $("rti-mobile-pay-btn");
    const eipoLink = $("rti-eipo-link");
    const eipoCaveat = $("rti-eipo-caveat");
    const stepPay = $("rti-step-pay");

    if (jurLabel) {
      jurLabel.textContent = feeInfo.code === "CENTRAL" ? "CENTRAL" : `${feeInfo.code} · ${feeInfo.name}`;
    }
    if (feeReadout) {
      feeReadout.textContent = feeInfo.exempt ? "₹0 — Exempt under RTI Act" : feeInfo.displayAmount;
    }
    if (feeNote) {
      feeNote.textContent = feeInfo.exempt ? feeInfo.exemptReason : feeInfo.feeRuleNote;
    }
    if (aptgWrap) {
      aptgWrap.hidden = !feeInfo.hasSlabs;
    }

    const portalRes = upi && typeof upi.buildPortalText === "function"
      ? upi.buildPortalText({
          jurisCode: ctx.jCode,
          docMode: STATE.rtiDocMode,
          bpl: ctx.bpl,
          urgent: ctx.urgent,
          tier: ctx.tier,
          authority: ctx.auth,
          date: ctx.dt,
          ref: ctx.ref,
          officer: ctx.officer,
          questions: ctx.rawQs,
          selectedRule: ctx.selRule
        })
      : { text: "", charCount: 0, maxChars: 3000, withinLimit: true, overBy: 0, removedCount: 0 };

    STATE.lastPortalSanitized = portalRes;

    if (charMeter) {
      const charBar = charMeter.parentElement;
      if (portalRes.withinLimit) {
        charMeter.textContent = `${portalRes.charCount.toLocaleString()} / 3,000 CHARS · PORTAL-SAFE`;
        if (charBar) charBar.classList.remove("is-over");
      } else {
        charMeter.textContent = `${portalRes.charCount.toLocaleString()} / 3,000 (+${portalRes.overBy.toLocaleString()} OVER) — AUTO-TRIMMED ON COPY`;
        if (charBar) charBar.classList.add("is-over");
      }
    }

    if (stripNote) {
      if (portalRes.removedCount > 0) {
        stripNote.hidden = false;
        stripNote.textContent = `· ${portalRes.removedCount} disallowed char${portalRes.removedCount === 1 ? "" : "s"} cleaned`;
      } else {
        stripNote.hidden = true;
        stripNote.textContent = "";
      }
    }

    if (portalBtn) {
      if (feeInfo.exempt) {
        portalBtn.innerHTML = `Copy RTI &amp; Open Official Portal (₹0)${svgIcon("ic-ext", "arrow-diag")}`;
      } else if (feeInfo.portalSupportsUpi) {
        portalBtn.innerHTML = `Copy RTI &amp; Open Official Portal UPI (${esc(feeInfo.displayAmount)})${svgIcon("ic-ext", "arrow-diag")}`;
      } else {
        portalBtn.innerHTML = `Copy RTI &amp; Open Official Portal (${esc(feeInfo.displayAmount)})${svgIcon("ic-ext", "arrow-diag")}`;
      }
    }

    if (mobilePayBtn) {
      if (feeInfo.exempt) {
        mobilePayBtn.textContent = "Copy RTI & Open Portal (₹0)";
      } else if (feeInfo.portalSupportsUpi) {
        mobilePayBtn.textContent = `Copy RTI & Open Portal UPI (${feeInfo.displayAmount})`;
      } else {
        mobilePayBtn.textContent = `Copy RTI & Open Portal (${feeInfo.displayAmount})`;
      }
    }

    if (eipoLink) {
      eipoLink.hidden = Boolean(feeInfo.exempt);
      if (!feeInfo.exempt && feeInfo.eipoUrl) {
        eipoLink.setAttribute("href", safeHref(feeInfo.eipoUrl));
      }
    }

    if (eipoCaveat) {
      if (!feeInfo.exempt && feeInfo.ipoCaveat) {
        eipoCaveat.hidden = false;
        eipoCaveat.textContent = feeInfo.eipoNote;
      } else if (!feeInfo.exempt && !feeInfo.portalSupportsUpi) {
        eipoCaveat.hidden = false;
        eipoCaveat.textContent = feeInfo.feeRuleNote;
      } else {
        eipoCaveat.hidden = true;
        eipoCaveat.textContent = "";
      }
    }

    if (stepPay) {
      if (feeInfo.exempt) {
        stepPay.innerHTML = `<strong>No Payment Required (₹0)</strong> — Exempt under RTI Act; submit directly.`;
      } else if (feeInfo.portalSupportsUpi) {
        stepPay.innerHTML = `<strong>Pay ${esc(feeInfo.displayAmount)} via UPI</strong> — SBI ePay / UPI QR on portal.`;
      } else {
        stepPay.innerHTML = `<strong>Pay ${esc(feeInfo.displayAmount)} via e-IPO / Challan</strong> — Or use official Direct Authority UPI below.`;
      }
    }

    updateDirectUpiSection(feeInfo, ctx);
  }

  function handlePortalPayAction() {
    const ctx = getRtiFormContext();
    const upi = getUpiApi();
    const feeInfo = ctx.feeInfo;
    const portalRes = upi && typeof upi.buildPortalText === "function"
      ? upi.buildPortalText({
          jurisCode: ctx.jCode,
          docMode: STATE.rtiDocMode,
          bpl: ctx.bpl,
          urgent: ctx.urgent,
          tier: ctx.tier,
          authority: ctx.auth,
          date: ctx.dt,
          ref: ctx.ref,
          officer: ctx.officer,
          questions: ctx.rawQs,
          selectedRule: ctx.selRule
        })
      : { text: ($("rti-preview") ? $("rti-preview").textContent : "").slice(0, 3000) };

    const targetUrl = feeInfo.portalUrl || (ctx.jurisdiction && ctx.jurisdiction.rti_portal) || "https://rtionline.gov.in/";

    // Open official portal synchronously inside click event to prevent mobile popup blocking
    if (typeof window !== "undefined" && typeof window.open === "function" && /^https?:\/\//i.test(targetUrl)) {
      window.open(targetUrl, "_blank", "noopener,noreferrer");
    }

    const stepsEl = $("rti-upi-steps");
    if (stepsEl) stepsEl.hidden = false;

    const toastMsg = feeInfo.exempt
      ? `Portal-safe RTI copied (${portalRes.text.length} chars) — submit free (₹0) on official portal`
      : feeInfo.portalSupportsUpi
        ? `Portal-safe RTI copied — paste & pay ${feeInfo.displayAmount} via UPI`
        : `Portal-safe RTI copied — follow ${feeInfo.name} portal / e-IPO steps (${feeInfo.displayAmount})`;

    copyRaw(portalRes.text, toastMsg);
  }

  function setRtiDocMode(mode) {
    STATE.rtiDocMode = mode === "s19" ? "s19" : "s6";
    const s6Btn = $("rtidoc-s6");
    const s19Btn = $("rtidoc-s19");
    if (s6Btn) {
      s6Btn.classList.toggle("active", STATE.rtiDocMode === "s6");
      s6Btn.setAttribute("aria-pressed", STATE.rtiDocMode === "s6" ? "true" : "false");
    }
    if (s19Btn) {
      s19Btn.classList.toggle("active", STATE.rtiDocMode === "s19");
      s19Btn.setAttribute("aria-pressed", STATE.rtiDocMode === "s19" ? "true" : "false");
    }
    updateRtiLetter();
    saveRtiDraft();
  }

  function applyRtiTemplate() {
    const sel = $("rti-template");
    const id = sel ? sel.value : "";
    const r = STATE.rulesById.get(id);
    if (!r) {
      updateRtiLetter();
      saveRtiDraft();
      return;
    }
    const authEl = $("rti-authority");
    const qEl = $("rti-questions");
    const urgEl = $("rti-urgent");
    const jEl = $("rti-jurisdiction");
    if (authEl) authEl.value = r.rti_authority || DEFAULT_RTI_AUTHORITY;
    if (qEl) qEl.value = (r.rti_questions || DEFAULT_RTI_QUESTIONS).join("\n");
    if (urgEl) urgEl.checked = Boolean(r.rti_life_liberty);
    if (jEl && (r.dept === "passport" || r.dept === "tax" || r.dept === "banking")) {
      jEl.value = "CENTRAL";
    }
    updateRtiLetter();
    saveRtiDraft();
  }

  function launchRti(ruleId) {
    const sel = $("rti-template");
    if (sel) sel.value = ruleId;
    applyRtiTemplate();
    switchMode("rti");
    showToast("RTI pre-filled with non-rejectable s. 6(1) questions");
  }

  function launchRtiFromNorm(card) {
    if (!card) return;
    const meta = getShardMeta(STATE.activeMilSlug);
    const secLabel = STATE.activeMilSlug === "constitution"
      ? (String(card.secNum || "").toLowerCase() === "preamble"
          ? "the Preamble"
          : `Article ${card.secNum}${card.pathStr ? " (" + card.pathStr + ")" : ""}`)
      : `Section ${card.secNum || "applicable"}${card.pathStr ? " (" + card.pathStr + ")" : ""}`;

    let authority = `Concerned Ministry / Public Authority administering ${card.actTitle}`;
    if (meta && meta.tier === "regulator") {
      authority = `${meta.label} — CPIO / Administering Division (${card.actTitle})`;
    } else if (meta && (meta.tier === "state" || meta.tier === "ut")) {
      authority = `Administering Department / Designated Authority under ${card.actTitle} (${meta.label})`;
    }

    const tplEl = $("rti-template");
    const jEl = $("rti-jurisdiction");
    const authEl = $("rti-authority");
    const urgEl = $("rti-urgent");
    const qEl = $("rti-questions");
    if (tplEl) tplEl.value = "";
    if (jEl) jEl.value = card.jurisCode || "CENTRAL";
    if (authEl) authEl.value = authority;
    if (urgEl) urgEl.checked = false;
    if (qEl) {
      qEl.value = [
        `Certified copy of all rules, notifications, circulars, and standard operating procedures (SOPs) currently in force under ${secLabel} of ${card.actTitle}.`,
        `Certified copy of the Citizen Charter, statutory timelines, and designation of the competent authority/officers empowered to enforce ${secLabel} of ${card.actTitle}.`,
        `Certified copy of all file notings, inspection reports, compliance orders, and recorded reasons on file relating to my application/matter under ${secLabel} of ${card.actTitle}.`,
        `Certified copy of the official record stating the name, designation, and contact details of the Public Information Officer (PIO) and First Appellate Authority (FAA) for the office administering ${secLabel} of ${card.actTitle}.`
      ].join("\n");
    }

    updateRtiLetter();
    saveRtiDraft();
    switchMode("rti");
    showToast(`RTI pre-filled for ${card.citation}`);
  }

  function updateRtiLetter() {
    const ctx = getRtiFormContext();
    const j = ctx.jurisdiction;
    const feeInfo = ctx.feeInfo;

    const banner = $("rti-portal-banner");
    if (banner) {
      const portalLink = feeInfo.portalUrl || j.rti_portal;
      banner.innerHTML =
        `<span><strong>Official Portal (${esc(j.name)}):</strong> ` +
        `<a class="link-underline" href="${safeHref(portalLink)}" target="_blank" rel="noopener">${esc(portalLink)}${svgIcon("ic-ext", "arrow-diag")}</a></span>` +
        `<span class="t-meta">Service Law: ${esc(j.rtps)}</span>`;
    }

    const preview = $("rti-preview");
    if (preview) {
      preview.textContent = buildRtiLetterText({
        jurisCode: ctx.jCode,
        jurisdiction: j,
        authority: ctx.auth,
        name: ctx.name,
        phone: ctx.phone,
        address: ctx.addr,
        date: ctx.dt,
        ref: ctx.ref,
        officer: ctx.officer,
        urgent: ctx.urgent,
        bpl: ctx.bpl,
        tier: ctx.tier,
        feeInfo: feeInfo,
        questions: ctx.rawQs,
        selectedRule: ctx.selRule,
        docMode: STATE.rtiDocMode
      });
    }

    updateRtiPaymentRail(ctx);
  }

  function saveRtiDraft() {
    writeStorage(RTI_DRAFT_KEY, {
      template: $("rti-template") ? $("rti-template").value : "",
      jurisdiction: $("rti-jurisdiction") ? $("rti-jurisdiction").value : "CENTRAL",
      tier: $("rti-aptg-tier") ? $("rti-aptg-tier").value : "10",
      authority: $("rti-authority") ? $("rti-authority").value : "",
      name: $("rti-name") ? $("rti-name").value : "",
      phone: $("rti-phone") ? $("rti-phone").value : "",
      address: $("rti-address") ? $("rti-address").value : "",
      date: $("rti-date") ? $("rti-date").value : "",
      ref: $("rti-ref") ? $("rti-ref").value : "",
      officer: $("rti-officer") ? $("rti-officer").value : "",
      questions: $("rti-questions") ? $("rti-questions").value : "",
      urgent: Boolean($("rti-urgent") && $("rti-urgent").checked),
      bpl: Boolean($("rti-bpl") && $("rti-bpl").checked),
      docMode: STATE.rtiDocMode
    });
  }

  function restoreRtiDraft() {
    const saved = readStorage(RTI_DRAFT_KEY);
    if (!saved || typeof saved !== "object") return;
    if (saved.template !== undefined && $("rti-template")) $("rti-template").value = saved.template;
    if (saved.jurisdiction && $("rti-jurisdiction")) $("rti-jurisdiction").value = saved.jurisdiction;
    if (saved.tier !== undefined && $("rti-aptg-tier")) $("rti-aptg-tier").value = String(saved.tier);
    if (saved.authority !== undefined && $("rti-authority")) $("rti-authority").value = saved.authority;
    if (saved.name !== undefined && $("rti-name")) $("rti-name").value = saved.name;
    if (saved.phone !== undefined && $("rti-phone")) $("rti-phone").value = saved.phone;
    if (saved.address !== undefined && $("rti-address")) $("rti-address").value = saved.address;
    if (saved.date && $("rti-date")) $("rti-date").value = saved.date;
    if (saved.ref !== undefined && $("rti-ref")) $("rti-ref").value = saved.ref;
    if (saved.officer !== undefined && $("rti-officer")) $("rti-officer").value = saved.officer;
    if (saved.questions !== undefined && $("rti-questions")) $("rti-questions").value = saved.questions;
    if ($("rti-urgent")) $("rti-urgent").checked = Boolean(saved.urgent);
    if ($("rti-bpl")) $("rti-bpl").checked = Boolean(saved.bpl);
    if (saved.docMode === "s19" || saved.docMode === "s6") {
      STATE.rtiDocMode = saved.docMode;
      const s6Btn = $("rtidoc-s6");
      const s19Btn = $("rtidoc-s19");
      if (s6Btn) {
        s6Btn.classList.toggle("active", STATE.rtiDocMode === "s6");
        s6Btn.setAttribute("aria-pressed", STATE.rtiDocMode === "s6" ? "true" : "false");
      }
      if (s19Btn) {
        s19Btn.classList.toggle("active", STATE.rtiDocMode === "s19");
        s19Btn.setAttribute("aria-pressed", STATE.rtiDocMode === "s19" ? "true" : "false");
      }
    }
  }

  function clearRtiDraft() {
    removeStorage(RTI_DRAFT_KEY);
    const today = getTodayLocalISO();
    if ($("rti-template")) $("rti-template").value = "";
    if ($("rti-jurisdiction")) $("rti-jurisdiction").value = "CENTRAL";
    if ($("rti-aptg-tier")) $("rti-aptg-tier").value = "10";
    if ($("rti-authority")) $("rti-authority").value = DEFAULT_RTI_AUTHORITY;
    if ($("rti-name")) $("rti-name").value = "";
    if ($("rti-phone")) $("rti-phone").value = "";
    if ($("rti-address")) $("rti-address").value = "";
    if ($("rti-date")) $("rti-date").value = today;
    if ($("rti-ref")) $("rti-ref").value = "";
    if ($("rti-officer")) $("rti-officer").value = "";
    if ($("rti-questions")) $("rti-questions").value = DEFAULT_RTI_QUESTIONS.join("\n");
    if ($("rti-urgent")) $("rti-urgent").checked = false;
    if ($("rti-bpl")) $("rti-bpl").checked = false;
    if ($("rti-vpa-input")) $("rti-vpa-input").value = "";
    if ($("rti-upi-pn")) $("rti-upi-pn").value = "";
    STATE.currentUpiUri = "";
    STATE.rtiDocMode = "s6";
    const s6Btn = $("rtidoc-s6");
    const s19Btn = $("rtidoc-s19");
    if (s6Btn) { s6Btn.classList.add("active"); s6Btn.setAttribute("aria-pressed", "true"); }
    if (s19Btn) { s19Btn.classList.remove("active"); s19Btn.setAttribute("aria-pressed", "false"); }
    updateRtiLetter();
    showToast("RTI draft cleared");
  }

  // ==========================================================================
  // PANEL 4: 7-DAY PC ACT s. 8(1) CALCULATOR & ANTI-CORRUPTION COMPLAINT
  // ==========================================================================
  function calcPcActDeadline(bDate, nowDate) {
    if (!bDate || !/^\d{4}-\d{2}-\d{2}$/.test(bDate)) {
      return {
        valid: false,
        deadlineStr: "",
        daysLeft: null,
        state: "idle",
        text: "Select date to compute 7-day window"
      };
    }
    const parts = bDate.split("-").map(Number);
    const y = parts[0];
    const m = parts[1];
    const d = parts[2];
    const base = new Date(Date.UTC(y, m - 1, d));
    if (base.getUTCFullYear() !== y || base.getUTCMonth() !== m - 1 || base.getUTCDate() !== d) {
      return {
        valid: false,
        deadlineStr: "",
        daysLeft: null,
        state: "idle",
        text: "Select a valid calendar date"
      };
    }

    const d7 = new Date(Date.UTC(y, m - 1, d + 7));
    const deadlineStr = d7.toISOString().slice(0, 10);
    const now = nowDate instanceof Date ? nowDate : new Date();
    const todayUtc = Date.UTC(now.getFullYear(), now.getMonth(), now.getDate());
    const daysLeft = Math.round((d7.getTime() - todayUtc) / 86400000);

    if (daysLeft >= 0) {
      return {
        valid: true,
        deadlineStr: deadlineStr,
        daysLeft: daysLeft,
        state: daysLeft <= 2 ? "urgent" : "safe",
        text: `Deadline ${deadlineStr} · ${daysLeft} day${daysLeft === 1 ? "" : "s"} left (PC Act s. 8(1))`
      };
    }
    return {
      valid: true,
      deadlineStr: deadlineStr,
      daysLeft: daysLeft,
      state: "expired",
      text: `7-day window ended ${deadlineStr} — still report & consult Advocate`
    };
  }

  function getForumInfo(forum, j) {
    const jur = j || { name: "India", acb: "State ACB / CBI" };
    const FORUM_MAP = {
      ACB: {
        to: `The Superintendent of Police / Director,\nAnti-Corruption Bureau (ACB) / State Vigilance,\n${jur.name}`,
        portal: jur.acb || "State ACB"
      },
      CVC: {
        to: "The Secretary,\nCentral Vigilance Commission (CVC),\nSatarkta Bhawan, GPO Complex, INA, New Delhi — 110023",
        portal: "https://portal.cvc.gov.in/"
      },
      CPGRAMS: {
        to: "The Director of Public Grievances / Vigilance Officer,\nDepartment of Administrative Reforms & Public Grievances (CPGRAMS)",
        portal: "https://pgportal.gov.in/"
      },
      LOKPAL: {
        to: "The Registrar,\nLokpal of India,\nPlot No. 6, Vasant Kunj Institutional Area, New Delhi — 110070",
        portal: "https://lokpalonline.gov.in/"
      },
      RBI: {
        to: "The RBI Ombudsman,\nReserve Bank of India — Integrated Ombudsman Scheme",
        portal: "https://cms.rbi.org.in/"
      },
      NHRC: {
        to: "The Registrar (Law),\nNational Human Rights Commission (NHRC) / State HRC",
        portal: "https://hrcnet.nic.in/"
      },
      NCH: {
        to: "The Chief Commissioner,\nCentral Consumer Protection Authority (CCPA) / National Consumer Helpline (1915)",
        portal: "https://consumerhelpline.gov.in/"
      }
    };
    return FORUM_MAP[forum] || FORUM_MAP.ACB;
  }

  function buildCorruptionLetterText(params) {
    const j = params.jurisdiction || { name: "Central Government", acb: "CBI / CVC" };
    const fm = getForumInfo(params.forum, j);
    const name = params.name || "[YOUR FULL NAME]";
    const contact = params.contact || "[PHONE / EMAIL]";
    const office = params.office || "[DEPARTMENT / OFFICE / OFFICER NAME]";
    const amt = params.amount || "Not specified / Unlawful harassment";
    const ev = params.evidence || "[Attach audio/video/CCTV timestamp/receipt/witnesses if available]";
    const facts = params.facts || "[Describe exact date, time, location, and unlawful demand made by the official.]";
    const coerced = Boolean(params.coerced);
    const todayStr = params.todayStr || getTodayLocalISO();
    const bDate = params.bribeDate || todayStr;
    const deadlineStr = params.deadlineStr || "";
    const citation = params.citation || "Applicable Central / State statutory duties & Citizen Charter.";

    return (
`FORMAL COMPLAINT OF UNLAWFUL CONDUCT / CORRUPTION BY PUBLIC SERVANT / AUTHORITY

Date: ${todayStr}

To,
${fm.to}

Subject: Complaint regarding illegal demand / abuse of authority / corruption at ${office} — request for immediate inquiry, CCTV preservation, and legal action under Prevention of Corruption Act, 1988 & Bharatiya Nyaya Sanhita, 2023.

Sir / Madam,

1. COMPLAINANT DETAILS:
   Name: ${name}
   Contact: ${contact}
   Jurisdiction: ${j.name}

2. DETAILS OF ACCUSED OFFICE / OFFICIAL:
   Department / Office / Officer: ${office}
   Date of Incident: ${bDate}
   Illegal Demand / Amount Involved: ${amt}

3. STATEMENT OF FACTS:
   ${facts}

4. STATUTORY VIOLATIONS ATTRACTED:
   - ${citation}
   - Prevention of Corruption Act, 1988 Section 7 (Public servant taking / attempting to obtain undue advantage — punishable with 3 to 7 years imprisonment & fine).
   - Bharatiya Nyaya Sanhita, 2023 Section 198 (Public servant disobeying direction of law with intent to cause injury — punishable with imprisonment up to 1 year).
${coerced ? `   - STATUTORY IMMUNITY INVOCATION (Section 8(1) Proviso, Prevention of Corruption Act, 1988): The undersigned was compelled/coerced into making the aforesaid undue payment on ${bDate} and is voluntarily reporting this offence within the mandatory 7-day statutory window (deadline: ${deadlineStr || "within 7 days"}) to claim full protection under Section 8(1) proviso.\n` : ""}
5. EVIDENCE & PRESERVATION REQUEST:
   Available Evidence: ${ev}
   URGENT REQUEST: Kindly immediately preserve all CCTV footage, entry registers, digital logs, and file movement records of the concerned office for ${bDate} before routine overwriting.

6. RELIEF PRAYED FOR:
   (a) Register this complaint and initiate formal vigilance / trap / criminal inquiry against the concerned official(s).
   (b) Direct immediate lawful disposal of my pending citizen service without harassment or retaliatory delay.
   (c) Provide complaint registration number and action-taken status to the undersigned.

Yours faithfully,

${name}
${contact}`
    );
  }

  function applyCorTemplate() {
    STATE.customCorCitation = "";
    const id = $("cor-rule") ? $("cor-rule").value : "";
    const r = STATE.rulesById.get(id);
    if (!r) {
      updateCorruptionDoc();
      saveCorDraft();
      return;
    }
    if ($("cor-office")) $("cor-office").value = r.rti_authority || "";
    if ($("cor-facts")) {
      $("cor-facts").value = `Official committed / demanded the following unlawful act: ${r.claim}. This directly violates ${r.law_citation}.`;
    }
    const forumEl = $("cor-forum");
    if (forumEl) {
      if (r.dept === "banking") forumEl.value = "RBI";
      else if (r.dept === "consumer") forumEl.value = "NCH";
      else if (r.dept === "police") forumEl.value = "NHRC";
      else if (r.dept === "passport" || r.dept === "tax") forumEl.value = "CVC";
      else forumEl.value = "ACB";
    }
    updateCorruptionDoc();
    saveCorDraft();
  }

  function launchCorruption(ruleId) {
    const sel = $("cor-rule");
    if (sel) sel.value = ruleId;
    applyCorTemplate();
    switchMode("corruption");
    showToast("Anti-corruption complaint pre-filled with exact statutory sections");
  }

  function launchCorruptionFromNorm(card) {
    if (!card) return;
    const meta = getShardMeta(STATE.activeMilSlug);
    let office = `Concerned Office / Authority administering ${card.actTitle}`;
    if (meta && meta.tier === "regulator") {
      office = `${meta.label} — Concerned Officer / Division (${card.actTitle})`;
    } else if (meta && (meta.tier === "state" || meta.tier === "ut")) {
      office = `${meta.label} — Department administering ${card.actTitle}`;
    }

    STATE.customCorCitation = card.citation || "";
    if ($("cor-rule")) $("cor-rule").value = "";
    if ($("cor-jurisdiction")) $("cor-jurisdiction").value = card.jurisCode || "CENTRAL";
    if ($("cor-forum")) $("cor-forum").value = card.defaultForum || "ACB";
    if ($("cor-office")) $("cor-office").value = office;
    if ($("cor-facts")) {
      $("cor-facts").value = `An official violated / refused to follow ${card.citation} (${card.headline}). Please inquire into this unlawful conduct and preserve all CCTV/digital records.`;
    }
    updateCorruptionDoc();
    saveCorDraft();
    switchMode("corruption");
    showToast(`Complaint pre-filled for ${card.citation}`);
  }

  function updateCorruptionDoc() {
    const jCode = $("cor-jurisdiction") ? $("cor-jurisdiction").value : "CENTRAL";
    const j = findJurisdiction(jCode);
    const forum = $("cor-forum") ? $("cor-forum").value : "ACB";
    const name = ($("cor-name") ? $("cor-name").value.trim() : "") || "[YOUR FULL NAME]";
    const contact = ($("cor-contact") ? $("cor-contact").value.trim() : "") || "[PHONE / EMAIL]";
    const office = ($("cor-office") ? $("cor-office").value.trim() : "") || "[DEPARTMENT / OFFICE / OFFICER NAME]";
    const amt = ($("cor-amount") ? $("cor-amount").value.trim() : "") || "Not specified / Unlawful harassment";
    const ev = ($("cor-evidence") ? $("cor-evidence").value.trim() : "") || "[Attach audio/video/CCTV timestamp/receipt/witnesses if available]";
    const facts = ($("cor-facts") ? $("cor-facts").value.trim() : "") || "[Describe exact date, time, location, and unlawful demand made by the official.]";
    const coerced = Boolean($("cor-coerced") && $("cor-coerced").checked);
    const bDate = $("bribe-date") ? $("bribe-date").value : "";
    const selRule = STATE.rulesById.get($("cor-rule") ? $("cor-rule").value : "") || null;

    const dl = calcPcActDeadline(bDate);
    const pill = $("bribe-deadline-pill");
    if (pill) {
      pill.textContent = dl.text;
      pill.classList.remove("is-safe", "is-urgent", "is-expired", "verdict-right", "verdict-cond", "verdict-ban");
      if (dl.state === "safe") {
        pill.classList.add("is-safe", "verdict-right");
      } else if (dl.state === "urgent") {
        pill.classList.add("is-urgent", "verdict-cond");
      } else if (dl.state === "expired") {
        pill.classList.add("is-expired", "verdict-ban");
      } else {
        pill.classList.add("verdict-cond");
      }
    }

    const fm = getForumInfo(forum, j);
    const banner = $("cor-portal-banner");
    if (banner) {
      const portalHtml = /^https?:\/\//i.test(fm.portal)
        ? `<a class="link-underline" href="${safeHref(fm.portal)}" target="_blank" rel="noopener">${esc(fm.portal)}${svgIcon("ic-ext", "arrow-diag")}</a>`
        : esc(fm.portal);
      banner.innerHTML =
        `<span><strong>Escalation Channel (${esc(j.name)}):</strong> ${portalHtml}</span>` +
        `<span class="t-meta">Helpline: ${esc(j.acb)}</span>`;
    }

    const preview = $("cor-preview");
    if (preview) {
      preview.textContent = buildCorruptionLetterText({
        jurisdiction: j,
        forum: forum,
        name: name,
        contact: contact,
        office: office,
        amount: amt,
        evidence: ev,
        facts: facts,
        coerced: coerced,
        bribeDate: bDate || getTodayLocalISO(),
        deadlineStr: dl.deadlineStr,
        citation: selRule ? selRule.law_citation : STATE.customCorCitation
      });
    }
  }

  function saveCorDraft() {
    writeStorage(COR_DRAFT_KEY, {
      rule: $("cor-rule") ? $("cor-rule").value : "",
      jurisdiction: $("cor-jurisdiction") ? $("cor-jurisdiction").value : "CENTRAL",
      forum: $("cor-forum") ? $("cor-forum").value : "ACB",
      name: $("cor-name") ? $("cor-name").value : "",
      contact: $("cor-contact") ? $("cor-contact").value : "",
      office: $("cor-office") ? $("cor-office").value : "",
      amount: $("cor-amount") ? $("cor-amount").value : "",
      evidence: $("cor-evidence") ? $("cor-evidence").value : "",
      facts: $("cor-facts") ? $("cor-facts").value : "",
      coerced: Boolean($("cor-coerced") && $("cor-coerced").checked),
      bribeDate: $("bribe-date") ? $("bribe-date").value : "",
      customCorCitation: STATE.customCorCitation
    });
  }

  function restoreCorDraft() {
    const saved = readStorage(COR_DRAFT_KEY);
    if (!saved || typeof saved !== "object") return;
    if (saved.rule !== undefined && $("cor-rule")) $("cor-rule").value = saved.rule;
    if (saved.jurisdiction && $("cor-jurisdiction")) $("cor-jurisdiction").value = saved.jurisdiction;
    if (saved.forum && $("cor-forum")) $("cor-forum").value = saved.forum;
    if (saved.name !== undefined && $("cor-name")) $("cor-name").value = saved.name;
    if (saved.contact !== undefined && $("cor-contact")) $("cor-contact").value = saved.contact;
    if (saved.office !== undefined && $("cor-office")) $("cor-office").value = saved.office;
    if (saved.amount !== undefined && $("cor-amount")) $("cor-amount").value = saved.amount;
    if (saved.evidence !== undefined && $("cor-evidence")) $("cor-evidence").value = saved.evidence;
    if (saved.facts !== undefined && $("cor-facts")) $("cor-facts").value = saved.facts;
    if ($("cor-coerced")) $("cor-coerced").checked = Boolean(saved.coerced);
    if (saved.bribeDate && $("bribe-date")) $("bribe-date").value = saved.bribeDate;
    if (typeof saved.customCorCitation === "string") STATE.customCorCitation = saved.customCorCitation;
  }

  function syncRtiAuthorityDefault(jCode) {
    const authEl = $("rti-authority");
    if (!authEl) return;
    const isCentral = !jCode || jCode === "CENTRAL";
    const targetDef = isCentral ? DEFAULT_CENTRAL_RTI_AUTHORITY : DEFAULT_STATE_RTI_AUTHORITY;
    authEl.placeholder = targetDef;
    const cur = authEl.value.trim();
    if (!cur || cur === DEFAULT_CENTRAL_RTI_AUTHORITY || cur === DEFAULT_STATE_RTI_AUTHORITY || cur === "RTO / Public Authority") {
      authEl.value = targetDef;
    }
  }

  function syncCorForumDefault(jCode) {
    const forumEl = $("cor-forum");
    if (!forumEl) return;
    const isCentral = !jCode || jCode === "CENTRAL";
    if (isCentral && forumEl.value === "ACB") {
      forumEl.value = "CVC";
    } else if (!isCentral && forumEl.value === "CVC") {
      forumEl.value = "ACB";
    }
  }

  function clearCorDraft() {
    removeStorage(COR_DRAFT_KEY);
    const today = getTodayLocalISO();
    STATE.customCorCitation = "";
    if ($("cor-rule")) $("cor-rule").value = "";
    if ($("cor-jurisdiction")) $("cor-jurisdiction").value = "CENTRAL";
    if ($("cor-forum")) $("cor-forum").value = "CVC";
    if ($("cor-name")) $("cor-name").value = "";
    if ($("cor-contact")) $("cor-contact").value = "";
    if ($("cor-office")) $("cor-office").value = "";
    if ($("cor-amount")) $("cor-amount").value = "";
    if ($("cor-evidence")) $("cor-evidence").value = "";
    if ($("cor-facts")) $("cor-facts").value = "";
    if ($("cor-coerced")) $("cor-coerced").checked = false;
    if ($("bribe-date")) $("bribe-date").value = today;
    updateCorruptionDoc();
    showToast("Complaint draft cleared");
  }

  // ==========================================================================
  // PANEL 5: REPEALED & STRUCK-DOWN LAW CHECKER (ZERO-SCROLL MOBILE STACK)
  // ==========================================================================
  function renderRepealed() {
    const searchEl = $("rep-search");
    const q = (searchEl ? searchEl.value : "").trim().toLowerCase();
    const terms = q ? q.split(/\s+/).filter(Boolean) : [];
    const rows = STATE.repealed.filter(function (e) {
      if (!terms.length) return true;
      const hay = [e.old_law, e.topic, e.status, e.successor, e.note].join(" ").toLowerCase();
      return terms.every(function (t) { return hay.includes(t); });
    });

    const countEl = $("rep-count");
    if (countEl) {
      countEl.textContent = `${rows.length} of ${STATE.repealed.length} repealed & struck-down provisions`;
    }

    const tbody = $("rep-tbody");
    if (!tbody) return;

    if (!rows.length) {
      tbody.innerHTML =
        `<tr><td colspan="4" data-label="Result">No repealed or struck-down provision matched &ldquo;${esc(q)}&rdquo;. Try searching <code>IPC 420</code>, <code>66A</code>, <code>CrPC 144</code>, or <code>Aadhaar 57</code>.</td></tr>`;
      return;
    }

    tbody.innerHTML = rows.map(function (e) {
      const statusText = formatRepealedStatus(e.status);
      const oldStatusText = e.lean_old_status ? formatRepealedStatus(e.lean_old_status) : "";
      const oldDeclHtml = e.lean_old_decl
        ? `<span class="mono-sub">Lean ref: ${esc(e.lean_old_decl)}${oldStatusText ? " (" + esc(oldStatusText) + ")" : ""}</span>`
        : "";
      const newDeclHtml = e.lean_new_decl
        ? `<span class="mono-sub">${esc(e.lean_new_decl)}</span>`
        : "";
      return (
        `<tr>` +
          `<td data-label="Cited Old Law"><strong>${esc(e.old_law)}</strong><span class="mono-sub">${esc(e.topic)}</span></td>` +
          `<td data-label="Status"><span class="verdict-mark verdict-ban">${esc(statusText)}</span><span class="mono-sub">Since ${esc(e.effective_date)}</span></td>` +
          `<td data-label="Current Live Law"><strong>${esc(e.successor)}</strong>${newDeclHtml}</td>` +
          `<td data-label="Legal Reality">${esc(e.note)}${oldDeclHtml}</td>` +
        `</tr>`
      );
    }).join("");
  }

  // ==========================================================================
  // DUAL-VIEW ROUTER (LANDING <-> WORKSPACE) & MOBILE DRAWER
  // ==========================================================================
  function parseHashState(hashStr) {
    const raw = String(hashStr || "").replace(/^#/, "").trim();
    if (!raw || raw === "home" || raw === "landing") {
      return { view: "landing" };
    }
    if (IN_PAGE_ANCHORS.has(raw)) {
      return { ignore: true };
    }
    if (PANELS.indexOf(raw) !== -1) {
      return { view: raw };
    }
    if (raw === "laws") {
      return { view: "million" };
    }

    const params = new URLSearchParams(raw);
    let view = params.get("view") || "";
    if (view === "landing" || view === "home") {
      return { view: "landing" };
    }
    if (view === "laws") view = "million";

    if (PANELS.indexOf(view) === -1) {
      if (params.get("place") || params.get("shard") || params.get("dir")) {
        view = "million";
      } else if (params.get("id") || params.get("q") || params.get("dept")) {
        view = "checker";
      } else {
        return { view: "landing" };
      }
    }

    const pageVal = parseInt(params.get("page") || "", 10);
    const rowRaw = params.get("row");
    const rowVal = rowRaw !== null && /^\d+$/.test(rowRaw) ? parseInt(rowRaw, 10) : null;

    return {
      view: view,
      q: params.get("q") || "",
      dept: params.get("dept") || "all",
      id: params.get("id") || "",
      place: params.get("place") || params.get("shard") || "",
      dir: params.get("dir") === "1" || params.get("dir") === "true",
      kind: params.get("kind") || "all",
      proviso: params.get("proviso") === "1" || params.get("proviso") === "true",
      override: params.get("override") === "1" || params.get("override") === "true",
      page: Number.isInteger(pageVal) && pageVal > 0 ? pageVal : 1,
      row: rowVal
    };
  }

  function buildHashString(stateObj) {
    const s = stateObj || {};
    if (s.view === "landing" || s.view === "home") {
      return "home";
    }
    const view = PANELS.indexOf(s.view) !== -1 ? s.view : "checker";
    const p = new URLSearchParams();
    p.set("view", view);

    if (view === "checker") {
      if (s.q) p.set("q", s.q);
      if (s.dept && s.dept !== "all") p.set("dept", s.dept);
      if (s.id) p.set("id", s.id);
    } else if (view === "million") {
      if (s.place) p.set("place", s.place);
      if (s.q) p.set("q", s.q);
      if (s.kind && s.kind !== "all") p.set("kind", s.kind);
      if (s.proviso) p.set("proviso", "1");
      if (s.override) p.set("override", "1");
      if (s.page && s.page > 1) p.set("page", String(s.page));
      if (typeof s.row === "number" && s.row >= 0) p.set("row", String(s.row));
    } else if (view === "repealed") {
      if (s.q) p.set("q", s.q);
    }

    return p.toString();
  }

  function buildShareableUrl(stateObj) {
    const hash = "#" + buildHashString(stateObj);
    if (typeof window !== "undefined" && window.location && /^https?:$/i.test(window.location.protocol)) {
      return window.location.origin + window.location.pathname + window.location.search + hash;
    }
    return REMOTE_BASE_URL + hash;
  }

  function syncNavIndicators(activeTool) {
    if (typeof document === "undefined") return;
    const links = document.querySelectorAll(".nav-link[data-view], .ws-switcher a[data-view]");
    for (let i = 0; i < links.length; i++) {
      const isActive = Boolean(activeTool) && links[i].getAttribute("data-view") === activeTool;
      links[i].classList.toggle("active", isActive);
      if (isActive) links[i].setAttribute("aria-current", "page");
      else links[i].removeAttribute("aria-current");
    }
  }

  function openMobileDrawer() {
    const drawer = $("mobile-drawer");
    const btn = $("nav-menu-btn");
    if (!drawer || !btn) return;
    STATE.drawerOpen = true;
    drawer.hidden = false;
    drawer.classList.add("is-open");
    if (typeof document !== "undefined" && document.body) {
      document.body.classList.add("drawer-open");
    }
    btn.setAttribute("aria-expanded", "true");
    btn.setAttribute("aria-label", "Close menu");
    const firstLink = drawer.querySelector("a");
    if (firstLink && typeof firstLink.focus === "function") {
      firstLink.focus();
    }
  }

  function closeMobileDrawer(restoreFocus) {
    const drawer = $("mobile-drawer");
    const btn = $("nav-menu-btn");
    if (!drawer) return;
    const wasOpen = STATE.drawerOpen || !drawer.hidden;
    STATE.drawerOpen = false;
    drawer.hidden = true;
    drawer.classList.remove("is-open");
    if (typeof document !== "undefined" && document.body) {
      document.body.classList.remove("drawer-open");
    }
    if (btn) {
      btn.setAttribute("aria-expanded", "false");
      btn.setAttribute("aria-label", "Menu");
      if (restoreFocus && wasOpen && typeof btn.focus === "function") {
        btn.focus();
      }
    }
  }

  function toggleMobileDrawer() {
    if (STATE.drawerOpen) closeMobileDrawer(true);
    else openMobileDrawer();
  }

  function syncUrlHash() {
    if (STATE.suppressHashSync) return;
    if (typeof window === "undefined" || !window.history || typeof window.history.replaceState !== "function") return;
    if (STATE.view === "landing") {
      if (window.location && window.location.hash && window.location.hash !== "#home") {
        try {
          window.history.replaceState(null, "", "#home");
        } catch (_) {}
      }
      return;
    }
    const obj = { view: STATE.activeMode };
    if (STATE.activeMode === "checker") {
      obj.q = $("search-input") ? $("search-input").value.trim() : "";
      obj.dept = STATE.activeDept;
    } else if (STATE.activeMode === "million") {
      obj.place = STATE.activeMilSlug;
      obj.q = $("mil-search") ? $("mil-search").value.trim() : "";
      obj.kind = $("mil-kind") ? $("mil-kind").value : "all";
      obj.proviso = Boolean($("mil-proviso") && $("mil-proviso").checked);
      obj.override = Boolean($("mil-nonobstante") && $("mil-nonobstante").checked);
      obj.page = STATE.milPage;
    } else if (STATE.activeMode === "repealed") {
      obj.q = $("rep-search") ? $("rep-search").value.trim() : "";
    }
    const nextHash = "#" + buildHashString(obj);
    if (window.location && window.location.hash === nextHash) return;
    try {
      window.history.replaceState(null, "", nextHash);
    } catch (_) {}
  }

  function showLanding(opts) {
    const options = opts || {};
    STATE.view = "landing";
    closeMobileDrawer(false);

    const heroIn = $("hero-search-input");
    if (heroIn) heroIn.value = "";

    if (typeof document !== "undefined" && document.body) {
      document.body.dataset.view = "landing";
      document.body.dataset.tool = "";
    }

    const landingEl = $("view-landing");
    const wsEl = $("view-workspace");
    if (landingEl) landingEl.hidden = false;
    if (wsEl) wsEl.hidden = true;

    syncNavIndicators("");

    if (!options.skipHash && typeof window !== "undefined" && window.history && typeof window.history.replaceState === "function") {
      try {
        if (window.location && window.location.hash && window.location.hash !== "#home") {
          window.history.replaceState(null, "", "#home");
        }
      } catch (_) {}
    }

    if (!options.skipScroll && typeof window !== "undefined" && typeof window.scrollTo === "function") {
      window.scrollTo(0, 0);
    }
  }

  function switchMode(mode, opts) {
    if (mode === "landing" || mode === "home") {
      showLanding(opts);
      return;
    }
    const target = PANELS.indexOf(mode) !== -1 ? mode : "checker";
    const options = opts || {};
    STATE.view = "workspace";
    STATE.activeMode = target;
    closeMobileDrawer(false);

    if (typeof document !== "undefined" && document.body) {
      document.body.dataset.view = "workspace";
      document.body.dataset.tool = target;
    }

    const landingEl = $("view-landing");
    const wsEl = $("view-workspace");
    if (landingEl) landingEl.hidden = true;
    if (wsEl) wsEl.hidden = false;

    const wsTitle = $("ws-title");
    if (wsTitle) wsTitle.textContent = TOOL_TITLES[target] || "Common Traps";

    for (let i = 0; i < PANELS.length; i++) {
      const m = PANELS[i];
      const isActive = m === target;
      const panelEl = $("panel-" + m);
      if (panelEl) {
        panelEl.classList.toggle("active", isActive);
        panelEl.hidden = !isActive;
      }
    }

    syncNavIndicators(target);

    if (target === "million" && !options.skipQuery && !STATE.milInitialized) {
      STATE.milInitialized = true;
      dispatchMilQuery();
    }

    if (target === "rti" && STATE.dataLoaded) {
      updateRtiPaymentRail(getRtiFormContext());
    }

    if (!options.skipHash) {
      syncUrlHash();
    }

    if (!options.skipScroll && typeof window !== "undefined" && typeof window.scrollTo === "function") {
      window.scrollTo(0, 0);
    }
  }

  function applyHashFromLocation(opts) {
    if (typeof window === "undefined" || !window.location) return;
    const options = opts || {};
    const parsed = parseHashState(window.location.hash);
    if (parsed.ignore) return;

    const hasDeepRule = parsed.view === "checker" && Boolean(parsed.id) && (!STATE.dataLoaded || STATE.rulesById.has(parsed.id));
    const hasDeepRow = parsed.view === "million" && parsed.row !== null && parsed.row !== undefined;
    const skipRouteScroll = Boolean(options.skipScroll || hasDeepRule || hasDeepRow);

    STATE.suppressHashSync = true;
    try {
      if (parsed.view === "landing") {
        showLanding({ skipScroll: skipRouteScroll, skipHash: true });
      } else if (parsed.view === "checker") {
        if ($("search-input")) $("search-input").value = parsed.q || "";
        const validDept = DEPT_ORDER.some(function (e) { return e[0] === parsed.dept; });
        STATE.activeDept = validDept ? parsed.dept : "all";
        updateDeptButtons();
        if (parsed.id && STATE.rulesById.has(parsed.id)) {
          STATE.openCards.add(parsed.id);
        }
        if (STATE.dataLoaded) {
          renderRules(Boolean(parsed.q && !parsed.id));
        }
        switchMode("checker", { skipScroll: skipRouteScroll, skipHash: true });
        if (parsed.id && STATE.rulesById.has(parsed.id)) {
          scrollToElementId("card-" + parsed.id);
        }
      } else if (parsed.view === "million") {
        if (parsed.dir) {
          const dirEl = $("mil-all-juris");
          if (dirEl) dirEl.open = true;
        }
        if (parsed.place && (!STATE.dataLoaded || getShardMeta(parsed.place))) {
          STATE.activeMilSlug = parsed.place;
          if ($("mil-shard")) $("mil-shard").value = parsed.place;
          updateMilQuickButtons();
        }
        if ($("mil-search")) $("mil-search").value = parsed.q || "";
        if ($("mil-kind")) $("mil-kind").value = parsed.kind || "all";
        if ($("mil-proviso")) $("mil-proviso").checked = Boolean(parsed.proviso);
        if ($("mil-nonobstante")) $("mil-nonobstante").checked = Boolean(parsed.override);
        STATE.milPage = parsed.page || 1;
        STATE.pendingMilRow = parsed.row !== null && parsed.row !== undefined ? parsed.row : null;
        STATE.milPinnedCard = null;
        if (STATE.dataLoaded) {
          STATE.milInitialized = true;
          switchMode("million", { skipScroll: skipRouteScroll, skipHash: true, skipQuery: true });
          dispatchMilQuery();
        } else {
          switchMode("million", { skipScroll: skipRouteScroll, skipHash: true, skipQuery: true });
        }
      } else if (parsed.view === "repealed") {
        if ($("rep-search")) $("rep-search").value = parsed.q || "";
        if (STATE.dataLoaded) renderRepealed();
        switchMode("repealed", { skipScroll: skipRouteScroll, skipHash: true });
      } else {
        switchMode(parsed.view, { skipScroll: skipRouteScroll, skipHash: true });
      }
    } finally {
      STATE.suppressHashSync = false;
    }
  }

  function handleHeroSearchSubmit(e) {
    if (e && typeof e.preventDefault === "function") e.preventDefault();
    const heroInput = $("hero-search-input");
    const q = heroInput ? heroInput.value.trim() : "";

    STATE.aiSemanticRuleIds = null;

    if (!q) {
      switchMode("checker");
      const searchEl = $("search-input");
      if (searchEl && typeof searchEl.focus === "function") searchEl.focus();
      return;
    }

    const hits = searchRulesList(q, "all", STATE.rules);
    if (hits.length > 0) {
      STATE.activeDept = "all";
      updateDeptButtons();
      if ($("search-input")) $("search-input").value = q;
      STATE.openCards.add(hits[0].id);
      collapseAiDrawer("checker");
      renderRules(false);
      switchMode("checker", { skipScroll: false });
      return;
    }

    // Zero common-trap matches -> route to smart shard (constitution for FR/Article queries, central otherwise)
    const bestShard = pickBestMillionShard(q);
    STATE.activeMilSlug = bestShard;
    if ($("mil-shard")) $("mil-shard").value = bestShard;
    if ($("mil-search")) $("mil-search").value = q;
    if ($("mil-kind")) $("mil-kind").value = "all";
    if ($("mil-proviso")) $("mil-proviso").checked = false;
    if ($("mil-nonobstante")) $("mil-nonobstante").checked = false;
    STATE.milPage = 1;
    STATE.milPinnedCard = null;
    STATE.milInitialized = true;
    collapseAiDrawer("million");
    updateMilQuickButtons();
    switchMode("million", { skipQuery: true });
    dispatchMilQuery();
  }

  function focusActiveSearch() {
    closeMobileDrawer(false);
    if (STATE.view === "landing") {
      const heroIn = $("hero-search-input");
      if (heroIn) {
        if (typeof window !== "undefined" && typeof window.scrollTo === "function") {
          window.scrollTo({ top: 0, behavior: getScrollBehavior() });
        }
        heroIn.focus();
        if (typeof heroIn.select === "function") heroIn.select();
      }
      return;
    }

    let targetInput = null;
    if (STATE.activeMode === "checker") targetInput = $("search-input");
    else if (STATE.activeMode === "million") targetInput = $("mil-search");
    else if (STATE.activeMode === "repealed") targetInput = $("rep-search");

    if (!targetInput) {
      switchMode("checker");
      targetInput = $("search-input");
    }
    if (targetInput && typeof targetInput.focus === "function") {
      targetInput.focus();
      if (typeof targetInput.select === "function") targetInput.select();
    }
  }

  // ==========================================================================
  // OFFLINE STATUS & SERVICE WORKER REGISTRATION
  // ==========================================================================
  function updateOfflineStatus(customState) {
    const el = $("offline-status");
    if (!el) return;
    el.classList.remove("is-ready", "is-offline", "is-error");

    if (customState === "error") {
      el.classList.add("is-error");
      el.textContent = "Offline unavailable";
      return;
    }

    const online = typeof navigator === "undefined" || navigator.onLine !== false;
    if (!online) {
      el.classList.add("is-offline");
      el.textContent = "Offline mode · Cached laws";
      return;
    }

    if (STATE.swReady) {
      el.classList.add("is-ready");
      el.textContent = "Offline ready";
      return;
    }

    el.textContent = "Online";
  }

  function registerServiceWorker() {
    if (typeof navigator === "undefined" || !("serviceWorker" in navigator)) {
      updateOfflineStatus();
      return;
    }
    if (typeof window === "undefined" || !window.location) return;
    const proto = window.location.protocol;
    const host = window.location.hostname;
    const isSecureOrigin = proto === "https:" || host === "localhost" || host === "127.0.0.1" || host === "[::1]";
    if (!isSecureOrigin) {
      updateOfflineStatus();
      return;
    }

    navigator.serviceWorker.register("./sw.js").then(function (reg) {
      if (reg && (reg.active || navigator.serviceWorker.controller)) {
        STATE.swReady = true;
        updateOfflineStatus();
      }
      if (navigator.serviceWorker.ready) {
        navigator.serviceWorker.ready.then(function () {
          STATE.swReady = true;
          updateOfflineStatus();
        }).catch(function () {});
      }
    }).catch(function () {
      updateOfflineStatus();
    });
  }

  // ==========================================================================
  // EVENT DELEGATION & KEYBOARD ERGONOMICS
  // ==========================================================================
  function isEditableTarget(el) {
    if (!el || !el.tagName) return false;
    const tag = el.tagName.toUpperCase();
    return tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT" || Boolean(el.isContentEditable);
  }

  function bindEvents() {
    if (typeof document === "undefined") return;

    // Header scroll state (.is-scrolled)
    if (typeof window !== "undefined") {
      const syncHeaderScroll = function () {
        const hdr = $("site-header");
        if (hdr) hdr.classList.toggle("is-scrolled", window.scrollY > 16);
      };
      window.addEventListener("scroll", syncHeaderScroll, { passive: true });
      syncHeaderScroll();
    }

    // Home links (#brand-home and #ws-back-home)
    ["brand-home", "ws-back-home"].forEach(function (id) {
      const el = $(id);
      if (el) {
        el.addEventListener("click", function (e) {
          e.preventDefault();
          showLanding();
        });
      }
    });

    // Navbar Search & Mobile '+' Drawer
    const navSearchBtn = $("nav-search-btn");
    if (navSearchBtn) {
      navSearchBtn.addEventListener("click", focusActiveSearch);
    }

    const navMenuBtn = $("nav-menu-btn");
    if (navMenuBtn) {
      navMenuBtn.addEventListener("click", toggleMobileDrawer);
    }

    const mobileDrawer = $("mobile-drawer");
    if (mobileDrawer) {
      mobileDrawer.addEventListener("click", function (e) {
        const link = e.target && e.target.closest ? e.target.closest("a") : null;
        if (!link) return;
        closeMobileDrawer(false);
        const href = link.getAttribute("href") || "";
        if (href === "#home") {
          e.preventDefault();
          showLanding();
        }
      });
    }

    // Hero Command Search Form
    const heroForm = $("hero-search-form");
    if (heroForm) {
      heroForm.addEventListener("submit", handleHeroSearchSubmit);
    }

    // Band 3 Editorial Top 6 Rules (data-open-rule)
    const bandEditorial = $("band-editorial");
    if (bandEditorial) {
      bandEditorial.addEventListener("click", function (e) {
        const link = e.target && e.target.closest ? e.target.closest("[data-open-rule]") : null;
        if (!link) return;
        e.preventDefault();
        openRuleById(link.getAttribute("data-open-rule"));
      });
    }

    // Re-trigger same-hash internal route clicks cleanly (nav, switcher, arsenal, footer)
    document.addEventListener("click", function (e) {
      const link = e.target && e.target.closest ? e.target.closest('a[href^="#"]') : null;
      if (!link) return;
      if (link.hasAttribute("data-open-rule") || link.hasAttribute("data-shard") || link.hasAttribute("data-topic-shard")) {
        return;
      }
      const href = link.getAttribute("href") || "";
      if (href === "#home") {
        e.preventDefault();
        showLanding();
        return;
      }
      if (IN_PAGE_ANCHORS.has(href.slice(1))) return;
      if (typeof window !== "undefined" && window.location && window.location.hash === href) {
        e.preventDefault();
        applyHashFromLocation();
      }
    });

    // Global keyboard shortcuts: /, 1-5, Esc
    document.addEventListener("keydown", function (e) {
      if (e.ctrlKey || e.metaKey || e.altKey) return;
      const target = e.target;

      if (e.key === "Escape") {
        if (STATE.drawerOpen) {
          e.preventDefault();
          closeMobileDrawer(true);
          return;
        }
        if (target === $("hero-search-input")) {
          if (target.value) target.value = "";
          else target.blur();
          return;
        }
        if (target === $("search-input")) {
          if (target.value) {
            target.value = "";
            STATE.aiSemanticRuleIds = null;
            collapseAiDrawer("checker");
            renderRules(false);
            syncUrlHash();
          } else {
            target.blur();
          }
          return;
        }
        if (target === $("mil-search")) {
          if (target.value) {
            target.value = "";
            STATE.milPage = 1;
            syncUrlHash();
            dispatchMilQuery();
          } else {
            target.blur();
          }
          return;
        }
        if (target === $("rep-search")) {
          if (target.value) {
            target.value = "";
            renderRepealed();
            syncUrlHash();
          } else {
            target.blur();
          }
          return;
        }
        if (isEditableTarget(target) && typeof target.blur === "function") {
          target.blur();
        }
        return;
      }

      if (isEditableTarget(target)) return;

      if (e.key === "/") {
        e.preventDefault();
        focusActiveSearch();
        return;
      }

      if (/^[1-5]$/.test(e.key)) {
        const panel = PANELS[parseInt(e.key, 10) - 1];
        if (panel) {
          e.preventDefault();
          switchMode(panel);
        }
      }
    });

    // Panel 1: Common Traps
    const searchInput = $("search-input");
    if (searchInput) {
      searchInput.addEventListener("input", function () {
        STATE.aiSemanticRuleIds = null;
        renderRules(false);
        syncUrlHash();
      });
      searchInput.addEventListener("keydown", function (e) {
        if (e.key === "Enter") {
          e.preventDefault();
          renderRules(true);
        }
      });
    }

    const clearSearchBtn = $("clear-search-btn");
    if (clearSearchBtn) {
      clearSearchBtn.addEventListener("click", function () {
        if (searchInput) searchInput.value = "";
        STATE.aiSemanticRuleIds = null;
        collapseAiDrawer("checker");
        setDept("all");
      });
    }

    const deptBar = $("dept-bar");
    if (deptBar) {
      deptBar.addEventListener("click", function (e) {
        const btn = e.target && e.target.closest ? e.target.closest("[data-dept]") : null;
        if (!btn) return;
        setDept(btn.getAttribute("data-dept"));
      });
    }

    const crossPromoLink = $("cross-promo-link");
    if (crossPromoLink) {
      crossPromoLink.addEventListener("click", function (e) {
        e.preventDefault();
        jumpToMillionFromChecker();
      });
    }

    const rulesList = $("rules-list");
    if (rulesList) {
      rulesList.addEventListener("click", function (e) {
        const actEl = e.target && e.target.closest ? e.target.closest("[data-action]") : null;
        if (!actEl) return;
        const action = actEl.getAttribute("data-action");

        if (action === "jump-million") {
          jumpToMillionFromChecker();
          return;
        }
        if (action === "try-semantic-ai") {
          runLocalAi("checker", "semantic");
          return;
        }
        if (action === "switch-rti") {
          switchMode("rti");
          return;
        }
        if (action === "retry-boot") {
          bootData();
          return;
        }

        const card = actEl.closest("[data-rule-id]");
        if (!card) return;
        const ruleId = card.getAttribute("data-rule-id");
        const rule = STATE.rulesById.get(ruleId);
        if (!rule) return;

        if (action === "toggle-card") {
          toggleRuleCard(ruleId);
        } else if (action === "copy-script") {
          copyRaw(rule.what_to_say, "Polite legal script copied");
        } else if (action === "launch-rti") {
          launchRti(ruleId);
        } else if (action === "launch-corruption") {
          launchCorruption(ruleId);
        } else if (action === "copy-link") {
          copyRaw(buildShareableUrl({ view: "checker", id: ruleId }), "Direct link copied");
        }
      });
    }

    // Panel 2: Every Law in India
    const milShard = $("mil-shard");
    if (milShard) {
      milShard.addEventListener("change", function () {
        if (milShard.value) selectMilShard(milShard.value);
      });
    }

    const milSearch = $("mil-search");
    if (milSearch) {
      milSearch.addEventListener("input", function () {
        clearTimeout(STATE.milDebounceTimer);
        STATE.milDebounceTimer = setTimeout(function () {
          STATE.milPage = 1;
          STATE.milPinnedCard = null;
          syncUrlHash();
          dispatchMilQuery();
        }, 140);
      });
      milSearch.addEventListener("keydown", function (e) {
        if (e.key === "Enter") {
          e.preventDefault();
          clearTimeout(STATE.milDebounceTimer);
          STATE.milPage = 1;
          STATE.milPinnedCard = null;
          syncUrlHash();
          dispatchMilQuery();
        }
      });
    }

    ["mil-kind", "mil-proviso", "mil-nonobstante"].forEach(function (id) {
      const el = $(id);
      if (el) {
        el.addEventListener("change", function () {
          clearTimeout(STATE.milDebounceTimer);
          STATE.milPage = 1;
          STATE.milPinnedCard = null;
          syncUrlHash();
          dispatchMilQuery();
        });
      }
    });

    const milResetBtn = $("mil-reset-btn");
    if (milResetBtn) {
      milResetBtn.addEventListener("click", resetMilFilters);
    }

    const milQuickBar = $("mil-quick-bar");
    if (milQuickBar) {
      milQuickBar.addEventListener("click", function (e) {
        const btn = e.target && e.target.closest ? e.target.closest("[data-shard]") : null;
        if (!btn) return;
        e.preventDefault();
        selectMilShard(btn.getAttribute("data-shard"));
      });
    }

    const milJurisGrid = $("mil-juris-grid");
    if (milJurisGrid) {
      milJurisGrid.addEventListener("click", function (e) {
        const link = e.target && e.target.closest ? e.target.closest("[data-shard]") : null;
        if (!link) return;
        e.preventDefault();
        const slug = link.getAttribute("data-shard");
        if (!slug) return;
        selectMilShard(slug);
        if (typeof window !== "undefined" && typeof window.innerWidth === "number" && window.innerWidth <= 767) {
          const dirEl = $("mil-all-juris");
          if (dirEl) dirEl.open = false;
        }
      });
    }

    const milTopicsBar = $("mil-topics-bar");
    if (milTopicsBar) {
      milTopicsBar.addEventListener("click", function (e) {
        const btn = e.target && e.target.closest ? e.target.closest("[data-topic-shard]") : null;
        if (!btn) return;
        e.preventDefault();
        const q = btn.getAttribute("data-topic-query") || "";
        const shard = btn.getAttribute("data-topic-shard") || "central";
        if (milSearch) milSearch.value = q;
        if ($("mil-kind")) $("mil-kind").value = "all";
        if ($("mil-proviso")) $("mil-proviso").checked = false;
        if ($("mil-nonobstante")) $("mil-nonobstante").checked = false;
        STATE.milPage = 1;
        STATE.milPinnedCard = null;
        if (shard !== STATE.activeMilSlug) {
          selectMilShard(shard);
        } else {
          syncUrlHash();
          dispatchMilQuery();
        }
      });
    }

    const milCrossHits = $("mil-cross-hits");
    if (milCrossHits) {
      milCrossHits.addEventListener("click", function (e) {
        const btn = e.target && e.target.closest ? e.target.closest("[data-cross-shard]") : null;
        if (!btn) return;
        e.preventDefault();
        selectMilShard(btn.getAttribute("data-cross-shard"));
      });
    }

    ["mil-prev-top", "mil-prev-bot"].forEach(function (id) {
      const btn = $(id);
      if (btn) btn.addEventListener("click", function () { milStepPage(-1); });
    });
    ["mil-next-top", "mil-next-bot"].forEach(function (id) {
      const btn = $(id);
      if (btn) btn.addEventListener("click", function () { milStepPage(1); });
    });

    const milResults = $("mil-results");
    if (milResults) {
      milResults.addEventListener("click", function (e) {
        const actEl = e.target && e.target.closest ? e.target.closest("[data-action]") : null;
        if (!actEl) return;
        const action = actEl.getAttribute("data-action");

        if (action === "jump-central") {
          selectMilShard("central");
          return;
        }
        if (action === "reset-mil") {
          resetMilFilters();
          return;
        }
        if (action === "retry-mil") {
          dispatchMilQuery();
          return;
        }

        const cardEl = actEl.closest("[data-row-idx]");
        if (!cardEl) return;
        const rowIdx = parseInt(cardEl.getAttribute("data-row-idx"), 10);
        if (!Number.isInteger(rowIdx)) return;

        if (action === "toggle-card") {
          toggleMilCard(rowIdx);
        } else if (action === "copy-script") {
          withMilCard(rowIdx, function (card) {
            copyRaw(card.whatToSay, "Polite legal script copied");
          });
        } else if (action === "launch-rti") {
          withMilCard(rowIdx, function (card) {
            launchRtiFromNorm(card);
          });
        } else if (action === "launch-corruption") {
          withMilCard(rowIdx, function (card) {
            launchCorruptionFromNorm(card);
          });
        } else if (action === "copy-link") {
          copyRaw(
            buildShareableUrl({ view: "million", place: STATE.activeMilSlug, row: rowIdx }),
            "Direct link copied"
          );
        }
      });
    }

    // Panel 3: RTI Builder + 1-Click UPI Payment Rail
    const rtiTemplate = $("rti-template");
    if (rtiTemplate) rtiTemplate.addEventListener("change", applyRtiTemplate);

    [
      "rti-jurisdiction", "rti-aptg-tier", "rti-authority", "rti-name", "rti-phone",
      "rti-address", "rti-date", "rti-ref", "rti-officer", "rti-questions"
    ].forEach(function (id) {
      const el = $(id);
      if (el) {
        const handler = function () {
          if (id === "rti-jurisdiction") syncRtiAuthorityDefault(el.value);
          updateRtiLetter();
          saveRtiDraft();
        };
        if (el.tagName === "SELECT") {
          el.addEventListener("change", handler);
        } else if (el.type === "date") {
          el.addEventListener("input", handler);
          el.addEventListener("change", handler);
        } else {
          el.addEventListener("input", handler);
        }
      }
    });

    ["rti-urgent", "rti-bpl"].forEach(function (id) {
      const el = $(id);
      if (el) {
        el.addEventListener("change", function () {
          updateRtiLetter();
          saveRtiDraft();
        });
      }
    });

    ["rti-vpa-input", "rti-upi-pn"].forEach(function (id) {
      const el = $(id);
      if (el) {
        el.addEventListener("input", function () {
          const ctx = getRtiFormContext();
          updateDirectUpiSection(ctx.feeInfo, ctx);
        });
      }
    });

    const portalPayBtn = $("rti-upi-portal-btn");
    if (portalPayBtn) portalPayBtn.addEventListener("click", handlePortalPayAction);

    const mobilePayBtn = $("rti-mobile-pay-btn");
    if (mobilePayBtn) mobilePayBtn.addEventListener("click", handlePortalPayAction);

    const mobilePreviewBtn = $("rti-mobile-preview-btn");
    if (mobilePreviewBtn) {
      mobilePreviewBtn.addEventListener("click", function (e) {
        e.preventDefault();
        const docCol = $("rti-doc-col");
        const formCol = $("rti-form-col");
        if (!docCol || !formCol) return;
        const showingDoc = mobilePreviewBtn.getAttribute("data-showing") === "doc";
        const target = showingDoc ? formCol : docCol;
        mobilePreviewBtn.setAttribute("data-showing", showingDoc ? "form" : "doc");
        mobilePreviewBtn.textContent = showingDoc ? "Preview" : "Edit";
        if (typeof target.scrollIntoView === "function") {
          target.scrollIntoView({ behavior: getScrollBehavior(), block: "start" });
        }
      });
    }

    const eipoLink = $("rti-eipo-link");
    if (eipoLink) {
      eipoLink.addEventListener("click", function () {
        const ctx = getRtiFormContext();
        const payee = `Accounts Officer, ${ctx.auth}`;
        copyRaw(payee, `Payee copied — buy ${ctx.feeInfo.displayAmount} India Post e-IPO & attach receipt`);
      });
    }

    const copyUpiBtn = $("upi-copy-uri-btn");
    if (copyUpiBtn) {
      copyUpiBtn.addEventListener("click", function () {
        if (STATE.currentUpiUri) {
          copyRaw(STATE.currentUpiUri, "UPI payment URI copied");
        }
      });
    }

    const s6Btn = $("rtidoc-s6");
    if (s6Btn) s6Btn.addEventListener("click", function () { setRtiDocMode("s6"); });
    const s19Btn = $("rtidoc-s19");
    if (s19Btn) s19Btn.addEventListener("click", function () { setRtiDocMode("s19"); });

    const rtiClearBtn = $("rti-clear-draft");
    if (rtiClearBtn) rtiClearBtn.addEventListener("click", clearRtiDraft);

    const rtiCopyBtn = $("rti-copy-btn");
    if (rtiCopyBtn) {
      rtiCopyBtn.addEventListener("click", function () {
        const preview = $("rti-preview");
        if (preview) copyRaw(preview.textContent, "RTI letter copied to clipboard");
      });
    }
    const rtiDlBtn = $("rti-download-btn");
    if (rtiDlBtn) {
      rtiDlBtn.addEventListener("click", function () {
        downloadText("rti-preview", `RTI_${STATE.rtiDocMode}_${getTodayLocalISO()}.txt`);
      });
    }
    const rtiPrintBtn = $("rti-print-btn");
    if (rtiPrintBtn) {
      rtiPrintBtn.addEventListener("click", function () {
        if (typeof window !== "undefined" && typeof window.print === "function") window.print();
      });
    }

    // Panel 4: Bribe Shield & Anti-Corruption
    const corRule = $("cor-rule");
    if (corRule) corRule.addEventListener("change", applyCorTemplate);

    [
      "bribe-date", "cor-jurisdiction", "cor-forum", "cor-name",
      "cor-contact", "cor-office", "cor-amount", "cor-evidence", "cor-facts"
    ].forEach(function (id) {
      const el = $(id);
      if (el) {
        const handler = function () {
          if (id === "cor-jurisdiction") syncCorForumDefault(el.value);
          updateCorruptionDoc();
          saveCorDraft();
        };
        if (el.tagName === "SELECT") {
          el.addEventListener("change", handler);
        } else if (el.type === "date") {
          el.addEventListener("input", handler);
          el.addEventListener("change", handler);
        } else {
          el.addEventListener("input", handler);
        }
      }
    });

    const corCoerced = $("cor-coerced");
    if (corCoerced) {
      corCoerced.addEventListener("change", function () {
        updateCorruptionDoc();
        saveCorDraft();
      });
    }

    const corClearBtn = $("cor-clear-draft");
    if (corClearBtn) corClearBtn.addEventListener("click", clearCorDraft);

    const corCopyBtn = $("cor-copy-btn");
    if (corCopyBtn) {
      corCopyBtn.addEventListener("click", function () {
        const preview = $("cor-preview");
        if (preview) copyRaw(preview.textContent, "Complaint copied to clipboard");
      });
    }
    const corDlBtn = $("cor-download-btn");
    if (corDlBtn) {
      corDlBtn.addEventListener("click", function () {
        const forum = $("cor-forum") ? $("cor-forum").value : "ACB";
        downloadText("cor-preview", `Vigilance_Complaint_${forum}_${getTodayLocalISO()}.txt`);
      });
    }
    const corPrintBtn = $("cor-print-btn");
    if (corPrintBtn) {
      corPrintBtn.addEventListener("click", function () {
        if (typeof window !== "undefined" && typeof window.print === "function") window.print();
      });
    }

    // Panel 5: Repealed / Struck-Down Laws
    const repSearch = $("rep-search");
    if (repSearch) {
      repSearch.addEventListener("input", function () {
        renderRepealed();
        syncUrlHash();
      });
    }
    const repResetBtn = $("rep-reset-btn");
    if (repResetBtn) {
      repResetBtn.addEventListener("click", function () {
        if (repSearch) repSearch.value = "";
        renderRepealed();
        syncUrlHash();
      });
    }

    // Online / Offline & Hash Change
    if (typeof window !== "undefined") {
      window.addEventListener("online", function () { updateOfflineStatus(); });
      window.addEventListener("offline", function () { updateOfflineStatus(); });
      window.addEventListener("hashchange", function () {
        applyHashFromLocation();
      });
    }
  }

  // ==========================================================================
  // PARALLEL DATA BOOT
  // ==========================================================================
  async function fetchJsonWithFallback(relPath) {
    const clean = String(relPath || "").replace(/^\.?\//, "");
    const remote = REMOTE_BASE_URL + clean;
    const isHttp = typeof window !== "undefined" && window.location && /^https?:$/i.test(window.location.protocol);
    const urls = isHttp ? ["./" + clean, remote] : [remote, "./" + clean];

    let lastErr = null;
    for (let i = 0; i < urls.length; i++) {
      try {
        const resp = await fetch(urls[i]);
        if (resp && resp.ok) {
          return await resp.json();
        }
        lastErr = new Error(`HTTP ${resp ? resp.status : "error"} for ${clean}`);
      } catch (err) {
        lastErr = err;
      }
    }
    throw lastErr || new Error(`Failed to fetch ${clean}`);
  }

  function populateFormDropdowns() {
    const rtiSel = $("rti-template");
    const corSel = $("cor-rule");
    if (rtiSel) {
      while (rtiSel.options.length > 1) rtiSel.remove(1);
    }
    if (corSel) {
      while (corSel.options.length > 1) corSel.remove(1);
    }
    STATE.rules.forEach(function (r) {
      const label = `[${r.dept_label}] ${r.claim.slice(0, 88)}${r.claim.length > 88 ? "…" : ""}`;
      if (rtiSel) {
        const opt1 = document.createElement("option");
        opt1.value = r.id;
        opt1.textContent = label;
        rtiSel.appendChild(opt1);
      }
      if (corSel) {
        const opt2 = document.createElement("option");
        opt2.value = r.id;
        opt2.textContent = label;
        corSel.appendChild(opt2);
      }
    });

    ["rti-jurisdiction", "cor-jurisdiction"].forEach(function (id) {
      const sel = $(id);
      if (!sel) return;
      sel.innerHTML = "";
      STATE.jurisdictions.forEach(function (j) {
        const opt = document.createElement("option");
        opt.value = j.code;
        opt.textContent = j.code === "CENTRAL" ? j.name : `${j.name} (${j.tier})`;
        sel.appendChild(opt);
      });
    });

    const today = getTodayLocalISO();
    if ($("rti-date")) $("rti-date").value = today;
    if ($("bribe-date")) $("bribe-date").value = today;
    if ($("rti-questions")) $("rti-questions").value = DEFAULT_RTI_QUESTIONS.join("\n");
    syncRtiAuthorityDefault($("rti-jurisdiction") ? $("rti-jurisdiction").value : "CENTRAL");
    syncCorForumDefault($("cor-jurisdiction") ? $("cor-jurisdiction").value : "CENTRAL");
  }

  function hydrateData(rulesData, repealedData, jurisdictionsData, manifestData) {
    STATE.rules = (rulesData && Array.isArray(rulesData.rules)) ? rulesData.rules : [];
    STATE.rulesById.clear();
    STATE.rules.forEach(function (r) { STATE.rulesById.set(r.id, r); });
    STATE.repealed = (repealedData && Array.isArray(repealedData.entries)) ? repealedData.entries : [];
    STATE.jurisdictions = Array.isArray(jurisdictionsData) ? jurisdictionsData : [];
    STATE.manifest = manifestData || { total_binding: 1162516, total_jurisdictions: 50, shards: [] };
    STATE.dataLoaded = true;

    if (typeof document !== "undefined" && STATE.rules.length > 0) {
      const ruleCnt = STATE.rules.length;
      const arsenalSmall = document.querySelector("#band-arsenal .arsenal-row:first-child small");
      if (arsenalSmall) arsenalSmall.textContent = `${ruleCnt} CHECKS`;
      const editorialAll = document.querySelector("#band-editorial .editorial-head a");
      if (editorialAll) editorialAll.innerHTML = `All ${ruleCnt} guides${svgIcon("ic-ext", "arrow-diag")}`;
    }

    buildDeptBar();
    initMillionExplorer();
    populateFormDropdowns();
    restoreRtiDraft();
    restoreCorDraft();

    initSearchWorker();
    renderRules(false);
    renderRepealed();
    updateRtiLetter();
    updateCorruptionDoc();

    if (typeof window !== "undefined" && window.location && window.location.hash) {
      applyHashFromLocation();
    }
  }

  async function bootData() {
    const list = $("rules-list");
    if (list) list.innerHTML = `<p class="loading-line">Loading verified checks…</p>`;

    try {
      const results = await Promise.all([
        fetchJsonWithFallback("data/rules.json"),
        fetchJsonWithFallback("data/repealed.json"),
        fetchJsonWithFallback("data/jurisdictions.json"),
        fetchJsonWithFallback("data/manifest.json")
      ]);
      hydrateData(results[0], results[1], results[2], results[3]);
      updateOfflineStatus();
    } catch (err) {
      updateOfflineStatus("error");
      const countEl = $("results-count");
      if (countEl) countEl.textContent = "Could not load legal data";
      if (list) {
        list.innerHTML =
          `<div class="error-strip">` +
            `<p>${svgIcon("ic-alert", "icon-svg")} <strong>Could not load legal database:</strong> ${esc((err && err.message) || "Check your connection and retry.")}</p>` +
            `<div class="row-actions"><button type="button" class="btn-primary" data-action="retry-boot">Retry Loading</button></div>` +
          `</div>`;
      }
    }
  }

  function boot() {
    if (STATE.booted) return;
    STATE.booted = true;
    bindEvents();
    initHeroExamples();
    initLocalAiMounts();
    if (typeof window !== "undefined" && window.location && window.location.hash) {
      applyHashFromLocation();
    } else {
      showLanding({ skipScroll: true, skipHash: true });
    }
    updateOfflineStatus();
    registerServiceWorker();
    bootData();
  }

  if (typeof document !== "undefined" && document.getElementById) {
    if (document.readyState === "loading") {
      document.addEventListener("DOMContentLoaded", boot);
    } else if (document.getElementById("view-landing") || document.getElementById("rules-list")) {
      boot();
    }
  }

  if (typeof module !== "undefined" && module.exports) {
    const upiExport = getUpiApi() || {};
    module.exports = {
      WORKER_SCRIPT: WORKER_SCRIPT,
      AI_WORKER_SCRIPT: AI_WORKER_SCRIPT,
      MIL_PAGE_SIZE: MIL_PAGE_SIZE,
      PANELS: PANELS,
      TOOL_TITLES: TOOL_TITLES,
      DEPT_ORDER: DEPT_ORDER,
      MIL_KIND_ORDER: MIL_KIND_ORDER,
      MIL_KIND_LABELS: MIL_KIND_LABELS,
      JURIS_SHORT_LABELS: JURIS_SHORT_LABELS,
      REGULATOR_ORDER: REGULATOR_ORDER,
      US_TO_UK_SPELLING: US_TO_UK_SPELLING,
      TRAP_PHRASE_MAP: TRAP_PHRASE_MAP,
      SEARCH_STOPWORDS: SEARCH_STOPWORDS,
      SEARCH_SYNONYMS: SEARCH_SYNONYMS,
      STATE: STATE,
      esc: esc,
      safeHref: safeHref,
      safeUpiHref: safeUpiHref,
      svgIcon: svgIcon,
      getScrollBehavior: getScrollBehavior,
      getTodayLocalISO: getTodayLocalISO,
      computeManifestVersion: computeManifestVersion,
      formatRepealedStatus: formatRepealedStatus,
      verdictInfo: verdictInfo,
      normalizeMilVerdict: normalizeMilVerdict,
      normalizeTrapSpelling: normalizeTrapSpelling,
      pickBestMillionShard: pickBestMillionShard,
      stemToken: stemToken,
      searchRulesList: searchRulesList,
      filterRules: filterRules,
      buildAdvisorCardHtml: buildAdvisorCardHtml,
      renderAdvisorForPanel: renderAdvisorForPanel,
      buildAiBarHtml: buildAiBarHtml,
      collectGroundedMatches: collectGroundedMatches,
      initLocalAiMounts: initLocalAiMounts,
      runLocalAi: runLocalAi,
      handleHeroSearchSubmit: handleHeroSearchSubmit,
      calcPcActDeadline: calcPcActDeadline,
      buildRtiLetterText: buildRtiLetterText,
      buildCorruptionLetterText: buildCorruptionLetterText,
      parseHashState: parseHashState,
      buildHashString: buildHashString,
      applyHashFromLocation: applyHashFromLocation,
      renderRuleRow: renderRuleRow,
      renderLedgerCard: renderRuleRow,
      renderRuleCardHtml: renderRuleCardHtml,
      renderMilCardHtml: renderMilCardHtml,
      renderJurisdictionDirectory: renderJurisdictionDirectory,
      initMillionExplorer: initMillionExplorer,
      initMillionControls: initMillionControls,
      selectMilShard: selectMilShard,
      updateMilQuickButtons: updateMilQuickButtons,
      hydrateData: hydrateData,
      onWorkerMessage: onWorkerMessage,
      showLanding: showLanding,
      switchMode: switchMode,
      openMobileDrawer: openMobileDrawer,
      closeMobileDrawer: closeMobileDrawer,
      bindEvents: bindEvents,
      boot: boot,
      // Re-exported 1-Click UPI RTI engine helpers (Spec 07)
      STATE_RTI_FEES: upiExport.STATE_RTI_FEES,
      RTI_FEE_TABLE: upiExport.RTI_FEE_TABLE,
      getFeeInfo: upiExport.getFeeInfo,
      computeEffectiveRtiFee: upiExport.computeEffectiveRtiFee,
      sanitizeForRtiPortal: upiExport.sanitizeForRtiPortal,
      buildPortalText: upiExport.buildPortalText,
      validateVpa: upiExport.validateVpa,
      validateUpiVpa: upiExport.validateUpiVpa,
      validateVpaDetailed: upiExport.validateVpaDetailed,
      buildUpiUri: upiExport.buildUpiUri,
      buildUpiLinks: upiExport.buildUpiLinks,
      generateQrSvg: upiExport.generateQrSvg,
      encodeQrSvg: upiExport.encodeQrSvg
    };
  }
})();
