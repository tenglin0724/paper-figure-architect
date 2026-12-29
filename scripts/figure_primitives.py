#!/usr/bin/env python3
"""Reusable Publication-Grade Drawing Primitives for AI/ML Paper Figures.

Supports two flagship styles out of the box using bundled offline TTF fonts:
  - mode="sketch"    : Excalidraw / Rough.js hand-sketched academic style
                       (unified Comic Neue Regular+Bold + custom mathtext,
                        double-pass organic pen lines, low-alpha 45-deg hachure)
  - mode="editorial" : Crisp Anthropic / DeepMind / ICML print vector style
                       (unified Roboto Regular+Medium+Bold + stixsans math,
                        hairline borders, soft elevation shadow & glow)

Quick start:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path.home() / ".gemini/config/skills/paper-figure-architect/scripts"))
    import figure_primitives as fp

    pal = fp.init_style(mode="editorial", palette="prussian_terra")
"""
import os
import math
import numpy as np
from PIL import Image, ImageDraw
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle, Circle, Ellipse, Polygon

_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
_FONT_DIR = os.path.normpath(os.path.join(_SCRIPT_DIR, "..", "resources", "fonts"))

# ==============================================================================
# FOUR MUTED EDITORIAL PRINT PALETTES (Max 2 Accents + Warm Neutral Grays)
# ==============================================================================
PALETTES = {
    "prussian_terra": {
        "paper": "#FFFEFA",
        "white": "#FFFFFF",
        "ink": "#222831",
        "slate": "#3F4B5B",
        "muted": "#657183",
        "hair": "#BCC4D0",
        "stone": "#F3F2ED",
        "zone": "#F9F8F4",
        # Primary flow / positive / foreground identity
        "a1": "#26547C",
        "a1_dark": "#1A3D5C",
        "a1_soft": "#EBF3FA",
        "a1_mid": "#8EB2D1",
        "a1_tint": "#D6E6F4",
        # Innovation / trainable / negative / contrast accent
        "a2": "#BF531E",
        "a2_dark": "#8C3810",
        "a2_soft": "#FDF4EB",
        "a2_mid": "#E3AA7E",
        "a2_tint": "#F7DFC7",
        # Verification micro-accents
        "ok": "#2A7B6F",
        "ok_soft": "#EAF6F3",
        "bad": "#B23A3A",
        "bad_soft": "#FBECEC",
    },
    "indigo_ochre": {
        "paper": "#FFFEFB",
        "white": "#FFFFFF",
        "ink": "#1E2430",
        "slate": "#3D4659",
        "muted": "#677285",
        "hair": "#C5CCD8",
        "stone": "#F3F4F6",
        "zone": "#F8F9FB",
        "a1": "#374785",
        "a1_dark": "#24305E",
        "a1_soft": "#EEF0F8",
        "a1_mid": "#98A4CF",
        "a1_tint": "#DCE1F2",
        "a2": "#C27803",
        "a2_dark": "#8A5400",
        "a2_soft": "#FEF8EC",
        "a2_mid": "#E6BD73",
        "a2_tint": "#FBE8C2",
        "ok": "#2A7B6F",
        "ok_soft": "#EAF6F3",
        "bad": "#B23A3A",
        "bad_soft": "#FBECEC",
    },
    "teal_violet": {
        "paper": "#FFFEFB",
        "white": "#FFFFFF",
        "ink": "#1E2430",
        "slate": "#3E4C59",
        "muted": "#667482",
        "hair": "#C4CED6",
        "stone": "#F4F5F7",
        "zone": "#F8FAFB",
        "a1": "#1F6F68",
        "a1_dark": "#144F4A",
        "a1_soft": "#EAF6F4",
        "a1_mid": "#84BFB9",
        "a1_tint": "#D2EBE8",
        "a2": "#6B4C8C",
        "a2_dark": "#4B3266",
        "a2_soft": "#F4EFF9",
        "a2_mid": "#B49BCE",
        "a2_tint": "#E4D9F0",
        "ok": "#2A7B6F",
        "ok_soft": "#EAF6F3",
        "bad": "#B23A3A",
        "bad_soft": "#FBECEC",
    },
    "slate_crimson": {
        "paper": "#FFFEFB",
        "white": "#FFFFFF",
        "ink": "#1D232A",
        "slate": "#3E4852",
        "muted": "#68737E",
        "hair": "#C7CFD6",
        "stone": "#F2F3F5",
        "zone": "#F7F8FA",
        "a1": "#335C67",
        "a1_dark": "#224048",
        "a1_soft": "#EDF4F6",
        "a1_mid": "#8FB2BC",
        "a1_tint": "#D6E6EA",
        "a2": "#A63A3A",
        "a2_dark": "#7A2626",
        "a2_soft": "#FBEEEE",
        "a2_mid": "#DC9696",
        "a2_tint": "#F4D6D6",
        "ok": "#2A7B6F",
        "ok_soft": "#EAF6F3",
        "bad": "#A63A3A",
        "bad_soft": "#FBEEEE",
    },
}

# Strict 3-tier typographic scale (plus compact matrix axis ticks) for 2-column ~18-19 in canvases
TYPO = {
    "panel": 12.2,
    "title": 10.8,
    "body": 9.2,
    "tick": 8.8,
}

_STATE = {
    "mode": "sketch",
    "palette": PALETTES["prussian_terra"],
    "fp_reg": None,
    "fp_med": None,
    "fp_bld": None,
    "seed": 211,
}


def reset_seed(seed=211):
    _STATE["seed"] = int(seed)


def _next_seed():
    _STATE["seed"] += 19
    return _STATE["seed"]


