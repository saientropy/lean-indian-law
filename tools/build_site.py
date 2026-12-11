#!/usr/bin/env python3
"""Production build, cache-bust stamping, and 15-point Anti-Slop Gate (AS-01..AS-15) for docs/.

Usage:
    python3 tools/build_site.py                 # Stamp ?v=<hash> and run all quality gates
    python3 tools/build_site.py --rebuild-data  # Rebuild docs/data/* first via build_global_index.py
    python3 tools/build_site.py --check-only    # Verify all gates without modifying any file

Deterministic & idempotent:
    Computes an 8-char SHA-256 content hash over docs/assets/styles.css,
    docs/assets/upi-rti.js, docs/assets/search-worker.js, and normalized
    docs/assets/app.js, then stamps ?v=<hash> into docs/index.html and
    docs/assets/app.js without altering HTML structure.

Exits non-zero if ANY production or AS-01..AS-15 anti-slop gate fails.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import html.parser
import json
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT / "docs"
ASSETS_DIR = DOCS_DIR / "assets"
DATA_DIR = DOCS_DIR / "data"

INDEX_HTML = DOCS_DIR / "index.html"
ERR_404_HTML = DOCS_DIR / "404.html"
STYLES_CSS = ASSETS_DIR / "styles.css"
UPI_JS = ASSETS_DIR / "upi-rti.js"
ADVISOR_JS = ASSETS_DIR / "context-advisor.js"
LOCAL_AI_JS = ASSETS_DIR / "local-ai.js"
APP_JS = ASSETS_DIR / "app.js"
WORKER_JS = ASSETS_DIR / "search-worker.js"
AI_WORKER_JS = ASSETS_DIR / "ai-worker.js"
SW_JS = DOCS_DIR / "sw.js"
MANIFEST_WEB = DOCS_DIR / "manifest.webmanifest"

RULES_JSON = DATA_DIR / "rules.json"
REPEALED_JSON = DATA_DIR / "repealed.json"
JURISDICTIONS_JSON = DATA_DIR / "jurisdictions.json"
MANIFEST_JSON = DATA_DIR / "manifest.json"
GLOBAL_INDEX_GZ = DATA_DIR / "global-index.json.gz"

MAX_HTML_BYTES = 28 * 1024  # 28 KB hard ceiling (AS-15)
MAX_CSS_LINES = 1200        # <= 1,200 lines (AS-15)
MAX_CSS_BYTES = 32 * 1024   # <= 32 KB (AS-15)
MAX_STATIC_BUTTONS = 25     # <= 25 static <button>s in index.html (AS-12)

REQUIRED_ANDURIL_HEXES = (
    "#000000",
    "#010101",
    "#8e9291",
    "#f1f0ea",
    "#505544",
    "#ffffff",
    "#dff140",
)

BANNED_SLOP_HEXES = (
    "#0a0a0a",
    "#f4f3ef",
    "#0b3d91",
    "#fef3f2",
    "#ecfdf3",
    "#eff4fc",
    "#fffaeb",
    "#f2f4f7",
    "#fecdca",
    "#abefc6",
    "#c5d9f8",
    "#fedf89",
    "#6366f1",
    "#4f46e5",
    "#4338ca",
    "#3730a3",
    "#8b5cf6",
    "#7c3aed",
    "#a855f7",
    "#3b82f6",
    "#10b981",
    "#f59e0b",
)

BANNED_SLOP_CLASSES = (
    "control-sheet",
    "ledger-index",
    "mode-tabs",
    "tab-badge",
    "tab-idx",
    "offline-status",
    "skeleton-card",
    "skeleton-pill",
    "kbd-hint",
    "ic-scales",
    "hero-lead",
    "lean-seal-dark",
    "lean-seal-light",
    "form-sheet",
    "doc-sheet",
    "ledger-card",
)

DUMMY_VPA_RE = re.compile(
    r"\b(?:test|fake|demo|example|sample|yourvpa|dummy|placeholder)@[a-z]{2,20}\b",
    re.IGNORECASE,
)

# Raw emojis, checkmarks, info glyphs, and arrow glyphs forbidden in HTML / UI JS
FORBIDDEN_GLYPH_RE = re.compile(
    r"[\u2190-\u2199\u21a9-\u21aa\u2139\u2600-\u27bf\U0001f300-\U0001faff]"
)

INLINE_HANDLER_RE = re.compile(
    r"""(?<![.\w])on(?:click|dblclick|mousedown|mouseup|mouseover|mouseout|keydown|keyup|keypress|change|input|submit|focus|blur|load|error)\s*=\s*["']""",
    re.IGNORECASE,
)

FORBIDDEN_SHADOW_GRAD_RE = re.compile(
    r"(?:box-shadow|text-shadow|(?:linear|radial|conic)-gradient)\s*[:(]",
    re.IGNORECASE,
)

VALID_RADIUS_VAL_RE = re.compile(
    r"^(?:0(?:px)?|1px|2px|var\(--radius-(?:0|xs)\))(?:\s+(?:0(?:px)?|1px|2px)){0,3}(?:\s*!important)?$",
    re.IGNORECASE,
)

SUB_12PX_RE = re.compile(
    r"font-size\s*:\s*(?:0\.(?:[0-6]\d*|7[0-4]\d*)rem|(?:[1-9]|1[01])px)\b",
    re.IGNORECASE,
)

WORKER_VER_RE = re.compile(r"(assets/search-worker\.js)(?:\?v=[0-9a-zA-Z_-]+)?")
AI_WORKER_VER_RE = re.compile(r"(assets/ai-worker\.js)(?:\?v=[0-9a-zA-Z_-]+)?")
STYLES_VER_RE = re.compile(r"(assets/styles\.css)(?:\?v=[0-9a-zA-Z_-]+)?")
UPI_VER_RE = re.compile(r"(assets/upi-rti\.js)(?:\?v=[0-9a-zA-Z_-]+)?")
ADVISOR_VER_RE = re.compile(r"(assets/context-advisor\.js)(?:\?v=[0-9a-zA-Z_-]+)?")
LOCAL_AI_VER_RE = re.compile(r"(assets/local-ai\.js)(?:\?v=[0-9a-zA-Z_-]+)?")
APP_VER_RE = re.compile(r"(assets/app\.js)(?:\?v=[0-9a-zA-Z_-]+)?")


def lean_ratio_ok(w: int, h: int) -> bool:
    if h <= 0 or w <= 0:
        return False
    return abs((w / h) - (2400.0 / 900.0)) <= 0.005


