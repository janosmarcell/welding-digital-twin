"""Shared plot style for the data-descriptor figures (matplotlib only)."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

W2 = 7.2                      # double-column width [inch]
INK, INK2, MUTED, GRID = "#1b1b1b", "#444444", "#8a8a8a", "#dcdcd8"
C1, C2, C3 = "#2f6f9f", "#d0582a", "#5a9a5a"
SEQ = ["#dbe8f3", "#b6d0e6", "#86b0d4", "#558ebf", "#2f6f9f"]
SPEEDS = [30, 40, 50, 60, 70]

__all__ = ["plt", "W2", "INK", "INK2", "MUTED", "GRID", "C1", "C2", "C3", "SEQ", "SPEEDS", "setup", "save", "panel"]


def setup():
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 7, "axes.titlesize": 8, "axes.labelsize": 7,
        "xtick.labelsize": 6.5, "ytick.labelsize": 6.5, "legend.fontsize": 6.5, "legend.frameon": False,
        "axes.edgecolor": INK2, "axes.linewidth": 0.6, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.5,
        "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 300, "figure.dpi": 100,
        "pdf.fonttype": 42})


def panel(ax, letter, dx=-34):
    ax.annotate(letter, (0, 1), xycoords="axes fraction", xytext=(dx, 6), textcoords="offset points",
                ha="left", va="bottom", fontsize=9, fontweight="bold", color=INK)


def save(fig, out, name):
    fig.savefig(os.path.join(out, name + ".pdf"), bbox_inches="tight")
    fig.savefig(os.path.join(out, name + ".png"), bbox_inches="tight", dpi=300)
    plt.close(fig)
