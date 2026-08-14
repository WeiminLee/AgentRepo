---
date: "2026-08-07"
paper_id: "arXiv:2606.06416"
title: "Unsupervised Skill Discovery for Agentic Data Analysis"
authors: "Zhisong Qiu, Kangqi Song, Shengwei Tang, Shuofei Qiao, Lei Liang, Huajun Chen, Shumin Deng"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - trace-to-skill
  - skill-discovery
  - unsupervised-verifier
  - data-analysis
  - 无监督技能发现
quality_score: "7.8/10"
created: "2026-08-07"
updated: "2026-08-07"
status: analyzed
---

# Unsupervised Skill Discovery for Agentic Data Analysis

## 基础信息
- **论文ID**：arXiv:2606.06416
- **作者**：Zhisong Qiu, Kangqi Song, Shengwei Tang, Shuofei Qiao, Lei Liang, Huajun Chen, Shumin Deng
- **机构**：浙江大学（Deng/Qiao 等为此前 Scaling Generalist Data-Analytic Agents 团队）
- **发布时间**：2026-06-04
- **会议/期刊**：arXiv (cs.AI, cs.CL, cs.LG, cs.MA)
- **链接**：[arXiv](https://arxiv.org/abs/2606.06416) | [PDF](https://arxiv.org/pdf/2606.06416)

## 摘要

### 英文摘要
Inference-time skill augmentation provides a lightweight way to improve data-analytic agents by injecting reusable procedural knowledge without updating model parameters. However, discovering effective skills for data analysis remains challenging, as reliable supervision is expensive and success criteria vary across analytical formats. This raises the key question of how to discover reusable data-analysis skills from unlabeled exploration alone. We propose DataCOPE, an unsupervised verifier-guided skill discovery framework for data-analytic agents. DataCOPE derives verifier signals from the exploration trajectories and uses them to characterize relative quality or agreement among trajectories. It iteratively coordinates a Data-Analytic Agent for trajectory generation, an Unsupervised Verifier for signal extraction, and a Skill Manager for contrastive skill distillation. For report-style analysis, we instantiate the verifier as an Adaptive Checklist Verifier that derives task-specific criteria, scores reports by verifiable coverage, and iteratively refines the checklist. For reasoning-style analysis, we instantiate it as an Answer Agreement Verifier that groups trajectories by answer agreement and uses self-consistency as an auxiliary signal. We evaluate DataCOPE on report-style analysis from Deep Data Research and reasoning-style analysis from DABStep. Across both settings, DataCOPE consistently improves held-out performance over baselines. Averaged across four model settings, DataCOPE improves the mean score by 9.71% and 32.30% on report-style and reasoning-style tasks respectively.

### 中文翻译
推理时技能增强为数据分析智能体提供了一条轻量级的改进路径：注入可复用的程序性知识而不更新模型参数。然而，为数据分析发现有效技能依然困难——可靠的监督信号成本高昂，且不同分析格式的成功判据各不相同。核心问题是：**能否仅从无标注的探索轨迹中自动发现可复用的数据分析技能？** 本文提出 **DataCOPE**，一个面向数据分析智能体的无监督验证器引导技能发现框架。DataCOPE 从探索轨迹中推导验证器信号，用它们刻画轨迹间的相对质量或一致性，并迭代协调三部分：**Data-Analytic Agent**（采样轨迹）、**Unsupervised Verifier**（提取信号）、**Skill Manager**（对比式技能蒸馏）。对开放式报告型分析，验证器实例化为 **Adaptive Checklist Verifier**——推导任务专属判据、按可验证覆盖度给报告打分、并迭代精炼清单；对固定答案推理型分析，实例化为 **Answer Agreement Verifier**——按答案一致性分组，以自洽性作辅助信号。在 Deep Data Research（报告型）与 DABStep（推理型）上评估，DataCOPE 在两种设定下都一致提升留出性能；平均四种模型设定，报告型与推理型任务分别提升均值 9.71% 与 32.30%。

## 1. 解决什么问题？

### 背景
数据分析智能体（完成数据检查、工具调用、假设探索、报告生成等）很难用固定管线覆盖千变万化的任务。**推理时技能增强**是一种轻量替代：把可复用的程序性知识以 skill 形式注入 agent，不改参数就能让它适应不同任务。但难点在于——**这些 skill 从哪来？** 现有技能合成/精炼方法普遍依赖"可观测的质量信号"（成功示范、失败案例、人类反馈），这在数据分析场景下成本极高。

### 问题是什么
有两个根本障碍让数据分析技能无法像其他领域那样靠监督信号发现：
1. **可靠监督成本极高**：数据分析任务的标注者要理解任务目标、检查数据资源、评估分析过程与产出是否被数据支撑——不是查一个短答案那么简单。
2. **成功判据因分析格式而异**：推理型任务看最终答案对不对；开放式报告型任务看报告完整性、证据支撑、分析洞见——不存在一个通用信号能可靠比较不同格式的无标注轨迹。

作者的切入点是：**与其依赖外部监督，不如从 agent 自己的探索轨迹里"无监督地"挖出验证信号**。这些信号不直接判定轨迹对错，而是刻画轨迹间的相对质量或一致性，从而提供技能发现所需的对比证据。

## 2. 用了什么方法？

### 核心思想
**无监督验证器引导的技能发现**。不靠标注轨迹，而是用一个"无监督验证器"从探索轨迹里提取相对质量/一致性信号，把轨迹组织成对比组（高分组 vs 低分组、不同答案簇），再由 Skill Manager 从对比中蒸馏出可复用技能。一句话：**没有老师，就让学生在同类学生之间比高低，从"谁更靠谱"里提炼出可复用的程序性经验。**

### 方法架构
论文框架图（Figure 2）：

![[2606.06416_x1.png|800]]

> 图1：监督式技能发现需要昂贵的数据标注；DataCOPE 改为从无标注探索轨迹中推导任务自适应验证器信号，再蒸馏成可复用技能。

![[2606.06416_x2.png|800]]

> 图2：DataCOPE 框架总览。Data-Analytic Agent 在当前技能下从未标注探索集采样轨迹；无监督验证器推导信号并按对比分组（无金标/无成功标签）；Skill Manager 对比分组轨迹蒸馏可复用流程并迭代创建/更新技能。报告型任务用 Adaptive Checklist Verifier（任务专属清单打分 + 报告&清单技能双精炼）；推理型任务用 Answer Agreement Verifier（答案聚类 + 自洽性估计）。

闭环流程：

```mermaid
graph LR
    A[当前技能 S^(r)] --> B[Data-Analytic Agent<br/>采样 N 条探索轨迹]
    B --> C[Unsupervised Verifier<br/>提取相对质量/一致性信号]
    C --> D[组织成对比组 G^(r)<br/>高分组 vs 低分组 / 答案簇]
    D --> E[Skill Manager<br/>对比式技能蒸馏]
    E --> A
    C --> F[报告型: Adaptive Checklist Verifier<br/>任务专属清单打分 + 迭代精炼]
    C --> G[推理型: Answer Agreement Verifier<br/>答案聚类 + 自洽性辅助]
```

### 关键创新
1. **无监督验证器信号（核心洞见）** — 不依赖金标/成功标签，用"轨迹间相对质量或一致性"作为对比证据。这是对 SKILL-DISCO/Trace2Skill 依赖质量信号路线的一次无监督化改造。
2. **双验证器实例化** — 报告型用 **Adaptive Checklist Verifier**（自适应清单：任务专属清单打分 + 反方向精炼清单技能，缓解 agent 对清单过拟合）；推理型用 **Answer Agreement Verifier**（答案聚类 + 自洽性辅助，避免"多数簇是错的"陷阱）。
3. **对比式清单精炼（反过拟合）** — 用低分报告反向更新 Checklist Agent 技能，让清单越来越有判别力，防止 agent 刷高验证分而报告质量没真提升——这是"验证器与被验证者博弈"的实用设计。
4. **跨模型迁移 + 零标注成本** — 技能由 Qwen 生成、在 Claude/GPT/DeepSeek/Qwen 上都一致有效，且零标注即达竞争性能。

## 3. 实验怎么设计的？

### 数据集
- **Deep Data Research（报告型）**：含 MIMIC（医疗）、GLOBEM（环境）、10-K（金融）三个子数据集，要求 agent 产出完整分析报告。
- **DABStep（推理型）**：固定答案的数据推理任务，分 Easy/Hard/All 三档。
- 两数据集均按 1:3 划分 $\mathcal{D}_{explore}$ 与 $\mathcal{D}_{test}$。

### 基线方法
- **No Skill**：基础 agent 不带技能。
- **Skill Creator**（Anthropic 基线）：用 Claude Code + Skill Creator 技能，在同样数据访问权限下从探索轨迹造技能。
- 基座模型：Claude-Sonnet-4.6 / 4.5、GPT-5.2、DeepSeek-V4-Pro、Qwen3.5-397B-A17B。

### 评估指标
- **报告型**：Sample-Averaged Accuracy 与 Item-Averaged Accuracy（用 GPT-5-mini 当 judge，按清单项可验证覆盖度打分）。
- **推理型**：Overall Accuracy。

### 主要结果
**报告型（Deep Data Research）Overall Avg.**：

| 模型 | No Skill | Skill Creator | DataCOPE |
|------|---------|--------------|----------|
| Claude 4.5 Sonnet | 51.68 | 53.90 | **57.50** |
| GPT-5-2 | 48.34 | 51.20 | **55.22** |
| DeepSeek-V4-Pro | 51.08 | 53.75 | **57.83** |
| Qwen3.5-397B-A17B | 38.45 | 46.51 | **57.84** |
| **平均** | 47.39 | 51.34 | **57.10** |

**推理型（DABStep）All Acc.**：

| 模型 | No Skill | Skill Creator | DataCOPE |
|------|---------|--------------|----------|
| Claude 4.5/4.6 | 37.18–41.13 | 53.26 | **62.13** |
| GPT-5-2 | 27.71 | 52.56 | **61.83** |
| DeepSeek-V4-Pro | 13.70 | 46.65 | **58.97** |
| Qwen3.5-397B | 37.97 | 54.44 | **62.82** |
| **平均** | 29.14 | 51.73 | **61.44** |

- 报告型平均从 47.39% → 57.10%（+9.71%）；
- 推理型平均从 29.14% → 61.44%（+32.30%），Hard 档提升尤其显著。

## 4. 消融实验与结论

### 消融设计
- **报告型验证器（10-K）**：去清单精炼（CR）、去任务专属清单（TS）、去整个 Checklist Agent 三档。
- **推理型验证器（DABStep）**：去自洽性（SC）、去答案聚类（AC）、全部轨迹直接用。
- **技能粒度**：DABStep 分 1/2/3/6/9 个技能。
- **Data-Analytic Agent 替换**：用 GPT-5.2/DeepSeek 生成轨迹再跨模型评估。
- **标签效率**：给 Skill Creator 加 0/1/2/3/全部监督轨迹对比。
- **成本**：固定 15 轮交互预算下对比 token 消耗与精度。

### 关键结论
1. **验证器组件是技能发现的胜负手**：去掉 Checklist Agent 让 10-K 从 67.12% 掉到 53.32%（纯轨迹探索反馈不足）；去掉答案聚类让 DABStep 从 62.82% 掉到 47.93%（单靠自洽性有害，因为多条轨迹可能收敛到同一个错误答案）。
2. **迭代精炼有效但非单调**：第二轮迭代普遍提升，第三轮在 10-K/GLOBEM 上递减甚至负增益，MIMIC 仍再提升——清单分可作为"该不该采纳这次技能更新"的在线诊断信号。
3. **答案聚类提供主信号，自洽性是辅助**：聚类负责反"误导性共识"，自洽性估每个簇的可靠性，二者缺一不可。
4. **技能粒度要适中**：DABStep 用 9 个细分技能最优（62.82%），2-3 个反而比 1 个差——不够细盖不住多样推理模式，也不够广给不出通用指导。
5. **零标注已具竞争力**：DABStep 上零标注 62.82% 优于 1 条监督轨迹，接近 2-3 条监督；全监督 72.19% 仍占优，说明固定答案任务监督仍有益。
6. **技能降 token**：Claude Code 无技能 241,275 token/44.0% 精度 → 有技能 64,157/64.0%（省 73.4%）；Qwen ReAct 同样大幅下降。

## 5. 借鉴价值

### 对该领域的贡献
把 **trace→skill / skill discovery** 推到"无监督"前沿：证明**验证器信号（相对质量/一致性）可以替代昂贵监督**来发现可迁移技能。它回答了一个关键问题——"当没有成功标签、没有偏好日志、没有人类反馈时，还能不能从轨迹里提炼技能？"答案是能，靠让 agent 自己生成的轨迹之间互相"比高低"。对用户研究的 trace→skill 课题，这是**无监督分支**的代表作。

### 横向对比
- 相比 **SKILL-DISCO / Trace2Skill**（依赖质量信号/偏好区分轨迹）：DataCOPE 用无监督验证器从轨迹内部挖信号，省掉标注。
- 相比 **Evidence Over Plans / SPARK**（强调用环境实证后验蒸馏技能）：DataCOPE 没有环境验证器，而是用"轨迹间相对质量/一致性"作为替代信号——两者都质疑"先验/监督"路线，但 SPARK 走向环境接地，DataCOPE 走向无监督对比。
- 相比 **EvoClawBench**（反证 skill 自进化可能失效）：DataCOPE 用结构化验证器信号正面支撑了自进化的有效性，是与反证的对照。

### 局限性
- **领域限定数据分析**：验证器两种实例化（清单/答案聚类）针对报告型与推理型分析，通用性待验证。
- **验证器信号是间接的**：相对质量/一致性不等于正确性，多数簇错的场景仍有风险（自洽性仅作辅助）。
- **报告型零标注仍弱于全监督尤其显著**：10-K 上虽超监督基线，但作者承认报告型"少量监督反馈不足"。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SKILL-DISCO]] — agent trace→技能（监督/模式挖掘）
- [[Evidence_Over_Plans_Online_Trajectory_Verification_for_Skill_Distillation|Evidence Over Plans (SPARK)]] — 环境接地验证蒸馏
- [[Anything2Skill_Compiling_External_Knowledge_into_Reusable_Skills_for_Agents|Anything2Skill]] — 外部知识→技能
- [[EvoClawBench_Can_Agents_Learn_Reusable_Skills_from_Their_Own_Runs|EvoClawBench]] — skill 自进化反证

