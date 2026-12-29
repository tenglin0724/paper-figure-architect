#!/usr/bin/env python3
"""Classic ML Showcase 1: LoRA (Low-Rank Adaptation, ICLR 2022).

Renders both `editorial` (Roboto + glow) and `sketch` (Comic Neue + 45-deg hachure)
using the `prussian_terra` palette for direct side-by-side comparison.

Usage:
  python examples/classic_lora.py [--mode editorial|sketch|both] [--palette prussian_terra]
"""
import argparse
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import figure_primitives as fp  # noqa: E402

ASSETS_DIR = ROOT / "assets"
PDF_DIR = ROOT / "examples" / "out"


def _save_to_assets(fig, name, bg, dpi=300):
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    PDF_DIR.mkdir(parents=True, exist_ok=True)
    png_p, pdf_p = fp.save_figure(fig, str(PDF_DIR / name), bg=bg, dpi=dpi)
    dst_png = ASSETS_DIR / f"{name}.png"
    shutil.copy2(png_p, dst_png)
    print(f"Saved: {dst_png}")
    print(f"Saved: {pdf_p}")
    return dst_png, pdf_p


def render_lora(mode="editorial", palette="prussian_terra"):
    pal = fp.init_style(mode=mode, palette=palette, seed=2022)
    T = fp.TYPO
    W, H = 18.2, 5.45
    fig, ax, bg = fp.make_canvas(width=W, height=H, dpi=300)

    # Open editorial headers (no fake top app bar)
    fp.draw_text(ax, 0.24, 5.14, "(a) LoRA Training: Frozen Base + Low-Rank Bypass",
                 size=T["panel"], weight="bld", color=pal["ink"], ha="left")
    fp.draw_text(ax, 10.12, 5.14, "(b) Zero-Overhead Deployment & Task Switching",
                 size=T["panel"], weight="bld", color=pal["ink"], ha="left")
    ax.plot([9.82, 9.82], [0.26, 4.98], color=pal["hair"], lw=1.1, ls=(0, (4, 4)), zorder=2)

    # ==========================================================================
    # PANEL (a): FROZEN BASE W_0 || TRAINABLE B*A LOW-RANK BYPASS
    # ==========================================================================
    # Input activation x
    fp.box(ax, 0.24, 2.52, 1.12, 1.24, fc=pal["stone"], ec=pal["slate"], lw=1.15, r=0.10, zorder=4)
    fp.draw_text(ax, 0.80, 3.44, r"Input $x$", size=T["title"], weight="bld", color=pal["ink"])
    fp.draw_token_bars(ax, 0.42, 2.94, 0.76, 0.28, color=pal["slate"], n=4)
    fp.draw_text(ax, 0.80, 2.72, r"$\mathbb{R}^{d}$", size=T["tick"], color=pal["muted"])

    # Branching wires to Frozen W_0 (top) and Trainable LoRA (bottom)
    fp.ortho_arrow(ax, [(1.38, 3.30), (1.72, 3.30), (1.72, 4.02), (2.22, 4.02)], color=pal["slate"], lw=1.35)
    fp.ortho_arrow(ax, [(1.38, 2.98), (1.72, 2.98), (1.72, 2.18), (2.22, 2.18)], color=pal["a2"], lw=1.40)

    # Top path: Frozen pretrained weights W_0
    fp.box(ax, 2.24, 3.22, 4.96, 1.62, fc=pal["stone"], ec=pal["slate"], lw=1.15, r=0.13, zorder=4)
    fp.draw_text(ax, 2.50, 4.55, r"Pretrained Weights $W_0$", size=T["title"], weight="bld",
                 color=pal["ink"], ha="left")
    fp.draw_text(ax, 6.96, 4.55, r"Frozen ($\nabla W_0 = 0$)", size=T["body"], weight="bld",
                 color=pal["muted"], ha="right")
    fp.draw_matrix_heatmap(ax, 2.56, 3.42, 2.48, 0.90, rows=5, cols=9, seed=12,
                           base_color=pal["slate"], ec=pal["slate"])
    fp.draw_text(ax, 5.28, 4.02, r"$W_0 \in \mathbb{R}^{d \times d}$", size=T["body"], weight="bld",
                 color=pal["ink"], ha="left")
    fp.draw_text(ax, 5.28, 3.68, "No gradient updates", size=T["body"], color=pal["muted"], ha="left")

    # Bottom path: Trainable Low-Rank Bypass (Highlight Innovation)
    fp.highlight_box(ax, 2.24, 1.32, 4.96, 1.64, fc=pal["a2_soft"], ec=pal["a2"], lw=1.35, r=0.13, zorder=5)
    fp.draw_text(ax, 2.50, 2.68, r"Trainable LoRA Adapter ($\Delta W$)", size=T["title"], weight="bld",
                 color=pal["a2_dark"], ha="left")
    fp.draw_text(ax, 6.96, 2.68, r"$r \ll d$", size=T["body"], weight="bld", color=pal["a2_dark"], ha="right")

    # Down-projection A (left->right converging bottleneck)
    fp.draw_horizontal_bottleneck(ax, 2.54, 1.65, 1.62, 0.78, n_in=6, n_out=3,
                                  accent=pal["a2"], tint=pal["a2_tint"])
    fp.draw_text(ax, 3.35, 1.49, r"$A \in \mathbb{R}^{r \times d}$ (Gauss.)", size=T["tick"],
                 weight="bld", color=pal["a2_dark"])

    # Rank-r bottleneck marker arrow
    fp.arrow(ax, 4.20, 2.04, 4.86, 2.04, color=pal["a2"], lw=1.25, head=4.2)
    fp.box(ax, 4.30, 2.17, 0.46, 0.28, fc=pal["white"], ec=pal["a2_mid"], lw=0.85, r=0.05, zorder=8)
    fp.draw_text(ax, 4.53, 2.31, r"$\mathbb{R}^r$", size=T["tick"], weight="bld", color=pal["a2_dark"])

    # Up-projection B (mirror expanding trapezoid using mode-adaptive fp.box + polygon)
    fp.box(ax, 4.90, 1.65, 1.62, 0.78, fc=pal["white"], ec=pal["a2_mid"], lw=0.9, r=0.06, zorder=6)
    from matplotlib.patches import Polygon, Rectangle
    trap_up = [(5.02, 2.21), (6.40, 2.36), (6.40, 1.72), (5.02, 1.87)]
    ax.add_patch(Polygon(trap_up, closed=True, fc=pal["a2_tint"], ec=pal["a2"], lw=0.95, zorder=6.4))
    for i in range(3):
        ry = 1.91 + i * 0.11
        ax.add_patch(Rectangle((4.94, ry), 0.06, 0.085, fc=pal["a2"], ec="none", zorder=6.8))
    for i in range(6):
        ry = 1.71 + i * 0.11
        ax.add_patch(Rectangle((6.42, ry), 0.06, 0.085, fc=pal["a1_mid"], ec="none", zorder=6.8))
    fp.draw_text(ax, 5.71, 1.49, r"$B \in \mathbb{R}^{d \times r}$ (init $0$)", size=T["tick"],
                 weight="bld", color=pal["a2_dark"])

    # Scale factor alpha/r badge exiting B
    fp.draw_text(ax, 6.84, 2.04, r"$\times \frac{\alpha}{r}$", size=T["body"], weight="bld", color=pal["a2_dark"])

    # Converging wires into (+) sum node -> output h
    fp.ortho_arrow(ax, [(7.22, 4.02), (7.86, 4.02), (7.86, 3.29)], color=pal["slate"], lw=1.35)
    fp.ortho_arrow(ax, [(7.22, 2.18), (7.86, 2.18), (7.86, 2.95)], color=pal["a2"], lw=1.40)
    fp.draw_plus_node(ax, 7.86, 3.12, r=0.145, ec=pal["ink"], zorder=11)
    fp.arrow(ax, 8.02, 3.12, 8.38, 3.12, color=pal["a1"], lw=1.40, head=4.6)

    # Output h
    fp.box(ax, 8.40, 2.52, 1.12, 1.24, fc=pal["a1_soft"], ec=pal["a1"], lw=1.20, r=0.10, zorder=4)
    fp.draw_text(ax, 8.96, 3.44, r"Output $h$", size=T["title"], weight="bld", color=pal["a1_dark"])
    fp.draw_token_bars(ax, 8.58, 2.94, 0.76, 0.28, color=pal["a1"], n=4)
    fp.draw_text(ax, 8.96, 2.72, r"$\mathbb{R}^{d}$", size=T["tick"], color=pal["muted"])

    # Bottom full-width Equation + Spec card
    fp.draw_equation_spec_card(
        ax, 0.24, 0.28, 9.28, 0.74,
        eq_text=r"$h = W_0 x + \frac{\alpha}{r}\, B A x$",
        spec_lines=[
            ("<1% Trainable Parameters", "bld", pal["a2_dark"]),
            (r"Start: $BA = 0$ preserves pretrained output", "reg", pal["slate"]),
        ],
        split_ratio=0.46, ec=pal["a2_mid"],
    )

    # ==========================================================================
    # PANEL (b): ZERO-OVERHEAD MERGING & MULTI-TASK HOT-SWAPPING
    # ==========================================================================
    # Top card: Offline weight merge
    fp.box(ax, 10.12, 2.78, 7.84, 2.06, fc=pal["a1_soft"], ec=pal["a1"], lw=1.25, r=0.14, zorder=4)
    fp.draw_text(ax, 10.38, 4.56, "Merge Weights Before Serving", size=T["title"], weight="bld",
                 color=pal["a1_dark"], ha="left")
    fp.draw_text(ax, 17.70, 4.56, "0% Extra Latency", size=T["body"], weight="bld",
                 color=pal["ok"], ha="right")

    fp.draw_matrix_heatmap(ax, 10.42, 3.28, 1.56, 0.98, rows=5, cols=6, seed=12,
                           base_color=pal["slate"], ec=pal["slate"])
    fp.draw_text(ax, 11.20, 3.04, r"Base $W_0$", size=T["body"], weight="bld", color=pal["ink"])

    fp.draw_plus_node(ax, 12.34, 3.77, r=0.14, ec=pal["slate"])

    fp.draw_matrix_heatmap(ax, 12.70, 3.28, 1.56, 0.98, rows=5, cols=6, active_rows=(1, 3), seed=29,
                           base_color=pal["a2_mid"], active_color=pal["a2"], ec=pal["a2"])
    fp.draw_text(ax, 13.48, 3.04, r"$\frac{\alpha}{r}\,BA$", size=T["body"], weight="bld", color=pal["a2_dark"])

    fp.arrow(ax, 14.34, 3.77, 15.08, 3.77, color=pal["a1"], lw=1.45, head=4.8)
    fp.draw_text(ax, 14.71, 3.98, "fold", size=T["tick"], weight="bld", color=pal["a1_dark"])

    fp.draw_matrix_heatmap(ax, 15.16, 3.28, 2.48, 0.98, rows=5, cols=8, active_rows=(1, 3), seed=44,
                           base_color=pal["a1"], active_color=pal["a2"], ec=pal["a1"])
    fp.draw_text(ax, 16.40, 3.04, r"Merged $W_{\mathrm{eff}} = W_0 + \frac{\alpha}{r}BA$",
                 size=T["body"], weight="bld", color=pal["a1_dark"])

    # Middle card: Multi-task hot-swap bar
    fp.box(ax, 10.12, 1.32, 7.84, 1.24, fc=pal["zone"], ec=pal["hair"], lw=1.05, r=0.13, zorder=3)
    fp.draw_text(ax, 10.38, 2.28, "Single Frozen Base, Multi-Task Hot-Swapping",
                 size=T["title"], weight="bld", color=pal["ink"], ha="left")
    fp.draw_text(ax, 17.70, 2.28, "Tiny Checkpoint Diff", size=T["tick"], weight="bld",
                 color=pal["muted"], ha="right")
    fp.draw_segmented_token_bar(
        ax, 10.38, 1.48, 7.32, 0.60,
        tokens=["Code LoRA (A, B)", "Math LoRA (A, B)", "Chat LoRA (A, B)"],
        highlight_idx=(1,),
    )

    # Bottom row: Color legend + Key takeaway card
    fp.draw_color_legend(ax, 10.12, 0.28, 3.48, 0.74, [
        (pal["stone"], pal["slate"], "Frozen Base Weights"),
        (pal["a1_soft"], pal["a1"], "Merged Serving Path"),
        (pal["a2_soft"], pal["a2"], "Trainable Low-Rank"),
    ])
    fp.draw_equation_spec_card(
        ax, 13.84, 0.28, 4.12, 0.74,
        eq_text=r"$2rd \ll d^2$",
        spec_lines=[
            ("Memory & Storage Win", "bld", pal["a1_dark"]),
            ("Drop-in for Linear Layers", "reg", pal["slate"]),
        ],
        split_ratio=0.40, ec=pal["hair"],
    )

    return _save_to_assets(fig, f"lora_{mode}", bg=bg, dpi=300)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["editorial", "sketch", "both"], default="both")
    ap.add_argument("--palette", default="prussian_terra")
    args = ap.parse_args()
    for m in (["editorial", "sketch"] if args.mode == "both" else [args.mode]):
        render_lora(mode=m, palette=args.palette)


if __name__ == "__main__":
    main()
