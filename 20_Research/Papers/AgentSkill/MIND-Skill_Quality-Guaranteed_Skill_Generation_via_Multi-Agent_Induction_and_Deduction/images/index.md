---
date: "2026-08-06"
type: "图片索引"
paper: "MIND-Skill_Quality-Guaranteed_Skill_Generation_via_Multi-Agent_Induction_and_Deduction"
---

# MIND-Skill (arXiv:2605.08670) 图片索引

| 图片 | 说明 |
|------|------|
| [[overview.png\|overview.png]] | 图1：MIND-Skill 总览。induction agent（可优化 prompt $\mathcal{P}_I$）把成功轨迹抽象成技能；frozen deduction agent（冻结 prompt $\mathcal{P}_D$）只凭技能+任务规范在实时环境重构轨迹；三个文本损失（reconstruction / outcome / rubric）评估，TextGrad 更新 induction prompt。 |
| [[combined_2x3.png\|combined_2x3.png]] | 图2：AppWorld 上每轮优化的性能（列1-2：Normal/Challenge 的 TGC、SGC 随迭代变化）与检索技能数 $K$ 的效果（列3）。 |
| [[iteration_loss.png\|iteration_loss.png]] | 图3：AppWorld 上各轮损失值（outcome 3 轮内近零，recon/rubric 持续下降）。 |
| [[skill_size.png\|skill_size.png]] | 图4：推理时注入 token 总数。MIND-Skill 检索 $K{=}3$ 个技能仍比 ACE 整本 playbook、Trace2Skill 单一技能目录小 3-6 倍。 |