def init_style(mode="sketch", palette="prussian_terra", seed=211):
    """Initialize matplotlib typography & active color system using bundled offline fonts."""
    if mode not in ("sketch", "editorial"):
        raise ValueError(f"Unsupported mode: {mode!r} (expected 'sketch' or 'editorial')")
    if palette not in PALETTES:
        raise ValueError(f"Unknown palette: {palette!r} (available: {list(PALETTES)})")

    _STATE["mode"] = mode
    _STATE["palette"] = PALETTES[palette]
    _STATE["seed"] = int(seed)

    if mode == "sketch":
        reg_p = os.path.join(_FONT_DIR, "ComicNeue-Regular.ttf")
        bld_p = os.path.join(_FONT_DIR, "ComicNeue-Bold.ttf")
        for p in (reg_p, bld_p):
            fm.fontManager.addfont(p)
        _STATE["fp_reg"] = fm.FontProperties(fname=reg_p)
        _STATE["fp_med"] = fm.FontProperties(fname=reg_p)
        _STATE["fp_bld"] = fm.FontProperties(fname=bld_p)
        plt.rcParams.update({
            "font.family": "Comic Neue",
            "mathtext.fontset": "custom",
            "mathtext.rm": "Comic Neue",
            "mathtext.it": "Comic Neue",
            "mathtext.bf": "Comic Neue:bold",
            "mathtext.sf": "Comic Neue",
            "mathtext.fallback": "stixsans",
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "axes.edgecolor": "none",
        })
    else:
        reg_p = os.path.join(_FONT_DIR, "Roboto-Regular.ttf")
        med_p = os.path.join(_FONT_DIR, "Roboto-Medium.ttf")
        bld_p = os.path.join(_FONT_DIR, "Roboto-Bold.ttf")
        for p in (reg_p, med_p, bld_p):
            fm.fontManager.addfont(p)
        _STATE["fp_reg"] = fm.FontProperties(fname=reg_p)
        _STATE["fp_med"] = fm.FontProperties(fname=med_p)
        _STATE["fp_bld"] = fm.FontProperties(fname=bld_p)
        plt.rcParams.update({
            "font.family": "Roboto",
            "mathtext.fontset": "stixsans",
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "axes.edgecolor": "none",
        })
    return _STATE["palette"]


def make_canvas(width=19.2, height=6.5, dpi=300):
    """Create a 1:1 equal-aspect editorial or sketch canvas with matching background."""
    pal = _STATE["palette"]
    bg = pal["paper"] if _STATE["mode"] == "sketch" else pal["white"]
    fig, ax = plt.subplots(figsize=(width, height), dpi=dpi)
    fig.patch.set_facecolor(bg)
    ax.set_facecolor(bg)
    ax.set_xlim(0, width)
    ax.set_ylim(0, height)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax, bg


def save_figure(fig, out_stem, bg=None, dpi=300):
    """Export both 300 DPI PNG and camera-ready TrueType-embedded vector PDF."""
    pal = _STATE["palette"]
    fc = bg or (pal["paper"] if _STATE["mode"] == "sketch" else pal["white"])
    png_path = f"{out_stem}.png"
    pdf_path = f"{out_stem}.pdf"
    fig.savefig(png_path, dpi=dpi, bbox_inches="tight", facecolor=fc)
    fig.savefig(pdf_path, bbox_inches="tight", facecolor=fc)
    plt.close(fig)
    return png_path, pdf_path


def draw_text(ax, x, y, s, size=9.5, weight="reg", color=None, ha="center", va="center", zorder=14):
    """Render unified-family text using the active style's FontProperties."""
    pal = _STATE["palette"]
    col = color or pal["ink"]
    fp = {"reg": _STATE["fp_reg"], "med": _STATE["fp_med"], "bld": _STATE["fp_bld"]}[weight]
    return ax.text(x, y, s, fontproperties=fp, fontsize=size, color=col, ha=ha, va=va, zorder=zorder)


# ==============================================================================
# PHOTO / IMAGE CARD HELPER
# ==============================================================================
def load_rounded_photo(path, radius=18, crop_box=None):
    """Load an image, optionally crop (x0, y0, x1, y1), and apply clean rounded corners."""
    im = Image.open(path).convert("RGB")
    if crop_box is not None:
        im = im.crop(crop_box)
    im = im.convert("RGBA")
    alpha = Image.new("L", im.size, 0)
    ImageDraw.Draw(alpha).rounded_rectangle([(0, 0), (im.size[0] - 1, im.size[1] - 1)], radius=radius, fill=255)
    im.putalpha(alpha)
    return np.array(im)


def place_photo(ax, img_rgba, x, y, w, h, ec=None, lw=1.4, r=0.10, zorder=6):
    """Place a rounded real benchmark photo with subtle shadow and style-matched frame."""
    pal = _STATE["palette"]
    ec = ec or pal["ink"]
    ax.add_patch(FancyBboxPatch((x + 0.025, y - 0.030), w, h,
                                boxstyle=f"round,pad=0.0,rounding_size={r}",
                                fc=pal["ink"], ec="none", alpha=0.08, zorder=zorder - 1))
    ax.imshow(img_rgba, extent=[x, x + w, y, y + h], zorder=zorder, interpolation="bilinear")
    if _STATE["mode"] == "sketch":
        sketch_rbox(ax, x, y, w, h, fc="none", ec=ec, lw=lw, r=r, amp=0.008, zorder=zorder + 1)
    else:
        draw_box(ax, x, y, w, h, fc="none", ec=ec, lw=lw, r=r, zorder=zorder + 1)


# ==============================================================================
# EDITORIAL VECTOR PRIMITIVES
# ==============================================================================
def draw_box(ax, x, y, w, h, fc="white", ec=None, lw=1.05, ls="-", r=0.11, zorder=3, alpha=1.0):
    pal = _STATE["palette"]
    ec = pal["hair"] if ec is None else ec
    p = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0.0,rounding_size={r}",
        facecolor=fc, edgecolor=ec, linewidth=lw, linestyle=ls, zorder=zorder, alpha=alpha
    )
    ax.add_patch(p)
    return p


def glow_box(ax, x, y, w, h, fc=None, ec=None, lw=1.35, r=0.11, glow_col=None, zorder=5):
    """Editorial highlight module with refined 3-layer soft concentric glow."""
    pal = _STATE["palette"]
    fc = pal["a2_soft"] if fc is None else fc
    ec = pal["a2"] if ec is None else ec
    gc = ec if glow_col is None else glow_col
    for pad, a in [(0.075, 0.04), (0.045, 0.07), (0.020, 0.11)]:
        draw_box(ax, x - pad, y - pad, w + 2 * pad, h + 2 * pad,
                 fc=gc, ec="none", lw=0, r=r + pad * 0.5, zorder=zorder - 1, alpha=a)
    return draw_box(ax, x, y, w, h, fc=fc, ec=ec, lw=lw, r=r, zorder=zorder)


