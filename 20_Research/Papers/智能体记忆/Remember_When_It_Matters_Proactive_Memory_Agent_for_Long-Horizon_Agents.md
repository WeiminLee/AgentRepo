---
date: "2026-08-06"
paper_id: "arXiv:2607.08716"
title: "Remember When It Matters: Proactive Memory Agent for Long-Horizon Agents"
authors: "Yifan Wu, Lizhu Zhang, Yuhang Zhou, Mingyi Wang, Bo Peng, Serena Li, Xiangjun Fan, Zhuokai Zhao"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - 主动记忆
  - 行为状态衰减
  - 长程智能体
  - 记忆干预
  - 双阶段记忆
quality_score: "8.5/10"
created: "2026-08-06"
updated: "2026-08-06"
status: analyzed
---

# Remember When It Matters: Proactive Memory Agent for Long-Horizon Agents

## 基础信息
- **论文ID**：arXiv:2607.08716
- **作者**：Yifan Wu, Lizhu Zhang, Yuhang Zhou, Mingyi Wang, Bo Peng, Serena Li, Xiangjun Fan, Zhuokai Zhao
- **机构**：Meta AI
- **发布时间**：2026-07-09
- **会议/期刊**：cs.AI, cs.CL
- **链接**：[arXiv](https://arxiv.org/abs/2607.08716) | [PDF](https://arxiv.org/pdf/2607.08716) | [Code](https://github.com/yifannnwu/proactive-memory-agent)

## 摘要

### 英文摘要
In long-horizon tasks, decision-relevant state is often scattered across an expanding trajectory, while the action agent must surface it and act. As trajectories grow, task requirements, environment facts, prior attempts, diagnoses, and open subgoals can be buried in the context window or pushed beyond it, failing to influence decisions when needed. We call this failure mode "behavioral state decay". We study memory as an active intervention mechanism rather than passive retrieval. A separate memory agent runs alongside an unmodified action agent, updating a structured memory bank from the recent trajectory and deciding whether to inject a memory-grounded reminder or remain silent. The module is plug-and-play with frontier action agents and existing agent harnesses. Across Terminal-Bench 2.0 and τ²-Bench, it improves pass@1 for both weaker and stronger action agents, with gains of +8.3 pp on Terminal-Bench and +6.8 pp on τ²-Bench. Ablations show that selective intervention outperforms passive bank exposure, always-on injection, advisor-only guidance, and general retrieval. As an early step toward open-weight memory policies, we train Qwen3.5-27B on SETA using SFT and GRPO, improving validation reward and achieving partial transfer to Terminal-Bench.

### 中文翻译
在长程任务中，与决策相关的状态信息往往散落在不断增长的轨迹中，行动智能体需要从中提取并采取行动。随着轨迹增长，任务要求、环境事实、之前的尝试、诊断结果和未完成的子目标可能被埋没在上下文窗口中，或被推至窗口之外，从而在需要时无法影响决策。我们将这种失败模式称为"行为状态衰减"（behavioral state decay）。本文将记忆视为一种主动干预机制而非被动检索。一个独立的记忆智能体与未修改的行动智能体并行运行，从最近的轨迹中更新结构化记忆库，并决定是否向行动智能体注入一条基于记忆的提醒，或者保持沉默。该模块可与前沿行动智能体和现有智能体框架即插即用。在 Terminal-Bench 2.0 和 τ²-Bench 上，它对较弱和较强的行动智能体的 pass@1 均有提升，在 Terminal-Bench 上提升 +8.3 个百分点，在 τ²-Bench 上提升 +6.8 个百分点。消融实验表明，选择性干预优于被动记忆库暴露、始终注入提醒、仅顾问式指导和通用检索。作为向开源权重记忆策略迈出的初步尝试，我们使用 SFT 和 GRPO 在 SETA 上训练 Qwen3.5-27B，提高了验证奖励，并实现了向 Terminal-Bench 的部分迁移。

## 1. 解决什么问题？

### 背景
大语言模型智能体（LLM Agent）正在被越来越多地部署到长程任务中——比如在命令行环境中调试代码、在多轮对话中处理客服工单、在复杂工程中完成机器学习流水线。这些任务需要智能体在几十上百步的交互中，记住之前发现的问题、理解任务要求、避免重复已失败的操作。但问题是，随着交互轨迹越来越长，智能体很容易"忘记"之前的重要信息——即使这些信息还在上下文中，也不再影响它的下一步决策。

### 问题是什么
本文提出并命名了一个关键失败模式——**行为状态衰减（behavioral state decay）**：在长程任务执行过程中，那些本应影响未来决策的信息（任务要求、环境事实、之前的尝试、失败诊断、中间发现、未完成的子目标）逐渐停止对智能体行为产生控制。即使这些信息仍然在对话历史中，甚至仍然在模型上下文窗口内，它们也不再可靠地影响智能体的下一步决策。

现有方法存在几个问题：
1. **被动检索不够**：大多数记忆系统关注"能不能存"和"能不能查到"，但长程任务需要的是"什么时候该起作用"
2. **长上下文窗口不够**：研究表明模型会受信息位置影响（lost in the middle），即使信息在上下文中也会被忽略
3. **固定摘要策略不够**：不同类型的任务有不同的记忆需求——有的需要记住硬性要求，有的需要记住失败的命令，有的需要记住诊断结果——没有一种固定的摘要策略能覆盖所有情况

## 2. 用了什么方法？

### 核心思想
**用一个独立的记忆智能体在行动智能体旁边实时观察轨迹，维护结构化记忆库，并主动决定"什么时候该提醒"——而不是被动地等行动智能体来查。** 记忆不是仓库，而是干预策略。

### 方法架构

![[2607.08716_Picture2_full.png|800]]

> 图1：系统架构图。左半部分展示了记忆智能体如何与行动智能体集成在运行循环中；右半部分展示了记忆智能体的两阶段内部工作流。行动智能体与环境交互，记忆智能体在旁观察最近的轨迹窗口和当前记忆库，每 N 步被调用一次，更新记忆库并可选地注入上下文提醒到下一次行动智能体调用中。

### 关键创新

1. **提出"行为状态衰减"（Behavioral State Decay）** — 首次将长程智能体"忘记"问题形式化为一个可研究的失败模式，区分了"信息存在"和"信息控制行为"两个概念
2. **两阶段记忆智能体架构** — 将记忆维护（Phase 1: 记忆库管理）与记忆干预（Phase 2: 选择性提醒）解耦，形成了"存什么"和"什么时候起作用"两个独立问题
3. **结构化记忆库设计** — 将记忆分为三类：status（私有进度跟踪，不暴露给行动智能体）、knowledge（稳定事实，如任务要求、环境属性）、procedural（尝试与结果，如失败的命令、成功的修复），并通过工具调用接口显式管理
4. **可学习记忆干预策略** — 不仅用提示词驱动记忆智能体，还通过 SFT + GRPO 训练开源模型（Qwen3.5-27B）学习干预策略，为开源记忆策略迈出第一步

### 数学公式（Markdown LaTeX）

记忆智能体 $\pi_M$ 在每一步被调用时，首先更新记忆库，然后决定是否干预：

$$B_t \sim \pi_M^{\text{edit}}(\cdot \mid x, w_t, B_{t-1})$$

$$i_t \sim \pi_M^{\text{intervene}}(\cdot \mid x, w_t, B_t)$$

其中 $i_t \in \{\varnothing, \text{text reminder}\}$，非空干预被注入到下一次行动智能体调用中作为临时记忆上下文。

记忆库的结构化表示：

$$B_t = (s_t, K_t, P_t)$$

其中 $s_t$ 是私有状态字段，$K_t$ 是知识记忆集合，$P_t$ 是程序记忆集合。

## 3. 实验怎么设计的？

### 数据集
- **Terminal-Bench 2.0**：89 个命令行环境任务，评估智能体在真实 shell 环境中检查文件、运行命令、编辑代码、调试失败的自主操作能力，报告 85 个有效配对任务的 pass@1
- **τ²-Bench**：3 个域（airline 50 任务、retail 114 任务、telecom 114 任务，共 278 个），评估对话式工具使用智能体在动态任务环境中的表现

### 基线方法
- **纯基线**：行动智能体单独运行，无记忆辅助
- **Full-bank context**：保持 Phase 1 记忆管理，但将整个记忆库暴露给行动智能体（无选择性干预）
- **Always inject**：保持记忆库和 Phase 2 提醒，但移除"沉默"选项，每一步都注入提醒
- **Injection-only（no bank）**：移除持久记忆库，仅保留 Phase 2 干预模型（类似顾问系统）
- **Mem0**：使用 Mem0 的向量+BM25 检索替代记忆系统

### 评估指标
- **pass@1**：单次运行通过率，Terminal-Bench 为最终验证器通过率，τ²-Bench 为任务评估器判定通过率

### 主要结果

| 方法 | Terminal-Bench pass@1 | τ²-Bench avg pass@1 | Δ |
|------|----------------------|--------------------|---|
| Sonnet 4.5 基线 | 37.6% | 55.0% | -- |
| Sonnet 4.5 + 记忆智能体 | 45.9% | 61.8% | +8.3pp / +6.8pp |
| Opus 4.6 基线 | 43.5% | 66.2% | -- |
| Opus 4.6 + 记忆智能体 | 45.9% | 68.7% | +2.4pp / +2.5pp |

**消融实验（τ²-Bench，Sonnet 4.5 行动智能体）：**

| 变体 | Macro avg | Micro avg |
|------|-----------|-----------|
| 基线 | 57.5 | 55.0 |
| **完整记忆智能体（本文）** | **64.3** | **61.2** |
| Full-bank context | 61.5 | 58.6 |
| Always inject | 63.5 | 61.5 |
| Injection-only (no bank) | 61.0 | 60.8 |
| Mem0 | 62.1 | 60.8 |

## 4. 消融实验与结论

### 消融设计
作者设计了 4 组消融实验，逐一移除记忆智能体的关键组件：

1. **Full-bank context**：保留记忆管理，移除选择性干预——直接把整个记忆库给行动智能体，看"有没有选择"是否重要
2. **Always inject**：保留记忆库和提醒生成，但每步都提醒——看"沉默"这个选项有没有价值
3. **Injection-only（no bank）**：去掉记忆库，只保留干预模型——看"有没有持久记忆结构"是否重要
4. **Mem0**：用通用记忆检索系统替换——看"记忆作为干预策略"和"记忆作为检索"的区别

### 关键结论
1. **选择性干预优于被动暴露**：Full-bank context 比完整系统低 2.8 macro 分，说明"怎么选"和"存什么"同样重要
2. **沉默是有效动作**：Always inject 在 micro avg 上略高，但 macro avg 上不如完整系统（尤其 airline 域），说明不加区分地提醒在某些域反而有害
3. **持久记忆库不可替代**：Injection-only（no bank）在 airline 域上甚至低于基线（68.0% → 62.0%），说明没有持久记忆的"顾问式"提醒不稳定
4. **记忆干预 ≠ 记忆检索**：Mem0 能提升平均分，但 airline 域无提升，说明检索到相关记忆和决定"什么时候该干预"是两回事
5. **定性分析揭示模式**：记忆最有效的场景是"在行动智能体即将忽略某条关键信息时重新激活它"——具体模式包括：需求/政策重新激活、环境事实锚定、失败循环避免、诊断信息延续、进度/实体追踪

## 5. 借鉴价值

### 对该领域的贡献
1. **提出行为状态衰减概念**：为长程智能体的"忘记"问题提供了一个可研究的框架和命名
2. **记忆即干预策略**：将记忆问题从"存储+检索"重新定义为"存储+何时干预"，这是一个重要的范式转变
3. **两阶段解耦设计**：记忆维护和干预选择的分开设计使得系统更模块化、可调试
4. **开源记忆策略可训练性验证**：证明了可以用 SFT + GRPO 训练开源模型学习记忆干预策略

### 横向对比
- **与 [[GovMem_When_Not_to_Write_Memory|GovMem: When Not to Write Memory]] 对比**：GovMem 关注"什么时候不该写记忆"，本文关注"什么时候该用记忆（干预）"——两者互补，都处理记忆的"门控"问题，但一个是写入门控，一个是使用门控
- **与 [[Memory_as_a_Controlled_Process_Learned_Adaptive_Memory_Management_for_LLM_Agents|Memory as a Controlled Process]] 对比**：Memory as a Controlled Process 用 MDP/Contextual Bandit 学习记忆管理策略，本文用 SFT+GRPO 学习干预策略——两者都强调"学习"记忆策略，但本文更强调"干预时机"而非"管理什么"
- **与 Memory-in-the-Loop 对比**：Memory-in-the-Loop 研究进程内检索，本文是进程外独立的记忆智能体——更解耦但也更重
- **与 MemHarness 对比**：MemHarness 强调记忆是重建的而非回放的，本文强调记忆是主动干预而非被动检索——都挑战了"记忆=存储+检索"的传统观点

### 局限性
1. **推理成本增加**：每一步都需要调用记忆智能体（Claude Opus 4.6），增加延迟和成本
2. **固定触发间隔**：每 N 步触发一次，而非自适应触发（如遇到错误时才触发）
3. **记忆智能体与行动智能体分离训练**：未探索联合训练
4. **干预校准仍不完美**：定性分析中记忆智能体偶尔会过度自信地推断、重复已知道的信息、或提出不必要的担心
5. **仅验证了 Meta 内部的模型配置**：Claude 家族的 Sonnet 4.5 + Opus 4.6 组合，未测试其他模型家族的迁移

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[GovMem_When_Not_to_Write_Memory|GovMem: When Not to Write Memory]]
- [[Memory_as_a_Controlled_Process_Learned_Adaptive_Memory_Management_for_LLM_Agents|Memory as a Controlled Process: Learned Adaptive Memory Management for LLM Agents]]
- [[MemHarness_Memory_Is_Reconstructed_Not_Replayed|MemHarness: Memory Is Reconstructed Not Replayed]]

