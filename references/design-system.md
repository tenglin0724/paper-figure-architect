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

## 2. Twelve Curated Scientific & Editorial Print Palettes

All 12 palettes are built into `scripts/figure_primitives.py` (`PALETTES`, visual preview in `assets/palette_gallery.png`). Run `fp.list_palettes()` to inspect programmatically.

| Preset Name | Origin / Inspiration | Best For | Primary (`a1`) | Highlight (`a2`) | 3rd Accent (`a3`) | Base (`stone`) |
|---|---|---|---|---|---|---|
| `prussian_terra` *(default)* | Editorial Print | ICML / Systems / VLM | `#26547C` | `#BF531E` | `#2A7B6F` | `#F3F2ED` |
| `anthropic_warm` | Anthropic / Claude | LLM / Safety / Essays | `#4F7FA8` | `#C96442` | `#697D4F` | `#ECEAE2` |
| `nature_npg` | Nature / ggsci | Science / Bio / High-Impact | `#3C5488` | `#D64531` | `#00A087` | `#F2F4F7` |
| `okabe_ito` | Okabe-Ito (Colorblind-Safe) | Universal / Best Practice | `#0072B2` | `#D55E00` | `#009E73` | `#F3F4F6` |
| `paul_tol_muted` | Paul Tol SRON Tech Note | Dense Multi-Module | `#332288` | `#B84B62` | `#3B9686` | `#F3F3F7` |
| `morandi_sage` | Giorgio Morandi | Soft Conceptual / Teasers | `#5E7E93` | `#B37466` | `#648475` | `#EFECE6` |
| `deepmind_cobalt` | Google Research | RL / Multimodal / Tech | `#2B6CB0` | `#D94E41` | `#1F8A70` | `#F1F3F4` |
| `nord_frost` | Nord Arctic Minimal | Clean Architecture | `#4C6E91` | `#B85D43` | `#6E8F58` | `#ECEFF4` |
| `indigo_ochre` | ACL / ICLR | Reasoning / NLP | `#374785` | `#C27803` | `#2E7D78` | `#F3F4F6` |
| `teal_violet` | CVPR / Diffusion | Generative / DPO | `#1F6F68` | `#6B4C8C` | `#B86B35` | `#F4F5F7` |
| `slate_crimson` | Diagnosis Print | Ablations / Failure | `#335C67` | `#A63A3A` | `#5C7A52` | `#F2F3F5` |
| `monochrome_accent` | Swiss Minimalist Print | Camera-Ready / B&W Safe | `#2F3640` | `#C84B31` | `#4B6B7C` | `#F2F3F5` |

Verification micro-accents (use sparingly for `✓`/`✗` and gain/loss bars): Sage / Forest Green (`pal["ok"]`) and Muted Brick (`pal["bad"]`).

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
| Sideways or flat pancake trapezoid (`>1.8:1` wide, tiny taper) | Use `draw_trapezoid_block` or symmetric `draw_lowrank_hourglass` (`taper_ratio=0.34–0.42`, crisp 20–26° chamfer) |
| 3-font clash (bubbly title + narrow handwritten sub + serif math) | Lock ONE font family across text AND `mathtext.fontset="custom"` |
| Sparse right panel (3 lonely dots or 1 bare box) | Draw explicit orthogonal axes, multi-entity manifolds, and a 3-row real-photo/real-metric table |
| Gradient/feedback arrows slicing through text or residual wires | Route feedback along an outer bottom/top bus (`fp.ortho_arrow`) into open sides of trainable blocks |
| Undefined paper-internal Greek shorthand (`ρ_mem = κ/η + 2δ`) | Replace with self-explanatory 1-second labels (`14.2-21.7× Smaller, Bitwise Tied`) |
| 10+ scattered micro font sizes (`8.0/8.2/8.4/9.6/10.4...`) | Lock strictly to `fp.TYPO` (`12.2 / 10.8 / 9.2`, `8.8` ticks only) |
| Duplicate recolored grids for different buffers (`idx` vs `val`) | Encode semantics visually: heatmap (`draw_matrix_heatmap`), integers (`draw_index_table`), signed bars (`draw_signed_bar_table`) |
| Short formula stranded inside a wide empty box | Pair formula + runtime/metric spec in a 2-column strip (`draw_equation_spec_card`) |
| Tiny 6–7 pt text inside boxes (unreadable at 35% print scale) | Set module titles `10.8 pt` bold, body `9.2 pt`, ticks `8.8 pt` on `~18–19 in` wide canvas |
