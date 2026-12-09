"""Shared matplotlib style for the report's figures (same palette as the final slides).

Color carries meaning across every figure:
    blue   = signal (new events, recent reports, the model or method that finds the signal)
    amber  = paperwork (late filings, old events, copied text)
    red    = harm
    gray   = baseline or unknown (no event date, unclear, random search)
The headline of each figure is in its caption, so the charts carry no titles.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

FROZEN = Path(__file__).resolve().parent.parent / "frozen"

INK, SLATE, MUTED, GRID, AXIS = "#1B2430", "#5B6676", "#8A94A3", "#E3E7ED", "#C9D0D9"
BLUE, BLUE_LIGHT, AMBER, RED, GRAY = "#1F6FB2", "#64A8E8", "#D08A1E", "#C2412D", "#9AA5B4"
NAVY = "#13233A"

TIMING = [("recent", "Event within 90 days of receipt", BLUE),
          ("old", "Event more than 90 days earlier", AMBER),
          ("undated", "No event date", GRAY)]
CLASSES = [("new_events", "New events", BLUE), ("mixed", "Mixed", BLUE_LIGHT),
           ("batch_filing", "Batch filing", AMBER), ("unclear", "Unclear", GRAY)]

WIDTH = 6.5  # inches: the text width of the PDF, so figures print at 100%

plt.rcParams.update({
    "figure.dpi": 220, "savefig.dpi": 220, "figure.facecolor": "white", "savefig.facecolor": "white",
    "font.family": "sans-serif", "font.sans-serif": ["Liberation Sans", "Arial", "DejaVu Sans"], "font.size": 9.5,
    "axes.edgecolor": AXIS, "axes.linewidth": 0.8, "axes.labelcolor": SLATE, "axes.labelsize": 9.5,
    "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
    "axes.grid": True, "axes.grid.axis": "y", "grid.color": GRID, "grid.linewidth": 0.7, "axes.axisbelow": True,
    "xtick.color": SLATE, "ytick.color": SLATE, "xtick.labelsize": 9, "ytick.labelsize": 9,
    "xtick.major.size": 0, "ytick.major.size": 0, "xtick.major.pad": 5, "ytick.major.pad": 5,
    "legend.frameon": False, "legend.fontsize": 9, "legend.labelcolor": INK,
    "legend.handlelength": 0.9, "legend.handleheight": 0.9, "legend.columnspacing": 1.4, "legend.handletextpad": 0.5,
    "lines.solid_capstyle": "round", "lines.solid_joinstyle": "round",
})


def read(name: str, **kw) -> pd.DataFrame:
    return pd.read_csv(FROZEN / name, **kw)


def figure(h: float, w: float = WIDTH, left=0.62, bottom=0.42, right=0.18, top=0.42):
    """A figure with one plot area set in inches from each edge, so panels line up across figures."""
    fig = plt.figure(figsize=(w, h))
    ax = fig.add_axes([left / w, bottom / h, (w - left - right) / w, (h - bottom - top) / h])
    return fig, ax


def unit_label(fig, ax, text: str, dy: float = 0.1):
    """The y-axis unit, written horizontally above the axis instead of rotated beside it."""
    w, h = fig.get_size_inches()
    box = ax.get_position()
    fig.text(box.x0 - 0.5 / w, box.y1 + dy / h, text, ha="left", va="bottom", fontsize=9, color=SLATE)


def key(fig, items, x: float = 0.12, y_from_top: float = 0.08, ncol=None, fontsize=9, align: str = "left"):
    """A one-row legend at the top of the figure. Items are (label, color) for a filled mark or
    (label, color, "line") for a line. With align="right", x is the distance from the right edge."""
    w, h = fig.get_size_inches()
    handles = [Line2D([], [], color=it[1], lw=2, label=it[0]) if len(it) > 2 and it[2] == "line"
               else Patch(facecolor=it[1], edgecolor="none", label=it[0]) for it in items]
    anchor_x = x / w if align == "left" else 1 - x / w
    fig.legend(handles=handles, loc=f"upper {align}", bbox_to_anchor=(anchor_x, 1 - y_from_top / h),
               ncol=ncol or len(items), borderaxespad=0, fontsize=fontsize)


def flag_row(ax, months: list[str], flagged, y: float, label: str = "Flagged months"):
    """Short dark ticks at height y over each flagged month, with a small label above the first one."""
    idx = [i for i, m in enumerate(months) if m in set(flagged)]
    for i in idx:
        ax.plot([i - 0.42, i + 0.42], [y, y], color=INK, lw=2.4, solid_capstyle="butt", clip_on=False)
    if idx and label:
        ax.annotate(label, xy=(idx[0] - 0.42, y), xytext=(0, 4), textcoords="offset points", fontsize=8,
                    color=SLATE, ha="left", va="bottom")


def compact(v: float) -> str:
    if v == 0:
        return "0"
    if abs(v) >= 1e6:
        return f"{v / 1e6:g}M"
    if abs(v) >= 1e4:
        return f"{v / 1e3:g}K"
    return f"{v:,.0f}"


def month_axis(ax, months: list[str], every: int = 1, start_label: bool = True):
    """Year labels at each January (every `every` years); the axis spans the months as categories."""
    marks = [(i, m[:4]) for i, m in enumerate(months) if m.endswith("-01") and int(m[:4]) % every == 0]
    ax.set_xticks([i for i, _ in marks], [t for _, t in marks])
    ax.set_xlim(-0.8, len(months) - 0.2)


def stacked(ax, frame: pd.DataFrame, series, width: float = 0.8, gap: float = 0.4):
    """Stacked columns, one per row of `frame`, with a thin white gap between segments."""
    x = range(len(frame))
    bottom = pd.Series(0.0, index=frame.index)
    for col, _, color in series:
        ax.bar(x, frame[col], width=width, bottom=bottom, color=color, edgecolor="white", linewidth=gap)
        bottom = bottom + frame[col]
    return bottom


def full_months(df: pd.DataFrame, start: str, end: str, cols) -> pd.DataFrame:
    """Fill in months with no reports so the time axis has no holes."""
    months = pd.period_range(start, end, freq="M").strftime("%Y-%m")
    return df.set_index("month")[cols].reindex(months, fill_value=0).rename_axis("month").reset_index()
