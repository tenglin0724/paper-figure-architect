---
name: paper-figure-architect
description: >-
  Designs, renders, and self-audits camera-ready AI/ML/science paper figures
  (ICML, NeurIPS, ICLR, ACL, CVPR) from zero to publication quality. Supports
  architecture pipelines, graphical abstracts, mechanistic anatomy diagrams,
  dual-stream/RL/contrastive loops, and real-data evaluation matrices in both
  muted Editorial Print Vector style (Roboto) and Excalidraw Hand-Sketched style
  (unified Comic Neue + Rough.js double-pass pen + soft 45-degree hachure).
  Use whenever the user asks to design, draw, redraw, upgrade, or visually
  polish a paper's main figure (Figure 1), method diagram, teaser, or overview
  schematic—even when the user's aesthetic requirements are only stated roughly.
---

# Paper Figure Architect (Zero → Camera-Ready AI/ML Figures)

Turn any AI/ML paper's method, mechanism, or evaluation story into a **publication-grade, reviewer-proof vector figure** (300 DPI PNG + vector PDF with embedded TrueType fonts) without needing external paid tools or manual Illustrator cleanup.

- **Scope boundary:** Pairs with `paper-story-architect` (paper narrative & figure planning) and `paper-polish-auditor` (full-manuscript QA). Use this skill whenever creating or upgrading **conceptual / architectural / mechanistic / teaser figures** for any AI method (LLMs, VLMs, Diffusion/DiTs, Retrieval, RL, Reasoning, Agents, Multimodal).

---

## Mandatory Six-Stage Workflow

Execute Stages 1–6 in order. **Never skip Stage 5 (Automated + Zoomed Visual Self-Audit)**—even when the user does not explicitly ask for a review.

### Stage 1: Content Compression & Narrative Lock (No Pixels Yet)
Before writing any drawing code, compress the paper's method into a strict visual budget:
1. **Pick 1 of 5 Archetypes** (details in [design-system.md](./references/design-system.md)):
   - *Pipeline + Payoff (`(a) Method | (b) Mechanism & Eval`)* — default for ICML/NeurIPS Figure 1.
   - *Problem vs. Solution Graphical Abstract* — best for intuitive 3-second teaser stories.
   - *Mechanistic Anatomy / Subspace Flip* — best for diagnosis-first or interpretability papers.
   - *Iterative / Dual-Stream / RL / Contrastive Loop* — best for multi-branch or feedback systems.
   - *Benchmark / Evaluation Matrix Overview* — best for datasets and multi-probe evaluations.
2. **Isolate 4–6 Atomic Semantic Units** (e.g., Batch Inputs → Encoder → Core Innovation Block → Objective → Geometry/Eval).
3. **Lock 1–3 Innovation Highlights**: Explicitly name which modules are **Frozen / Standard (strictly Gray)** vs. **Trainable / Novel (Theme Accent + Glow or Soft Hachure)**.
4. **Purge Sentences & Undefined Notation Before Drawing**: Every label must be a **1–3 word noun phrase or concise math expression**. Delete explanatory prose, redundant captions (e.g., `crop · flip · jitter` when a crop box is already drawn), and **undefined paper-internal Greek shorthand** (e.g., replace `ρ_mem = κ/η + 2δ` with `14.2-21.7× Smaller, Bitwise Tied`).

### Stage 2: Style Mode & Muted Print Palette Selection
Choose between two built-in flagship modes (via [`scripts/figure_primitives.py`](./scripts/figure_primitives.py)):
- **Mode A — `editorial` (Crisp Print Vector Style, Anthropic / DeepMind / ICML aesthetic — recommended for math-heavy systems & theory papers)**:
  - Pure white ground (`#FFFFFF`), refined hairlines (`0.9–1.3 pt`), 3-layer soft concentric glow on innovation modules.
  - **Strictly ONE unified font family** (`Roboto` Regular/Medium/Bold + `stixsans` math).
- **Mode B — `sketch` (Excalidraw / Rough.js Hand-Sketched Academic Style — great for conceptual teasers & multimodal papers)**:
  - Warm archival ivory paper (`#FFFEFA`), subtle double-pass organic pen strokes, sketched open-V arrowheads, low-opacity 45° diagonal hachure (`alpha=0.06`) on innovation modules.
  - **Strictly ONE unified font family** (`Comic Neue` Regular + Bold + custom mathtext Latin/digits, `stixsans` fallback only for Greek/operators)—never mix 2–3 different handwritten fonts.

**Color Discipline (Hard Rule):** Pick **1 of the 12 curated scientific & editorial palettes** in [design-system.md](./references/design-system.md) (default `prussian_terra`; includes `anthropic_warm`, `nature_npg`, `okabe_ito`, `paul_tol_muted`, `morandi_sage`, `deepmind_cobalt`, `nord_frost`, `indigo_ochre`, `teal_violet`, `slate_crimson`, `monochrome_accent`). **Never** use default bright Tailwind/PowerPoint primary blue/orange/green/red or >2 primary structural accents.

### Stage 3: Anti-AI Spatial Blueprint & Flow-Aligned Geometry
Enforce these hard layout rules so the figure never looks "AI-generated" or "SaaS-dashboard":
1. **Open Editorial Canvas (No Fake Dashboard Chrome):**
   - Do **not** draw a web-app top title bar (`MethodName | Subtitle`)—the LaTeX `\caption{}` is the title.
   - Do **not** wrap stages in numbered SaaS cards (`1. / 2. / 3. / 4. / 5a.`). Use open academic grouping: `(a) Training / Method` | dashed hairline | `(b) Mechanism & Eval`.
