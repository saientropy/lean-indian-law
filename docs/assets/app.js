/* ============================================================================
 * Is It Legal? India — Production Frontend Application Controller
 * (docs/assets/app.js)
 *
 * Zero-dependency, strictly escaped, event-delegated controller powering:
 *   01. Common Traps (58 Lean-verified checks with 100%-recall synonym search)
 *   02. Every Law in India (1,162,516+ binding + 28,857 advisory via Web Worker)
 *   03. Write an RTI (Non-rejectable RTI Act 2005 s. 6(1) & s. 19(1) builder)
 *   04. Bribe Shield (Timezone-safe 7-day PC Act s. 8(1) calculator & complaint)
 *   05. Fake / Old Laws (45 repealed & Supreme Court struck-down provisions)
 * ============================================================================ */

(function () {
  "use strict";

  const REMOTE_BASE_URL = "https://saientropy.github.io/lean-indian-law/";
  const WORKER_SCRIPT = "assets/search-worker.js?v=918877a6";
  const LEAN_RULES_PROOF_URL = "https://github.com/saientropy/lean-indian-law/blob/main/IndianLaw/CitizenRights/Rules.lean";
  const LEAN_MILLION_PROOF_URL = "https://github.com/saientropy/lean-indian-law/blob/main/IndianLaw/Rules/MillionChecks.lean";

  const MIL_PAGE_SIZE = 40;
  const PANELS = ["checker", "million", "rti", "corruption", "repealed"];
  const RTI_DRAFT_KEY = "lil_rti_draft_v2";
  const COR_DRAFT_KEY = "lil_cor_draft_v2";

  const DEFAULT_RTI_AUTHORITY = "Regional Transport Office (RTO) / Concerned Public Authority";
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

  // Exact 100%-recall stopwords & synonym dictionary for the 58 Common Traps
  const SEARCH_STOPWORDS = new Set([
    "a", "an", "the", "is", "are", "am", "was", "were", "be", "been",
    "not", "no", "dont", "don't", "won't", "wont", "my", "me", "i",
    "you", "your", "they", "them", "he", "she", "guy", "man", "person",
    "officer", "official", "to", "for", "of", "in", "on", "at", "by",
    "from", "with", "without", "than", "more", "asked", "asking", "told",
    "telling", "want", "wants", "taking", "took", "giving", "give",
    "getting", "refused", "refusing", "won", "cant", "can't", "cannot",
    "do", "does", "did", "has", "have", "had", "and", "or", "it", "this", "that"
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
    upi: ["upi", "unauthorized"],
    fraud: ["fraud", "unauthorized"],
    scam: ["fraud", "unauthorized"],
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
    fixing: ["fix", "wrong", "credit"]
  };

  // ==========================================================================
  // APPLICATION STATE
  // ==========================================================================
  const STATE = {
    booted: false,
    dataLoaded: false,
    rules: [],
    rulesById: new Map(),
    repealed: [],
    jurisdictions: [],
    manifest: null,
    activeMode: "checker",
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
    customCorCitation: "",
    worker: null,
    workerFailed: false,
    reqSeq: 0,
    latestQueryReqId: 0,
    latestCrossReqId: 0,
    pendingCardCallbacks: new Map(),
    swReady: false,
    toastTimer: null,
    suppressHashSync: false
  };

  // ==========================================================================
  // PURE UTILITIES & SECURITY HELPERS
  // ==========================================================================
  function $(id) {
    return typeof document !== "undefined" ? document.getElementById(id) : null;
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
    if (!manifest) return "v2";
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
    return "v2-" + hash.toString(16).padStart(8, "0");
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
      return { badge: "ILLEGAL DEMAND / ACTION", vClass: "verdict-ban" };
    }
    if (v === "citizen_right") {
      return { badge: "YOUR STATUTORY RIGHT", vClass: "verdict-right" };
    }
    return { badge: "CONDITIONAL — STRICT LIMITS", vClass: "verdict-cond" };
  }

  function renderSkeletonCards(count) {
    const n = count || 3;
    const out = [];
    for (let i = 0; i < n; i++) {
      const lineCls = i % 2 === 0 ? "skeleton-line-md" : "skeleton-line-sm";
      out.push(
        `<div class="skeleton-card" aria-hidden="true">` +
        `<div class="skeleton-row">` +
        `<div class="skeleton-pill"></div>` +
        `<div class="skeleton-line-lg"></div>` +
        `<div class="${lineCls}"></div>` +
        `</div></div>`
      );
    }
    return out.join("");
  }

  function showToast(msg) {
    const t = $("toast");
    if (!t) return;
    t.textContent = String(msg || "");
    t.classList.add("show");
    clearTimeout(STATE.toastTimer);
    STATE.toastTimer = setTimeout(function () {
      t.classList.remove("show");
    }, 2600);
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
    } catch (_) {
      // Ignore storage quota / private-mode restrictions
    }
  }

  function removeStorage(key) {
    try {
      if (typeof localStorage === "undefined") return;
      localStorage.removeItem(key);
    } catch (_) {}
  }

  // ==========================================================================
  // UNIFIED DE-NESTED ARCHITECTURAL LEDGER CARD (PANELS 1 & 2)
  // ==========================================================================
  function renderLedgerCard(spec) {
    const isOpen = Boolean(spec.isOpen);
    const isBinding = spec.isBinding !== false;

    const proofBadgeHtml = isBinding
      ? `<span class="lean-proof-seal"><span>Verified by</span><img src="assets/lean-logo.svg" alt="Lean" class="lean-logo-sm" width="51" height="19"></span>`
      : `<span class="proof-status">${svgIcon("ic-alert")}Advisory Recommendation (Not Binding Law)</span>`;

    const proofCodeHtml = spec.proofCode
      ? `<code class="proof-code">${esc(spec.proofCode)}</code>`
      : "";

    const extraNotesHtml = spec.leftDetailSub
      ? `<p class="mono-sub">${esc(spec.leftDetailSub)}</p>`
      : "";

    return (
      `<article class="ledger-card${isOpen ? " open" : ""}" id="${esc(spec.domId)}" ${spec.dataAttrs}>` +
        `<button type="button" class="card-head" aria-expanded="${isOpen ? "true" : "false"}" aria-controls="${esc(spec.bodyId)}" data-action="toggle-card">` +
          `<div class="card-head-main">` +
            `<div class="card-meta-row">` +
              `<span class="verdict-tag ${esc(spec.verdictClass)}">${esc(spec.verdictBadge)}</span>` +
              `<span class="meta-tag">${esc(spec.placeTag)}</span>` +
              (spec.alertTagsHtml || "") +
            `</div>` +
            `<h3 class="card-title">${esc(spec.title)}</h3>` +
            `<p class="card-citation"><strong>Governing Law:</strong> ${esc(spec.citation)}</p>` +
          `</div>` +
          `<span class="card-toggle">` +
            `<span class="card-toggle-label">${isOpen ? "Hide" : "Details"}</span>` +
            `${svgIcon("ic-chev-d", "icon-svg-sm card-chevron")}` +
          `</span>` +
        `</button>` +
        `<div class="card-body" id="${esc(spec.bodyId)}">` +
          `<div class="detail-split">` +
            `<div class="detail-col">` +
              `<div class="section-kicker">${esc(spec.leftDetailLabel)}</div>` +
              `<p>${esc(spec.leftDetailBody)}</p>` +
              extraNotesHtml +
            `</div>` +
            `<div class="detail-col">` +
              `<div class="section-kicker">${esc(spec.rightDetailLabel)}</div>` +
              `<p>${esc(spec.rightDetailBody)}</p>` +
            `</div>` +
          `</div>` +
          `<div class="script-quote-block">` +
            `<div class="script-quote-head">` +
              `<div class="section-kicker">What to Say on the Spot</div>` +
              `<button type="button" class="btn-secondary" data-action="copy-script">${svgIcon("ic-copy")}Copy Script</button>` +
            `</div>` +
            `<p class="script-quote-text">&ldquo;${esc(spec.whatToSay)}&rdquo;</p>` +
          `</div>` +
          `<div class="guidance-split">` +
            `<div class="guidance-col">` +
              `<div class="section-kicker guidance-label-warn">Do NOT Do This</div>` +
              `<p>${esc(spec.doNot)}</p>` +
            `</div>` +
            `<div class="guidance-col">` +
              `<div class="section-kicker guidance-label-ok">${esc(spec.rightGuidanceLabel)}</div>` +
              `<p>${esc(spec.rightGuidanceBody)}</p>` +
            `</div>` +
          `</div>` +
          `<div class="proof-bar">` +
            proofBadgeHtml +
            proofCodeHtml +
            `<a class="proof-link" href="${safeHref(spec.proofUrl)}" target="_blank" rel="noopener">Inspect Proof ${svgIcon("ic-ext")}</a>` +
          `</div>` +
          `<div class="action-bar">` +
            `<button type="button" class="btn-primary" data-action="launch-rti">Draft ₹10 RTI</button>` +
            `<button type="button" class="btn-danger" data-action="launch-corruption">Bribe / Escalation Complaint</button>` +
            `<a class="btn-secondary" href="${safeHref(spec.portalUrl)}" target="_blank" rel="noopener" title="${esc(spec.portalName)}" aria-label="Official Portal: ${esc(spec.portalName)}">Official Portal${svgIcon("ic-ext")}</a>` +
            `<button type="button" class="btn-ghost" data-action="copy-link">${svgIcon("ic-link")}Copy Link</button>` +
          `</div>` +
        `</div>` +
      `</article>`
    );
  }

  function renderRuleCardHtml(r, isOpen) {
    const vi = verdictInfo(r.verdict);
    let alertTags = "";
    if (r.bribe_relevant) {
      alertTags += `<span class="meta-tag-alert">Anti-Corruption / Bribe Trap</span>`;
    }
    if (r.rti_life_liberty) {
      alertTags += `<span class="meta-tag-alert">48-Hr Life &amp; Liberty RTI</span>`;
    }
    return renderLedgerCard({
      domId: "card-" + r.id,
      bodyId: "card-body-" + r.id,
      dataAttrs: `data-rule-id="${esc(r.id)}"`,
      isOpen: isOpen,
      isBinding: true,
      verdictClass: vi.vClass,
      verdictBadge: vi.badge,
      placeTag: r.dept_label || r.dept || "",
      alertTagsHtml: alertTags,
      title: r.claim || "",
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
      proofCode: r.lean_decl || "",
      proofUrl: LEAN_RULES_PROOF_URL,
      portalName: r.escalation_portal_name || "Official Grievance Portal",
      portalUrl: r.escalation_portal_url || "https://pgportal.gov.in/"
    });
  }

  function renderMilCardHtml(c, slug, isOpen) {
    let alertTags = "";
    if (!c.isBinding) {
      alertTags += `<span class="meta-tag-advisory">Advisory Only</span>`;
    }
    if (c.hasProviso) {
      alertTags += `<span class="meta-tag-alert">Has an Exception</span>`;
    }
    if (c.hasNonObstante) {
      alertTags += `<span class="meta-tag-alert">Overrides Other Laws</span>`;
    }
    return renderLedgerCard({
      domId: "mil-card-" + c.rowIdx,
      bodyId: "mil-card-body-" + c.rowIdx,
      dataAttrs: `data-row-idx="${esc(c.rowIdx)}" data-slug="${esc(slug)}"`,
      isOpen: isOpen,
      isBinding: c.isBinding,
      verdictClass: c.verdictClass || "verdict-neutral",
      verdictBadge: c.verdictBadge || "LEGAL RULE",
      placeTag: c.placeTag || slug,
      alertTagsHtml: alertTags,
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
      proofCode: c.leanDecl || "",
      proofUrl: LEAN_MILLION_PROOF_URL,
      portalName: c.portalName || "Official Portal",
      portalUrl: c.portalUrl || "https://rtionline.gov.in/"
    });
  }

  // ==========================================================================
  // PANEL 1: 58 COMMON TRAPS — 100%-RECALL SYNONYM SEARCH
  // ==========================================================================
  function stemToken(t) {
    if (t.length >= 6 && t.endsWith("ing")) return t.slice(0, -3);
    if (t.length >= 5 && t.endsWith("ed")) return t.slice(0, -2);
    if (t.length >= 5 && t.endsWith("es")) return t.slice(0, -2);
    if (t.length >= 4 && t.endsWith("s") && !t.endsWith("ss")) return t.slice(0, -1);
    return t;
  }

  function searchRulesList(query, deptFilter, rulesList) {
    const source = Array.isArray(rulesList) ? rulesList : STATE.rules;
    const dept = deptFilter || "all";
    const q = String(query || "").trim().toLowerCase();
    const pool = dept === "all" ? source : source.filter(function (r) { return r.dept === dept; });
    if (!q) return pool;

    const rawTokens = q.split(/[^a-z0-9.\-\/]+/).filter(Boolean);
    let tokens = rawTokens.filter(function (t) { return !SEARCH_STOPWORDS.has(t); });
    if (!tokens.length) tokens = rawTokens;

    const qNoHyphen = q.replace(/-/g, " ");
    const scored = [];

    for (let i = 0; i < pool.length; i++) {
      const r = pool[i];
      const claim = (r.claim || "").toLowerCase();
      const kws = (r.keywords || []).join(" ").toLowerCase();
      const deptLbl = (r.dept_label || "").toLowerCase();
      const cite = (r.law_citation || "").toLowerCase();
      const body = ((r.statutory_rule || "") + " " + (r.sc_or_regulator_mandate || "")).toLowerCase();
      const full = `${claim} ${kws} ${deptLbl} ${cite} ${body}`;
      const fullNoHyphen = full.replace(/-/g, " ");

      let score = 0;
      let matchedTokens = 0;

      if (claim.includes(q) || claim.replace(/-/g, " ").includes(qNoHyphen)) score += 100;
      else if (kws.includes(q) || kws.replace(/-/g, " ").includes(qNoHyphen)) score += 80;
      else if (full.includes(q) || fullNoHyphen.includes(qNoHyphen)) score += 50;

      for (let ti = 0; ti < tokens.length; ti++) {
        const tok = tokens[ti];
        const cands = new Set([tok]);
        const st = stemToken(tok);
        if (st.length >= 3) cands.add(st);
        if (SEARCH_SYNONYMS[tok]) {
          const syns = SEARCH_SYNONYMS[tok];
          for (let si = 0; si < syns.length; si++) cands.add(syns[si]);
        }

        let bestTokScore = 0;
        cands.forEach(function (c) {
          const cNoHyphen = c.replace(/-/g, " ");
          let ts = 0;
          if (kws.includes(c) || kws.replace(/-/g, " ").includes(cNoHyphen)) ts = 25;
          else if (claim.includes(c) || claim.replace(/-/g, " ").includes(cNoHyphen)) ts = 20;
          else if (deptLbl.includes(c) || cite.includes(c)) ts = 12;
          else if (body.includes(c) || body.replace(/-/g, " ").includes(cNoHyphen)) ts = 8;
          if (ts > 0) {
            if (c === tok) ts += 4;
            if (ts > bestTokScore) bestTokScore = ts;
          }
        });

        if (bestTokScore > 0) {
          matchedTokens += 1;
          score += bestTokScore;
        }
      }

      if (matchedTokens > 0) {
        if (matchedTokens === tokens.length) score += 60;
        else score += Math.round((matchedTokens / tokens.length) * 30);
        scored.push({ rule: r, score: score, matchedTokens: matchedTokens });
      }
    }

    scored.sort(function (a, b) {
      return (b.matchedTokens - a.matchedTokens) || (b.score - a.score);
    });
    return scored.map(function (x) { return x.rule; });
  }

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
      return `<button type="button" class="dept-btn${isActive ? " active" : ""}" data-dept="${esc(key)}" aria-pressed="${isActive ? "true" : "false"}">${esc(label)} (${n})</button>`;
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
    updateDeptButtons();
    renderRules(false);
    if (!opts || !opts.skipHash) syncUrlHash();
  }

  function updateQuickTrapButtons(qLower) {
    const qtraps = $("quick-traps");
    if (!qtraps) return;
    const btns = qtraps.querySelectorAll("[data-quick-query]");
    for (let i = 0; i < btns.length; i++) {
      const qVal = (btns[i].getAttribute("data-quick-query") || "").toLowerCase();
      const isActive = Boolean(qLower) && qLower === qVal && STATE.activeDept === "all";
      btns[i].classList.toggle("active", isActive);
      btns[i].setAttribute("aria-pressed", isActive ? "true" : "false");
    }
  }

  function renderRules(autoExpandFirst) {
    const searchEl = $("search-input");
    const qRaw = searchEl ? searchEl.value.trim() : "";
    updateQuickTrapButtons(qRaw.toLowerCase());
    const filtered = searchRulesList(qRaw, STATE.activeDept, STATE.rules);

    if (autoExpandFirst && filtered.length > 0) {
      STATE.openCards.add(filtered[0].id);
    }

    const totalBinding = (STATE.manifest && STATE.manifest.total_binding) || 1162516;
    const countEl = $("results-count");
    if (countEl) {
      countEl.textContent = `Showing ${filtered.length} of ${STATE.rules.length} common trap guides (+ ${totalBinding.toLocaleString()} active rules in Tab 02)`;
    }

    const list = $("rules-list");
    if (!list) return;

    if (!filtered.length) {
      list.innerHTML =
        `<div class="empty-state">` +
          `<h3>No common trap guide matched &ldquo;${esc(qRaw)}&rdquo;.</h3>` +
          `<p>Search across all <strong>${totalBinding.toLocaleString()} active Indian laws</strong> in simple English (Central, Constitution, all 28 States, 8 UTs &amp; Regulators), or draft a custom ₹10 RTI.</p>` +
          `<div class="action-bar">` +
            `<button type="button" class="btn-primary" data-action="jump-million">Search All ${totalBinding.toLocaleString()} Laws${svgIcon("ic-arrow-r")}</button>` +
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
      const headBtn = cardEl.querySelector(".card-head");
      if (headBtn) headBtn.setAttribute("aria-expanded", isNowOpen ? "true" : "false");
      const lbl = cardEl.querySelector(".card-toggle-label");
      if (lbl) lbl.textContent = isNowOpen ? "Hide" : "Details";
    }
  }

  function jumpToMillionFromChecker() {
    const searchEl = $("search-input");
    const q = searchEl ? searchEl.value.trim() : "";
    const milSearch = $("mil-search");
    if (milSearch && q) milSearch.value = q;
    if (q && STATE.activeMilSlug === "constitution") {
      STATE.activeMilSlug = "central";
      const sel = $("mil-shard");
      if (sel) sel.value = "central";
      updateMilQuickButtons();
    }
    STATE.milPage = 1;
    STATE.milPinnedCard = null;
    STATE.milInitialized = true;
    switchMode("million", { skipQuery: true });
    dispatchMilQuery();
  }

  // ==========================================================================
  // PANEL 2: EVERY LAW IN INDIA (1,162,516+ VIA WEB WORKER)
  // ==========================================================================
  function initMillionControls() {
    if (!STATE.manifest) return;
    const shards = STATE.manifest.shards || [];
    const totalSections = shards.reduce(function (acc, s) {
      return acc + (s.sections || 0);
    }, 0);

    const elBinding = $("mil-stat-binding");
    const elJuris = $("mil-stat-juris");
    const elSections = $("mil-stat-sections");
    const elCnt = $("cnt-million");
    if (elBinding) elBinding.textContent = (STATE.manifest.total_binding || 0).toLocaleString();
    if (elJuris) elJuris.textContent = String(STATE.manifest.total_jurisdictions || shards.length);
    if (elSections) elSections.textContent = totalSections.toLocaleString();
    if (elCnt) elCnt.textContent = (STATE.manifest.total_binding || 1162516).toLocaleString();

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
      allOpt.textContent = "All Rule Types";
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

    updateMilQuickButtons();
  }

  function updateMilQuickButtons() {
    const qbar = $("mil-quick-bar");
    if (!qbar) return;
    const btns = qbar.querySelectorAll("[data-shard]");
    for (let i = 0; i < btns.length; i++) {
      const isActive = btns[i].getAttribute("data-shard") === STATE.activeMilSlug;
      btns[i].classList.toggle("active", isActive);
      btns[i].setAttribute("aria-pressed", isActive ? "true" : "false");
    }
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
        opt.textContent = `All Rule Types (${(kindCounts.all || 0).toLocaleString()})`;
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
    const btns = crossMatches.map(function (m) {
      return (
        `<button type="button" class="cross-hit-btn" data-cross-shard="${esc(m.slug)}">` +
        `${esc(m.label)} <span class="cross-hit-count">${(m.count || 0).toLocaleString()}</span>` +
        `</button>`
      );
    }).join("");
    bar.innerHTML = `<span class="cross-hits-label">Also matched in</span>${btns}`;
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
              `${svgIcon("ic-alert", "icon-svg")}` +
              `<div><strong>Background search worker could not start:</strong> ${esc((err && err.message) || "Please reload the page over HTTPS.")}</div>` +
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
    const advBanner = $("mil-advisory-banner");
    if (advBanner) advBanner.hidden = !(meta && meta.binding === false);

    if (!STATE.worker) {
      initSearchWorker();
    }

    const resultsEl = $("mil-results");
    if (!STATE.worker) {
      setMilStatus("Unavailable", "is-error");
      if (resultsEl) {
        resultsEl.innerHTML =
          `<div class="error-strip">` +
            `${svgIcon("ic-alert", "icon-svg")}` +
            `<div><strong>Offline search engine requires HTTPS or localhost.</strong> Open this site on GitHub Pages or via a local web server to search all 1,162,516+ rules.</div>` +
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
      resultsEl.innerHTML = renderSkeletonCards(3);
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
      // If user already searched before global index finished loading, backfill cross-hits!
      const milSearch = $("mil-search");
      const crossEl = $("mil-cross-hits");
      const q = milSearch ? milSearch.value.trim() : "";
      if (STATE.activeMode === "million" && q.length >= 2 && crossEl && crossEl.hidden && STATE.worker) {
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
        if (resultsEl) resultsEl.innerHTML = renderSkeletonCards(4);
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
            `${svgIcon("ic-alert", "icon-svg")}` +
            `<div>` +
              `<strong>Could not load rules for &ldquo;${esc(meta ? meta.label : STATE.activeMilSlug)}&rdquo;:</strong> ${esc(msg.message || "Network or decompression error.")}` +
              `<div class="action-bar"><button type="button" class="btn-secondary" data-action="retry-mil">Retry</button></div>` +
            `</div>` +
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
    for (let i = 0; i < items.length; i++) {
      STATE.milCurrentItems.set(items[i].rowIdx, items[i]);
    }

    setMilStatus(`${(msg.totalShard || 0).toLocaleString()} rules ready`, "is-ready");
    updateKindFacetCounts(msg.kindCounts);
    renderCrossHits(msg.crossMatches || []);

    const advBanner = $("mil-advisory-banner");
    if (advBanner) advBanner.hidden = !(meta && meta.binding === false);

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

    // Handle deep-linked row (#row=...)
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
          `<div class="action-bar">` +
            (slug !== "central"
              ? `<button type="button" class="btn-primary" data-action="jump-central">Search Central Laws (137,517 rules)</button>`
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
    STATE.milPage = 1;
    const sel = $("mil-shard");
    if (sel) sel.value = slug;
    updateMilQuickButtons();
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
      panel.scrollIntoView({ behavior: "smooth", block: "start" });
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
      const headBtn = cardEl.querySelector(".card-head");
      if (headBtn) headBtn.setAttribute("aria-expanded", isNowOpen ? "true" : "false");
      const lbl = cardEl.querySelector(".card-toggle-label");
      if (lbl) lbl.textContent = isNowOpen ? "Hide" : "Details";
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
    if (typeof requestAnimationFrame === "function") {
      requestAnimationFrame(function () {
        const el = $(id);
        if (el && typeof el.scrollIntoView === "function") {
          el.scrollIntoView({ behavior: "smooth", block: "center" });
        }
      });
    }
  }

  // ==========================================================================
  // PANEL 3: RTI ACT 2005 SECTION 6(1) & SECTION 19(1) BUILDER
  // ==========================================================================
  function buildRtiLetterText(params) {
    const j = params.jurisdiction || { name: "Central Government" };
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

    const qBlock = rawQs.map(function (q, i) {
      return `  ${i + 1}. ${q}`;
    }).join("\n");

    if (docMode === "s6") {
      return (
`APPLICATION FOR INFORMATION UNDER SECTION 6(1) OF THE RIGHT TO INFORMATION ACT, 2005
${urgent ? "*** URGENT: CONCERNING LIFE OR LIBERTY — 48-HOUR MANDATORY REPLY UNDER SECTION 7(1) PROVISO ***" : ""}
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
   - Fee: ${bpl ? "Exempted under Section 7(5) proviso (Below Poverty Line card holder; copy attached)." : "Rs. 10/- statutory application fee paid via Online RTI Portal / Indian Postal Order (IPO) / Demand Draft."}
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
    const jCode = $("rti-jurisdiction") ? $("rti-jurisdiction").value : "CENTRAL";
    const j = findJurisdiction(jCode);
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

    const banner = $("rti-portal-banner");
    if (banner) {
      banner.innerHTML =
        `<strong>Where to File (${esc(j.name)}):</strong> ` +
        `<a href="${safeHref(j.rti_portal)}" target="_blank" rel="noopener">${esc(j.rti_portal)} ${svgIcon("ic-ext")}</a><br>` +
        `<span>Citizen Service Law: ${esc(j.rtps)} &middot; Anti-Corruption: ${esc(j.acb)}</span>`;
    }

    const preview = $("rti-preview");
    if (preview) {
      preview.textContent = buildRtiLetterText({
        jurisdiction: j,
        authority: auth,
        name: name,
        phone: phone,
        address: addr,
        date: dt,
        ref: ref,
        officer: officer,
        urgent: urgent,
        bpl: bpl,
        questions: rawQs,
        selectedRule: selRule,
        docMode: STATE.rtiDocMode
      });
    }
  }

  function saveRtiDraft() {
    writeStorage(RTI_DRAFT_KEY, {
      template: $("rti-template") ? $("rti-template").value : "",
      jurisdiction: $("rti-jurisdiction") ? $("rti-jurisdiction").value : "CENTRAL",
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
        text: "Select a date to calculate your 7-day reporting deadline"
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
        text: "Select a valid calendar date to calculate your 7-day deadline"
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
        text: `7-Day Statutory Immunity Deadline: ${deadlineStr} (${daysLeft} day${daysLeft === 1 ? "" : "s"} remaining under PC Act s. 8(1) proviso)`
      };
    }
    return {
      valid: true,
      deadlineStr: deadlineStr,
      daysLeft: daysLeft,
      state: "expired",
      text: `7-Day s. 8(1) window ended on ${deadlineStr} — still report to ACB/Vigilance & consult an Advocate`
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
      pill.classList.remove("is-safe", "is-urgent", "is-expired");
      if (dl.state === "safe") pill.classList.add("is-safe");
      else if (dl.state === "urgent") pill.classList.add("is-urgent");
      else if (dl.state === "expired") pill.classList.add("is-expired");
    }

    const fm = getForumInfo(forum, j);
    const banner = $("cor-portal-banner");
    if (banner) {
      const portalHtml = /^https?:\/\//i.test(fm.portal)
        ? `<a href="${safeHref(fm.portal)}" target="_blank" rel="noopener">${esc(fm.portal)} ${svgIcon("ic-ext")}</a>`
        : esc(fm.portal);
      banner.innerHTML =
        `<strong>Escalation Channel (${esc(j.name)}):</strong> ${portalHtml} &middot; State Helpline: ${esc(j.acb)}`;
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

  function clearCorDraft() {
    removeStorage(COR_DRAFT_KEY);
    const today = getTodayLocalISO();
    STATE.customCorCitation = "";
    if ($("cor-rule")) $("cor-rule").value = "";
    if ($("cor-jurisdiction")) $("cor-jurisdiction").value = "CENTRAL";
    if ($("cor-forum")) $("cor-forum").value = "ACB";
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
  // PANEL 5: REPEALED & STRUCK-DOWN LAW CHECKER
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
      countEl.textContent = `Showing ${rows.length} of ${STATE.repealed.length} repealed & Supreme Court struck-down provisions`;
    }

    const tbody = $("rep-tbody");
    if (!tbody) return;

    if (!rows.length) {
      tbody.innerHTML =
        `<tr><td colspan="4">No repealed or struck-down provision matched &ldquo;${esc(q)}&rdquo;. Try searching e.g. <code>IPC 420</code>, <code>66A</code>, <code>CrPC 144</code>, or <code>Aadhaar 57</code>.</td></tr>`;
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
          `<td><strong>${esc(e.old_law)}</strong><span class="mono-sub">${esc(e.topic)}</span></td>` +
          `<td><span class="status-dead">${esc(statusText)}</span><span class="mono-sub">Since ${esc(e.effective_date)}</span></td>` +
          `<td><strong>${esc(e.successor)}</strong>${newDeclHtml}</td>` +
          `<td>${esc(e.note)}${oldDeclHtml}</td>` +
        `</tr>`
      );
    }).join("");
  }

  // ==========================================================================
  // URL HASH DEEP-LINKING & NAVIGATION
  // ==========================================================================
  function parseHashState(hashStr) {
    const raw = String(hashStr || "").replace(/^#/, "").trim();
    if (!raw) return { view: "checker" };

    if (PANELS.indexOf(raw) !== -1) {
      return { view: raw };
    }
    if (raw === "laws") {
      return { view: "million" };
    }

    const params = new URLSearchParams(raw);
    let view = params.get("view") || "checker";
    if (view === "laws") view = "million";
    if (PANELS.indexOf(view) === -1) view = "checker";

    const pageVal = parseInt(params.get("page") || "", 10);
    const rowRaw = params.get("row");
    const rowVal = rowRaw !== null && /^\d+$/.test(rowRaw) ? parseInt(rowRaw, 10) : null;

    return {
      view: view,
      q: params.get("q") || "",
      dept: params.get("dept") || "all",
      id: params.get("id") || "",
      place: params.get("place") || params.get("shard") || "",
      kind: params.get("kind") || "all",
      proviso: params.get("proviso") === "1" || params.get("proviso") === "true",
      override: params.get("override") === "1" || params.get("override") === "true",
      page: Number.isInteger(pageVal) && pageVal > 0 ? pageVal : 1,
      row: rowVal
    };
  }

  function buildHashString(stateObj) {
    const s = stateObj || {};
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

  function syncUrlHash() {
    if (STATE.suppressHashSync) return;
    if (typeof window === "undefined" || !window.history || typeof window.history.replaceState !== "function") return;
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

  function applyHashFromLocation() {
    if (typeof window === "undefined" || !window.location) return;
    const parsed = parseHashState(window.location.hash);
    STATE.suppressHashSync = true;
    try {
      if (parsed.view === "checker") {
        if ($("search-input")) $("search-input").value = parsed.q || "";
        const validDept = DEPT_ORDER.some(function (e) { return e[0] === parsed.dept; });
        STATE.activeDept = validDept ? parsed.dept : "all";
        updateDeptButtons();
        if (parsed.id && STATE.rulesById.has(parsed.id)) {
          STATE.openCards.add(parsed.id);
        }
        renderRules(false);
        switchMode("checker", { skipScroll: true, skipHash: true });
        if (parsed.id && STATE.rulesById.has(parsed.id)) {
          scrollToElementId("card-" + parsed.id);
        }
      } else if (parsed.view === "million") {
        if (parsed.place && getShardMeta(parsed.place)) {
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
        STATE.milInitialized = true;
        switchMode("million", { skipScroll: true, skipHash: true, skipQuery: true });
        dispatchMilQuery();
      } else if (parsed.view === "repealed") {
        if ($("rep-search")) $("rep-search").value = parsed.q || "";
        renderRepealed();
        switchMode("repealed", { skipScroll: true, skipHash: true });
      } else {
        switchMode(parsed.view, { skipScroll: true, skipHash: true });
      }
    } finally {
      STATE.suppressHashSync = false;
    }
  }

  function switchMode(mode, opts) {
    const target = PANELS.indexOf(mode) !== -1 ? mode : "checker";
    const options = opts || {};
    STATE.activeMode = target;

    for (let i = 0; i < PANELS.length; i++) {
      const m = PANELS[i];
      const isActive = m === target;
      const panelEl = $("panel-" + m);
      const tabEl = $("tab-" + m);
      if (panelEl) {
        panelEl.classList.toggle("active", isActive);
        panelEl.hidden = !isActive;
      }
      if (tabEl) {
        tabEl.classList.toggle("active", isActive);
        tabEl.setAttribute("aria-selected", isActive ? "true" : "false");
        tabEl.tabIndex = isActive ? 0 : -1;
      }
    }

    if (target === "million" && !options.skipQuery && !STATE.milInitialized) {
      STATE.milInitialized = true;
      dispatchMilQuery();
    }

    if (!options.skipHash) {
      syncUrlHash();
    }

    if (!options.skipScroll && typeof window !== "undefined" && typeof window.scrollTo === "function") {
      window.scrollTo({ top: 0, behavior: "smooth" });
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
      el.innerHTML = `${svgIcon("ic-alert")}Offline unavailable`;
      return;
    }

    const online = typeof navigator === "undefined" || navigator.onLine !== false;
    if (!online) {
      el.classList.add("is-offline");
      el.innerHTML = `${svgIcon("ic-shield")}Offline mode &middot; Cached laws`;
      return;
    }

    if (STATE.swReady) {
      el.classList.add("is-ready");
      el.innerHTML = `${svgIcon("ic-shield")}Offline ready`;
      return;
    }

    el.innerHTML = `${svgIcon("ic-shield")}Online`;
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

    // Brand home link
    const brandHome = $("brand-home");
    if (brandHome) {
      brandHome.addEventListener("click", function (e) {
        e.preventDefault();
        switchMode("checker");
      });
    }

    // Mode tabs (click + WAI-ARIA Left/Right/Home/End keyboard navigation)
    const modeTabs = document.querySelector(".mode-tabs");
    if (modeTabs) {
      modeTabs.addEventListener("click", function (e) {
        const tab = e.target && e.target.closest ? e.target.closest("[data-panel]") : null;
        if (!tab) return;
        switchMode(tab.getAttribute("data-panel"));
      });
      modeTabs.addEventListener("keydown", function (e) {
        const key = e.key;
        if (key !== "ArrowRight" && key !== "ArrowLeft" && key !== "Home" && key !== "End") return;
        const idx = PANELS.indexOf(STATE.activeMode);
        let nextIdx = idx;
        if (key === "ArrowRight") nextIdx = (idx + 1) % PANELS.length;
        else if (key === "ArrowLeft") nextIdx = (idx - 1 + PANELS.length) % PANELS.length;
        else if (key === "Home") nextIdx = 0;
        else if (key === "End") nextIdx = PANELS.length - 1;
        e.preventDefault();
        const nextMode = PANELS[nextIdx];
        switchMode(nextMode);
        const nextTab = $("tab-" + nextMode);
        if (nextTab && typeof nextTab.focus === "function") nextTab.focus();
      });
    }

    // Global keyboard shortcuts: /, 1-5, Esc
    document.addEventListener("keydown", function (e) {
      if (e.ctrlKey || e.metaKey || e.altKey) return;
      const target = e.target;

      if (e.key === "Escape") {
        if (target === $("search-input")) {
          if (target.value) {
            target.value = "";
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
        let searchEl = null;
        if (STATE.activeMode === "checker") searchEl = $("search-input");
        else if (STATE.activeMode === "million") searchEl = $("mil-search");
        else if (STATE.activeMode === "repealed") searchEl = $("rep-search");
        if (searchEl) {
          e.preventDefault();
          searchEl.focus();
          if (typeof searchEl.select === "function") searchEl.select();
        }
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
        renderRules(false);
        syncUrlHash();
      });
    }

    const clearSearchBtn = $("clear-search-btn");
    if (clearSearchBtn) {
      clearSearchBtn.addEventListener("click", function () {
        if (searchInput) searchInput.value = "";
        setDept("all");
      });
    }

    const quickTraps = $("quick-traps");
    if (quickTraps) {
      quickTraps.addEventListener("click", function (e) {
        const btn = e.target && e.target.closest ? e.target.closest("[data-quick-query]") : null;
        if (!btn) return;
        const q = btn.getAttribute("data-quick-query") || "";
        STATE.activeDept = "all";
        updateDeptButtons();
        if (searchInput) searchInput.value = q;
        renderRules(true);
        syncUrlHash();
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
        }, 120);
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
        selectMilShard(btn.getAttribute("data-shard"));
      });
    }

    const milTopicsBar = $("mil-topics-bar");
    if (milTopicsBar) {
      milTopicsBar.addEventListener("click", function (e) {
        const btn = e.target && e.target.closest ? e.target.closest("[data-topic-shard]") : null;
        if (!btn) return;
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

    // Panel 3: RTI Builder
    const rtiTemplate = $("rti-template");
    if (rtiTemplate) rtiTemplate.addEventListener("change", applyRtiTemplate);

    [
      "rti-jurisdiction", "rti-authority", "rti-name", "rti-phone",
      "rti-address", "rti-date", "rti-ref", "rti-officer", "rti-questions"
    ].forEach(function (id) {
      const el = $(id);
      if (el) {
        const handler = function () {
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
        if (STATE.dataLoaded) applyHashFromLocation();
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
  }

  function hydrateData(rulesData, repealedData, jurisdictionsData, manifestData) {
    STATE.rules = (rulesData && Array.isArray(rulesData.rules)) ? rulesData.rules : [];
    STATE.rulesById.clear();
    STATE.rules.forEach(function (r) { STATE.rulesById.set(r.id, r); });
    STATE.repealed = (repealedData && Array.isArray(repealedData.entries)) ? repealedData.entries : [];
    STATE.jurisdictions = Array.isArray(jurisdictionsData) ? jurisdictionsData : [];
    STATE.manifest = manifestData || { total_binding: 1162516, total_jurisdictions: 50, shards: [] };
    STATE.dataLoaded = true;

    const cntRules = $("cnt-rules");
    const cntRep = $("cnt-rep");
    if (cntRules) cntRules.textContent = String(STATE.rules.length);
    if (cntRep) cntRep.textContent = String(STATE.repealed.length);

    buildDeptBar();
    initMillionControls();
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
    if (list) list.innerHTML = renderSkeletonCards(3);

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
            `${svgIcon("ic-alert", "icon-svg")}` +
            `<div>` +
              `<strong>Could not load legal database:</strong> ${esc((err && err.message) || "Check your connection and retry.")}` +
              `<div class="action-bar"><button type="button" class="btn-primary" data-action="retry-boot">Retry Loading</button></div>` +
            `</div>` +
          `</div>`;
      }
    }
  }

  function boot() {
    if (STATE.booted) return;
    STATE.booted = true;
    bindEvents();
    updateOfflineStatus();
    registerServiceWorker();
    bootData();
  }

  if (typeof document !== "undefined" && document.getElementById) {
    if (document.readyState === "loading") {
      document.addEventListener("DOMContentLoaded", boot);
    } else if (document.getElementById("rules-list")) {
      boot();
    }
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = {
      WORKER_SCRIPT: WORKER_SCRIPT,
      MIL_PAGE_SIZE: MIL_PAGE_SIZE,
      PANELS: PANELS,
      DEPT_ORDER: DEPT_ORDER,
      MIL_KIND_ORDER: MIL_KIND_ORDER,
      MIL_KIND_LABELS: MIL_KIND_LABELS,
      SEARCH_STOPWORDS: SEARCH_STOPWORDS,
      SEARCH_SYNONYMS: SEARCH_SYNONYMS,
      STATE: STATE,
      esc: esc,
      safeHref: safeHref,
      svgIcon: svgIcon,
      getTodayLocalISO: getTodayLocalISO,
      computeManifestVersion: computeManifestVersion,
      formatRepealedStatus: formatRepealedStatus,
      verdictInfo: verdictInfo,
      stemToken: stemToken,
      searchRulesList: searchRulesList,
      calcPcActDeadline: calcPcActDeadline,
      buildRtiLetterText: buildRtiLetterText,
      buildCorruptionLetterText: buildCorruptionLetterText,
      parseHashState: parseHashState,
      buildHashString: buildHashString,
      renderLedgerCard: renderLedgerCard,
      renderRuleCardHtml: renderRuleCardHtml,
      renderMilCardHtml: renderMilCardHtml,
      hydrateData: hydrateData,
      onWorkerMessage: onWorkerMessage,
      switchMode: switchMode,
      bindEvents: bindEvents,
      boot: boot
    };
  }
})();