def editorial_arrow(ax, x0, y0, x1, y1, color=None, lw=1.3, ls="-", rad=0.0, head=4.8, zorder=9, bi=False):
    """Crisp vector arrow. Note: rad>0 bows left of (x1-x0, y1-y0), matching sketch_arrow."""
    pal = _STATE["palette"]
    col = color or pal["slate"]
    style = f"<->,head_length={head*0.85},head_width={head*0.52}" if bi else f"-|>,head_length={head*0.9},head_width={head*0.54}"
    # FancyArrowPatch arc3,rad bends opposite to sketch_arrow's quadratic normal, so negate rad.
    a = FancyArrowPatch((x0, y0), (x1, y1), connectionstyle=f"arc3,rad={-rad}",
                        arrowstyle=style, color=col, linewidth=lw, linestyle=ls,
                        zorder=zorder, shrinkA=0, shrinkB=0)
    ax.add_patch(a)
    return a


# ==============================================================================
# MODE-ADAPTIVE UNIFIED API (Write once, render in both editorial & sketch)
# ==============================================================================
def box(ax, x, y, w, h, fc="white", ec=None, lw=1.1, ls="-", r=0.11, zorder=4, alpha=1.0):
    """Draw a rounded box matched to the active style ('editorial' or 'sketch')."""
    if _STATE["mode"] == "sketch":
        return sketch_rbox(ax, x, y, w, h, fc=fc, ec=ec, lw=lw, ls=ls, r=r,
                           amp=0.008, double=(ls == "-"), zorder=zorder, alpha=alpha)
    return draw_box(ax, x, y, w, h, fc=fc, ec=ec, lw=lw, ls=ls, r=r, zorder=zorder, alpha=alpha)


def highlight_box(ax, x, y, w, h, fc=None, ec=None, lw=1.35, r=0.11,
                  hachure_alpha=0.06, zorder=5):
    """Highlight a novel/trainable module (3-layer glow in editorial; 45-deg hachure in sketch)."""
    pal = _STATE["palette"]
    fc = pal["a2_soft"] if fc is None else fc
    ec = pal["a2"] if ec is None else ec
    if _STATE["mode"] == "sketch":
        return sketch_rbox(ax, x, y, w, h, fc=fc, ec=ec, lw=lw, r=r,
                           hachure=True, hachure_col=ec, hachure_alpha=hachure_alpha,
                           amp=0.008, double=True, zorder=zorder)
    return glow_box(ax, x, y, w, h, fc=fc, ec=ec, lw=lw, r=r, glow_col=ec, zorder=zorder)


def arrow(ax, x0, y0, x1, y1, color=None, lw=1.35, ls="-", rad=0.0, head=4.6,
          sketch_head=0.125, zorder=10, bi=False):
    """Draw a mode-matched arrow. Convention: rad>0 bows LEFT of travel vector (x1-x0, y1-y0)."""
    if _STATE["mode"] == "sketch":
        return sketch_arrow(ax, x0, y0, x1, y1, color=color, lw=lw * 1.05, ls=ls,
                            rad=rad, head=sketch_head, zorder=zorder, bi=bi)
    return editorial_arrow(ax, x0, y0, x1, y1, color=color, lw=lw, ls=ls,
                           rad=rad, head=head, zorder=zorder, bi=bi)


def ortho_arrow(ax, pts, color=None, lw=1.35, zorder=10):
    """Draw a clean orthogonal polyline (L/U bus) ending with a style-matched arrowhead."""
    pal = _STATE["palette"]
    col = color or pal["slate"]
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    if _STATE["mode"] == "sketch":
        for i in range(len(pts) - 2):
            sketch_line(ax, xs[i], ys[i], xs[i + 1], ys[i + 1],
                        color=col, lw=lw * 1.05, amp=0.005, double=True, zorder=zorder)
        sketch_arrow(ax, xs[-2], ys[-2], xs[-1], ys[-1],
                     color=col, lw=lw * 1.05, head=0.125, zorder=zorder)
    else:
        ax.plot(xs[:-1], ys[:-1], color=col, lw=lw,
                solid_capstyle="round", solid_joinstyle="round", zorder=zorder)
        editorial_arrow(ax, xs[-2], ys[-2], xs[-1], ys[-1],
                        color=col, lw=lw, head=4.8, zorder=zorder)


# ==============================================================================
# EXCALIDRAW / ROUGH.JS DETERMINISTIC SKETCH PRIMITIVES
# ==============================================================================
def _wobble_segment(x0, y0, x1, y1, rng, amp=0.010, n=14):
    t = np.linspace(0.0, 1.0, n)
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy) + 1e-8
    nx, ny = -dy / L, dx / L
    bow = rng.uniform(-1.0, 1.0) * amp * min(1.4, L / 1.2)
    ph = rng.uniform(0, 2 * math.pi)
    wave = rng.uniform(0.2, 0.5) * amp * np.sin(np.pi * t * 2.0 + ph)
    env = np.sin(np.pi * t)
    off = bow * env + wave * env
    ex0, ey0 = rng.uniform(-amp * 0.3, amp * 0.3), rng.uniform(-amp * 0.3, amp * 0.3)
    ex1, ey1 = rng.uniform(-amp * 0.3, amp * 0.3), rng.uniform(-amp * 0.3, amp * 0.3)
    return (x0 + dx * t + nx * off + ex0 * (1 - t) + ex1 * t,
            y0 + dy * t + ny * off + ey0 * (1 - t) + ey1 * t)


def sketch_line(ax, x0, y0, x1, y1, color=None, lw=1.25, ls="-", amp=0.009, double=True, zorder=8, alpha=1.0):
    pal = _STATE["palette"]
    col = color or pal["ink"]
    rng = np.random.default_rng(_next_seed())
    xs, ys = _wobble_segment(x0, y0, x1, y1, rng, amp=amp)
    ax.plot(xs, ys, color=col, lw=lw, ls=ls, solid_capstyle="round", zorder=zorder, alpha=alpha)
    if double and ls == "-":
        xs2, ys2 = _wobble_segment(x0, y0, x1, y1, rng, amp=amp * 1.15)
        ax.plot(xs2, ys2, color=col, lw=lw * 0.52, ls=ls, solid_capstyle="round", zorder=zorder, alpha=alpha * 0.35)


