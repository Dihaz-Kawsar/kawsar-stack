#!/usr/bin/env python3
"""Static visual craft, typography, motion, accessibility, and responsive auditor for /ks-design and /ks-build."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import walk_repo  # noqa: E402

SYSTEM_DISPLAY_RE = re.compile(
    r"--font-(?:display|heading)\s*:\s*['\"]?(?:system-ui|-apple-system|Segoe UI|Helvetica Neue|Roboto|Inter|Arial)\b",
    re.I,
)
LOREM_RE = re.compile(r"\blorem\s+ipsum\b", re.I)
STOCK_COPY_RE = re.compile(
    r"\b(?:unlock\s+your\s+potential|take\s+your\s+\w+\s+to\s+the\s+next\s+level|seamless\s+experience|elevate\s+your\s+workflow|revolutionize\s+your)\b",
    re.I,
)
PURPLE_SLOP_RE = re.compile(
    r"(?:linear-gradient\([^)]*(?:#(?:6366f1|7c3aed|8b5cf6|a855f7|4f46e5)|purple)[^)]*(?:#(?:3b82f6|2563eb|06b6d4)|blue)|"
    r"\bfrom-(?:indigo|purple|violet)-[456]00\b[^\"'\n]{0,60}\bto-(?:blue|cyan|indigo|purple)-[456]00\b)",
    re.I,
)
KEYFRAME_RE = re.compile(r"@keyframes\s+([A-Za-z0-9_-]+)")
FRAMEWORK_MOTION_RE = re.compile(
    r"(?:framer-motion|\bmotion\.[a-z]+|\bgsap\.|\banime\s*\(|animate-(?:[a-z0-9_-]+|\[[^\]]+\])|transition-(?:all|transform|opacity|colors))",
    re.I,
)
TRANSITION_RE = re.compile(r"\btransition\s*:", re.I)
BEZIER_RE = re.compile(r"cubic-bezier\s*\(", re.I)
REDUCED_MOTION_RE = re.compile(r"prefers-reduced-motion|motion-reduce:", re.I)
FOCUS_VISIBLE_RE = re.compile(r":focus-visible\b|focus-visible:", re.I)
OUTLINE_NONE_RE = re.compile(r"\boutline\s*:\s*(?:none|0)\b", re.I)
VH_100_RE = re.compile(r"\b100vh\b", re.I)
DVH_100_RE = re.compile(r"\b100dvh\b", re.I)
MEDIA_RE = re.compile(r"@media\b|\b(?:sm|md|lg|xl|2xl):", re.I)
FONT_IMPORT_RE = re.compile(
    r"fonts\.googleapis\.com|@font-face|fonts\.bunny\.net|fontshare|next/font|@fontsource/",
    re.I,
)
IMG_NO_ALT_RE = re.compile(r"<img\b(?![^>]*\balt=)[^>]*>", re.I)
HTML_TAG_RE = re.compile(r"<html\b[^>]*>", re.I)
USER_SCALABLE_NO_RE = re.compile(r'name=["\']viewport["\'][^>]*user-scalable\s*=\s*no|user-scalable\s*=\s*no[^>]*name=["\']viewport["\']', re.I)


def _safe_read(p: Path) -> str:
    try:
        if not p.is_file() or p.stat().st_size > 2_000_000:
            return ""
        return p.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def audit_target(target: Path) -> dict[str, object]:
    html_files: list[Path] = []
    css_files: list[Path] = []
    component_files: list[Path] = []
    js_files: list[Path] = []

    if target.is_file():
        files = [target]
    else:
        # walk_repo already filters IGNORE_DIRS relative to target (safe even under /build/ parent paths)
        files = list(walk_repo(target, max_files=2000))

    for p in files:
        ext = p.suffix.lower()
        if ext in {".html", ".htm"}:
            html_files.append(p)
        elif ext in {".css", ".scss"}:
            css_files.append(p)
        elif ext in {".tsx", ".jsx", ".vue", ".svelte"}:
            component_files.append(p)
        elif ext in {".js", ".mjs", ".ts"}:
            js_files.append(p)

    if not html_files and not css_files and not component_files:
        return {
            "target": str(target),
            "status": "N/A",
            "files_scanned": {"html": 0, "css": 0, "components": 0, "js": len(js_files)},
            "metrics": {},
            "craft_score_10": None,
            "blockers": [],
            "warnings": [],
        }

    all_html = "\n".join(_safe_read(p) for p in html_files)
    all_css = "\n".join(_safe_read(p) for p in css_files)
    all_comp = "\n".join(_safe_read(p) for p in component_files)
    all_js = "\n".join(_safe_read(p) for p in js_files)

    markup = all_html + "\n" + all_comp
    inline_styles = re.findall(r"<style[^>]*>([\s\S]*?)</style>", markup, re.I)
    inline_scripts = re.findall(r"<script[^>]*>([\s\S]*?)</script>", markup, re.I)
    combined_css = all_css + "\n" + "\n".join(inline_styles)
    combined_js = all_js + "\n" + all_comp + "\n" + "\n".join(inline_scripts)
    css_lines = sum(len(_safe_read(p).splitlines()) for p in css_files) + sum(len(s.splitlines()) for s in inline_styles)

    keyframes = sorted(set(KEYFRAME_RE.findall(combined_css)))
    fw_motion_hits = len(FRAMEWORK_MOTION_RE.findall(all_comp + "\n" + all_html))
    transitions = len(TRANSITION_RE.findall(combined_css))
    beziers = len(BEZIER_RE.findall(combined_css))
    has_custom_font = bool(FONT_IMPORT_RE.search(markup + "\n" + combined_css + "\n" + all_js))
    has_reduced_motion = bool(REDUCED_MOTION_RE.search(combined_css + "\n" + all_comp))
    has_focus_visible = bool(FOCUS_VISIBLE_RE.search(combined_css + "\n" + all_comp))
    has_media = bool(MEDIA_RE.search(combined_css + "\n" + all_comp))
    has_canvas = bool(re.search(r"<canvas\b", markup, re.I))
    has_raf = bool(re.search(r"\brequestAnimationFrame\b", combined_js))
    has_canvas_or_svg = has_canvas or bool(re.search(r"<svg\b", markup, re.I))
    has_viewport = bool(re.search(r'name=["\']viewport["\']', all_html, re.I))
    has_main = bool(re.search(r"<main\b", markup, re.I))
    html_open_tags = HTML_TAG_RE.findall(all_html)
    missing_html_lang = bool(html_open_tags and not any(re.search(r"\blang\s*=", t, re.I) for t in html_open_tags))
    squeezed_3col = bool(
        has_canvas
        and re.search(r"grid-template-columns\s*:\s*\d+px\s+minmax\([^)]*1fr\)\s+\d+px", combined_css, re.I)
    )
    has_additive_glow = bool(re.search(r"globalCompositeOperation\s*=\s*['\"](?:lighter|screen)['\"]", combined_js))
    has_styling = bool(combined_css.strip() or component_files)

    warnings: list[str] = []
    blockers: list[str] = []

    if html_files and not has_viewport:
        blockers.append('Missing <meta name="viewport"> in HTML')
    if html_files and USER_SCALABLE_NO_RE.search(all_html):
        blockers.append("Viewport meta disables pinch-zoom (user-scalable=no fails WCAG 1.4.4)")
    if html_files and missing_html_lang:
        warnings.append('Missing lang attribute on <html> tag (e.g. <html lang="en">)')
    if markup and IMG_NO_ALT_RE.search(markup):
        blockers.append("Found <img> tag missing alt attribute")
    if LOREM_RE.search(markup):
        blockers.append("Found placeholder 'lorem ipsum' copy in markup")
    if STOCK_COPY_RE.search(markup):
        warnings.append("Generic stock AI marketing copy detected; write domain-authentic copy")
    if PURPLE_SLOP_RE.search(combined_css + "\n" + markup):
        warnings.append("Generic purple-blue AI gradient detected; use domain-authentic color palette")
    if SYSTEM_DISPLAY_RE.search(combined_css) or (has_styling and not has_custom_font):
        warnings.append("Display typography uses default system font (no @font-face, next/font, or expressive webfont loaded)")
    if has_styling and len(keyframes) < 3 and fw_motion_hits < 3:
        warnings.append(
            f"Low motion richness: only {len(keyframes)} CSS @keyframes and {fw_motion_hits} motion primitives; add entrance choreography & tactile state motion"
        )
    if combined_css.strip() and beziers == 0 and fw_motion_hits == 0:
        warnings.append("No custom cubic-bezier easing curves found; replace flat default easing with purposeful ease-out / spring curves")
    if has_styling and not has_reduced_motion:
        warnings.append("Missing prefers-reduced-motion accessibility guard")
    if OUTLINE_NONE_RE.search(combined_css) and not has_focus_visible:
        blockers.append("CSS removes focus outlines (outline: none/0) without :focus-visible replacement")
    elif has_styling and not has_focus_visible:
        warnings.append("Missing :focus-visible keyboard focus styling")
    if has_styling and not has_media:
        warnings.append("No responsive @media or utility breakpoints found (verify 390px mobile + 1440px desktop)")
    if VH_100_RE.search(combined_css) and not DVH_100_RE.search(combined_css):
        warnings.append("Uses 100vh without 100dvh fallback (clips under mobile browser bars)")
    if markup and not has_main:
        warnings.append("Missing semantic <main> landmark")
    if squeezed_3col:
        warnings.append("Canvas stage is squeezed between two fixed sidebars (3-column grid); use >=65% viewport stage + at most 1 sidebar")
    if has_canvas and has_raf and not has_additive_glow:
        warnings.append("Animated canvas renderer uses no additive glow blending (globalCompositeOperation = 'lighter'/'screen') for energy/impact VFX")

    score = 10
    score -= min(4, len(blockers) * 2)
    score -= min(5, len(warnings))
    score = max(1, score)

    return {
        "target": str(target),
        "status": "OK" if not blockers else "BLOCKED",
        "files_scanned": {
            "html": len(html_files),
            "css": len(css_files),
            "components": len(component_files),
            "js": len(js_files),
        },
        "metrics": {
            "css_lines": css_lines,
            "keyframes_count": len(keyframes),
            "keyframes": keyframes[:15],
            "framework_motion_hits": fw_motion_hits,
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
    ap.add_argument("target", nargs="?", default=".", help="HTML/CSS/component file or project directory (default: .)")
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
        print(f"=== Kawsar-Stack UI Craft Audit ({res['target']}) ===")
        if res["craft_score_10"] is None:
            print("Craft Score: N/A (no frontend/UI files found)")
        else:
            m = res["metrics"]
            print(
                f"Craft Score: {res['craft_score_10']}/10 | CSS: {m['css_lines']} lines | "
                f"@keyframes: {m['keyframes_count']} | motion primitives: {m['framework_motion_hits']} | "
                f"cubic-bezier: {m['custom_bezier_count']} | custom font: {m['custom_font_loaded']}"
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
                print("OK: Strong typography, motion richness, accessibility, and responsive layout.")
    return 1 if (args.strict and res["blockers"]) else 0


if __name__ == "__main__":
    raise SystemExit(main())
