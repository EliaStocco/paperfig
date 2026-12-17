"""paperfig: Matplotlib helpers for publication figures.

Page formats (presets), style loading, axis limits, legends placed outside the
axes, contour lines, and a colour-vision-deficiency check for colour choices.

Each project calls setup() once, with a preset and its own style file:

    import paperfig
    paperfig.setup("a4-150mm", style="plotting/project.mplstyle")
    fig, ax = plt.subplots(figsize=(paperfig.COLUMN_WIDTH, 2.4))

Draw figures at these widths and include them at natural size (no width=
scaling in LaTeX), so the font sizes of the style are the printed sizes.
See templates/ for a project file to start from.
"""
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb
from matplotlib.legend import Legend
from matplotlib import transforms

from .presets import PRESETS

__version__ = "0.2.0"

# Base style shipped with the package (fonts are left to the project style).
BASE_STYLE = Path(__file__).resolve().parent / "base.mplstyle"

# Page sizes in inches, set by setup(). None until then.
TEXT_WIDTH = None
COLUMN_WIDTH = None
MAX_HEIGHT = None

# Minimum sizes at final size.
MIN_FONT_SIZE = 8.0   # points
MIN_LINE_WIDTH = 0.5  # points


def setup(preset, style=None, autolayout=True, **sizes):
    """Select a page format and load the styles.

    preset:  name of a page format in paperfig.presets.PRESETS
    style:   path of a project .mplstyle file, loaded after the base style
             (fonts matching the LaTeX document, sizes, colours)
    sizes:   text_width, column_width, max_height (inches) to override the preset

    Sets paperfig.TEXT_WIDTH, COLUMN_WIDTH and MAX_HEIGHT, and returns them as
    a dict. Pass autolayout=False for figures whose axes are placed by hand.
    """
    global TEXT_WIDTH, COLUMN_WIDTH, MAX_HEIGHT
    if preset not in PRESETS:
        raise ValueError(f"unknown preset {preset!r}; choose from {sorted(PRESETS)}")
    unknown = set(sizes) - {"text_width", "column_width", "max_height"}
    if unknown:
        raise TypeError(f"unknown size arguments: {sorted(unknown)}")
    page = {**PRESETS[preset], **sizes}
    TEXT_WIDTH, COLUMN_WIDTH, MAX_HEIGHT = (
        page["text_width"], page["column_width"], page["max_height"])

    plt.style.use(BASE_STYLE)
    if style is not None:
        plt.style.use(Path(style))
    plt.rcParams["figure.figsize"] = (TEXT_WIDTH, plt.rcParams["figure.figsize"][1])
    plt.rcParams["figure.autolayout"] = autolayout
    return page


def common_limits(*limits):
    """Smallest interval (lo, hi) that contains every (lo, hi) pair given.

    Use it to give several axes, or the x and y axes of one plot, the same range.
    """
    lows, highs = zip(*limits)
    return min(lows), max(highs)


def symmetric_limits(*limits):
    """Interval (-m, m), symmetric about zero, that contains every (lo, hi)
    pair given; m is the largest absolute value among all the limits."""
    m = max(abs(v) for lim in limits for v in lim)
    return -m, m


def _frame_like_axes(leg, ax):
    """Give a legend frame the line width of the axes frame (spines)."""
    leg.get_frame().set_linewidth(ax.spines["left"].get_linewidth())


def legend_outside(ax, pad=4.0, **kwargs):
    """Legend to the right of the axes, outside the plotting area, with its
    upper edge aligned with the top edge of the axes. `pad` is the horizontal
    gap to the axes in points. The frame has the axes' line width."""
    offset = transforms.offset_copy(ax.transAxes, fig=ax.figure, x=pad, y=0, units="points")
    leg = ax.legend(loc="upper left", bbox_to_anchor=(1.0, 1.0), bbox_transform=offset,
                    borderaxespad=0.0, **kwargs)
    _frame_like_axes(leg, ax)
    return leg


