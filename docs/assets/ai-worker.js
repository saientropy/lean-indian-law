/* ============================================================================
 * Lean Indian Law -- On-Device Small AI Web Worker (docs/assets/ai-worker.js)
 *
 * 100% FREE, zero-API-key, strictly-grounded local inference worker.
 *
 * Architectural Guarantees:
 *   1. ZERO network requests on load: Transformers.js v3 and ONNX model weights
 *      are dynamically imported ONLY when the user explicitly requests a model.
 *   2. 3 verified small HuggingFace ONNX models:
 *      - semantic     : Xenova/all-MiniLM-L6-v2 (q8, WASM, ~21 MB)
 *      - smollm2-135m : onnx-community/SmolLM2-135M-Instruct-ONNX-MHA
 *                       (q4f16 WebGPU ~112 MB / q8 WASM ~131 MB)
 *      - smollm2-360m : onnx-community/SmolLM2-360M-Instruct-ONNX
 *                       (q4f16 WebGPU ~259 MB / q8 WASM ~346 MB)
 *   3. Strict Anti-Hallucination Grounded RAG: generative models NEVER answer
 *      Indian law queries from raw memory; prompts are <= 1,100 chars built
 *      exclusively from retrieved Lean-verified facts.
 *   4. Live token streaming via TextStreamer, immediate abort via
 *      InterruptableStoppingCriteria + activeReqId, repetition-loop detection,
 *      automatic deterministic fallback on empty/garbled/looping output,
 *      graceful WebGPU -> WASM fallback, and Cache API cleanup.
 *   5. Dual compatibility: runs in browser Module Workers (`type: "module"`)
 *      and is cleanly checkable/importable in Node.js for unit testing.
 * ============================================================================ */

"use strict";

var TRANSFORMERS_CDN_URL = "https://cdn.jsdelivr.net/npm/@huggingface/transformers@3";

var SYSTEM_PROMPT =
  "You are a concise Indian citizen legal explainer. Answer ONLY from the VERIFIED INDIAN LAW FACTS below. Never invent any Act, section number, fine, or rule not written in the facts. Use 3 short plain-English points: 1) Direct Answer, 2) What the Law Says (cite exact Act & Section from facts), 3) Practical Next Step. Under 110 words.";

var MAX_PROMPT_CHARS = 1100;
var EMBEDDING_BATCH_SIZE = 16;
var MAX_EMBEDDING_CACHE = 2000;