### 对比分析

| 对比维度 | 本文 (Proactive Memory Agent) | GovMem | Memory as Controlled Process |
|----------|------|--------|---------------------------|
| 核心问题 | 什么时候该用记忆（干预） | 什么时候不该写记忆 | 如何自适应管理记忆 |
| 方法范式 | 独立记忆智能体 + 两阶段 | 依赖感知支持度 + 三分决策 | MDP / Contextual Bandit |
| 记忆粒度 | 结构化记忆库（status/knowledge/procedural） | trace 级候选 | 自适应选择写入/保留/丢弃 |
| 实验设计 | Terminal-Bench + τ²-Bench，多消融 | 自定义编码任务 + 人工裁定 | 多智能体推理任务 |
| 核心洞察 | 选择性干预 > 被动暴露 | 零条可安全自动提升 | 自适应 > 固定策略 |
| 结论一致性 | 互补：都挑战"记忆=存储+检索" | 强调写入治理 | 强调管理策略学习 |

### 位置定位
- **本文在领域中的位置**：**已有路线的改进者 + 新范式提出者**——行为状态衰减概念和记忆即干预策略是对记忆研究的范式贡献
- **与已有论文的演进关系**：
  - 记忆存储层（Mem0, MemGPT）→ 记忆检索优化（MemChain）→ 记忆写入治理（GovMem）→ **记忆干预策略（本文）**
  - 本文处于演进链条的末端，提出了记忆链条中最后一个关键环节：不只是存好、查好、写对，还要在"对的时候"使用