class HtmlAuditParser(html.parser.HTMLParser):
    """Collects tags, classes, inline scripts/styles, event handlers, images, and local refs."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.h1_count = 0
        self.button_count = 0
        self.style_tags = 0
        self.inline_js_scripts: list[str] = []
        self.ld_json_blocks: list[str] = []
        self.inline_handlers: list[tuple[str, str]] = []
        self.local_refs: list[tuple[str, str]] = []
        self.all_classes: set[str] = set()
        self.lean_imgs: list[tuple[str, str | None, str | None]] = []
        self.screen_font_links: list[str] = []
        self.serif_links: list[tuple[str, str]] = []
        self.kbd_hints = 0
        self.symbol_ids: set[str] = set()
        self._in_script = False
        self._script_is_ld = False
        self._script_has_src = False
        self._script_buf: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        attr_map = {k.lower(): (v or "") for k, v in attrs}

        if t == "h1":
            self.h1_count += 1
        elif t == "button":
            self.button_count += 1
        elif t == "style":
            self.style_tags += 1
        elif t == "symbol" and "id" in attr_map:
            self.symbol_ids.add(attr_map["id"])
        elif t == "kbd" and "kbd-hint" in attr_map.get("class", "").split():
            self.kbd_hints += 1
        elif t == "img":
            src = attr_map.get("src", "")
            if "lean-logo" in src:
                self.lean_imgs.append((src, attr_map.get("width") or None, attr_map.get("height") or None))
        elif t == "link":
            href = attr_map.get("href", "")
            rel = attr_map.get("rel", "").lower()
            media = attr_map.get("media", "").lower()
            if "stylesheet" in rel and "fonts.googleapis.com" in href:
                if "print" not in media:
                    self.screen_font_links.append(href)
                if "serif" in href.lower():
                    self.serif_links.append((href, media))
        elif t == "script":
            self._in_script = True
            self._script_has_src = "src" in attr_map and bool(attr_map["src"].strip())
            self._script_is_ld = attr_map.get("type", "").strip().lower() == "application/ld+json"
            self._script_buf = []

        for cls in attr_map.get("class", "").split():
            if cls:
                self.all_classes.add(cls)

        for k, v in attrs:
            kl = k.lower()
            if kl.startswith("on"):
                self.inline_handlers.append((t, kl))
            if kl in ("src", "href") and v:
                ref = v.strip()
                if not ref or ref.startswith(("#", "http://", "https://", "mailto:", "tel:", "data:")):
                    continue
                self.local_refs.append((t, ref))

    def handle_data(self, data: str) -> None:
        if self._in_script:
            self._script_buf.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "script" and self._in_script:
            body = "".join(self._script_buf).strip()
            if self._script_is_ld:
                self.ld_json_blocks.append(body)
            elif not self._script_has_src:
                self.inline_js_scripts.append(body[:80])
            self._in_script = False
            self._script_is_ld = False
            self._script_has_src = False
            self._script_buf = []


def strip_css_comments(css_text: str) -> str:
    return re.sub(r"/\*.*?\*/", "", css_text, flags=re.DOTALL)


def compute_asset_hash() -> str:
    """Deterministic 8-char SHA-256 over styles.css, upi-rti.js, context-advisor.js, local-ai.js, search-worker.js, ai-worker.js, and normalized app.js."""
    hasher = hashlib.sha256()
    styles_bytes = STYLES_CSS.read_bytes()
    upi_bytes = UPI_JS.read_bytes()
    advisor_bytes = ADVISOR_JS.read_bytes()
    local_ai_bytes = LOCAL_AI_JS.read_bytes()
    worker_bytes = WORKER_JS.read_bytes()
    ai_worker_bytes = AI_WORKER_JS.read_bytes()
    app_text = APP_JS.read_text(encoding="utf-8")
    # Strip ?v=<hash> inside app.js before hashing so repeated runs are 100% idempotent
    app_norm = WORKER_VER_RE.sub(r"\1", app_text)
    app_norm = AI_WORKER_VER_RE.sub(r"\1", app_norm).encode("utf-8")

    hasher.update(b"styles.css\0")
    hasher.update(styles_bytes)
    hasher.update(b"\0upi-rti.js\0")
    hasher.update(upi_bytes)
    hasher.update(b"\0context-advisor.js\0")
    hasher.update(advisor_bytes)
    hasher.update(b"\0local-ai.js\0")
    hasher.update(local_ai_bytes)
    hasher.update(b"\0search-worker.js\0")
    hasher.update(worker_bytes)
    hasher.update(b"\0ai-worker.js\0")
    hasher.update(ai_worker_bytes)
    hasher.update(b"\0app.js\0")
    hasher.update(app_norm)
    return hasher.hexdigest()[:8]


def stamp_cache_bust_hash(asset_hash: str) -> list[str]:
    """Stamp ?v=<asset_hash> into docs/index.html and docs/assets/app.js cleanly."""
    updated: list[str] = []

    html_orig = INDEX_HTML.read_text(encoding="utf-8")
    html_new = STYLES_VER_RE.sub(rf"\1?v={asset_hash}", html_orig)
    html_new = UPI_VER_RE.sub(rf"\1?v={asset_hash}", html_new)
    html_new = ADVISOR_VER_RE.sub(rf"\1?v={asset_hash}", html_new)
    html_new = LOCAL_AI_VER_RE.sub(rf"\1?v={asset_hash}", html_new)
    html_new = APP_VER_RE.sub(rf"\1?v={asset_hash}", html_new)
    if html_new != html_orig:
        INDEX_HTML.write_text(html_new, encoding="utf-8")
        updated.append("docs/index.html")

    app_orig = APP_JS.read_text(encoding="utf-8")
    app_new = WORKER_VER_RE.sub(rf"\1?v={asset_hash}", app_orig)
    app_new = AI_WORKER_VER_RE.sub(rf"\1?v={asset_hash}", app_new)
    if app_new != app_orig:
        APP_JS.write_text(app_new, encoding="utf-8")
        updated.append("docs/assets/app.js")

    return updated


def check_js_syntax(failures: list[str]) -> str:
    js_files = [APP_JS, UPI_JS, ADVISOR_JS, LOCAL_AI_JS, WORKER_JS, AI_WORKER_JS, SW_JS]
    for path in js_files:
        if not path.exists():
            failures.append(f"[AS-15] Missing JS file: {path.relative_to(ROOT)}")
            continue
        res = subprocess.run(
            ["node", "--check", str(path)],
            capture_output=True,
            text=True,
            check=False,
        )
        if res.returncode != 0:
            failures.append(
                f"[AS-15] node --check failed for {path.relative_to(ROOT)}: {res.stderr.strip() or res.stdout.strip()}"
            )
    return f"Checked {len(js_files)} JS files via node --check"


def check_html_and_structure_gate(failures: list[str]) -> str:
    """Enforces HTML portions of AS-05, AS-06, AS-07, AS-10, AS-12, AS-13, AS-14, AS-15."""
    raw_bytes = INDEX_HTML.read_bytes()
    size = len(raw_bytes)
    html_text = raw_bytes.decode("utf-8")

    # AS-15: HTML size ceiling (< 28 KB)
    if size >= MAX_HTML_BYTES:
        failures.append(f"[AS-15] docs/index.html is {size:,} B (limit < {MAX_HTML_BYTES:,} B)")

    parser = HtmlAuditParser()
    parser.feed(html_text)
    parser.close()

    # AS-07 & AS-15: 1 <h1>, 0 <style>, 0 inline JS, 0 on*=
    if parser.h1_count != 1:
        failures.append(f"[AS-07] docs/index.html must contain exactly 1 <h1> (found {parser.h1_count})")
    if parser.style_tags != 0:
        failures.append(f"[AS-15] docs/index.html contains {parser.style_tags} inline <style> tag(s)")
    if parser.inline_js_scripts:
        failures.append(f"[AS-15] docs/index.html contains {len(parser.inline_js_scripts)} inline <script> block(s)")
    if parser.inline_handlers:
        failures.append(f"[AS-15] docs/index.html contains inline event handlers: {parser.inline_handlers}")

    for idx, block in enumerate(parser.ld_json_blocks):
        try:
            json.loads(block)
        except json.JSONDecodeError as exc:
            failures.append(f"[AS-15] docs/index.html JSON-LD block #{idx + 1} invalid: {exc}")

    # AS-15: Font loading discipline (<= 2 screen Google Fonts, IBM Plex Serif print-only, no IBM Plex Sans)
    if len(parser.screen_font_links) > 2:
        failures.append(f"[AS-15] Too many screen-blocking Google Font links: {len(parser.screen_font_links)} (max 2)")
    for href, media in parser.serif_links:
        if "print" not in media:
            failures.append(f"[AS-15] Serif font must use media='print': {href}")
    if "IBM+Plex+Sans" in html_text or "IBM Plex Sans" in html_text:
        failures.append("[AS-15] Forbidden IBM Plex Sans found in docs/index.html (must use Inter)")

    # AS-15: Zero raw emojis / arrows
    bad_glyphs = sorted(set(FORBIDDEN_GLYPH_RE.findall(html_text)))
    if bad_glyphs:
        failures.append(f"[AS-15] docs/index.html contains forbidden raw emojis/arrows: {bad_glyphs}")

    # AS-05: 5 full-bleed landing bands in order
    band_markers = [
        'id="band-hero"',
        'id="band-arsenal"',
        'id="band-editorial"',
        'id="band-manifesto"',
        "<footer",
    ]
    positions = [html_text.find(m) for m in band_markers]
    if any(p < 0 for p in positions) or positions != sorted(positions):
        failures.append(f"[AS-05] Missing or out-of-order 5-band landing rhythm: {dict(zip(band_markers, positions))}")
    if "01 / 02" not in html_text or "02 / 02" not in html_text:
        failures.append("[AS-05] Band 4 manifesto missing '01 / 02' or '02 / 02' split indices")

    # AS-05 / AS-07 / AS-12: Banned slop classes & symbols in HTML
    found_slop_cls = sorted(c for c in BANNED_SLOP_CLASSES if c in parser.all_classes)
    if found_slop_cls:
        failures.append(f"[AS-05] Banned SaaS slop classes in docs/index.html: {found_slop_cls}")
    if "ic-scales" in parser.symbol_ids or "#ic-scales" in html_text:
        failures.append("[AS-06] Cliché #ic-scales symbol found in docs/index.html")
    if parser.kbd_hints > 0:
        failures.append(f"[AS-12] Found {parser.kbd_hints} forbidden <kbd class='kbd-hint'> elements")
    if parser.button_count > MAX_STATIC_BUTTONS:
        failures.append(f"[AS-12] Static <button> count is {parser.button_count} (limit <= {MAX_STATIC_BUTTONS})")

    # AS-06: Minimal navbar checks
    hdr_m = re.search(r"<header\b[^>]*>(.*?)</header>", html_text, flags=re.DOTALL | re.IGNORECASE)
    if not hdr_m:
        failures.append("[AS-06] Missing <header> in docs/index.html")
    else:
        hdr_html = hdr_m.group(1)
        center_m = re.search(r'<div[^>]*class="[^"]*nav-center[^"]*"[^>]*>(.*?)</div>', hdr_html, flags=re.DOTALL)
        center_links = re.findall(r"<a\b[^>]*>(.*?)</a>", center_m.group(1), flags=re.DOTALL) if center_m else []
        if not (3 <= len(center_links) <= 5):
            failures.append(f"[AS-06] Navbar center links count={len(center_links)} (must be 3-5)")
        if "offline-status" in hdr_html:
            failures.append("[AS-06] offline-status must not appear inside <header>")
        wm_m = re.search(r'<a[^>]*class="[^"]*nav-wordmark[^"]*"[^>]*>(.*?)</a>', hdr_html, flags=re.DOTALL)
        if wm_m and "<svg" in wm_m.group(1).lower():
            failures.append("[AS-06] Decorative <svg> forbidden inside navbar wordmark")

    # AS-07: Hero purity
    hero_m = re.search(r'<section[^>]*id="band-hero"[^>]*>(.*?)</section>', html_text, flags=re.DOTALL)
    if not hero_m:
        failures.append("[AS-07] Missing #band-hero section")
    else:
        hero_html = hero_m.group(1)
        hero_inputs = re.findall(r"<input\b", hero_html, flags=re.IGNORECASE)
        if len(hero_inputs) > 1:
            failures.append(f"[AS-07] #band-hero has {len(hero_inputs)} <input> elements (limit <= 1)")
        if 'role="tablist"' in hero_html:
            failures.append("[AS-07] role='tablist' forbidden inside #band-hero")

    # AS-10: Official Lean marks & exact 8:3 aspect ratios
    for required in ("assets/lean-logo.svg", "assets/lean-logo-white.svg", "Verified by"):
        if required not in html_text:
            failures.append(f"[AS-10] docs/index.html missing required trust branding: {required!r}")
    if not parser.lean_imgs:
        failures.append("[AS-10] No Lean logo <img> tags found in docs/index.html")
    for src, w_s, h_s in parser.lean_imgs:
        if not (w_s and h_s and w_s.isdigit() and h_s.isdigit()):
            failures.append(f"[AS-10] Lean logo <img> missing integer width/height: {src}")
        elif not lean_ratio_ok(int(w_s), int(h_s)):
            failures.append(f"[AS-10] Skewed Lean logo aspect ratio {w_s}x{h_s} on {src} (must be exact 8:3)")

    # AS-13: 3-column monumental footer with Lean seal
    foot_m = re.search(r"<footer\b[^>]*>(.*?)</footer>", html_text, flags=re.DOTALL | re.IGNORECASE)
    if not foot_m:
        failures.append("[AS-13] Missing <footer> in docs/index.html")
    else:
        foot_html = foot_m.group(1)
        foot_cols = re.findall(r'class="[^"]*\bfooter-col\b[^"]*"', foot_html)
        if len(foot_cols) != 3:
            failures.append(f"[AS-13] <footer> must have exactly 3 .footer-col link columns (found {len(foot_cols)})")
        if "assets/lean-logo-white.svg" not in foot_html:
            failures.append("[AS-13] <footer> missing borderless white Lean logo")

    # AS-14: UPI script & rail wired in HTML, zero dummy VPAs
    if "assets/upi-rti.js" not in html_text or 'id="rti-pay-rail"' not in html_text:
        failures.append("[AS-14] docs/index.html missing assets/upi-rti.js or #rti-pay-rail")
    if "assets/context-advisor.js" not in html_text or 'id="advisor-mount"' not in html_text or 'id="advisor-mount-mil"' not in html_text:
        failures.append("[AS-15] docs/index.html missing assets/context-advisor.js or #advisor-mount/#advisor-mount-mil")
    if "assets/local-ai.js" not in html_text or 'id="ai-mount-checker"' not in html_text or 'id="ai-mount-million"' not in html_text:
        failures.append("[AS-15] docs/index.html missing assets/local-ai.js or #ai-mount-checker/#ai-mount-million")
    dummy_vpas_html = DUMMY_VPA_RE.findall(html_text)
    if dummy_vpas_html:
        failures.append(f"[AS-14] Dummy hardcoded VPA(s) found in docs/index.html: {dummy_vpas_html}")

    # Verify all local asset references exist
    missing_refs: list[str] = []
    for tag, ref in parser.local_refs:
        clean_ref = ref.split("?", 1)[0].split("#", 1)[0]
        target = (DOCS_DIR / clean_ref).resolve()
        if not target.exists():
            missing_refs.append(f"<{tag}> -> {ref}")
    if missing_refs:
        failures.append(f"[AS-15] docs/index.html references missing local files: {missing_refs}")

    # Check 404.html Lean ratio & emoji hygiene too
    if ERR_404_HTML.exists():
        err_text = ERR_404_HTML.read_text(encoding="utf-8")
        err_glyphs = sorted(set(FORBIDDEN_GLYPH_RE.findall(err_text)))
        if err_glyphs:
            failures.append(f"[AS-15] docs/404.html contains forbidden emojis/arrows: {err_glyphs}")

    return (
        f"{size:,} B (<28 KB), 5 bands, {parser.button_count} btns (<=25), "
        f"{len(parser.lean_imgs)} exact-8:3 Lean marks, {len(parser.local_refs)} refs verified"
    )


def check_css_anti_slop_gate(failures: list[str]) -> str:
    """Enforces CSS portions of AS-01..AS-13 & AS-15."""
    css_raw = STYLES_CSS.read_bytes()
    css_bytes = len(css_raw)
    css_text = css_raw.decode("utf-8")
    css_lines = css_text.count("\n") + (0 if css_text.endswith("\n") else 1)
    css_nc = strip_css_comments(css_text)
    css_low = css_nc.lower()

    # AS-15: CSS line & byte ceilings
    if css_lines > MAX_CSS_LINES:
        failures.append(f"[AS-15] docs/assets/styles.css has {css_lines:,} lines (limit <= {MAX_CSS_LINES:,})")
    if css_bytes > MAX_CSS_BYTES:
        failures.append(f"[AS-15] docs/assets/styles.css is {css_bytes:,} B (limit <= {MAX_CSS_BYTES:,} B)")

    # AS-01: Zero shadows & gradients
    sg_hits = FORBIDDEN_SHADOW_GRAD_RE.findall(css_nc)
    if sg_hits:
        failures.append(f"[AS-01] Forbidden CSS shadows/gradients in styles.css: {sg_hits}")

    # AS-02: Razor 0-2px geometry
    bad_radii = [
        val.strip()
        for val in re.findall(r"border-radius\s*:\s*([^;\}]+)", css_nc, flags=re.IGNORECASE)
        if not VALID_RADIUS_VAL_RE.match(val.strip())
    ]
    if bad_radii:
        failures.append(f"[AS-02] Forbidden border-radius > 2px in styles.css: {bad_radii}")
    zero_radii = re.findall(r"border-radius\s*:\s*0(?:px)?\b", css_nc, flags=re.IGNORECASE)
    if len(zero_radii) > 8:
        failures.append(f"[AS-02] Redundant border-radius:0 count={len(zero_radii)} (limit <= 8)")

    # AS-03: Exact palette lock
    missing_hex = [h for h in REQUIRED_ANDURIL_HEXES if h not in css_low]
    if missing_hex:
        failures.append(f"[AS-03] Missing required Anduril palette hex(es) in styles.css: {missing_hex}")
    banned_hex = [h for h in BANNED_SLOP_HEXES if h in css_low]
    if banned_hex:
        failures.append(f"[AS-03] Banned slop hex(es) in styles.css: {banned_hex}")
    no_root = re.sub(r":root\s*\{[^}]*\}", "", css_nc, flags=re.DOTALL)
    hex_outside_root = re.findall(r"#[0-9a-fA-F]{3,8}\b", no_root)
    if len(hex_outside_root) > 4:
        failures.append(f"[AS-03] Hex literals outside :root = {len(hex_outside_root)} (limit <= 4): {hex_outside_root}")

    # AS-04: Fluid root & 12-col full-bleed grid
    for pat, label in (
        (r"calc\(\s*0?\.416667vw\s*\+\s*10px\s*\)", "fluid root calc(0.416667vw + 10px)"),
        (r"repeat\(\s*12\b", "12-column grid"),
        (r"(?:calc\(\s*100%\s*-\s*4rem\s*\)|--gutter[^:]*:\s*2rem)", "full-bleed 2rem gutter / calc(100% - 4rem)"),
        (r"1\.25rem\s+1\.125rem", "grid gap 1.25rem 1.125rem"),
    ):
        if not re.search(pat, css_nc):
            failures.append(f"[AS-04] Missing required grid/root rule in styles.css: {label}")
    if re.search(r"max-width\s*:\s*1160px", css_nc, flags=re.IGNORECASE):
        failures.append("[AS-04] Banned boxed max-width: 1160px found in styles.css")

    # AS-05 / AS-07 / AS-12: Banned SaaS classes & 2px top accent bars in CSS
    for cls in BANNED_SLOP_CLASSES:
        if re.search(rf"\.{re.escape(cls)}\b", css_nc):
            failures.append(f"[AS-05/AS-12] Banned slop selector .{cls} found in styles.css")
    if re.search(r"skeletonPulse", css_nc, flags=re.IGNORECASE):
        failures.append("[AS-07] Banned @keyframes skeletonPulse found in styles.css")
    top2px = re.findall(r"border-top\s*:\s*2px\s+solid", css_nc, flags=re.IGNORECASE)
    if top2px:
        failures.append(f"[AS-12] Forbidden border-top: 2px solid dashboard accent bars: {len(top2px)}")

    # AS-06: 72px frosted navbar tokens
    for pat, label in (
        (r"backdrop-filter\s*:\s*blur\(\s*4rem\s*\)", "backdrop-filter: blur(4rem)"),
        (r"(?:4\.5rem|72px)", "72px / 4.5rem navbar height"),
        (r"gap\s*:\s*2\.7rem", "2.7rem center nav gap"),
    ):
        if not re.search(pat, css_nc, flags=re.IGNORECASE):
            failures.append(f"[AS-06] Missing navbar token in styles.css: {label}")

    # AS-07: Hero min-height >= 85svh
    if not re.search(r"min-height\s*:\s*(?:8[5-9]|9\d|100)s?vh", css_nc, flags=re.IGNORECASE):
        failures.append("[AS-07] Missing silent-authority hero min-height >= 85svh in styles.css")

    # AS-08: ArsenalSlice curtain & restrained motion
    for pat, label in (
        (r"rgba\(\s*1\s*,\s*1\s*,\s*1\s*,\s*0?\.30?\s*\)", "rgba(1,1,1,0.3) Arsenal hairline"),
        (r"(?:3\.5rem|56px)", "56px / 3.5rem Arsenal title"),
        (r"scaleY\(\s*0\s*\)", "scaleY(0) curtain base"),
        (r"scaleY\(\s*1\s*\)", "scaleY(1) curtain hover"),
        (r"@media\s*\(\s*prefers-reduced-motion\s*:\s*reduce\s*\)", "prefers-reduced-motion media query"),
    ):
        if not re.search(pat, css_nc, flags=re.IGNORECASE):
            failures.append(f"[AS-08] Missing Arsenal/motion token in styles.css: {label}")
    if re.search(r"translateY\(\s*1px\s*\)", css_nc, flags=re.IGNORECASE):
        failures.append("[AS-08] Banned translateY(1px) click-jitter found in styles.css")

    # AS-09: Mono/uppercase/sub-12px/weight-600 ceilings
    mono_cnt = len(re.findall(r"font-family\s*:\s*var\(--font-mono\)", css_nc, flags=re.IGNORECASE))
    upper_cnt = len(re.findall(r"text-transform\s*:\s*uppercase", css_nc, flags=re.IGNORECASE))
    sub12_hits = SUB_12PX_RE.findall(css_nc)
    wt600_hits = re.findall(r"font-weight\s*:\s*600\b", css_nc)
    if mono_cnt > 10:
        failures.append(f"[AS-09] font-family: var(--font-mono) count={mono_cnt} (limit <= 10)")
    if upper_cnt > 8:
        failures.append(f"[AS-09] text-transform: uppercase count={upper_cnt} (limit <= 8)")
    if sub12_hits:
        failures.append(f"[AS-09] Sub-12px font-size found in styles.css: {sub12_hits}")
    if wt600_hits:
        failures.append(f"[AS-09] Forbidden font-weight: 600 count={len(wt600_hits)} (must be 400/500/700 only)")

    # AS-10: Borderless Lean mark (no filter: invert)
    if re.search(r"filter\s*:\s*invert", css_nc, flags=re.IGNORECASE):
        failures.append("[AS-10] Forbidden filter: invert found in styles.css")

    # AS-11: #DFF140 selection-only accent
    if "::selection" not in css_nc:
        failures.append("[AS-11] Missing ::selection rule in styles.css")
    no_sel = re.sub(r"[^\}\n]*::selection\s*\{[^}]*\}", "", no_root, flags=re.DOTALL)
    leaked_lime = re.findall(r"(?:dff140|223,\s*241,\s*64|--sel-bg|--sel-olive-bg)", no_sel, flags=re.IGNORECASE)
    if leaked_lime:
        failures.append(f"[AS-11] #DFF140 selection accent leaked outside ::selection: {leaked_lime}")

    # AS-13: Monumental footer metrics
    for pat, label in (
        (r"\.site-footer\b[^}]*padding\s*:\s*3\.5rem", "footer padding: 3.5rem"),
        (r"gap\s*:\s*6rem", "footer stack gap: 6rem"),
    ):
        if not re.search(pat, css_nc, flags=re.DOTALL | re.IGNORECASE):
            failures.append(f"[AS-13] Missing monumental footer metric in styles.css: {label}")

    return (
        f"{css_lines} lines (<=1200), {css_bytes:,} B (<=32 KB), "
        f"0 shadows/grads, 0 banned hex, mono={mono_cnt}, upper={upper_cnt}, 0 <12px, 0 wt600"
    )


def check_app_and_upi_runtime_gate(failures: list[str]) -> str:
    """Enforces JS anti-slop, Lean honesty (AS-10), UPI engine (AS-14), Context Advisor, Search & Local AI checks."""
    app_text = APP_JS.read_text(encoding="utf-8")
    upi_text = UPI_JS.read_text(encoding="utf-8")
    advisor_text = ADVISOR_JS.read_text(encoding="utf-8")
    local_ai_text = LOCAL_AI_JS.read_text(encoding="utf-8")
    ai_worker_text = AI_WORKER_JS.read_text(encoding="utf-8")

    if '"use strict"' not in app_text:
        failures.append('[AS-15] docs/assets/app.js missing "use strict"')

    for required in ("assets/lean-logo.svg", "Verified by", "reg-law-commission", "IndianRtiUpi", "IndianLawAdvisor", "IndianLawLocalAI", "assets/ai-worker.js"):
        if required not in app_text:
            failures.append(f"[AS-10/AS-14/AS-15] docs/assets/app.js missing required token: {required!r}")

    for label, text in (
        ("docs/assets/app.js", app_text),
        ("docs/assets/upi-rti.js", upi_text),
        ("docs/assets/context-advisor.js", advisor_text),
        ("docs/assets/local-ai.js", local_ai_text),
        ("docs/assets/ai-worker.js", ai_worker_text),
    ):
        inline_hits = INLINE_HANDLER_RE.findall(text)
        if inline_hits:
            failures.append(f"[AS-15] {label} contains inline event handlers: {inline_hits}")
        bad_glyphs = sorted(set(FORBIDDEN_GLYPH_RE.findall(text)))
        if bad_glyphs:
            failures.append(f"[AS-15] {label} contains forbidden raw emojis/arrows: {bad_glyphs}")
        dummy_vpas = DUMMY_VPA_RE.findall(text)
        if dummy_vpas:
            failures.append(f"[AS-14] {label} contains dummy hardcoded VPA(s): {dummy_vpas}")

    # AS-05 / AS-07: Zero skeleton-card / ledger-card slop in app.js
    for slop_tok in ("skeleton-card", "skeleton-pill", "ledger-card", "lean-proof-seal", "mode-tabs"):
        if slop_tok in app_text:
            failures.append(f"[AS-05/AS-07] Banned slop class {slop_tok!r} found in docs/assets/app.js")

    # AS-08: Reduced-motion guard on scroll behavior in app.js
    if "prefers-reduced-motion" not in app_text:
        failures.append("[AS-08] docs/assets/app.js missing prefers-reduced-motion guard")
    if re.search(r'behavior\s*:\s*["\']smooth["\']', app_text):
        failures.append("[AS-08] Hardcoded behavior: 'smooth' found in docs/assets/app.js (use getScrollBehavior())")

    # AS-10: Exact 8:3 aspect ratio on Lean logo <img> inside app.js
    for m in re.finditer(r"<img\b[^>]*lean-logo[^>]*>", app_text, flags=re.IGNORECASE):
        tag = m.group(0)
        wm = re.search(r'width="(\d+)"', tag)
        hm = re.search(r'height="(\d+)"', tag)
        if not (wm and hm) or not lean_ratio_ok(int(wm.group(1)), int(hm.group(1))):
            failures.append(f"[AS-10] Invalid Lean logo aspect ratio in app.js: {tag}")

    # Runtime Node verification for AS-10 (Lean honesty), AS-14 (UPI/QR), Context Advisor, Search Ranking & Local AI
    node_probe = r"""
