"""生成「污染不可逆」图：无门控自进化的倒 U 曲线 vs pre-commit 门控的单调曲线。

数据来源：VaG (arXiv:2608.05810), Terminal-Bench 2, Event-50, 5 轮进化。
运行：./.venv/bin/python Trace2Skill-figures/make_contamination_curve.py
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Helvetica Neue", "Arial", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

INK = "#1B2430"
GREY = "#6B7684"
RED = "#C0504D"
BLUE = "#2F6FB5"
LIGHT = "#D9DEE5"

fig, (ax, ax2) = plt.subplots(
    1, 2, figsize=(12.6, 5.0), gridspec_kw={"width_ratios": [2.15, 1]}
)

# ---------- 左图：Pass@1 曲线 ----------
rounds = [1, 2, 3, 4, 5]
ungated = [48, 60, 62, 52, 50]

ax.axhline(46, color=GREY, lw=1.1, ls=":", zorder=1)
ax.text(0.68, 45.3, "Seed 46%  (3 skills, no evolution)", color=GREY,
        fontsize=8.5, va="top", ha="left")

# 无门控
ax.plot(rounds, ungated, "-o", color=RED, lw=2.4, ms=7.5,
        label="Ungated (accept every distilled skill)", zorder=4)
_off = {1: (-13, -4), 2: (0, 12), 3: (0, 13), 4: (0, -17), 5: (-3, -17)}
_ha = {1: "right", 2: "center", 3: "center", 4: "center", 5: "center"}
for x, y in zip(rounds, ungated):
    ax.annotate(f"{y}%", (x, y), textcoords="offset points", xytext=_off[x],
                ha=_ha[x], fontsize=9.5, color=RED, fontweight="bold")

# 事后回滚
ax.plot([5], [52], marker="s", ms=7, color="#8C6D3F", zorder=5)
ax.annotate("post-hoc rollback: 52%\ndelete the 8 harmful source skills,\nrecovers only +2pp",
            xy=(4.95, 52.3), xytext=(1.45, 71.5),
            ha="left", va="top", fontsize=8.4, color="#8C6D3F",
            arrowprops=dict(arrowstyle="-", color="#8C6D3F", lw=0.9,
                            alpha=0.55, connectionstyle="arc3,rad=-0.16"))

# 门控
ax.plot([1, 5], [52, 72], "--o", color=BLUE, lw=2.4, ms=7.5,
        label="Pre-commit gated (VaG)", zorder=4)
ax.annotate("52%", (1, 52), textcoords="offset points", xytext=(0, 12),
            ha="center", fontsize=9.5, color=BLUE, fontweight="bold")
ax.annotate("72%", (5, 72), textcoords="offset points", xytext=(0, 12),
            ha="center", fontsize=9.5, color=BLUE, fontweight="bold")
ax.text(3.45, 75.2, "monotonic every round\n(intermediate rounds not reported)",
        color=BLUE, fontsize=8.2, ha="center", style="italic", va="top")

# 峰值/崩溃标注
ax.annotate("", xy=(5.52, 50), xytext=(5.52, 62),
            arrowprops=dict(arrowstyle="<->", color=RED, lw=1.2, alpha=0.7))
ax.text(5.58, 56, "-12pp", color=RED, fontsize=9, ha="left", fontweight="bold")

# 技能池规模独立成行，避免与曲线标签打架
ax.set_xticks(rounds)
ax.set_xticklabels([f"R{r}" for r in rounds])
for x, p in [(1, 35), (3, 105), (5, 179)]:
    ax.annotate(f"pool {p}", (x, 0), xycoords=("data", "axes fraction"),
                textcoords="offset points", xytext=(0, -30),
                ha="center", fontsize=8.2, color=RED, annotation_clip=False)
ax.annotate("pool size\n(ungated)", (0.62, 0), xycoords=("data", "axes fraction"),
            textcoords="offset points", xytext=(0, -34), ha="center",
            fontsize=8, color=GREY, annotation_clip=False)
ax.set_ylim(40, 80)
ax.set_xlim(0.55, 5.95)
ax.set_ylabel("Pass@1 (%)", fontsize=10.5, color=INK)
ax.set_xlabel("Self-evolution round", fontsize=10.5, color=INK, labelpad=26)
ax.set_title("Skill accumulation is not monotonic",
             fontsize=12.5, color=INK, fontweight="bold", pad=12)
ax.legend(loc="lower right", frameon=False, fontsize=9)
ax.grid(axis="y", color=LIGHT, lw=0.8)
ax.set_axisbelow(True)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
for s in ("left", "bottom"):
    ax.spines[s].set_color(LIGHT)

# ---------- 右图：R5 技能池规模 ----------
labels = ["Ungated", "Rollback", "Gated (VaG)"]
pools = [179, 171, 37]
colors = [RED, "#8C6D3F", BLUE]
bars = ax2.barh(labels[::-1], pools[::-1], color=colors[::-1], height=0.52)
for b, v in zip(bars, pools[::-1]):
    ax2.text(v + 5, b.get_y() + b.get_height() / 2, str(v),
             va="center", fontsize=10, color=INK, fontweight="bold")
ax2.set_xlim(0, 215)
ax2.set_xlabel("Skills in runtime context @ R5", fontsize=10.5, color=INK)
ax2.set_title("Gating wins with 1/5 the pool",
              fontsize=12.5, color=INK, fontweight="bold", pad=12)
ax2.grid(axis="x", color=LIGHT, lw=0.8)
ax2.set_axisbelow(True)
for s in ("top", "right"):
    ax2.spines[s].set_visible(False)
for s in ("left", "bottom"):
    ax2.spines[s].set_color(LIGHT)
ax2.tick_params(labelsize=9.5)

fig.text(0.5, 0.015,
         "Source: VaG (arXiv:2608.05810), Terminal-Bench 2, Event-50, 5 evolution rounds.",
         ha="center", fontsize=8.2, color=GREY)

fig.tight_layout(rect=(0, 0.055, 1, 1))
out = "Trace2Skill-figures/contamination-curve.png"
fig.savefig(out, dpi=200, facecolor="white")
print("saved", out)
