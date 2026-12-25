"""Shared work: matplotlib charts (used by the CLI and by the GUI).

Owner: SHARED (Member 3 leads)
"""
from typing import Dict, List

from matplotlib.figure import Figure

from .replacement import ReplacementResult

COLORS = {"FIFO": "#d9534f", "LRU": "#0275d8", "Optimal": "#5cb85c", "Clock": "#f0ad4e",
          "LFU": "#8e44ad", "Random": "#7f8c8d"}


def faults_bar(fig: Figure, results: Dict[str, ReplacementResult]) -> None:
    ax = fig.add_subplot(111)
    names = list(results)
    vals = [results[n].faults for n in names]
    bars = ax.bar(names, vals, color=[COLORS.get(n, "gray") for n in names])
    ax.bar_label(bars)
    ax.set_ylabel("Page faults")
    ax.set_title("Page faults by algorithm")


def faults_vs_frames_plot(fig: Figure, table: Dict[str, List[int]]) -> None:
    ax = fig.add_subplot(111)
    for name, vals in table.items():
        xs = range(1, len(vals) + 1)
        ax.plot(xs, vals, marker="o", label=name, color=COLORS.get(name))
    ax.set_xlabel("Number of frames")
    ax.set_ylabel("Page faults")
    ax.set_title("Page faults vs frames (a rise = Belady's anomaly)")
    ax.set_xticks(range(1, len(next(iter(table.values()))) + 1))
    ax.legend()
    ax.grid(alpha=0.3)


def frame_grid(fig: Figure, result: ReplacementResult) -> None:
    """Visual frame table: columns are references, rows are frames.
    Faults are shaded red, hits green."""
    ax = fig.add_subplot(111)
    n_frames = len(result.steps[0].frames)
    ax.set_xlim(0, len(result.steps))
    ax.set_ylim(0, n_frames + 1)
    for t, s in enumerate(result.steps):
        ax.text(t + 0.5, n_frames + 0.5, str(s.ref), ha="center", va="center",
                fontweight="bold")
        color = "#f2b8b5" if s.fault else "#c9e7c9"
        for i, p in enumerate(s.frames):
            y = n_frames - 1 - i
            ax.add_patch(__import__("matplotlib.patches", fromlist=["Rectangle"])
                         .Rectangle((t, y), 1, 1, facecolor=color, edgecolor="white"))
            ax.text(t + 0.5, y + 0.5, "" if p is None else str(p),
                    ha="center", va="center", fontsize=8)
    ax.set_yticks([n_frames - 1 - i + 0.5 for i in range(n_frames)])
    ax.set_yticklabels([f"Frame {i+1}" for i in range(n_frames)])
    ax.set_xticks([])
    ax.set_title(f"{result.name}: {result.faults} faults (red = fault, green = hit)")
