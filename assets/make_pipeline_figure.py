"""Draws assets/pipeline.png - the overview figure of the repo (thesis PowerPoint palette).
Focus: the Skill-Extraction Engine. ESCO appears only as a baseline / reference taxonomy."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

TEAL, MINT, BLUE, LBLUE = "#156082", "#D7F6F3", "#4E91F0", "#DFEBFC"
PEACH, ORANGE, PURPLE, LPURPLE = "#FBE3D6", "#E97132", "#8E5CD9", "#EFE6FD"
GREY, LGREY, GREEN, LGREEN = "#7F7F7F", "#F2F2F2", "#4EA72E", "#E3F1DC"
plt.rcParams["font.family"] = ["Inter", "DejaVu Sans"]

fig = plt.figure(figsize=(12.4, 5.6)); ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, 12.4); ax.set_ylim(0, 5.6); ax.axis("off")


def box(x, y, title, sub, fill, edge, tc="#1F1F1F", sc="#4A4A4A", dashed=False, w=2.45, h=0.95, ts=11.5, lw=1.5):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.13",
                                fc=fill, ec=edge, lw=lw, ls=(0, (4, 3)) if dashed else "-", zorder=3))
    ax.text(x, y + 0.14, title, ha="center", va="center", fontsize=ts, fontweight="bold", color=tc, zorder=4)
    ax.text(x, y - 0.19, sub, ha="center", va="center", fontsize=8.6, color=sc, zorder=4)


def arrow(pts, color=TEAL, ls="-", lw=1.4):
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>" if i == len(pts) - 2 else "-", mutation_scale=13,
                                     color=color, lw=lw, ls=ls, shrinkA=0, shrinkB=0, zorder=2))


def label(x, y, t, c=GREY):
    ax.text(x, y, t, ha="center", va="center", fontsize=8.8, color=c, bbox=dict(fc="white", ec="none", pad=1.2), zorder=5)


DOT, DASH = (0, (1.5, 2.5)), (0, (5, 3))
ax.text(0.3, 5.3, "A Skill-Extraction Engine for job postings", fontsize=15, fontweight="bold", color=TEAL, va="center")
Y1, Y2 = 4.0, 2.2
box(1.55, Y1, "1 · Data preparation", "3 job boards · 4 countries", LBLUE, BLUE)
box(4.6, Y1, "2 · Teacher labelling", "large LLM · JSON schema · evidence", MINT, TEAL)
box(7.65, Y1, "3 · Distillation", "QLoRA · free GPU", MINT, TEAL)
box(10.65, Y1, "★ Skill-Extraction Engine", "fine-tuned Llama-3.1-8B · local", TEAL, TEAL, "white", "#DCEBF2",
    w=2.85, h=1.25, ts=12.5, lw=2.5)
box(1.55, Y2, "Periodic update", "retrain on new postings", LGREY, GREY, "#595959", GREY, dashed=True)
box(4.6, Y2, "ESCO taxonomy", "starting point · baseline", LPURPLE, "#B9A3E3", "#5B4A80", "#7A6A9A", w=2.15, h=0.8, ts=10.5, lw=1.1)
box(7.65, Y2, "Evaluation", "vs general LLM + taxonomy", LGREEN, GREEN)
box(10.65, Y2, "Skills graph", "role × industry × skill · levels", PEACH, ORANGE)

arrow([(2.78, Y1), (3.37, Y1)]); arrow([(5.83, Y1), (6.42, Y1)]); arrow([(8.88, Y1), (9.22, Y1)])
label(6.12, Y1 + 0.2, "labels")
arrow([(10.65, Y1 - 0.63), (10.65, Y2 + 0.48)]); label(11.35, 3.1, "skills · levels · evidence")
arrow([(8.6, Y2 + 0.48), (9.6, Y1 - 0.63)], GREEN, DOT); label(9.55, 2.95, "outperforms", GREEN)
arrow([(5.68, Y2), (6.42, Y2)], "#9F8BC9", DOT, 1.1)
arrow([(4.6, Y2 + 0.4), (4.6, Y1 - 0.48)], "#9F8BC9", DOT, 1.1); label(5.2, 3.1, "normalise names", "#7A6A9A")
arrow([(10.65, Y2 - 0.48), (10.65, 1.15), (1.55, 1.15), (1.55, Y2 - 0.48)], ORANGE, DASH)
label(6.1, 1.15, "update loop: new postings → retrain → refreshed skills graph", ORANGE)
arrow([(1.55, Y2 + 0.48), (1.55, Y1 - 0.48)], ORANGE, DASH)
ax.text(0.3, 0.45, "Implemented for Data Science roles (Data Scientist · Data Analyst · Data Engineer · ML Engineer · BI); "
        "the same recipe applies to any job family.", fontsize=9, color=GREY, va="center")

fig.savefig(__file__.replace("make_pipeline_figure.py", "pipeline.png"), dpi=170, facecolor="white")
