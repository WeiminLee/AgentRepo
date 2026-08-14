---
date: "2026-08-06"
type: "图片索引"
paper: "MemSkill_Learning_and_Evolving_Memory_Skills_for_Self-Evolving_Agents"
---

# MemSkill (arXiv:2602.02474) 图片索引

| 图片 | 说明 |
|------|------|
| [[skill_intro.png\|skill_intro.png]] | 图1：(a) 既有的逐轮手工记忆操作 vs (b) MemSkill 的 span 级、技能条件化生成。既有方法逐轮把手工操作与 LLM 调用交错；MemSkill 从共享技能库选一小撮技能、一次 pass 生成技能引导的记忆。 |
| [[skill_method.png\|skill_method.png]] | 图2：MemSkill 架构。给定交互轨迹，按 span 处理：controller 基于当前文本 span + 检索记忆从共享技能库选 Top-K 技能，LLM executor 一次应用选中的技能更新记忆库。构建的记忆在记忆相关训练查询上评估给任务奖励，query 级失败存进滑动 hard-case 缓冲；designer 周期性挖掘代表性 hard case 精炼既有技能、提出新技能。 |
| [[hotpotqa_transfer_bars.png\|hotpotqa_transfer_bars.png]] | 图3：分布迁移的技能泛化（HotpotQA）。把 LoCoMo 训练的技能库迁移到 HotpotQA，三个上下文长度设置（50/100/200 文档），对比 MemoryOS 与 A-MEM。 |
| [[case_study.png\|case_study.png]] | 图4：案例研究。LoCoMo（时间上下文/活动细节）与 ALFWorld（动作约束/物体位置）上学习到的代表性进化技能。 |