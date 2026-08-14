# SkillRevise 论文图片索引

## 架构图
- `intro.png` — 图 1：Skill 设计核心张力（实例特定捷径 vs 模糊建议 vs trace-conditioned 原则）
- `pipeline.pdf` — 图 2：SkillRevise 完整 pipeline（执行→诊断→检索原则→执行锚定编辑→重执行→验证器优先选择）

## 实验结果图
- `transfer.jpg` — 图 3：跨模型迁移（57 任务 GPT-5.5 source-success 子集，4 个目标执行器对比）
- `gpt55_heatmap.pdf` — GPT-5.5 SkillsBench 逐任务 verifier 结果热力图（no-skill vs Skill Creator vs Rev1-5）
- `opus47_skilllearnbench_rev123_heatmap.pdf` — Opus-4.7 SkillLearnBench-Random 逐任务热力图
- `qwen36plus_sweskillsbench_rev123_heatmap.pdf` — Qwen-3.6-Plus SWE-Skills-Bench-Hard 逐任务热力图