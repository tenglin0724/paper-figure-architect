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
# 12 CURATED SCIENTIFIC & EDITORIAL PRINT PALETTES
# (Inspired by Nature NPG, Okabe-Ito, Paul Tol, Morandi, Anthropic, DeepMind, Nord)
# ==============================================================================
def _make_pal(paper, ink, slate, muted, hair, stone, zone,
              a1, a1_dark, a1_soft, a1_mid, a1_tint,
              a2, a2_dark, a2_soft, a2_mid, a2_tint,
              a3="#2A7B6F", a3_dark="#1C544C", a3_soft="#EAF6F3",
              ok="#2A7B6F", ok_soft="#EAF6F3", bad="#B23A3A", bad_soft="#FBECEC"):
    return {
        "paper": paper, "white": "#FFFFFF", "ink": ink, "slate": slate,
        "muted": muted, "hair": hair, "stone": stone, "zone": zone,
        "a1": a1, "a1_dark": a1_dark, "a1_soft": a1_soft, "a1_mid": a1_mid, "a1_tint": a1_tint,
        "a2": a2, "a2_dark": a2_dark, "a2_soft": a2_soft, "a2_mid": a2_mid, "a2_tint": a2_tint,
        "a3": a3, "a3_dark": a3_dark, "a3_soft": a3_soft,
        "ok": ok, "ok_soft": ok_soft, "bad": bad, "bad_soft": bad_soft,
    }