def legends_outside(ax, groups, pad=4.0):
    """Several legends stacked to the right of the axes, outside the plotting area.

    - The first legend's upper edge is aligned with the top edge of the axes.
    - All legends have the same width (that of the widest one).
    - The gap between the axes and the legends and the vertical gap between
      consecutive legends are both `pad` points.
    - The legend frames have the line width of the axes frame.

    `groups` is a list of (handles, labels, kwargs) triples, one per legend.
    Call it last, just before saving: it fixes the layout (tight layout, then
    the axes are narrowed until the legends fit inside the figure) and turns
    off the automatic layout of the figure.
    """
    fig = ax.figure
    fig.set_layout_engine("none")
    pad_px = pad / 72 * fig.dpi

    # Natural width of each legend, to make them all as wide as the widest.
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    widths = []
    for handles, labels, kwargs in groups:
        probe = Legend(ax, handles, labels, **kwargs)
        probe.set_figure(fig)
        widths.append(probe.get_window_extent(renderer).width)
    width_px = max(widths)

    legends = []
    for handles, labels, kwargs in groups:
        # mode="expand" stretches the legend to the width of its anchor box.
        leg = Legend(ax, handles, labels, loc="upper left", mode="expand",
                     bbox_to_anchor=(0, 0, 1, 0), borderaxespad=0.0, **kwargs)
        _frame_like_axes(leg, ax)
        ax.add_artist(leg)
        legends.append(leg)

    def place():
        # Anchors in axes coordinates, computed from sizes measured in pixels,
        # so the layout survives saving at another dpi.
        fig.canvas.draw()
        box = ax.get_window_extent()
        x0 = 1.0 + pad_px / box.width
        width = width_px / box.width
        top = 1.0
        for leg in legends:
            leg.set_bbox_to_anchor((x0, top, width, 0.0), transform=ax.transAxes)
            fig.canvas.draw()
            top = (leg.get_window_extent().y0 - pad_px - box.y0) / box.height

    # tight_layout ignores legends added with add_artist, so make room for
    # them by moving the right edge of the axes, repeated until it settles.
    fig.tight_layout()
    fig.set_layout_engine("none")  # tight_layout() re-enables the tight engine
    margin = 2.0 / 72 * fig.dpi / fig.bbox.width  # 2 pt from the figure edge
    for _ in range(5):
        place()
        x1 = max(leg.get_window_extent().x1 for leg in legends) / fig.bbox.width
        fig.subplots_adjust(right=fig.subplotpars.right - (x1 - (1.0 - margin)))
    place()
    return legends


LEVEL_COLOUR = "0.25"  # level curves: dark grey, thinner than black boundaries
LEVEL_WIDTH = MIN_LINE_WIDTH


def level_curves(ax, x, y, z, levels, colorbar=None, labels=True, zorder=1):
    """Level curves (contour lines) of the grid z[y, x] on `ax`, in dark grey at
    the minimum line width, solid for every sign. NaN entries are masked.

    If `colorbar` is given, the levels are also marked on it. If `labels`, each
    curve carries its value inline at the minimum font size.
    """
    cs = ax.contour(x, y, np.ma.masked_invalid(z), levels=levels,
                    colors=LEVEL_COLOUR, linewidths=LEVEL_WIDTH,
                    linestyles="solid", zorder=zorder)
    if labels:
        ax.clabel(cs, fmt="%g", fontsize=MIN_FONT_SIZE, inline=True, inline_spacing=2)
    if colorbar is not None:
        colorbar.add_lines(cs)
    return cs


# Colour-vision-deficiency simulation matrices of Machado, Oliveira and
# Fernandes (2009), severity 1, acting on linear RGB.
_CVD = {
    "normal": np.eye(3),
    "protan": np.array([[0.152286, 1.052583, -0.204868],
                        [0.114503, 0.786281, 0.099216],
                        [-0.003882, -0.048116, 1.051998]]),
    "deutan": np.array([[0.367322, 0.860646, -0.227968],
                        [0.280085, 0.672501, 0.047413],
                        [-0.011820, 0.042940, 0.968881]]),
    "tritan": np.array([[1.255528, -0.076749, -0.178779],
                        [-0.078411, 0.930809, 0.147602],
                        [0.004733, 0.691367, 0.303900]]),
}
# Linear sRGB -> LMS and LMS^(1/3) -> OKLab (Ottosson 2020).
_LMS = np.array([[0.4122214708, 0.5363325363, 0.0514459929],
                 [0.2119034982, 0.6806995451, 0.1073969566],
                 [0.0883024619, 0.2817188376, 0.6299787005]])
_LAB = np.array([[0.2104542553, 0.7936177850, -0.0040720468],
                 [1.9779984951, -2.4285922050, 0.4505937099],
                 [0.0259040371, 0.7827717662, -0.8086757660]])


def _oklab(colour, mode):
    c = np.asarray(to_rgb(colour) if isinstance(colour, str) else colour, dtype=float)
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    lin = np.clip(_CVD[mode] @ lin, 0.0, 1.0)
    return _LAB @ np.cbrt(_LMS @ lin)


def cvd_delta_e(colour1, colour2):
    """Smallest colour difference (OKLab distance x 100) between two colours
    over normal vision and simulated protanopia, deuteranopia and tritanopia.

    Colours are Matplotlib colour strings or RGB triples in [0, 1].
    As a rule of thumb, values >= 13 are clearly distinguishable.
    """
    return min(100 * np.linalg.norm(_oklab(colour1, m) - _oklab(colour2, m)) for m in _CVD)