const fs = require("fs");
const zlib = require("zlib");
const app = require("./docs/assets/app.js");
const upi = require("./docs/assets/upi-rti.js");
const advisor = require("./docs/assets/context-advisor.js");
const sw = require("./docs/assets/search-worker.js");
const localAi = require("./docs/assets/local-ai.js");
const juris = JSON.parse(fs.readFileSync("./docs/data/jurisdictions.json", "utf8"));
const rulesDoc = JSON.parse(fs.readFileSync("./docs/data/rules.json", "utf8"));
const rules = rulesDoc.rules;
const manifest = JSON.parse(fs.readFileSync("./docs/data/manifest.json", "utf8"));

// 1. AS-10: Law Commission advisory row MUST emit 0 Lean marks / Verified by / decl / Inspect Proof
const advHtml = app.renderMilCardHtml({
  rowIdx: 7, isBinding: false, leanDecl: "Fake.Decl", headline: "LC Report",
  citation: "LC Report 279", plainBody: "Advice", exactQuote: "Quote",
  whatToSay: "Say", doNot: "Dont", whatToDo: "Act"
}, "reg-law-commission", true);
if (/lean-logo|Verified by|Fake\.Decl|Inspect Proof/i.test(advHtml)) {
  throw new Error("AS-10 FAIL: Advisory row leaked Lean verification markup");
}