def _rounded_rect_pts(x, y, w, h, r=0.12, n_arc=5):
    r = min(r, w * 0.4, h * 0.4)
    pts = []
    corners = [
        (x + w - r, y + r, -math.pi / 2, 0.0),
        (x + w - r, y + h - r, 0.0, math.pi / 2),
        (x + r, y + h - r, math.pi / 2, math.pi),
        (x + r, y + r, math.pi, 3 * math.pi / 2),
    ]
    for cx, cy, a0, a1 in corners:
        for a in np.linspace(a0, a1, n_arc):
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    pts.append(pts[0])
    return pts


def sketch_rbox(ax, x, y, w, h, fc="white", ec=None, lw=1.25, ls="-", r=0.12,
                hachure=False, hachure_col=None, hachure_alpha=0.06,
                amp=0.010, double=True, zorder=4, alpha=1.0):
    """Excalidraw-style hand-inked rounded box with soft fill and optional low-alpha 45-deg hachure."""
    pal = _STATE["palette"]
    ec = pal["ink"] if ec is None else ec
    fill_patch = FancyBboxPatch(
        (x + 0.010, y - 0.010), w - 0.008, h - 0.008,
        boxstyle=f"round,pad=0.0,rounding_size={r}",
        facecolor=fc, edgecolor="none", lw=0, zorder=zorder - 0.5, alpha=alpha
    )
    ax.add_patch(fill_patch)

    if hachure:
        hc = hachure_col or ec
        step = 0.26
        clip_p = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0.0,rounding_size={r}",
                                facecolor="none", edgecolor="none")
        ax.add_patch(clip_p)
        rng_h = np.random.default_rng(_next_seed())
        d = -h
        while d < w + h:
            xh, yh = _wobble_segment(x + d, y, x + d + h, y + h, rng_h, amp=0.007, n=8)
            line_h, = ax.plot(xh, yh, color=hc, lw=0.6, alpha=hachure_alpha, zorder=zorder - 0.2)
            line_h.set_clip_path(clip_p)
            d += step

    if ec != "none" and lw > 0:
        pts = _rounded_rect_pts(x, y, w, h, r=r, n_arc=5)
        rng = np.random.default_rng(_next_seed())
        for pass_i in range(2 if (double and ls == "-") else 1):
            p_lw = lw if pass_i == 0 else lw * 0.52
            p_al = alpha if pass_i == 0 else alpha * 0.34
            p_amp = amp * (1.0 if pass_i == 0 else 1.2)
            all_x, all_y = [], []
            for i in range(len(pts) - 1):
                sx, sy = _wobble_segment(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], rng, amp=p_amp, n=6)
                all_x.extend(sx[:-1])
                all_y.extend(sy[:-1])
            all_x.append(pts[-1][0] + rng.uniform(-p_amp * 0.4, p_amp * 0.4))
            all_y.append(pts[-1][1] + rng.uniform(-p_amp * 0.4, p_amp * 0.4))
            ax.plot(all_x, all_y, color=ec, lw=p_lw, ls=ls, solid_capstyle="round",
                    solid_joinstyle="round", zorder=zorder + 0.5, alpha=p_al)
    return fill_patch


def sketch_arrow(ax, x0, y0, x1, y1, color=None, lw=1.45, ls="-", rad=0.0, head=0.13, zorder=10, bi=False):
    """Organic pen arrow with sketched open-V arrowhead. Note: rad>0 bows left of (x1-x0, y1-y0)."""
    pal = _STATE["palette"]
    col = color or pal["slate"]
    rng = np.random.default_rng(_next_seed())
    t = np.linspace(0.0, 1.0, 22)
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy) + 1e-8
    nx, ny = -dy / L, dx / L
    mx = (x0 + x1) / 2.0 + nx * (rad * L)
    my = (y0 + y1) / 2.0 + ny * (rad * L)
    xs = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * mx + t ** 2 * x1
    ys = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * my + t ** 2 * y1
    env = np.sin(np.pi * t)
    wob = rng.uniform(-0.008, 0.008) * env + 0.004 * np.sin(2 * np.pi * t) * env
    xs, ys = xs + nx * wob, ys + ny * wob
    ax.plot(xs, ys, color=col, lw=lw, ls=ls, solid_capstyle="round", zorder=zorder)
    if ls == "-":
        ax.plot(xs + rng.uniform(-0.006, 0.006) * env, ys + rng.uniform(-0.006, 0.006) * env,
                color=col, lw=lw * 0.5, alpha=0.32, solid_capstyle="round", zorder=zorder)

    def _vtip(px, py, tx, ty):
        ang = math.atan2(ty, tx)
        for sign in (-1, 1):
            a = ang + math.pi + sign * 0.44 + rng.uniform(-0.03, 0.03)
            hl = head * rng.uniform(0.94, 1.06)
            ax.plot([px, px + hl * math.cos(a)], [py, py + hl * math.sin(a)],
                    color=col, lw=lw * 1.02, solid_capstyle="round", zorder=zorder + 1)

    _vtip(xs[-1], ys[-1], xs[-1] - xs[-3], ys[-1] - ys[-3])
    if bi:
        _vtip(xs[0], ys[0], xs[0] - xs[2], ys[0] - ys[2])


