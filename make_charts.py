from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from control import simulate
from vanes import altitude_for, height_lost_per_day, torque_per_degree

IMAGES = Path(__file__).resolve().parent / "images"
INK, BLUE, COPPER, GREY, SOFT, GRID = "#1B2530", "#1B5E9B", "#C4561B", "#8A949D", "#5B6670", "#E3E7EA"
plt.rcParams.update({"font.family": ["Fira Sans", "DejaVu Sans"], "font.size": 11, "text.color": INK, "axes.labelcolor": INK, "axes.edgecolor": GREY,
                     "xtick.color": INK, "ytick.color": INK, "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.8, "axes.axisbelow": True})


def save(fig, name):
    fig.savefig(IMAGES / name, dpi=170, facecolor="white")
    plt.close(fig)


def height():
    h = np.linspace(180, 450, 120)
    fig, (left, right) = plt.subplots(1, 2, figsize=(10, 4.2), layout="constrained")
    left.semilogy(h, [1e6 * torque_per_degree(x) for x in h], color=BLUE, lw=2.2)
    left.axhline(0.11, color=GREY, lw=1.2, ls=(0, (5, 3)))
    left.plot([altitude_for(0.11e-6)], [0.11], "o", color=COPPER, ms=9)
    left.text(240, 0.125, "value of the first model, true at 204 km", color=SOFT)
    left.plot([300], [1e6 * torque_per_degree(300)], "o", color=BLUE, ms=8)
    left.text(306, 0.0102, "300 km: 13 times less")
    left.set_ylabel("Torque of one vane per degree (µN m)")
    right.semilogy(h, [height_lost_per_day(x) for x in h], color=COPPER, lw=2.2)
    right.plot([204, 300], [height_lost_per_day(204), height_lost_per_day(300)], "o", color=COPPER, ms=8)
    right.text(214, 4700, "204 km: 4.4 km per day")
    right.text(307, 420, "300 km: 380 m per day")
    right.set_ylabel("Height lost per day (m)")
    for ax in (left, right):
        ax.set_xlabel("Altitude (km)")
        ax.set_xlim(180, 450)
        ax.grid(axis="y", color=GRID, lw=0.8)
        ax.minorticks_off()
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:g}"))
    save(fig, "altitude.png")


def response():
    fig, (top, low) = plt.subplots(2, 1, figsize=(8.5, 5.6), sharex=True, layout="constrained")
    for name, h, color, at, dy in (("204 km", 204, GREY, 1.2, 4.0), ("300 km", 300, BLUE, 10.6, 5.4), ("400 km", 400, COPPER, 17.2, 9.0)):
        r = simulate(torque_per_degree(h), duration=5400)
        t = r["time"] / 60
        top.plot(t, r["angle"], color=color, lw=2.2)
        low.plot(t, r["vane"], color=color, lw=2.2)
        top.text(at, dy, name, color=INK)
    top.axhspan(-0.5, 0.5, color=GREY, alpha=0.2, lw=0)
    top.text(89, 0.9, "goal: within half a degree", ha="right", color=SOFT)
    top.set_ylabel("Pointing error (deg)")
    low.set_ylabel("Vane angle (deg)")
    low.set_xlabel("Time (min)")
    low.set_xlim(0, 90)
    for ax in (top, low):
        ax.grid(axis="y", color=GRID, lw=0.8)
    save(fig, "response.png")


if __name__ == "__main__":
    height()
    response()
