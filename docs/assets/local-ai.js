/* ============================================================================
 * Lean Indian Law -- On-Device Small AI Controller & Anti-Hallucination Engine
 * (docs/assets/local-ai.js)
 *
 * Zero-dependency UMD module: exposes window.IndianLawLocalAI (browser)
 * and module.exports (Node.js).
 *
 * Architectural Guarantees:
 *   1. ZERO startup cost: makes ZERO network calls and does NOT spawn any Web
 *      Worker or import external scripts on page load.
 *   2. 100% FREE, zero-API-key local inference with 5 modes:
 *      - instant       : 0 MB deterministic grounded brief (< 2 ms, offline)
 *      - chrome-builtin: 0 MB Chrome Prompt API (LanguageModel / ai.languageModel)
 *      - semantic      : ~21 MB MiniLM-L6-v2 WASM semantic ranker
 *      - smollm2-135m  : ~112 MB WebGPU / ~131 MB WASM default grounded explainer
 *      - smollm2-360m  : ~259 MB WebGPU / ~346 MB WASM smarter grounded explainer
 *   3. Strict Anti-Hallucination Grounding: validates every model output for
 *      repetition loops, garbled text, ungrounded citations/fines, and verdict
 *      contradictions, seamlessly falling back to buildDeterministicBrief().
 *   4. Strict Lean Honesty: advisory/non-binding items (isBinding === false)
 *      never claim Lean proof or statutory binding force.
 * ============================================================================ */