2. **Ban Pill-Soup, Wispy Footnotes & Equation Voids:**
   - Replace stacked rounded tag buttons with **unified segmented bars** (`fp.draw_segmented_token_bar(..., weights=...)`), clean inline notation, or one structured editorial table card.
   - Pair short equations horizontally with runtime/accuracy specs inside `fp.draw_equation_spec_card(...)` rather than stranding formulas in wide empty boxes.
   - Never leave tiny thin-gray micro-captions floating underneath bold titles.
3. **Flow-Aligned, Well-Proportioned & Semantically Distinct Primitives:**
   - Every projector/bottleneck trapezoid MUST taper along its **actual arrow direction** with a graceful **`taper_ratio = 0.34–0.42`** (~20–26° chamfer; **never** flat `>1.8:1` pancake trapezoids!). Use `fp.draw_trapezoid_block(...)` or the symmetric `fp.draw_lowrank_hourglass(...)` (`A → [r] → B`) instead of mismatched half-wrapped boxes.
   - **Never reuse identical recolored grids for distinct data structures**: draw dense feature matrices with `draw_matrix_heatmap` (+ optional `active_rows`), integer lookups with `draw_index_table`, signed coefficients with `draw_signed_bar_table`, symmetric Gram matrices with `draw_gram_matrix`, and SPD Cholesky factors with `draw_cholesky_triangle`.
4. **Zero-Crossing Wire Routing:**
   - Use `fp.ortho_arrow(ax, pts)` for clean L/U buses along outer channels into dedicated open sides of trainable blocks—never cut across text or residual wires.
5. **Balanced Left–Right Visual Density & Compact Aspect:**
   - Right-side `(b)` mechanism/eval panels must match the visual substance of `(a)`. Keep 2-column canvases compact (`~18.0–19.2 × 5.4–6.5 in`, aspect `2.8–3.3`) so there are no empty deserts between boxes.
6. **Strict 3-Tier Typography (`fp.TYPO`):**
   - Lock font sizes to **3 primary tiers** instead of 10+ scattered micro-sizes:
     - `TYPO["panel"] = 12.2 pt` bold (`(a)` / `(b)` headers)
     - `TYPO["title"] = 10.8 pt` bold (module titles only)
     - `TYPO["body"] = 9.2 pt` (equations, labels, specs; `TYPO["tick"] = 8.8 pt` only for matrix axis ticks)

### Stage 4: Executable Vector Rendering (Unified Mode-Adaptive API)
1. Import [`scripts/figure_primitives.py`](./scripts/figure_primitives.py) (it auto-loads bundled offline TTFs from `resources/fonts/`—zero internet needed!).
2. Use the **mode-adaptive API** (`fp.box`, `fp.highlight_box`, `fp.arrow`, `fp.ortho_arrow`, `fp.draw_color_legend`) so **one render script outputs both `editorial` and `sketch` cleanly** (`rad > 0` consistently bows **left** of `(x1-x0, y1-y0)` in both modes!).
3. Wrap math operators in mathtext safely: always use `\geq` / `\leq` (never `\ge` / `\le`), brace `{\times}` inside ranges (e.g., `14.2{-}21.7{\times}`), and avoid raw Unicode `→`, `−`, `–`, `✓`, `✕`.
4. Keep every number, domain name, and benchmark image **100% faithful to verified project artifacts** (never invent fake numbers or placeholder charts).
5. Always save **both** high-res PNG (`dpi=300`, `bbox_inches="tight"`) and editable vector PDF (`pdf.fonttype=42`, `ps.fonttype=42`).
6. If the user also wants AI-generated conceptual art drafts (Nano Banana Pro / Qwen-Image-2.0 / GPT-Image-2), follow the two-stage Visual Schema templates in [happy-figure-prompts.md](./references/happy-figure-prompts.md).

### Stage 5: Mandatory Automated + High-Res Visual Self-Audit Gate
**Before showing any figure to the user**, run the cross-platform automated health checker:
```bash
python <skill_dir>/scripts/check_figure_health.py \
  --script <your_render_script.py> \
  --png <out.png> \
  --pdf <out.pdf> \
  --zoom-dir <scratch_zoom_dir>
```
Pass `--script-args --mode editorial` if your script accepts CLI flags. This script enforces:
1. **Zero matplotlib font/glyph/mathtext warnings** (fails immediately on missing-glyph tofu `□` or `ParseFatalException`).
2. **Resolution, aspect ratio & cross-platform PDF font check** (uses `pdffonts` if installed, or a built-in pure-Python PDF `/Type3` & `/BaseFont` scanner on Windows/macOS/Linux).
3. **Automatic 2×2 high-res zoomed quadrant generation** (`zoom_tl.png`, `zoom_tr.png`, `zoom_bl.png`, `zoom_br.png`).

Then call `read_file` (`ImageOptions: {"MediaResolution": "high"}`) on **BOTH the full PNG and the zoomed quadrants** and audit every item in the **15-Point Visual Audit Checklist** ([visual-audit-checklist.md](./references/visual-audit-checklist.md)).

### Stage 6: Fix → Re-Verify → Deliver
- If **any** of the 15 audit checks fail, fix **all** defects in one edit batch, re-run `check_figure_health.py`, and re-inspect visually via `read_file` until **15/15 pass** with zero warnings.
- Only present the clean, audited PNG + PDF links to the user (and when replacing a paper's figure, recompile the LaTeX manuscript and visually verify the rendered PDF page too).
