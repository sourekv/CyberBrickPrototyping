"""Preview of the receiver board concepts: section of three variants (today's solid board, a thin plate
on a frame with the cables below it, a thin plate with a rim and the cables on top). Only for the
decision, sizes approximate. Output: previews/board_concepts.png"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).resolve().parent.parent / "previews" / "board_concepts.png"
BOARD, PART, CABLE = "#f2c94c", "#adb5bd", "#e8590c"


def rect(ax, x0, z0, x1, z1, col, **kw):
    ax.fill([x0, x1, x1, x0], [z0, z0, z1, z1], color=col, lw=0, **kw)


def parts(ax, base):
    """Receiver on posts, battery between low walls, servo in its block; base = top of the plate."""
    # receiver: posts and the PCB with the core below
    for x in (8, 32):
        rect(ax, x - 2.5, base, x + 2.5, base + 11, BOARD)
    rect(ax, 5, base + 11, 35, base + 12.6, PART)
    rect(ax, 12, base + 1.5, 28, base + 11, PART, alpha=0.7)
    ax.text(20, base + 14, "receiver", ha="center", fontsize=8)
    # battery between two low walls
    rect(ax, 50, base, 52, base + 7, BOARD)
    rect(ax, 82, base, 84, base + 7, BOARD)
    ax.add_patch(plt.Rectangle((52.5, base), 29, 16, color=PART, lw=0))
    ax.text(67, base + 18, "battery", ha="center", fontsize=8)
    # servo block
    rect(ax, 98, base, 101, base + 17, BOARD)
    rect(ax, 124, base, 127, base + 17, BOARD)
    rect(ax, 101.5, base + 0.5, 123.5, base + 17, PART)
    rect(ax, 96, base + 17, 129, base + 19.3, PART)
    ax.text(112.5, base + 22, "servo", ha="center", fontsize=8)


fig, axs = plt.subplots(3, 1, figsize=(11, 11))

# A: today: full 10 mm board, beds cut into it
ax = axs[0]
rect(ax, 0, 0, 135, 10, BOARD)
rect(ax, 5, 3, 35, 10, "white")                    # cavity under the receiver
rect(ax, 52, 2.7, 82, 10, "white")                 # battery bed
for x in (8, 32):
    rect(ax, x - 2.5, 3, x + 2.5, 14.5, BOARD)
rect(ax, 5, 14.5, 35, 16.1, PART)
rect(ax, 12, 5, 28, 14.5, PART, alpha=0.7)
ax.add_patch(plt.Rectangle((52.5, 2.7), 29, 16, color=PART, lw=0))
rect(ax, 98, 10, 127, 18, BOARD)
rect(ax, 101.5, 1.7, 123.5, 18, PART)
rect(ax, 96, 18, 129, 20.3, PART)
ax.plot([35, 45, 50, 52], [12, 12, 12, 12], color=CABLE, lw=2)
ax.text(67, -4, "A) today: solid 10 mm board, beds sunk in; the cable only on the surface, it cannot get below",
        ha="center", fontsize=9)

# B: thin plate on a frame (skirt) below, cables through holes and under the plate
ax = axs[1]
plate, skirt = 3.0, 12.0
rect(ax, 0, skirt, 135, skirt + plate, BOARD)
rect(ax, 0, 0, 3, skirt, BOARD)
rect(ax, 132, 0, 135, skirt, BOARD)
for x0, x1 in ((40, 46), (88, 94)):                 # cable holes in the plate
    rect(ax, x0, skirt, x1, skirt + plate, "white")
parts(ax, skirt + plate)
ax.plot([30, 43, 43, 43, 91, 91, 112], [skirt + plate + 3, skirt + plate + 3, skirt + 2, 5, 5,
                                         skirt + plate + 1, skirt + plate + 1], color=CABLE, lw=2)
ax.text(67, 2, "cable under the plate", ha="center", fontsize=8, color=CABLE)
ax.text(67, -4, "B) thin plate on a frame (frame below): holes in the plate down, cables under the plate",
        ha="center", fontsize=9)

# C: thin plate with a rim on top, cables lie on the plate
ax = axs[2]
rect(ax, 0, 0, 135, plate, BOARD)
rect(ax, 0, plate, 3, plate + 8, BOARD)
rect(ax, 132, plate, 135, plate + 8, BOARD)
parts(ax, plate)
ax.plot([30, 40, 46, 88, 95, 112], [plate + 3, plate + 1, plate + 1, plate + 1, plate + 1, plate + 1],
        color=CABLE, lw=2)
ax.text(67, -4, "C) thin plate with a rim on top: cables lie on the plate between the holders", ha="center", fontsize=9)

for ax in axs:
    ax.set_aspect("equal")
    ax.set_xlim(-5, 140)
    ax.set_ylim(-7, 42)
    ax.axis("off")
fig.suptitle("Receiver board concepts, section (yellow = printed part, grey = CyberBrick parts, orange = cable)",
             fontsize=10)
fig.tight_layout()
fig.savefig(OUT, dpi=90)
print(OUT)