def sketch_ellipse(ax, cx, cy, w, h, angle_deg=0.0, fc="none", ec=None, lw=1.2, ls="-", zorder=6, alpha=1.0):
    pal = _STATE["palette"]
    ec = pal["ink"] if ec is None else ec
    rng = np.random.default_rng(_next_seed())
    ang0 = math.radians(angle_deg)
    ca, sa = math.cos(ang0), math.sin(ang0)
    th_f = np.linspace(0, 2 * math.pi, 48)
    xf, yf = (w / 2) * np.cos(th_f), (h / 2) * np.sin(th_f)
    if fc != "none":
        pts = np.column_stack([cx + xf * ca - yf * sa, cy + xf * sa + yf * ca])
        ax.add_patch(Polygon(pts, closed=True, fc=fc, ec="none", alpha=alpha, zorder=zorder - 0.3))
    if ec != "none":
        for p_i in range(2 if ls == "-" else 1):
            th = np.linspace(0.0, 2.06 * math.pi, 54)
            rad_j = 1.0 + 0.022 * np.sin(3 * th + rng.uniform(0, 6)) + 0.012 * np.cos(2 * th + rng.uniform(0, 6))
            rx, ry = (w / 2) * rad_j * np.cos(th), (h / 2) * rad_j * np.sin(th)
            px = cx + rx * ca - ry * sa + rng.uniform(-0.007, 0.007)
            py = cy + rx * sa + ry * ca + rng.uniform(-0.007, 0.007)
            ax.plot(px, py, color=ec, lw=lw if p_i == 0 else lw * 0.52, ls=ls,
                    alpha=alpha if p_i == 0 else alpha * 0.35, solid_capstyle="round", zorder=zorder)


# ==============================================================================
# VECTOR ICONS (Zero Missing-Glyph Risk)
# ==============================================================================
def draw_check(ax, cx, cy, s=0.062, color=None, lw=1.8, zorder=12):
    col = color or _STATE["palette"]["ok"]
    ax.plot([cx - s * 0.85, cx - s * 0.12, cx + s * 0.98],
            [cy - s * 0.04, cy - s * 0.72, cy + s * 0.78],
            color=col, lw=lw, solid_capstyle="round", solid_joinstyle="round", zorder=zorder)


def draw_cross(ax, cx, cy, s=0.055, color=None, lw=1.8, zorder=12):
    col = color or _STATE["palette"]["bad"]
    ax.plot([cx - s, cx + s], [cy - s, cy + s], color=col, lw=lw, solid_capstyle="round", zorder=zorder)
    ax.plot([cx - s, cx + s], [cy + s, cy - s], color=col, lw=lw, solid_capstyle="round", zorder=zorder)


def draw_plus_node(ax, cx, cy, r=0.11, ec=None, zorder=11):
    col = ec or _STATE["palette"]["slate"]
    if _STATE["mode"] == "sketch":
        sketch_ellipse(ax, cx, cy, 2 * r, 2 * r, fc="white", ec=col, lw=1.1, zorder=zorder)
    else:
        ax.add_patch(Circle((cx, cy), r, fc="white", ec=col, lw=1.0, zorder=zorder))
    ax.plot([cx - r * 0.48, cx + r * 0.48], [cy, cy], color=col, lw=1.2, solid_capstyle="round", zorder=zorder + 1)
    ax.plot([cx, cx], [cy - r * 0.48, cy + r * 0.48], color=col, lw=1.2, solid_capstyle="round", zorder=zorder + 1)


# ==============================================================================
# REUSABLE AI / ML COMPONENT GLYPHS
# ==============================================================================
def draw_vit_glyph(ax, x, y, w, h):
    """3x3 image patch grid + 3 stacked transformer blocks (for ViT / Patch Encoder)."""
    gs = min(h * 0.85, 0.44)
    gx, gy = x + 0.08, y + (h - gs) / 2
    c = gs / 3.0
    for r in range(3):
        for col in range(3):
            ax.add_patch(Rectangle((gx + col * c, gy + r * c), c - 0.015, c - 0.015,
                                   fc="#CFD5DF" if (r + col) % 2 == 0 else "#E3E6EC", ec="white", lw=0.35, zorder=6))
    bx = gx + gs + 0.15
    bw = w - (bx - x) - 0.08
    bh = 0.105
    for i in range(3):
        by = y + (h - 0.39) / 2 + i * 0.14
        if _STATE["mode"] == "sketch":
            sketch_rbox(ax, bx, by, bw, bh, fc="#E7E6E0", ec="#9AA3B2", lw=0.75, r=0.025, amp=0.005, double=False, zorder=6)
        else:
            draw_box(ax, bx, by, bw, bh, fc="#E4E8F0", ec="#AEB8C7", lw=0.65, r=0.025, zorder=6)


def draw_vertical_bottleneck(ax, x, y, w, h, n_in=8, n_out=4, accent=None, tint=None):
    """Flow-aligned VERTICAL downward-converging MLP/Projector bottleneck."""
    pal = _STATE["palette"]
    ac = accent or pal["a2"]
    tn = tint or pal["a2_tint"]
    gap_t = 0.035
    tw = (w - 0.16 - (n_in - 1) * gap_t) / n_in
    top_y = y + h - 0.14
    top_c = []
    for i in range(n_in):
        tx = x + 0.08 + i * (tw + gap_t)
        ax.add_patch(Rectangle((tx, top_y), tw, 0.11, fc="#D7DCE4", ec="#8F9BAD", lw=0.5, zorder=7))
        top_c.append(tx + tw / 2)

    gap_b = 0.055
    bot_span = w * 0.56
    bw = (bot_span - (n_out - 1) * gap_b) / n_out
    bot_x0 = x + (w - bot_span) / 2
    bot_y = y + 0.02
    bot_c = []
    for i in range(n_out):
        bx = bot_x0 + i * (bw + gap_b)
        ax.add_patch(FancyBboxPatch((bx, bot_y), bw, 0.12, boxstyle="round,pad=0,rounding_size=0.02",
                                    fc=ac, ec="none", alpha=0.84, zorder=7))
        bot_c.append(bx + bw / 2)

    trap = [(x + 0.08, top_y - 0.03), (x + w - 0.08, top_y - 0.03),
            (bot_x0 + bot_span, bot_y + 0.15), (bot_x0, bot_y + 0.15)]
    ax.add_patch(Polygon(trap, closed=True, fc=tn, ec="none" if _STATE["mode"] == "sketch" else ac, lw=0.95, zorder=5.8))
    if _STATE["mode"] == "sketch":
        for i in range(4):
            p0, p1 = trap[i], trap[(i + 1) % 4]
            sketch_line(ax, p0[0], p0[1], p1[0], p1[1], color=ac, lw=1.05, amp=0.006, zorder=6.5)
    for i, tc in enumerate(top_c):
        bc = bot_c[min(n_out - 1, int(i * n_out / n_in))]
        ax.plot([tc, bc], [top_y - 0.03, bot_y + 0.15], color=ac, lw=0.6, alpha=0.45, zorder=6.2)


