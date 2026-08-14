---
date: "2026-08-08"
paper_id: "arXiv:2607.29468"
title: "Self-Play Meets Skill Evolution: Self-Evolving Search Agents that Pose, Solve, and Remember"
authors: "Zenghuang Fu, Zhaoyang Li, Qiuyuan Ai, Haoyu Wu, Minghui Wu, Chenxu Zhao, Ante Wang, Guannan He, Changwei Wang"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - Self-Play
  - Skill-Evolution
  - Self-Evolving-Agent
  - Search-Agent
  - Memory-Skill
  - Frontier-Shaping
  - Failure-Distillation
  - Curriculum
quality_score: "7.8/10"
created: "2026-08-08"
updated: "2026-08-08"
status: analyzed
---

# Self-Play Meets Skill Evolution: Self-Evolving Search Agents that Pose, Solve, and Remember (SESA)

## 基础信息
- **论文ID**：arXiv:2607.29468
- **作者**：Zenghuang Fu, Zhaoyang Li, Qiuyuan Ai, Haoyu Wu, Minghui Wu, Chenxu Zhao, Ante Wang, Guannan He, Changwei Wang
- **机构**：中国科学院大学、中科院声学所、北京大学、明略科技、清华大学、山东省计算中心
- **发布时间**：2026-07-30
- **会议/期刊**：AAAI 2027 投稿
- **链接**：[arXiv](https://arxiv.org/abs/2607.29468) | [PDF](https://arxiv.org/pdf/2607.29468)

## 摘要

### 英文摘要
Self-evolution is a promising paradigm for improving search agents without human annotation. However, the agent's growing competence can outpace the difficulty of self-generated tasks, causing the evolution to plateau. We propose SESA, a self-evolving search agent that poses, solves, and remembers. SESA iteratively generates tasks of escalating difficulty, explores the solution space, and distills failures into reusable skills stored in a skill memory. A key component is asymmetric self-play between a challenger and a solver, coupled with a bell-shaped reward that shapes the task frontier. Through a memory-priming mechanism, the agent injects relevant skills from memory into its context before each solving attempt, and consolidates them back into memory after each round. We evaluate SESA on HardBench, covering 1,000+ query instances across 6 sub-scenarios. SESA-Off (parametric carryover) and SESA-On (inference-time retrieval) consistently outperform the self-play baseline (SSP) by 1.2 to 3.2 points and outperform the base model by 3.6 to 11.8 points across 5 heterogeneous models. SESA also surpasses a skill-based RL method (SkillRL) by 0.9 points.

### 中文翻译
自进化是无需人工标注改进搜索智能体的有前景范式。但智能体的能力增长可能超过自生成任务的难度，导致进化停滞。本文提出 **SESA**——一个「出题、解题、记忆」的自进化搜索智能体。SESA 迭代生成难度递增的任务、探索解空间、把失败蒸馏成可复用技能存入技能记忆。关键组件是挑战者与解题者之间的**非对称自博弈**，配合**钟形奖励**塑造任务前沿。通过**记忆预置**机制，智能体在每次解题尝试前从记忆注入相关技能到上下文，每轮结束后再整合回记忆。我们在 HardBench（覆盖 6 个子场景、1000+ 查询实例）上评估。SESA-Off（参数式遗留）和 SESA-On（推理时检索）在 5 个异构模型上一致超越自博弈基线（SSP）1.2 到 3.2 分，超越基础模型 3.6 到 11.8 分。SESA 还超越基于技能 RL 的方法（SkillRL）0.9 分。

## 1. 解决什么问题？

### 背景
自进化（self-evolution）搜索智能体通过自我生成任务、自我求解来提升能力，无需人工标注。但这类方法有个隐蔽的失败模式：**进化会停滞**。原因在于：智能体越变越强，它给自己出的任务难度跟不上它的能力，于是「练的都是已经会的」，无法再进步。

### 问题是什么
1. **任务难度与能力失配**：智能体成长后，自生成任务变简单，演化曲线进入平台期。需要动态调整任务生成，始终把智能体推向「略高于当前能力」的前沿。
2. **失败未沉淀**：多数自进化方法做「试错-放弃」，失败经验不保留；而失败恰恰是「当前能力边界在哪」的最廉价信号。
3. **技能记忆与求解脱节**：即使把技能存入记忆，如何保证在解题时**恰当地检索注入**、并在事后**整合回**记忆，形成闭环，也是一个未解决的问题。

**核心洞见**：把「出题」（task generation）、「解题」（solving）、「记忆」（skill memory）三个环节的困难同时解决，用**非对称自博弈 + 钟形奖励**塑造任务前沿，用**失败蒸馏**沉淀边界知识，用**记忆预置**打通注入与整合闭环。

## 2. 用了什么方法？

### 核心思想
SESA 是一个「出题-解题-记忆」三环闭合的自进化循环。挑战者（challenger）不断出难度递增的题，解题者（solver）在**记忆预置**的技能指导下解题，**钟形奖励**引导出题始终瞄准能力前沿；失败轨迹被蒸馏成可在未来复用的技能存回记忆，形成持续进化。

### 方法架构
![[2607.29468_figure1_page1.png|800]]

> 图1：SESA 自进化循环。(1) 记忆预置：从技能记忆中检索相关技能注入解题者上下文；(2) 出题者-解题者非对称自博弈，钟形奖励塑造任务前沿；(3) 失败蒸馏：把失败轨迹提炼为可复用技能；(4) 技能整合回记忆，供下一轮预置。

### 关键创新
1. **非对称自博弈 + 钟形奖励** — 挑战者与解题者不对称，挑战者负责出「略高于当前能力」的题；**钟形奖励** $r_p(x)$ 对「太简单」和「太难」都惩罚，只在能力前沿附近给奖，从而动态塑造任务难度前沿，解决进化停滞。
2. **失败蒸馏为技能** — 把失败轨迹（而非成功轨迹）蒸馏成可复用技能存入记忆，用「边界失败」作为能力提升信号，比成功经验更能刻画「下一步该学什么」。
3. **记忆预置（memory priming）闭环** — 解题前从记忆检索技能注入上下文（SESA-On 推理时检索 / SESA-Off 参数式遗留），每轮结束后把新技能整合回记忆，形成持续的「注入-求解-蒸馏-整合」闭环。
4. **双路径评估** — SESA-Off（把进化结果沉淀进参数）与 SESA-On（推理时检索技能记忆）两条路径，分别验证「参数式遗留」与「记忆检索」两条技能承载方式。

### 数学公式（Markdown LaTeX）

**技能表示**（描述 + 可执行计划 + 触发条件 + 来源轨迹 + 元数据）：
$$s=(\mathbf{u},\mathbf{c},\mathbf{a},\mathbf{z},m)$$

**钟形奖励**（出题者对难度 x 的奖励，端点惩罚）：
$$r_p(x)=\exp\!\left(-\frac{(x-\mu_p)^2}{2\sigma_p^2}\right)-\lambda_p\cdot \mathbb{1}\left[x\in\text{endpoints}\right]$$

**解难测度**（解题者成功概率随难度变化）：
$$P_{\text{solve}}(x)$$

**前沿目标**（让出题者瞄准「略难但仍可解」的区域）：
$$\max_x \; r_p(x)\cdot\mathbb{E}[P_{\text{solve}}(x)]$$

**技能整合**（每轮后把蒸馏技能并入记忆库）：
$$\mathcal{M}_{t+1}=\mathcal{M}_t \cup \{s_{\text{distilled}}\}$$

## 3. 实验怎么设计的？

### 数据集
- **HardBench**：1000+ 查询实例，覆盖 6 个搜索子场景（复杂组合检索、多跳推理、工具调用、长尾事实等），专门构造「难」任务以考验自进化的前沿塑造能力。

### 基线方法
- **Base**：冻结基础模型，无自进化。
- **SSP**（Self-Play baseline）：对称自博弈，无技能记忆、无前沿塑造——用于隔离 SESA 各组件增益。
- **SkillRL**：基于技能强化学习的搜索方法。

### 评估指标
各基准检索/推理成功率（hard success），宏平均对比。

### 主要结果

**SESA vs 基线（HardBench）**：

| 模型 | Base | SSP | SESA-Off | SESA-On | 相对SSP | 相对Base |
|------|------|-----|------|------|------|------|
| Qwen3-4B | -- | -- | -- | -- | +2.3 | +10.9 |
| Qwen3-4B-Instruct | -- | -- | -- | -- | +2.7 | +11.8 |
| Qwen3-8B | -- | -- | -- | -- | +3.2 | +7.0 |
| LLaMA-3.1-8B | -- | -- | -- | -- | +1.2 | +10.8 |
| Search-R1-7B | -- | -- | -- | -- | +1.8 | +3.6 |

**关键发现**：
- **一致超越自博弈基线**：SESA-On 在 5 个异构模型上比 SSP 高 1.2~3.2 分，说明「前沿塑造 + 技能记忆」确实解决了对称自博弈的停滞问题。
- **大幅超越基础模型**：相对 Base 提升 3.6~11.8 分，四个模型都超过 +7 分，自进化收益显著。
- **SESA-Off 保留 1.8~2.2 分**：即使不依赖推理时检索（参数式遗留），也能保留大部分增益，说明技能知识确实被内化进参数。
- **超越 SkillRL 0.9 分**：在不依赖强化学习奖励工程的条件下，纯自博弈 + 技能记忆就超过了基于 RL 的技能方法。

## 4. 消融实验与结论

### 消融设计
- **非对称 vs 对称自博弈**：把挑战者-解题者换成对称自博弈（SSP），对比前沿塑造的作用。
- **SESA-Off vs SESA-On**：对比「参数式遗留」与「推理时记忆检索」两条技能承载路径。
- **训练动力学**：追踪进化到 160 轮的训练曲线，观察是否持续上升还是停滞。

### 关键结论
- **前沿塑造是破除停滞的关键**：钟形奖励把出题引导到「略高于当前能力」的前沿，避免任务难度与能力失配，是相对 SSP 的核心增益来源。
- **技能记忆双路径都有价值**：SESA-Off 证明技能可被内化进参数（适合部署时无检索开销的场景）；SESA-On 推理时检索更灵活，两者收益接近。
- **跨模型泛化**：5 个异构模型（不同规模、不同结构）都受益，说明自进化+技能记忆范式不依赖特定模型。

## 5. 借鉴价值

### 对该领域的贡献
把「自博弈出题」与「技能记忆」两个此前独立的思路整合成「出题-解题-记忆」闭环，用钟形奖励解决「进化停滞」这个自进化方法的普遍痛点，用失败蒸馏把边界知识沉淀为可复用技能。是自进化搜索智能体的一次工程性集成创新。

### 横向对比
- 与 **SSP（对称自博弈）**：SSP 是本文直接基线，SESA 用非对称 + 前沿塑造 + 技能记忆在它之上做增益，证明「如何出题」与「如何记失败」同等重要。
- 与 **SkillRL**：SkillRL 用强化学习奖励工程学技能；SESA 用自博弈 + 蒸馏，省去 RL 的复杂度就超越它 0.9 分。
- 与 **MemSkill**：MemSkill 是记忆技能的通用框架；SESA 把技能记忆具体落到「搜索 agent 的自进化」场景，用失败蒸馏而非通用记忆管理。
- 与 **SSO**：SSO 是无 GT 优化已有单一技能；SESA 是从零自进化生成技能库。一个优化、一个生成，互补。

### 局限性
1. **任务生成依赖自博弈**：出题质量依赖挑战者能力，若挑战者本身偏弱，前沿塑造可能失真。
2. **失败蒸馏的质量上限**：从失败轨迹蒸馏技能，需要失败的「成因」可归因，复杂多步失败可能蒸馏出误导性技能。
3. **HardBench 领域有限**：只在搜索类任务验证，未覆盖更广的通用 agent 场景。
4. **记忆整合的冲突管理**：多轮技能累积可能引入冗余/冲突，本文未像 [[When_Self-Evolution_Backfires_Pre-Commit_Gating_against_Skill_Contamination|VaG]] 那样做准入治理。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[MemSkill_Learning_and_Evolving_Memory_Skills_for_Self-Evolving_Agents|MemSkill]]（AgentSkill）— 记忆技能通用框架
- [[When_Self-Evolution_Backfires_Pre-Commit_Gating_against_Skill_Contamination|When Self-Evolution Backfires (VaG)]]（自进化智能体）— 技能准入治理
- [[Self-Supervised_Skill_Optimization|SSO]]（智能体记忆）— GT-free 技能优化
- [[SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills|SkillEvolBench]]（智能体记忆）— 技能演化评估基准