var WORKER_MODELS = Object.freeze({
  semantic: Object.freeze({
    key: "semantic",
    task: "feature-extraction",
    modelId: "Xenova/all-MiniLM-L6-v2",
    preferWebGPU: false,
    webgpuDtype: "q8",
    wasmDtype: "q8",
    approxMB: Object.freeze({ webgpu: 21, wasm: 21 })
  }),
  "smollm2-135m": Object.freeze({
    key: "smollm2-135m",
    task: "text-generation",
    modelId: "onnx-community/SmolLM2-135M-Instruct-ONNX-MHA",
    preferWebGPU: true,
    webgpuDtype: "q4f16",
    wasmDtype: "q8",
    approxMB: Object.freeze({ webgpu: 112, wasm: 131 })
  }),
  "smollm2-360m": Object.freeze({
    key: "smollm2-360m",
    task: "text-generation",
    modelId: "onnx-community/SmolLM2-360M-Instruct-ONNX",
    preferWebGPU: true,
    webgpuDtype: "q4f16",
    wasmDtype: "q8",
    approxMB: Object.freeze({ webgpu: 259, wasm: 346 })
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

var state = {
  tf: null,
  tfLoader: null,
  webgpuOverride: null,
  pipelines: Object.create(null),
  loadingPromises: Object.create(null),
  embeddingCache: new Map(),
  activeReqId: null,
  activeStoppingCriteria: null,
  abortedReqIds: new Set()
};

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

function fastStringHash(str) {
  var s = String(str || "");
  var h = 2166136261;
  for (var i = 0; i < s.length; i++) {
    h ^= s.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return (h >>> 0).toString(36) + "_" + s.length;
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
    citation: cleanSpace(raw.citation || raw.law_citation || raw.act || ""),
    verdict: verdictRaw,
    headline: cleanSpace(raw.headline || raw.claim || raw.title || ""),
    summary: cleanSpace(
      raw.summary || raw.statutory_rule || raw.plainBody || raw.exactQuote || ""
    ),
    mandate: cleanSpace(raw.mandate || raw.sc_or_regulator_mandate || ""),
    whatToSay: cleanSpace(raw.whatToSay || raw.what_to_say || ""),
    doNot: cleanSpace(raw.doNot || raw.do_not || ""),
    officerPenalty: cleanSpace(raw.officerPenalty || raw.officer_penalty || ""),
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

/**
 * Builds a strictly <= 1,100 char grounded RAG user prompt from top 1-3
 * retrieved Lean-verified matches so small 135M/360M models stay fast and
 * never exceed tiny context budgets.
 */
function buildGroundedPrompt(query, matches) {
  var list = Array.isArray(matches)
    ? matches.slice(0, 3).map(normalizeMatch).filter(function (m) {
        return Boolean(m.citation || m.headline || m.summary);
      })
    : [];

  var cleanQuery = truncateAtWord(query || "Explain my legal position under these rules.", 140);
  var header = "QUESTION: " + cleanQuery + "\n\nVERIFIED INDIAN LAW FACTS:\n";
  var footer =
    "\nRespond using ONLY the facts above in 3 numbered points (Direct Answer, What the Law Says, Practical Next Step).";

  if (list.length === 0) {
    return truncateAtWord(
      header + "None retrieved.\n" + footer,
      MAX_PROMPT_CHARS
    );
  }

  var availableForFacts = MAX_PROMPT_CHARS - header.length - footer.length;
  var perMatchBudget = Math.max(180, Math.floor(availableForFacts / list.length) - 4);

  var factBlocks = [];
  for (var i = 0; i < list.length; i++) {
    var m = list[i];
    var parts = [];
    var label = formatVerdictLabel(m.verdict, m.isBinding);
    var headLine = "[" + (i + 1) + "] " + label;
    if (m.citation) headLine += " | Citation: " + truncateAtWord(m.citation, 120);
    parts.push(headLine);

    if (m.headline) {
      parts.push("Issue: " + truncateAtWord(m.headline, list.length === 1 ? 150 : 95));
    }
    if (m.summary) {
      var sumBudget = list.length === 1 ? 300 : (list.length === 2 ? 155 : 95);
      parts.push("Law: " + truncateAtWord(m.summary, sumBudget));
    }
    if (m.whatToSay && list.length <= 2) {
      parts.push("Say: " + truncateAtWord(m.whatToSay, list.length === 1 ? 170 : 85));
    } else if (m.whatToSay && list.length === 3) {
      parts.push("Step: " + truncateAtWord(m.whatToSay, 70));
    }
    if (m.doNot && list.length === 1) {
      parts.push("Avoid: " + truncateAtWord(m.doNot, 110));
    }
    if (m.officerPenalty && list.length === 1) {
      parts.push("Penalty: " + truncateAtWord(m.officerPenalty, 100));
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
 * Detects degenerate small-model repetition loops:
 * - Any 6+ word n-gram occurring 3+ times
 * - Any 3-5 word phrase repeating consecutively 3+ times
 * - Any clause (>= 22 chars) occurring 3+ times
 * - Repeated character/symbol flooding (8+ identical non-space chars)
 * - Collapsed unique-word ratio on longer text
 */
function detectRepetitionLoop(text) {
  var raw = String(text || "");
  if (!raw.trim()) {
    return { isLoop: false, reason: null, snippet: "" };
  }

  // 1. Character/symbol flooding (e.g. "........" or "########" or "aaaaaaaa")
  var charFlood = raw.match(/([^\s])\1{7,}/);
  if (charFlood) {
    return { isLoop: true, reason: "char-flood", snippet: charFlood[0].slice(0, 24) };
  }

  // Normalize words for n-gram detection
  var normalized = raw
    .toLowerCase()
    .replace(/[^a-z0-9\s]/g, " ")
    .replace(/\s+/g, " ")
    .trim();
  if (!normalized) {
    return { isLoop: false, reason: null, snippet: "" };
  }
  var words = normalized.split(" ");

  // 2. Same 6+ word n-gram appearing 3+ times anywhere in output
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

  // 3. Consecutive repetition of a 3..5 word phrase 3+ times in a row
  for (var span = 3; span <= 5; span++) {
    if (words.length < span * 3) continue;
    for (var j = 0; j <= words.length - span * 3; j++) {
      var matchAll = true;
      for (var k = 0; k < span; k++) {
        if (
          words[j + k] !== words[j + span + k] ||
          words[j + k] !== words[j + span * 2 + k]
        ) {
          matchAll = false;
          break;
        }
      }
      if (matchAll) {
        return {
          isLoop: true,
          reason: "consecutive-phrase-loop",
          snippet: words.slice(j, j + span).join(" ")
        };
      }
    }
  }

  // 4. Same sentence/clause (>= 22 chars) repeated 3+ times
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

  // 5. Severe vocabulary collapse on longer outputs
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

function cleanModelText(raw) {
  var s = String(raw == null ? "" : raw);
  // Remove leaked ChatML or special tokens if a tokenizer leaves them behind
  s = s.replace(/<\|(?:im_start|im_end|endoftext|assistant|user|system)\|>/gi, "");
  s = s.replace(/^\s*(?:assistant|system|user)\s*:\s*/i, "");
  s = s.replace(/\r\n?/g, "\n").replace(/[ \t]+\n/g, "\n").replace(/\n{3,}/g, "\n\n").trim();
  return s;
}

function isGarbledText(text) {
  var s = cleanModelText(text);
  if (s.length < 24) return true;
  if (/\uFFFD/.test(s)) return true;
  if (/VERIFIED INDIAN LAW FACTS:/i.test(s)) return true;
  var letters = (s.match(/[A-Za-z]/g) || []).length;
  if (letters < 14) return true;
  var nonSpace = s.replace(/\s+/g, "").length;
  if (nonSpace > 0 && letters / nonSpace < 0.48) return true;
  return false;
}

function extractGeneratedText(result, streamedText) {
  var extracted = "";
  if (typeof result === "string") {
    extracted = result;
  } else if (Array.isArray(result) && result.length > 0) {
    var first = result[0];
    if (typeof first === "string") {
      extracted = first;
    } else if (first && typeof first === "object") {
      var gt = first.generated_text;
      if (typeof gt === "string") {
        extracted = gt;
      } else if (Array.isArray(gt)) {
        for (var i = gt.length - 1; i >= 0; i--) {
          if (gt[i] && gt[i].role === "assistant" && typeof gt[i].content === "string") {
            extracted = gt[i].content;
            break;
          }
        }
        if (!extracted && gt.length > 0 && gt[gt.length - 1] && typeof gt[gt.length - 1].content === "string") {
          extracted = gt[gt.length - 1].content;
        }
      } else if (gt && typeof gt === "object" && typeof gt.content === "string") {
        extracted = gt.content;
      }
    }
  } else if (result && typeof result === "object" && typeof result.generated_text === "string") {
    extracted = result.generated_text;
  }

  var cleanedExtracted = cleanModelText(extracted);
  var cleanedStreamed = cleanModelText(streamedText);
  if (cleanedExtracted.length >= cleanedStreamed.length && cleanedExtracted.length > 0) {
    return cleanedExtracted;
  }
  return cleanedStreamed || cleanedExtracted;
}

function buildWorkerFallbackBrief(query, matches) {
  var list = Array.isArray(matches)
    ? matches.slice(0, 3).map(normalizeMatch).filter(function (m) {
        return Boolean(m.citation || m.headline || m.summary);
      })
    : [];

  if (list.length === 0) {
    return (
      "1) Direct Answer: No verified Indian statutory rule was retrieved for this query.\n" +
      "2) What the Law Says: Try shorter legal keywords or switch jurisdiction in All Laws to locate the exact Act and Section.\n" +
      "3) Practical Next Step: Review the exact statute text before taking legal action."
    );
  }

  var primary = list[0];
  var verdictLabel = formatVerdictLabel(primary.verdict, primary.isBinding);
  var direct = verdictLabel;
  if (primary.headline) {
    direct += " -- " + primary.headline;
  }
  if (primary.isBinding === false) {
    direct += " (Advisory report, non-binding).";
  }

  var citations = [];
  for (var i = 0; i < list.length; i++) {
    if (list[i].citation && citations.indexOf(list[i].citation) === -1) {
      citations.push(list[i].citation);
    }
  }
  var lawLine = citations.length > 0 ? citations.join("; ") : "Retrieved Indian statutory provision";
  if (primary.summary) {
    lawLine += ". " + truncateAtWord(primary.summary, 240);
  }

  var nextStepParts = [];
  if (primary.whatToSay) {
    nextStepParts.push("What to say: " + truncateAtWord(primary.whatToSay, 190));
  }
  if (primary.doNot) {
    nextStepParts.push("Avoid: " + truncateAtWord(primary.doNot, 140));
  }
  if (nextStepParts.length === 0) {
    nextStepParts.push("Cite the exact Act and section above in writing and keep timestamped records.");
  }

  return (
    "1) Direct Answer: " + direct + "\n" +
    "2) What the Law Says: " + lawLine + "\n" +
    "3) Practical Next Step: " + nextStepParts.join(" ")
  );
}

function extractCitedMatches(text, matches) {
  var lower = String(text || "").toLowerCase();
  var cited = [];
  for (var i = 0; i < matches.length; i++) {
    var m = matches[i];
    if (!m.citation) continue;
    var citLower = m.citation.toLowerCase();
    var matched = false;
    if (lower.indexOf(citLower) !== -1) {
      matched = true;
    } else {
      var secNums = citLower.match(/\b\d+[a-z]?\b/g) || [];
      var actWords = citLower
        .replace(/\b(?:act|the|of|and|rules?|rule|section|sec|art|article|india|indian|central|state|19\d\d|20\d\d)\b/g, " ")
        .match(/[a-z]{3,}/g) || [];
      var numHit = false;
      for (var ni = 0; ni < secNums.length; ni++) {
        if (/^(?:19|20)\d{2}$/.test(secNums[ni])) continue;
        var re = new RegExp("\\b" + secNums[ni].replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + "\\b");
        if (re.test(lower)) {
          numHit = true;
          break;
        }
      }
      var wordHit = false;
      for (var wi = 0; wi < actWords.length; wi++) {
        if (lower.indexOf(actWords[wi]) !== -1) {
          wordHit = true;
          break;
        }
      }
      if (numHit || wordHit) matched = true;
    }
    if (matched && cited.indexOf(m.citation) === -1) {
      cited.push(m.citation);
    }
  }
  return cited;
}

async function detectWebGPU() {
  if (typeof state.webgpuOverride === "boolean") {
    return state.webgpuOverride;
  }
  try {
    if (
      typeof navigator === "undefined" ||
      !navigator.gpu ||
      typeof navigator.gpu.requestAdapter !== "function"
    ) {
      return false;
    }
    var adapter = await navigator.gpu.requestAdapter();
    return Boolean(adapter);
  } catch (_err) {
    return false;
  }
}

async function ensureTransformers() {
  if (state.tf) return state.tf;
  if (typeof state.tfLoader === "function") {
    state.tf = await state.tfLoader();
  } else {
    state.tf = await import(TRANSFORMERS_CDN_URL);
  }
  if (state.tf && state.tf.env) {
    state.tf.env.allowLocalModels = false;
    state.tf.env.useBrowserCache = true;
  }
  return state.tf;
}

async function disposePipelineEntry(entry) {
  if (!entry || !entry.pipe) return;
  try {
    if (typeof entry.pipe.dispose === "function") {
      await entry.pipe.dispose();
    }
  } catch (_err) {
    // Best-effort resource cleanup
  }
}

async function disposeOtherLlms(keepKey) {
  var keys = Object.keys(state.pipelines);
  for (var i = 0; i < keys.length; i++) {
    var k = keys[i];
    if (k === keepKey || k === "semantic") continue;
    var entry = state.pipelines[k];
    delete state.pipelines[k];
    await disposePipelineEntry(entry);
  }
}

function makeProgressTracker(modelKey, reqId, emit) {
  var files = Object.create(null);
  return function progressCallback(info) {
    if (!info || typeof info !== "object") return;
    var file = info.file || info.name || "";
    var progress = typeof info.progress === "number" ? Math.max(0, Math.min(100, info.progress)) : null;
    var loaded = typeof info.loaded === "number" ? info.loaded : null;
    var total = typeof info.total === "number" ? info.total : null;

    if (file) {
      var rec = files[file] || { loaded: 0, total: 0, progress: 0 };
      if (loaded !== null) rec.loaded = loaded;
      if (total !== null && total > 0) rec.total = total;
      if (progress !== null) rec.progress = progress;
      if (info.status === "done") {
        rec.progress = 100;
        if (rec.total > 0) rec.loaded = rec.total;
      }
      files[file] = rec;
    }

    var sumLoaded = 0;
    var sumTotal = 0;
    var sumPct = 0;
    var fileKeys = Object.keys(files);
    for (var i = 0; i < fileKeys.length; i++) {
      var f = files[fileKeys[i]];
      if (f.total > 0) {
        sumLoaded += f.loaded;
        sumTotal += f.total;
      }
      sumPct += f.progress;
    }
    var overallProgress = null;
    if (sumTotal > 0) {
      overallProgress = Math.max(0, Math.min(100, (sumLoaded / sumTotal) * 100));
    } else if (fileKeys.length > 0) {
      overallProgress = Math.max(0, Math.min(100, sumPct / fileKeys.length));
    } else if (progress !== null) {
      overallProgress = progress;
    }

    emit({
      type: "progress",
      reqId: reqId || null,
      modelKey: modelKey,
      status: info.status || "progress",
      file: file,
      progress: progress,
      loaded: loaded,
      total: total,
      overallProgress: overallProgress !== null ? Math.round(overallProgress * 10) / 10 : null
    });
  };
}

async function loadPipeline(modelKey, emit, reqId, options) {
  var opts = options || {};
  var spec = WORKER_MODELS[modelKey];
  if (!spec) {
    throw new Error("Unknown on-device model key: " + String(modelKey));
  }

  if (!opts.forceWasm && state.pipelines[modelKey]) {
    return state.pipelines[modelKey];
  }

  if (!opts.forceWasm && state.loadingPromises[modelKey]) {
    return state.loadingPromises[modelKey];
  }

  var loaderPromise = (async function () {
    emit({
      type: "status",
      reqId: reqId || null,
      modelKey: modelKey,
      status: "loading",
      modelId: spec.modelId
    });

    var tf = await ensureTransformers();
    var hasWebGPU = opts.forceWasm ? false : (spec.preferWebGPU ? await detectWebGPU() : false);
    var device = hasWebGPU ? "webgpu" : "wasm";
    var dtype = hasWebGPU ? spec.webgpuDtype : spec.wasmDtype;
    var progressCb = makeProgressTracker(modelKey, reqId, emit);

    if (spec.task === "text-generation") {
      await disposeOtherLlms(modelKey);
    }

    var pipe = null;
    var actualDevice = device;
    var actualDtype = dtype;

    try {
      pipe = await tf.pipeline(spec.task, spec.modelId, {
        dtype: dtype,
        device: device,
        progress_callback: progressCb
      });
    } catch (initErr) {
      if (device === "webgpu") {
        // Graceful WebGPU -> WASM automatic retry once
        emit({
          type: "status",
          reqId: reqId || null,
          modelKey: modelKey,
          status: "fallback-wasm",
          backend: "wasm",
          reason: (initErr && initErr.message) ? initErr.message : String(initErr)
        });
        actualDevice = "wasm";
        actualDtype = spec.wasmDtype || "q8";
        pipe = await tf.pipeline(spec.task, spec.modelId, {
          dtype: actualDtype,
          device: "wasm",
          progress_callback: makeProgressTracker(modelKey, reqId, emit)
        });
      } else {
        throw initErr;
      }
    }

    var entry = {
      key: modelKey,
      task: spec.task,
      modelId: spec.modelId,
      pipe: pipe,
      backend: actualDevice,
      dtype: actualDtype,
      loadedAt: Date.now()
    };
    state.pipelines[modelKey] = entry;

    emit({
      type: "status",
      reqId: reqId || null,
      modelKey: modelKey,
      status: "ready",
      backend: actualDevice,
      dtype: actualDtype,
      modelId: spec.modelId
    });

    return entry;
  })();

  state.loadingPromises[modelKey] = loaderPromise;
  try {
    return await loaderPromise;
  } finally {
    if (state.loadingPromises[modelKey] === loaderPromise) {
      delete state.loadingPromises[modelKey];
    }
  }
}

function l2NormalizeVector(arr) {
  var vec = arr instanceof Float32Array ? arr : Float32Array.from(arr);
  var sumSq = 0;
  for (var i = 0; i < vec.length; i++) {
    sumSq += vec[i] * vec[i];
  }
  if (sumSq <= 0) return vec;
  var norm = Math.sqrt(sumSq);
  if (Math.abs(norm - 1) < 1e-4) return vec;
  var out = new Float32Array(vec.length);
  for (var j = 0; j < vec.length; j++) {
    out[j] = vec[j] / norm;
  }
  return out;
}

function extractVectorsFromTensor(tensor, expectedCount) {
  if (!tensor) return [];
  if (Array.isArray(tensor)) {
    if (tensor.length > 0 && typeof tensor[0] === "number") {
      return [l2NormalizeVector(tensor)];
    }
    return tensor.map(l2NormalizeVector);
  }
  if (tensor.data && Array.isArray(tensor.dims)) {
    var dims = tensor.dims;
    var data = tensor.data;
    if (dims.length === 1) {
      var singleVec = data.buffer
        ? new Float32Array(data.buffer, data.byteOffset || 0, dims[0])
        : Float32Array.from(data.slice(0, dims[0]));
      return [l2NormalizeVector(singleVec)];
    }
    if (dims.length >= 2) {
      var rows = dims[0];
      var cols = dims[dims.length - 1];
      var out = new Array(rows);
      for (var r = 0; r < rows; r++) {
        var start = r * cols;
        var slice = new Float32Array(cols);
        for (var c = 0; c < cols; c++) {
          slice[c] = data[start + c];
        }
        out[r] = l2NormalizeVector(slice);
      }
      return out;
    }
  }
  if (typeof tensor.tolist === "function") {
    var raw = tensor.tolist();
    if (Array.isArray(raw) && raw.length > 0 && typeof raw[0] === "number") {
      return [l2NormalizeVector(raw)];
    }
    if (Array.isArray(raw)) {
      return raw.map(l2NormalizeVector);
    }
  }
  if (expectedCount === 1 && tensor.data) {
    return [l2NormalizeVector(tensor.data)];
  }
  return [];
}

function cosineSimilarity(vecA, vecB) {
  if (!vecA || !vecB) return 0;
  var len = Math.min(vecA.length, vecB.length);
  if (len === 0) return 0;
  var dot = 0;
  for (var i = 0; i < len; i++) {
    dot += vecA[i] * vecB[i];
  }
  return dot;
}

function setCachedEmbedding(cacheKey, vector) {
  if (state.embeddingCache.has(cacheKey)) {
    state.embeddingCache.delete(cacheKey);
  } else if (state.embeddingCache.size >= MAX_EMBEDDING_CACHE) {
    var oldest = state.embeddingCache.keys().next();
    if (!oldest.done) {
      state.embeddingCache.delete(oldest.value);
    }
  }
  state.embeddingCache.set(cacheKey, vector);
}

async function computeEmbeddings(extractor, texts) {
  if (!texts || texts.length === 0) return [];
  var allVectors = [];
  for (var start = 0; start < texts.length; start += EMBEDDING_BATCH_SIZE) {
    var batch = texts.slice(start, start + EMBEDDING_BATCH_SIZE);
    var input = batch.length === 1 ? batch[0] : batch;
    var tensor = await extractor(input, { pooling: "mean", normalize: true });
    var vecs = extractVectorsFromTensor(tensor, batch.length);
    for (var i = 0; i < vecs.length; i++) {
      allVectors.push(vecs[i]);
    }
  }
  return allVectors;
}

async function handleSemanticRank(msg, emit) {
  var reqId = msg.reqId;
  var query = cleanSpace(msg.query || "");
  var items = Array.isArray(msg.items) ? msg.items : [];
  var topK = typeof msg.topK === "number" && msg.topK > 0 ? Math.floor(msg.topK) : 10;
  var minScore = typeof msg.minScore === "number" ? msg.minScore : -1;
  var t0 = Date.now();

  if (!query || items.length === 0) {
    emit({
      type: "semantic-result",
      reqId: reqId,
      modelKey: "semantic",
      backend: "wasm",
      cachedCount: 0,
      computedCount: 0,
      elapsedMs: Date.now() - t0,
      matches: []
    });
    return;
  }

  var entry = await loadPipeline("semantic", emit, reqId);
  var extractor = entry.pipe;

  var resolvedVectors = new Array(items.length);
  var toComputeIndices = [];
  var toComputeTexts = [];
  var toComputeKeys = [];
  var cachedCount = 0;

  for (var i = 0; i < items.length; i++) {
    var item = items[i];
    if (!item) continue;
    var id = String(item.id != null ? item.id : i);
    if (item.embedding && item.embedding.length > 0) {
      resolvedVectors[i] = l2NormalizeVector(item.embedding);
      cachedCount++;
      continue;
    }
    var itemText = cleanSpace(item.text || item.claim || item.headline || "");
    if (!itemText) continue;
    var cacheKey = id + "::" + fastStringHash(itemText);
    if (state.embeddingCache.has(cacheKey)) {
      resolvedVectors[i] = state.embeddingCache.get(cacheKey);
      cachedCount++;
    } else {
      toComputeIndices.push(i);
      toComputeTexts.push(truncateAtWord(itemText, 512));
      toComputeKeys.push(cacheKey);
    }
  }

  if (toComputeTexts.length > 0) {
    var newVectors = await computeEmbeddings(extractor, toComputeTexts);
    for (var j = 0; j < toComputeIndices.length; j++) {
      if (newVectors[j]) {
        resolvedVectors[toComputeIndices[j]] = newVectors[j];
        setCachedEmbedding(toComputeKeys[j], newVectors[j]);
      }
    }
  }

  // Embed the user's single query sentence
  var qVecs = await computeEmbeddings(extractor, [truncateAtWord(query, 320)]);
  var queryVec = qVecs[0];

  var scored = [];
  if (queryVec) {
    for (var k = 0; k < items.length; k++) {
      var vec = resolvedVectors[k];
      if (!vec) continue;
      var score = cosineSimilarity(queryVec, vec);
      if (score >= minScore) {
        scored.push({
          id: String(items[k].id != null ? items[k].id : k),
          score: Math.round(score * 10000) / 10000
        });
      }
    }
  }

  scored.sort(function (a, b) {
    return b.score - a.score;
  });

  emit({
    type: "semantic-result",
    reqId: reqId,
    modelKey: "semantic",
    backend: entry.backend,
    cachedCount: cachedCount,
    computedCount: toComputeTexts.length,
    elapsedMs: Date.now() - t0,
    matches: scored.slice(0, topK)
  });
}

function interruptActiveGeneration(targetReqId) {
  if (targetReqId != null) {
    state.abortedReqIds.add(targetReqId);
    if (state.abortedReqIds.size > 64) {
      var first = state.abortedReqIds.values().next();
      if (!first.done) state.abortedReqIds.delete(first.value);
    }
  } else if (state.activeReqId != null) {
    state.abortedReqIds.add(state.activeReqId);
  }
  if (
    state.activeStoppingCriteria &&
    typeof state.activeStoppingCriteria.interrupt === "function"
  ) {
    try {
      state.activeStoppingCriteria.interrupt();
    } catch (_err) {
      // Ignore stopping criteria error
    }
  }
  if (targetReqId == null || state.activeReqId === targetReqId) {
    state.activeReqId = null;
  }
}

async function runGroundedGeneration(entry, messages, reqId, modelKey, maxNewTokens, emit) {
  var tf = await ensureTransformers();
  var pipe = entry.pipe;
  var streamedText = "";
  var loopDetected = false;
  var loopReason = null;

  var stoppingCriteria = null;
  var stoppingList = null;
  if (tf && typeof tf.InterruptableStoppingCriteria === "function") {
    stoppingCriteria = new tf.InterruptableStoppingCriteria();
    state.activeStoppingCriteria = stoppingCriteria;
    if (typeof tf.StoppingCriteriaList === "function") {
      stoppingList = new tf.StoppingCriteriaList();
      stoppingList.push(stoppingCriteria);
    } else {
      stoppingList = [stoppingCriteria];
    }
  }

  var streamer = null;
  if (tf && typeof tf.TextStreamer === "function" && pipe && pipe.tokenizer) {
    streamer = new tf.TextStreamer(pipe.tokenizer, {
      skip_prompt: true,
      skip_special_tokens: true,
      callback_function: function onToken(rawTok) {
        if (
          loopDetected ||
          state.activeReqId !== reqId ||
          state.abortedReqIds.has(reqId)
        ) {
          if (stoppingCriteria && typeof stoppingCriteria.interrupt === "function") {
            stoppingCriteria.interrupt();
          }
          return;
        }
        var tok = String(rawTok == null ? "" : rawTok).replace(
          /<\|(?:im_start|im_end|endoftext)\|>/gi,
          ""
        );
        if (!tok) return;
        streamedText += tok;
        var loopCheck = detectRepetitionLoop(streamedText);
        if (loopCheck.isLoop) {
          loopDetected = true;
          loopReason = loopCheck.reason;
          if (stoppingCriteria && typeof stoppingCriteria.interrupt === "function") {
            stoppingCriteria.interrupt();
          }
          return;
        }
        emit({
          type: "token",
          reqId: reqId,
          modelKey: modelKey,
          token: tok,
          fullText: streamedText
        });
      }
    });
  }

  var genOpts = {
    max_new_tokens: maxNewTokens,
    do_sample: false,
    repetition_penalty: 1.18,
    return_full_text: false
  };
  if (streamer) genOpts.streamer = streamer;
  if (stoppingList) genOpts.stopping_criteria = stoppingList;

  var result = await pipe(messages, genOpts);
  return {
    result: result,
    streamedText: streamedText,
    loopDetected: loopDetected,
    loopReason: loopReason
  };
}

async function handleExplain(msg, emit) {
  var reqId = msg.reqId;
  var query = cleanSpace(msg.query || "");
  var modelKey = WORKER_MODELS[msg.modelKey] && WORKER_MODELS[msg.modelKey].task === "text-generation"
    ? msg.modelKey
    : "smollm2-135m";
  var maxNewTokens =
    typeof msg.maxNewTokens === "number" && msg.maxNewTokens >= 64 && msg.maxNewTokens <= 220
      ? Math.floor(msg.maxNewTokens)
      : 160;
  var rawMatches = Array.isArray(msg.matches) ? msg.matches.slice(0, 3) : [];
  var normalizedMatches = rawMatches.map(normalizeMatch).filter(function (m) {
    return Boolean(m.citation || m.headline || m.summary);
  });
  var t0 = Date.now();

  // Never allow the small model to invent Indian law when zero matches were retrieved
  if (normalizedMatches.length === 0) {
    emit({
      type: "explain-result",
      reqId: reqId,
      modelKey: modelKey,
      backend: "deterministic-guard",
      text: buildWorkerFallbackBrief(query, []),
      grounded: true,
      fallbackUsed: true,
      fallbackReason: "no-verified-matches",
      loopDetected: false,
      citedMatches: [],
      elapsedMs: Date.now() - t0
    });
    return;
  }

  // Interrupt any previous in-flight generation so requests never collide
  if (state.activeReqId != null && state.activeReqId !== reqId) {
    interruptActiveGeneration(state.activeReqId);
  }
  state.abortedReqIds.delete(reqId);
  state.activeReqId = reqId;

  var userPrompt = buildGroundedPrompt(query, normalizedMatches);
  var messages = [
    { role: "system", content: SYSTEM_PROMPT },
    { role: "user", content: userPrompt }
  ];

  var entry = await loadPipeline(modelKey, emit, reqId);
  if (state.abortedReqIds.has(reqId)) {
    return;
  }
  if (state.activeReqId !== reqId) {
    emit({ type: "aborted", reqId: reqId, modelKey: modelKey });
    return;
  }

  var runOut = null;
  try {
    runOut = await runGroundedGeneration(entry, messages, reqId, modelKey, maxNewTokens, emit);
  } catch (genErr) {
    if (state.abortedReqIds.has(reqId)) {
      return;
    }
    if (state.activeReqId !== reqId) {
      emit({ type: "aborted", reqId: reqId, modelKey: modelKey });
      return;
    }
    // Runtime WebGPU failure (e.g. missing shader-f16 execution support): fallback once to WASM q8
    if (entry.backend === "webgpu") {
      var prevEntry = state.pipelines[modelKey];
      delete state.pipelines[modelKey];
      await disposePipelineEntry(prevEntry);
      emit({
        type: "status",
        reqId: reqId,
        modelKey: modelKey,
        status: "fallback-wasm",
        backend: "wasm",
        reason: (genErr && genErr.message) ? genErr.message : String(genErr)
      });
      entry = await loadPipeline(modelKey, emit, reqId, { forceWasm: true });
      if (state.abortedReqIds.has(reqId)) {
        return;
      }
      if (state.activeReqId !== reqId) {
        emit({ type: "aborted", reqId: reqId, modelKey: modelKey });
        return;
      }
      runOut = await runGroundedGeneration(entry, messages, reqId, modelKey, maxNewTokens, emit);
    } else {
      throw genErr;
    }
  } finally {
    if (state.activeReqId === reqId) {
      state.activeReqId = null;
      state.activeStoppingCriteria = null;
    }
  }

  if (state.abortedReqIds.has(reqId)) {
    return;
  }

  var finalText = extractGeneratedText(runOut.result, runOut.streamedText);
  var postLoop = detectRepetitionLoop(finalText);
  var isLoop = Boolean(runOut.loopDetected || postLoop.isLoop);
  var garbled = isGarbledText(finalText);

  if (isLoop || garbled) {
    var fallbackReason = isLoop
      ? ("repetition-loop:" + (runOut.loopReason || postLoop.reason || "detected"))
      : "empty-or-garbled-output";
    var fallbackText = buildWorkerFallbackBrief(query, normalizedMatches);
    emit({
      type: "explain-result",
      reqId: reqId,
      modelKey: modelKey,
      backend: entry.backend,
      text: fallbackText,
      rawText: finalText,
      grounded: true,
      fallbackUsed: true,
      fallbackReason: fallbackReason,
      loopDetected: isLoop,
      citedMatches: normalizedMatches.map(function (m) { return m.citation; }).filter(Boolean),
      elapsedMs: Date.now() - t0
    });
    return;
  }

  emit({
    type: "explain-result",
    reqId: reqId,
    modelKey: modelKey,
    backend: entry.backend,
    text: finalText,
    grounded: true,
    fallbackUsed: false,
    fallbackReason: null,
    loopDetected: false,
    citedMatches: extractCitedMatches(finalText, normalizedMatches),
    elapsedMs: Date.now() - t0
  });
}

async function handleClearCache(msg, emit) {
  var reqId = msg.reqId;
  interruptActiveGeneration(null);
  state.embeddingCache.clear();

  var keys = Object.keys(state.pipelines);
  for (var i = 0; i < keys.length; i++) {
    var entry = state.pipelines[keys[i]];
    delete state.pipelines[keys[i]];
    await disposePipelineEntry(entry);
  }
  state.loadingPromises = Object.create(null);

  var deletedCaches = [];
  if (typeof caches !== "undefined" && typeof caches.keys === "function") {
    var names = await caches.keys();
    for (var j = 0; j < names.length; j++) {
      var name = names[j];
      if (name === "transformers-cache" || /transformers|huggingface|onnx/i.test(name)) {
        var deleted = await caches.delete(name);
        if (deleted) deletedCaches.push(name);
      }
    }
  }

  emit({
    type: "cache-cleared",
    reqId: reqId,
    deletedCaches: deletedCaches
  });
}

async function handleMessage(msg, emit) {
  if (!msg || typeof msg !== "object") return;
  var type = msg.type;
  var reqId = msg.reqId != null ? msg.reqId : null;

  try {
    if (type === "ping" || type === "status") {
      var loaded = {};
      var pKeys = Object.keys(state.pipelines);
      for (var i = 0; i < pKeys.length; i++) {
        var e = state.pipelines[pKeys[i]];
        loaded[pKeys[i]] = {
          backend: e.backend,
          dtype: e.dtype,
          modelId: e.modelId
        };
      }
      emit({
        type: "status",
        reqId: reqId,
        status: "idle",
        loadedModels: loaded,
        cachedEmbeddings: state.embeddingCache.size,
        webgpu: await detectWebGPU()
      });
      return;
    }

    if (type === "abort") {
      var targetId = reqId != null ? reqId : state.activeReqId;
      interruptActiveGeneration(targetId);
      emit({
        type: "aborted",
        reqId: targetId
      });
      return;
    }

    if (type === "load-model") {
      var modelKey = msg.modelKey || "smollm2-135m";
      var loadedEntry = await loadPipeline(modelKey, emit, reqId);
      emit({
        type: "model-loaded",
        reqId: reqId,
        modelKey: modelKey,
        backend: loadedEntry.backend,
        dtype: loadedEntry.dtype,
        modelId: loadedEntry.modelId
      });
      return;
    }

    if (type === "semantic-rank") {
      await handleSemanticRank(msg, emit);
      return;
    }

    if (type === "explain") {
      await handleExplain(msg, emit);
      return;
    }

    if (type === "clear-cache") {
      await handleClearCache(msg, emit);
      return;
    }

    emit({
      type: "error",
      reqId: reqId,
      forType: type,
      message: "Unknown AI worker message type: " + String(type)
    });
  } catch (err) {
    emit({
      type: "error",
      reqId: reqId,
      forType: type,
      modelKey: msg.modelKey || null,
      message: (err && err.message) ? err.message : String(err)
    });
  }
}

function handleWorkerMessage(event) {
  handleMessage(event && event.data, function post(payload) {
    self.postMessage(payload);
  });
}

if (
  typeof self !== "undefined" &&
  typeof self.postMessage === "function" &&
  typeof window === "undefined"
) {
  self.onmessage = handleWorkerMessage;
}

function resetWorkerStateForTests(hooks) {
  state.tf = null;
  state.tfLoader = hooks && typeof hooks.tfLoader === "function" ? hooks.tfLoader : null;
  state.webgpuOverride = hooks && typeof hooks.webgpuOverride === "boolean" ? hooks.webgpuOverride : null;
  state.pipelines = Object.create(null);
  state.loadingPromises = Object.create(null);
  state.embeddingCache = new Map();
  state.activeReqId = null;
  state.activeStoppingCriteria = null;
  state.abortedReqIds = new Set();
}

if (typeof module !== "undefined" && module.exports) {
  module.exports = {
    TRANSFORMERS_CDN_URL: TRANSFORMERS_CDN_URL,
    SYSTEM_PROMPT: SYSTEM_PROMPT,
    MAX_PROMPT_CHARS: MAX_PROMPT_CHARS,
    WORKER_MODELS: WORKER_MODELS,
    normalizeMatch: normalizeMatch,
    buildGroundedPrompt: buildGroundedPrompt,
    detectRepetitionLoop: detectRepetitionLoop,
    cleanModelText: cleanModelText,
    isGarbledText: isGarbledText,
    buildWorkerFallbackBrief: buildWorkerFallbackBrief,
    cosineSimilarity: cosineSimilarity,
    l2NormalizeVector: l2NormalizeVector,
    extractVectorsFromTensor: extractVectorsFromTensor,
    handleMessage: handleMessage,
    resetWorkerStateForTests: resetWorkerStateForTests
  };
}
