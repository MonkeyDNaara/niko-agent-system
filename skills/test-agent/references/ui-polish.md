# UI audit and polish (Test Agent, UI-heavy changes)

Adapted from affaan-m/ECC (MIT): skills `design-system` (audit + "AI slop" check only) and
`make-interfaces-feel-better` (commit 4adeee6), shortened (Niko, 2026-12-09, ECC C10).

**When:** issues that are mainly UI (new screen, redesign, theme), or Niko says "UI
polieren" / "UI-Audit". Not in every frontend review. The project's own design rules win
(e.g. [[morgenmachich-design-system]]); this file fills the gaps.

## 1. Audit (score 0–10 each, with file:line and a fix)
1. Colour: palette tokens/variables, no stray hex values
2. Typography hierarchy: h1 > h2 > h3 > body > caption, no skipped levels
3. Spacing rhythm: one scale (4/8/16 …), no arbitrary values
4. Component consistency: similar things look and behave alike
5. Responsive: 1440 px and 390 px, no overflow or overlap
6. Dark/light theme complete
7. Motion purposeful; respects `prefers-reduced-motion`
8. Accessibility: contrast, focus visible, hit areas
9. Density: not cluttered, not empty
10. States: hover, focus, loading, empty, error

## 2. Generic-AI-design check
Gradients everywhere, purple-to-blue defaults, glass cards without reason, everything
rounded, scroll animations on every block, centred hero over a stock gradient, default
font stack without character. Name each hit; Niko decides.

## 3. Polish details
- **Nested radii:** outer radius = inner radius + padding (large padding → separate surfaces).
- **Optical alignment:** play/arrow icons often need a 1–2 px nudge; fix the SVG first.
- **Borders** for separation and focus rings; **shadows** subtle and transparent for depth.
- **Text:** `text-wrap: balance` on headings, `pretty` on short body text (not on long
  prose/code); `font-variant-numeric: tabular-nums` for counters, timers, tables, stats.
- **Images:** subtle inset outline (`outline: 1px solid rgb(0 0 0 / .1); outline-offset: -1px`,
  white alpha in dark mode).
- **Motion:** transitions for state changes, keyframes only for one-shot entrances; exit
  shorter than enter (~150 ms); press `scale(.96)` optional.
- **Never `transition: all`** — list the properties; `will-change` only for transform/opacity.
- **Hit areas** ≥ 40×40 px, ideally 44×44 (pseudo-element if the icon is smaller), no overlap.
- macOS font smoothing on the root only if the project doesn't set it already.

## Output
Scores table, AI-design hits, then polish changes as rows `principle · before · after ·
file:line`. Findings are MEDIUM unless they break a11y (HIGH per review-react-ts.md).
