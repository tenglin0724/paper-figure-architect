#!/usr/bin/env python3
"""Classic ML Showcase 2: Transformer Decoder Block (Vaswani et al., NeurIPS 2017).

Demonstrates `editorial` mode with the `indigo_ochre` palette:
  - (a) Causal Multi-Head Self-Attention with Q/K/V projections & masked score matrix
  - (b) Pre-Norm Residual Highway & SwiGLU FFN with zero-crossing outer skip rails

Usage:
  python examples/classic_transformer.py [--mode editorial|sketch] [--palette indigo_ochre]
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


def render_transformer(mode="editorial", palette="indigo_ochre"):
    pal = fp.init_style(mode=mode, palette=palette, seed=2017)
    T = fp.TYPO
    W, H = 18.2, 5.45
    fig, ax, bg = fp.make_canvas(width=W, height=H, dpi=300)

    fp.draw_text(ax, 0.24, 5.14, "(a) Causal Multi-Head Self-Attention",
                 size=T["panel"], weight="bld", color=pal["ink"], ha="left")
    fp.draw_text(ax, 9.10, 5.14, "(b) Pre-Norm Residual Highway & SwiGLU FFN",
                 size=T["panel"], weight="bld", color=pal["ink"], ha="left")
    ax.plot([8.82, 8.82], [0.26, 4.98], color=pal["hair"], lw=1.1, ls=(0, (4, 4)), zorder=2)

    # ==========================================================================
    # PANEL (a): CAUSAL MULTI-HEAD SELF-ATTENTION
    # ==========================================================================
    # Token sequence bar on left
    fp.box(ax, 0.24, 1.30, 8.32, 3.60, fc=pal["zone"], ec=pal["hair"], lw=1.05, r=0.14, zorder=2.5)
    fp.draw_text(ax, 4.40, 4.62, "Scaled Dot-Product Attention (Per Head)",
                 size=T["title"], weight="bld", color=pal["ink"])

    # Input tokens x_1..x_4 (vertical stack)
    toks = [r"$x_1$", r"$x_2$", r"$x_3$", r"$x_4$"]
    fp.box(ax, 0.48, 1.72, 1.00, 2.54, fc=pal["stone"], ec=pal["slate"], lw=1.05, r=0.10, zorder=4)
    fp.draw_text(ax, 0.98, 4.02, "Tokens", size=T["tick"], weight="bld", color=pal["slate"])
    for i, tk in enumerate(toks):
        ty = 3.42 - i * 0.50
        fp.box(ax, 0.62, ty, 0.72, 0.36, fc=pal["white"], ec=pal["hair"], lw=0.85, r=0.06, zorder=5)
        fp.draw_text(ax, 0.98, ty + 0.18, tk, size=T["body"], weight="bld", color=pal["ink"])

    # Q, K, V projections
    qkv = [
        (3.52, r"$Q = x W_Q$", pal["a1_soft"], pal["a1"], pal["a1_dark"]),
        (2.68, r"$K = x W_K$", pal["a1_soft"], pal["a1"], pal["a1_dark"]),
        (1.84, r"$V = x W_V$", pal["stone"], pal["slate"], pal["ink"]),
    ]
    for qy, lbl, fc, ec, tc in qkv:
        fp.box(ax, 1.98, qy, 1.62, 0.56, fc=fc, ec=ec, lw=1.1, r=0.08, zorder=5)
        fp.draw_text(ax, 2.79, qy + 0.28, lbl, size=T["body"], weight="bld", color=tc)
        fp.arrow(ax, 1.50, qy + 0.28, 1.96, qy + 0.28, color=ec, lw=1.2, head=4.0)

    # Causal mask + softmax attention score matrix (lower-triangular)
    fp.ortho_arrow(ax, [(3.62, 3.80), (4.06, 3.80), (4.06, 3.44), (4.36, 3.44)], color=pal["a1"], lw=1.25)
    fp.ortho_arrow(ax, [(3.62, 2.96), (4.06, 2.96), (4.06, 3.16), (4.36, 3.16)], color=pal["a1"], lw=1.25)

    fp.box(ax, 4.38, 2.40, 2.02, 1.92, fc=pal["white"], ec=pal["a1"], lw=1.2, r=0.10, zorder=5)
    fp.draw_text(ax, 5.39, 4.08, "Causal Mask", size=T["body"], weight="bld", color=pal["a1_dark"])
    fp.draw_cholesky_triangle(ax, 4.83, 2.82, 1.12, n=4,
                              accent=pal["a1"], tint=pal["a1_tint"], mid=pal["a1_mid"])
    fp.draw_text(ax, 5.39, 2.60, r"$\mathrm{softmax}(QK^\top / \sqrt{d_k})$",
                 size=T["tick"], weight="bld", color=pal["slate"])

    # Combine masked weights with V -> Output head
    fp.ortho_arrow(ax, [(3.62, 2.12), (6.92, 2.12), (6.92, 2.80)], color=pal["slate"], lw=1.25)
    fp.arrow(ax, 6.42, 3.30, 6.72, 3.04, color=pal["a1"], lw=1.25, head=4.0)
    fp.box(ax, 6.76, 2.84, 0.34, 0.34, fc=pal["a2_soft"], ec=pal["a2"], lw=1.1, r=0.17, zorder=8)
    fp.draw_text(ax, 6.93, 3.01, r"$\times$", size=T["body"], weight="bld", color=pal["a2_dark"])

    fp.arrow(ax, 7.12, 3.01, 7.42, 3.01, color=pal["a2"], lw=1.25, head=4.0)
    fp.box(ax, 7.44, 2.40, 0.90, 1.24, fc=pal["a1_soft"], ec=pal["a1"], lw=1.15, r=0.09, zorder=5)
    fp.draw_text(ax, 7.89, 3.32, "Head", size=T["body"], weight="bld", color=pal["a1_dark"])
    fp.draw_bar_spectrum(ax, 7.58, 2.62, 0.62, 0.48,
                         heights=[0.42, 0.90, 0.35, 0.78, 0.56],
                         accent=pal["a1"], accent_mid=pal["a1_mid"])

    fp.draw_equation_spec_card(
        ax, 0.24, 0.28, 8.32, 0.74,
        eq_text=r"$\mathrm{Attn}(Q,K,V) = \mathrm{softmax}(QK^\top / \sqrt{d_k} + M)V$",
        spec_lines=[
            (r"$H$ Parallel Heads", "bld", pal["a1_dark"]),
            ("Concat + Output Proj.", "reg", pal["slate"]),
        ],
        split_ratio=0.62, ec=pal["a1_mid"],
    )

    # ==========================================================================
    # PANEL (b): PRE-NORM RESIDUAL HIGHWAY & SWIGLU FFN
    # ==========================================================================
    fp.box(ax, 9.10, 1.30, 8.86, 3.60, fc=pal["zone"], ec=pal["hair"], lw=1.05, r=0.14, zorder=2.5)
    fp.draw_text(ax, 13.53, 4.62, r"Decoder Layer $\ell$  ($\times N$ Stacked Blocks)",
                 size=T["title"], weight="bld", color=pal["ink"])

    # Main horizontal stream y = 2.60
    yc = 2.60
    # Input x_l
    fp.box(ax, 9.32, yc - 0.48, 0.78, 0.96, fc=pal["stone"], ec=pal["slate"], lw=1.1, r=0.09, zorder=4)
    fp.draw_text(ax, 9.71, yc + 0.14, r"$x_\ell$", size=T["title"], weight="bld", color=pal["ink"])
    fp.draw_token_bars(ax, 9.45, yc - 0.28, 0.52, 0.18, color=pal["slate"], n=4)

    # Norm 1
    fp.arrow(ax, 10.12, yc, 10.42, yc, color=pal["slate"], lw=1.35, head=4.2)
    fp.box(ax, 10.44, yc - 0.46, 0.96, 0.92, fc=pal["stone"], ec=pal["slate"], lw=1.05, r=0.09, zorder=4)
    fp.draw_text(ax, 10.92, yc, "RMS\nNorm", size=T["body"], weight="bld", color=pal["slate"])

    # Causal MHA block
    fp.arrow(ax, 11.42, yc, 11.70, yc, color=pal["a1"], lw=1.35, head=4.2)
    fp.box(ax, 11.72, yc - 0.62, 1.38, 1.24, fc=pal["a1_soft"], ec=pal["a1"], lw=1.25, r=0.11, zorder=4)
    fp.draw_text(ax, 12.41, yc + 0.28, "Causal\nMHA", size=T["body"], weight="bld", color=pal["a1_dark"])
    fp.draw_cholesky_triangle(ax, 12.14, yc - 0.48, 0.54, n=3,
                              accent=pal["a1"], tint=pal["a1_tint"], mid=pal["a1_mid"])

    # Residual +1
    fp.arrow(ax, 13.12, yc, 13.38, yc, color=pal["a1"], lw=1.35, head=4.0)
    fp.draw_plus_node(ax, 13.56, yc, r=0.15, ec=pal["ink"], zorder=11)
    # Outer top residual skip 1 (zero crossing!)
    fp.ortho_arrow(ax, [(10.27, yc), (10.27, 3.84), (13.56, 3.84), (13.56, yc + 0.17)],
                   color=pal["slate"], lw=1.30, zorder=9)
    fp.draw_text(ax, 11.92, 4.02, "Residual skip", size=T["tick"], weight="bld", color=pal["muted"])

    # Norm 2
    fp.arrow(ax, 13.73, yc, 14.00, yc, color=pal["slate"], lw=1.35, head=4.2)
    fp.box(ax, 14.02, yc - 0.46, 0.96, 0.92, fc=pal["stone"], ec=pal["slate"], lw=1.05, r=0.09, zorder=4)
    fp.draw_text(ax, 14.50, yc, "RMS\nNorm", size=T["body"], weight="bld", color=pal["slate"])

    # SwiGLU FFN (Ochre highlight!)
    fp.arrow(ax, 15.00, yc, 15.28, yc, color=pal["a2"], lw=1.35, head=4.2)
    fp.highlight_box(ax, 15.30, yc - 0.62, 1.44, 1.24, fc=pal["a2_soft"], ec=pal["a2"], lw=1.35, r=0.11, zorder=5)
    fp.draw_text(ax, 16.02, yc + 0.34, "SwiGLU FFN", size=T["body"], weight="bld", color=pal["a2_dark"])
    fp.draw_bar_spectrum(ax, 15.48, yc - 0.36, 1.08, 0.48,
                         heights=[0.26, 0.88, 0.30, 0.95, 0.22, 0.76, 0.34, 0.90, 0.28],
                         accent=pal["a2"], accent_mid=pal["a2_mid"])

    # Residual +2
    fp.arrow(ax, 16.76, yc, 16.96, yc, color=pal["a2"], lw=1.35, head=3.8)
    fp.draw_plus_node(ax, 17.14, yc, r=0.15, ec=pal["ink"], zorder=11)
    fp.ortho_arrow(ax, [(13.86, yc), (13.86, 3.84), (17.14, 3.84), (17.14, yc + 0.17)],
                   color=pal["slate"], lw=1.30, zorder=9)
    fp.draw_text(ax, 15.50, 4.02, "Residual skip", size=T["tick"], weight="bld", color=pal["muted"])

    # Output x_{l+1}
    fp.arrow(ax, 17.31, yc, 17.52, yc, color=pal["a1"], lw=1.35, head=3.8)
    # Compact output token bar flush inside zone
    fp.box(ax, 17.53, yc - 0.48, 0.30, 0.96, fc=pal["a1_soft"], ec=pal["a1"], lw=1.1, r=0.06, zorder=4)
    fp.draw_text(ax, 17.68, yc + 0.72, r"$x_{\ell+1}$", size=T["body"], weight="bld", color=pal["a1_dark"])

    # Clean bottom strip inside Panel (b)
    fp.draw_text(ax, 13.53, 1.62,
                 "Pre-Norm stabilizes gradients across deep stacks (N = 32-80 layers)",
                 size=T["body"], color=pal["muted"])

    # Bottom row: Color legend + Equation card
    fp.draw_color_legend(ax, 9.10, 0.28, 3.60, 0.74, [
        (pal["stone"], pal["slate"], "RMSNorm & Tokens"),
        (pal["a1_soft"], pal["a1"], "Causal Attention"),
        (pal["a2_soft"], pal["a2"], "SwiGLU FFN"),
    ])
    fp.draw_equation_spec_card(
        ax, 12.96, 0.28, 5.00, 0.74,
        eq_text=r"$\mathrm{FFN}(u) = (\mathrm{SiLU}(u W_g) \odot u W_u) W_d$",
        spec_lines=[
            ("Gated Sparse Width", "bld", pal["a2_dark"]),
            ("Pre-Norm Residual", "reg", pal["slate"]),
        ],
        split_ratio=0.64, ec=pal["a2_mid"],
    )

    return _save_to_assets(fig, f"transformer_{mode}_{palette.split('_')[0]}", bg=bg, dpi=300)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["editorial", "sketch"], default="editorial")
    ap.add_argument("--palette", default="indigo_ochre")
    args = ap.parse_args()
    render_transformer(mode=args.mode, palette=args.palette)


if __name__ == "__main__":
    main()
