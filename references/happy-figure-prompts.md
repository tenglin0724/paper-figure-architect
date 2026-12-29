# Optional: External AI Image-Gen Prompts (`happy-figure` Two-Stage Workflow)

Use this reference **only** when the user explicitly wants conceptual drafts from external AI image generators (**Nano Banana Pro**, **Qwen-Image-2.0 Pro**, or **GPT Image 2**) alongside or prior to Python vector rendering—adapted from [`datawhalechina/happy-figure`](https://github.com/datawhalechina/happy-figure).

> **Academic Compliance Rule:** Never submit raw AI-generated diagrams with garbled text, hallucinated numbers, or broken arrows directly to a conference. Always verify structure, proofread every word, and vectorize or redraw final camera-ready figures via `scripts/figure_primitives.py`.

---

## Stage 1: Visual Schema Blueprint (LLM → Structure Only)
Before calling any image model, convert the paper method into a physical spatial layout:
- **Selected Layout**: Pick ONE (`Two-Panel Comparison`, `Left-to-Right Parallel Dual-Stream`, `3-Stage Mechanistic Progression`, or `Central Feedback Loop`).
- **Physical Objects Only**: Specify concrete visual objects (`photo card`, `6x6 attention mask grid`, `bar gauge`, `stacked transformer plates`, `2D cluster circle`)—ban abstract prose.
- **Exact Quoted Text Whitelist**: List every short English label (`1–3 words`) allowed to appear in the image.

---

## Stage 2: Rendering Wrapper (Anti-Meta-Label Execution Prompt)

```markdown
**Style Reference & Execution Instructions:**
1. Art Style: Clean academic schematic suitable for ICML / NeurIPS / CVPR.
   - Option A (Editorial Vector): Strictly 2D flat vector graphics, pure white background (#FFFFFF), thin clean outlines, muted print palette (Prussian Blue #26547C, Warm Terracotta #BF531E, Matte Stone Gray #F3F2ED). Bold sans-serif font (Roboto/Helvetica). NO 3D shading, NO drop shadows.
   - Option B (Excalidraw Sketch): Clean hand-sketched academic whiteboard diagram on warm archival paper (#FFFEFA), subtle double-pass graphite ink lines, soft diagonal Copic-marker shading on novel modules, clean hand-lettered sans font.
2. CRITICAL TEXT CONSTRAINTS:
   - DO NOT render structural meta-labels ("ZONE 1", "LAYOUT CONFIGURATION", "Container", "Panel", "Input/Output").
   - ONLY render exact short labels enclosed in double quotes below.
   - Zero invented numbers, zero fake bar charts, zero long sentences.

[INSERT STAGE-1 VISUAL SCHEMA HERE]
```
