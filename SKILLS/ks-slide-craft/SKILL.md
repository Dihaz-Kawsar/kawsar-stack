---
id: ks-slide-craft
name: ks-slide-craft
tier: domain
description: Zero-dependency animated HTML presentation and pitch-deck craft with strict 16:9 viewport-fit verification, crisp visual hierarchy, and keyboard navigation.
triggers: [slides, presentation, pitch deck, keynote, deck, slide deck, talk, webinar]
---

# Animated HTML Presentation & Pitch-Deck Craft

## When to Use
Creating technical talks, architecture briefings, product pitch decks, or interactive zero-dependency HTML slide decks.

## Hard Visual & Structural Rules
- **Strict Viewport Fit (Zero Clipping / Zero Scrollbars Inside Slides):** Every slide MUST fit cleanly inside a `100vw x 100dvh` (16:9 desktop + responsive mobile) stage with generous breathing room. Maximum ~40–60 words per slide; prefer big display headlines, crisp diagrams/SVG visuals, live metric cards, and code excerpts <=12 lines over walls of text.
- **Subject-Authentic Art Direction:** Choose light editorial, studio monochrome, or dark cinema palette from the presentation's topic (never generic purple-blue AI gradients or bare system fonts). Load a distinctive display + body + monospace font pairing.
- **Tactile Deck Controls & Choreography:**
  - Keyboard navigation (`ArrowRight`/`Space`/`PageDown`, `ArrowLeft`/`PageUp`, `Home`/`End`, `G` slide overview grid, `F` fullscreen, `N` speaker notes toggle).
  - URL hash deep-linking (`#slide-3`), animated progress bar, slide counter (`03 / 10`), touch swipe support, print/PDF `@media print` clean pagination, and staggered per-slide entrance motion gated by `prefers-reduced-motion`.
- **Distinct Slide Layouts:** Vary slide archetypes across the deck (hero title, big stat/proof, split diagram + takeaway, comparison matrix, architecture SVG/code spotlight, closing CTA) — never repeat the same bullet list template 8 times.

## Steps
1. **Slide Outline & Visual Direction (6 lines):** Audience, narrative arc (slide-by-slide titles + archetype per slide), chosen palette & typography, and key data/diagrams to verify from source files (zero invented metrics).
2. **Build Self-Contained Deck:** Single clean HTML file (or minimal HTML/CSS/JS bundle) with inline SVG diagrams/icons, keyboard + hash + overview + speaker-notes + print CSS.
3. **Mechanical + Browser Viewport-Fit Verification:**
   - Run `ks-run ui-audit .`.
   - Serve over `localhost` and step through EVERY slide in a real browser at **1440x900** (and spot-check **390px** mobile), verifying zero clipped text, zero unexpected scrollbars, crisp contrast, working keyboard navigation, and 0 console errors. Execute 1 polish pass if any slide feels dense or flat, then stop temporary servers.
   - Run `ks-run gate --double-confirm`.

## Stop When
Every slide fits its viewport cleanly with zero overflow/clipping, keyboard + overview + print modes work, `ks-run ui-audit` passes, and `ks-run gate --double-confirm` emits `KS-GATE-PASS`.