PALETTES = {
    "prussian_terra": _make_pal(
        "#FFFEFA", "#222831", "#3F4B5B", "#657183", "#BCC4D0", "#F3F2ED", "#F9F8F4",
        "#26547C", "#1A3D5C", "#EBF3FA", "#8EB2D1", "#D6E6F4",
        "#BF531E", "#8C3810", "#FDF4EB", "#E3AA7E", "#F7DFC7",
        a3="#2A7B6F", a3_dark="#1C544C", a3_soft="#EAF6F3",
    ),
    "anthropic_warm": _make_pal(
        "#FAF9F5", "#141413", "#3E3D3A", "#6D6B63", "#C5C2B8", "#ECEAE2", "#F5F3EC",
        "#4F7FA8", "#2B5170", "#EBF2F8", "#9BB9D3", "#D8E6F2",
        "#C96442", "#8E3F24", "#FDF1EB", "#E5A58E", "#F8DDD2",
        a3="#697D4F", a3_dark="#465632", a3_soft="#EFF3EA",
        ok="#557042", ok_soft="#EEF3E8", bad="#A63F37", bad_soft="#FBECEB",
    ),
    "nature_npg": _make_pal(
        "#FFFEFC", "#1D2430", "#3E4A5C", "#667385", "#C2CAD4", "#F2F4F7", "#F8F9FB",
        "#3C5488", "#25375E", "#ECEFF6", "#96A5C4", "#D9E0EE",
        "#D64531", "#982B1C", "#FDEEEB", "#EBA095", "#F9D8D3",
        a3="#00A087", a3_dark="#006656", a3_soft="#E6F5F2",
        ok="#008972", ok_soft="#E6F5F2", bad="#C63B29", bad_soft="#FDEEEB",
    ),
    "okabe_ito": _make_pal(
        "#FFFFFF", "#1D2228", "#3D4652", "#65707E", "#C1C8D1", "#F3F4F6", "#F8F9FA",
        "#0072B2", "#004B75", "#E8F3FA", "#7EB3D4", "#CFE5F4",
        "#D55E00", "#8F3E00", "#FDF0E6", "#E8AA7A", "#F9DCC6",
        a3="#009E73", a3_dark="#00664A", a3_soft="#E6F5F0",
        ok="#008561", ok_soft="#E6F5F0", bad="#B83B2A", bad_soft="#FBECEB",
    ),
    "paul_tol_muted": _make_pal(
        "#FFFEFB", "#1F2233", "#40455E", "#6B708A", "#C4C7D4", "#F3F3F7", "#F8F8FB",
        "#332288", "#20155A", "#EEEBF7", "#978EC5", "#DCD7EE",
        "#B84B62", "#822F41", "#FAEEF1", "#DCA0AD", "#F3DAE0",
        a3="#3B9686", a3_dark="#266358", a3_soft="#EBF5F3",
        ok="#2E7D6F", ok_soft="#EBF5F3", bad="#A33B4D", bad_soft="#FAEEF1",
    ),
    "morandi_sage": _make_pal(
        "#FCFBF8", "#2F302D", "#4E504B", "#767871", "#CBCAC3", "#EFECE6", "#F6F4EF",
        "#5E7E93", "#3B5363", "#EEF2F5", "#A6BAC7", "#DCE5EB",
        "#B37466", "#7D4A3F", "#F8F0EE", "#D7B4AC", "#EEDDD9",
        a3="#648475", a3_dark="#41594D", a3_soft="#EEF3F0",
        ok="#557566", ok_soft="#EEF3F0", bad="#A15349", bad_soft="#F8EEEC",
    ),
    "deepmind_cobalt": _make_pal(
        "#FFFFFF", "#202124", "#3C4043", "#5F6368", "#C8CDD3", "#F1F3F4", "#F8F9FA",
        "#2B6CB0", "#1A4573", "#EAF2FA", "#8FB4DA", "#D4E4F5",
        "#D94E41", "#992E24", "#FCEEEB", "#EB9F98", "#F9DAD7",
        a3="#1F8A70", a3_dark="#135948", a3_soft="#E8F5F1",
        ok="#1C7C64", ok_soft="#E8F5F1", bad="#C53929", bad_soft="#FCEEEB",
    ),
    "nord_frost": _make_pal(
        "#FCFDFF", "#2E3440", "#434C5E", "#6B768A", "#C5CCD9", "#ECEFF4", "#F4F6F9",
        "#4C6E91", "#314961", "#EDF2F7", "#9BB2C9", "#D8E2EC",
        "#B85D43", "#823D2A", "#FAF0ED", "#DBA99B", "#F2DDD7",
        a3="#6E8F58", a3_dark="#486138", a3_soft="#EFF4EB",
        ok="#5D7D49", ok_soft="#EFF4EB", bad="#A84A4F", bad_soft="#F9ECEE",
    ),
    "indigo_ochre": _make_pal(
        "#FFFEFB", "#1E2430", "#3D4659", "#677285", "#C5CCD8", "#F3F4F6", "#F8F9FB",
        "#374785", "#24305E", "#EEF0F8", "#98A4CF", "#DCE1F2",
        "#C27803", "#8A5400", "#FEF8EC", "#E6BD73", "#FBE8C2",
        a3="#2E7D78", a3_dark="#1D5450", a3_soft="#EAF5F4",
    ),
    "teal_violet": _make_pal(
        "#FFFEFB", "#1E2430", "#3E4C59", "#667482", "#C4CED6", "#F4F5F7", "#F8FAFB",
        "#1F6F68", "#144F4A", "#EAF6F4", "#84BFB9", "#D2EBE8",
        "#6B4C8C", "#4B3266", "#F4EFF9", "#B49BCE", "#E4D9F0",
        a3="#B86B35", a3_dark="#7F461F", a3_soft="#FAF1EA",
    ),
    "slate_crimson": _make_pal(
        "#FFFEFB", "#1D232A", "#3E4852", "#68737E", "#C7CFD6", "#F2F3F5", "#F7F8FA",
        "#335C67", "#224048", "#EDF4F6", "#8FB2BC", "#D6E6EA",
        "#A63A3A", "#7A2626", "#FBEEEE", "#DC9696", "#F4D6D6",
        a3="#5C7A52", a3_dark="#3D5236", a3_soft="#EFF4ED",
        bad="#A63A3A", bad_soft="#FBEEEE",
    ),
    "monochrome_accent": _make_pal(
        "#FFFFFF", "#1B1E23", "#3B4048", "#6C727D", "#C7CBD1", "#F2F3F5", "#F8F8F9",
        "#2F3640", "#1A1E24", "#ECEEF1", "#939AA4", "#D9DDE3",
        "#C84B31", "#8C301D", "#FBEFE9", "#E2A092", "#F7DCD6",
        a3="#4B6B7C", a3_dark="#2F4652", a3_soft="#EDF2F5",
        ok="#2E7B62", ok_soft="#EAF5F1", bad="#B83B2A", bad_soft="#FBECEB",
    ),
}