### 对比分析

| 对比维度 | 本文 (SESA) | MemSkill | 差异分析 |
|----------|-----------|----------|----------|
| 核心问题 | 自进化搜索 agent 的因停滞后自博弈 | 通用记忆技能学习与进化 | **特化 vs 通用**：SESA 聚焦自博弈出题 + 记忆，MemSkill 是记忆技能通用框架 |
| 方法范式 | 非对称自博弈 + 钟形奖励 + 失败蒸馏 | 记忆管理 + 技能学习 | **互补**：SESA 可视为把 MemSkill 落到搜索自进化场景 |
| 技能来源 | 出题-解题失败蒸馏 | 通用记忆提取 | **来源不同**：SESA 用边界失败，MemSkill 更通用 |

| 对比维度 | 本文 (SESA) | VaG | 差异分析 |
|----------|-----------|----------|----------|
| 核心问题 | 如何持续进化 + 记忆技能 | 如何治理技能准入 | **互补**：SESA 管「生成」，VaG 管「准入」 |
| 方法范式 | 自博弈 + 蒸馏 + 记忆闭环 | 三评审器 + 边际增益门控 | **可组合**：SESA 蒸馏出的技能可送进 VaG 门做准入治理 |
| 关注点 | 提升能力 | 防止污染 | **前瞻 vs 防御**：两篇合起来是完整生命周期 |

