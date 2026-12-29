#!/usr/bin/env python3
"""Render a visual 3x4 swatch & mini-diagram gallery of all 12 curated palettes.

Outputs:
  - assets/palette_gallery.png (tracked for README preview)
  - examples/out/palette_gallery.pdf (gitignored vector copy)
"""
import shutil
import sys
from pathlib import Path

from matplotlib.patches import FancyBboxPatch, Rectangle

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import figure_primitives as fp  # noqa: E402

ASSETS_DIR = ROOT / "assets"
PDF_DIR = ROOT / "examples" / "out"


def render_gallery():
    base_pal = fp.init_style(mode="editorial", palette="prussian_terra", seed=1)
    W, H = 18.2, 8.2
    fig, ax, bg = fp.make_canvas(width=W, height=H, dpi=300)

    # Clean editorial heading
    fp.draw_text(ax, 0.30, 7.82, "12 Curated Scientific & Editorial Palettes",
                 size=14.0, weight="bld", color=base_pal["ink"], ha="left")
    fp.draw_text(ax, 17.90, 7.82, "fp.init_style(mode='editorial' | 'sketch', palette='<preset>')",
                 size=9.5, weight="reg", color=base_pal["muted"], ha="right")

    cols, rows = 4, 3
    mx, my = 0.30, 0.30
    gap_x, gap_y = 0.32, 0.34
    cw = (W - 2 * mx - (cols - 1) * gap_x) / cols
    ch = (7.42 - my - (rows - 1) * gap_y) / rows

    names = fp.list_palettes()
    for idx, key in enumerate(names):
        r = idx // cols
        c = idx % cols
        x = mx + c * (cw + gap_x)
        y = 7.42 - (r + 1) * ch - r * gap_y
        p = fp.PALETTES[key]
        disp, origin, best_for = fp.PALETTE_META[key]

        # Outer card in each palette's own paper tone
        ax.add_patch(FancyBboxPatch((x, y), cw, ch,
                                    boxstyle="round,pad=0,rounding_size=0.14",
                                    facecolor=p["paper"], edgecolor=p["hair"], lw=1.1, zorder=2))

        # Card header: Display name + origin
        fp.draw_text(ax, x + 0.20, y + ch - 0.28, disp, size=10.6, weight="bld",
                     color=p["ink"], ha="left", zorder=6)
        fp.draw_text(ax, x + cw - 0.18, y + ch - 0.28, origin, size=8.0, weight="reg",
                     color=p["muted"], ha="right", zorder=6)

        # Mini live-preview schematic band (Stone -> A1 -> A2 -> A3 dot)
        by = y + ch - 1.18
        bh = 0.68
        # Neutral Stone base block
        ax.add_patch(FancyBboxPatch((x + 0.20, by), 0.92, bh,
                                    boxstyle="round,pad=0,rounding_size=0.07",
                                    fc=p["stone"], ec=p["slate"], lw=0.9, zorder=4))
        fp.draw_text(ax, x + 0.66, by + bh / 2, "Base", size=8.2, weight="bld", color=p["slate"], zorder=6)
        ax.plot([x + 1.15, x + 1.32], [by + bh / 2, by + bh / 2], color=p["slate"], lw=1.1, zorder=5)

        # Primary A1 module
        ax.add_patch(FancyBboxPatch((x + 1.34, by), 1.06, bh,
                                    boxstyle="round,pad=0,rounding_size=0.07",
                                    fc=p["a1_soft"], ec=p["a1"], lw=1.15, zorder=4))
        fp.draw_text(ax, x + 1.87, by + bh / 2, "Shared", size=8.2, weight="bld", color=p["a1_dark"], zorder=6)
        ax.plot([x + 2.43, x + 2.60], [by + bh / 2, by + bh / 2], color=p["a1"], lw=1.1, zorder=5)

        # Highlight A2 module with subtle glow
        for pad, al in [(0.045, 0.06), (0.02, 0.11)]:
            ax.add_patch(FancyBboxPatch((x + 2.62 - pad, by - pad), 1.30 + 2 * pad, bh + 2 * pad,
                                        boxstyle="round,pad=0,rounding_size=0.09",
                                        fc=p["a2"], ec="none", alpha=al, zorder=3.5))
        ax.add_patch(FancyBboxPatch((x + 2.62, by), 1.30, bh,
                                    boxstyle="round,pad=0,rounding_size=0.07",
                                    fc=p["a2_soft"], ec=p["a2"], lw=1.25, zorder=4))
        fp.draw_text(ax, x + 3.27, by + bh / 2, "Novel", size=8.2, weight="bld", color=p["a2_dark"], zorder=6)

        # 5-swatch color bar strip + HEX labels
        sw_y = y + 0.56
        sw_h = 0.28
        swatches = [
            (p["stone"], p["hair"], "Base"),
            (p["a1"], p["a1"], p["a1"]),
            (p["a2"], p["a2"], p["a2"]),
            (p["a3"], p["a3"], p["a3"]),
            (p["ink"], p["ink"], p["ink"]),
        ]
        sw_gap = 0.08
        sw_w = (cw - 0.40 - 4 * sw_gap) / 5.0
        for si, (fc_s, ec_s, hex_lbl) in enumerate(swatches):
            sx = x + 0.20 + si * (sw_w + sw_gap)
            ax.add_patch(FancyBboxPatch((sx, sw_y), sw_w, sw_h,
                                        boxstyle="round,pad=0,rounding_size=0.04",
                                        fc=fc_s, ec=ec_s, lw=0.6, zorder=5))
            fp.draw_text(ax, sx + sw_w / 2, sw_y - 0.14, hex_lbl,
                         size=6.8, weight="reg", color=p["muted"], zorder=6)

        # Footer: preset key ID + domain recommendation
        fp.draw_text(ax, x + 0.20, y + 0.17, key, size=8.0, weight="bld",
                     color=p["a1_dark"], ha="left", zorder=6)
        fp.draw_text(ax, x + cw - 0.18, y + 0.17, best_for, size=7.6, weight="reg",
                     color=p["muted"], ha="right", zorder=6)

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    PDF_DIR.mkdir(parents=True, exist_ok=True)
    png_p, pdf_p = fp.save_figure(fig, str(PDF_DIR / "palette_gallery"), bg=bg, dpi=300)
    dst_png = ASSETS_DIR / "palette_gallery.png"
    shutil.copy2(png_p, dst_png)
    print(f"Saved: {dst_png}")
    print(f"Saved: {pdf_p}")


if __name__ == "__main__":
    render_gallery()