### 对比分析
| 对比维度 | 本文 (DataCOPE) | SKILL-DISCO | Evidence Over Plans | 差异分析 |
|----------|------|-----------|-----------|----------|
| 核心问题 | 无监督信号能否发现数据分析技能 | 如何从 trace 蒸馏技能 | 技能是否被环境证据接地 | **DataCOPE 是无监督分支，回答"无标签行不行"** |
| 方法范式 | 无监督验证器 + 对比蒸馏 | 模式挖掘+编译 | PDI 在线干预+后验蒸馏 | 监督/环境/无监督三条验证路线 |
| 实验设计 | 2 基准/4-5 模型/标签效率/成本 | 任务成功率 | 86 可运行任务 | DataCOPE 强调零标注与跨模型 |
| 结论一致性 | 无监督信号足够发现可迁移技能 | 轨迹可蒸馏 | 后验>先验 | **三者共同支撑"技能蒸馏可行"，分歧只在信号来源** |

### 位置定位
- **本文在领域中的位置**：trace→skill 的**无监督验证器路线的开创者（数据分析领域）**。
- **与已有论文的演进关系**：SKILL-DISCO（监督轨迹）→ SPARK（环境实证）→ **DataCOPE（无监督对比）**，形成"信号从哪来"的三种回答。用户库里另侧 SigLeak/RedAct 是安全反面，DataCOPE 是"无监督能挖多少"的正面补充。
- **后续研究方向**：① 把 DataCOPE 的无监督验证器与 W2S 的 RWSA 可执行运行时规格结合——用验证器信号驱动的技能表示；② 与 SPARK 的 PDI 对比，看"无监督相对质量"能否替代"环境实证"作为技能质量门控；③ 将清单反过拟合机制推广到通用 skill 库管理。

## 我的评价

**7.8/10** — 以"无监督验证器信号替代昂贵监督"的洞见 + 双验证器实例化（清单/答案聚类），把 skill discovery 推进到零标注前沿；跨模型一致生效和 73.4% token 节省很有说服力。局限是领域限定数据分析、验证器信号间接（多数簇错时有风险）。

## 相关论文
- [[SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SKILL-DISCO]] — 监督 trace→技能，被无监督化的对象
- [[Evidence_Over_Plans_Online_Trajectory_Verification_for_Skill_Distillation|Evidence Over Plans (SPARK)]] — 环境实证验证蒸馏，对比路线
- [[Anything2Skill_Compiling_External_Knowledge_into_Reusable_Skills_for_Agents|Anything2Skill]] — 技能来源扩展，互补
- [[EvoClawBench_Can_Agents_Learn_Reusable_Skills_from_Their_Own_Runs|EvoClawBench]] — skill 自进化反证，对照关系

## 外部资源
- [论文链接](https://arxiv.org/abs/2606.06416)