(function (root, factory) {
  "use strict";
  var api = factory(root);
  if (typeof module === "object" && module && module.exports) {
    module.exports = api;
  }
  if (typeof window !== "undefined") {
    window.IndianLawLocalAI = api;
  } else if (root && typeof root === "object") {
    root.IndianLawLocalAI = api;
  }
})(typeof globalThis !== "undefined" ? globalThis : this, function (root) {
  "use strict";

  var DEFAULT_WORKER_URL = "assets/ai-worker.js";
  var MAX_PROMPT_CHARS = 1100;

  var SYSTEM_PROMPT =
    "You are a concise Indian citizen legal explainer. Answer ONLY from the VERIFIED INDIAN LAW FACTS below. Never invent any Act, section number, fine, or rule not written in the facts. Use 3 short plain-English points: 1) Direct Answer, 2) What the Law Says (cite exact Act & Section from facts), 3) Practical Next Step. Under 110 words.";

  var DISCLAIMER_TEXT =
    "Educational summary strictly from retrieved statutory text; not formal legal advice. Verify exact provisions before legal proceedings.";

  var MODELS = Object.freeze({
    instant: Object.freeze({
      key: "instant",
      name: "Quick Answer (Instant, 0 MB)",
      shortName: "Quick Answer (0 MB)",
      kind: "deterministic",
      requiresDownload: false,
      requiresWorker: false,
      preferWebGPU: false,
      downloadMB: Object.freeze({ webgpu: 0, wasm: 0 }),
      sizeLabel: "0 MB (Instant)",
      backend: "local-js",
      description:
        "Instant offline plain-English summary built strictly from verified Indian laws. Zero download; works on every phone and browser."
    }),
    "chrome-builtin": Object.freeze({
      key: "chrome-builtin",
      name: "Browser Built-in AI (Free, 0 MB)",
      shortName: "Browser Built-in AI (0 MB)",
      kind: "browser-llm",
      requiresDownload: false,
      requiresWorker: false,
      preferWebGPU: false,
      downloadMB: Object.freeze({ webgpu: 0, wasm: 0 }),
      sizeLabel: "0 MB (Free, Built-in)",
      backend: "chrome-prompt-api",
      description:
        "Uses your browser's built-in on-device AI when available, strictly grounded in retrieved verified Indian law."
    }),
    semantic: Object.freeze({
      key: "semantic",
      name: "Smart Meaning Match (~21 MB, Free)",
      shortName: "Smart Meaning Match (~21 MB)",
      kind: "embedding",
      hfModelId: "Xenova/all-MiniLM-L6-v2",
      task: "feature-extraction",
      requiresDownload: true,
      requiresWorker: true,
      preferWebGPU: false,
      dtype: Object.freeze({ webgpu: "q8", wasm: "q8" }),
      downloadMB: Object.freeze({ webgpu: 21, wasm: 21 }),
      sizeLabel: "~21 MB (One-time, Free)",
      backend: "wasm",
      description:
        "Understands everyday wording privately on your device to rank the most relevant Indian laws in under a second."
    }),
    "smollm2-135m": Object.freeze({
      key: "smollm2-135m",
      name: "Private On-Device AI - Fast (~112 MB)",
      shortName: "Private AI - Fast (~112 MB)",
      kind: "llm",
      hfModelId: "onnx-community/SmolLM2-135M-Instruct-ONNX-MHA",
      task: "text-generation",
      requiresDownload: true,
      requiresWorker: true,
      preferWebGPU: true,
      dtype: Object.freeze({ webgpu: "q4f16", wasm: "q8" }),
      downloadMB: Object.freeze({ webgpu: 112, wasm: 131 }),
      sizeLabel: "~112 MB (One-time, Private)",
      backend: "webgpu-or-wasm",
      description:
        "Fast private on-device explainer that writes plain-English answers strictly from the top retrieved Indian laws."
    }),
    "smollm2-360m": Object.freeze({
      key: "smollm2-360m",
      name: "Private On-Device AI - Detailed (~259 MB)",
      shortName: "Private AI - Detailed (~259 MB)",
      kind: "llm",
      hfModelId: "onnx-community/SmolLM2-360M-Instruct-ONNX",
      task: "text-generation",
      requiresDownload: true,
      requiresWorker: true,
      preferWebGPU: true,
      dtype: Object.freeze({ webgpu: "q4f16", wasm: "q8" }),
      downloadMB: Object.freeze({ webgpu: 259, wasm: 346 }),
      sizeLabel: "~259 MB (One-time, Private)",
      backend: "webgpu-or-wasm",
      description:
        "Higher-detail private on-device explainer for laptops and modern phones, strictly grounded in verified Indian laws."
    })
  });

  var VERDICT_LABELS = Object.freeze({
    illegal: "Not Allowed / Illegal",
    citizen_right: "Your Legal Right",
    legal_right: "Your Legal Right",
    right: "Your Legal Right",
    conditional: "Conditional / Rules Apply",
    mandatory: "Mandatory Duty",
    duty: "Mandatory Duty",
    advisory: "Advisory (Non-Binding)",
    statute: "Statutory Provision"
  });

  var ACT_ALIASES = Object.freeze([
    ["motor vehicles act", "mv act"],
    ["information technology act", "it act"],
    ["prevention of corruption act", "pc act"],
    ["right to information act", "rti act"],
    ["bharatiya nyaya sanhita", "bns"],
    ["bharatiya nagarik suraksha sanhita", "bnss"],
    ["bharatiya sakshya adhiniyam", "bsa"],
    ["indian penal code", "ipc"],
    ["code of criminal procedure", "crpc"],
    ["central motor vehicles rules", "cmvr"],
    ["consumer protection act", "cpa"],
    ["protection of women from domestic violence act", "pwdva"]
  ]);

  function cleanSpace(str) {
    return String(str == null ? "" : str)
      .replace(/\r\n?/g, "\n")
      .replace(/[ \t]+/g, " ")
      .replace(/\n{3,}/g, "\n\n")
      .trim();
  }

  function truncateAtWord(str, maxLen) {
    var s = cleanSpace(str);
    if (!maxLen || maxLen <= 0) return "";
    if (s.length <= maxLen) return s;
    if (maxLen <= 4) return s.slice(0, maxLen);
    var cut = s.slice(0, maxLen - 3);
    var lastSpace = cut.lastIndexOf(" ");
    if (lastSpace > Math.floor(maxLen * 0.55)) {
      cut = cut.slice(0, lastSpace);
    }
    return cut.replace(/[,;:\-]+$/, "").trim() + "...";
  }

  function stripInternalIds(str) {
    return cleanSpace(
      String(str == null ? "" : str)
        .replace(/\(?\s*Lean ref:[^)]*\)?/gi, "")
        .replace(/\bIndianLaw\.[A-Za-z0-9_.\-\u00ab\u00bb]+/g, "")
        .replace(/\u00ab[^\u00bb]+\u00bb/g, "")
        .replace(/\bIND_[a-z0-9_]+/gi, "")
    );
  }

  function ensureSentence(str) {
    var s = cleanSpace(str);
    if (!s) return "";
    if (/[.!?]$/.test(s)) return s;
    return s + ".";
  }

  function firstSentence(str, maxLen) {
    var s = stripInternalIds(str);
    if (!s) return "";
    var limit = maxLen || 190;
    var match = s.match(/^(.{25,}?[.!?])(?:\s|$)/);
    if (match && match[1].length <= limit) {
      return match[1].trim();
    }
    return ensureSentence(truncateAtWord(s, limit));
  }

  function normalizeMatch(raw) {
    if (!raw || typeof raw !== "object") {
      return {
        citation: "",
        verdict: "",
        headline: "",
        summary: "",
        mandate: "",
        whatToSay: "",
        doNot: "",
        officerPenalty: "",
        leanDecl: "",
        isBinding: true
      };
    }
    var isBinding = raw.isBinding !== false;
    var verdictRaw = String(raw.verdict || raw.badge || (isBinding ? "" : "advisory")).trim();
    return {
      citation: stripInternalIds(raw.citation || raw.law_citation || raw.act || ""),
      verdict: verdictRaw,
      headline: stripInternalIds(raw.headline || raw.claim || raw.title || ""),
      summary: stripInternalIds(
        raw.summary || raw.statutory_rule || raw.plainBody || raw.exactQuote || ""
      ),
      mandate: stripInternalIds(raw.mandate || raw.sc_or_regulator_mandate || ""),
      whatToSay: stripInternalIds(raw.whatToSay || raw.what_to_say || ""),
      doNot: stripInternalIds(raw.doNot || raw.do_not || ""),
      officerPenalty: stripInternalIds(raw.officerPenalty || raw.officer_penalty || ""),
      leanDecl: isBinding ? cleanSpace(raw.leanDecl || raw.lean_decl || "") : "",
      isBinding: isBinding
    };
  }

  function formatVerdictLabel(verdict, isBinding) {
    if (isBinding === false) return VERDICT_LABELS.advisory;
    var key = String(verdict || "").toLowerCase().trim().replace(/[\s-]+/g, "_");
    if (VERDICT_LABELS[key]) return VERDICT_LABELS[key];
    if (key) return String(verdict).trim();
    return VERDICT_LABELS.statute;
  }

  function buildGroundedPrompt(query, matches, contextSummary) {
    var list = Array.isArray(matches)
      ? matches.slice(0, 3).map(normalizeMatch).filter(function (m) {
          return Boolean(m.citation || m.headline || m.summary);
        })
      : [];

    var cleanQuery = truncateAtWord(query || "Explain my legal position under these rules.", 130);
    var cleanCtx = truncateAtWord(stripInternalIds(contextSummary || ""), 150);
    var header = "QUESTION: " + cleanQuery + "\n";
    if (cleanCtx) {
      header += "USER CONTEXT: " + cleanCtx + "\n";
    }
    header += "\nVERIFIED INDIAN LAW FACTS:\n";
    var footer =
      "\nRespond using ONLY the facts above in 3 numbered points (Direct Answer, What the Law Says, Practical Next Step).";

    if (list.length === 0) {
      return truncateAtWord(header + "None retrieved.\n" + footer, MAX_PROMPT_CHARS);
    }

    var availableForFacts = MAX_PROMPT_CHARS - header.length - footer.length;
    var perMatchBudget = Math.max(150, Math.floor(availableForFacts / list.length) - 4);
    var factBlocks = [];

    for (var i = 0; i < list.length; i++) {
      var m = list[i];
      var parts = [];
      var label = formatVerdictLabel(m.verdict, m.isBinding);
      var headLine = "[" + (i + 1) + "] " + label;
      if (m.citation) headLine += " | Citation: " + truncateAtWord(m.citation, 115);
      parts.push(headLine);

      if (m.headline) {
        parts.push("Issue: " + truncateAtWord(m.headline, list.length === 1 ? 140 : 90));
      }
      if (m.summary) {
        parts.push("Law: " + truncateAtWord(m.summary, list.length === 1 ? 240 : (list.length === 2 ? 135 : 85)));
      }
      if (m.whatToSay && list.length <= 2) {
        parts.push("Say: " + truncateAtWord(m.whatToSay, list.length === 1 ? 150 : 80));
      } else if (m.whatToSay && list.length === 3) {
        parts.push("Step: " + truncateAtWord(m.whatToSay, 65));
      }
      if (m.doNot && list.length === 1) {
        parts.push("Avoid: " + truncateAtWord(m.doNot, 100));
      }
      if (m.officerPenalty && list.length === 1) {
        parts.push("Penalty: " + truncateAtWord(m.officerPenalty, 95));
      }

      var block = parts.join("\n");
      if (block.length > perMatchBudget) {
        block = truncateAtWord(block, perMatchBudget);
      }
      factBlocks.push(block);
    }

    var full = header + factBlocks.join("\n") + footer;
    if (full.length > MAX_PROMPT_CHARS) {
      var maxFactsLen = Math.max(120, MAX_PROMPT_CHARS - header.length - footer.length);
      full = header + truncateAtWord(factBlocks.join("\n"), maxFactsLen) + footer;
    }
    if (full.length > MAX_PROMPT_CHARS) {
      full = full.slice(0, MAX_PROMPT_CHARS);
    }
    return full;
  }

  /**
   * 0-MB instant (< 2 ms) grounded plain-English 3-part TL;DR built strictly
   * from the top 1-3 retrieved verified matches and optional user context.
   * Works 100% offline and as an automatic fallback if any local model fails.
   */
  function buildDeterministicBrief(query, matches, contextSummary) {
    var list = Array.isArray(matches)
      ? matches.slice(0, 3).map(normalizeMatch).filter(function (m) {
          return Boolean(m.citation || m.headline || m.summary);
        })
      : [];
    var cleanQ = cleanSpace(query || "");
    var cleanCtx = stripInternalIds(contextSummary || "");

    if (list.length === 0) {
      var noMatchAnswer = cleanQ
        ? 'No verified Indian statutory rule was retrieved for "' + truncateAtWord(cleanQ, 90) + '".'
        : "No verified Indian statutory rule was retrieved for this query.";
      var noMatchText =
        "DIRECT ANSWER:\n" + noMatchAnswer + "\n\n" +
        "WHAT TO DO NOW:\nTry shorter everyday words (for example: phone search, bike keys, security deposit, unpaid salary, or cheque bounce) or browse by State / Central law.\n\n" +
        "Note: " + DISCLAIMER_TEXT;
      return {
        text: noMatchText,
        directAnswer: noMatchAnswer,
        citations: [],
        whatToSay: "",
        doNot: "",
        officerPenalty: "",
        contextSummary: cleanCtx,
        disclaimer: DISCLAIMER_TEXT,
        matchCount: 0,
        grounded: true,
        fallbackUsed: false,
        modelKey: "instant",
        toString: function () {
          return this.text;
        }
      };
    }

    var primary = list[0];
    var primaryLabel = formatVerdictLabel(primary.verdict, primary.isBinding);
    var directParts = [];
    if (primary.headline) {
      directParts.push(ensureSentence(primaryLabel + " - " + truncateAtWord(primary.headline, 150)));
    } else {
      directParts.push(ensureSentence(primaryLabel));
    }
    if (cleanCtx) {
      directParts.push("Based on your situation (" + truncateAtWord(cleanCtx, 140) + ").");
    }
    if (primary.isBinding === false) {
      directParts.push("Advisory report only - not a binding statute.");
    } else if (primary.summary) {
      directParts.push(firstSentence(primary.summary, 185));
    }
    var directAnswer = directParts.join(" ");

    var citationItems = [];
    var lawLines = [];
    for (var i = 0; i < list.length; i++) {
      var m = list[i];
      var vLabel = formatVerdictLabel(m.verdict, m.isBinding);
      var cleanCit = m.citation || "Retrieved Indian statutory provision";
      citationItems.push({
        citation: cleanCit,
        verdict: m.verdict,
        verdictLabel: vLabel,
        headline: m.headline,
        leanDecl: m.isBinding ? m.leanDecl : "",
        isBinding: m.isBinding
      });
      var lawLine = "- " + cleanCit + " (" + vLabel + ")";
      if (m.isBinding === false) {
        lawLine += ": Non-binding advisory reference.";
      } else if (i === 0 && m.mandate) {
        lawLine += ": " + firstSentence(m.mandate, 140);
      } else if (i > 0 && m.headline) {
        lawLine += ": " + ensureSentence(truncateAtWord(m.headline, 115));
      } else {
        lawLine += ".";
      }
      lawLines.push(lawLine);
    }

    var whatToSay = primary.whatToSay || "";
    var doNot = primary.doNot || "";
    var officerPenalty = primary.officerPenalty || "";

    var actionBullets = [];
    if (whatToSay) {
      actionBullets.push('- Say calmly: "' + ensureSentence(truncateAtWord(whatToSay, 190)) + '"');
    }
    if (doNot) {
      actionBullets.push("- Avoid: " + ensureSentence(truncateAtWord(doNot, 160)));
    }
    if (officerPenalty) {
      actionBullets.push("- Legal remedy: " + ensureSentence(truncateAtWord(officerPenalty, 160)));
    }
    if (actionBullets.length === 0) {
      actionBullets.push("- Ask for the exact written order or notice citing the statutory section above, and keep all receipts or screenshots.");
    }

    var sections = [];
    sections.push("DIRECT ANSWER:\n" + directAnswer);
    sections.push("WHY (EXACT LAW):\n" + lawLines.join("\n"));
    sections.push("WHAT TO DO NOW:\n" + actionBullets.join("\n"));
    sections.push("Note: " + DISCLAIMER_TEXT);

    var fullText = sections.join("\n\n");
    return {
      text: fullText,
      directAnswer: directAnswer,
      citations: citationItems,
      whatToSay: whatToSay,
      doNot: doNot,
      officerPenalty: officerPenalty,
      contextSummary: cleanCtx,
      disclaimer: DISCLAIMER_TEXT,
      matchCount: list.length,
      grounded: true,
      fallbackUsed: false,
      modelKey: "instant",
      toString: function () {
        return this.text;
      }
    };
  }

  function detectRepetitionLoop(text) {
    var raw = String(text || "");
    if (!raw.trim()) {
      return { isLoop: false, reason: null, snippet: "" };
    }

    var charFlood = raw.match(/([^\s])\1{7,}/);
    if (charFlood) {
      return { isLoop: true, reason: "char-flood", snippet: charFlood[0].slice(0, 24) };
    }

    var normalized = raw
      .toLowerCase()
      .replace(/[^a-z0-9\s]/g, " ")
      .replace(/\s+/g, " ")
      .trim();
    if (!normalized) {
      return { isLoop: false, reason: null, snippet: "" };
    }
    var words = normalized.split(" ");

    // Any 6+ word n-gram repeating 3+ times
    if (words.length >= 18) {
      var ngramCounts = Object.create(null);
      for (var i = 0; i <= words.length - 6; i++) {
        var gram =
          words[i] + " " + words[i + 1] + " " + words[i + 2] + " " +
          words[i + 3] + " " + words[i + 4] + " " + words[i + 5];
        ngramCounts[gram] = (ngramCounts[gram] || 0) + 1;
        if (ngramCounts[gram] >= 3) {
          return { isLoop: true, reason: "repeated-6gram", snippet: gram };
        }
      }
    }

    // Any 3..5 word phrase repeating consecutively 3+ times
    for (var span = 3; span <= 5; span++) {
      if (words.length < span * 3) continue;
      for (var j = 0; j <= words.length - span * 3; j++) {
        var same = true;
        for (var k = 0; k < span; k++) {
          if (
            words[j + k] !== words[j + span + k] ||
            words[j + k] !== words[j + span * 2 + k]
          ) {
            same = false;
            break;
          }
        }
        if (same) {
          return {
            isLoop: true,
            reason: "consecutive-phrase-loop",
            snippet: words.slice(j, j + span).join(" ")
          };
        }
      }
    }

    // Same clause (>= 22 chars) repeating 3+ times
    var clauses = raw
      .split(/[\n.!?;]+/)
      .map(function (c) {
        return c.toLowerCase().replace(/\s+/g, " ").trim();
      })
      .filter(function (c) {
        return c.length >= 22;
      });
    if (clauses.length >= 3) {
      var clauseCounts = Object.create(null);
      for (var ci = 0; ci < clauses.length; ci++) {
        var cl = clauses[ci];
        clauseCounts[cl] = (clauseCounts[cl] || 0) + 1;
        if (clauseCounts[cl] >= 3) {
          return { isLoop: true, reason: "repeated-clause", snippet: cl.slice(0, 60) };
        }
      }
    }

    // Severe vocabulary collapse on longer outputs
    if (words.length >= 36) {
      var uniq = Object.create(null);
      var uniqCount = 0;
      for (var wi = 0; wi < words.length; wi++) {
        if (!uniq[words[wi]]) {
          uniq[words[wi]] = true;
          uniqCount++;
        }
      }
      if (uniqCount / words.length < 0.3) {
        return { isLoop: true, reason: "vocabulary-collapse", snippet: "" };
      }
    }

    return { isLoop: false, reason: null, snippet: "" };
  }

  function cleanModelOutput(raw) {
    var s = String(raw == null ? "" : raw);
    s = s.replace(/<\|(?:im_start|im_end|endoftext|assistant|user|system)\|>/gi, "");
    s = s.replace(/^\s*(?:assistant|system|user)\s*:\s*/i, "");
    return cleanSpace(s);
  }

  function buildAuthorizedNumberSets(matches) {
    var corpusParts = [];
    for (var i = 0; i < matches.length; i++) {
      var m = matches[i];
      corpusParts.push(
        m.citation,
        m.headline,
        m.summary,
        m.mandate,
        m.whatToSay,
        m.doNot,
        m.officerPenalty
      );
    }
    var corpus = corpusParts.join(" ").toLowerCase();
    var tokens = Object.create(null);
    var amounts = Object.create(null);

    // Every standalone number / alphanumeric section identifier in the retrieved facts
    var numRe = /\b(\d+[a-z]?)\b/gi;
    var match;
    while ((match = numRe.exec(corpus)) !== null) {
      tokens[match[1].toLowerCase()] = true;
    }

    // Expand statutory section ranges (e.g. "ss. 34-44", "17-20", "203 to 204")
    var rangeRe = /\b(\d{1,4})\s*(?:-|\u2013|\u2014|\bto\b)\s*(\d{1,4})\b/gi;
    while ((match = rangeRe.exec(corpus)) !== null) {
      var start = parseInt(match[1], 10);
      var end = parseInt(match[2], 10);
      if (end > start && end - start <= 60) {
        for (var n = start; n <= end; n++) {
          tokens[String(n)] = true;
        }
      }
    }

    // Extract normalized monetary numbers (e.g. "250", "10,000" -> "10000")
    var amtRe = /(?:rs\.?|inr|\u20b9)\s*([\d,]+)/gi;
    while ((match = amtRe.exec(corpus)) !== null) {
      var digits = match[1].replace(/,/g, "");
      if (digits) amounts[digits] = true;
    }

    return { corpus: corpus, tokens: tokens, amounts: amounts };
  }

  function extractReferencedCitations(text, matches) {
    var lower = String(text || "").toLowerCase();
    var expandedLower = lower;
    for (var ai = 0; ai < ACT_ALIASES.length; ai++) {
      var full = ACT_ALIASES[ai][0];
      var abbr = ACT_ALIASES[ai][1];
      if (expandedLower.indexOf(abbr) !== -1 && expandedLower.indexOf(full) === -1) {
        expandedLower += " " + full;
      }
    }

    var cited = [];
    for (var i = 0; i < matches.length; i++) {
      var m = matches[i];
      if (!m.citation) continue;
      var citLower = m.citation.toLowerCase();
      var hit = false;

      if (expandedLower.indexOf(citLower) !== -1) {
        hit = true;
      } else {
        // Check non-year section numbers in this match's citation
        var nums = citLower.match(/\b\d+[a-z]?\b/g) || [];
        for (var ni = 0; ni < nums.length; ni++) {
          if (/^(?:18|19|20)\d{2}$/.test(nums[ni])) continue;
          var re = new RegExp("\\b" + nums[ni].replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + "\\b");
          if (re.test(expandedLower)) {
            hit = true;
            break;
          }
        }
        // Or check distinctive Act words from this match's citation
        if (!hit) {
          var actWords = citLower
            .replace(/\b(?:act|the|of|and|rules?|rule|section|sec|art|article|india|indian|central|state|advisory|circulars?|18\d\d|19\d\d|20\d\d)\b/g, " ")
            .match(/[a-z]{4,}/g) || [];
          var matchedWords = 0;
          for (var wi = 0; wi < actWords.length; wi++) {
            if (expandedLower.indexOf(actWords[wi]) !== -1) {
              matchedWords++;
            }
          }
          if (actWords.length > 0 && (matchedWords >= 2 || (actWords.length === 1 && matchedWords === 1))) {
            hit = true;
          }
        }
      }

      if (hit && cited.indexOf(m.citation) === -1) {
        cited.push(m.citation);
      }
    }
    return cited;
  }

  function detectUngroundedCitations(text, matches) {
    var auth = buildAuthorizedNumberSets(matches);
    var ungrounded = [];

    function recordUnique(label) {
      if (ungrounded.indexOf(label) === -1) {
        ungrounded.push(label);
      }
    }

    // 1. Explicit Section / Article / Rule / Clause citations
    var secRe = /(?:^|[\s(,;/+])(sections?|sec\.?|ss\.?|s\.|articles?|art\.?|rules?|rule|sub-?sections?)\s+(\d+[a-z]?)(?:\s*(?:-|\u2013|\u2014)\s*(\d+[a-z]?))?/gi;
    var m;
    while ((m = secRe.exec(text)) !== null) {
      var kind = m[1];
      var num1 = m[2].toLowerCase();
      if (!/^(?:18|19|20)\d{2}$/.test(num1) && !auth.tokens[num1]) {
        recordUnique(kind + " " + m[2]);
      }
      if (m[3]) {
        var num2 = m[3].toLowerCase();
        if (!/^(?:18|19|20)\d{2}$/.test(num2) && !auth.tokens[num2]) {
          recordUnique(kind + " " + m[3]);
        }
      }
    }

    // 2. Statutory code shorthand like "IPC 420", "BNS 302", "CrPC 144" (ignoring 4-digit enactment years)
    var codeRe = /(?:^|[\s(,;/+])(IPC|BNS|BNSS|BSA|CrPC)\s+(\d+[a-z]?)\b/gi;
    while ((m = codeRe.exec(text)) !== null) {
      var codeNum = m[2].toLowerCase();
      if (/^(?:18|19|20)\d{2}$/.test(codeNum)) continue;
      if (!auth.tokens[codeNum]) {
        recordUnique(m[1] + " " + m[2]);
      }
    }

    // 3. Monetary fines/amounts invented out of thin air
    var moneyRe = /(?:rs\.?|inr|\u20b9)\s*([\d,]+)/gi;
    while ((m = moneyRe.exec(text)) !== null) {
      var normDigits = m[1].replace(/,/g, "");
      if (normDigits && !auth.amounts[normDigits] && !auth.tokens[normDigits]) {
        recordUnique("Rs. " + m[1]);
      }
    }

    return ungrounded;
  }

  function detectVerdictContradiction(text, matches) {
    if (!matches || matches.length === 0) return false;
    var allIllegal = true;
    for (var i = 0; i < matches.length; i++) {
      if (String(matches[i].verdict || "").toLowerCase() !== "illegal") {
        allIllegal = false;
        break;
      }
    }
    if (!allIllegal) return false;

    // Inspect the Direct Answer / first sentence for an unqualified affirmative reversal
    var firstChunk = cleanSpace(text).split(/\n|[.!?](?:\s+|$)/)[0] || "";
    var lower = firstChunk.toLowerCase();
    var affirmsLegality =
      /\b(?:yes\b[^.]{0,40}\b(?:legal|allowed|permitted|can\s+(?:refuse|demand|seize|snatch|arrest|fine))|(?:it\s+is|this\s+is)\s+(?:completely\s+)?(?:legal|allowed|permitted))\b/i.test(lower);
    var hasNegation =
      /\b(?:not|no\b|illegal|prohibited|cannot|can't|unlawful|invalid|forbidden|barred|violation)\b/i.test(lower);
    return Boolean(affirmsLegality && !hasNegation);
  }

  /**
   * Anti-hallucination validator for local small-model outputs.
   * Checks emptiness, garbled text, repetition loops, ungrounded section/fine
   * citations, verdict contradictions, and extracts verified cited matches.
   */
  function validateGroundedOutput(text, matches) {
    var normalizedMatches = Array.isArray(matches)
      ? matches.slice(0, 3).map(normalizeMatch).filter(function (m) {
          return Boolean(m.citation || m.headline || m.summary);
        })
      : [];
    var cleaned = cleanModelOutput(text);
    var issues = [];

    if (normalizedMatches.length === 0) {
      issues.push("no-verified-matches");
    }

    var tooShort = cleaned.length < 24;
    if (tooShort) {
      issues.push("empty-or-too-short");
    }

    var loopInfo = detectRepetitionLoop(cleaned);
    if (loopInfo.isLoop) {
      issues.push("repetition-loop:" + loopInfo.reason);
    }

    var garbled = false;
    if (!tooShort) {
      var letters = (cleaned.match(/[A-Za-z]/g) || []).length;
      var nonSpace = cleaned.replace(/\s+/g, "").length;
      if (
        /\uFFFD/.test(cleaned) ||
        /VERIFIED INDIAN LAW FACTS:/i.test(cleaned) ||
        /<\|(?:im_start|im_end|endoftext)\|>/i.test(String(text || "")) ||
        letters < 14 ||
        (nonSpace > 0 && letters / nonSpace < 0.48) ||
        /[A-Za-z0-9]{46,}/.test(cleaned.replace(/https?:\/\/\S+/g, ""))
      ) {
        garbled = true;
        issues.push("garbled-output");
      }
    }

    var citedMatches = extractReferencedCitations(cleaned, normalizedMatches);
    var ungroundedCitations =
      normalizedMatches.length > 0 ? detectUngroundedCitations(cleaned, normalizedMatches) : [];
    if (ungroundedCitations.length > 0) {
      issues.push("ungrounded-citation");
    }

    if (detectVerdictContradiction(cleaned, normalizedMatches)) {
      issues.push("verdict-contradiction");
    }

    var citationCoverage =
      normalizedMatches.length > 0
        ? Math.round((citedMatches.length / normalizedMatches.length) * 100) / 100
        : 0;
    var valid = issues.length === 0;

    return {
      valid: valid,
      grounded: Boolean(valid && normalizedMatches.length > 0),
      repetitionLoop: Boolean(loopInfo.isLoop),
      loopReason: loopInfo.reason,
      garbled: Boolean(garbled || tooShort),
      issues: issues,
      citedMatches: citedMatches,
      ungroundedCitations: ungroundedCitations,
      citationCoverage: citationCoverage,
      cleanedText: cleaned
    };
  }

  function getChromePromptApiHandle() {
    if (
      root &&
      typeof root.LanguageModel === "object" &&
      root.LanguageModel !== null &&
      typeof root.LanguageModel.create === "function"
    ) {
      return { apiName: "LanguageModel", handle: root.LanguageModel };
    }
    if (
      typeof LanguageModel === "object" &&
      LanguageModel !== null &&
      typeof LanguageModel.create === "function"
    ) {
      return { apiName: "LanguageModel", handle: LanguageModel };
    }
    if (
      root &&
      root.ai &&
      root.ai.languageModel &&
      typeof root.ai.languageModel.create === "function"
    ) {
      return { apiName: "ai.languageModel", handle: root.ai.languageModel };
    }
    return null;
  }

  async function detectChromeBuiltIn() {
    var found = getChromePromptApiHandle();
    if (!found) {
      return { available: false, status: "unavailable", api: null };
    }
    try {
      var status = "unavailable";
      if (typeof found.handle.availability === "function") {
        status = String(await found.handle.availability());
      } else if (typeof found.handle.capabilities === "function") {
        var caps = await found.handle.capabilities();
        status = caps && caps.available ? String(caps.available) : "unavailable";
      }
      var available = status === "available" || status === "readily";
      return {
        available: available,
        downloadable: status === "downloadable" || status === "after-download" || status === "downloading",
        status: status,
        api: found.apiName
      };
    } catch (_err) {
      return { available: false, status: "unavailable", api: found.apiName };
    }
  }

  /**
   * Checks browser hardware & API capabilities with ZERO network requests
   * and ZERO model downloads.
   */
  async function detectCapabilities() {
    var nav = typeof navigator !== "undefined" ? navigator : (root && root.navigator ? root.navigator : null);
    var workerSupported = typeof Worker === "function" || Boolean(root && typeof root.Worker === "function");
    var wasmSupported = typeof WebAssembly === "object" && typeof WebAssembly.instantiate === "function";
    var cacheApiSupported =
      (typeof caches !== "undefined" && typeof caches.open === "function") ||
      Boolean(root && root.caches && typeof root.caches.open === "function");

    var hasGpuApi = Boolean(nav && nav.gpu && typeof nav.gpu.requestAdapter === "function");
    var adapterAvailable = false;
    if (hasGpuApi) {
      try {
        var adapter = await nav.gpu.requestAdapter();
        adapterAvailable = Boolean(adapter);
      } catch (_err) {
        adapterAvailable = false;
      }
    }

    var chromeBuiltIn = await detectChromeBuiltIn();

    var storage = {
      supported: false,
      usageBytes: null,
      quotaBytes: null,
      availableBytes: null,
      availableMB: null
    };
    if (nav && nav.storage && typeof nav.storage.estimate === "function") {
      try {
        var est = await nav.storage.estimate();
        var usage = typeof est.usage === "number" ? est.usage : 0;
        var quota = typeof est.quota === "number" ? est.quota : null;
        var avail = quota !== null ? Math.max(0, quota - usage) : null;
        storage = {
          supported: true,
          usageBytes: usage,
          quotaBytes: quota,
          availableBytes: avail,
          availableMB: avail !== null ? Math.round(avail / (1024 * 1024)) : null
        };
      } catch (_err) {
        // Leave unsupported defaults
      }
    }

    var canRunLocalModels = Boolean(workerSupported && wasmSupported);
    var recommendedModel = "instant";
    if (chromeBuiltIn.available) {
      recommendedModel = "chrome-builtin";
    } else if (
      canRunLocalModels &&
      (storage.availableMB === null || storage.availableMB >= 250)
    ) {
      recommendedModel = "smollm2-135m";
    }

    return {
      worker: workerSupported,
      wasm: wasmSupported,
      hasWebGPU: adapterAvailable,
      webgpu: {
        supported: adapterAvailable,
        hasApi: hasGpuApi,
        adapterAvailable: adapterAvailable
      },
      chromeBuiltIn: chromeBuiltIn,
      cacheApi: cacheApiSupported,
      storage: storage,
      canRunLocalModels: canRunLocalModels,
      recommendedModel: recommendedModel
    };
  }

  async function runChromeBuiltInExplain(query, matches, options, abortController) {
    var found = getChromePromptApiHandle();
    if (!found) {
      throw new Error("Chrome built-in LanguageModel API is not available in this browser.");
    }
    var userPrompt = buildGroundedPrompt(query, matches, options && options.contextSummary ? options.contextSummary : "");
    var session = null;
    var streamed = "";

    try {
      var createOpts = {
        temperature: 0,
        topK: 1
      };
      if (abortController && abortController.signal) {
        createOpts.signal = abortController.signal;
      }
      if (found.apiName === "LanguageModel") {
        createOpts.initialPrompts = [{ role: "system", content: SYSTEM_PROMPT }];
      } else {
        createOpts.systemPrompt = SYSTEM_PROMPT;
      }

      session = await found.handle.create(createOpts);

      if (typeof session.promptStreaming === "function") {
        var stream = session.promptStreaming(
          userPrompt,
          abortController && abortController.signal ? { signal: abortController.signal } : undefined
        );
        for await (var chunk of stream) {
          if (abortController && abortController.signal && abortController.signal.aborted) {
            break;
          }
          var textChunk = String(chunk == null ? "" : chunk);
          var delta = "";
          if (streamed && textChunk.indexOf(streamed) === 0) {
            delta = textChunk.slice(streamed.length);
            streamed = textChunk;
          } else {
            delta = textChunk;
            streamed += textChunk;
          }
          if (delta && options && typeof options.onToken === "function") {
            options.onToken({
              token: delta,
              fullText: streamed,
              modelKey: "chrome-builtin"
            });
          }
          var liveLoop = detectRepetitionLoop(streamed);
          if (liveLoop.isLoop && abortController) {
            abortController.abort();
            break;
          }
        }
      } else if (typeof session.prompt === "function") {
        streamed = String(
          await session.prompt(
            userPrompt,
            abortController && abortController.signal ? { signal: abortController.signal } : undefined
          )
        );
        if (streamed && options && typeof options.onToken === "function") {
          options.onToken({
            token: streamed,
            fullText: streamed,
            modelKey: "chrome-builtin"
          });
        }
      } else {
        throw new Error("Chrome built-in session does not expose prompt() or promptStreaming().");
      }

      return streamed;
    } finally {
      if (session && typeof session.destroy === "function") {
        try {
          session.destroy();
        } catch (_err) {
          // Best-effort cleanup
        }
      }
    }
  }

  /**
   * Creates a lazy on-device AI client controller.
   * NEVER spawns a Worker or fetches network resources until loadModel(),
   * semanticRank(), or explain() is explicitly invoked.
   */
  function createLocalAiClient(config) {
    var cfg = config || {};
    var workerUrl = cfg.workerUrl || DEFAULT_WORKER_URL;
    var onStatusGlobal = typeof cfg.onStatus === "function" ? cfg.onStatus : null;
    var onProgressGlobal = typeof cfg.onProgress === "function" ? cfg.onProgress : null;
    var onTokenGlobal = typeof cfg.onToken === "function" ? cfg.onToken : null;
    var workerFactory = typeof cfg.workerFactory === "function" ? cfg.workerFactory : null;

    var worker = null;
    var reqSeq = 0;
    var pending = new Map();
    var loadedModels = Object.create(null);
    var activeExplain = null;
    var activeChromeAbort = null;
    var lastBackend = "local-js";

    function emitStatus(payload) {
      if (onStatusGlobal) {
        try {
          onStatusGlobal(payload);
        } catch (_err) {
          // Never break engine flow due to UI listener error
        }
      }
    }

    function emitProgress(payload) {
      if (onProgressGlobal) {
        try {
          onProgressGlobal(payload);
        } catch (_err) {
          // Never break engine flow
        }
      }
    }

    function emitToken(payload, localCb) {
      if (typeof localCb === "function") {
        try {
          localCb(payload);
        } catch (_err) {
          // Ignore callback error
        }
      }
      if (onTokenGlobal) {
        try {
          onTokenGlobal(payload);
        } catch (_err) {
          // Ignore callback error
        }
      }
    }

    function settleAllPendingWithError(err) {
      pending.forEach(function (entry) {
        entry.reject(err);
      });
      pending.clear();
      activeExplain = null;
    }

    function handleWorkerMessageEvent(event) {
      var data = event && event.data ? event.data : event;
      if (!data || typeof data !== "object") return;

      var type = data.type;
      var reqId = data.reqId;
      var entry = reqId != null ? pending.get(reqId) : null;

      if (type === "progress") {
        emitProgress(data);
        if (entry && typeof entry.onProgress === "function") {
          entry.onProgress(data);
        }
        return;
      }

      if (type === "status") {
        if (data.status === "ready" && data.modelKey) {
          loadedModels[data.modelKey] = {
            backend: data.backend || "wasm",
            dtype: data.dtype || null,
            modelId: data.modelId || null
          };
          lastBackend = data.backend || lastBackend;
        }
        emitStatus(data);
        if (entry && typeof entry.onStatus === "function") {
          entry.onStatus(data);
        }
        if (entry && entry.expectType === "status") {
          pending.delete(reqId);
          entry.resolve(data);
        }
        return;
      }

      if (type === "token") {
        if (entry && entry.aborted) return;
        if (entry) {
          entry.partialText = data.fullText || ((entry.partialText || "") + (data.token || ""));
        }
        emitToken(data, entry ? entry.onToken : null);
        return;
      }

      if (type === "model-loaded") {
        if (data.modelKey) {
          loadedModels[data.modelKey] = {
            backend: data.backend || "wasm",
            dtype: data.dtype || null,
            modelId: data.modelId || null
          };
          lastBackend = data.backend || lastBackend;
        }
        if (entry) {
          pending.delete(reqId);
          entry.resolve({
            ready: true,
            modelKey: data.modelKey,
            backend: data.backend,
            dtype: data.dtype,
            modelId: data.modelId
          });
        }
        return;
      }

      if (type === "semantic-result") {
        lastBackend = data.backend || "wasm";
        if (entry) {
          pending.delete(reqId);
          entry.resolve(data);
        }
        return;
      }

      if (type === "explain-result") {
        lastBackend = data.backend || lastBackend;
        if (activeExplain && activeExplain.reqId === reqId) {
          activeExplain = null;
        }
        if (entry) {
          pending.delete(reqId);
          entry.resolve(data);
        }
        return;
      }

      if (type === "aborted") {
        if (activeExplain && activeExplain.reqId === reqId) {
          activeExplain = null;
        }
        if (entry) {
          pending.delete(reqId);
          entry.resolve({
            type: "aborted",
            aborted: true,
            reqId: reqId,
            modelKey: entry.modelKey || data.modelKey || null,
            partialText: entry.partialText || data.partialText || ""
          });
        }
        return;
      }

      if (type === "cache-cleared") {
        loadedModels = Object.create(null);
        if (entry) {
          pending.delete(reqId);
          entry.resolve(data);
        }
        return;
      }

      if (type === "error") {
        if (activeExplain && activeExplain.reqId === reqId) {
          activeExplain = null;
        }
        var err = new Error(data.message || "On-device AI worker error");
        err.code = data.code || "AI_WORKER_ERROR";
        emitStatus({
          type: "status",
          status: "error",
          modelKey: data.modelKey || null,
          message: err.message
        });
        if (entry) {
          pending.delete(reqId);
          entry.reject(err);
        }
      }
    }

    function ensureWorker() {
      if (worker) return worker;
      if (workerFactory) {
        worker = workerFactory(workerUrl);
      } else if (typeof Worker === "function") {
        worker = new Worker(workerUrl, { type: "module" });
      } else if (root && typeof root.Worker === "function") {
        worker = new root.Worker(workerUrl, { type: "module" });
      } else {
        throw new Error("Web Workers are not supported in this environment.");
      }

      if (typeof worker.addEventListener === "function") {
        worker.addEventListener("message", handleWorkerMessageEvent);
        worker.addEventListener("error", function onErr(ev) {
          var msg = (ev && ev.message) ? ev.message : "On-device AI worker failed to initialize.";
          settleAllPendingWithError(new Error(msg));
        });
        worker.addEventListener("messageerror", function () {
          settleAllPendingWithError(new Error("On-device AI worker message deserialization error."));
        });
      } else {
        worker.onmessage = handleWorkerMessageEvent;
        worker.onerror = function onErr(ev) {
          var msg = (ev && ev.message) ? ev.message : "On-device AI worker failed to initialize.";
          settleAllPendingWithError(new Error(msg));
        };
      }
      return worker;
    }

    function sendRequest(payload, meta) {
      var w = ensureWorker();
      var id = ++reqSeq;
      var msg = Object.assign({}, payload, { reqId: id });
      return new Promise(function (resolve, reject) {
        var entry = {
          reqId: id,
          modelKey: payload.modelKey || null,
          expectType: meta && meta.expectType ? meta.expectType : null,
          onToken: meta && meta.onToken ? meta.onToken : null,
          onProgress: meta && meta.onProgress ? meta.onProgress : null,
          onStatus: meta && meta.onStatus ? meta.onStatus : null,
          aborted: false,
          partialText: "",
          resolve: resolve,
          reject: reject
        };
        pending.set(id, entry);
        if (payload.type === "explain") {
          activeExplain = entry;
        }
        try {
          w.postMessage(msg);
        } catch (postErr) {
          pending.delete(id);
          if (activeExplain && activeExplain.reqId === id) {
            activeExplain = null;
          }
          reject(postErr);
        }
      });
    }

    async function loadModel(modelKey, options) {
      var key = modelKey || "instant";
      var spec = MODELS[key];
      if (!spec) {
        throw new Error("Unsupported AI model key: " + String(key));
      }
      if (key === "instant") {
        loadedModels.instant = { backend: "local-js", dtype: null, modelId: null };
        emitStatus({ type: "status", modelKey: "instant", status: "ready", backend: "local-js" });
        return { ready: true, modelKey: "instant", backend: "local-js" };
      }
      if (key === "chrome-builtin") {
        var cbi = await detectChromeBuiltIn();
        if (!cbi.available && !cbi.downloadable) {
          throw new Error("Chrome built-in AI is not available in this browser.");
        }
        loadedModels["chrome-builtin"] = {
          backend: "chrome-prompt-api",
          dtype: null,
          modelId: cbi.api
        };
        emitStatus({
          type: "status",
          modelKey: "chrome-builtin",
          status: "ready",
          backend: "chrome-prompt-api"
        });
        return {
          ready: true,
          modelKey: "chrome-builtin",
          backend: "chrome-prompt-api",
          api: cbi.api
        };
      }
      return sendRequest(
        { type: "load-model", modelKey: key },
        {
          onProgress: options && options.onProgress,
          onStatus: options && options.onStatus
        }
      );
    }

    async function semanticRank(query, items, options) {
      var opts = options || {};
      var cleanQ = cleanSpace(query || "");
      var list = Array.isArray(items) ? items : [];
      if (!cleanQ || list.length === 0) {
        return {
          matches: [],
          cachedCount: 0,
          computedCount: 0,
          elapsedMs: 0,
          backend: "wasm",
          modelKey: "semantic"
        };
      }
      return sendRequest(
        {
          type: "semantic-rank",
          modelKey: "semantic",
          query: cleanQ,
          items: list,
          topK: typeof opts.topK === "number" ? opts.topK : 10,
          minScore: typeof opts.minScore === "number" ? opts.minScore : -1
        },
        {
          onProgress: opts.onProgress,
          onStatus: opts.onStatus
        }
      );
    }

    async function explain(query, matches, options) {
      var opts = options || {};
      var modelKey = opts.modelKey || "instant";
      var contextSummary = cleanSpace(opts.contextSummary || "");
      var fallbackOnError = opts.fallbackOnError !== false;
      var normalizedMatches = Array.isArray(matches)
        ? matches.slice(0, 3).map(normalizeMatch).filter(function (m) {
            return Boolean(m.citation || m.headline || m.summary);
          })
        : [];
      var t0 = Date.now();

      // Always guard against empty matches or deterministic instant mode with ZERO network cost
      if (modelKey === "instant" || normalizedMatches.length === 0) {
        var instantBrief = buildDeterministicBrief(query, normalizedMatches, contextSummary);
        return {
          text: instantBrief.text,
          brief: instantBrief,
          modelKey: "instant",
          backend: "local-js",
          grounded: true,
          fallbackUsed: modelKey !== "instant" && normalizedMatches.length === 0,
          fallbackReason:
            modelKey !== "instant" && normalizedMatches.length === 0 ? "no-verified-matches" : null,
          aborted: false,
          citedMatches: instantBrief.citations.map(function (c) {
            return c.citation;
          }),
          validation: {
            valid: true,
            grounded: normalizedMatches.length > 0,
            repetitionLoop: false,
            garbled: false,
            issues: [],
            citedMatches: instantBrief.citations.map(function (c) {
              return c.citation;
            }),
            ungroundedCitations: []
          },
          elapsedMs: Date.now() - t0
        };
      }

      // Chrome Built-in Prompt API fast-lane
      if (modelKey === "chrome-builtin") {
        abort();
        var ac = typeof AbortController === "function" ? new AbortController() : null;
        activeChromeAbort = ac;
        try {
          var rawChromeText = await runChromeBuiltInExplain(
            query,
            normalizedMatches,
            {
              contextSummary: contextSummary,
              onToken: function (tokEvt) {
                emitToken(tokEvt, opts.onToken);
              }
            },
            ac
          );
          var wasAborted = Boolean(ac && ac.signal && ac.signal.aborted);
          var check = validateGroundedOutput(rawChromeText, normalizedMatches);
          if (wasAborted && !check.valid) {
            var abortedBrief = buildDeterministicBrief(query, normalizedMatches, contextSummary);
            return {
              text: abortedBrief.text,
              brief: abortedBrief,
              partialText: check.cleanedText,
              modelKey: "chrome-builtin",
              backend: "chrome-prompt-api",
              grounded: true,
              fallbackUsed: true,
              fallbackReason: "aborted",
              aborted: true,
              citedMatches: abortedBrief.citations.map(function (c) { return c.citation; }),
              validation: check,
              elapsedMs: Date.now() - t0
            };
          }
          if (!check.valid) {
            var guardedBrief = buildDeterministicBrief(query, normalizedMatches, contextSummary);
            return {
              text: guardedBrief.text,
              brief: guardedBrief,
              rawText: check.cleanedText,
              modelKey: "chrome-builtin",
              backend: "chrome-prompt-api",
              grounded: true,
              fallbackUsed: true,
              fallbackReason: check.issues.join(","),
              aborted: false,
              citedMatches: guardedBrief.citations.map(function (c) { return c.citation; }),
              validation: check,
              elapsedMs: Date.now() - t0
            };
          }
          return {
            text: check.cleanedText,
            modelKey: "chrome-builtin",
            backend: "chrome-prompt-api",
            grounded: true,
            fallbackUsed: false,
            fallbackReason: null,
            aborted: wasAborted,
            citedMatches: check.citedMatches,
            validation: check,
            elapsedMs: Date.now() - t0
          };
        } catch (chromeErr) {
          if (!fallbackOnError) throw chromeErr;
          var fallbackBrief = buildDeterministicBrief(query, normalizedMatches, contextSummary);
          return {
            text: fallbackBrief.text,
            brief: fallbackBrief,
            modelKey: "chrome-builtin",
            backend: "local-js",
            grounded: true,
            fallbackUsed: true,
            fallbackReason: (chromeErr && chromeErr.message) ? chromeErr.message : String(chromeErr),
            aborted: Boolean(ac && ac.signal && ac.signal.aborted),
            citedMatches: fallbackBrief.citations.map(function (c) { return c.citation; }),
            elapsedMs: Date.now() - t0
          };
        } finally {
          if (activeChromeAbort === ac) {
            activeChromeAbort = null;
          }
        }
      }

      // Worker-backed small ONNX explainer (smollm2-135m / smollm2-360m)
      var targetModel =
        modelKey === "smollm2-360m" || modelKey === "smollm2-135m"
          ? modelKey
          : "smollm2-135m";

      try {
        var res = await sendRequest(
          {
            type: "explain",
            modelKey: targetModel,
            query: cleanSpace(query || ""),
            contextSummary: contextSummary,
            matches: normalizedMatches,
            maxNewTokens: typeof opts.maxNewTokens === "number" ? opts.maxNewTokens : 160
          },
          {
            onToken: opts.onToken,
            onProgress: opts.onProgress,
            onStatus: opts.onStatus
          }
        );

        if (res && res.aborted) {
          var abortBrief = buildDeterministicBrief(query, normalizedMatches, contextSummary);
          return {
            text: abortBrief.text,
            brief: abortBrief,
            partialText: res.partialText || "",
            modelKey: targetModel,
            backend: lastBackend,
            grounded: true,
            fallbackUsed: true,
            fallbackReason: "aborted",
            aborted: true,
            citedMatches: abortBrief.citations.map(function (c) { return c.citation; }),
            elapsedMs: Date.now() - t0
          };
        }

        // Strict post-generation anti-hallucination validation on the main controller too
        if (res && res.fallbackUsed) {
          var workerBrief = buildDeterministicBrief(query, normalizedMatches, contextSummary);
          return {
            text: workerBrief.text,
            brief: workerBrief,
            rawText: res.rawText || "",
            modelKey: targetModel,
            backend: res.backend || lastBackend,
            grounded: true,
            fallbackUsed: true,
            fallbackReason: res.fallbackReason || "worker-fallback",
            aborted: false,
            citedMatches: workerBrief.citations.map(function (c) { return c.citation; }),
            elapsedMs: res.elapsedMs != null ? res.elapsedMs : (Date.now() - t0)
          };
        }

        var validation = validateGroundedOutput(res ? res.text : "", normalizedMatches);
        if (!validation.valid) {
          var safeBrief = buildDeterministicBrief(query, normalizedMatches, contextSummary);
          return {
            text: safeBrief.text,
            brief: safeBrief,
            rawText: validation.cleanedText,
            modelKey: targetModel,
            backend: (res && res.backend) || lastBackend,
            grounded: true,
            fallbackUsed: true,
            fallbackReason: validation.issues.join(","),
            aborted: false,
            citedMatches: safeBrief.citations.map(function (c) { return c.citation; }),
            validation: validation,
            elapsedMs: (res && res.elapsedMs != null) ? res.elapsedMs : (Date.now() - t0)
          };
        }

        return {
          text: validation.cleanedText,
          modelKey: targetModel,
          backend: (res && res.backend) || lastBackend,
          grounded: true,
          fallbackUsed: false,
          fallbackReason: null,
          aborted: false,
          citedMatches: validation.citedMatches,
          validation: validation,
          elapsedMs: (res && res.elapsedMs != null) ? res.elapsedMs : (Date.now() - t0)
        };
      } catch (workerErr) {
        if (!fallbackOnError) throw workerErr;
        var errBrief = buildDeterministicBrief(query, normalizedMatches, contextSummary);
        return {
          text: errBrief.text,
          brief: errBrief,
          modelKey: targetModel,
          backend: "local-js",
          grounded: true,
          fallbackUsed: true,
          fallbackReason: (workerErr && workerErr.message) ? workerErr.message : String(workerErr),
          aborted: false,
          citedMatches: errBrief.citations.map(function (c) { return c.citation; }),
          elapsedMs: Date.now() - t0
        };
      }
    }

    function abort() {
      if (activeChromeAbort) {
        try {
          activeChromeAbort.abort();
        } catch (_err) {
          // Ignore abort errors
        }
      }
      if (activeExplain) {
        activeExplain.aborted = true;
        var targetId = activeExplain.reqId;
        if (worker) {
          try {
            worker.postMessage({ type: "abort", reqId: targetId });
          } catch (_err) {
            // Ignore postMessage failure
          }
        }
      }
    }

    async function clearCache() {
      abort();
      var deletedCaches = [];

      if (worker) {
        try {
          var res = await sendRequest({ type: "clear-cache" }, {});
          if (res && Array.isArray(res.deletedCaches)) {
            deletedCaches = res.deletedCaches.slice();
          }
        } catch (_err) {
          // Continue with direct Cache API cleanup
        }
      }

      var cacheStorage =
        typeof caches !== "undefined"
          ? caches
          : (root && root.caches ? root.caches : null);
      if (cacheStorage && typeof cacheStorage.keys === "function") {
        try {
          var names = await cacheStorage.keys();
          for (var i = 0; i < names.length; i++) {
            var name = names[i];
            if (name === "transformers-cache" || /transformers|huggingface|onnx/i.test(name)) {
              var ok = await cacheStorage.delete(name);
              if (ok && deletedCaches.indexOf(name) === -1) {
                deletedCaches.push(name);
              }
            }
          }
        } catch (_err) {
          // Ignore Cache API permission errors
        }
      }

      loadedModels = Object.create(null);
      emitStatus({ type: "status", status: "cache-cleared", deletedCaches: deletedCaches });
      return { cleared: true, deletedCaches: deletedCaches };
    }

    function terminate() {
      abort();
      if (worker) {
        try {
          worker.terminate();
        } catch (_err) {
          // Ignore terminate error
        }
        worker = null;
      }
      loadedModels = Object.create(null);
      settleAllPendingWithError(new Error("On-device AI client terminated."));
    }

    function getState() {
      return {
        workerActive: Boolean(worker),
        busy: Boolean(activeExplain || activeChromeAbort),
        loadedModels: Object.assign({}, loadedModels),
        lastBackend: lastBackend
      };
    }

    return {
      detectCapabilities: detectCapabilities,
      getState: getState,
      loadModel: loadModel,
      semanticRank: semanticRank,
      explain: explain,
      explainGrounded: explain,
      abort: abort,
      clearCache: clearCache,
      terminate: terminate
    };
  }

  return {
    MODELS: MODELS,
    SYSTEM_PROMPT: SYSTEM_PROMPT,
    MAX_PROMPT_CHARS: MAX_PROMPT_CHARS,
    DEFAULT_WORKER_URL: DEFAULT_WORKER_URL,
    VERDICT_LABELS: VERDICT_LABELS,
    detectCapabilities: detectCapabilities,
    normalizeMatch: normalizeMatch,
    buildGroundedPrompt: buildGroundedPrompt,
    buildDeterministicBrief: buildDeterministicBrief,
    detectRepetitionLoop: detectRepetitionLoop,
    validateGroundedOutput: validateGroundedOutput,
    createLocalAiClient: createLocalAiClient
  };
});
