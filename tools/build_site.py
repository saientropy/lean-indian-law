#!/usr/bin/env python3
"""Production build, cache-bust stamping, and anti-slop quality gate for docs/.

Usage:
    python3 tools/build_site.py                 # Stamp ?v=<hash> and run all quality gates
    python3 tools/build_site.py --rebuild-data  # Rebuild docs/data/* first via build_global_index.py
    python3 tools/build_site.py --check-only    # Verify all gates without modifying any file

Deterministic & idempotent:
    Computes an 8-char SHA-256 content hash over docs/assets/styles.css,
    docs/assets/search-worker.js, and normalized docs/assets/app.js, then stamps
    ?v=<hash> into docs/index.html and docs/assets/app.js.

Exits non-zero if ANY production or anti-slop gate fails.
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
STYLES_CSS = ASSETS_DIR / "styles.css"
APP_JS = ASSETS_DIR / "app.js"
WORKER_JS = ASSETS_DIR / "search-worker.js"
SW_JS = DOCS_DIR / "sw.js"
MANIFEST_WEB = DOCS_DIR / "manifest.webmanifest"

RULES_JSON = DATA_DIR / "rules.json"
REPEALED_JSON = DATA_DIR / "repealed.json"
JURISDICTIONS_JSON = DATA_DIR / "jurisdictions.json"
MANIFEST_JSON = DATA_DIR / "manifest.json"
GLOBAL_INDEX_GZ = DATA_DIR / "global-index.json.gz"

MAX_HTML_BYTES = 30 * 1024  # 30 KB hard ceiling

BANNED_INDIGO_HEXES = (
    "#6366f1",
    "#4f46e5",
    "#4338ca",
    "#3730a3",
    "#8b5cf6",
    "#7c3aed",
    "#a855f7",
)

# Raw emojis, checkmarks, info glyphs, and arrow glyphs forbidden in HTML / UI JS
FORBIDDEN_GLYPH_RE = re.compile(
    r"[\u2190-\u2199\u21a9-\u21aa\u2139\u2600-\u27bf\U0001f300-\U0001faff]"
)

INLINE_HANDLER_RE = re.compile(
    r"""(?<![.\w])on(?:click|dblclick|mousedown|mouseup|mouseover|mouseout|keydown|keyup|keypress|change|input|submit|focus|blur|load|error)\s*=\s*["']""",
    re.IGNORECASE,
)

WORKER_VER_RE = re.compile(r"(assets/search-worker\.js)(?:\?v=[0-9a-zA-Z_-]+)?")
STYLES_VER_RE = re.compile(r"(assets/styles\.css)(?:\?v=[0-9a-zA-Z_-]+)?")
APP_VER_RE = re.compile(r"(assets/app\.js)(?:\?v=[0-9a-zA-Z_-]+)?")


