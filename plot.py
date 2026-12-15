"""Plot each country's scores from the joint CFA."""

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import patheffects
from matplotlib.ticker import MultipleLocator

LABEL_OFFSETS = {
    "Argentina": (7, 0),
    "Australia": (-7, 0),
    "China": (0, -7),
    "France": (7, 0),
    "Germany": (7, -5),
    "Italy": (7, 0),
    "Saudi Arabia": (7, 0),
    "South Africa": (0, -7),
    "South Korea": (7, 0),
    "U.K.": (7, 0),
    "Turkey": (0, -7),
}


def save_figure(scores: pd.DataFrame, path):
    ink = "#243242"
    muted = "#617080"
    x_label, y_label = scores.columns
    fig, ax = plt.subplots(figsize=(7.7, 8.0), layout=None)
    left = 0.118
    fig.subplots_adjust(left=left, right=0.96, bottom=0.119, top=0.885)
    title_y, subtitle_y, source_y = 0.968, 0.922, 0.028
    x_labelpad, y_labelpad = 11, 12
    fig.text(
        left, title_y, "How Americans rate G20 countries",
        fontsize=22, fontweight="bold", color=ink, va="top",
    )
    fig.text(
        left, subtitle_y,
        "Food, music and athletes · Bartlett scores from a two-factor CFA",
        fontsize=10.5, color=muted, va="top",
    )
    fig.text(
        left, source_y, "Pew Research Center · U.S. adults surveyed Sept. 14–20, 2026",
        fontsize=8.5, color=muted,
    )

    ax.set(xlim=(-1.95, 1.95), ylim=(-2.25, 1.65))
    ax.set_aspect("equal", adjustable="box", anchor="W")
    fig.text(ax.get_position().x1, source_y, "Stanichor", fontsize=8.5, color=muted, ha="right")
    ax.spines[:].set_visible(False)
    for axis in (ax.xaxis, ax.yaxis):
        axis.set_major_locator(MultipleLocator(0.5))
    ax.tick_params(length=0, pad=6, labelsize=9, colors=muted)
    ax.set_axisbelow(True)
    ax.grid(color="#e0e6ec", linewidth=0.7)
    ax.axhline(0, color="#9daab6", linewidth=1.05, zorder=2)
    ax.axvline(0, color="#9daab6", linewidth=1.05, zorder=2)
    ax.set_xlabel(x_label, fontsize=12, labelpad=x_labelpad, color="#325d7b")
    ax.set_ylabel(y_label, fontsize=12, labelpad=y_labelpad, color="#a04c34")

    x = scores[x_label].to_numpy()
    y = scores[y_label].to_numpy()
    slope, intercept = np.polyfit(x, y, 1)
    observed_range = np.array([x.min(), x.max()])
    span = (observed_range + ax.get_xlim()) / 2
    ax.plot(
        span, slope * span + intercept, color="#8c99a5", linestyle=(0, (0.7, 2.6)),
        linewidth=1.25, dash_capstyle="round", zorder=2.5,
    )
    ax.scatter(
        x, y, s=30,
        color="#5684a1", edgecolors="#27465a", linewidths=0.7, zorder=3,
    )
    for country, x, y in scores.itertuples():
        dx, dy = LABEL_OFFSETS.get(country, (0, 7))
        horizontal = "right" if dx < 0 else "left" if dx > 0 else "center"
        vertical = "top" if dy < 0 else "bottom" if dy > 0 else "center"
        ax.annotate(
            country, (x, y), xytext=(dx, dy), textcoords="offset points",
            ha=horizontal, va=vertical,
            color=ink, fontsize=10, zorder=4,
            path_effects=[patheffects.withStroke(linewidth=2.6, foreground="white")],
        )
    fig.savefig(path, dpi=240, facecolor="white")
    plt.close(fig)
