"""1:1 bending template for the wire bail -> bail_template.pdf (+ .png).

    python3 make_bail_template.py

Print the PDF at 100% (no 'fit to page') on US letter and verify with the
100mm scale bar; bend the wire on top of the drawing. The bail is FLAT —
every bend is in one plane. Path matches make_hanging_preview.py.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

PAGE_W, PAGE_H = 215.9, 279.4          # US letter, mm
X0, Y0 = PAGE_W / 2, 45.0              # page position of (s=0, z=143)

HALF = [(13.0, 143.0), (13.0, 150.2), (19.0, 150.2), (35.0, 272.0)]
PATH = HALF + [(-s, z) for s, z in reversed(HALF)]
px = [X0 + s for s, z in PATH]
py = [Y0 + (z - 143.0) for s, z in PATH]

fig = plt.figure(figsize=(8.5, 11))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, PAGE_W)
ax.set_ylim(0, PAGE_H)
ax.set_aspect("equal")
ax.axis("off")

# wire outline (O2) + centerline
ax.plot(px, py, lw=5.7, color="0.82", solid_capstyle="round",
        solid_joinstyle="round", zorder=1)
ax.plot(px, py, lw=1.0, color="black", zorder=2)
for x, y in zip(px[1:-1], py[1:-1]):
    ax.plot([x], [y], "o", ms=4, mfc="white", mec="red", zorder=3)

# tab positions (ghost) — where the tips drop in
for sgn in (+1, -1):
    ax.add_patch(plt.Rectangle((X0 + sgn * 13 - 3, Y0 + 1.0), 6, 5,
                               fill=False, ls=":", ec="0.5"))
    ax.annotate("tab hole", (X0 + sgn * 13, Y0 - 1), ha="center",
                va="top", fontsize=7, color="0.4")

# clip positions on the apex run (ghost)
for sgn in (+1, -1):
    ax.add_patch(plt.Rectangle((X0 + sgn * 26 - 4, Y0 + 126.0), 8, 6,
                               fill=False, ls=":", ec="0.5"))
ax.annotate("rail clips ride here (thread on before 2nd corner!)",
            (X0, Y0 + 135.5), ha="center", fontsize=7, color="0.4")

# dimensions
def dim(x1, y1, x2, y2, text, off=(0, 0)):
    ax.annotate("", (x1, y1), (x2, y2),
                arrowprops=dict(arrowstyle="<->", lw=0.7, color="blue"))
    ax.annotate(text, ((x1 + x2) / 2 + off[0], (y1 + y2) / 2 + off[1]),
                ha="center", fontsize=7, color="blue")

dim(X0 - 35, Y0 + 133, X0 + 35, Y0 + 133, "apex run 70.0")
dim(X0 - 45, Y0, X0 - 45, Y0 + 129, "height 129.0", off=(-6, 0))
dim(X0 + 13, Y0 - 6, X0 + 19, Y0 - 6, "6.0", off=(6, 0))
ax.annotate("riser 122.9 (straight)", (X0 + 30, Y0 + 62), fontsize=7,
            color="blue", rotation=82.5, ha="center", va="center")
ax.annotate("tip 7.2, points DOWN", (X0 - 13.5, Y0 + 3.5), fontsize=7,
            color="blue", ha="right")

# scale bar
ax.plot([X0 - 50, X0 + 50], [22, 22], lw=2, color="black")
for t in (X0 - 50, X0, X0 + 50):
    ax.plot([t, t], [20.5, 23.5], lw=2, color="black")
ax.annotate("100 mm — measure this after printing (print at 100%, not fit-to-page)",
            (X0, 15), ha="center", fontsize=8)

ax.annotate("Chrysler feeder — wire bail bending template (1:1)",
            (X0, PAGE_H - 14), ha="center", fontsize=12, weight="bold")
steps = (
    "Wire: 1.6-2.2 mm stiff wire (coat hanger / stainless rod), cut ~370 mm.\n"
    "All bends lie in ONE plane — bend on top of this drawing and match it.\n"
    "Bend schedule, measured along the wire from its CENTER, both directions:\n"
    "   35.0 mm : apex corner, ~98 deg      157.9 mm : leg-to-run, ~98 deg\n"
    "  163.9 mm : tip, 90 deg down          trim tips to 7 mm (cut ~171 from center)\n"
    "Order: mark center; bend ONE apex corner; thread BOTH rail clips onto the\n"
    "wire (their holes are closed); bend the second corner; then runs and tips.\n"
    "Install: drop the tips into the tab holes under the band — the horizontal\n"
    "runs rest ON the tab tops. Snap clips onto the rail, mouths toward deck."
)
ax.annotate(steps, (X0, PAGE_H - 24), ha="center", va="top", fontsize=7.5,
            family="monospace", linespacing=1.5)

fig.savefig("bail_template.pdf")
fig.savefig("bail_template.png", dpi=150)
print("bail_template.pdf / .png written")