class HtmlAuditParser(html.parser.HTMLParser):
    """Collects tags, inline scripts/styles, event handlers, and local asset refs."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.h1_count = 0
        self.style_tags = 0
        self.inline_js_scripts: list[str] = []
        self.ld_json_blocks: list[str] = []
        self.inline_handlers: list[tuple[str, str]] = []
        self.local_refs: list[tuple[str, str]] = []
        self._in_script = False
        self._script_is_ld = False
        self._script_has_src = False
        self._script_buf: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        attr_map = {k.lower(): (v or "") for k, v in attrs}

        if t == "h1":
            self.h1_count += 1
        elif t == "style":
            self.style_tags += 1
        elif t == "script":
            self._in_script = True
            self._script_has_src = "src" in attr_map and bool(attr_map["src"].strip())
            self._script_is_ld = attr_map.get("type", "").strip().lower() == "application/ld+json"
            self._script_buf = []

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


def compute_asset_hash() -> str:
    """Deterministic 8-char SHA-256 over styles.css, search-worker.js, and normalized app.js."""
    hasher = hashlib.sha256()
    styles_bytes = STYLES_CSS.read_bytes()
    worker_bytes = WORKER_JS.read_bytes()
    app_text = APP_JS.read_text(encoding="utf-8")
    # Strip ?v=<hash> inside app.js before hashing so repeated runs are 100% idempotent
    app_norm = WORKER_VER_RE.sub(r"\1", app_text).encode("utf-8")

    hasher.update(b"styles.css\0")
    hasher.update(styles_bytes)
    hasher.update(b"\0search-worker.js\0")
    hasher.update(worker_bytes)
    hasher.update(b"\0app.js\0")
    hasher.update(app_norm)
    return hasher.hexdigest()[:8]


def stamp_cache_bust_hash(asset_hash: str) -> list[str]:
    """Stamp ?v=<asset_hash> into docs/index.html and docs/assets/app.js cleanly."""
    updated: list[str] = []

    html_orig = INDEX_HTML.read_text(encoding="utf-8")
    html_new = STYLES_VER_RE.sub(rf"\1?v={asset_hash}", html_orig)
    html_new = APP_VER_RE.sub(rf"\1?v={asset_hash}", html_new)
    if html_new != html_orig:
        INDEX_HTML.write_text(html_new, encoding="utf-8")
        updated.append("docs/index.html")

    app_orig = APP_JS.read_text(encoding="utf-8")
    app_new = WORKER_VER_RE.sub(rf"\1?v={asset_hash}", app_orig)
    if app_new != app_orig:
        APP_JS.write_text(app_new, encoding="utf-8")
        updated.append("docs/assets/app.js")

    return updated


def check_js_syntax(failures: list[str]) -> str:
    js_files = [APP_JS, WORKER_JS, SW_JS]
    for path in js_files:
        if not path.exists():
            failures.append(f"Missing JS file: {path.relative_to(ROOT)}")
            continue
        res = subprocess.run(
            ["node", "--check", str(path)],
            capture_output=True,
            text=True,
            check=False,
        )
        if res.returncode != 0:
            failures.append(
                f"node --check failed for {path.relative_to(ROOT)}: {res.stderr.strip() or res.stdout.strip()}"
            )
    return f"Checked {len(js_files)} JS files via node --check"


def check_html_gate(failures: list[str]) -> str:
    raw_bytes = INDEX_HTML.read_bytes()
    size = len(raw_bytes)
    html_text = raw_bytes.decode("utf-8")

    if size >= MAX_HTML_BYTES:
        failures.append(f"docs/index.html is {size:,} bytes (limit < {MAX_HTML_BYTES:,} bytes)")

    parser = HtmlAuditParser()
    parser.feed(html_text)
    parser.close()

    if parser.h1_count != 1:
        failures.append(f"docs/index.html must contain exactly 1 <h1> (found {parser.h1_count})")
    if parser.style_tags != 0:
        failures.append(f"docs/index.html contains {parser.style_tags} inline <style> tag(s)")
    if parser.inline_js_scripts:
        failures.append(
            f"docs/index.html contains {len(parser.inline_js_scripts)} inline <script> block(s)"
        )
    if parser.inline_handlers:
        failures.append(f"docs/index.html contains inline event handlers: {parser.inline_handlers}")

    for idx, block in enumerate(parser.ld_json_blocks):
        try:
            json.loads(block)
        except json.JSONDecodeError as exc:
            failures.append(f"docs/index.html JSON-LD block #{idx + 1} invalid: {exc}")

    bad_glyphs = sorted(set(FORBIDDEN_GLYPH_RE.findall(html_text)))
    if bad_glyphs:
        failures.append(f"docs/index.html contains forbidden raw emojis/glyphs: {bad_glyphs}")

    for required in ("assets/lean-logo.svg", "assets/lean-logo-white.svg", "Verified by"):
        if required not in html_text:
            failures.append(f"docs/index.html missing required trust branding token: {required!r}")

    missing_refs: list[str] = []
    for tag, ref in parser.local_refs:
        clean_ref = ref.split("?", 1)[0].split("#", 1)[0]
        target = (DOCS_DIR / clean_ref).resolve()
        if not target.exists():
            missing_refs.append(f"<{tag}> -> {ref}")
    if missing_refs:
        failures.append(f"docs/index.html references missing local files: {missing_refs}")

    return f"{size:,} B (<30 KB), 1 <h1>, 0 inline JS/CSS, {len(parser.local_refs)} local refs verified"


def check_app_js_gate(failures: list[str]) -> str:
    app_text = APP_JS.read_text(encoding="utf-8")

    if '"use strict"' not in app_text:
        failures.append('docs/assets/app.js missing "use strict"')

    for required in ("assets/lean-logo.svg", "Verified by"):
        if required not in app_text:
            failures.append(f"docs/assets/app.js missing required trust branding: {required!r}")

    inline_hits = INLINE_HANDLER_RE.findall(app_text)
    if inline_hits:
        failures.append(f"docs/assets/app.js contains inline event handlers: {inline_hits}")

    bad_glyphs = sorted(set(FORBIDDEN_GLYPH_RE.findall(app_text)))
    if bad_glyphs:
        failures.append(f"docs/assets/app.js contains forbidden raw emojis/glyphs: {bad_glyphs}")

    return (
        f"{len(app_text.encode('utf-8')):,} B, {len(inline_hits)} inline handlers, "
        f"{len(bad_glyphs)} raw emojis, Verified-by-Lean seal present"
    )


def check_css_gate(failures: list[str]) -> str:
    css_text = STYLES_CSS.read_text(encoding="utf-8")
    css_low = css_text.lower()

    found_banned = [h for h in BANNED_INDIGO_HEXES if h in css_low]
    if found_banned:
        failures.append(f"docs/assets/styles.css contains banned Tailwind indigo/violet hexes: {found_banned}")

    no_comments = re.sub(r"/\*.*?\*/", "", css_text, flags=re.DOTALL)
    grad_hits = re.findall(r"(?:linear|radial)-gradient\s*\(", no_comments, flags=re.IGNORECASE)
    if grad_hits:
        failures.append(f"docs/assets/styles.css contains forbidden CSS gradients: {grad_hits}")

    no_root = re.sub(r":root\s*\{[^}]*\}", "", no_comments, flags=re.DOTALL)
    hexes_outside_root = re.findall(r"#[0-9a-fA-F]{3,8}\b", no_root)
    if len(hexes_outside_root) > 10:
        failures.append(
            f"docs/assets/styles.css has {len(hexes_outside_root)} hex literals outside :root (limit <= 10)"
        )

    return f"0 banned hexes, 0 gradients, {len(hexes_outside_root)} hex literals outside :root"


def check_sw_and_web_assets(failures: list[str]) -> str:
    sw_text = SW_JS.read_text(encoding="utf-8")
    arrays = re.findall(r"const\s+(?:SHELL_ASSETS|INITIAL_SHARDS)\s*=\s*\[(.*?)\];", sw_text, flags=re.DOTALL)
    if len(arrays) < 2:
        failures.append("docs/sw.js missing SHELL_ASSETS or INITIAL_SHARDS precache lists")
        return "SW precache lists missing"

    precache_paths: list[str] = []
    for block in arrays:
        precache_paths.extend(re.findall(r'["\']([^"\']+)["\']', block))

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
        failures.append(f"docs/sw.js precache references missing files: {missing}")

    if not MANIFEST_WEB.exists():
        failures.append("docs/manifest.webmanifest missing")
    else:
        try:
            mf = json.loads(MANIFEST_WEB.read_text(encoding="utf-8"))
            for icon in mf.get("icons", []):
                icon_src = icon.get("src", "")
                if icon_src and not (DOCS_DIR / icon_src).exists():
                    failures.append(f"manifest.webmanifest icon missing: {icon_src}")
        except json.JSONDecodeError as exc:
            failures.append(f"docs/manifest.webmanifest invalid JSON: {exc}")

    for hygiene in (".nojekyll", "robots.txt", "sitemap.xml", "404.html"):
        if not (DOCS_DIR / hygiene).exists():
            failures.append(f"Missing web hygiene file: docs/{hygiene}")

    return f"{len(precache_paths)} SW precache paths + webmanifest + hygiene files verified"


def check_data_corpus_gate(failures: list[str]) -> str:
    # 1. rules.json (58)
    try:
        rules_obj: dict[str, Any] = json.loads(RULES_JSON.read_text(encoding="utf-8"))
        rules_list = rules_obj.get("rules", [])
        if len(rules_list) != 58:
            failures.append(f"docs/data/rules.json expected 58 rules, got {len(rules_list)}")
    except Exception as exc:
        failures.append(f"docs/data/rules.json failed to parse: {exc}")
        rules_list = []

    # 2. repealed.json (45)
    try:
        rep_obj: dict[str, Any] = json.loads(REPEALED_JSON.read_text(encoding="utf-8"))
        rep_list = rep_obj.get("entries", [])
        if len(rep_list) != 45:
            failures.append(f"docs/data/repealed.json expected 45 entries, got {len(rep_list)}")
    except Exception as exc:
        failures.append(f"docs/data/repealed.json failed to parse: {exc}")
        rep_list = []

    # 3. jurisdictions.json (37)
    try:
        juris_list: list[Any] = json.loads(JURISDICTIONS_JSON.read_text(encoding="utf-8"))
        if not isinstance(juris_list, list) or len(juris_list) != 37:
            failures.append(f"docs/data/jurisdictions.json expected 37 items, got {len(juris_list)}")
    except Exception as exc:
        failures.append(f"docs/data/jurisdictions.json failed to parse: {exc}")
        juris_list = []

    # 4. manifest.json + all 50 shards
    shards_checked = 0
    total_rows_checked = 0
    try:
        manifest_obj: dict[str, Any] = json.loads(MANIFEST_JSON.read_text(encoding="utf-8"))
        shards = manifest_obj.get("shards", [])
        if len(shards) != 50:
            failures.append(f"docs/data/manifest.json expected 50 shards, got {len(shards)}")
        if manifest_obj.get("total_binding") != 1162516:
            failures.append(
                f"docs/data/manifest.json expected total_binding=1162516, got {manifest_obj.get('total_binding')}"
            )

        for sh in shards:
            rel_file = sh.get("file", "")
            shard_path = DOCS_DIR / rel_file
            if not shard_path.exists():
                failures.append(f"Missing shard file: docs/{rel_file}")
                continue
            try:
                with gzip.open(shard_path, "rb") as fh:
                    shard_data = json.loads(fh.read().decode("utf-8"))
                rows = shard_data.get("rows", [])
                expected_norms = sh.get("norms")
                if len(rows) != expected_norms:
                    failures.append(
                        f"Shard {sh.get('slug')} row count mismatch: file has {len(rows)}, manifest has {expected_norms}"
                    )
                shards_checked += 1
                total_rows_checked += len(rows)
            except Exception as exc:
                failures.append(f"Failed to decompress/parse shard docs/{rel_file}: {exc}")
    except Exception as exc:
        failures.append(f"docs/data/manifest.json failed to parse: {exc}")

    # 5. global-index.json.gz
    global_acts = 0
    global_kws = 0
    if not GLOBAL_INDEX_GZ.exists():
        failures.append("Missing docs/data/global-index.json.gz")
    else:
        try:
            with gzip.open(GLOBAL_INDEX_GZ, "rb") as fh:
                gidx = json.loads(fh.read().decode("utf-8"))
            g_shards = gidx.get("shards", [])
            global_acts = len(gidx.get("acts", []))
            global_kws = len(gidx.get("keywords", {}))
            if len(g_shards) != 50:
                failures.append(f"global-index.json.gz expected 50 shards, got {len(g_shards)}")
            if global_acts == 0 or global_kws == 0:
                failures.append("global-index.json.gz has empty acts or keywords")
        except Exception as exc:
            failures.append(f"Failed to decompress/parse docs/data/global-index.json.gz: {exc}")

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
        ("JS Syntax Gate", check_js_syntax),
        ("HTML & Branding Gate", check_html_gate),
        ("App JS Anti-Slop Gate", check_app_js_gate),
        ("CSS Anti-Slop Gate", check_css_gate),
        ("SW & Web Asset Gate", check_sw_and_web_assets),
        ("Data Corpus & 50-Shard Gate", check_data_corpus_gate),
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

    print(f"\nALL 6 PRODUCTION & ANTI-SLOP GATES PASSED in {elapsed:.2f}s (v={asset_hash}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