PALETTE_META = {
    "prussian_terra": ("Prussian & Terra", "Editorial Print", "ICML / Systems / VLM"),
    "anthropic_warm": ("Anthropic Warm", "Claude Editorial", "LLM / Safety / Essays"),
    "nature_npg": ("Nature NPG", "Nature / ggsci", "Science / Bio / High-Impact"),
    "okabe_ito": ("Okabe-Ito", "Colorblind-Safe", "Universal / Best Practice"),
    "paul_tol_muted": ("Paul Tol Muted", "SRON Tech Note", "Dense Multi-Module"),
    "morandi_sage": ("Morandi Sage", "Giorgio Morandi", "Soft Conceptual / Teasers"),
    "deepmind_cobalt": ("DeepMind Cobalt", "Google Research", "RL / Multimodal / Tech"),
    "nord_frost": ("Nord Frost", "Arctic Minimal", "Clean Architecture"),
    "indigo_ochre": ("Indigo & Ochre", "ACL / ICLR", "Reasoning / NLP"),
    "teal_violet": ("Teal & Violet", "CVPR / Diffusion", "Generative / DPO"),
    "slate_crimson": ("Slate & Crimson", "Diagnosis Print", "Ablations / Failure"),
    "monochrome_accent": ("Swiss Mono + Signal", "Minimalist Print", "Camera-Ready / B&W Safe"),
}


def list_palettes():
    """Return list of all built-in palette preset names."""
    return list(PALETTES.keys())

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


def draw_trapezoid_block(ax, x, y, w, h, direction="right_narrow", taper_ratio=0.38,
                         label=None, sublabel=None, fc=None, ec=None, lw=1.15,
                         text_color=None, zorder=6):
    """Graceful architectural trapezoid with balanced 20-26 deg taper (avoids flat pancakes).

    direction: 'right_narrow' | 'left_narrow' | 'bottom_narrow' | 'top_narrow'
    """
    pal = _STATE["palette"]
    fc = pal["a2_tint"] if fc is None else fc
    ec = pal["a2"] if ec is None else ec
    tc = text_color or pal["a2_dark"]
    tr = max(0.22, min(0.70, float(taper_ratio)))

    if direction == "right_narrow":
        nh = h * tr
        dy = (h - nh) / 2.0
        pts = [(x, y + h), (x + w, y + dy + nh), (x + w, y + dy), (x, y)]
    elif direction == "left_narrow":
        nh = h * tr
        dy = (h - nh) / 2.0
        pts = [(x, y + dy + nh), (x + w, y + h), (x + w, y), (x, y + dy)]
    elif direction == "bottom_narrow":
        nw = w * tr
        dx = (w - nw) / 2.0
        pts = [(x, y + h), (x + w, y + h), (x + dx + nw, y), (x + dx, y)]
    elif direction == "top_narrow":
        nw = w * tr
        dx = (w - nw) / 2.0
        pts = [(x + dx, y + h), (x + dx + nw, y + h), (x + w, y), (x, y)]
    else:
        raise ValueError(f"Unsupported direction: {direction!r}")

    ax.add_patch(Polygon(pts, closed=True, fc=fc,
                         ec="none" if _STATE["mode"] == "sketch" else ec,
                         lw=lw, joinstyle="round", zorder=zorder))
    if _STATE["mode"] == "sketch":
        for i in range(4):
            p0, p1 = pts[i], pts[(i + 1) % 4]
            sketch_line(ax, p0[0], p0[1], p1[0], p1[1], color=ec, lw=lw, amp=0.006, zorder=zorder + 0.5)
    if label:
        draw_text(ax, x + w / 2, y + h / 2, label, size=TYPO["body"], weight="bld", color=tc, zorder=zorder + 2)
    if sublabel:
        draw_text(ax, x + w / 2, y - 0.16, sublabel, size=TYPO["tick"], weight="bld", color=tc, zorder=zorder + 2)
    return pts


