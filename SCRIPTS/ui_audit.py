#!/usr/bin/env python3
"""Static visual craft, typography, motion, accessibility, and CSS bloat auditor for /ks-design."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import IGNORE_DIRS, walk_repo  # noqa: E402

SYSTEM_DISPLAY_RE = re.compile(
    r"--font-(?:display|heading)\s*:\s*['\"]?(?:system-ui|-apple-system|Segoe UI|Helvetica Neue|Roboto|Inter|Arial)\b",
    re.I,
)
LOREM_RE = re.compile(r"\blorem\s+ipsum\b", re.I)
PURPLE_SLOP_RE = re.compile(r"linear-gradient\([^)]*(?:#(?:6366f1|7c3aed|8b5cf6|a855f7|4f46e5)|purple)[^)]*(?:#(?:3b82f6|2563eb|06b6d4)|blue)", re.I)
KEYFRAME_RE = re.compile(r"@keyframes\s+([A-Za-z0-9_-]+)")
TRANSITION_RE = re.compile(r"\btransition\s*:", re.I)
BEZIER_RE = re.compile(r"cubic-bezier\s*\(", re.I)
REDUCED_MOTION_RE = re.compile(r"prefers-reduced-motion", re.I)
FOCUS_VISIBLE_RE = re.compile(r":focus-visible\b", re.I)
MEDIA_RE = re.compile(r"@media\b", re.I)
FONT_IMPORT_RE = re.compile(r"fonts\.googleapis\.com|@font-face|fonts\.bunny\.net|fontshare", re.I)
IMG_NO_ALT_RE = re.compile(r"<img\b(?![^>]*\balt=)[^>]*>", re.I)


def audit_target(target: Path) -> dict[str, object]:
    html_files: list[Path] = []
    css_files: list[Path] = []
    js_files: list[Path] = []

    if target.is_file():
        files = [target]
    else:
        files = [p for p in walk_repo(target, max_files=2000) if not any(part in IGNORE_DIRS for part in p.parts)]

    for p in files:
        ext = p.suffix.lower()
        if ext in {".html", ".htm"}:
            html_files.append(p)
        elif ext in {".css", ".scss"}:
            css_files.append(p)
        elif ext in {".js", ".mjs", ".ts", ".jsx", ".tsx"}:
            js_files.append(p)

    all_html = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in html_files)
    all_css = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in css_files)
    all_js = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in js_files)
    inline_styles = re.findall(r"<style[^>]*>([\s\S]*?)</style>", all_html, re.I)
    inline_scripts = re.findall(r"<script[^>]*>([\s\S]*?)</script>", all_html, re.I)
    combined_css = all_css + "\n" + "\n".join(inline_styles)
    combined_js = all_js + "\n" + "\n".join(inline_scripts)
    css_lines = sum(len(p.read_text(encoding="utf-8", errors="replace").splitlines()) for p in css_files) + sum(
        len(s.splitlines()) for s in inline_styles
    )

    keyframes = sorted(set(KEYFRAME_RE.findall(combined_css)))
    transitions = len(TRANSITION_RE.findall(combined_css))
    beziers = len(BEZIER_RE.findall(combined_css))
    has_custom_font = bool(FONT_IMPORT_RE.search(all_html + "\n" + combined_css))
    has_reduced_motion = bool(REDUCED_MOTION_RE.search(combined_css))
    has_focus_visible = bool(FOCUS_VISIBLE_RE.search(combined_css))
    has_media = bool(MEDIA_RE.search(combined_css))
    has_canvas = bool(re.search(r"<canvas\b", all_html, re.I))
    has_canvas_or_svg = has_canvas or bool(re.search(r"<svg\b", all_html, re.I))
    has_viewport = bool(re.search(r'name=["\']viewport["\']', all_html, re.I))
    has_main = bool(re.search(r"<main\b", all_html, re.I))
    squeezed_3col = bool(
        has_canvas
        and re.search(r"grid-template-columns\s*:\s*\d+px\s+minmax\([^)]*1fr\)\s+\d+px", combined_css, re.I)
    )
    has_additive_glow = bool(re.search(r"globalCompositeOperation\s*=\s*['\"](?:lighter|screen)['\"]", combined_js))

    warnings: list[str] = []
    blockers: list[str] = []

    if html_files and not has_viewport:
        blockers.append("Missing <meta name=\"viewport\"> in HTML")
    if html_files and IMG_NO_ALT_RE.search(all_html):
        blockers.append("Found <img> tag missing alt attribute")
    if LOREM_RE.search(all_html):
        blockers.append("Found placeholder 'lorem ipsum' copy in HTML")
    if PURPLE_SLOP_RE.search(combined_css):
        warnings.append("Generic purple-blue AI gradient detected; use domain-authentic color palette")
    if SYSTEM_DISPLAY_RE.search(combined_css) or (combined_css.strip() and not has_custom_font):
        warnings.append("Display typography uses default system font (no @font-face or expressive webfont loaded)")
    if combined_css.strip() and len(keyframes) < 3:
        warnings.append(f"Low motion richness: only {len(keyframes)} CSS @keyframes ({keyframes}); add entrance choreography & tactile state motion")
    if combined_css.strip() and beziers == 0:
        warnings.append("No custom cubic-bezier easing curves found; replace flat default easing with purposeful ease-out / spring curves")
    if combined_css.strip() and not has_reduced_motion:
        warnings.append("Missing @media (prefers-reduced-motion: reduce) accessibility guard")
    if combined_css.strip() and not has_focus_visible:
        warnings.append("Missing :focus-visible keyboard focus styling")
    if html_files and combined_css.strip() and not has_media:
        warnings.append("No @media responsive breakpoints found (check 390px mobile + 1440px desktop)")
    if html_files and not has_main:
        warnings.append("Missing semantic <main> landmark in HTML")
    if css_lines > 1200:
        warnings.append(f"CSS size is {css_lines} lines (>1200); tighten shared tokens/utilities to avoid bloated styles")
    if squeezed_3col:
        warnings.append("Canvas stage is squeezed between two fixed sidebars (3-column grid); use >=65% viewport stage + at most 1 sidebar")
    if has_canvas and not has_additive_glow:
        warnings.append("Canvas renderer uses no additive glow blending (globalCompositeOperation = 'lighter'/'screen') for energy/impact VFX")

    score = 10
    score -= min(4, len(blockers) * 2)
    score -= min(5, len(warnings))
    score = max(1, score)

    return {
        "target": str(target),
        "files_scanned": {"html": len(html_files), "css": len(css_files), "js": len(js_files)},
        "metrics": {
            "css_lines": css_lines,
            "keyframes_count": len(keyframes),
            "keyframes": keyframes[:15],
            "transitions_count": transitions,
            "custom_bezier_count": beziers,
            "custom_font_loaded": has_custom_font,
            "has_canvas_or_svg": has_canvas_or_svg,
            "has_reduced_motion": has_reduced_motion,
            "has_focus_visible": has_focus_visible,
            "has_responsive_media": has_media,
        },
        "craft_score_10": score,
        "blockers": blockers,
        "warnings": warnings,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Static visual craft, typography, motion, and accessibility auditor.")
    ap.add_argument("target", nargs="?", default=".", help="HTML/CSS file or project directory (default: .)")
    ap.add_argument("--json", action="store_true", help="Output structured JSON")
    ap.add_argument("--strict", action="store_true", help="Exit 1 if blockers exist")
    args = ap.parse_args()

    t = Path(args.target).resolve()
    if not t.exists():
        print(f"ERROR: Target not found: {args.target}", file=sys.stderr)
        return 2

    res = audit_target(t)
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        m = res["metrics"]
        print(f"=== Kawsar-Stack UI Craft Audit ({res['target']}) ===")
        print(
            f"Craft Score: {res['craft_score_10']}/10 | CSS: {m['css_lines']} lines | "
            f"@keyframes: {m['keyframes_count']} | cubic-bezier: {m['custom_bezier_count']} | "
            f"custom font: {m['custom_font_loaded']}"
        )
        if res["blockers"]:
            print("\n[BLOCKERS]:")
            for b in res["blockers"]:
                print(f"  - {b}")
        if res["warnings"]:
            print("\n[VISUAL / CRAFT GAPS]:")
            for w in res["warnings"]:
                print(f"  - {w}")
        if not res["blockers"] and not res["warnings"]:
            print("OK: Strong typography, motion richness, accessibility, and lean CSS.")
    return 1 if (args.strict and res["blockers"]) else 0


if __name__ == "__main__":
    raise SystemExit(main())
