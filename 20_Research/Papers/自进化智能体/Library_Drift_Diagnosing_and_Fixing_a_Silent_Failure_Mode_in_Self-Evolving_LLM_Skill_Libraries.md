---
date: "2026-08-04"
paper_id: "2605.19576"
title: "Library Drift: Diagnosing and Fixing a Silent Failure Mode in Self-Evolving LLM Skill Libraries"
authors: "Xing Zhang, Yanwei Cui, Guanghui Wang, Ziyuan Li, Wei Qiu, Bing Zhu, Peiyang He"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - 技能库
  - 故障模式
quality_score: "8.5/10"
related_papers: []
created: "2026-08-04"
updated: "2026-08-04"
status: analyzed
---

# Library Drift: Diagnosing and Fixing a Silent Failure Mode in Self-Evolving LLM Skill Libraries

## 基础信息
- **论文ID**：2605.19576
- **作者**：Xing Zhang, Yanwei Cui, Guanghui Wang, Ziyuan Li, Wei Qiu, Bing Zhu, Peiyang He
- **机构**：--
- **发布时间**：2026-05-19 (v1), 2026-07-29 (v3)
- **会议/期刊**：arXiv preprint
- **分类**：cs.AI (Artificial Intelligence), cs.CL (Computation and Language), cs.SE (Software Engineering)
- **链接**：[arXiv](https://arxiv.org/abs/2605.19576) | [PDF](https://arxiv.org/pdf/2605.19576)

## 摘要

### 英文摘要

Self-evolving skill libraries face a silent failure mode we term *library drift*: unbounded skill accumulation without outcome-driven lifecycle management causes retrieval degradation, false-positive injections, and performance stagnation. Recent evaluation confirms the symptom (LLM-authored skills deliver +0.0pp gain while human-curated ones deliver +16.2pp (SkillsBench)), yet the underlying mechanism has not been isolated. We provide (1) a reproducible trigger: ablations that isolate drift: one disables skill injection (flat floor, +0.002), one imposes premature retirement (active harm, -0.019); (2) trace-level diagnostics: an append-only evidence log with per-skill contribution scores, attribution verdicts, and router engagement metrics that make the failure visible before it reaches end-task scores; and (3) a verified fix: a minimal governance recipe (outcome-driven retirement + bounded active-cap + meta-skill authoring prior) that lifts held-out pass@1 from a 0.258 baseline to a late-window mean of 0.584 (rolling gain +0.328) on MBPP+ hard-100 over 100 rounds. Eight ablations decompose which governance mechanisms are load-bearing and which are subsumed, providing a concrete playbook for diagnosing library drift in any self-evolving agent.

### 中文翻译

自进化技能库面临一种我们称之为"library drift"（库漂移）的无声故障模式：无限制的技能积累，缺乏基于结果的周期管理，导致检索退化、误正向注入和性能停滞。最近的评估确认了这一症状（LLM 编写的技能带来 +0.0pp 增益，而人工精选的技能带来 +16.2pp 增益），但其底层机制尚未被分离。本文提供了：(1) 可复现的触发条件：通过消融实验隔离漂移——一个禁用技能注入（平坦地板，+0.002），一个施加过早退休（主动伤害，-0.019）；(2) 追踪级诊断：仅追加的证据日志，包含每个技能的贡献分数、归因裁决和路由器参与度指标，使故障在影响终端任务分数之前就可见；(3) 经过验证的修复方案：最小的治理配方（基于结果的退休 + 有界活跃容量 + 元技能创作先验），将保留集 pass@1 从 0.258 基线提升至 0.584 的晚期窗口均值（滚动增益 +0.328），在 MBPP+ hard-100 上运行 100 轮。8 项消融实验分解了哪些治理机制是承重的、哪些是可被取代的，为诊断任何自进化智能体中的库漂移提供了具体操作指南。

## 1. 解决什么问题？

### 背景

自进化智能体（Self-evolving LLM Agents）是一个很有前景的方向：让大语言模型在完成任务的过程中，把成功经验写成可复用的"技能"（skill）存起来，以后遇到类似任务时直接调用，避免每次从零思考。Voyager（Minecraft 中的智能体）是这类系统的先驱，后续出现了 ExpeL、AutoManual、CASCADE、AutoSkill 等一系列工作。这类系统的核心假设是"滚雪球效应"：每解决一个任务就沉积一个技能，技能越多，解决未来任务越快。

然而，SkillsBench 基准测试揭示了一个令人震惊的事实：**LLM 自己写的技能带来的收益是 +0.0 个百分点**（即完全没有提升），而人工编写的技能能带来 +16.2 个百分点的提升。一个更广泛的调研（覆盖 20+ 系统）报告称，生命周期管理（版本控制、冲突检测、废弃管理）在这些系统中"基本被忽视"。

### 问题是什么

这篇论文要回答的核心问题是：**为什么 LLM 自己写的技能库无法带来性能提升？** 或者更具体地说，当技能库不断增长时，到底发生了什么故障？

作者识别出一种特定的故障模式——**library drift（库漂移）**：随着技能不断积累，但缺乏质量管控，导致：

1. **检索退化**（Retrieval degradation）：技能库无限膨胀，检索时近似的、重复的、过时的技能挤占了有用技能的空间，路由器难以选出正确技能
2. **误正向注入**（False-positive injection）：过时的技能被注入到求解器中，误导求解器，但因为不产生显式错误信号，故障悄无声息
3. **性能停滞**（Performance stagnation）：技能库在增长，但智能体的表现不再提升，甚至可能低于不使用任何技能的基线

这个故障是"无声的"（silent）：终端任务指标（如 pass@1）是缓慢下降的，没有报错，没有异常，让开发者误以为是"任务太难了"或"模型随机性"。

现有方法为什么搞不定？因为大多数系统只关注技能如何生成（synthesis），而完全忽略了技能如何管理（lifecycle management）。技能一旦被写进库，就永远留在那里，没有版本控制、没有质量评估、没有废弃机制。技能库不是在"进化"，只是在"堆积"。

## 2. 用了什么方法？

### 核心思想

**瓶颈不在"写技能"，在"管技能"**。作者提出了一个叫 **Ratchet** 的治理框架，核心是三个机制：基于结果淘汰低效技能、限制技能库上限、以及用元技能模板约束技能创作风格。这三者组合起来，将同一个冻结 LLM 的性能从 +0.002 提升到 +0.328。

### 方法架构

![[pipeline_hero_page1.png|800]]

> 图1：Ratchet 循环以及库漂移的诊断与修复位置。推理阶段（顶部）：每个任务经过 Router -> Solver -> Grader -> Capsule 流程。记忆层（中间）：Skill Bank（技能库）、Meta-Skill（元技能）、Evidence Log（证据日志）。反思阶段（底部）：Critic 产生归因裁决（诊断信号）；Curator 淘汰低效技能并执行有界容量限制（修复方案）。如果没有基于结果的淘汰和有界容量限制，技能库会无限增长，导致库漂移。

**Ratchet 系统架构详解**：

Ratchet 是一个单智能体循环，固定的 LLM（Claude Opus 4.7）在整个过程中负责编写、检索、管理、淘汰自己的技能。每轮循环包含五个阶段：

1. **Eval（评估）**：在保留集上测试当前活跃技能的效果
2. **Train（训练）**：在训练集上运行相同流程，产生失败案例
3. **Critic（批评者）**：对每个失败案例，由 LLM 判断注入的技能是"有帮助"、"有害"还是"无关"
4. **Synthesizer（合成器）**：将失败案例按模式聚类（≥3 个同类失败触发新技能编写），在元技能指导下编写新技能
5. **Curator（策展人）**：计算每个技能的贡献分数，淘汰低效技能，控制技能库容量

### 关键创新

1. **明确定义和可复现触发库漂移** — 首次给出 library drift 的操作性定义，并通过两个消融实验（A1：无技能注入；A4：过早退休）从两侧框定了这种故障模式，证明它既可以被观察到，也可以被复现。A1 证明了技能必须被注入到求解器中才能起作用（+0.002），A4 证明了糟糕的治理比没有治理还差（-0.019）。

2. **追踪级诊断系统** — 提出三个互补的诊断信号，能在故障影响终端指标之前就暴露问题：每技能贡献分数（$\hat{c}(s)$）、归因裁决（helped/hurt/neutral）、路由器参与度（router engagement）。这些信号不是事后分析工具，而是早期预警系统。

3. **最小治理配方（Ratchet）** — 只用了三个机制就阻止了库漂移：基于结果的退休（outcome-driven retirement）、有界活跃容量（bounded active-cap）、元技能创作先导（meta-skill authoring prior）。其中元技能是最重要的单一组件（去掉它损失 43% 增益），且显式去重（dedup）是多余的——元技能本身就提供了足够的风格一致性。

4. **非发散性理论保证** — 给出了理论保证（Proposition 1）：在有界活跃容量 C 和退休阈值 $\tau$ 下，期望 pass@1 不可能漂移到低于无技能基线的 $\tau + \epsilon + C\delta$ 范围之外。

### 数学公式（Markdown LaTeX）

**库漂移的操作性定义**：
$$\mathbb{E}[\text{pass@1} \mid \mathcal{S}_t] < \mathbb{E}[p_0]$$

其中 $\mathcal{S}_t$ 是第 $t$ 轮的活跃技能集，$p_0$ 是没有技能时的通过率。当某个 $t>0$ 时刻上式成立，即发生了库漂移。

**每技能贡献分数**：
$$\hat{c}(s) = \frac{\text{successes}(s) - \text{failures}(s)}{\text{trials}(s)}$$

**非发散性保证**：
Proposition 1. 在有界容量 $C$ 和退休阈值 $\tau$ 下，期望 eval pass@1 不可能漂移到低于无技能基线的 $\tau + \epsilon + C\delta$ 范围之外，其中 $\epsilon$ 是 Hoeffding 估计容差，$\delta$ 是每技能失败概率。

## 3. 实验怎么设计的？

### 数据集

- **MBPP+ hard-100**：从 MBPP+ 测试集的 378 个任务中，剔除 Claude Opus 4.7 在所有 5 个基线种子下都能解决的任务（约 273 个），再从剩余任务中随机抽取 100 个（60 训练 / 40 评估，固定种子）。这样设计的目的是**只保留那些技能库可能真正有帮助的困难任务**，避免天花板效应。

### 基线方法

论文没有直接对比其他系统，而是通过 8 个消融实验（A1-A8）来分解 Ratchet 系统的各个组件。每个消融实验修改 Default 配置的一个旋钮：

| 条件 | 修改内容 | 含义 |
|------|---------|------|
| **Default** | 完整治理 | 全文提出的完整 Ratchet 配方 |
| A1 | 禁用技能注入 | 路由器永远选"无"，检验技能库的基线效果 |
| A2 | 检索式路由 | 跳过 LLM 门控，直接注入检索结果 |
| A3 | 无元技能 | 移除合成器的元技能约束 |
| A4 | 激进退休 | 证据阈值从 100 降到 20，退休阈值设为 0.0 |
| A5 | 无模式去重 | 禁用模式规范化的去重机制 |
| A6 | 无覆盖保护 | 禁用量复聚类跳过 |
| A7 | 容量翻倍 | 技能库上限从 50 提高到 100 |
| A8 | 元技能刷新 | 每 10 轮重新生成元技能 |

### 评估指标

- **pass@1**：单次尝试的通过率，这是代码生成任务的标准指标
- **Gain（增益）**：最后 10 轮 pass@1 均值减去前 10 轮 pass@1 均值，衡量技能库的累积效果
- **Router Engagement（路由器参与度）**：有多少比例的评估任务被分配了技能（而非"无"），反映技能库的活跃程度
- **Active/Retired（活跃/退休技能数）**：技能库在第 100 轮的状态
- **Critic Calls（批评者调用次数）**：LLM 归因裁决的调用次数，反映质量信号的丰富程度

### 主要结果

**表 1：MBPP+ hard-100 上的主要结果（3 种子均值 ± 标准差）**

| 条件 | 基线 | 峰值 | 增益 | 路由器参与度 | 活跃技能 | 退休技能 | 批评者调用 |
|------|------|------|------|-------------|---------|---------|-----------|
| **Default** | 0.258 | **0.658** | **+0.328** | 73% | 50 | 89 | 4299 |
| A1 无注入 | 0.283 | 0.375 | +0.002 | 0% | 42 | 15 | 0 |
| A2 检索路由 | 0.242 | 0.492 | +0.077 | 98% | 42 | 69 | 5740 |
| A3 无元技能 | 0.200 | 0.592 | +0.187 | 80% | 50 | 84 | 4676 |
| A4 激进退休 | 0.300 | 0.433 | **-0.019** | 19% | 2 | 51 | 1090 |
| A5 无去重 | 0.275 | 0.708 | +0.374 | 80% | 50 | 76 | 4393 |
| A6 无覆盖保护 | 0.217 | 0.700 | +0.363 | 70% | 50 | 94 | 3871 |
| A7 容量=100 | 0.292 | 0.650 | +0.317 | 75% | 100 | 55 | 4609 |
| A8 元技能刷新 | 0.250 | 0.725 | +0.372 | 74% | 50 | 131 | 4388 |

![[learning_curves_page1.png|800]]

> 图2：保留集 pass@1 随轮数变化曲线（3 种子均值 ± 1 标准差）。A1（平坦地板）和 A4（低于基线）表现出库漂移。A5/A6（去重放松）略超 Default，说明元技能已取代显式去重。A7（容量翻倍）均值相当但方差更高。A8（元技能刷新）持平 A5/A6 的增益但耗时增加 55%。

**关键发现**：
- Default 将 pass@1 从 0.258 基线提升到 0.584 晚期窗口均值（峰值 0.658），**在真正困难的任务上性能翻倍**
- **A1（无注入）**+0.002：确认了无技能基线的平坦地板
- **A4（激进退休）**-0.019：确认了库漂移可以导致性能**低于**无技能基线
- **A3（无元技能）**吃掉 43% 增益：元技能是承重最大的单一组件
- **A5/A6（无去重）**略超 Default：显式去重在此规模下是**多余的**，元技能已足够
- **A7（容量翻倍）**均值相当，但方差显著增大（±0.110 vs ±0.018）：容量控制的是方差而非均值

## 4. 消融实验与结论

### 消融设计

8 个消融实验（A1-A8）各自修改 Default 配置的一个旋钮，3 个种子，设问两个核心问题：

**问题 1：哪些组件是必需的？（A1-A3）**
- A1（无技能注入）：路由器强制选"无"。合成管道仍运行，但技能不进入求解器
- A2（检索式路由）：跳过 LLM 门控，直接注入检索结果
- A3（无元技能）：从合成器提示中移除元技能指引导

**问题 2：哪些组件可以被简化？（A4-A8）**
- A4（激进退休）：证据阈值从 100 降到 20，退休阈值 $\tau$ 收紧到 0.0
- A5（无模式去重）：禁用模式规范化，$\tau_{\text{canon}}$ 设为 1.0
- A6（无覆盖保护）：禁用重复聚类跳过
- A7（容量翻倍）：活跃技能上限从 50 提高到 100
- A8（元技能刷新）：每 10 轮重新生成元技能

### 关键结论

1. **三个意外发现**：
   - **A4 低于基线**：作者预期激进退休效果差，但没想到会**主动伤害**。这验证了 Proposition 1：证据阈值 $N_{\min}=20$ 时，Hoeffding 偏差 $\epsilon \approx 0.44$，真实贡献 $c \in [-0.44, 0]$ 的技能可能因运气不佳而被淘汰。技能库最终只剩 2 个活跃技能，路由器参与度降至 18.9%。
   - **A5/A6 超越 Default**：显式去重不仅不是必需的，甚至有点**有害**——误杀有用技能的比例超过了它阻止的重复技能的危害。元技能本身的风格约束已经足够。
   - **A8 边际收益**：尽管耗时增加 55%（10.1h vs 6.5h），元技能频繁刷新并未带来显著的性能提升。

2. **治理并非均匀有益**：A4 证明了"治理"本身不是银弹——基于不足证据的激进治理比没有治理更糟糕。诊断工具（追踪级信号）是安全干预的前提。

3. **容量控制方差而非均值**：A7 的均值与 Default 相当（+0.317 vs +0.328），但方差从 ±0.018 激增到 ±0.110。更大的技能库受合成顺序的"运气"影响更大。

4. **元技能是最重要的单一组件**：去掉元技能（A3）损失了 43% 的增益，且无法被其他机制弥补。

## 5. 借鉴价值

### 对该领域的贡献

1. **首次明确定义并分离了 library drift 这种故障模式** — 在此之前，人们知道"LLM 写的技能不咋好用"，但不知道具体原因。本文给出了一个可操作的定义、可复现的触发条件，以及系统的诊断方法。

2. **提出了完整的最小治理配方** — 三个机制（基于结果的退休、有界活跃容量、元技能创作先导）就足以阻止漂移，而且有理论保证。这为后续的自进化智能体系统提供了一个"即插即用"的治理模块。

3. **颠覆了一个直觉**：显式去重不是必需的。元技能的风格约束已经提供了足够的去重效果，这个发现对任何依赖 LLM 生成文物的系统都有启发意义。

4. **将故障诊断视角从"终端指标"转移到"追踪级信号"** — 这是一个重要的方法论贡献：在终端指标下降之前，通过贡献分数、归因裁决、参与度指标等追踪级信号提前发现故障。

### 横向对比

| 系统 | 技能生成 | 技能管理 | 生命周期管理 |
|------|---------|---------|-------------|
| Voyager | 有 | 无限制增长 | 无 |
| ExpeL | 有 | 无限制增长 | 无 |
| AutoManual | 有 | 无限制增长 | 无 |
| CASCADE | 有 | 元技能 + 累积 | 部分 |
| AutoSkill | 有 | 版本控制 | 无退休机制 |
| **Ratchet（本文）** | 有 | **有界容量 + 退休 + 元技能** | **完整** |

与同领域其他文章相比，Ratchet 的独特之处在于：
- 它不是另一个"生成技能更好"的系统，而是第一个系统性地研究"技能库管理"问题的系统
- 它将故障模式分析（failure mode analysis）的方法论引入自进化智能体领域
- 它提供了可复现的触发条件和诊断工具，而不是仅仅报告"我们的方法更好"

### 局限性

1. **单一基准**：仅在 MBPP+ hard-100 上评估，泛化到更广泛的领域（如多步智能体、SWE-Bench）是未来工作
2. **单一模型**：仅使用 Claude Opus 4.7，跨模型的稳定性尚未建立
3. **经验阈值**：诊断阈值（何时干预）是经验选择的，原则性的校准方法尚待研究
4. **单步代码任务**：论文假设在多步智能体中漂移信号会更敏感，但尚未实证验证

### 扩展讨论

**库漂移是一种通用故障模式**：作者指出，虽然本文在技能库中演示了漂移，但其定义和诊断方法并不局限于技能。基于规则的系统、工作流记忆、情节存储等所有持久化 LLM 生成文物的系统，都面临同样的"积累无淘汰"故障。作者认为库漂移应该被承认为与工具使用错误、规划失败并列的一级故障类别。

## 我的评价

**8.5/10** — 这是一篇非常有价值的"问题诊断"型论文。它没有发明新的技能生成方法，而是系统性地揭示了一个被忽视的故障模式，并提供了可复现的诊断和修复方案。三个意外发现（A4 有害、A5/A6 超越 Default、A8 边际收益）展示了严格消融实验的力量。局限性在于仅在一个基准和一个模型上验证，但方法论贡献是坚实的。对于任何正在构建自进化智能体系统的团队，本文的"治理配方"和"诊断工具"都应该被认真对待。

## 相关论文
- [[Voyager_An_Open-Ended_Embodied_Agent_with_Large_Language_Models|Voyager: An Open-Ended Embodied Agent with Large Language Models]] — 自进化技能库的开创性工作，无生命周期管理
- [[ExpeL_LLM_Agents_Are_Experiential_Learners|ExpeL: LLM Agents Are Experiential Learners]] — 从轨迹中提取文本洞察，但缺乏基于结果的退休机制
- [[AutoManual_Generating_Instruction_Manuals_by_LLM_Agents|AutoManual: Generating Instruction Manuals by LLM Agents]] — 编译指令手册，无限制增长
- [[CASCADE_A_Creative_Thinking_Agent|CASCADE: A Creative Thinking Agent]] — 元技能 + 累积创作，但无退休机制
- [[AutoSkill_A_System_for_Skill_Evolution|AutoSkill: A System for Skill Evolution]] — 加了版本控制，但无退休机制

## 外部资源
- [arXiv 论文](https://arxiv.org/abs/2605.19576)
- [PDF 下载](https://arxiv.org/pdf/2605.19576)
- [HTML 阅读版](https://arxiv.org/html/2605.19576v3)