def draw_horizontal_bottleneck(ax, x, y, w, h, n_in=6, n_out=3, accent=None, tint=None):
    """Flow-aligned HORIZONTAL left-to-right converging bottleneck/encoder."""
    pal = _STATE["palette"]
    ac = accent or pal["a2"]
    tn = tint or pal["a2_tint"]
    gap_l = 0.03
    lh = (h - 0.12 - (n_in - 1) * gap_l) / n_in
    lx = x + 0.02
    left_c = []
    for i in range(n_in):
        ly = y + 0.06 + i * (lh + gap_l)
        ax.add_patch(Rectangle((lx, ly), 0.10, lh, fc="#D7DCE4", ec="#8F9BAD", lw=0.45, zorder=7))
        left_c.append(ly + lh / 2)

    gap_r = 0.05
    r_span = h * 0.58
    rh = (r_span - (n_out - 1) * gap_r) / n_out
    ry0 = y + (h - r_span) / 2
    rx = x + w - 0.12
    right_c = []
    for i in range(n_out):
        ry = ry0 + i * (rh + gap_r)
        ax.add_patch(FancyBboxPatch((rx, ry), 0.10, rh, boxstyle="round,pad=0,rounding_size=0.02",
                                    fc=ac, ec="none", alpha=0.84, zorder=7))
        right_c.append(ry + rh / 2)

    trap = [(lx + 0.13, y + h - 0.06), (rx - 0.03, ry0 + r_span),
            (rx - 0.03, ry0), (lx + 0.13, y + 0.06)]
    ax.add_patch(Polygon(trap, closed=True, fc=tn, ec="none" if _STATE["mode"] == "sketch" else ac, lw=0.95, zorder=5.8))
    if _STATE["mode"] == "sketch":
        for i in range(4):
            p0, p1 = trap[i], trap[(i + 1) % 4]
            sketch_line(ax, p0[0], p0[1], p1[0], p1[1], color=ac, lw=1.05, amp=0.006, zorder=6.5)
    for i, lc in enumerate(left_c):
        rc = right_c[min(n_out - 1, int(i * n_out / n_in))]
        ax.plot([lx + 0.13, rx - 0.03], [lc, rc], color=ac, lw=0.6, alpha=0.45, zorder=6.2)


def draw_bar_spectrum(ax, x, y, w, h, heights=None, accent=None, accent_mid=None):
    """Active neuron / feature key-value bar spectrum (for MLP W_down, SAE, Routing, etc.)."""
    pal = _STATE["palette"]
    ac = accent or pal["a2"]
    am = accent_mid or pal["a2_mid"]
    hs = heights or [0.32, 0.78, 0.24, 0.92, 0.40, 0.84, 0.28, 0.68, 0.96, 0.44, 0.74]
    n = len(hs)
    gap = 0.045
    bw = (w - (n - 1) * gap) / n
    for i, frac in enumerate(hs):
        bx = x + i * (bw + gap)
        ax.add_patch(FancyBboxPatch((bx, y), bw, h * frac, boxstyle="round,pad=0,rounding_size=0.02",
                                    fc=ac if frac > 0.65 else am, ec="none", zorder=7))


def _hex_to_rgb(hex_color):
    h = hex_color.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=float) / 255.0


def draw_matrix_heatmap(ax, x, y, w, h, rows=6, cols=8, active_rows=None,
                        seed=42, base_color=None, active_color=None, ec=None, r=0.05):
    """Dense continuous matrix heatmap (e.g., Dictionary D, Embeddings E) with optional active rows."""
    pal = _STATE["palette"]
    ec = ec or pal["a1"]
    base_rgb = _hex_to_rgb(base_color or pal["a1"])
    base_bg = _hex_to_rgb(pal["a1_soft"])
    act_rgb = _hex_to_rgb(active_color or pal["a2"])
    act_bg = _hex_to_rgb(pal["a2_tint"])
    act_set = set(active_rows or ())

    box(ax, x, y, w, h, fc=pal["white"], ec=ec, lw=0.95, r=r, zorder=6)
    pad_x = 0.14 if act_set else 0.07
    pad_y = 0.07
    cw = (w - pad_x - 0.07) / cols
    rh = (h - 2 * pad_y) / rows
    rng = np.random.default_rng(seed)

    for ri in range(rows):
        ry = y + pad_y + ri * rh
        is_act = ri in act_set
        for ci in range(cols):
            v = rng.uniform(0.18, 0.92) if is_act else rng.uniform(0.12, 0.72)
            col = (act_bg * (1 - v) + act_rgb * v) if is_act else (base_bg * (1 - v) + base_rgb * v)
            ax.add_patch(Rectangle((x + pad_x + ci * cw + 0.008, ry + 0.009),
                                   cw - 0.016, rh - 0.018,
                                   fc=col, ec="none", zorder=6.4))
        if is_act:
            ac_hex = active_color or pal["a2"]
            ax.plot(x + 0.072, ry + rh / 2, marker="o", ms=3.2, color=ac_hex, zorder=7.2)
            ax.add_patch(Rectangle((x + pad_x, ry + 0.004), w - pad_x - 0.07, rh - 0.008,
                                   fc="none", ec=ac_hex, lw=0.85, zorder=7.0))


def draw_index_table(ax, x, y, w, h, values, highlight_col=None, ec=None, size=8.4, r=0.05):
    """Coalesced integer index lookup table (e.g., sparse support idx, routing IDs)."""
    pal = _STATE["palette"]
    ec = ec or pal["a1"]
    nr = len(values)
    nc = len(values[0])
    box(ax, x, y, w, h, fc=pal["white"], ec=ec, lw=0.95, r=r, zorder=6)
    px, py = 0.07, 0.07
    cw = (w - 2 * px) / nc
    rh = (h - 2 * py) / nr

    if highlight_col is not None and 0 <= highlight_col < nc:
        hx = x + px + highlight_col * cw
        ax.add_patch(Rectangle((hx + 0.008, y + py), cw - 0.016, h - 2 * py,
                               fc=pal["a1_tint"], ec=pal["a1"], lw=0.95, zorder=6.3))
    for ri in range(nr):
        by = y + py + (nr - 1 - ri) * rh
        for ci in range(nc):
            bx = x + px + ci * cw
            is_hl = (ci == highlight_col)
            if not is_hl:
                ax.add_patch(Rectangle((bx + 0.014, by + 0.014), cw - 0.028, rh - 0.028,
                                       fc=pal["stone"], ec="none", alpha=0.65, zorder=6.1))
            draw_text(ax, bx + cw / 2, by + rh / 2, str(values[ri][ci]),
                      size=size, weight="bld" if is_hl else "reg",
                      color=pal["a1_dark"] if is_hl else pal["muted"], zorder=7.0)


