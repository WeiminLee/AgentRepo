---
date: "2026-08-07"
paper_id: "arXiv:2608.05245"
title: "Search2Skill: Skill Distillation Beyond Knowledge Boundaries Via Rubric-Based Reinforcement Learning"
authors: "Muyang Ye, Tian Lan, Feihu Jiang, Yongshi Ye, Wuyunsiqin, Bin Zhu, Qianghuai Jia, Zhao Xu, Weihua Luo, Ye Wang, Jinyang Zhang, Longyue Wang, Lingfeng Bao"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - skill-acquisition
  - skill-distillation
  - reinforcement-learning
  - rubric-reward
  - self-evolving
  - 技能蒸馏
  - 技能检索
quality_score: "8.2/10"
created: "2026-08-07"
updated: "2026-08-07"
status: analyzed
---

# Search2Skill: Skill Distillation Beyond Knowledge Boundaries Via Rubric-Based Reinforcement Learning

## 基础信息
- **论文ID**：arXiv:2608.05245
- **作者**：Muyang Ye, Tian Lan, Feihu Jiang, Yongshi Ye, Wuyunsiqin, Bin Zhu, Qianghuai Jia, Zhao Xu, Weihua Luo, Ye Wang, Jinyang Zhang, Longyue Wang, Lingfeng Bao
- **机构**：--（Tencent/微信团队等，corr. Jinyang Zhang, Longyue Wang, Lingfeng Bao）
- **发布时间**：2026-08-05
- **会议/期刊**：arXiv (cs.AI)
- **链接**：[arXiv](https://arxiv.org/abs/2608.05245) | [PDF](https://arxiv.org/pdf/2608.05245)

## 摘要

### 英文摘要
Reusable skills, which encapsulate the procedural knowledge required to solve real-world professional tasks, offer LLM-based agents a path toward self-evolution in expert domains. Existing self-evolving skill methods construct skills internally from the model's parametric knowledge or trajectories, and are therefore bounded by what the model already knows. However, the domain conventions and standard procedures underlying professional skills often lie beyond this boundary and are hard to elicit from the agent alone. To address this issue, we therefore propose a novel framework, Search2Skill, that automatically identifies the agent's capability gaps, searches external sources to address them, and distills the retrieved evidence into structured, reusable skills. Specifically, Search2Skill is optimized by a rubric-based reinforcement learning scheme that jointly improves when to search, how to search, and how to generate skills. Experiments on eight expert-level domains from three benchmarks show that Search2Skill consistently outperforms both search-augmented and trajectory-based skill-learning baselines under both streaming and held-out evaluation protocols. Further analyses show that the gains arise from skill abstraction rather than raw retrieved evidence, and that the acquired skills transfer across model scales.

### 中文翻译
可复用技能封装了解决真实专业任务所需的程序性知识，为 LLM agent 提供了在专家领域自进化的路径。但现有自进化技能方法都**从模型参数化知识或轨迹内部**构造技能，因此**受限于模型已知的边界**。然而专业技能背后的领域惯例和标准流程往往越出这个边界，难以仅靠 agent 自己引出。作者提出 **Search2Skill**：自动识别 agent 的能力缺口（capability gaps）、搜索外部来源补齐、再把检索到的证据蒸馏成结构化可复用技能。关键是用**基于 rubric 的强化学习**（rubric-based RL）联合优化三件事：**何时搜索、怎么搜索、怎么生成技能**。在三个基准的 8 个专家级领域上，Search2Skill 在流式（streaming）和留出（held-out）两种评估协议下都一致超过搜索增强与基于轨迹的技能学习基线。进一步分析显示：增益来自**技能抽象**而非原始检索证据，且获得的技能可跨模型规模迁移。

## 1. 解决什么问题？

### 背景
专业领域（法律、哲学、管理等）的 agent 需要特定程序性知识。可复用技能让 agent 自进化——把经验沉淀成技能再复用。但现有自进化技能方法（SkillOpt、EvolveR、Trace2Skill 等）构造技能时**只用模型自己的参数知识或轨迹**，这就画了一道"知识边界"：**模型不知道的领域惯例/标准流程，永远造不出来**。作者的初步研究也验证：模型大体上能预判自己的失败，但把这个缺口补上就能提高自进化天花板。

### 问题是什么
核心问题是**知识边界（knowledge boundary）**：
1. 专业技能的领域惯例/标准程序往往**越出模型的参数知识**，靠内部反刍无法引出。
2. 现有方法要么从不外部搜索（轨迹/参数内构造），要么搜索了但**没有把检索证据蒸馏成可复用技能**，导致每次都要重新搜。
3. 更关键的是**三个决策需要联合优化**：何时该搜（别过度搜、也别自信硬答）、怎么搜（查询要抽象、要能带来证据增益）、怎么生成技能（要可复用、要忠实于证据而非幻觉）——传统的单结果奖励（GRPO 只奖励最终成功）无法区分这三个决策的各自贡献，造成信用分配（credit-assignment）问题。

## 2. 用了什么方法？

### 核心思想
Search2Skill 把 agent 的自进化循环打开一个**外部出口**：推理时识别能力缺口 → 触发外部搜索 → 把检索证据蒸馏成结构化技能 → 技能写回库被后续复用。并用**基于 rubric 的 RL**给"何时搜/怎么搜/怎么造技能"三个决策分别打分，解决信用分配。一句话：**不靠模型硬想，靠"识别缺口 + 外部搜索 + 蒸馏"把技能库越做越大，且每一步都用专门的奖励校准。**

### 方法架构
论文框架图（Figure 1 / 3）：

![[2608.05245_x1.png|800]]

> 图1：Search2Skill 总览。agent 推理 → 识别能力缺口 → 触发搜索/浏览 → 蒸馏检索证据为结构化技能 → 写回技能库，被当前与后续问题复用。

闭环流程：

```mermaid
graph LR
    A[问题 q + 技能库 M] --> B[Policy π<br/>决策: 套技能/运行代码/外部搜索/直接答]
    B -->|识别能力缺口| C[搜索/浏览外部源]
    C --> D[蒸馏证据 → 结构化技能 s]
    D --> E[技能库 M ← M ∪ {s}]
    E --> A
    B -->|无缺口| F[直接推理作答]
```

### 关键创新
1. **越过知识边界的技能蒸馏（核心洞见）** — 现有自进化方法从参数/轨迹内构造技能（受限于已知），Search2Skill 把外部搜索证据**蒸馏成技能**，让 agent 获得"自己不知道"的领域惯例。这是对 SkillOpt/EvolveR/Trace2Skill 内部路线的一次"外部化"升级。
2. **基于 rubric 的三分奖励（解决信用分配）** — 用三个专用奖励项分别监督三个决策：
   - **R_when（探索必要性）**：组内对比门（group-contrastive gate）——探索子集 vs 直接答子集的准确率差 Δ，超过阈值 τ₀ 才给质量奖励，低于 -τ₀ 给直接答奖励，否则不给。**防止过度搜索**（消融显示去掉它搜索率飙到 96.6%）。
   - **R_search（搜索质量）**：LLM-as-Judge 按"查询抽象度 + 证据增益"评分，差查询打 0–0.3 折扣。
   - **R_skill（技能生成）**：执行复用分 s_reuse（相对直接推理的准确率增益）+ 忠实接地分 s_ground（faithful grounding，防幻觉）。
   - 组合：`R = clip(λa·R_base + λc·sᶜ)`，λa=0.7、λc=0.3。
3. **技能抽象 vs 原始证据** — 分析显示增益来自把检索证据**抽象成技能**而非直接喂原始证据（技能可复用、去冗余、组织成流程）。
4. **跨执行器迁移** — 8B 模型挖的技能库，0 额外生成直接给 4B/14B 执行器用仍有提升，证明技能捕获的是**可复用的程序性知识而非模型特定行为**。

## 3. 实验怎么设计的？

### 数据集
- **SuperGPQA**（专家级多选）：选用 Math、Management、Science 三个领域。
- **MMLU-Pro**：选用 Law、Philosophy、History 三个领域。
- **EvoAgentBench**（技能复用基准）：选用 OmniMath、LiveCodeBench 两个 QA 数据集（仅留出协议）。
- 共 **8 个专家级领域 / 3 个基准**。基座模型 Qwen3-4B / Qwen3-8B（训练+RL）。

### 基线方法
- **搜索增强**：Direct Inference（无技能无搜索）、Search Agent、Search Agent(train)。
- **技能学习**：ReasoningBank、Memp、Trace2Skill、SkillOpt、SkillOpt(32B)、EvolveR(train)。

### 评估指标
- 准确率（Avg over 领域），流式（streaming）与留出（held-out）两种协议。
- 流式：动态蒸馏，技能在答题过程中生成并复用。
- 留出：在 collection 集挖技能、在 held-out 测试题复用（测内在可复用性）。

### 主要结果
**流式（Qwen3-8B，Avg over 6 领域）**：
| 方法 | Avg |
|------|-----|
| Direct Inference | 51.4 |
| Search Agent(train) | 57.7 (+6.3) |
| EvolveR(train) | 57.4 (+6.0) |
| **Search2Skill(train)** | **60.7 (+9.3)** |

**留出（Qwen3-8B，Avg）**：
| 方法 | Avg |
|------|-----|
| Direct Inference | 52.7 |
| ReasoningBank | 52.9 |
| Memp | 55.0 |
| SkillOpt(32B) | 55.1 |
| **Search2Skill(train)** | **59.3 (+6.6)** |

- 流式和留出协议下都一致超过搜索增强与技能学习基线。
- 跨执行器：8B 挖的技能库在 4B 执行器 +4.1%、14B 执行器 +3.5%，超所有基线。

## 4. 消融实验与结论

### 消融设计
在留出设置（Math/History/Law）上逐个去掉三个 rubric 奖励 + 只留任务奖励（Table 4）：

### 关键结论
| 变体 | Avg | 搜索率 |
|------|-----|--------|
| 完整 Search2Skill | **60.7** | 65.9% |
| 去 R_when | 56.9 (-3.8) | **96.6%** |
| 去 R_search | 58.9 (-1.8) | 70.2% |
| 去 R_skill | 57.6 (-3.1) | 72.1% |
| 去全部（只留 R_base） | 56.7 (-4.0) | 57.8% |

1. **三个 rubric 奖励互补**：逐个去掉都降，只留任务奖励掉最多（-4.0%）。
2. **R_when 贡献最大**：去掉后搜索率飙到 96.6%、准确率 -3.8%——无节制的搜索浪费 token 在简单问题上、产出低质量技能，反而伤害后续问题。
3. **增益来自技能抽象而非原始检索证据**：Table 3 对比显示抽象技能优于原始证据。
4. **技能跨模型迁移**：技能捕获的是可复用程序性知识，非模型特定行为。

## 5. 借鉴价值

### 对该领域的贡献
把"技能自进化"从**模型内部（参数/轨迹）**推进到**越过知识边界**：agent 通过"识别能力缺口 + 外部搜索 + 蒸馏技能 + 写回复用"获得自己原本不知道的领域惯例。对用户研究的 skill 库建设，这是**技能获取/自进化侧**的重要补充——回答了"技能库怎么越界增长、怎么保证每个技能忠实于证据而非幻觉"。

### 横向对比
- 相比 **SkillOpt / EvolveR / Trace2Skill**（从模型内部轨迹/参数构造技能）：Search2Skill 引入**外部搜索**作为技能来源，突破知识边界；且用 rubric 奖励解决"何时搜/怎么搜/怎么造"的信用分配，而非只靠最终成功奖励。
- 相比 **Anything2Skill / DataCOPE**（外部知识/无监督验证器→技能）：Search2Skill 用 **RL 联合优化三个决策**，且强调"识别缺口才搜"的代价意识，比无差别编译更精致。
- 相比 **EvoClawBench**（skill 自进化的反证）：Search2Skill 用结构化 rubric 奖励正面支撑自进化有效，是与反证的对照。

### 局限性
- 领域限定问答型基准（SuperGPQA/MMLU-Pro/EvoAgentBench），未覆盖具身/多步交互。
- R_when 的组内对比门依赖同组 rollout 多样性，组坍缩到单一策略时不给奖励。
- 技能质量最终依赖 LLM-as-Judge（查询/接地评分是主观 rubric）。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[EvoClawBench_Can_Agents_Learn_Reusable_Skills_from_Their_Own_Runs|EvoClawBench]] — skill 自进化反证
- [[Anything2Skill_Compiling_External_Knowledge_into_Reusable_Skills_for_Agents|Anything2Skill]] — 外部知识→技能
- [[Unsupervised_Skill_Discovery_for_Agentic_Data_Analysis|Unsupervised Skill Discovery (DataCOPE)]] — 无监督技能发现
- [[SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills|SkillEvolBench]] — experience→skill 诊断基准