| 对比维度 | 本文 (SESA) | SSO | 差异分析 |
|----------|-----------|----------|----------|
| 核心问题 | 从零生成技能库 | 无 GT 优化已有技能 | **生成 vs 优化**：SESA 造技能，SSO 优化技能 |
| 信号来源 | 自博弈失败蒸馏 | LLM judge 两两比较 | **不同**：SESA 用失败，SSO 用成对偏好 |
| 演进关系 | 技能生成线 | 技能优化线 | **相交**：可串联——SESA 生成后用 SSO 优化 |

### 位置定位
- **本文在领域中的位置**：自进化搜索 agent 的「出题-解题-记忆」集成创新者，把自博弈和能力前沿塑造引入技能记忆场景。
- **与已有论文的演进关系**：技能自进化线从「如何蒸馏技能」（Trace2Skill/SKILL-KD）→「如何优化技能」（SSO）→「如何治理技能」（VaG）→「如何从零自进化技能」（本文 SESA）。SESA 位于「技能生成」端。
- **后续研究方向**：① SESA 蒸馏的技能接入 VaG 门做准入治理，防累积污染；② 用 SSO 对 SESA 生成的技能做无 GT 优化；③ 与 SkillEvolBench 结合，量化评估 SESA 的演化质量。

## 我的评价

**7.8/10** — 「出题-解题-记忆」闭环 + 钟形奖励前沿塑造是对自进化停滞问题的有效工程解法，失败蒸馏 + 记忆预置闭环完整，跨 5 模型一致提升。局限在领域单一、缺技能治理，但作为自进化搜索 agent 的集成创新价值扎实。

## 相关论文
- [[MemSkill_Learning_and_Evolving_Memory_Skills_for_Self-Evolving_Agents|MemSkill]] — 相关：记忆技能通用框架
- [[When_Self-Evolution_Backfires_Pre-Commit_Gating_against_Skill_Contamination|When Self-Evolution Backfires (VaG)]] — 互补：技能准入治理
- [[Self-Supervised_Skill_Optimization|SSO]] — 互补：GT-free 技能优化
- [[SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills|SkillEvolBench]] — 相关：技能演化评估

## 外部资源
- [arXiv](https://arxiv.org/abs/2607.29468)
- [PDF](https://arxiv.org/pdf/2607.29468)