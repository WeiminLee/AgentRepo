"""生成图 1：Trace2Skill 整体架构（七步流水线 × 四层架构）。
运行：./.venv/bin/python Trace2Skill-figures/make_trace2skill_arch.py
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrow
from matplotlib.colors import to_rgb

plt.rcParams["font.sans-serif"] = ["PingFang SC", "Heiti SC", "Arial Unicode MS"]
plt.rcParams["axes.unicode_minus"] = False

BLUE = "#2F6FB5"
TEAL = "#1B8C86"
GREEN = "#3F8F4F"
ORANGE = "#D07E22"
PURPLE = "#6E5AA8"
INK = "#1B2430"
GREY = "#6B7684"


def tint(color, frac):
    """按比例向白色混合，得到浅色底。"""
    r, g, b = to_rgb(color)
    return (r + (1 - r) * frac, g + (1 - g) * frac, b + (1 - b) * frac)


fig, ax = plt.subplots(figsize=(16.5, 11), dpi=170)
ax.set_xlim(0, 100)
ax.set_ylim(0, 100)
ax.axis("off")
fig.patch.set_facecolor("white")


def box(x, y, w, h, fc, ec, r=0.7, lw=1.4, z=2):
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0,rounding_size={r}",
        facecolor=fc, edgecolor=ec, linewidth=lw, zorder=z,
    ))


def txt(x, y, s, size=11, color=INK, weight="normal", ha="center", va="center", z=5):
    ax.text(x, y, s, fontsize=size, color=color, fontweight=weight,
            ha=ha, va=va, zorder=z)


left, right = 2.0, 98.0

# ---------------- 标题 ----------------
txt(50, 97.0, "Trace2Skill 整体架构", size=25, weight="bold")
txt(50, 93.2, "七步流水线  ×  四层架构", size=13.5, color=GREY)

# ---------------- 七步流水线 ----------------
steps = [
    ("①", "Trace / Evidence", "追踪 · 证据", BLUE),
    ("②", "Extract", "抽取", BLUE),
    ("③", "Canonicalize", "规范化", TEAL),
    ("④", "Condense", "凝聚", GREEN),
    ("⑤", "Verify", "验证", GREEN),
    ("⑥", "Retrieve / Compose", "检索 · 组合", PURPLE),
    ("⑦", "Maintain", "维护", ORANGE),
]
n = len(steps)
gap = 2.2
bw = (right - left - gap * (n - 1)) / n
by, bh = 83.6, 7.2

for i, (num, en, zh, col) in enumerate(steps):
    x = left + i * (bw + gap)
    box(x, by, bw, bh, fc=tint(col, 0.88), ec=col, lw=1.6)
    txt(x + bw / 2, by + bh - 1.5, num, size=10.5, color=col, weight="bold")
    txt(x + bw / 2, by + bh / 2 - 0.4, zh, size=12.5, color=INK, weight="bold")
    txt(x + bw / 2, by + 1.3, en, size=8.2, color=GREY)
    if i < n - 1:
        ax.add_patch(FancyArrow(
            x + bw + 0.3, by + bh / 2, gap - 1.0, 0,
            width=0.16, head_width=0.75, head_length=0.85,
            length_includes_head=True, color="#9AA4B0", zorder=3,
        ))

# 维护回流（画在流水线下方，不穿过方块）
ry_arrow = 81.4
x_last = left + 6 * (bw + gap) + bw / 2
x_first = left + bw / 2
ax.plot([x_last, x_last], [by, ry_arrow], color=ORANGE, lw=1.4,
        linestyle=(0, (4, 3)), zorder=3)
ax.plot([x_last, x_first], [ry_arrow, ry_arrow], color=ORANGE, lw=1.4,
        linestyle=(0, (4, 3)), zorder=3)
ax.annotate("", xy=(x_first, by - 0.05), xytext=(x_first, ry_arrow),
            arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=1.4,
                            linestyle=(0, (4, 3))), zorder=3)
txt(50, 80.4, "维护结果回流为新证据 —— 流水线是闭环，不是一次性管道",
    size=10, color=ORANGE)

# ---------------- 四层架构 + 横切层 ----------------
rows = [
    (BLUE, "抽取层", "步骤 ①②", "哪些信息值得保留？", "结构化证据片段",
     ["子目标 · 动作片段 · 工具依赖",
      "失败机制 · 验证信号 · 边界条件"]),
    (TEAL, "中间层", "步骤 ③", "如何规范化为可抽象单元？", "规范化的中间表示",
     ["推理原语 · 控制流子图 / PFSM · Ability · 函数级工作流图",
      "治理式记忆 · 层次技能图 · 策略契约"]),
    (GREEN, "凝聚层", "步骤 ④⑤", "如何变成 skill？", "可验证的 Skill Contract",
     ["LLM 直出候选 · 跨轨迹归纳 · workflow 编译",
      "代码生成 · contract · 准入验证"]),
    (ORANGE, "治理层", "步骤 ⑦", "如何长期有用？", "可审计的 skill 库",
     ["版本 · 证据 · 收益评估 · 检索治理",
      "合并 · 拆分 · 压缩 · 退役 · 安全"]),
    (PURPLE, "运行时", "步骤 ⑥", "检索与组合决定 skill 库能否真正被用上",
     "横切要素，贯穿凝聚层与治理层",
     ["检索方式 · 组合方式 · 检索失败与降级"]),
]

top = 77.2
lh, lgap = 11.6, 2.0
tag_w = 14.0
qx = left + tag_w + 3.0
mid_w = 27.5

for i, (col, name, sid, q, out, kws) in enumerate(rows):
    y = top - i * (lh + lgap) - lh
    is_cross = i == len(rows) - 1
    box(left, y, right - left, lh, fc=tint(col, 0.93), ec=col, lw=1.3)
    box(left, y, tag_w, lh, fc=col, ec=col, lw=1.3, z=3)
    txt(left + tag_w / 2, y + lh / 2 + 1.4, name, size=16.5,
        color="white", weight="bold")
    txt(left + tag_w / 2, y + lh / 2 - 2.6, sid, size=10, color="#F0F0F5")

    label = "横切要素" if is_cross else "核心问题"
    txt(qx, y + lh - 2.9, label, size=9, color=col, weight="bold", ha="left")
    txt(qx, y + lh / 2 - 0.4, q, size=12.2, color=INK, ha="left", weight="bold")
    prefix = "" if is_cross else "产出："
    txt(qx, y + 2.4, prefix + out, size=10.2, color=GREY, ha="left")

    dx = qx + mid_w
    ax.plot([dx, dx], [y + 1.8, y + lh - 1.8], color=tint(col, 0.55),
            lw=1.1, zorder=3)

    kx = dx + 3.0
    txt(kx, y + lh - 2.9, "关键要素", size=9, color=col,
        weight="bold", ha="left")
    if len(kws) == 1:
        txt(kx, y + lh / 2 - 0.8, kws[0], size=11.2, color=INK, ha="left")
    else:
        for j, ln in enumerate(kws):
            txt(kx, y + lh / 2 + 0.9 - j * 3.4, ln, size=11.2, color=INK, ha="left")

# ---------------- 页脚 ----------------
txt(50, 6.0,
    "有效案例的共同约束：跨轨迹归纳  ·  显式中间结构  ·  可执行验证",
    size=11.5, color=GREY)

fig.savefig("Trace2Skill-figures/trace2skill-arch.png",
            dpi=170, bbox_inches="tight", pad_inches=0.28,
            facecolor="white")
print("saved")
