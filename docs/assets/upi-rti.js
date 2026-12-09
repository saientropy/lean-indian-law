/* ============================================================================
 * Lean Indian Law — 1-Click UPI RTI Payment, Portal Sanitizer & ISO 18004 QR Engine
 * Zero-dependency UMD module: exposes window.IndianRtiUpi (browser) & module.exports (Node)
 *
 * Security & Honesty Guarantees:
 *   1. ZERO hardcoded government or personal UPI IDs (VPAs). Direct Authority UPI
 *      links and QR codes are generated ONLY for a user-supplied VPA verified from
 *      an official .gov.in / .nic.in circular or office noticeboard.
 *   2. Automatic Rs. 0 guard for BPL applicants (RTI Act s. 7(5) proviso),
 *      no-fee Section 19(1) First Appeals, and AP/TG village-level tiers.
 *   3. Strict rtionline.gov.in character whitelist and 3,000-char limit enforcement.
 *   4. Strict safeUpiHref() allowlist blocking javascript:/data:/http(s): injection.
 *   5. 100% offline, pure-JS ISO/IEC 18004 Byte-Mode QR encoder (Versions 1-14,
 *      ECC Level M, GF(256) Reed-Solomon, 8-mask penalty evaluation, crisp SVG).
 * ============================================================================ */
