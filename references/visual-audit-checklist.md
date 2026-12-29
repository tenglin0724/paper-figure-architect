# 15-Point Mandatory Visual Self-Audit Checklist

Run `scripts/check_figure_health.py` first, then visually inspect **BOTH the full PNG and all 4 zoomed quadrant crops (`zoom_tl/tr/bl/br.png`)** via `read_file` (`MediaResolution="high"`). **Every single item must PASS before presenting the figure to the user.**

---

## Category A: Typography & Glyph Integrity
- [ ] **1. Zero Missing Glyphs / Tofu (`□`):** `check_figure_health.py` reports **0** `UserWarning: Glyph ... missing` lines. Never use raw Unicode subscripts (`s₁`), Greek (`Δ`), or arrows (`→`, `↓`, `⊙`) in fonts lacking them—always wrap math symbols in `$s_1$`, `$\Delta$`, `$\to$`, `$\downarrow$`, `$\odot$` and draw `✓`/`✗` with `draw_check`/`draw_cross`.
- [ ] **2. Single-Family Font Harmony:** All non-math titles, sub-labels, and math Latin/digits share ONE cohesive family (`Comic Neue` in `sketch` mode; `Roboto` in `editorial` mode). No Serif/Sans clash, no mixed wide+narrow handwritten fonts.
- [ ] **3. Print-Scale Legibility:** On an `18–19.5 in` wide 2-column canvas (which shrinks to `~6.8 in` in LaTeX), module titles are **`>= 9.8 pt`**, sub-labels are **`>= 7.8 pt`**, and zero letters look cramped or microscopic in zoomed crops.

## Category B: Geometry & Zero-Crossing Audit
- [ ] **4. Zero Text–Line / Text–Arrow Collisions:** No arrow shaft, arrowhead, dashed bus, or dotted separator line passes over or within 2 px of any letter (check `π(b)` arcs, `V_pos/V_neg` arrows, `Δcos` labels, and `∇Θ` feedback buses!).
- [ ] **5. Zero Operator / Node Pinching:** Operators (`⊙`, `+`, `×`) between side-by-side boxes have at least `0.28+` open gap and never touch adjacent borders; `+` residual circles never overlap box corners.
- [ ] **6. Flow-Aligned & Well-Proportioned Shapes:** Every bottleneck/projector trapezoid tapers in the exact direction of dataflow with crisp architectural slope (`taper_ratio=0.34–0.42`; never flat pancake trapezoids or mismatched half-wrappers; prefer `draw_lowrank_hourglass` for symmetric `A → r → B`).
- [ ] **7. Clean Bus Routing:** Gradient/feedback loops enter trainable modules via open dedicated edges without crossing residual streams, LM-head bars, or input arrows.

## Category C: Aesthetic & Anti-AI Hygiene
- [ ] **8. Zero AI-Listing / SaaS Smells:** No fake web-app top title banner, no numbered `1./2./3.` dashboard cards, no stacked rounded pill-soup, and **zero wispy gray redundant footnotes** (e.g., `crop · flip · jitter`, `same domain, in-batch`).
- [ ] **9. Disciplined Palette & High Contrast:** Strictly `<= 2` muted print accent colors + matte neutral grays for all frozen/base components. If diagonal hachure shading is enabled (`sketch` mode), opacity is subtle (`alpha <= 0.065`) so text contrast remains razor-sharp.
- [ ] **10. Balanced Left–Right Density:** No giant hollow boxes with 2 floating words; `(a)` Method and `(b)` Mechanism/Eval feel equally rich, structured, and intentional.

## Category D: Scientific Fidelity & Camera-Ready Export
- [ ] **11. 100% Real Data & Authentic Photos:** Every metric, percentage, model layer count, and benchmark image matches verified project logs/JSONs—zero placeholder numbers, zero fabricated curves, zero clipped/header-polluted image crops.
- [ ] **12. Camera-Ready Vector PDF:** Both 300 DPI PNG and vector PDF (`pdf.fonttype=42`, no Type 3 bitmapped fonts) are saved cleanly and ready for `\includegraphics[width=\textwidth]{...}` without `\resizebox` distortion.

## Category E: Information Clarity & Density Polish
- [ ] **13. Zero Undefined Shorthand:** Every Greek symbol or ratio shown inside the diagram is either standard/obvious or defined inside the figure itself—never force the reviewer to hunt for `ρ_mem = κ/η + 2δ` in the prose just to read the figure!
- [ ] **14. Anti-Equation-Void & Compact Aspect:** No short formula floats alone inside a wide empty box; pair equations horizontally with runtime/accuracy specs (`draw_equation_spec_card`). Keep 2-column canvas aspect compact (`~2.8–3.3`).
- [ ] **15. Visually Distinct Data Structures:** Distinct tensors/buffers never use identical recolored grids (e.g., dense embeddings = feature heatmap, indices = integer lookup table, continuous weights = centered zero-baseline signed bars).

---

## Fast Fix Recipes for Common Failures
- **Missing glyph warning (`□`):** Replace Unicode with mathtext (`r"$s_1$"`, `r"$\Delta$"`, `r"$\downarrow$"`) or vector helpers (`draw_check`, `draw_cross`).
- **Curved arrow bows the wrong way into text:** Both `fp.editorial_arrow` and `fp.sketch_arrow` (via `fp.arrow`) now share ONE convention: **`rad > 0` bows LEFT of `(x1 - x0, y1 - y0)`** (so right-to-left under two boxes with `rad > 0` always bows *downward*). Flip the sign of `rad` if it bows toward text.
- **Short equation leaves empty side margins:** Wrap equation + 1–2 runtime/accuracy lines inside `fp.draw_equation_spec_card(...)` and adjust `split_ratio` (e.g., `0.47` vs `0.58`) so both columns have balanced breathing room.
- **Mathtext `ParseFatalException` or loose `×` spacing:** Use `\geq` / `\leq` (never `\ge` / `\le`) and brace binary operators in ranges (`14.2{-}21.7{\times}`).
- **Box text looks small when zoomed out:** Increase canvas width/height by +5%, expand box height by +10%, bump title to `10.5 pt` and sub-label to `8.6 pt`, and cut redundant words.
- **Right panel `(b)` feels too simple:** Add explicit orthogonal axes + multi-entity clusters + a compact 3-row real-photo/real-metric table (`Probe | Baseline | Ours`).
