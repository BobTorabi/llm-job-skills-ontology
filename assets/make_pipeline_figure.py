"""Draws assets/pipeline.png - the one overview figure of the repo (thesis PowerPoint palette)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Ellipse, Rectangle

TEAL, MINT, BLUE, LBLUE = "#156082", "#D7F6F3", "#4E91F0", "#DFEBFC"
PEACH, ORANGE, PURPLE, LPURPLE = "#FBE3D6", "#E97132", "#8E5CD9", "#C097F8"
GREY, LGREY, GREEN, LGREEN = "#7F7F7F", "#F2F2F2", "#4EA72E", "#E3F1DC"
plt.rcParams["font.family"] = ["Inter", "DejaVu Sans"]

fig = plt.figure(figsize=(12.4, 6.0)); ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, 12.4); ax.set_ylim(0, 6.0); ax.axis("off")


def box(x, y, title, sub, fill, edge, tc="#1F1F1F", sc="#4A4A4A", dashed=False, w=2.45, h=0.95):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.13",
                                fc=fill, ec=edge, lw=1.5, ls=(0, (4, 3)) if dashed else "-", zorder=3))
    ax.text(x, y + 0.13, title, ha="center", va="center", fontsize=11.5, fontweight="bold", color=tc, zorder=4)
    ax.text(x, y - 0.18, sub, ha="center", va="center", fontsize=8.6, color=sc, zorder=4)


def arrow(pts, color=TEAL, ls="-", both=False):
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        last = i == len(pts) - 2
        style = ("<|-|>" if both else "-|>") if last else "-"
        ax.add_patch(FancyArrowPatch(a, b, arrowstyle=style, mutation_scale=13, color=color, lw=1.4,
                                     ls=ls, shrinkA=0, shrinkB=0, zorder=2))


def label(x, y, t, c=GREY):
    ax.text(x, y, t, ha="center", va="center", fontsize=8.8, color=c,
            bbox=dict(fc="white", ec="none", pad=1.2), zorder=5)


ax.text(0.3, 5.7, "LLM → Job–Skill Ontology: end-to-end pipeline", fontsize=15, fontweight="bold", color=TEAL, va="center")
Y1, Y2 = 4.25, 2.55
box(1.55, Y1, "1 · Data preparation", "3 job boards · 4 countries", LBLUE, BLUE)
box(4.6, Y1, "2 · Skill extraction", "teacher LLM + JSON schema", MINT, TEAL)
box(7.65, Y1, "3 · ESCO linking", "embeddings + LLM re-ranking", MINT, TEAL)
box(10.7, Y1, "4 · Ontology", "role × industry × skill graph", PEACH, ORANGE)
box(1.55, Y2, "Evaluation", "no human raters needed", LGREEN, GREEN)
box(4.6, Y2, "5 · Specialised LM", "QLoRA · Llama-3.1-8B", TEAL, TEAL, "white", "#DCEBF2")
box(10.7, Y2, "6 · Periodic update", "new postings → retrain", LGREY, GREY, "#595959", GREY, dashed=True)

for xa, xb in [(2.78, 3.37), (5.83, 6.42), (8.88, 9.47)]:
    arrow([(xa, Y1), (xb, Y1)])
arrow([(4.6, Y1 - 0.48), (4.6, Y2 + 0.48)]); label(5.45, 3.4, "distilled labels")
arrow([(5.83, Y2), (9.47, Y2)]); label(7.65, Y2 + 0.18, "runs locally · no API cost")
arrow([(10.7, Y1 - 0.48), (10.7, Y2 + 0.48)], ls=(0, (5, 3))); label(11.4, 3.4, "refreshed")
arrow([(11.93, Y2), (12.2, Y2), (12.2, 5.25), (1.55, 5.25), (1.55, Y1 + 0.48)], ORANGE, (0, (5, 3)))
label(6.9, 5.25, "update loop: new postings flow back in", ORANGE)
arrow([(2.78, Y2), (3.37, Y2)], GREEN, (0, (1.5, 2.5)))

# database
cx, cy, w, h, e = 6.2, 0.85, 11.8, 0.75, 0.22
ax.add_patch(Rectangle((cx - w / 2, cy - h / 2 + e / 2), w, h - e, fc=LPURPLE, ec="none", zorder=3))
ax.add_patch(Ellipse((cx, cy - h / 2 + e / 2), w, e, fc=LPURPLE, ec=PURPLE, lw=1.5, zorder=2))
for x in (cx - w / 2, cx + w / 2):
    ax.plot([x, x], [cy - h / 2 + e / 2, cy + h / 2 - e / 2], color=PURPLE, lw=1.5, zorder=4)
ax.add_patch(Ellipse((cx, cy + h / 2 - e / 2), w, e, fc="#D9C2FA", ec=PURPLE, lw=1.5, zorder=4))
ax.text(cx, cy - 0.02, "Central relational database  ·  every step writes its own table", ha="center",
        va="center", fontsize=11, fontweight="bold", color="#1F1F1F", zorder=5)
for x, top in [(4.6, Y2 - 0.48), (7.65, Y1 - 0.48), (10.7, Y2 - 0.48)]:
    arrow([(x, top), (x, 1.25)], PURPLE, (0, (1.5, 2.5)), both=True)

fig.savefig(__file__.replace("make_pipeline_figure.py", "pipeline.png"), dpi=170, facecolor="white")
