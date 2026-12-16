"""Show each country's vertical distance from the fitted score trend."""

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

INK, MUTED = "#102e48", "#506981"
ABOVE, BELOW = "#008878", "#e34b19"
# Label displacements in design pixels, positive down.
OFFSETS = {
    "Argentina": (0, -20), "Australia": (-12, -5), "Brazil": (-13, 0),
    "Canada": (-12, -5), "China": (-13, 8), "France": (0, -36),
    "Germany": (12, 5), "India": (13, -8), "Indonesia": (0, -20),
    "Italy": (0, -19), "Japan": (0, -19), "Mexico": (0, 20),
    "Russia": (0, 20), "Saudi Arabia": (12, 0), "South Africa": (-13, 0),
    "South Korea": (-13, 7), "Turkey": (0, 21), "U.K.": (13, 1),
}


def save_figure(scores, path, factor_correlation):
    # Fit the displayed scores separately from the latent correlation in the header.
    slope, intercept = np.polyfit(*scores.to_numpy().T, 1)
    fig = plt.figure(figsize=(8, 8.29), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 800), ylim=(829, 0))
    ax.axis("off")

    def text(x, y, label, size, color=INK, bold=False, align="left"):
        ax.text(x, y, label, va="center", ha=align, fontsize=size * .72,
                color=color, weight="bold" if bold else "normal", zorder=5)

    def line(x, y, end_x, end_y, color, width=1, **kwargs):
        ax.plot([x, end_x], [y, end_y], color=color, lw=width * .72,
                solid_capstyle="butt", **kwargs)

    def horizontal(x):
        return 423 + 174 * x

    def vertical(y):
        return 382 - 158 * y

    text(28, 34, "How Americans rate G20 countries’ cultures", 24, bold=True)
    text(28, 69, "Food, music and athletes   ·   The dotted line shows the trend across 18 countries.", 15, MUTED)
    text(28, 105, "Favorability ↑", 16, bold=True)
    text(772, 105, f"Factor correlation   {factor_correlation:+.2f}", 15, INK, True, "right")
    text(423, 763, "Familiarity →", 16, INK, True, "center")
    line(28, 786, 772, 786, "#d7e0e8")
    text(28, 808, "Pew Research Center  ·  U.S. adults, September 2026", 12, MUTED)
    text(772, 808, "stanichor.net · Dec 2026", 12, MUTED, True, "right")

    for tick in np.arange(-2, 2, .5):
        color = "#a9bac9" if tick == 0 else "#e3eaf0"
        label = f"{tick:g}".replace("-", "−")
        line(84, vertical(tick), 762, vertical(tick), color)
        text(70, vertical(tick), label, 13, MUTED, align="right")
        if tick > -2:
            line(horizontal(tick), 129, horizontal(tick), 723, color)
            text(horizontal(tick), 741, label, 13, MUTED, align="center")

    left, right = -1.82, 1.84
    line(horizontal(left), vertical(slope * left + intercept),
         horizontal(right), vertical(slope * right + intercept),
         "#70889f", 2.3, ls=(0, (1.4, 2.4)))
    for country, familiarity, favorability in scores.itertuples():
        predicted = slope * familiarity + intercept
        gap = favorability - predicted
        color = ABOVE if gap > 0 else BELOW
        x, y = horizontal(familiarity), vertical(favorability)
        line(x, y, x, vertical(predicted), color, 2, alpha=.62)
        if country == "France":
            line(x, y - 7, x, y - 24, MUTED)
        ax.add_patch(plt.Circle((x, y), 5.4, color=color, lw=0, zorder=4))
        dx, dy = OFFSETS[country]
        align = "center" if dx == 0 else "right" if dx < 0 else "left"
        text(x + dx, y + dy, country, 15, INK, abs(gap) > .6, align)

    fig.savefig(path, dpi=300, facecolor="white")
    plt.close(fig)
