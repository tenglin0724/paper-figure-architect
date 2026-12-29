#!/usr/bin/env python3
"""Classic ML Showcase 3: DPO (Direct Preference Optimization, NeurIPS 2023).

Demonstrates `sketch` (Excalidraw / Rough.js hand-sketched) mode with the
`teal_violet` palette and clean bottom outer gradient feedback routing.

Usage:
  python examples/classic_dpo.py [--mode sketch|editorial] [--palette teal_violet]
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


def render_dpo(mode="sketch", palette="teal_violet"):
    pal = fp.init_style(mode=mode, palette=palette, seed=2023)
    T = fp.TYPO
    W, H = 18.2, 5.60
    fig, ax, bg = fp.make_canvas(width=W, height=H, dpi=300)

    fp.draw_text(ax, 0.24, 5.26, "(a) Dual-Stream Preference Forward & Outer Gradient Bus",
                 size=T["panel"], weight="bld", color=pal["ink"], ha="left")
    fp.draw_text(ax, 10.66, 5.26, "(b) Implicit Reward Margin & Loss",
                 size=T["panel"], weight="bld", color=pal["ink"], ha="left")
    ax.plot([10.36, 10.36], [0.26, 5.06], color=pal["hair"], lw=1.1, ls=(0, (4, 4)), zorder=2)

    # ==========================================================================
    # PANEL (a): DUAL-STREAM PREFERENCE PAIR -> POLICY & FROZEN REFERENCE
    # ==========================================================================
    # Input preference pairs (top = preferred y_w in Teal, bottom = rejected y_l in Violet)
    fp.box(ax, 0.24, 3.22, 2.38, 1.44, fc=pal["a1_soft"], ec=pal["a1"], lw=1.2, r=0.12, zorder=4)
    fp.draw_text(ax, 1.32, 4.34, r"Preferred $(x, y_w)$", size=T["title"], weight="bld", color=pal["a1_dark"])
    fp.draw_segmented_token_bar(ax, 0.44, 3.54, 1.98, 0.46,
                                tokens=[r"$x$", r"$y_w$"], weights=[0.85, 1.15], highlight_idx=(1,))
    fp.draw_check(ax, 2.34, 4.34, s=0.075, color=pal["ok"], lw=2.0)

    fp.box(ax, 0.24, 1.44, 2.38, 1.44, fc=pal["a2_soft"], ec=pal["a2"], lw=1.2, r=0.12, zorder=4)
    fp.draw_text(ax, 1.32, 2.56, r"Rejected $(x, y_l)$", size=T["title"], weight="bld", color=pal["a2_dark"])
    fp.draw_segmented_token_bar(ax, 0.44, 1.76, 1.98, 0.46,
                                tokens=[r"$x$", r"$y_l$"], weights=[0.85, 1.15], highlight_idx=())
    fp.draw_cross(ax, 2.34, 2.56, s=0.068, color=pal["bad"], lw=2.0)

    # Policy pi_theta (top, Trainable Highlight!) & Reference pi_ref (bottom, Frozen Gray!)
    fp.highlight_box(ax, 3.44, 3.22, 3.16, 1.44, fc=pal["a1_soft"], ec=pal["a1"], lw=1.40, r=0.13, zorder=5)
    fp.draw_text(ax, 5.02, 4.34, r"Policy Model $\pi_\theta$", size=T["title"], weight="bld", color=pal["a1_dark"])
    fp.draw_bar_spectrum(ax, 3.82, 3.48, 2.40, 0.56,
                         heights=[0.42, 0.88, 0.55, 0.94, 0.36, 0.78, 0.62, 0.84],
                         accent=pal["a1"], accent_mid=pal["a1_mid"])
    fp.draw_text(ax, 5.02, 3.33, "Trainable weights", size=T["tick"], weight="bld", color=pal["a1_dark"])

    fp.box(ax, 3.44, 1.44, 3.16, 1.44, fc=pal["stone"], ec=pal["slate"], lw=1.15, r=0.13, zorder=4)
    fp.draw_text(ax, 5.02, 2.56, r"Reference $\pi_{\mathrm{ref}}$", size=T["title"], weight="bld", color=pal["ink"])
    fp.draw_bar_spectrum(ax, 3.82, 1.70, 2.40, 0.56,
                         heights=[0.40, 0.65, 0.50, 0.72, 0.45, 0.58, 0.54, 0.60],
                         accent=pal["slate"], accent_mid=pal["hair"])
    fp.draw_text(ax, 5.02, 1.55, "Frozen SFT (stop-grad)", size=T["tick"], weight="bld", color=pal["muted"])

    # Clean parallel & diagonal routing into Policy and Reference
    fp.arrow(ax, 2.64, 4.02, 3.42, 4.02, color=pal["a1"], lw=1.35, head=4.2)
    fp.arrow(ax, 2.64, 2.08, 3.42, 2.08, color=pal["a2"], lw=1.35, head=4.2)
    fp.arrow(ax, 2.64, 3.68, 3.42, 2.46, color=pal["a1_mid"], lw=1.15, ls="--", head=3.8)
    fp.arrow(ax, 2.64, 2.46, 3.42, 3.68, color=pal["a2_mid"], lw=1.15, ls="--", head=3.8)

    # Implicit reward log-ratio cards
    fp.box(ax, 7.28, 3.30, 2.76, 1.28, fc=pal["a1_soft"], ec=pal["a1"], lw=1.15, r=0.11, zorder=4)
    fp.draw_text(ax, 8.66, 4.24, r"Win Log-Ratio", size=T["body"], weight="bld", color=pal["a1_dark"])
    fp.draw_text(ax, 8.66, 3.74, r"$\hat{r}_w = \beta \log \frac{\pi_\theta(y_w \mid x)}{\pi_{\mathrm{ref}}(y_w \mid x)}$",
                 size=T["body"], weight="bld", color=pal["ink"])

    fp.box(ax, 7.28, 1.52, 2.76, 1.28, fc=pal["a2_soft"], ec=pal["a2"], lw=1.15, r=0.11, zorder=4)
    fp.draw_text(ax, 8.66, 2.46, r"Lose Log-Ratio", size=T["body"], weight="bld", color=pal["a2_dark"])
    fp.draw_text(ax, 8.66, 1.96, r"$\hat{r}_l = \beta \log \frac{\pi_\theta(y_l \mid x)}{\pi_{\mathrm{ref}}(y_l \mid x)}$",
                 size=T["body"], weight="bld", color=pal["ink"])

    fp.arrow(ax, 6.62, 3.94, 7.26, 3.94, color=pal["a1"], lw=1.35, head=4.2)
    fp.arrow(ax, 6.62, 2.16, 7.26, 2.16, color=pal["a2"], lw=1.35, head=4.2)

    # Outer bottom gradient feedback bus -> enters pi_theta open top/bottom? Route cleanly via TOP outer rail!
    # Going along bottom to left would hit x<->y_l; routing along bottom under pi_ref is fine ONLY if it enters pi_theta cleanly from the left-top!
    # Cleanest zero-crossing path: from Loss box (in Panel b, or right edge of Panel a) along TOP rail y=4.88 right into top of pi_theta!
    fp.ortho_arrow(ax, [(14.32, 4.46), (14.32, 4.88), (5.02, 4.88), (5.02, 4.68)],
                   color=pal["a1"], lw=1.45, zorder=12)
    fp.box(ax, 8.70, 4.74, 2.94, 0.28, fc=pal["paper"], ec=pal["a1_mid"], lw=0.85, r=0.06, zorder=13)
    fp.draw_text(ax, 10.17, 4.88, r"Update $\nabla_\theta \mathcal{L}_{\mathrm{DPO}}$ ($\pi_{\mathrm{ref}}$ frozen)",
                 size=T["tick"], weight="bld", color=pal["a1_dark"], zorder=14)

    # Bottom info strip aligned cleanly with Panel (b)
    fp.draw_equation_spec_card(
        ax, 0.24, 0.28, 9.80, 0.74,
        eq_text=r"$\Delta r = \hat{r}_w - \hat{r}_l$",
        spec_lines=[
            ("Closed-Form Preference Objective", "bld", pal["ink"]),
            ("Offline pairs only - zero online RL rollouts", "reg", pal["muted"]),
        ],
        split_ratio=0.34, ec=pal["hair"],
    )

    # ==========================================================================
    # PANEL (b): IMPLICIT REWARD MARGIN GAUGE & LOSS (color-consistent!)
    # ==========================================================================
    fp.box(ax, 10.66, 1.32, 7.30, 3.12, fc=pal["zone"], ec=pal["a1"], lw=1.25, r=0.14, zorder=4)
    fp.draw_text(ax, 14.31, 4.14, "Maximize Reward Margin", size=T["title"], weight="bld", color=pal["ink"])

    # Custom color-consistent 2-bar gauge: Rejected = Plum Violet (a2), Preferred = Forest Teal (a1)
    gx, gy, gw, gh = 11.46, 1.72, 5.70, 2.12
    by = gy + 0.30
    fp.sketch_line(ax, gx, by, gx + gw, by, color=pal["slate"], lw=1.15, amp=0.005, double=False, zorder=6)
    bw = gw * 0.28
    x_l, x_w = gx + gw * 0.12, gx + gw * 0.60
    h_l, h_w = (gh - 0.40) * 0.34, (gh - 0.40) * 0.92
    fp.box(ax, x_l, by, bw, h_l, fc=pal["a2"], ec=pal["a2_dark"], lw=1.05, r=0.05, zorder=7)
    fp.box(ax, x_w, by, bw, h_w, fc=pal["a1"], ec=pal["a1_dark"], lw=1.05, r=0.05, zorder=7)
    ax.plot([x_l + bw, x_w - 0.04], [by + h_l, by + h_l], color=pal["a2_mid"], lw=1.0, ls="--", zorder=6)
    mx = (x_l + bw + x_w) / 2.0
    fp.arrow(ax, mx, by + h_l + 0.02, mx, by + h_w - 0.02, color=pal["a1_dark"], lw=1.35, head=4.2, bi=True)
    fp.draw_text(ax, mx - 0.10, by + (h_l + h_w) / 2, r"$\Delta r$",
                 size=T["title"], weight="bld", color=pal["a1_dark"], ha="right")
    fp.draw_text(ax, x_l + bw / 2, gy + 0.10, r"Rejected $\hat{r}_l$",
                 size=T["body"], weight="bld", color=pal["a2_dark"])
    fp.draw_text(ax, x_w + bw / 2, gy + 0.10, r"Preferred $\hat{r}_w$",
                 size=T["body"], weight="bld", color=pal["a1_dark"])

    # Cross-panel arrows from Win/Lose Log-Ratios into Panel (b) margin card
    fp.arrow(ax, 10.06, 3.94, 10.64, 3.68, color=pal["a1"], lw=1.35, head=4.2)
    fp.arrow(ax, 10.06, 2.16, 10.64, 2.42, color=pal["a2"], lw=1.35, head=4.2)

    # Bottom row: Color legend + DPO loss card
    fp.draw_color_legend(ax, 10.66, 0.28, 2.98, 0.74, [
        (pal["stone"], pal["slate"], r"Frozen $\pi_{\mathrm{ref}}$"),
        (pal["a1_soft"], pal["a1"], r"Preferred / $\pi_\theta$"),
        (pal["a2_soft"], pal["a2"], "Rejected Stream"),
    ])
    fp.draw_equation_spec_card(
        ax, 13.86, 0.28, 4.10, 0.74,
        eq_text=r"$\mathcal{L}_{\mathrm{DPO}} = -\log \sigma(\Delta r)$",
        spec_lines=[
            ("No Reward Model", "bld", pal["a1_dark"]),
            ("No PPO Loop", "bld", pal["ok"]),
        ],
        split_ratio=0.58, ec=pal["a1_mid"],
    )

    return _save_to_assets(fig, f"dpo_{mode}_{palette.split('_')[0]}", bg=bg, dpi=300)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["sketch", "editorial"], default="sketch")
    ap.add_argument("--palette", default="teal_violet")
    args = ap.parse_args()
    render_dpo(mode=args.mode, palette=args.palette)


if __name__ == "__main__":
    main()