### 对比分析
| 对比维度 | 本文 (Search2Skill) | Anything2Skill | DataCOPE | 差异分析 |
|----------|------|-----------|-----------|----------|
| 核心问题 | 越过知识边界的技能蒸馏 | 外部知识如何编译成技能 | 无监督信号能否发现技能 | **Search2Skill 用 RL 优化"何时/怎么搜+造"** |
| 方法范式 | 能力缺口识别 + 外部搜索 + rubric RL | taxonomy 编译 + SkillBank | 无监督验证器 + 对比蒸馏 | RL-优化 vs 编译 vs 无监督 |
| 信号来源 | 外部搜索证据（越界） | 外部知识（编译） | 轨迹内部相对质量 | **Search2Skill 突破模型知识边界** |
| 实验设计 | 8 领域/3 基准/流式+留出 | qsv/GitHub-CLI | 2 基准/4-5 模型 | Search2Skill 强调跨执行器迁移 |
| 结论一致性 | 技能抽象+RL 校准有效 | 编译优于纯 RAG | 无监督信号足够 | **三者在"技能从哪来"上互补** |

### 位置定位
- **本文在领域中的位置**：技能**获取/自进化侧**的改进者（外部搜索 + RL 优化路线）。
- **演进关系**：技能形成（内部：SkillOptim/EvolveR）→ **越界获取（Search2Skill 外部搜索）** → 无监督发现（DataCOPE）→ 技能组合检索（SkillTrace/SkillZip），构成"技能生命周期"的完整闭环。
- **后续研究方向**：① 把 Search2Skill 的"能力缺口识别"接到 SkillTrace 的组合检索上，先判缺口再检索；② 与 DataCOPE 的无监督验证器结合，用对比信号替代 LLM-as-Judge 的接地评分；③ 把 rubric RL 的代价意识（R_when）推广到通用技能库增长。

## 我的评价

**8.2/10** — 以"越过知识边界的技能蒸馏 + 基于 rubric 的 RL 三分奖励"解决了现有自进化技能方法"内部受限"的盲区。R_when 的组内对比门（防过度搜索）是亮点，消融清晰（去 R_when 搜索率 96.6%/准确率-3.8%），跨执行器迁移证据有力。局限是问答型基准限定、主观 LLM-as-Judge 评分。

## 相关论文
- [[EvoClawBench_Can_Agents_Learn_Reusable_Skills_from_Their_Own_Runs|EvoClawBench]] — skill 自进化的反证，对照关系
- [[Anything2Skill_Compiling_External_Knowledge_into_Reusable_Skills_for_Agents|Anything2Skill]] — 外部知识→技能，互补
- [[Unsupervised_Skill_Discovery_for_Agentic_Data_Analysis|Unsupervised Skill Discovery (DataCOPE)]] — 无监督信号发现技能，对比路线
- [[SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills|SkillEvolBench]] — experience→skill 诊断基准

## 外部资源
- [论文链接](https://arxiv.org/abs/2608.05245)
- [PDF](https://arxiv.org/pdf/2608.05245)