// 2. AS-10: Binding rule row MUST emit borderless 48x18 Lean mark + decl
const bindHtml = app.renderRuleCardHtml({
  id: "rto_01", verdict: "illegal", dept: "rto", dept_label: "RTO",
  claim: "Refused DigiLocker", plain_answer: "NO — DigiLocker is legally valid.",
  law_citation: "MV Act s. 130",
  statutory_rule: "Valid", sc_or_regulator_mandate: "MoRTH",
  what_to_say: "Polite", do_not: "Bribe", officer_penalty: "PC Act",
  lean_decl: "IndianLaw.CitizenRights.rto_01"
}, true);
if (!bindHtml.includes("assets/lean-logo.svg") || !bindHtml.includes('width="48" height="18"') || !bindHtml.includes("IndianLaw.CitizenRights.rto_01")) {
  throw new Error("AS-10 FAIL: Binding trap row missing exact 48x18 Lean mark or decl");
}

// 2b. AS-10: Local AI bar MUST NEVER emit lean-logo / Verified by Lean, and MUST include Not a Lean proof
const aiHtmlNoPrompt = app.buildAiBarHtml("checker", { hasPromptAPI: false, chromeBuiltIn: { available: false } });
if (/lean-logo|Verified by Lean/i.test(aiHtmlNoPrompt)) {
  throw new Error("AS-10 FAIL: Local AI bar leaked Lean verification logo/claim");
}
if (!aiHtmlNoPrompt.includes("Not a Lean proof") || aiHtmlNoPrompt.includes('value="chrome-builtin"')) {
  throw new Error("AS-10/AI FAIL: Local AI bar missing disclaimer or showed chrome-builtin when unavailable");
}
const aiHtmlPrompt = app.buildAiBarHtml("million", { hasPromptAPI: true });
if (!aiHtmlPrompt.includes('value="chrome-builtin"')) {
  throw new Error("AI FAIL: Local AI bar omitted chrome-builtin when Prompt API is available");
}

