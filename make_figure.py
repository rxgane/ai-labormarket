"""Figure 1 for the policy brief: flip timeline by task archetype."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rows = [  # (label, flip_year, ratio_today, status)
    ("Routine support reply",       2023.4, "6.8x cheaper",  "past"),
    ("First-draft copy / post",     2024.1, "5.3x cheaper",  "past"),
    ("Junior coding task",          2024.7, "3.8x cheaper",  "past"),
    ("Average knowledge task",      2025.2, "2.7x cheaper",  "past"),
    ("Contract first-pass review",  2025.6, "1.8x cheaper",  "past"),
    ("Expert analysis memo",        2026.4, "break-even now", "now"),
    ("Novel judgment / research",   2028.0, "AI 2.5x dearer", "future"),
]
COLORS = {"past": "#0F6E56", "now": "#EF9F27", "future": "#D85A30"}
TODAY = 2026.45

fig, ax = plt.subplots(figsize=(6.8, 3.4), dpi=200)
ys = range(len(rows) - 1, -1, -1)
for (label, fy, note, status), y in zip(rows, ys):
    ax.hlines(y, 2022.8, 2030, color="#DDDDDD", lw=0.8, zorder=1)
    ax.scatter([fy], [y], s=70, color=COLORS[status], zorder=3)
    ax.text(2030.15, y, note, va="center", fontsize=8, color="#444444")
ax.axvline(TODAY, color="#888888", ls="--", lw=1)
ax.text(TODAY, len(rows) - 0.35, " today", fontsize=8.5, color="#555555")
ax.axvspan(2022.8, TODAY, color="#0F6E56", alpha=0.05)
ax.set_yticks(list(ys))
ax.set_yticklabels([r[0] for r in rows], fontsize=9)
ax.set_xlim(2022.8, 2030)
ax.set_ylim(-0.6, len(rows) - 0.2)
ax.set_xticks(range(2023, 2031))
ax.tick_params(axis="x", labelsize=8.5)
for s in ["top", "right", "left"]:
    ax.spines[s].set_visible(False)
ax.set_title("When AI with full human review becomes cheaper than doing the task by hand",
             fontsize=10, loc="left", pad=10)
fig.tight_layout()
fig.savefig("figure1_flip_timeline.png", bbox_inches="tight", facecolor="white")
print("saved figure1_flip_timeline.png")
