# Top-Tier ML Paper Figure Design System

Distilled from ICML / NeurIPS / ICLR / ACL / CVPR Oral standards, Anthropic/DeepMind technical figures, and iterative human aesthetic review.

---

## 1. The Golden 8 Principles (Enforceable Rules)

1. **Structure ≫ Text:** Never put multi-line sentences inside diagram boxes. Every concept must become a geometric primitive (matrix, token strip, bottleneck, bar gauge, residual rail, scatter manifold, real thumbnail).
2. **Gray Base + Highlighted Innovation:** Every frozen/standard/background component uses warm matte neutral gray (`STONE`). Only novel/trainable modules receive the primary accent color + subtle glow (Editorial) or soft 45° hachure `alpha=0.06` (Sketch).
3. **One Unified Font Family:** Typography provides 50% of perceived quality. Never mix Serif + Sans or two contrasting handwritten fonts. Configure `mathtext.fontset="custom"` to match Latin/digits to the main font family (`Comic Neue` for Sketch; `Roboto` for Editorial), falling back to `stixsans` only for Greek/operators.
4. **Uniform Geometry:** Consistent corner radii (`r=0.10–0.14` inner, `0.15–0.16` outer), consistent outline weights (`1.05–1.55 pt`), consistent arrowheads, and exact horizontal/vertical baseline alignment.
5. **Color Restraint (2 Accents + Neutral Gray):** Maximum 2 muted print accent colors for structure (e.g., Pos vs. Neg/Trainable). Never use saturated neon web-UI colors (`#2563EB`, `#FF6600`, `#00CC66`).
6. **Dense Inside, Airy Outside:** Fill modules with meaningful visual primitives (no giant empty boxes with 2 floating words); keep generous, uniform whitespace channels *between* stages and around margins.
7. **Cognitive Consistency:** Same color = same signal across all sub-panels (e.g., Prussian Blue = positive/foreground/ours; Terracotta = negative/trainable/repel; Gray = frozen/baseline).
8. **Paper-Wide Brand Unity:** Use the same palette, font, line style, and photo rounding across Figure 1, 2, 3, and 4 of a paper.

---

## 2. Four Muted Editorial Print Palettes (HEX Presets)

All 4 palettes are built into `scripts/figure_primitives.py` (`PALETTES`).

| Preset Name | Best For | Primary Accent (`accent1`) | Innovation Accent (`accent2`) | Neutral Base (`stone` / `ink`) |
|---|---|---|---|---|
| `prussian_terra` *(default)* | VLM, Multimodal, ICML/NeurIPS general | Prussian Steel Blue `#26547C` (`#EBF3FA`) | Warm Terracotta `#BF531E` (`#FDF4EB`) | `#F3F2ED` / `#222831` |
| `indigo_ochre` | LLM, Reasoning, NLP, ACL/ICLR | Deep Indigo `#374785` (`#EEF0F8`) | Burnt Ochre `#C27803` (`#FEF8EC`) | `#F3F4F6` / `#1E2430` |
| `teal_violet` | Diffusion, DiT, Generative, CVPR | Deep Forest Teal `#1F6F68` (`#EAF6F4`) | Muted Plum Violet `#6B4C8C` (`#F4EFF9`) | `#F4F5F7` / `#1E2430` |
| `slate_crimson` | Safety, Failure Diagnosis, Ablations | Slate Blue `#335C67` (`#EDF4F6`) | Editorial Brick `#A63A3A` (`#FBEEEE`) | `#F2F3F5` / `#1D232A` |

Verification micro-accents (use sparingly for `✓`/`✗` and gain/loss bars): Sage `#2A7B6F`, Muted Brick `#B23A3A`.

---

## 3. Five Reusable ML Figure Archetypes