def draw_signed_bar_table(ax, x, y, w, h, weights, highlight_col=None, ec=None, r=0.05):
    """Continuous signed coefficient matrix with centered zero-baseline magnitude bars."""
    pal = _STATE["palette"]
    ec = ec or pal["a2"]
    nr = len(weights)
    nc = len(weights[0])
    box(ax, x, y, w, h, fc=pal["white"], ec=ec, lw=0.95, r=r, zorder=6)
    px, py = 0.07, 0.07
    cw = (w - 2 * px) / nc
    rh = (h - 2 * py) / nr

    if highlight_col is not None and 0 <= highlight_col < nc:
        hx = x + px + highlight_col * cw
        ax.add_patch(Rectangle((hx + 0.008, y + py), cw - 0.016, h - 2 * py,
                               fc=pal["a2_tint"], ec=pal["a2"], lw=0.95, zorder=6.3))
    for ri in range(nr):
        by = y + py + (nr - 1 - ri) * rh
        for ci in range(nc):
            bx = x + px + ci * cw
            is_hl = (ci == highlight_col)
            if not is_hl:
                ax.add_patch(Rectangle((bx + 0.014, by + 0.014), cw - 0.028, rh - 0.028,
                                       fc=pal["stone"], ec="none", alpha=0.65, zorder=6.1))
            mid_x = bx + cw / 2
            ax.plot([mid_x, mid_x], [by + 0.03, by + rh - 0.03],
                    color=pal["hair"], lw=0.6, zorder=6.5)
            wv = float(weights[ri][ci])
            bar_w = min(1.0, abs(wv)) * (cw * 0.38)
            bar_x = mid_x if wv >= 0 else mid_x - bar_w
            bar_col = pal["a2"] if is_hl else (pal["a2_mid"] if wv >= 0 else pal["a1_mid"])
            ax.add_patch(FancyBboxPatch((bar_x, by + rh * 0.28), bar_w, rh * 0.44,
                                        boxstyle="round,pad=0.0,rounding_size=0.012",
                                        fc=bar_col, ec="none", alpha=0.95 if is_hl else 0.75, zorder=6.8))


def draw_gram_matrix(ax, x, y, s, n=5, accent=None, r=0.04):
    """Symmetric SPD Gram matrix glyph (e.g., G = U U^T)."""
    pal = _STATE["palette"]
    ac = accent or pal["a1"]
    c1 = _hex_to_rgb(ac)
    bg = _hex_to_rgb(pal["a1_soft"])
    box(ax, x, y, s, s, fc=pal["white"], ec=ac, lw=0.95, r=r, zorder=6)
    cell = (s - 0.08) / n
    for i in range(n):
        for j in range(n):
            d = abs(i - j)
            val = 0.92 if d == 0 else (0.45 if d == 1 else (0.20 if d == 2 else 0.09))
            ax.add_patch(Rectangle((x + 0.04 + j * cell, y + s - 0.04 - (i + 1) * cell),
                                   cell - 0.012, cell - 0.012,
                                   fc=bg * (1 - val) + c1 * val, ec="none", zorder=6.5))


def draw_cholesky_triangle(ax, x, y, s, n=4, accent=None, tint=None, mid=None, r=0.04):
    """Lower-triangular SPD Cholesky factor glyph."""
    pal = _STATE["palette"]
    ac = accent or pal["a2"]
    tn = tint or pal["a2_tint"]
    md = mid or pal["a2_mid"]
    box(ax, x, y, s, s, fc=pal["white"], ec=ac, lw=0.95, r=r, zorder=6)
    tri = [(x + 0.08, y + s - 0.08), (x + 0.08, y + 0.08), (x + s - 0.08, y + 0.08)]
    ax.add_patch(Polygon(tri, closed=True, fc=tn, ec=ac, lw=0.85, zorder=6.4))
    step = (s - 0.16) / n
    for i in range(1, n):
        yi = y + 0.08 + i * step
        xi_end = x + 0.08 + (n - i) * step
        ax.plot([x + 0.08, xi_end], [yi, yi], color=md, lw=0.55, zorder=6.6)
        xi = x + 0.08 + i * step
        yi_top = y + 0.08 + (n - i) * step
        ax.plot([xi, xi], [y + 0.08, yi_top], color=md, lw=0.55, zorder=6.6)


def draw_equation_spec_card(ax, x, y, w, h, eq_text, spec_lines, split_ratio=0.50,
                            ec=None, r=0.07, eq_size=None, spec_size=None):
    """Full-width 2-column equation + runtime/metric strip (eliminates voids beside formulas)."""
    pal = _STATE["palette"]
    ec = ec or pal["hair"]
    eq_sz = eq_size or TYPO["body"]
    sp_sz = spec_size or TYPO["tick"]
    box(ax, x, y, w, h, fc=pal["white"], ec=ec, lw=0.95, r=r, zorder=5)
    div_x = x + w * split_ratio
    ax.plot([div_x, div_x], [y + 0.09, y + h - 0.09], color=ec, lw=0.85, zorder=6)
    draw_text(ax, x + (div_x - x) / 2, y + h / 2, eq_text, size=eq_sz, weight="bld", color=pal["ink"])

    rx = div_x + (x + w - div_x) / 2
    n_sp = len(spec_lines)
    ys = [y + h / 2] if n_sp == 1 else np.linspace(y + h * 0.68, y + h * 0.30, n_sp)
    for sy, item in zip(ys, spec_lines):
        if isinstance(item, tuple):
            txt, wt, col = item
        else:
            txt, wt, col = item, "bld", pal["slate"]
        draw_text(ax, rx, float(sy), txt, size=sp_sz, weight=wt, color=col)