// 3. Dual-view hash router check
if (app.parseHashState("").view !== "landing" || app.parseHashState("#home").view !== "landing") {
  throw new Error("Router FAIL: default/home hash must route to landing");
}
if (app.parseHashState("#view=checker&id=rto_01").id !== "rto_01" || app.parseHashState("#laws").view !== "million") {
  throw new Error("Router FAIL: tool hash parsing broken");
}

// 3b. Common Traps US<->UK normalizer + everyday synonym matching + precision search + smart shard selector
const trapChecks = [
  ["self defence", "pol_15"],
  ["self defense", "pol_15"],
  ["fight back", "pol_15"],
  ["free speech", "pol_16"],
  ["phone search", "pol_17"],
  ["anticipatory bail", "pol_18"],
  ["drunk driving", "rto_12"],
  ["hit and run", "rto_13"],
  ["stalking", "pol_19"],
  ["sextortion", "pol_20"],
  ["defamation", "cons_17"],
  ["stridhan", "pol_21"],
  ["cheque bounced what to do", "bank_10"],
  ["can police check my phone", "pol_17"],
  ["can i record police on video", "pol_09"]
];
for (const [q, expectedId] of trapChecks) {
  const hits = app.searchRulesList(q, "all", rules);
  if (!hits.length || hits[0].id !== expectedId) {
    throw new Error(`Common Traps FAIL: "${q}" expected #1=${expectedId}, got ${hits[0] ? hits[0].id : "none"}`);
  }
}
const phoneHits = app.searchRulesList("can police check my phone", "all", rules);
if (phoneHits.length > 12) {
  throw new Error(`Common Traps Precision FAIL: "can police check my phone" returned ${phoneHits.length} hits (limit <= 12)`);
}
const rtiHits = app.searchRulesList("how to file rti against municipality", "all", rules);
if (!rtiHits.length || !["corr_03", "corr_04", "corr_08"].includes(rtiHits[0].id)) {
  throw new Error(`Common Traps FAIL: "how to file rti against municipality" expected RTI card #1, got ${rtiHits[0] ? rtiHits[0].id : "none"}`);
}
if (app.pickBestMillionShard("free speech") !== "constitution" || app.pickBestMillionShard("article 21") !== "constitution" || app.pickBestMillionShard("passport") !== "central") {
  throw new Error("Smart shard FAIL: pickBestMillionShard returned wrong shard");
}

