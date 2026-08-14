# 图片索引

论文：arXiv:2607.14408 — Reward-Free Evolving Agents via Pairwise Validator

总计：5 张图片

## 来源: arxiv-source

- 文件名：fig1_framework_overview.png
- 原始路径：`figures/main_figure/main_figure_v3_7.png`
- 对应：Figure 1 — 框架总览（全奖励基线 / Adaptive Focus / Soft Elo 三列对比）
- 格式：png

- 文件名：fig2_qa_trajectories.png
- 原始路径：`figures/paper_fig2_qa_trajectories_3panel.pdf`（PDF→PNG）
- 对应：Figure 2 — GEPA 逐迭代轨迹，validation-to-test gap 最明显的三个 cell
- 格式：png

- 文件名：fig5_llm_call_breakdown.png
- 原始路径：`figures/complexity/per_variant_stack.pdf`（PDF→PNG）
- 对应：Figure 5 — 各 condition 的 per-cell LLM 调用量分解
- 格式：png

## 来源: pdf-figure-crop（TikZ 内联矢量图，从编译 PDF 裁剪）

- 文件名：fig3_per_iter_anatomy.png
- 来源：`figures/complexity/per_iter_anatomy.tex`（内联 TikZ），从 paper.pdf p.14 裁剪
- 对应：Figure 3 — 单次引擎迭代的 5 级 LLM 调用解剖图
- 格式：png

- 文件名：fig4_soft_elo_pipeline.png
- 来源：`figures/complexity/elo_detail.tex`（内联 TikZ），从 paper.pdf p.15 裁剪
- 对应：Figure 4 — Soft Elo / Plain Elo 对局结构与评分更新规则
- 格式：png

## 说明

论文共 5 张图，全部提取成功。其中 Figure 3 / Figure 4 在源码包中是内联 TikZ 代码
（无独立图片文件），按 extract-paper-images skill 的优先级 3 策略从编译后的 PDF
中按矢量绘图边界裁剪得到，未截取整页。
