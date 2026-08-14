---
date: "2026-07-08"
paper_id: "arXiv:2607.06447"
title: "Danus: Orchestrating Mathematical Reasoning Agents with Fact-Graph Memory"
authors: "Jihao Liu, Guoxiong Gao, Zeming Sun, Bin Wu, Shurui Liu, Jiedong Jiang, Haocheng Ju, Leheng Chen, Ronnie Cheng, Xiping Zhang, Bin Dong"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - Fact-Graph-Memory
  - Multi-Agent-Orchestration
  - Mathematical-Reasoning
  - Long-Horizon-Reasoning
quality_score: "8.5/10"
created: "2026-07-08"
updated: "2026-07-08"
status: analyzed
---

# Danus: Orchestrating Mathematical Reasoning Agents with Fact-Graph Memory

## 核心信息
- **论文ID**：arXiv:2607.06447
- **作者**：Jihao Liu, Guoxiong Gao, Zeming Sun, Bin Wu, Shurui Liu, Jiedong Jiang, Haocheng Ju, Leheng Chen, Ronnie Cheng, Xiping Zhang, Bin Dong
- **机构**：--（源码未提供 affiliation 字段；作者阵容与北大 Bin Dong 团队 FrenzyMath 相关）
- **发布时间**：2026-07-07
- **领域**：智能体记忆 / 数学推理智能体编排
- **链接**：[arXiv](http://arxiv.org/abs/2607.06447v1) | [PDF](https://arxiv.org/pdf/2607.06447v1) | [Code](https://github.com/frenzymath/Danus)

## 摘要翻译

### 中文翻译
近期基于 LLM 的数学推理智能体已开始攻克研究级问题，并在若干情况下参与解决了公开难题。然而，如何有效地扩展与编排这类智能体仍具挑战：并行证明搜索的协调，以及中间断言的组织与可靠性维护都很困难。本文提出 **Danus**，一个以**共享事实图（fact graph）作为全局记忆管理机制**的研究级数学推理编排系统。Danus 由三部分组成：负责规划与协调的**主智能体**、并行执行证明搜索的**多个工作智能体**，以及在断言被纳入事实图前进行校验的**无状态验证器**。每一条经过验证的事实连同其证明与逻辑依赖一起被存储，使系统能够增量式地构建长论证，同时保持共享证明状态的有序。主智能体周期性地对不断演化的证明状态进行总结、在有前景的方向间重定向工作智能体，并通过进度报告支持与人类数学家的交互。作者在代数几何、奇点理论与组合数学三大领域的六个研究级案例中评估 Danus，展示了事实图记忆机制如何帮助其构建长而详尽的数学证明。

### 核心要点提炼
- **研究背景**：LLM 数学推理智能体已能触及研究级问题，但长程（long-horizon）证明的**状态管理**成为扩展瓶颈。
- **研究动机**：并行证明搜索缺乏一个可靠、可组织、可校验的共享记忆层，中间断言容易冲突或不可信。
- **核心方法**：以 **fact graph 作为全局记忆**——事实 = 节点，逻辑依赖 = 边，所有写入必须先过无状态验证器。
- **主要结果**：六个研究级案例（代数几何/奇点理论/组合数学）中构建出长而详尽的证明。
- **研究意义**：把「记忆管理」重新定义为「可验证的结构化证明状态」，是 agent memory 在形式化推理场景的一次范式落地。

## 研究背景与动机

### 领域现状
LLM 数学推理正从竞赛题走向研究级开放问题。单体 agent 的上下文窗口无法承载长程证明的全部中间结论，多 agent 并行成为自然选择。

### 现有方法的局限性
- **状态漂移**：多个 worker 各自维护局部结论，缺乏统一、可信的共享状态。
- **幻觉污染**：未经校验的中间断言一旦进入共享记忆，会向下游传播错误。
- **协调困难**：并行搜索方向缺少全局视图，难以在有前景的分支上重定向算力。

### 研究动机
需要一个既能**组织**长论证、又能**保证可信度**、还能**支持全局调度**的记忆层——这正是 fact graph 的设计目标。

## 研究问题
如何为并行数学推理智能体设计一个**可验证、可增量扩展、可全局调度**的共享记忆机制，使其能构建长程研究级证明？

## 方法概述

### 核心思想
把「智能体记忆」实现为一张**只允许写入已验证事实的图**：节点是带证明的断言，边是逻辑依赖。验证器充当记忆的「守门人」，确保记忆的每一次增长都是可信的。

### 整体架构

![[2607.06447_danus_architecture_page1.png|800]]

> 图1：Danus 整体架构——主智能体（规划/协调）、多个并行工作智能体（证明搜索）、无状态验证器（写入前校验）三者围绕共享 fact graph 协作。

#### 各模块详细说明

**模块1：主智能体（Main Agent）**
- **功能**：规划、协调、周期性总结证明状态、重定向 worker、生成人类可读进度报告。
- **输入**：当前 fact graph 全局状态。
- **输出**：子任务分配、方向调整指令、进度总结。

**模块2：工作智能体（Worker Agents）**
- **功能**：并行执行证明搜索，产出候选断言及其证明。
- **输出**：待验证的 claim（含证明与依赖）。

**模块3：无状态验证器（Stateless Verifier）**
- **功能**：在断言进入 fact graph 前独立校验其正确性；无状态设计避免验证过程本身被污染。
- **关键**：只有通过校验的事实才被 admit，连同证明与逻辑依赖一并存储。

![[2607.06447_verify_loop_page1.png|700]]

> 图2：验证闭环——候选断言先经无状态验证器校验，通过后连同证明与依赖写入 fact graph。

![[2607.06447_factgraph_mattan_page1.png|800]]

> 图3：一个实际案例中演化出的 fact graph，展示事实节点与逻辑依赖边如何增量堆叠出长论证。

## 实验结果

### 评估方式
通过**六个研究级案例研究**评估，覆盖三个数学领域：
- 代数几何（Algebraic Geometry）
- 奇点理论（Singularity Theory）
- 组合数学（Combinatorics）

### 主要发现
- fact-graph 编排使 Danus 能够**增量构建长而详尽的数学证明**。
- 结果支持「基于事实图的编排是扩展长程数学推理智能体的有效路径」这一论点。

> 注：本文以案例研究（case study）而非大规模基准为主，属于系统 + 定性验证型工作；这是其质量评分（quality 0.8）偏低的主要原因，但案例本身的难度极高。

## 深度分析

### 研究价值评估
- **理论/机制贡献**：把「agent memory」从「向量库检索」升级为「可验证的结构化证明状态」，对 memory-augmented agent 的可靠性是重要示范。
- **实际应用**：AI 辅助数学研究、形式化证明、任何需要长程可信中间状态的多智能体任务。

### 方法优势
- **可信记忆**：验证器守门，从源头抑制幻觉在记忆中的传播。
- **可组织性**：图结构天然表达逻辑依赖，支持增量长论证。
- **可调度性**：主智能体基于全局图视图重定向算力，避免并行搜索空转。

### 局限性
- **依赖验证器质量**：无状态验证器的能力上界决定了记忆的可信度上界。
- **评估规模有限**：六个案例难以量化统计显著性，泛化性待更大范围验证。
- **领域绑定**：目前聚焦纯数学证明，迁移到非形式化任务（代码、科研假设）需重新设计验证器。

## 与相关论文对比
- 与 [[StateFuse_Deterministic_Conflict-Preserving_Memory_for_Multi-Agent_Systems|StateFuse]] 互补：Danus 用「验证 + 图依赖」保证记忆正确性，StateFuse 用「保留冲突」保证多 agent 记忆可审计；两者都在解决**多智能体共享记忆的可靠性**问题，路径不同。
- 与 [[Memory_in_the_Loop_In-Process_Retrieval_as_ExtendedWorking_Memory_for_Language_Agents|Memory in the Loop]] 关注点不同：后者关注记忆访问的**延迟与频率**，Danus 关注记忆内容的**结构与可信度**。

## 我的综合评价

### 价值评分
**8.5/10** — 在「可验证结构化记忆」方向上有清晰机制贡献，案例难度高；主要扣分在评估规模与泛化证据。

| 评分维度 | 分数 | 评分理由 |
|----------|------|----------|
| 创新性 | 9/10 | fact-graph 作为可验证全局记忆是新颖机制 |
| 技术质量 | 8/10 | 架构清晰，验证器守门设计合理 |
| 实验充分性 | 6/10 | 仅六个案例研究，缺量化基准 |
| 写作质量 | 8/10 | 结构清楚 |
| 实用性 | 8/10 | 开源，直接服务 AI4Math |

> [!tip] 关键启示
> 「智能体记忆」的下一步不只是「存得多、取得快」，而是「写入即可信」——把验证器放在记忆的写入路径上。

> [!success] 推荐指数
> ⭐⭐⭐⭐⭐ 强烈推荐——agent memory 与 AI4Math 交叉方向的代表性系统工作。

## 相关论文
- [[StateFuse_Deterministic_Conflict-Preserving_Memory_for_Multi-Agent_Systems|StateFuse]] — 多智能体共享记忆的另一条可靠性路线（保留冲突而非验证）
- [[Memory_in_the_Loop_In-Process_Retrieval_as_ExtendedWorking_Memory_for_Language_Agents|Memory in the Loop]] — 记忆访问延迟视角

## 外部资源
- 代码：https://github.com/frenzymath/Danus