// 3c. Context Advisor runtime test: verdict flipping on self_defence & phone_search
const sdLegal = advisor.evaluateAdvisor("can i hit someone in self defence", { imminent: "yes", force: "proportional", attacker: "private" }, [], []);
const sdCond = advisor.evaluateAdvisor("can i hit someone in self defence", { imminent: "yes", force: "lethal", attacker: "private" }, [], []);
const sdIll = advisor.evaluateAdvisor("can i hit someone in self defence", { imminent: "no" }, [], []);
if (sdLegal.verdictType !== "legal" || sdCond.verdictType !== "conditional" || sdIll.verdictType !== "illegal") {
  throw new Error(`Context Advisor FAIL: self_defence verdict flip broken (${sdLegal.verdictType}/${sdCond.verdictType}/${sdIll.verdictType})`);
}
const psIll = advisor.evaluateAdvisor("can police check my phone", { warrant: "no", arrested: "no" }, [], []);
const psCond = advisor.evaluateAdvisor("can police check my phone", { warrant: "yes" }, [], []);
if (psIll.verdictType !== "illegal" || psCond.verdictType !== "conditional") {
  throw new Error(`Context Advisor FAIL: phone_search verdict flip broken (${psIll.verdictType}/${psCond.verdictType})`);
}
const advCardHtml = app.buildAdvisorCardHtml(advisor.getScenarioById("phone_search"), psIll, {}, "checker");
if (!advCardHtml.includes("Clarify your situation") || /IndianLaw\./.test(advCardHtml)) {
  throw new Error("Context Advisor UI FAIL: buildAdvisorCardHtml missing prompt or leaked Lean ID");
}

// 4. AS-14: 37-jurisdiction UPI engine, Rs. 0 guard, XSS guard, sanitizer & SVG QR
for (const j of juris) {
  if (!upi.STATE_RTI_FEES[j.code]) throw new Error("AS-14 FAIL: missing fee entry for " + j.code);
}
if (upi.getFeeInfo("GJ", { docMode: "s6" }).amount !== 20) throw new Error("AS-14 FAIL: GJ fee != 20");
if (upi.getFeeInfo("CENTRAL", { bpl: true }).amount !== 0 || !upi.getFeeInfo("CENTRAL", { bpl: true }).exempt) {
  throw new Error("AS-14 FAIL: BPL Rs. 0 guard failed");
}
if (upi.getFeeInfo("CENTRAL", { docMode: "s19" }).amount !== 0) throw new Error("AS-14 FAIL: s.19 Central Rs. 0 guard failed");
if (upi.getFeeInfo("AP", { docMode: "s6", tier: 5 }).amount !== 5) throw new Error("AS-14 FAIL: AP Mandal slab != 5");
if (upi.safeUpiHref("javascript:alert(1)") !== "" || upi.safeUpiHref("https://evil.test") !== "") {
  throw new Error("AS-14 FAIL: safeUpiHref failed XSS guard");
}
const san = upi.sanitizeForRtiPortal("Fee ₹10 — [check]? *hello* " + "a".repeat(3200));
if (san.text.length > 3000 || /[^A-Za-z0-9 \n,.\-_()\/@:&\\%]/.test(san.text)) {
  throw new Error("AS-14 FAIL: Portal sanitizer left disallowed chars or exceeded 3000");
}
const links = upi.buildUpiLinks({ vpa: "accounts.officer@sbi", payeeName: "Accounts Officer", amount: 10, note: "RTI s6 CENTRAL" });
if (!links.valid || !links.upiUri.startsWith("upi://pay?") || !links.apps.gpay.startsWith("tez://upi/pay?")) {
  throw new Error("AS-14 FAIL: buildUpiLinks failed");
}
const svg = upi.generateQrSvg(links.upiUri, { size: 176 });
if (!svg.startsWith("<svg") || !svg.includes('shape-rendering="crispEdges"') || !svg.includes("<path")) {
  throw new Error("AS-14 FAIL: generateQrSvg invalid output");
}
const letterGj = app.buildRtiLetterText({ jurisCode: "GJ", jurisdiction: { code: "GJ", name: "Gujarat" }, docMode: "s6", questions: ["Record 1"] });
if (!letterGj.includes("Rs. 20/-")) throw new Error("AS-14 FAIL: RTI letter did not reflect dynamic GJ Rs. 20 fee");