(function (root, factory) {
  "use strict";
  var api = factory();
  if (typeof module === "object" && module && module.exports) {
    module.exports = api;
  }
  if (typeof window !== "undefined") {
    window.IndianRtiUpi = api;
  } else if (root && typeof root === "object") {
    root.IndianRtiUpi = api;
  }
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  var EIPO_URL = "https://www.epostoffice.gov.in/";
  var CENTRAL_PORTAL_S6 = "https://rtionline.gov.in/request/request.php";
  var CENTRAL_PORTAL_S19 = "https://rtionline.gov.in/appeal/appeal.php";
  var PORTAL_MAX_CHARS = 3000;

  var UPI_SCHEMES = Object.freeze({
    generic: "upi://pay?",
    gpay: "tez://upi/pay?",
    phonepe: "phonepe://pay?",
    paytm: "paytmmp://pay?",
    bhim: "bhim://upi/pay?"
  });

  // Official rtionline.gov.in allowed character whitelist:
  // A-Z a-z 0-9 space newline and , . - _ ( ) / @ : & \ %
  var PORTAL_DISALLOWED_RE = /[^A-Za-z0-9 \n,.\-_()\/@:&\\%]/g;
  var PORTAL_DISALLOWED_U_RE = /[^A-Za-z0-9 \n,.\-_()\/@:&\\%]/gu;

  // Placeholder local-part strings rejected as non-real VPAs
  var DISALLOWED_VPA_LOCALS = Object.freeze({
    test: true,
    fake: true,
    demo: true,
    example: true,
    sample: true,
    yourvpa: true,
    upi: true,
    placeholder: true,
    dummy: true
  });

  // ==========================================================================
  // 1. EXACT 37-JURISDICTION STATUTORY RTI FEE TABLE
  //    Matches every `code` in docs/data/jurisdictions.json (Central + 28 States + 8 UTs)
  // ==========================================================================
  function makeFeeEntry(cfg) {
    return Object.freeze({
      code: cfg.code,
      name: cfg.name,
      tier: cfg.tier,
      fee: cfg.fee,
      appealFee: cfg.appealFee,
      slab: cfg.slab ? Object.freeze(cfg.slab.slice()) : null,
      portalUrl: cfg.portalUrl,
      portalUrlS6: cfg.centralPortal ? CENTRAL_PORTAL_S6 : cfg.portalUrl,
      portalUrlS19: cfg.centralPortal ? CENTRAL_PORTAL_S19 : cfg.portalUrl,
      centralPortal: Boolean(cfg.centralPortal),
      portalSupportsUpi: Boolean(cfg.portalSupportsUpi),
      onlinePay: Boolean(cfg.portalSupportsUpi),
      ipoCaveat: Boolean(cfg.ipoCaveat),
      feeRuleNote: cfg.feeRuleNote,
      appealRuleNote: cfg.appealRuleNote || "Section 19(1) First Appeal carries Rs. 0 statutory fee in this jurisdiction.",
      eipoUrl: EIPO_URL,
      eipoNote: cfg.eipoNote || (
        cfg.ipoCaveat
          ? "Prefer official State portal UPI, court fee stamp, treasury challan, or Demand Draft -- some State PIOs reject India Post IPO/e-IPO."
          : "For offline/postal filing, buy an India Post e-IPO or IPO payable to the Accounts Officer of the Public Authority."
      )
    });
  }

  var RAW_FEE_LIST = [
    // Central + 5 Central-portal UTs (RTI Rules, 2012; SBI ePay UPI)
    {
      code: "CENTRAL",
      name: "Central Government",
      tier: "Central",
      fee: 10,
      appealFee: 0,
      portalUrl: "https://rtionline.gov.in/",
      centralPortal: true,
      portalSupportsUpi: true,
      feeRuleNote: "RTI Rules, 2012 (Central) -- Rs. 10 via rtionline.gov.in (SBI ePay UPI / NetBanking / Card) or India Post e-IPO."
    },
    {
      code: "LA",
      name: "Ladakh",
      tier: "Union Territory",
      fee: 10,
      appealFee: 0,
      portalUrl: "https://rtionline.gov.in/",
      centralPortal: true,
      portalSupportsUpi: true,
      feeRuleNote: "RTI Rules, 2012 (UT Ladakh on Central RTI Portal) -- Rs. 10 via SBI ePay UPI or e-IPO."
    },
    {
      code: "CH",
      name: "Chandigarh",
      tier: "Union Territory",
      fee: 10,
      appealFee: 0,
      portalUrl: "https://rtionline.gov.in/",
      centralPortal: true,
      portalSupportsUpi: true,
      feeRuleNote: "RTI Rules, 2012 (UT Chandigarh on Central RTI Portal) -- Rs. 10 via SBI ePay UPI or e-IPO."
    },
    {
      code: "AN",
      name: "Andaman and Nicobar Islands",
      tier: "Union Territory",
      fee: 10,
      appealFee: 0,
      portalUrl: "https://rtionline.gov.in/",
      centralPortal: true,
      portalSupportsUpi: true,
      feeRuleNote: "RTI Rules, 2012 (UT A&N Islands on Central RTI Portal) -- Rs. 10 via SBI ePay UPI or e-IPO."
    },
    {
      code: "DN",
      name: "Dadra & Nagar Haveli and Daman & Diu",
      tier: "Union Territory",
      fee: 10,
      appealFee: 0,
      portalUrl: "https://rtionline.gov.in/",
      centralPortal: true,
      portalSupportsUpi: true,
      feeRuleNote: "RTI Rules, 2012 (UT DNHDD on Central RTI Portal) -- Rs. 10 via SBI ePay UPI or e-IPO."
    },
    {
      code: "LD",
      name: "Lakshadweep",
      tier: "Union Territory",
      fee: 10,
      appealFee: 0,
      portalUrl: "https://rtionline.gov.in/",
      centralPortal: true,
      portalSupportsUpi: true,
      feeRuleNote: "RTI Rules, 2012 (UT Lakshadweep on Central RTI Portal) -- Rs. 10 via SBI ePay UPI or e-IPO."
    },

    // Statutory Fee & Appeal Fee Exceptions (6)
    {
      code: "GJ",
      name: "Gujarat",
      tier: "State",
      fee: 20,
      appealFee: 0,
      portalUrl: "https://onlinerti.gujarat.gov.in/",
      portalSupportsUpi: true,
      feeRuleNote: "Gujarat RTI Rules, 2010 -- Statutory application fee is Rs. 20 (unlike Rs. 10 Central); pay via Gujarat Online RTI Portal UPI/e-payment or Non-Judicial Stamp / IPO."
    },
    {
      code: "AP",
      name: "Andhra Pradesh",
      tier: "State",
      fee: 10,
      appealFee: 0,
      slab: [0, 5, 10],
      portalUrl: "https://rtionline.ap.gov.in/",
      portalSupportsUpi: true,
      feeRuleNote: "AP RTI (Regulation of Fee & Cost) Rules -- Tiered fee: Rs. 0 Village, Rs. 5 Mandal, Rs. 10 District/State authority."
    },
    {
      code: "TG",
      name: "Telangana",
      tier: "State",
      fee: 10,
      appealFee: 0,
      slab: [0, 5, 10],
      portalUrl: "https://tsic.telangana.gov.in/",
      portalSupportsUpi: false,
      feeRuleNote: "Telangana RTI (Regulation of Fee & Cost) Rules -- Tiered fee: Rs. 0 Village, Rs. 5 Mandal, Rs. 10 District/State. File via MeeSeva, postal IPO/DD, or treasury challan."
    },
    {
      code: "MH",
      name: "Maharashtra",
      tier: "State",
      fee: 10,
      appealFee: 20,
      portalUrl: "https://rtionline.maharashtra.gov.in/",
      portalSupportsUpi: true,
      ipoCaveat: true,
      feeRuleNote: "Maharashtra RTI Rules -- Rs. 10 s. 6(1) fee via rtionline.maharashtra.gov.in UPI/GRAS or Rs. 10 court fee stamp.",
      appealRuleNote: "Maharashtra RTI Rules prescribe a statutory Rs. 20 fee for Section 19(1) First Appeals (BPL applicants remain Rs. 0 exempt)."
    },
    {
      code: "MP",
      name: "Madhya Pradesh",
      tier: "State",
      fee: 10,
      appealFee: 50,
      portalUrl: "https://rtionline.mp.gov.in/",
      portalSupportsUpi: true,
      feeRuleNote: "MP RTI (Fees & Cost) Rules -- Rs. 10 s. 6(1) application fee via rtionline.mp.gov.in UPI / MP Treasury / IPO.",
      appealRuleNote: "MP RTI (Fees & Cost) Rules prescribe a statutory Rs. 50 fee for Section 19(1) First Appeals (BPL applicants remain Rs. 0 exempt)."
    },
    {
      code: "CG",
      name: "Chhattisgarh",
      tier: "State",
      fee: 10,
      appealFee: 50,
      portalUrl: "https://rtionline.cg.gov.in/",
      portalSupportsUpi: true,
      feeRuleNote: "Chhattisgarh RTI (Fees & Cost) Rules -- Rs. 10 s. 6(1) fee via rtionline.cg.gov.in UPI / Treasury / IPO.",
      appealRuleNote: "Chhattisgarh RTI (Fees & Cost) Rules prescribe a statutory Rs. 50 fee for Section 19(1) First Appeals (BPL applicants remain Rs. 0 exempt)."
    },

    // State Online Portals with IPO Caveat (2)
    {
      code: "BR",
      name: "Bihar",
      tier: "State",
      fee: 10,
      appealFee: 0,
      portalUrl: "https://jaankari.bihar.gov.in/",
      portalSupportsUpi: true,
      ipoCaveat: true,
      feeRuleNote: "Bihar RTI Rules -- Rs. 10 via Jaankari portal online payment, treasury challan, or non-judicial stamp."
    },
    {
      code: "TN",
      name: "Tamil Nadu",
      tier: "State",
      fee: 10,
      appealFee: 0,
      portalUrl: "https://rtionline.tn.gov.in/",
      portalSupportsUpi: true,
      ipoCaveat: true,
      feeRuleNote: "Tamil Nadu RTI (Fees) Rules -- Rs. 10 via rtionline.tn.gov.in UPI/netbanking, court fee stamp, or treasury challan."
    },

    // State & UT Online Portals Rs. 10 s.6 / Rs. 0 s.19 (18)
    {
      code: "KA",
      name: "Karnataka",
      tier: "State",
      fee: 10,
      appealFee: 0,
      portalUrl: "https://rtionline.karnataka.gov.in/",
      portalSupportsUpi: true,
      feeRuleNote: "Karnataka RTI Rules -- Rs. 10 via rtionline.karnataka.gov.in UPI/e-payment or IPO/DD."
    },
    {
      code: "DL",
      name: "NCT of Delhi",
      tier: "Union Territory",
      fee: 10,
      appealFee: 0,
      portalUrl: "https://rtionline.delhi.gov.in/",
      portalSupportsUpi: true,
      feeRuleNote: "Delhi RTI Rules -- Rs. 10 via rtionline.delhi.gov.in UPI/e-payment or IPO/DD."
    },
    {
      code: "UP",
      name: "Uttar Pradesh",
      tier: "State",
      fee: 10,
      appealFee: 0,
      portalUrl: "https://rtionline.up.gov.in/",
      portalSupportsUpi: true,
      feeRuleNote: "UP RTI Rules, 2015 -- Rs. 10 via rtionline.up.gov.in UPI/Rajkosh or IPO/DD."
    },
    {
      code: "RJ",
      name: "Rajasthan",
      tier: "State",
      fee: 10,
      appealFee: 0,
      portalUrl: "https://rti.rajasthan.gov.in/",
      portalSupportsUpi: true,
      feeRuleNote: "Rajasthan RTI Rules -- Rs. 10 via SSO / rti.rajasthan.gov.in UPI/e-Mitra or IPO/DD."
    },
    {
      code: "KL",
      name: "Kerala",
      tier: "State",
      fee: 10,
      appealFee: 0,
      portalUrl: "https://rtionline.kerala.gov.in/",
      portalSupportsUpi: true,
      feeRuleNote: "Kerala RTI Rules -- Rs. 10 via rtionline.kerala.gov.in UPI/e-Treasury, court fee stamp, or IPO."
    },
    {
      code: "PB",
      name: "Punjab",
      tier: "State",
      fee: 10,
      appealFee: 0,
      portalUrl: "https://rtionline.punjab.gov.in/",
      portalSupportsUpi: true,
      feeRuleNote: "Punjab RTI Rules -- Rs. 10 via rtionline.punjab.gov.in UPI/e-payment or IPO/DD."
    },
    {
      code: "HR",
      name: "Haryana",
      tier: "State",
      fee: 10,
      appealFee: 0,
      portalUrl: "https://rtionline.haryana.gov.in/",
      portalSupportsUpi: true,
      feeRuleNote: "Haryana RTI Rules -- Rs. 10 via rtionline.haryana.gov.in UPI/e-GRAS or IPO/DD."
    },
    {
      code: "OR",
      name: "Odisha",
      tier: "State",
      fee: 10,
      appealFee: 0,
      portalUrl: "https://rtiodisha.gov.in/",
      portalSupportsUpi: true,
      feeRuleNote: "Odisha RTI Rules -- Rs. 10 via rtiodisha.gov.in UPI/e-Challan or IPO/DD."
    },
    {
      code: "JH",
      name: "Jharkhand",
      tier: "State",
      fee: 10,
      appealFee: 0,
      portalUrl: "https://rtionline.jharkhand.gov.in/",
      portalSupportsUpi: true,
      feeRuleNote: "Jharkhand RTI Rules -- Rs. 10 via rtionline.jharkhand.gov.in UPI/e-GRAS or IPO/DD."
    },
    {
      code: "AS",
      name: "Assam",
      tier: "State",
      fee: 10,
      appealFee: 0,
      portalUrl: "https://rtionline.assam.gov.in/",
      portalSupportsUpi: true,
      feeRuleNote: "Assam RTI Rules -- Rs. 10 via rtionline.assam.gov.in UPI/e-GRAS or IPO/DD."
    },
    {
      code: "UK",
      name: "Uttarakhand",
      tier: "State",
      fee: 10,
      appealFee: 0,
      portalUrl: "https://rtionline.uk.gov.in/",
      portalSupportsUpi: true,
      feeRuleNote: "Uttarakhand RTI Rules -- Rs. 10 via rtionline.uk.gov.in UPI/e-Challan or IPO/DD."
    },
    {
      code: "HP",
      name: "Himachal Pradesh",
      tier: "State",
      fee: 10,
      appealFee: 0,
      portalUrl: "https://rtionline.hp.gov.in/",
      portalSupportsUpi: true,
      feeRuleNote: "HP RTI Rules -- Rs. 10 via rtionline.hp.gov.in UPI/Himkosh or IPO/DD."
    },
    {
      code: "GA",
      name: "Goa",
      tier: "State",
      fee: 10,
      appealFee: 0,
      portalUrl: "https://rtionline.goa.gov.in/",
      portalSupportsUpi: true,
      feeRuleNote: "Goa RTI Rules -- Rs. 10 via rtionline.goa.gov.in UPI/e-Challan or IPO/DD."
    },
    {
      code: "JK",
      name: "Jammu and Kashmir",
      tier: "Union Territory",
      fee: 10,
      appealFee: 0,
      portalUrl: "https://rtionline.jk.gov.in/",
      portalSupportsUpi: true,
      feeRuleNote: "J&K RTI Rules (Central RTI Act 2005) -- Rs. 10 via rtionline.jk.gov.in UPI/e-payment or IPO/DD."
    },
    {
      code: "PY",
      name: "Puducherry",
      tier: "Union Territory",
      fee: 10,
      appealFee: 0,
      portalUrl: "https://rtionline.py.gov.in/",
      portalSupportsUpi: true,
      feeRuleNote: "Puducherry RTI Rules -- Rs. 10 via rtionline.py.gov.in UPI/e-payment or IPO/DD."
    },
    {
      code: "ML",
      name: "Meghalaya",
      tier: "State",
      fee: 10,
      appealFee: 0,
      portalUrl: "https://megrti.gov.in/",
      portalSupportsUpi: true,
      feeRuleNote: "Meghalaya RTI Rules -- Rs. 10 via megrti.gov.in online payment, treasury challan, or IPO."
    },
    {
      code: "MZ",
      name: "Mizoram",
      tier: "State",
      fee: 10,
      appealFee: 0,
      portalUrl: "https://rtionline.mizoram.gov.in/",
      portalSupportsUpi: true,
      feeRuleNote: "Mizoram RTI Rules -- Rs. 10 via rtionline.mizoram.gov.in online payment or IPO/DD."
    },
    {
      code: "TR",
      name: "Tripura",
      tier: "State",
      fee: 10,
      appealFee: 0,
      portalUrl: "https://rtionline.tripura.gov.in/",
      portalSupportsUpi: true,
      feeRuleNote: "Tripura RTI Rules -- Rs. 10 via rtionline.tripura.gov.in online payment or IPO/DD."
    },

    // Offline / Info-Portal States Rs. 10 s.6 / Rs. 0 s.19 (5)
    {
      code: "WB",
      name: "West Bengal",
      tier: "State",
      fee: 10,
      appealFee: 0,
      portalUrl: "https://wbic.gov.in/",
      portalSupportsUpi: false,
      feeRuleNote: "West Bengal RTI Rules -- Rs. 10 via court fee stamp, treasury challan (GRIPS), IPO/DD, or Direct Authority UPI if officially notified."
    },
    {
      code: "MN",
      name: "Manipur",
      tier: "State",
      fee: 10,
      appealFee: 0,
      portalUrl: "https://manipur.gov.in/",
      portalSupportsUpi: false,
      feeRuleNote: "Manipur RTI Rules -- Offline filing; pay Rs. 10 via treasury challan, IPO/e-IPO, DD, or Direct Authority UPI if officially notified."
    },
    {
      code: "NL",
      name: "Nagaland",
      tier: "State",
      fee: 10,
      appealFee: 0,
      portalUrl: "https://nagaland.gov.in/",
      portalSupportsUpi: false,
      feeRuleNote: "Nagaland RTI Rules -- Offline filing; pay Rs. 10 via treasury challan, IPO/e-IPO, DD, or Direct Authority UPI if officially notified."
    },
    {
      code: "SK",
      name: "Sikkim",
      tier: "State",
      fee: 10,
      appealFee: 0,
      portalUrl: "https://sikkim.gov.in/",
      portalSupportsUpi: false,
      feeRuleNote: "Sikkim RTI Rules -- Offline filing; pay Rs. 10 via bank receipt/treasury challan, IPO/e-IPO, DD, or Direct Authority UPI if officially notified."
    },
    {
      code: "AR",
      name: "Arunachal Pradesh",
      tier: "State",
      fee: 10,
      appealFee: 0,
      portalUrl: "https://arunachalpradesh.gov.in/",
      portalSupportsUpi: false,
      feeRuleNote: "Arunachal Pradesh RTI Rules -- Offline filing; pay Rs. 10 via treasury challan, IPO/e-IPO, DD, or Direct Authority UPI if officially notified."
    }
  ];

  var STATE_RTI_FEES = (function () {
    var map = {};
    for (var i = 0; i < RAW_FEE_LIST.length; i++) {
      var entry = makeFeeEntry(RAW_FEE_LIST[i]);
      map[entry.code] = entry;
    }
    return Object.freeze(map);
  })();

  function normalizeJurisCode(code) {
    if (typeof code !== "string") return "CENTRAL";
    var up = code.trim().toUpperCase();
    return Object.prototype.hasOwnProperty.call(STATE_RTI_FEES, up) ? up : "CENTRAL";
  }

  /**
   * Computes exact statutory RTI fee, exemptions, portal URL, and e-IPO guidance.
   * Priority:
   *   1. bpl === true                     -> Rs. 0 (BPL_EXEMPT, RTI Act s. 7(5) proviso)
   *   2. docMode === "s19" && appealFee=0 -> Rs. 0 (FIRST_APPEAL_FREE, s. 19(1))
   *   3. docMode === "s19" && appealFee>0 -> Rs. appealFee (MH Rs. 20, MP/CG Rs. 50)
   *   4. AP/TG s6 with tier === 0         -> Rs. 0 (VILLAGE_FREE)
   *   5. Otherwise                        -> Rs. (slab tier or statutory fee)
   */
  function getFeeInfo(jurisCode, options) {
    var opts = options && typeof options === "object" ? options : {};
    var code = normalizeJurisCode(jurisCode);
    var entry = STATE_RTI_FEES[code];
    var docMode = opts.docMode === "s19" ? "s19" : "s6";
    var bpl = Boolean(opts.bpl);
    var portalUrl = docMode === "s19" ? entry.portalUrlS19 : entry.portalUrlS6;

    var hasSlabs = Boolean(entry.slab && docMode === "s6");
    var activeTier = null;
    if (entry.slab) {
      var rawTier = opts.tier;
      var parsedTier = rawTier === undefined || rawTier === null || rawTier === "" ? 10 : Number(rawTier);
      if (parsedTier === 0 || parsedTier === 5 || parsedTier === 10) {
        activeTier = parsedTier;
      } else {
        activeTier = 10;
      }
    }

    var amount = entry.fee;
    var exempt = false;
    var exemptCode = null;
    var exemptReason = "";
    var feeRuleNote = entry.feeRuleNote;
    var eipoNote = entry.eipoNote;

    if (bpl) {
      amount = 0;
      exempt = true;
      exemptCode = "BPL_EXEMPT";
      exemptReason = "Exempt under Section 7(5) proviso of the RTI Act, 2005 (Below Poverty Line card holder; attach BPL proof).";
      feeRuleNote = "No fee payable (Rs. 0) -- BPL exemption overrides all Central and State RTI application and appeal fees.";
      eipoNote = "No e-IPO or payment required for BPL applicants (Rs. 0). Attach a copy of your valid BPL card/certificate.";
    } else if (docMode === "s19") {
      if (entry.appealFee === 0) {
        amount = 0;
        exempt = true;
        exemptCode = "FIRST_APPEAL_FREE";
        exemptReason = "No statutory fee is payable for a Section 19(1) First Appeal in " + entry.name + ".";
        feeRuleNote = entry.appealRuleNote;
        eipoNote = "No e-IPO or payment required -- Section 19(1) First Appeals are free (Rs. 0) in " + entry.name + ".";
      } else {
        amount = entry.appealFee;
        exempt = false;
        exemptCode = null;
        exemptReason = "";
        feeRuleNote = entry.appealRuleNote;
      }
    } else if (entry.slab) {
      amount = activeTier;
      if (activeTier === 0) {
        exempt = true;
        exemptCode = "VILLAGE_FREE";
        exemptReason = "Village-level Public Authority applications are exempt (Rs. 0) under " + entry.name + " RTI Rules.";
        feeRuleNote = entry.feeRuleNote;
        eipoNote = "No e-IPO or payment required for Village-level applications (Rs. 0) in " + entry.name + ".";
      } else {
        exempt = false;
        exemptCode = null;
        exemptReason = "";
        feeRuleNote = entry.feeRuleNote;
      }
    }

    return {
      code: entry.code,
      name: entry.name,
      tierType: entry.tier,
      docMode: docMode,
      amount: amount,
      displayAmount: "\u20B9" + amount,
      exempt: exempt,
      exemptCode: exemptCode,
      exemptReason: exemptReason,
      feeRuleNote: feeRuleNote,
      portalUrl: portalUrl,
      portalHomeUrl: entry.portalUrl,
      portalSupportsUpi: entry.portalSupportsUpi,
      onlinePay: entry.onlinePay,
      centralPortal: entry.centralPortal,
      hasSlabs: hasSlabs,
      slab: entry.slab,
      tier: activeTier,
      ipoCaveat: entry.ipoCaveat,
      eipoUrl: entry.eipoUrl,
      eipoNote: eipoNote
    };
  }

  /**
   * Alias matching 07-rti-upi-payment.md signature:
   * computeEffectiveRtiFee(code, docMode, bpl, tier) OR computeEffectiveRtiFee(code, optionsObj)
   */
  function computeEffectiveRtiFee(code, docModeOrOpts, bpl, tier) {
    if (docModeOrOpts && typeof docModeOrOpts === "object") {
      return getFeeInfo(code, docModeOrOpts);
    }
    return getFeeInfo(code, {
      docMode: docModeOrOpts,
      bpl: bpl,
      tier: tier
    });
  }

  // ==========================================================================
  // 2. STRICT rtionline.gov.in PORTAL TEXT SANITIZER (<= 3,000 CHARS)
  // ==========================================================================
  function truncateCleanly(str, limit) {
    if (str.length <= limit) return str;
    var slice = str.slice(0, limit);
    // Try to break cleanly on a newline or space within the last 120 chars
    var minCut = Math.max(0, limit - 120);
    var lastNl = slice.lastIndexOf("\n");
    if (lastNl >= minCut) {
      return slice.slice(0, lastNl).replace(/[ \n]+$/, "");
    }
    var lastSp = slice.lastIndexOf(" ");
    if (lastSp >= minCut) {
      return slice.slice(0, lastSp).replace(/[ \n]+$/, "");
    }
    return slice.replace(/[ \n]+$/, "");
  }

  /**
   * Sanitizes arbitrary RTI draft text into 100% rtionline.gov.in-accepted characters:
   * Allowed set: A-Z a-z 0-9 space newline and , . - _ ( ) / @ : & \ %
   *
   * @param {string} text
   * @param {number|{maxChars?: number, truncate?: boolean}} [maxCharsOrOpts=3000]
   */
  function sanitizeForRtiPortal(text, maxCharsOrOpts) {
    var limit = PORTAL_MAX_CHARS;
    var shouldTruncate = true;

    if (typeof maxCharsOrOpts === "number" && isFinite(maxCharsOrOpts) && maxCharsOrOpts > 0) {
      limit = Math.floor(maxCharsOrOpts);
    } else if (maxCharsOrOpts && typeof maxCharsOrOpts === "object") {
      if (typeof maxCharsOrOpts.maxChars === "number" && isFinite(maxCharsOrOpts.maxChars) && maxCharsOrOpts.maxChars > 0) {
        limit = Math.floor(maxCharsOrOpts.maxChars);
      }
      if (maxCharsOrOpts.truncate === false) {
        shouldTruncate = false;
      }
    }

    var raw = text == null ? "" : String(text);
    // Normalize CRLF/CR line endings before counting disallowed code points
    var lfRaw = raw.replace(/\r\n?/g, "\n");
    var disallowedMatches = lfRaw.match(PORTAL_DISALLOWED_U_RE);
    var removedCount = disallowedMatches ? disallowedMatches.length : 0;

    // Deterministic pre-normalization preserving legal meaning
    var cleaned = lfRaw
      // Tabs and Unicode spaces -> ASCII space
      .replace(/[\t\u00A0\u2000-\u200B\u202F\u205F\u3000]/g, " ")
      // Indian Rupee sign -> Rs.
      .replace(/\u20B9\s*/g, "Rs. ")
      // Section sign -> Sec.
      .replace(/\u00A7\s*/g, "Sec. ")
      // Em-dash, en-dash, figure dash, horizontal bar, minus -> hyphen
      .replace(/[\u2012\u2013\u2014\u2015\u2212]/g, "-")
      // Horizontal ellipsis -> ...
      .replace(/\u2026/g, "...")
      // Bullets -> hyphen
      .replace(/[\u2022\u2023\u25E6\u2043\u2219\u25AA\u25CF\u25CB]/g, "-")
      // Square & curly brackets -> parentheses
      .replace(/[\[{]/g, "(")
      .replace(/[\]}]/g, ")")
      // Semicolon -> comma
      .replace(/;/g, ",")
      // Question mark / exclamation -> period (collapse redundant periods)
      .replace(/[?!]+/g, ".")
      .replace(/\.{4,}/g, "...")
      // Smart & straight quotes, asterisks -> strip
      .replace(/[\u2018\u2019\u201A\u201B\u201C\u201D\u201E\u201F'"*]/g, "")
      // Final strict whitelist enforcement (guarantees ZERO disallowed chars remain)
      .replace(PORTAL_DISALLOWED_RE, "")
      // Tidy spacing around stripped lines without destroying 2-space list indentation
      .replace(/[ ]+\n/g, "\n")
      .replace(/\n{3,}/g, "\n\n")
      .replace(/^\n+|\n+$/g, "")
      .replace(/[ ]+$/, "");

    var fullLength = cleaned.length;
    var withinLimit = fullLength <= limit;
    var overBy = withinLimit ? 0 : fullLength - limit;
    var trimmed = !withinLimit && shouldTruncate;
    var finalText = trimmed ? truncateCleanly(cleaned, limit) : cleaned;

    return {
      text: finalText,
      fullText: cleaned,
      charCount: fullLength,
      length: fullLength,
      maxChars: limit,
      withinLimit: withinLimit,
      overBy: overBy,
      trimmed: trimmed,
      removedCount: removedCount
    };
  }

  /**
   * Builds a concise, body-only RTI payload tailored for rtionline.gov.in paste
   * (omits applicant address/contact block collected in separate portal fields,
   * uses dynamic jurisdiction fee, and passes through sanitizeForRtiPortal).
   */
  function buildPortalText(params) {
    var p = params && typeof params === "object" ? params : {};
    var code = p.jurisCode || (p.jurisdiction && p.jurisdiction.code) || "CENTRAL";
    var docMode = p.docMode === "s19" ? "s19" : "s6";
    var bpl = Boolean(p.bpl);
    var urgent = Boolean(p.urgent);
    var feeInfo = getFeeInfo(code, { bpl: bpl, docMode: docMode, tier: p.tier });

    var auth = String(p.authority || "Concerned Public Authority").trim();
    var dt = String(p.date || "").trim();
    var ref = String(p.ref || "").trim();
    var officer = String(p.officer || "").trim();
    var lawCite = p.selectedRule && p.selectedRule.law_citation ? String(p.selectedRule.law_citation).trim() : "";
    var rawQs = Array.isArray(p.questions) ? p.questions : [];
    var qLines = [];
    for (var i = 0; i < rawQs.length; i++) {
      var q = String(rawQs[i] || "").trim();
      if (q) qLines.push((qLines.length + 1) + ". " + q);
    }

    var lines = [];
    if (docMode === "s6") {
      lines.push("REQUEST FOR INFORMATION UNDER SECTION 6(1) OF THE RTI ACT, 2005");
      if (urgent) {
        lines.push("URGENT: CONCERNING LIFE OR LIBERTY - 48-HOUR MANDATORY REPLY UNDER SECTION 7(1) PROVISO");
      }
      lines.push("Public Authority: " + auth + " (" + feeInfo.name + ")");
      if (dt) lines.push("Date of Incident / Interaction: " + dt);
      if (ref) lines.push("Reference / Application / FIR / Vehicle No.: " + ref);
      if (officer) lines.push("Concerned Officer / Office: " + officer);
      if (lawCite) lines.push("Relevant Statutory Framework: " + lawCite);
      lines.push("");
      lines.push("Specific certified information / records sought under Section 2(f) & 2(j):");
      for (var j = 0; j < qLines.length; j++) {
        lines.push(qLines[j]);
      }
      lines.push("");
      lines.push(
        "Fee: " + (
          feeInfo.exempt
            ? "Rs. 0 (" + feeInfo.exemptReason + ")"
            : "Rs. " + feeInfo.amount + "/- statutory application fee (" + feeInfo.name + ")."
        )
      );
      lines.push("Under Section 6(2), no reason is required. Under Section 6(3), kindly transfer any unrelated part within 5 days.");
      lines.push(
        "Kindly furnish certified records within " + (
          urgent
            ? "48 hours under Section 7(1) proviso (life or liberty)"
            : "30 days under Section 7(1)"
        ) + ", failing which Section 7(6) (free supply) and Section 20(1) penalty (Rs. 250/day up to Rs. 25,000) apply. Please also state First Appellate Authority details under Section 7(8)(iii)."
      );
    } else {
      lines.push("FIRST APPEAL UNDER SECTION 19(1) OF THE RTI ACT, 2005");
      lines.push("Public Authority / CPIO: " + auth + " (" + feeInfo.name + ")");
      if (dt) lines.push("Date of Original RTI Application: " + dt);
      lines.push("Original RTI Registration No.: " + (ref || "INSERT RTI REGISTRATION NUMBER"));
      lines.push("");
      lines.push("Grounds of Appeal:");
      lines.push(
        "1. More than " + (urgent ? "48 hours (Section 7(1) proviso)" : "30 days (Section 7(1))") +
        " have elapsed without complete point-wise certified information, amounting to deemed refusal under Section 7(2)."
      );
      lines.push("2. Records sought fall strictly under Section 2(f) & 2(j) with no Section 8(1) exemption.");
      lines.push("3. Under Section 7(6), all requested certified copies must now be supplied free of charge.");
      lines.push(
        "4. Appeal Fee: " + (
          feeInfo.exempt
            ? "Rs. 0 (" + feeInfo.exemptReason + ")"
            : "Rs. " + feeInfo.amount + "/- statutory First Appeal fee (" + feeInfo.name + ")."
        )
      );
      lines.push("Relief Sought: Direct CPIO/SPIO to furnish complete certified copies free of cost within 7 days, grant hearing opportunity, and record delay under Section 20(1)-(2).");
    }

    return sanitizeForRtiPortal(lines.join("\n"), PORTAL_MAX_CHARS);
  }

  // ==========================================================================
  // 3. STRICT ZERO-HARDCODED-VPA DIRECT AUTHORITY UPI BUILDER & XSS GUARD
  // ==========================================================================
  var VPA_STRICT_RE = /^[a-zA-Z0-9.\-_]{2,256}@[a-zA-Z]{2,64}$/;
  var VPA_LOCAL_EDGE_RE = /^[a-zA-Z0-9](?:[a-zA-Z0-9._-]{0,62})[a-zA-Z0-9]$/;
  var SAFE_UPI_PREFIX_RE = /^(?:(?:upi|phonepe|paytmmp):\/\/pay\?|(?:tez|bhim):\/\/upi\/pay\?)/;
  var SAFE_UPI_QUERY_RE = /^[A-Za-z0-9._~%&+=:@\-\/]+$/;

  function validateVpaDetailed(rawVpa) {
    if (typeof rawVpa !== "string") {
      return { valid: false, vpa: "", error: "Enter an official UPI ID published by the Public Authority." };
    }
    var trimmed = rawVpa.trim();
    if (!trimmed) {
      return { valid: false, vpa: "", error: "Enter an official UPI ID published by the Public Authority." };
    }
    if (trimmed.length > 100 || !VPA_STRICT_RE.test(trimmed)) {
      return { valid: false, vpa: "", error: "Invalid UPI ID format. Expected official handle such as pio.office@sbi." };
    }
    var atIdx = trimmed.indexOf("@");
    var local = trimmed.slice(0, atIdx);
    var handle = trimmed.slice(atIdx + 1);
    if (!VPA_LOCAL_EDGE_RE.test(local) || local.indexOf("..") !== -1) {
      return { valid: false, vpa: "", error: "Invalid UPI ID: username must start and end with a letter or digit with no consecutive dots." };
    }
    if (handle.length < 2 || handle.length > 25) {
      return { valid: false, vpa: "", error: "Invalid UPI bank/PSP handle after @." };
    }
    var lowerLocal = local.toLowerCase();
    if (Object.prototype.hasOwnProperty.call(DISALLOWED_VPA_LOCALS, lowerLocal)) {
      return { valid: false, vpa: "", error: "Placeholder UPI ID rejected. Enter ONLY an official authority VPA from a .gov.in/.nic.in notice." };
    }
    return {
      valid: true,
      vpa: trimmed.toLowerCase(),
      error: ""
    };
  }

  function validateVpa(vpa) {
    return validateVpaDetailed(vpa).valid;
  }

  /**
   * Strict UPI URI allowlist guard (XSS & protocol-injection defense).
   * Permits ONLY:
   *   upi://pay?...
   *   tez://upi/pay?...
   *   phonepe://pay?...
   *   paytmmp://pay?...
   *   bhim://upi/pay?...
   * Returns exact validated URI string if safe, or "" if rejected.
   */
  function safeUpiHref(uri) {
    if (typeof uri !== "string") return "";
    var raw = uri.trim();
    if (!raw || raw.length > 512) return "";
    // Reject any control chars, whitespace, HTML/quote/script chars
    if (/[\x00-\x20\x7f<>"'`\\]/.test(raw)) return "";

    var prefixMatch = raw.match(SAFE_UPI_PREFIX_RE);
    if (!prefixMatch) return "";

    var query = raw.slice(prefixMatch[0].length);
    if (!query || !SAFE_UPI_QUERY_RE.test(query)) return "";

    // Verify `pa=` exists and decodes to a valid non-placeholder VPA
    var parts = query.split("&");
    var paValid = false;
    for (var i = 0; i < parts.length; i++) {
      var eq = parts[i].indexOf("=");
      if (eq <= 0) return "";
      var key = parts[i].slice(0, eq);
      var val = parts[i].slice(eq + 1);
      if (!/^[a-zA-Z]{2,8}$/.test(key)) return "";
      if (key === "pa") {
        var decodedPa;
        try {
          decodedPa = decodeURIComponent(val);
        } catch (e) {
          return "";
        }
        if (!validateVpa(decodedPa)) return "";
        paValid = true;
      }
    }
    return paValid ? raw : "";
  }

  function sanitizeNpciField(val, maxLen, fallback) {
    var s = String(val == null ? "" : val)
      .replace(/[\r\n\t]+/g, " ")
      .replace(/[^A-Za-z0-9 .,\-_\/()]/g, " ")
      .replace(/\s+/g, " ")
      .trim();
    if (!s) s = fallback || "";
    if (s.length > maxLen) {
      s = s.slice(0, maxLen).trim();
    }
    return s;
  }

  function encodeUpiParam(s) {
    return encodeURIComponent(String(s == null ? "" : s)).replace(/[!'()*]/g, function (c) {
      return "%" + c.charCodeAt(0).toString(16).toUpperCase();
    });
  }

  function buildUpiQuery(params) {
    var p = params && typeof params === "object" ? params : {};
    var vpaCheck = validateVpaDetailed(p.vpa);
    if (!vpaCheck.valid) {
      return { valid: false, error: vpaCheck.error, query: "", vpa: "", amountStr: "" };
    }

    var amt = Number(p.amount);
    if (!isFinite(amt)) {
      return { valid: false, error: "Statutory fee amount must be a valid number.", query: "", vpa: "", amountStr: "" };
    }
    if (amt <= 0) {
      return {
        valid: false,
        error: "No payment required (Rs. 0). Statutory fee is exempt -- do not initiate a UPI transfer.",
        query: "",
        vpa: "",
        amountStr: ""
      };
    }
    if (amt > 100000) {
      return { valid: false, error: "Amount exceeds NPCI UPI limit (Rs. 1,00,000).", query: "", vpa: "", amountStr: "" };
    }

    var amountStr = amt.toFixed(2);
    var payeeRaw = p.payeeName !== undefined ? p.payeeName : p.payee;
    var pn = sanitizeNpciField(payeeRaw, 50, "Accounts Officer");
    var tn = sanitizeNpciField(p.note, 50, "RTI Act 2005 Statutory Fee");

    // NPCI UPI Linking Spec: literal @ in pa (already strictly validated), %20 (never +) and RFC 3986 encoding in pn & tn
    var paEncoded = encodeUpiParam(vpaCheck.vpa).replace(/%40/g, "@");
    var query =
      "pa=" + paEncoded +
      "&pn=" + encodeUpiParam(pn) +
      "&am=" + encodeUpiParam(amountStr) +
      "&cu=INR" +
      "&tn=" + encodeUpiParam(tn);

    return {
      valid: true,
      error: "",
      query: query,
      vpa: vpaCheck.vpa,
      payeeName: pn,
      amountStr: amountStr,
      note: tn
    };
  }

  /**
   * Builds a single validated UPI URI for a given scheme prefix.
   * Returns "" if invalid.
   */
  function buildUpiUri(prefix, params) {
    var scheme = typeof prefix === "string" && prefix ? prefix : UPI_SCHEMES.generic;
    var built = buildUpiQuery(params);
    if (!built.valid) return "";
    return safeUpiHref(scheme + built.query);
  }

  /**
   * Builds validated universal + 4 Indian UPI app deep links with NPCI parameters.
   */
  function buildUpiLinks(params) {
    var emptyApps = { generic: "", gpay: "", phonepe: "", paytm: "", bhim: "" };
    var built = buildUpiQuery(params);
    if (!built.valid) {
      return {
        valid: false,
        error: built.error,
        upiUri: "",
        apps: emptyApps
      };
    }

    var apps = {
      generic: safeUpiHref(UPI_SCHEMES.generic + built.query),
      gpay: safeUpiHref(UPI_SCHEMES.gpay + built.query),
      phonepe: safeUpiHref(UPI_SCHEMES.phonepe + built.query),
      paytm: safeUpiHref(UPI_SCHEMES.paytm + built.query),
      bhim: safeUpiHref(UPI_SCHEMES.bhim + built.query)
    };

    if (!apps.generic || !apps.gpay || !apps.phonepe || !apps.paytm || !apps.bhim) {
      return {
        valid: false,
        error: "Constructed UPI URI failed strict safety validation.",
        upiUri: "",
        apps: emptyApps
      };
    }

    return {
      valid: true,
      error: "",
      upiUri: apps.generic,
      vpa: built.vpa,
      amount: built.amountStr,
      currency: "INR",
      payeeName: built.payeeName,
      note: built.note,
      apps: apps
    };
  }

  // ==========================================================================
  // 4. PURE-JS ISO/IEC 18004 QR CODE ENGINE (VERSIONS 1-14, ECC LEVEL M)
  //    GF(256) Reed-Solomon, BCH(15,5) Format Info, BCH(18,6) Version Info,
  //    All 8 Mask Patterns + Full ISO Penalty Scoring, Crisp Single-Path SVG
  // ==========================================================================

  // Galois Field GF(256) tables with primitive polynomial 0x11D (x^8 + x^4 + x^3 + x^2 + 1)
  var GF_EXP = new Uint8Array(512);
  var GF_LOG = new Uint8Array(256);
  (function initGaloisField() {
    var x = 1;
    for (var i = 0; i < 255; i++) {
      GF_EXP[i] = x;
      GF_LOG[x] = i;
      x <<= 1;
      if (x & 0x100) {
        x ^= 0x11D;
      }
    }
    for (var j = 255; j < 512; j++) {
      GF_EXP[j] = GF_EXP[j - 255];
    }
  })();

  function gfMul(a, b) {
    if (a === 0 || b === 0) return 0;
    return GF_EXP[GF_LOG[a] + GF_LOG[b]];
  }

  var RS_GEN_CACHE = {};
  function getRsGeneratorPoly(ecCount) {
    if (RS_GEN_CACHE[ecCount]) return RS_GEN_CACHE[ecCount];
    var poly = new Uint8Array([1]);
    for (var i = 0; i < ecCount; i++) {
      var next = new Uint8Array(poly.length + 1);
      var root = GF_EXP[i];
      for (var j = 0; j < poly.length; j++) {
        next[j] ^= poly[j];
        next[j + 1] ^= gfMul(poly[j], root);
      }
      poly = next;
    }
    RS_GEN_CACHE[ecCount] = poly;
    return poly;
  }

  function rsComputeRemainder(data, ecCount) {
    var gen = getRsGeneratorPoly(ecCount);
    var rem = new Uint8Array(ecCount);
    for (var i = 0; i < data.length; i++) {
      var factor = data[i] ^ rem[0];
      for (var j = 0; j < ecCount - 1; j++) {
        rem[j] = rem[j + 1];
      }
      rem[ecCount - 1] = 0;
      if (factor !== 0) {
        for (var k = 0; k < ecCount; k++) {
          rem[k] ^= gfMul(gen[k + 1], factor);
        }
      }
    }
    return rem;
  }

  // ISO/IEC 18004 Table 9 (Error Correction Level M) + Table E.1 (Alignment Coordinates)
  // [version, totalDataCW, ecPerBlock, g1Blocks, g1DataCW, g2Blocks, g2DataCW, alignCoords]
  var QR_M_SPECS = [
    null, // 1-indexed
    [1,  16,  10, 1, 16, 0,  0, []],
    [2,  28,  16, 1, 28, 0,  0, [6, 18]],
    [3,  44,  26, 1, 44, 0,  0, [6, 22]],
    [4,  64,  18, 2, 32, 0,  0, [6, 26]],
    [5,  86,  24, 2, 43, 0,  0, [6, 30]],
    [6,  108, 16, 4, 27, 0,  0, [6, 34]],
    [7,  124, 18, 4, 31, 0,  0, [6, 22, 38]],
    [8,  154, 22, 2, 38, 2, 39, [6, 24, 42]],
    [9,  182, 22, 3, 36, 2, 37, [6, 26, 46]],
    [10, 216, 26, 4, 43, 1, 44, [6, 28, 50]],
    [11, 254, 30, 1, 50, 4, 51, [6, 30, 54]],
    [12, 290, 22, 6, 36, 2, 37, [6, 32, 58]],
    [13, 334, 22, 8, 37, 1, 38, [6, 34, 62]],
    [14, 365, 24, 4, 40, 5, 41, [6, 26, 46, 66]]
  ];

  function stringToUtf8Bytes(str) {
    var out = [];
    for (var i = 0; i < str.length; i++) {
      var c = str.charCodeAt(i);
      if (c < 0x80) {
        out.push(c);
      } else if (c < 0x800) {
        out.push(0xC0 | (c >> 6), 0x80 | (c & 0x3F));
      } else if (c >= 0xD800 && c <= 0xDBFF && i + 1 < str.length) {
        var c2 = str.charCodeAt(i + 1);
        if (c2 >= 0xDC00 && c2 <= 0xDFFF) {
          i++;
          var cp = 0x10000 + ((c - 0xD800) << 10) + (c2 - 0xDC00);
          out.push(
            0xF0 | (cp >> 18),
            0x80 | ((cp >> 12) & 0x3F),
            0x80 | ((cp >> 6) & 0x3F),
            0x80 | (cp & 0x3F)
          );
        } else {
          out.push(0xEF, 0xBF, 0xBD);
        }
      } else {
        out.push(0xE0 | (c >> 12), 0x80 | ((c >> 6) & 0x3F), 0x80 | (c & 0x3F));
      }
    }
    return new Uint8Array(out);
  }

  function selectQrVersionM(byteLen) {
    for (var v = 1; v < QR_M_SPECS.length; v++) {
      var totalDataCW = QR_M_SPECS[v][1];
      var countBits = v <= 9 ? 8 : 16;
      var capacityBytes = Math.floor((totalDataCW * 8 - 4 - countBits) / 8);
      if (byteLen <= capacityBytes) {
        return v;
      }
    }
    throw new Error("QR payload exceeds Version 14-M capacity (max 362 UTF-8 bytes; got " + byteLen + ").");
  }

  function buildQrCodewords(bytes, version) {
    var spec = QR_M_SPECS[version];
    var totalDataCW = spec[1];
    var ecPerBlock = spec[2];
    var g1Blocks = spec[3];
    var g1DataCW = spec[4];
    var g2Blocks = spec[5];
    var g2DataCW = spec[6];

    // Bit buffer -> data codewords
    var bits = [];
    function pushBits(val, len) {
      for (var i = len - 1; i >= 0; i--) {
        bits.push((val >> i) & 1);
      }
    }

    // Byte mode indicator (0100) + character count indicator (8 bits V1-9, 16 bits V10-14)
    pushBits(0x4, 4);
    pushBits(bytes.length, version <= 9 ? 8 : 16);
    for (var i = 0; i < bytes.length; i++) {
      pushBits(bytes[i], 8);
    }

    // Terminator (up to 4 zero bits)
    var totalDataBits = totalDataCW * 8;
    var termLen = Math.min(4, totalDataBits - bits.length);
    for (var t = 0; t < termLen; t++) bits.push(0);

    // Byte-align with zero bits
    while (bits.length % 8 !== 0) bits.push(0);

    // Pack into data codewords and pad with 0xEC / 0x11
    var dataCW = new Uint8Array(totalDataCW);
    var idx = 0;
    for (var b = 0; b < bits.length; b += 8) {
      dataCW[idx++] =
        (bits[b] << 7) | (bits[b + 1] << 6) | (bits[b + 2] << 5) | (bits[b + 3] << 4) |
        (bits[b + 4] << 3) | (bits[b + 5] << 2) | (bits[b + 6] << 1) | bits[b + 7];
    }
    var padToggle = 0;
    while (idx < totalDataCW) {
      dataCW[idx++] = padToggle === 0 ? 0xEC : 0x11;
      padToggle ^= 1;
    }

    // Split into Group 1 & Group 2 blocks and compute Reed-Solomon EC codewords
    var dataBlocks = [];
    var ecBlocks = [];
    var offset = 0;
    for (var g1 = 0; g1 < g1Blocks; g1++) {
      var blk1 = dataCW.subarray(offset, offset + g1DataCW);
      offset += g1DataCW;
      dataBlocks.push(blk1);
      ecBlocks.push(rsComputeRemainder(blk1, ecPerBlock));
    }
    for (var g2 = 0; g2 < g2Blocks; g2++) {
      var blk2 = dataCW.subarray(offset, offset + g2DataCW);
      offset += g2DataCW;
      dataBlocks.push(blk2);
      ecBlocks.push(rsComputeRemainder(blk2, ecPerBlock));
    }

    // Interleave data codewords, then EC codewords
    var maxDataLen = Math.max(g1DataCW, g2DataCW);
    var totalBlocks = dataBlocks.length;
    var result = new Uint8Array(totalDataCW + totalBlocks * ecPerBlock);
    var outIdx = 0;
    for (var col = 0; col < maxDataLen; col++) {
      for (var bi = 0; bi < totalBlocks; bi++) {
        if (col < dataBlocks[bi].length) {
          result[outIdx++] = dataBlocks[bi][col];
        }
      }
    }
    for (var ecol = 0; ecol < ecPerBlock; ecol++) {
      for (var bj = 0; bj < totalBlocks; bj++) {
        result[outIdx++] = ecBlocks[bj][ecol];
      }
    }
    return result;
  }

  function computeFormatBitsM(maskPattern) {
    // ECC Level M indicator = 00 (binary), mask = 3 bits
    var data5 = (0x0 << 3) | (maskPattern & 0x7);
    var rem = data5 << 10;
    for (var i = 14; i >= 10; i--) {
      if ((rem >> i) & 1) {
        rem ^= 0x537 << (i - 10);
      }
    }
    // XOR with ISO/IEC 18004 format mask 101010000010010 (0x5412)
    return (((data5 << 10) | rem) ^ 0x5412) & 0x7FFF;
  }

  function computeVersionBits(version) {
    var rem = version << 12;
    for (var i = 17; i >= 12; i--) {
      if ((rem >> i) & 1) {
        rem ^= 0x1F25 << (i - 12);
      }
    }
    return ((version << 12) | rem) & 0x3FFFF;
  }

  function maskCondition(maskPattern, r, c) {
    switch (maskPattern) {
      case 0: return ((r + c) % 2) === 0;
      case 1: return (r % 2) === 0;
      case 2: return (c % 3) === 0;
      case 3: return ((r + c) % 3) === 0;
      case 4: return ((Math.floor(r / 2) + Math.floor(c / 3)) % 2) === 0;
      case 5: return (((r * c) % 2) + ((r * c) % 3)) === 0;
      case 6: return ((((r * c) % 2) + ((r * c) % 3)) % 2) === 0;
      case 7: return ((((r + c) % 2) + ((r * c) % 3)) % 2) === 0;
      default: return false;
    }
  }

  function writeFormatInfo(modules, size, formatBits) {
    // Copy 1 (around top-left finder): bits 14..0
    var tlRow8Cols = [0, 1, 2, 3, 4, 5, 7, 8];
    for (var i = 0; i < 8; i++) {
      modules[8 * size + tlRow8Cols[i]] = (formatBits >> (14 - i)) & 1;
    }
    var tlCol8Rows = [7, 5, 4, 3, 2, 1, 0];
    for (var j = 0; j < 7; j++) {
      modules[tlCol8Rows[j] * size + 8] = (formatBits >> (6 - j)) & 1;
    }

    // Copy 2 (bottom-left col 8: bits 14..8; top-right row 8: bits 7..0)
    for (var k = 0; k < 7; k++) {
      modules[(size - 1 - k) * size + 8] = (formatBits >> (14 - k)) & 1;
    }
    for (var m = 0; m < 8; m++) {
      modules[8 * size + (size - 8 + m)] = (formatBits >> (7 - m)) & 1;
    }
  }

  function evaluatePenalty(modules, size) {
    var penalty = 0;
    var r, c;

    // Rule 1: 5+ consecutive same-color modules in rows & columns
    for (r = 0; r < size; r++) {
      var rowRunColor = modules[r * size];
      var rowRunLen = 1;
      for (c = 1; c < size; c++) {
        var rv = modules[r * size + c];
        if (rv === rowRunColor) {
          rowRunLen++;
        } else {
          if (rowRunLen >= 5) penalty += 3 + (rowRunLen - 5);
          rowRunColor = rv;
          rowRunLen = 1;
        }
      }
      if (rowRunLen >= 5) penalty += 3 + (rowRunLen - 5);
    }

    for (c = 0; c < size; c++) {
      var colRunColor = modules[c];
      var colRunLen = 1;
      for (r = 1; r < size; r++) {
        var cv = modules[r * size + c];
        if (cv === colRunColor) {
          colRunLen++;
        } else {
          if (colRunLen >= 5) penalty += 3 + (colRunLen - 5);
          colRunColor = cv;
          colRunLen = 1;
        }
      }
      if (colRunLen >= 5) penalty += 3 + (colRunLen - 5);
    }

    // Rule 2: 2x2 blocks of same color (+3 each)
    for (r = 0; r < size - 1; r++) {
      var rowOff = r * size;
      var nextOff = (r + 1) * size;
      for (c = 0; c < size - 1; c++) {
        var v = modules[rowOff + c];
        if (v === modules[rowOff + c + 1] && v === modules[nextOff + c] && v === modules[nextOff + c + 1]) {
          penalty += 3;
        }
      }
    }

    // Rule 3: Finder-like 1:1:3:1:1 patterns flanked by 4 light modules (+40 each)
    for (r = 0; r < size; r++) {
      var ro = r * size;
      for (c = 0; c <= size - 11; c++) {
        if (
          (modules[ro + c] === 1 && modules[ro + c + 1] === 0 && modules[ro + c + 2] === 1 &&
           modules[ro + c + 3] === 1 && modules[ro + c + 4] === 1 && modules[ro + c + 5] === 0 &&
           modules[ro + c + 6] === 1 && modules[ro + c + 7] === 0 && modules[ro + c + 8] === 0 &&
           modules[ro + c + 9] === 0 && modules[ro + c + 10] === 0) ||
          (modules[ro + c] === 0 && modules[ro + c + 1] === 0 && modules[ro + c + 2] === 0 &&
           modules[ro + c + 3] === 0 && modules[ro + c + 4] === 1 && modules[ro + c + 5] === 0 &&
           modules[ro + c + 6] === 1 && modules[ro + c + 7] === 1 && modules[ro + c + 8] === 1 &&
           modules[ro + c + 9] === 0 && modules[ro + c + 10] === 1)
        ) {
          penalty += 40;
        }
      }
    }

    for (c = 0; c < size; c++) {
      for (r = 0; r <= size - 11; r++) {
        if (
          (modules[r * size + c] === 1 && modules[(r + 1) * size + c] === 0 && modules[(r + 2) * size + c] === 1 &&
           modules[(r + 3) * size + c] === 1 && modules[(r + 4) * size + c] === 1 && modules[(r + 5) * size + c] === 0 &&
           modules[(r + 6) * size + c] === 1 && modules[(r + 7) * size + c] === 0 && modules[(r + 8) * size + c] === 0 &&
           modules[(r + 9) * size + c] === 0 && modules[(r + 10) * size + c] === 0) ||
          (modules[r * size + c] === 0 && modules[(r + 1) * size + c] === 0 && modules[(r + 2) * size + c] === 0 &&
           modules[(r + 3) * size + c] === 0 && modules[(r + 4) * size + c] === 1 && modules[(r + 5) * size + c] === 0 &&
           modules[(r + 6) * size + c] === 1 && modules[(r + 7) * size + c] === 1 && modules[(r + 8) * size + c] === 1 &&
           modules[(r + 9) * size + c] === 0 && modules[(r + 10) * size + c] === 1)
        ) {
          penalty += 40;
        }
      }
    }

    // Rule 4: Balance of dark vs light modules
    var dark = 0;
    var total = size * size;
    for (var i = 0; i < total; i++) {
      dark += modules[i];
    }
    var k = Math.floor(Math.abs(dark * 20 - total * 10) / total);
    penalty += k * 10;

    return penalty;
  }

  /**
   * Encodes text into an ISO/IEC 18004 Byte-Mode QR Code matrix (ECC Level M, V1-V14).
   * Returns { version, size, ecLevel, mask, byteLength, modules (2D boolean/0-1 rows) }.
   */
  function encodeQrMatrix(text) {
    if (typeof text !== "string" || text.length === 0) {
      throw new Error("QR input text must be a non-empty string.");
    }
    var bytes = stringToUtf8Bytes(text);
    var version = selectQrVersionM(bytes.length);
    var size = 4 * version + 17;
    var codewords = buildQrCodewords(bytes, version);

    var base = new Uint8Array(size * size);
    var isFunc = new Uint8Array(size * size);

    function setFunc(r, c, dark) {
      if (r >= 0 && r < size && c >= 0 && c < size) {
        base[r * size + c] = dark ? 1 : 0;
        isFunc[r * size + c] = 1;
      }
    }

    // 1. Finder patterns (7x7) + 1-module white separators
    function drawFinder(top, left) {
      for (var dr = -1; dr <= 7; dr++) {
        for (var dc = -1; dc <= 7; dc++) {
          var r = top + dr;
          var c = left + dc;
          if (r < 0 || r >= size || c < 0 || c >= size) continue;
          var inBox = dr >= 0 && dr <= 6 && dc >= 0 && dc <= 6;
          var dark = inBox && (
            dr === 0 || dr === 6 || dc === 0 || dc === 6 ||
            (dr >= 2 && dr <= 4 && dc >= 2 && dc <= 4)
          );
          setFunc(r, c, dark);
        }
      }
    }
    drawFinder(0, 0);
    drawFinder(0, size - 7);
    drawFinder(size - 7, 0);

    // 2. Timing patterns (row 6 & col 6)
    for (var t = 8; t <= size - 9; t++) {
      setFunc(6, t, (t % 2) === 0);
      setFunc(t, 6, (t % 2) === 0);
    }

    // 3. Alignment patterns (Version 2+)
    var alignCoords = QR_M_SPECS[version][7];
    for (var ai = 0; ai < alignCoords.length; ai++) {
      for (var aj = 0; aj < alignCoords.length; aj++) {
        var ar = alignCoords[ai];
        var ac = alignCoords[aj];
        // Skip alignment centers overlapping the 3 finder+separator zones
        if ((ar <= 8 && ac <= 8) || (ar <= 8 && ac >= size - 9) || (ar >= size - 9 && ac <= 8)) {
          continue;
        }
        for (var dr = -2; dr <= 2; dr++) {
          for (var dc = -2; dc <= 2; dc++) {
            setFunc(ar + dr, ac + dc, Math.max(Math.abs(dr), Math.abs(dc)) !== 1);
          }
        }
      }
    }

    // 4. Dark module at (4*version + 9, 8)
    setFunc(4 * version + 9, 8, true);

    // 5. Reserve format information modules (written per-mask below)
    var tlCols = [0, 1, 2, 3, 4, 5, 7, 8];
    for (var f1 = 0; f1 < tlCols.length; f1++) setFunc(8, tlCols[f1], false);
    var tlRows = [7, 5, 4, 3, 2, 1, 0];
    for (var f2 = 0; f2 < tlRows.length; f2++) setFunc(tlRows[f2], 8, false);
    for (var f3 = 0; f3 < 7; f3++) setFunc(size - 1 - f3, 8, false);
    for (var f4 = 0; f4 < 8; f4++) setFunc(8, size - 8 + f4, false);

    // 6. Version information modules (Version 7+, BCH(18,6))
    if (version >= 7) {
      var vBits = computeVersionBits(version);
      for (var vi = 0; vi < 18; vi++) {
        var vBit = ((vBits >> vi) & 1) === 1;
        var va = Math.floor(vi / 3);
        var vb = size - 11 + (vi % 3);
        setFunc(vb, va, vBit); // Bottom-left 6x3
        setFunc(va, vb, vBit); // Top-right 3x6
      }
    }

    // 7. Place interleaved data + EC bits in standard zig-zag order
    var bitIdx = 0;
    var totalStreamBits = codewords.length * 8;
    var upward = true;
    for (var right = size - 1; right >= 1; right -= 2) {
      if (right === 6) right = 5; // Skip vertical timing column 6
      for (var step = 0; step < size; step++) {
        var row = upward ? (size - 1 - step) : step;
        for (var dx = 0; dx < 2; dx++) {
          var col = right - dx;
          var pos = row * size + col;
          if (!isFunc[pos]) {
            var bit = 0;
            if (bitIdx < totalStreamBits) {
              bit = (codewords[bitIdx >> 3] >> (7 - (bitIdx & 7))) & 1;
              bitIdx++;
            }
            base[pos] = bit;
          }
        }
      }
      upward = !upward;
    }

    // 8. Evaluate all 8 mask patterns and select the minimum-penalty mask
    var bestMask = 0;
    var bestPenalty = Infinity;
    var bestGrid = null;
    var candidate = new Uint8Array(size * size);

    for (var m = 0; m < 8; m++) {
      for (var r = 0; r < size; r++) {
        var ro = r * size;
        for (var c = 0; c < size; c++) {
          var p = ro + c;
          candidate[p] = isFunc[p] ? base[p] : (base[p] ^ (maskCondition(m, r, c) ? 1 : 0));
        }
      }
      writeFormatInfo(candidate, size, computeFormatBitsM(m));
      var pen = evaluatePenalty(candidate, size);
      if (pen < bestPenalty) {
        bestPenalty = pen;
        bestMask = m;
        bestGrid = new Uint8Array(candidate);
      }
    }

    // Build 2D row array for easy inspection/consumption
    var matrix = [];
    for (var mr = 0; mr < size; mr++) {
      var rowArr = new Array(size);
      var mOff = mr * size;
      for (var mc = 0; mc < size; mc++) {
        rowArr[mc] = bestGrid[mOff + mc];
      }
      matrix.push(rowArr);
    }

    return {
      version: version,
      size: size,
      ecLevel: "M",
      mask: bestMask,
      penalty: bestPenalty,
      byteLength: bytes.length,
      modules: matrix
    };
  }

  function safeColor(val, fallback) {
    if (typeof val === "string" && /^#[0-9a-fA-F]{3}(?:[0-9a-fA-F]{3})?$/.test(val.trim())) {
      return val.trim();
    }
    return fallback;
  }

  function escapeXmlAttr(str) {
    return String(str == null ? "" : str).replace(/[&<>"']/g, function (ch) {
      if (ch === "&") return "&amp;";
      if (ch === "<") return "&lt;";
      if (ch === ">") return "&gt;";
      if (ch === '"') return "&quot;";
      return "&#39;";
    });
  }

  /**
   * Generates a crisp, scannable ISO/IEC 18004 QR Code SVG string.
   * Defaults: size=172, fg="#010101", bg="#FFFFFF", margin=4 (mandatory 4-module quiet zone).
   */
  function generateQrSvg(text, options) {
    var opts = options && typeof options === "object" ? options : {};
    var qr = encodeQrMatrix(text);
    var margin = typeof opts.margin === "number" && isFinite(opts.margin) && opts.margin >= 0
      ? Math.floor(opts.margin)
      : 4;
    var sizePx = typeof opts.size === "number" && isFinite(opts.size) && opts.size > 0
      ? Math.floor(opts.size)
      : 172;
    var fg = safeColor(opts.fg, "#010101");
    var bg = safeColor(opts.bg, "#FFFFFF");
    var ariaLabel = escapeXmlAttr(opts.ariaLabel || "Scannable UPI payment QR code");

    var dim = qr.size + margin * 2;
    var parts = [];
    // Run-length encode horizontal spans of dark modules to keep SVG compact and seam-free
    for (var r = 0; r < qr.size; r++) {
      var row = qr.modules[r];
      var c = 0;
      while (c < qr.size) {
        if (row[c] === 1) {
          var start = c;
          while (c < qr.size && row[c] === 1) c++;
          var run = c - start;
          parts.push("M" + (start + margin) + " " + (r + margin) + "h" + run + "v1h-" + run + "z");
        } else {
          c++;
        }
      }
    }

    return (
      '<svg xmlns="http://www.w3.org/2000/svg" role="img" aria-label="' + ariaLabel +
      '" viewBox="0 0 ' + dim + " " + dim +
      '" width="' + sizePx + '" height="' + sizePx +
      '" shape-rendering="crispEdges">' +
      '<rect width="' + dim + '" height="' + dim + '" fill="' + bg + '"/>' +
      '<path d="' + parts.join("") + '" fill="' + fg + '"/>' +
      "</svg>"
    );
  }

  return Object.freeze({
    // Constants
    EIPO_URL: EIPO_URL,
    PORTAL_MAX_CHARS: PORTAL_MAX_CHARS,
    UPI_SCHEMES: UPI_SCHEMES,

    // 37-Jurisdiction Fee Table + Lookup (primary + spec aliases)
    STATE_RTI_FEES: STATE_RTI_FEES,
    RTI_FEE_TABLE: STATE_RTI_FEES,
    getFeeInfo: getFeeInfo,
    computeEffectiveRtiFee: computeEffectiveRtiFee,

    // rtionline.gov.in Portal Sanitizer + Body Builder
    sanitizeForRtiPortal: sanitizeForRtiPortal,
    buildPortalText: buildPortalText,

    // Strict Zero-Hardcoded-VPA UPI Builder + XSS Defense
    validateVpa: validateVpa,
    validateUpiVpa: validateVpa,
    validateVpaDetailed: validateVpaDetailed,
    safeUpiHref: safeUpiHref,
    buildUpiUri: buildUpiUri,
    buildUpiLinks: buildUpiLinks,

    // Pure-JS ISO/IEC 18004 QR Code Generator (primary + spec aliases)
    encodeQrMatrix: encodeQrMatrix,
    generateQrSvg: generateQrSvg,
    encodeQrSvg: generateQrSvg
  });
});
