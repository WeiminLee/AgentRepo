---
date: "2026-08-04"
paper_id: "2608.01918"
title: "HarnessCompass: Guiding Automatic Harness Evolution toward Generalizable and Effective Agent Harnesses"
authors: "Luan Zhang, Ruochen Zhou, Dandan Song, Zhengyu Chen, Yuhang Tian, Jun Yang, Huipeng Ma, Chenhao Li, Guangyuan Feng, Xudong Li, Yizhou Jin, Yan Xu"
domain: "Harness自进化"
tags:
  - 论文笔记
  - Harness自进化
  - 自动Harness进化
  - 约束进化
  - 泛化性
  - SWE-bench
quality_score: "8.5/10"
related_papers: []
created: "2026-08-04"
updated: "2026-08-04"
status: analyzed
---

# HarnessCompass: Guiding Automatic Harness Evolution toward Generalizable and Effective Agent Harnesses

## 基础信息
- **论文ID**：2608.01918
- **作者**：Luan Zhang, Ruochen Zhou, Dandan Song, Zhengyu Chen, Yuhang Tian, Jun Yang, Huipeng Ma, Chenhao Li, Guangyuan Feng, Xudong Li, Yizhou Jin, Yan Xu
- **机构**：Beijing Institute of Technology, City University of Hong Kong
- **发布时间**：2026-08-03
- **会议/期刊**：arXiv preprint (cs.LG)
- **链接**：[arXiv](https://arxiv.org/abs/2608.01918) | [PDF](https://arxiv.org/pdf/2608.01918)

## 摘要

### 英文摘要

Harness design plays a critical role in agent performance by shaping how large language models (LLMs) perceive, reason over, and act within executable environments. Recent work has proposed automatic harness evolution, which iteratively improves the harness from agent–environment interactions. However, existing methods often overfit to the evolution tasks, rely exclusively on trajectory-derived signals, and optimize harness components jointly, causing interference across components. We propose HarnessCompass, a novel automatic harness evolution framework built around constrained evolution, proactive feedback, and component-wise optimization. HarnessCompass first enforces global constraints on evolution, restricting modifications to task-agnostic harness changes that generalize beyond the evolution tasks. It then augments trajectory-derived evidence with proactive first-person feedback from the agent about harness usage, yielding richer signals for evolution. Finally, it decouples the optimization of different harness components before consolidating them into a unified harness, reducing cross-component interference while preserving component synergy. On SWE-bench Verified with GPT-5.4, HarnessCompass improves Pass@1 from 54% to 66% in only 5 evolution iterations, outperforming AHE in both effectiveness and evolution efficiency. In addition, the evolved harness transfers effectively to held-out tasks and other models, demonstrating substantially stronger generalization than prior automatic harness evolution methods.

### 中文翻译

Harness 设计在智能体性能中扮演着关键角色，它决定了 LLM 如何在可执行环境中感知、推理和行动。最近的工作提出了自动 harness 进化，通过智能体-环境交互迭代改进 harness。然而，现有方法通常过拟合到进化任务，仅依赖轨迹信号，且对所有 harness 组件进行联合优化，导致组件间干扰。我们提出 HarnessCompass，一个围绕约束进化、主动反馈和组件级优化的新型自动 harness 进化框架。HarnessCompass 首先对进化施加全局约束，仅允许与任务无关的 harness 变更，使其能泛化到进化任务之外。然后，它通过智能体对 harness 使用的主动第一人称反馈来增强轨迹证据，为进化提供更丰富的信号。最后，它将不同 harness 组件的优化解耦，然后整合到一个统一的 harness 中，减少跨组件干扰同时保留组件协同效应。在 SWE-bench Verified 上使用 GPT-5.4，HarnessCompass 仅用 5 轮进化迭代就将 Pass@1 从 54% 提升到 66%，在效果和进化效率上均超越 AHE。此外，进化后的 harness 能有效迁移到未见过任务和其他模型，展现出比以往方法更强的泛化能力。

## 1. 解决什么问题？

### 背景

LLM 智能体越来越多地被部署在可执行环境中（修复代码仓库、运行多步骤终端工作流、长期协调工具等）。除了基础模型本身，智能体的性能很大程度上取决于 **harness**——即编排模型与环境交互的软件层，包括提示词、工具、中间件、记忆和验证流程。

最近的研究表明，即使固定基础模型，仅靠改进 harness 设计就能显著提升智能体性能。但问题在于：**最佳 harness 是模型特定的**——基础模型一换，harness 就得重新调优。传统做法是开发者手动阅读轨迹、诊断失败原因、修订 harness，但基础模型更新太快，手动循环跟不上，模型能力和 harness 能力之间的差距越来越大。

这催生了**自动 harness 进化**（automatic harness evolution）：让一个元智能体（meta-agent）基于智能体-环境交互来迭代改进 harness。典型流程是：元智能体分析轨迹 → 提出 harness 修改 → 在基准上评估 → 迭代。

### 问题是什么

现有自动 harness 进化方法存在三个关键缺陷：

1. **过拟合搜索任务** — 元智能体可以自由修改 harness，对着固定任务集优化，倾向于把任务特定的捷径编进 harness。结果是在搜索集上得分高，但迁移到未见过的任务上泛化差。
2. **仅依赖外部轨迹信号** — 元智能体从外部观察交互，只知道"任务失败了、在哪儿失败了"，但不知道"智能体为什么觉得这个 harness 难用"。容易导致归因错误：把 harness 的摩擦误判为智能体推理错误，或者反之。
3. **联合优化所有组件** — 当提示词、工具、中间件、记忆一起被修改时，编辑相互干扰，孤立来看每个编辑可能有增益，合在一起效果反而被抵消。

核心矛盾：**自动 harness 进化本身不是问题，缺乏约束和纪律的进化过程才是问题。**

## 2. 用了什么方法？

### 核心思想

**为 harness 进化施加纪律约束**：不是让元智能体随意修改，而是在三个层面施加约束——限制修改范围（只允许任务无关的改进）、丰富证据来源（让智能体自己报告 harness 使用体验）、隔离优化路径（不同组件分别优化后再合并）。

### 方法架构

![[main_harness_page1.png|800]]

> 图1：HarnessCompass 的整体架构。分为三个核心机制：约束进化（Constrained Evolution）、主动反馈（Proactive Feedback）、组件级优化（Component-wise Optimization）。编码智能体在 Harness 上运行产生轨迹，经过约束进化（只允许任务无关变更）、主动反馈（智能体第一人称报告 + 轨迹验证）、组件级优化（分别优化结构组件和引导组件后通过 R³ 合并）形成闭环。

**整体流程（Algorithm 1）**：

```
1. Rollout: 用当前 Harness H 在搜索任务上做 k 次 rollout，收集轨迹
2. Distill: 从轨迹中提取证据
3. Proactive Feedback: 从失败任务收集第一人称反馈，与轨迹交叉验证
4. Component-wise Optimization:
   a. 并行优化两个变体：结构组件（工具、中间件）和引导组件（提示词、技能）
   b. 评估两个变体，选择 Pass@1 更高的
5. R³ Merge: 将胜者和败者的有用编辑整合为统一 Harness
6. 如果 Pass@1 提升，接受新 Harness，进入下一轮
```

### 关键创新

1. **约束进化（Constrained Evolution）** — 通过"全局泛化门控"（global generalization gate）限制每个编辑必须满足两个条件：(1) 内容上不能提及任何特定任务实例或测试函数；(2) 位置上，能力编辑只能放在可执行组件中，引导编辑只能放在提示词/记忆中。这从根本上杜绝了过拟合，迫使进化学习可迁移的设计原则。

2. **主动反馈（Proactive Feedback）** — 引入"双报告+轨迹验证"机制：先让智能体在不知道结果的情况下做盲报告（blind report），再告诉结果做事后报告（hindsight report），然后与轨迹交叉验证只保留有证据支持的报告。这解决了传统方法"只看轨迹、不知道智能体为什么觉得难用"的问题。

3. **组件级优化（Component-wise Optimization）** — 将 harness 分为结构组件（工具实现、中间件、子智能体配置）和引导组件（系统提示词、工具描述、技能、记忆）两个轨道，分别独立优化，然后通过 R³（Revision → Recombination → Refinement）三步合并流程整合，既避免了组件间干扰，又保留了协同效应。

## 3. 实验怎么设计的？

### 数据集

- **SWE-Bench Verified**：500 个人工验证的 SWE-Bench 任务，覆盖真实 Python 仓库的 issue
- 随机采样 **50 个任务**作为进化集（evolution set），剩下 **450 个任务**完全保留作为评估集（held-out set），用于检测泛化能力

### 基线方法

| 方法 | 说明 |
|------|------|
| **H0 (seed)** | 最小初始 harness，仅包含 shell 命令工具 + 简短系统提示词，无中间件/技能/子智能体 |
| **AHE** | 最先进的自动 harness 进化方法（Lin et al. 2026） |
| **HarnessCompass** | 本文方法 |

### 实验设置

- 所有角色的智能体（编码智能体、轨迹分析器、反馈智能体、元智能体）共享同一个基础模型：**GPT-5.4**（非思考模式），确保增益来自 harness 进化而非更强模型
- 跨模型迁移测试：将 GPT-5.4 进化出的 harness 冻结，在 Claude-Sonnet-4.6 上重新评估（不进一步进化）

### 评估指标

- **Pass@1**：单次首次尝试的成功率，衡量 harness 是否让智能体"一次就搞定"
- **Turns**：进化迭代次数，衡量进化效率

### 主要结果

| 方法 | 进化集 (50) | Held-Out (450) | 总计 (500) | 迭代次数 |
|------|------------|----------------|------------|---------|
| H0 (seed) | 54.0% | 51.6% | 51.8% | 0 |
| AHE | 63.0% | 54.7% | 55.5% | 20 |
| **HarnessCompass** | **66.0%** | **60.4%** | **61.0%** | **5** |

**关键发现**：
- HarnessCompass 在进化集上达到 66%（+12pp over seed，+3pp over AHE）
- 在 held-out 任务上达到 60.4%（+8.8pp over seed，+5.7pp over AHE），**差距比进化集更大**，证明泛化能力
- 仅需 5 轮迭代，而 AHE 需要 20 轮
- 跨模型迁移：GPT-5.4 进化出的 harness 在 Claude-Sonnet-4.6 上仍有显著提升（AHE 的 held-out 得分为 53.3%，HarnessCompass 为 52.2% in one setting）

## 4. 消融实验与结论

### 消融设计

论文对三个核心机制进行了消融（GPT-5.4, held-out 任务）：

| 消融条件 | 说明 | Held-Out Pass@1 |
|---------|------|-----------------|
| **Full (HarnessCompass)** | 完整方法 | **60.4%** |
| - 移除约束进化 | 允许任务特定编辑 | 57.8% (-2.6pp) |
| - 移除主动反馈 | 仅用轨迹信号 | 58.7% (-1.7pp) |
| - 移除组件级优化 | 联合优化所有组件 | 58.2% (-2.2pp) |
| 仅用约束进化 | 三个机制各自独立 | 56.0% |
| 仅用主动反馈 | 三个机制各自独立 | 55.3% |
| 仅用组件级优化 | 三个机制各自独立 | 55.1% |

### 关键结论

1. **三个机制都贡献显著**：移除任何一个都会导致 held-out 性能下降，说明三者互补
2. **约束进化贡献最大**（-2.6pp）：过拟合确实是主要问题，限制编辑范围是最有效的改进
3. **组件级优化次之**（-2.2pp）：联合优化确实存在干扰问题
4. **主动反馈贡献最小但不可忽略**（-1.7pp）：第一人称信号提供了轨迹无法捕获的信息
5. **三个机制协同效应显著**：完整组合（60.4%）远好于各自独立（55.1-56.0%），说明它们不是简单的加法叠加

## 5. 借鉴价值

### 对该领域的贡献

1. **首次系统识别自动 harness 进化的三个关键缺陷**——过拟合、信号不足、组件干扰，并对每个缺陷提出了可操作的解决方案
2. **提出约束进化范式**——通过"全局泛化门控"将进化从"搜索最优"转向"学习可迁移原则"，是自动 harness 进化方法论的重要进步
3. **实证证明泛化可行性**——在 held-out 任务上差距比进化集更大（+5.7pp vs +3pp），说明约束进化确实学到了可迁移的设计原则而非任务特定捷径

### 横向对比

与 [[Don't Blame the Large Language Model: How Agent Harness Evolution Shapes Coding Agent Quality]] 相比：
- **Don't Blame the LLM** 是**诊断性**（研究 harness 演化如何影响质量，发现演进速度与质量不成正比）
- **HarnessCompass** 是**建设性**（提出改进方法，证明约束进化可以产生有效且泛化的 harness）
- 两者互补：前者揭示了"为什么进化不够好"，后者给出了"如何让进化更好"

与 [[Living-Harness Is an Interactive-Agent Evolver]] 相比：
- Living-Harness 强调交互式进化，让智能体在运行时自我改进
- HarnessCompass 更强调约束和泛化性，通过结构化机制避免过拟合

### 局限性

1. 实验仅在 SWE-Bench Verified 上验证，领域偏窄（仅代码修复）
2. 所有智能体共享同一基础模型（GPT-5.4），跨模型泛化仅测试了 Claude-Sonnet-4.6
3. 初始 harness 选择为最小配置，实际应用中如何从现有 harness 出发尚不明确
4. R³ 合并流程依赖 LLM 判断，可能引入不一致性

## 我的评价

**8.5/10** — 方法设计扎实、实验充分、结果显著。对自动 harness 进化领域的方法论贡献突出，特别是约束进化和 R³ 合并机制具有很好的可迁移性。与 Don't Blame the LLM 形成互补，是"harness 自进化"方向的重要工作。

## 相关论文
- [[Don't Blame the Large Language Model: How Agent Harness Evolution Shapes Coding Agent Quality]] — 互补研究，诊断 harness 进化的问题
- [[Living-Harness Is an Interactive-Agent Evolver]] — 交互式 harness 进化，不同路线
- [[Partially Correlated Verifier Cascades in LLM Harnesses]] — Harness 验证器理论分析

## 外部资源
- [arXiv](https://arxiv.org/abs/2608.01918)
- [PDF](https://arxiv.org/pdf/2608.01918)