- **后续研究方向**：联合训练记忆智能体与行动智能体、自适应触发时机、记忆干预与技能学习的结合

## 我的评价

**8.5/10** — 论文提出了一个重要的新概念（行为状态衰减）和一个务实的解决方案（两阶段记忆智能体），实验设计全面、消融深入、定性分析有洞察。扣分点在于论文仅验证了 Meta 的 Claude 模型组合，且推理成本较高。但作为记忆领域的范式贡献，值得一读。

## 相关论文
- [[GovMem_When_Not_to_Write_Memory|GovMem: When Not to Write Memory]] — 互补：写入治理 vs 使用治理
- [[Memory_as_a_Controlled_Process_Learned_Adaptive_Memory_Management_for_LLM_Agents|Memory as a Controlled Process]] — 相关：学习记忆管理策略
- [[MemHarness_Memory_Is_Reconstructed_Not_Replayed|MemHarness: Memory Is Reconstructed Not Replayed]] — 相关：记忆本质讨论
- [[ConsistencyGate_Preventing_Memory_Contamination_in_LLM_Agents_via_Self-Consistency_Admission_Control|ConsistencyGate]] — 相关：记忆污染防控
- [[Memory_Contagion_Evaluator_Bias|Memory Contagion]] — 相关：记忆偏差传播

## 外部资源
- [arXiv 论文页](https://arxiv.org/abs/2607.08716)
- [GitHub 代码](https://github.com/yifannnwu/proactive-memory-agent)
- Terminal-Bench 2.0
- τ²-Bench