// 5. search-worker.js: "self defence" & "self defense" -> BNS 2023 s. 34 (YOUR LEGAL RIGHT) #1; "free speech" on constitution -> Art. 19(1)(a) #1
sw.setState({ manifest });
const centralShard = JSON.parse(zlib.gunzipSync(fs.readFileSync("./docs/data/shards/central.json.gz")));
const constShard = JSON.parse(zlib.gunzipSync(fs.readFileSync("./docs/data/shards/constitution.json.gz")));
sw.precomputeShardOrder(centralShard);
sw.precomputeShardOrder(constShard);
const cMeta = manifest.shards.find((s) => s.slug === "central");
const kMeta = manifest.shards.find((s) => s.slug === "constitution");
for (const q of ["self defence", "self defense"]) {
  const res = sw.filterMillionWithFacets(centralShard, q, "all", false, false);
  if (!res.matched.length) throw new Error(`Search FAIL: "${q}" returned 0 hits on central`);
  const top = sw.buildPlainCardData(centralShard, res.matched[0], cMeta, "central");
  if (!/Bharatiya Nyaya Sanhita, 2023/i.test(top.citation) || !/Section 34\b/i.test(top.citation) || top.verdictBadge !== "YOUR LEGAL RIGHT") {
    throw new Error(`Search FAIL: "${q}" expected #1 BNS 2023 s. 34 YOUR LEGAL RIGHT, got ${top.citation} [${top.verdictBadge}]`);
  }
}
const freeRes = sw.filterMillionWithFacets(constShard, "free speech", "all", false, false);
if (!freeRes.matched.length) throw new Error('Search FAIL: "free speech" returned 0 hits on constitution');
const freeTop = sw.buildPlainCardData(constShard, freeRes.matched[0], kMeta, "constitution");
if (!/Art\.?\s*19\b/i.test(freeTop.citation) || !/\(1\)\(a\)|1\/a/i.test(freeTop.citation)) {
  throw new Error(`Search FAIL: "free speech" on constitution expected #1 Art. 19(1)(a), got ${freeTop.citation}`);
}