def draw_lowrank_hourglass(ax, x, y, w, h, label_l=r"$A$", label_r=r"$B$",
                           mid_label=r"$r$", sub_l=None, sub_r=None,
                           taper_ratio=0.38, accent=None, tint=None, end_color=None,
                           show_guides=True):
    """Symmetric, graceful low-rank / autoencoder hourglass (A -> r -> B) with zero flat pancakes."""
    pal = _STATE["palette"]
    ac = accent or pal["a2"]
    tn = tint or pal["a2_tint"]
    ac_dark = pal["a2_dark"] if ac == pal["a2"] else pal["a1_dark"]
    ec_end = end_color or pal["a1"]

    # Reserve compact outer end strips (optional visual dimension markers) + central bottleneck bar
    strip_w = 0.08
    gap_e = 0.06
    mid_w = 0.34
    mid_gap = 0.10
    trap_w = (w - 2 * strip_w - 2 * gap_e - mid_w - 2 * mid_gap) / 2.0
    if trap_w <= 0.25:
        raise ValueError(f"Width {w:.2f} too narrow for hourglass; recommend w >= 2.2 in.")

    # Left input dimension bar
    lx0 = x
    ax.add_patch(FancyBboxPatch((lx0, y + 0.03), strip_w, h - 0.06,
                                boxstyle="round,pad=0,rounding_size=0.025",
                                fc=pal["hair"], ec=pal["slate"], lw=0.75, zorder=6))
    # Left converging trapezoid A
    ax0 = lx0 + strip_w + gap_e
    draw_trapezoid_block(ax, ax0, y, trap_w, h, direction="right_narrow",
                         taper_ratio=taper_ratio, label=label_l, sublabel=sub_l,
                         fc=tn, ec=ac, lw=1.2, text_color=ac_dark, zorder=6.2)
    if show_guides:
        # Subtle internal projection lines evoking dense->low-rank mapping
        nh = h * taper_ratio
        dy = (h - nh) / 2.0
        for f in (0.20, 0.50, 0.80):
            ax.plot([ax0 + 0.04, ax0 + trap_w - 0.04],
                    [y + f * h, y + dy + f * nh],
                    color=ac, lw=0.55, alpha=0.28, zorder=6.4)

    # Central rank-r bottleneck pill
    mx0 = ax0 + trap_w + mid_gap
    nh = h * taper_ratio
    my0 = y + (h - nh) / 2.0
    box(ax, mx0, my0, mid_w, nh, fc=ac, ec=ac_dark, lw=1.0, r=0.05, zorder=7)
    draw_text(ax, mx0 + mid_w / 2, my0 + nh / 2, mid_label,
              size=TYPO["tick"], weight="bld", color="white", zorder=8)
    # Tiny connectors
    ax.plot([ax0 + trap_w, mx0], [y + h / 2, y + h / 2], color=ac, lw=1.1, zorder=6.5)
    ax.plot([mx0 + mid_w, mx0 + mid_w + mid_gap], [y + h / 2, y + h / 2], color=ac, lw=1.1, zorder=6.5)

    # Right expanding trapezoid B (exact mirror!)
    bx0 = mx0 + mid_w + mid_gap
    draw_trapezoid_block(ax, bx0, y, trap_w, h, direction="left_narrow",
                         taper_ratio=taper_ratio, label=label_r, sublabel=sub_r,
                         fc=tn, ec=ac, lw=1.2, text_color=ac_dark, zorder=6.2)
    if show_guides:
        dy = (h - nh) / 2.0
        for f in (0.20, 0.50, 0.80):
            ax.plot([bx0 + 0.04, bx0 + trap_w - 0.04],
                    [y + dy + f * nh, y + f * h],
                    color=ac, lw=0.55, alpha=0.28, zorder=6.4)

    # Right output dimension bar
    rx0 = bx0 + trap_w + gap_e
    ax.add_patch(FancyBboxPatch((rx0, y + 0.03), strip_w, h - 0.06,
                                boxstyle="round,pad=0,rounding_size=0.025",
                                fc=pal["a1_mid"], ec=ec_end, lw=0.75, zorder=6))