def draw_color_legend(ax, x, y, w, h, items, size=None, r=0.10):
    """Compact stacked semantic color-key card. items: list of (fc, ec, label)."""
    pal = _STATE["palette"]
    sz = size or TYPO["body"]
    box(ax, x, y, w, h, fc=pal["zone"], ec=pal["hair"], lw=0.95, r=r, zorder=3)
    n = len(items)
    if n == 0:
        return
    pad = h * 0.22
    ys = [y + h / 2] if n == 1 else np.linspace(y + h - pad, y + pad, n)
    for ry, (fc_l, ec_l, lbl) in zip(ys, items):
        ax.add_patch(FancyBboxPatch((x + 0.22, float(ry) - 0.052), 0.21, 0.104,
                                    boxstyle="round,pad=0.0,rounding_size=0.025",
                                    fc=fc_l, ec=ec_l, lw=1.0, zorder=6))
        draw_text(ax, x + 0.54, float(ry), lbl, size=sz, weight="reg", color=pal["slate"], ha="left")


def draw_segmented_token_bar(ax, x, y, w, h, tokens, sublabels=None, highlight_idx=(0,),
                             weights=None, size=None):
    """Single continuous segmented bar [s1 | s2 | s3] with optional proportional segment weights."""
    pal = _STATE["palette"]
    n = len(tokens)
    sz = size or TYPO["body"]
    if weights is None:
        seg_ws = [w / n] * n
    else:
        tot = float(sum(weights))
        seg_ws = [w * (float(wt) / tot) for wt in weights]

    box(ax, x, y, w, h, fc=pal["stone"], ec=pal["slate"], lw=1.0, r=0.07, zorder=5)
    xs = [x]
    for sw in seg_ws[:-1]:
        xs.append(xs[-1] + sw)

    for idx in highlight_idx:
        if 0 <= idx < n:
            ax.add_patch(FancyBboxPatch((xs[idx] + 0.02, y + 0.02), seg_ws[idx] - 0.04, h - 0.04,
                                        boxstyle="round,pad=0.0,rounding_size=0.05",
                                        fc=pal["a1_tint"], ec="none", zorder=5.2))
    for i, (sx, sw, tok) in enumerate(zip(xs, seg_ws, tokens)):
        if i > 0:
            if _STATE["mode"] == "sketch":
                sketch_line(ax, sx, y + 0.04, sx, y + h - 0.04, color=pal["hair"], lw=0.9, amp=0.004, double=False, zorder=6)
            else:
                ax.plot([sx, sx], [y + 0.04, y + h - 0.04], color=pal["hair"], lw=0.85, zorder=6)
        tc = pal["a1_dark"] if i in highlight_idx else pal["slate"]
        draw_text(ax, sx + sw / 2, y + h / 2, tok, size=sz, weight="bld", color=tc)
        if sublabels and i < len(sublabels):
            draw_text(ax, sx + sw / 2, y - 0.17, sublabels[i], size=TYPO["tick"], weight="reg", color=pal["muted"])


def draw_token_bars(ax, x, y, w, h, color=None, n=5):
    col = color or _STATE["palette"]["a1"]
    gap = 0.04
    bw = (w - (n - 1) * gap) / n
    for i in range(n):
        ax.add_patch(FancyBboxPatch((x + i * (bw + gap), y), bw, h,
                                    boxstyle="round,pad=0,rounding_size=0.02",
                                    fc=col, ec="none", alpha=0.86 if i % 2 == 0 else 0.50, zorder=6))


def draw_energy_gauge(ax, x, y, w, h, label_l=r"$\mathcal{L}_{\mathrm{pos}}$",
                      label_r=r"$\mathcal{L}_{\mathrm{neg}}$", gap_label=r"$m$",
                      frac_l=0.35, frac_r=0.94):
    """Visual 2-bar energy / reward / NLL margin gauge."""
    pal = _STATE["palette"]
    by = y + 0.26
    if _STATE["mode"] == "sketch":
        sketch_line(ax, x, by, x + w, by, color=pal["slate"], lw=1.1, amp=0.005, double=False, zorder=6)
    else:
        ax.plot([x, x + w], [by, by], color=pal["hair"], lw=1.0, zorder=6)
    bw = w * 0.29
    x1, x2 = x + w * 0.11, x + w * 0.60
    h1, h2 = (h - 0.36) * frac_l, (h - 0.36) * frac_r
    if _STATE["mode"] == "sketch":
        sketch_rbox(ax, x1, by, bw, h1, fc=pal["a1"], ec=pal["a1_dark"], lw=1.0, r=0.04, amp=0.005, double=False, zorder=7)
        sketch_rbox(ax, x2, by, bw, h2, fc=pal["a2"], ec=pal["a2_dark"], lw=1.0, r=0.04, amp=0.005, double=False, zorder=7)
    else:
        draw_box(ax, x1, by, bw, h1, fc=pal["a1"], ec="none", lw=0, r=0.035, zorder=7)
        draw_box(ax, x2, by, bw, h2, fc=pal["a2"], ec="none", lw=0, r=0.035, zorder=7)
    ax.plot([x1 + bw, x2 - 0.04], [by + h1, by + h1], color=pal["a1_mid"], lw=0.95, ls="--", zorder=6)
    mx = (x1 + bw + x2) / 2.0
    if _STATE["mode"] == "sketch":
        sketch_arrow(ax, mx, by + h1 + 0.02, mx, by + h2 - 0.02, color=pal["a2_dark"], lw=1.2, head=0.08, bi=True)
    else:
        editorial_arrow(ax, mx, by + h1, mx, by + h2, color=pal["a2_dark"], lw=1.15, head=3.6, bi=True)
    draw_text(ax, mx - 0.05, by + (h1 + h2) / 2, gap_label, size=9.4, weight="bld", color=pal["a2_dark"], ha="right")
    draw_text(ax, x1 + bw / 2, y + 0.10, label_l, size=8.6, weight="bld", color=pal["a1_dark"])
    draw_text(ax, x2 + bw / 2, y + 0.10, label_r, size=8.6, weight="bld", color=pal["a2_dark"])