// 6. local-ai.js: buildDeterministicBrief + validateGroundedOutput (accept grounded BNS s. 34, reject s. 999 & loops)
const bns34Match = {
  citation: "Bharatiya Nyaya Sanhita, 2023 Section 34",
  verdict: "citizen_right",
  headline: "Right of private defence of body and property",
  summary: "Nothing is an offence which is done in the exercise of the right of private defence under Section 34 of the Bharatiya Nyaya Sanhita, 2023.",
  whatToSay: "I acted strictly in lawful private defence under BNS 2023 Section 34.",
  doNot: "Do not exceed proportional force once the threat ends.",
  officerPenalty: "False cross-FIR can be challenged before a Magistrate.",
  leanDecl: "IndianLaw.Central.Idx.Bns2023.S1.s34",
  isBinding: true
};
const detBrief = localAi.buildDeterministicBrief("self defence", [bns34Match], "User context: immediate attack.");
if (!detBrief || !detBrief.grounded || !detBrief.text.includes("Section 34")) {
  throw new Error("Local AI FAIL: buildDeterministicBrief did not ground on BNS s. 34");
}
const goodVal = localAi.validateGroundedOutput(
  "1) Direct Answer: You have a legal right of private defence.\n2) What the Law Says: Under Bharatiya Nyaya Sanhita, 2023 Section 34, nothing is an offence when done in lawful exercise of private defence.\n3) Practical Next Step: State calmly that you acted in lawful private defence under Section 34 and avoid exceeding proportional force.",
  [bns34Match]
);
if (!goodVal.valid || !goodVal.grounded) {
  throw new Error("Local AI FAIL: validateGroundedOutput rejected valid BNS s. 34 brief: " + JSON.stringify(goodVal.issues));
}
const badSecVal = localAi.validateGroundedOutput(
  "1) Direct Answer: Allowed under Section 999 of BNS 2023.\n2) What the Law Says: Section 999 imposes a fine.\n3) Practical Next Step: Cite Section 999.",
  [bns34Match]
);
if (badSecVal.valid) {
  throw new Error("Local AI FAIL: validateGroundedOutput accepted hallucinated Section 999");
}
const loopChunk = "nothing is an offence under bns section thirty four ";
const badLoopVal = localAi.validateGroundedOutput(loopChunk.repeat(5), [bns34Match]);
if (badLoopVal.valid || !badLoopVal.repetitionLoop) {
  throw new Error("Local AI FAIL: validateGroundedOutput failed to reject repetition loop");
}
console.log("OK");
"""
    res = subprocess.run(
        ["node", "-e", node_probe],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        check=False,
    )
    if res.returncode != 0:
        failures.append(f"[AS-10/AS-14] Runtime Node verification failed: {res.stderr.strip() or res.stdout.strip()}")

    return (
        f"app.js={len(app_text.encode('utf-8')):,} B, upi-rti.js={len(upi_text.encode('utf-8')):,} B, "
        f"context-advisor.js={len(advisor_text.encode('utf-8')):,} B, local-ai.js={len(local_ai_text.encode('utf-8')):,} B, "
        f"ai-worker.js={len(ai_worker_text.encode('utf-8')):,} B, "
        f"0 inline handlers/emojis/dummy VPAs, Lean honesty, Context Advisor, UPI/QR, Search & Local AI runtime PASS"
    )


def check_sw_and_web_assets(failures: list[str]) -> str:
    sw_text = SW_JS.read_text(encoding="utf-8")
    arrays = re.findall(r"const\s+(?:SHELL_ASSETS|INITIAL_SHARDS)\s*=\s*\[(.*?)\];", sw_text, flags=re.DOTALL)
    if len(arrays) < 2:
        failures.append("[AS-15] docs/sw.js missing SHELL_ASSETS or INITIAL_SHARDS precache lists")
        return "SW precache lists missing"

    precache_paths: list[str] = []
    for block in arrays:
        precache_paths.extend(re.findall(r'["\']([^"\']+)["\']', block))

    for req_asset in ("./assets/upi-rti.js", "./assets/context-advisor.js", "./assets/local-ai.js", "./assets/ai-worker.js"):
        if req_asset not in precache_paths:
            failures.append(f"[AS-14/AS-15] docs/sw.js SHELL_ASSETS missing {req_asset!r}")

    missing: list[str] = []
    for rel in precache_paths:
        clean = rel.split("?", 1)[0].split("#", 1)[0]
        if clean in ("./", "/"):
            target = INDEX_HTML
        else:
            target = (DOCS_DIR / clean.lstrip("./")).resolve()
        if not target.exists():
            missing.append(rel)

    if missing:
        failures.append(f"[AS-15] docs/sw.js precache references missing files: {missing}")

    if not MANIFEST_WEB.exists():
        failures.append("[AS-15] docs/manifest.webmanifest missing")
    else:
        try:
            mf = json.loads(MANIFEST_WEB.read_text(encoding="utf-8"))
            for icon in mf.get("icons", []):
                icon_src = icon.get("src", "")
                if icon_src and not (DOCS_DIR / icon_src).exists():
                    failures.append(f"[AS-15] manifest.webmanifest icon missing: {icon_src}")
        except json.JSONDecodeError as exc:
            failures.append(f"[AS-15] docs/manifest.webmanifest invalid JSON: {exc}")

    for hygiene in (".nojekyll", "robots.txt", "sitemap.xml", "404.html"):
        if not (DOCS_DIR / hygiene).exists():
            failures.append(f"[AS-15] Missing web hygiene file: docs/{hygiene}")

    return f"{len(precache_paths)} SW precache paths (incl. upi-rti.js, context-advisor.js, local-ai.js, ai-worker.js) + webmanifest + hygiene files verified"


def check_data_corpus_gate(failures: list[str]) -> str:
    # 1. rules.json (120 Lean-verified traps)
    try:
        rules_obj: dict[str, Any] = json.loads(RULES_JSON.read_text(encoding="utf-8"))
        rules_list = rules_obj.get("rules", [])
        if len(rules_list) != 120:
            failures.append(f"[AS-15] docs/data/rules.json expected 120 rules, got {len(rules_list)}")
        tc = rules_obj.get("total_checks")
        if tc is not None and tc != len(rules_list):
            failures.append(f"[AS-15] docs/data/rules.json total_checks={tc} != len(rules)={len(rules_list)}")
    except Exception as exc:
        failures.append(f"[AS-15] docs/data/rules.json failed to parse: {exc}")
        rules_list = []

    # 2. repealed.json (45)
    try:
        rep_obj: dict[str, Any] = json.loads(REPEALED_JSON.read_text(encoding="utf-8"))
        rep_list = rep_obj.get("entries", [])
        if len(rep_list) != 45:
            failures.append(f"[AS-15] docs/data/repealed.json expected 45 entries, got {len(rep_list)}")
    except Exception as exc:
        failures.append(f"[AS-15] docs/data/repealed.json failed to parse: {exc}")
        rep_list = []

    # 3. jurisdictions.json (37)
    try:
        juris_list: list[Any] = json.loads(JURISDICTIONS_JSON.read_text(encoding="utf-8"))
        if not isinstance(juris_list, list) or len(juris_list) != 37:
            failures.append(f"[AS-15] docs/data/jurisdictions.json expected 37 items, got {len(juris_list)}")
    except Exception as exc:
        failures.append(f"[AS-15] docs/data/jurisdictions.json failed to parse: {exc}")
        juris_list = []

    # 4. manifest.json + all 50 shards
    shards_checked = 0
    total_rows_checked = 0
    try:
        manifest_obj: dict[str, Any] = json.loads(MANIFEST_JSON.read_text(encoding="utf-8"))
        shards = manifest_obj.get("shards", [])
        if len(shards) != 50:
            failures.append(f"[AS-15] docs/data/manifest.json expected 50 shards, got {len(shards)}")
        if manifest_obj.get("total_binding") != 1162516:
            failures.append(
                f"[AS-15] docs/data/manifest.json expected total_binding=1162516, got {manifest_obj.get('total_binding')}"
            )

        for sh in shards:
            rel_file = sh.get("file", "")
            shard_path = DOCS_DIR / rel_file
            if not shard_path.exists():
                failures.append(f"[AS-15] Missing shard file: docs/{rel_file}")
                continue
            try:
                with gzip.open(shard_path, "rb") as fh:
                    shard_data = json.loads(fh.read().decode("utf-8"))
                rows = shard_data.get("rows", [])
                expected_norms = sh.get("norms")
                if len(rows) != expected_norms:
                    failures.append(
                        f"[AS-15] Shard {sh.get('slug')} row count mismatch: file has {len(rows)}, manifest has {expected_norms}"
                    )
                shards_checked += 1
                total_rows_checked += len(rows)
            except Exception as exc:
                failures.append(f"[AS-15] Failed to decompress/parse shard docs/{rel_file}: {exc}")
    except Exception as exc:
        failures.append(f"[AS-15] docs/data/manifest.json failed to parse: {exc}")

    # 5. global-index.json.gz
    global_acts = 0
    global_kws = 0
    if not GLOBAL_INDEX_GZ.exists():
        failures.append("[AS-15] Missing docs/data/global-index.json.gz")
    else:
        try:
            with gzip.open(GLOBAL_INDEX_GZ, "rb") as fh:
                gidx = json.loads(fh.read().decode("utf-8"))
            g_shards = gidx.get("shards", [])
            global_acts = len(gidx.get("acts", []))
            global_kws = len(gidx.get("keywords", {}))
            if len(g_shards) != 50:
                failures.append(f"[AS-15] global-index.json.gz expected 50 shards, got {len(g_shards)}")
            if global_acts == 0 or global_kws == 0:
                failures.append("[AS-15] global-index.json.gz has empty acts or keywords")
        except Exception as exc:
            failures.append(f"[AS-15] Failed to decompress/parse docs/data/global-index.json.gz: {exc}")

    return (
        f"rules={len(rules_list)}, repealed={len(rep_list)}, juris={len(juris_list)}, "
        f"shards={shards_checked}/50 ({total_rows_checked:,} rows), "
        f"global-index=({global_acts:,} acts, {global_kws} kws)"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Build & verify Is It Legal? India production site.")
    parser.add_argument(
        "--rebuild-data",
        action="store_true",
        help="Run tools/build_global_index.py before cache-busting and verification.",
    )
    parser.add_argument(
        "--check-only",
        action="store_true",
        help="Run verification gates without stamping ?v=<hash> files.",
    )
    args = parser.parse_args()

    t0 = time.perf_counter()

    if args.rebuild_data:
        print("[build] Rebuilding static data & global cross-India index...")
        subprocess.run([sys.executable, str(ROOT / "tools" / "build_global_index.py")], check=True)

    asset_hash = compute_asset_hash()
    if args.check_only:
        print(f"[hash]  Asset bundle hash: {asset_hash} (check-only mode, no files stamped)")
    else:
        updated = stamp_cache_bust_hash(asset_hash)
        if updated:
            print(f"[hash]  Stamped ?v={asset_hash} into: {', '.join(updated)}")
        else:
            print(f"[hash]  Already stamped with ?v={asset_hash} (idempotent, 0 diffs)")

    failures: list[str] = []
    gates = [
        ("JS Syntax Gate (7 files)", check_js_syntax),
        ("HTML & Structure Gate (AS-05..07,10,12..15)", check_html_and_structure_gate),
        ("CSS Anti-Slop Gate (AS-01..13,15)", check_css_anti_slop_gate),
        ("App JS, Lean Honesty, Context Advisor, UPI, Search & Local AI Runtime Gate (AS-08,10,14,15)", check_app_and_upi_runtime_gate),
        ("SW & Web Asset Gate (AS-14,15)", check_sw_and_web_assets),
        ("Data Corpus & 50-Shard Gate (AS-15)", check_data_corpus_gate),
    ]

    for label, fn in gates:
        before = len(failures)
        summary = fn(failures)
        status = "PASS" if len(failures) == before else "FAIL"
        print(f"[{status}]  {label}: {summary}")

    elapsed = time.perf_counter() - t0
    if failures:
        print(f"\nFAILED ({len(failures)} error(s)) in {elapsed:.2f}s:", file=sys.stderr)
        for item in failures:
            print(f"  - {item}", file=sys.stderr)
        return 1

    print(f"\nALL 15 ANTI-SLOP (AS-01..AS-15) & PRODUCTION GATES PASSED in {elapsed:.2f}s (v={asset_hash}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