def draw_vertical_bottleneck(ax, x, y, w, h, n_in=8, n_out=4, accent=None, tint=None,
                             taper_ratio=0.38, direction="converge"):
    """Flow-aligned VERTICAL MLP/Projector trapezoid (crisp default taper_ratio=0.38)."""
    pal = _STATE["palette"]
    ac = accent or pal["a2"]
    tn = tint or pal["a2_tint"]
    is_conv = (direction == "converge")
    n_top, n_bot = (n_in, n_out) if is_conv else (n_out, n_in)
    span_top = (w - 0.16) if is_conv else (w * taper_ratio)
    span_bot = (w * taper_ratio) if is_conv else (w - 0.16)
    x0_top = x + (w - span_top) / 2
    x0_bot = x + (w - span_bot) / 2

    gap_t = 0.035
    tw = (span_top - (n_top - 1) * gap_t) / n_top
    top_y = y + h - 0.13
    top_c = []
    for i in range(n_top):
        tx = x0_top + i * (tw + gap_t)
        ax.add_patch(Rectangle((tx, top_y), tw, 0.10,
                               fc="#D7DCE4" if is_conv else ac,
                               ec="#8F9BAD" if is_conv else "none",
                               lw=0.45, alpha=0.90, zorder=7))
        top_c.append(tx + tw / 2)

    gap_b = 0.04
    bw = (span_bot - (n_bot - 1) * gap_b) / n_bot
    bot_y = y + 0.03
    bot_c = []
    for i in range(n_bot):
        bx = x0_bot + i * (bw + gap_b)
        ax.add_patch(FancyBboxPatch((bx, bot_y), bw, 0.10, boxstyle="round,pad=0,rounding_size=0.02",
                                    fc=ac if is_conv else "#D7DCE4",
                                    ec="none" if is_conv else "#8F9BAD",
                                    lw=0.45, alpha=0.88, zorder=7))
        bot_c.append(bx + bw / 2)

    trap = [(x0_top, top_y - 0.03), (x0_top + span_top, top_y - 0.03),
            (x0_bot + span_bot, bot_y + 0.13), (x0_bot, bot_y + 0.13)]
    ax.add_patch(Polygon(trap, closed=True, fc=tn, ec="none" if _STATE["mode"] == "sketch" else ac, lw=1.05, zorder=5.8))
    if _STATE["mode"] == "sketch":
        for i in range(4):
            p0, p1 = trap[i], trap[(i + 1) % 4]
            sketch_line(ax, p0[0], p0[1], p1[0], p1[1], color=ac, lw=1.05, amp=0.006, zorder=6.5)
    for i, tc in enumerate(top_c):
        bc = bot_c[min(n_bot - 1, int(i * n_bot / n_top))]
        ax.plot([tc, bc], [top_y - 0.03, bot_y + 0.13], color=ac, lw=0.55, alpha=0.35, zorder=6.2)


def draw_horizontal_bottleneck(ax, x, y, w, h, n_in=6, n_out=3, accent=None, tint=None,
                               taper_ratio=0.38, direction="converge"):
    """Flow-aligned HORIZONTAL left-to-right bottleneck/expander (crisp default taper_ratio=0.38)."""
    pal = _STATE["palette"]
    ac = accent or pal["a2"]
    tn = tint or pal["a2_tint"]
    is_conv = (direction == "converge")
    n_l, n_r = (n_in, n_out) if is_conv else (n_out, n_in)
    span_l = (h - 0.10) if is_conv else (h * taper_ratio)
    span_r = (h * taper_ratio) if is_conv else (h - 0.10)
    y0_l = y + (h - span_l) / 2
    y0_r = y + (h - span_r) / 2

    gap_l = 0.028
    lh = (span_l - (n_l - 1) * gap_l) / n_l
    lx = x + 0.02
    left_c = []
    for i in range(n_l):
        ly = y0_l + i * (lh + gap_l)
        ax.add_patch(Rectangle((lx, ly), 0.09, lh,
                               fc="#D7DCE4" if is_conv else ac,
                               ec="#8F9BAD" if is_conv else "none",
                               lw=0.45, alpha=0.90, zorder=7))
        left_c.append(ly + lh / 2)

    gap_r = 0.035
    rh = (span_r - (n_r - 1) * gap_r) / n_r
    rx = x + w - 0.11
    right_c = []
    for i in range(n_r):
        ry = y0_r + i * (rh + gap_r)
        ax.add_patch(FancyBboxPatch((rx, ry), 0.09, rh, boxstyle="round,pad=0,rounding_size=0.02",
                                    fc=ac if is_conv else "#D7DCE4",
                                    ec="none" if is_conv else "#8F9BAD",
                                    lw=0.45, alpha=0.88, zorder=7))
        right_c.append(ry + rh / 2)

    trap = [(lx + 0.13, y0_l + span_l), (rx - 0.03, y0_r + span_r),
            (rx - 0.03, y0_r), (lx + 0.13, y0_l)]
    ax.add_patch(Polygon(trap, closed=True, fc=tn, ec="none" if _STATE["mode"] == "sketch" else ac, lw=1.05, zorder=5.8))
    if _STATE["mode"] == "sketch":
        for i in range(4):
            p0, p1 = trap[i], trap[(i + 1) % 4]
            sketch_line(ax, p0[0], p0[1], p1[0], p1[1], color=ac, lw=1.05, amp=0.006, zorder=6.5)
    for i, lc in enumerate(left_c):
        rc = right_c[min(n_r - 1, int(i * n_r / n_l))]
        ax.plot([lx + 0.13, rx - 0.03], [lc, rc], color=ac, lw=0.55, alpha=0.35, zorder=6.2)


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