| Archetype | Recommended Canvas | Structure | When to Use |
|---|---|---|---|
| **1. Method + Mechanism & Eval** *(Flagship Fig 1)* | `19.0 × 6.5 in` (2-col) | `(a) Inputs → Front-End → Core Decoder/Block → Objective (+ bottom feedback bus)` \| `(b) Subspace/Mechanism + 3-Row Real Eval Table` | Training/inference methods with mechanistic evidence |
| **2. Problem vs. Solution Teaser** | `16.4 × 5.4 in` (2-col) | `(a) Baseline Failure (all gray + brick ✗)` vs. `(b) Ours (accent + glow/hachure + sage ✓)` with real examples | High-impact conceptual intuition papers |
| **3. Mechanistic Anatomy** | `17.0 × 5.8 in` (2-col) | 3 balanced columns: `1. Input/Phenomenon` → `2. Internal Layer/Subspace Flip` → `3. Verified Payoff Bars` | Interpretability / phenomenon-first / diagnosis papers |
| **4. Dual-Stream / Contrastive / RL Loop** | `17.5 × 6.0 in` (2-col) | Top Policy/Positive stream & Bottom Reference/Negative stream converging into reward/margin gauge with clean outer update loop | DPO, RLVR, Contrastive Learning, Guidance, Distillation |
| **5. Benchmark / Multi-Probe Overview** | `16.5 × 5.8 in` (2-col) | Taxonomy tree or 2×3 symmetric domain tiles with real visual examples + split stats bar | Benchmark / evaluation / survey papers |

---

## 4. Anti-AI-Style Red Lines (Before → After)

| Amateur / "AI-Generated" Smell | Top-Tier Conference Fix |
|---|---|
| Fake web-app top bar (`MethodName \| Subtitle`) | Delete it; use clean `(a) ...` / `(b) ...` headers + LaTeX `\caption{}` |
| Numbered SaaS dashboard cards (`1.`, `2.`, `3.`, `5a.`, `5b.`) | Open editorial grouping with subtle zone plates only where semantically needed |
| Stacked rounded UI pill-soup (`[Crop·Flip]` `[Rot·Jitter]` `[In-Dom]` `[Same Batch]`) | Replace with 1 visual cue (crop box on photo) + 1 clean math/title line |
| Wispy tiny gray explanatory sub-lines (`same domain, in-batch`, `+NR (opt.)`) | Delete completely—if the visual or main label already implies it, cut it |
| Sideways trapezoid inside a downward vertical flow | Always orient bottlenecks strictly along the arrow direction (`draw_vertical_bottleneck` vs `draw_horizontal_bottleneck`) |
| 3-font clash (bubbly title + narrow handwritten sub + serif math) | Lock ONE font family across text AND `mathtext.fontset="custom"` |
| Sparse right panel (3 lonely dots or 1 bare box) | Draw explicit orthogonal axes, multi-entity manifolds, and a 3-row real-photo/real-metric table |
| Gradient/feedback arrows slicing through text or residual wires | Route feedback along an outer bottom/top bus (`fp.ortho_arrow`) into open sides of trainable blocks |
| Undefined paper-internal Greek shorthand (`ρ_mem = κ/η + 2δ`) | Replace with self-explanatory 1-second labels (`14.2-21.7× Smaller, Bitwise Tied`) |
| 10+ scattered micro font sizes (`8.0/8.2/8.4/9.6/10.4...`) | Lock strictly to `fp.TYPO` (`12.2 / 10.8 / 9.2`, `8.8` ticks only) |
| Duplicate recolored grids for different buffers (`idx` vs `val`) | Encode semantics visually: heatmap (`draw_matrix_heatmap`), integers (`draw_index_table`), signed bars (`draw_signed_bar_table`) |
| Short formula stranded inside a wide empty box | Pair formula + runtime/metric spec in a 2-column strip (`draw_equation_spec_card`) |
| Tiny 6–7 pt text inside boxes (unreadable at 35% print scale) | Set module titles `10.8 pt` bold, body `9.2 pt`, ticks `8.8 pt` on `~18–19 in` wide canvas |
