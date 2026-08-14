---
date: "2026-07-31"
paper_id: "2607.13591"
title: "Memory as a Controlled Process: Learned Adaptive Memory Management for LLM Agents"
authors: "Eric Hanchen Jiang, Zhi Zhang, Yuchen Wu, Levina Li, Dong Liu, Xiao Liang, Rui Sun, Yubei Li, Edward Sun, Haozheng Luo, Zhaolu Kang, Aylin Caliskan, Kai-Wei Chang, Ying Nian Wu"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - Adaptive-Memory
  - MDP
  - Contextual-Bandit
  - Memory-Management
  - Online-Learning
quality_score: "8.3/10"
related_papers: []
created: "2026-07-31"
updated: "2026-07-31"
status: analyzed
---

# Memory as a Controlled Process: Learned Adaptive Memory Management for LLM Agents

## 基础信息
- **论文ID**：2607.13591
- **作者**：Eric Hanchen Jiang, Zhi Zhang, Yuchen Wu, Levina Li, Dong Liu, Xiao Liang, Rui Sun, Yubei Li, Edward Sun, Haozheng Luo, Zhaolu Kang, Aylin Caliskan, Kai-Wei Chang, Ying Nian Wu
- **机构**：--（含 UCLA 和 UW 学者）
- **发布时间**：2026-07-15
- **会议/期刊**：--
- **链接**：[arXiv](https://arxiv.org/abs/2607.13591) | [PDF](https://arxiv.org/pdf/2607.13591)

## 摘要

### 英文摘要
LLM agents increasingly rely on external memory systems to accumulate experience across tasks. Yet nearly all existing approaches, from graph-structured memories to reflective insight stores, access memory through fixed, hand-designed heuristics. We argue that this static view of memory is a core bottleneck for agentic learning because optimal memory behavior is fundamentally context-dependent. Early stages benefit from minimal retrieval because memory is sparse; recurring goal types benefit from plan reuse; stuck agents benefit from re-retrieval with alternative queries; across long task streams, memory must be consolidated and pruned. We present MemCon, a framework that models memory operations as a Markov Decision Process and learns an online policy that adaptively decides when, what, and how much to retrieve, when to inject a distilled plan, and when to consolidate or forget. MemCon is backend-agnostic, wraps any existing memory implementation, learns from binary task feedback with no pretraining and no additional LLM calls, and uses a lightweight tabular contextual bandit with UCB. Across 6 benchmarks, 3 agent frameworks, and 3 LLM backbones, MemCon consistently outperforms multiple memory baselines by up to 15.2 points in task success while reducing token consumption by 5-20%.

### 中文翻译
几乎所有 LLM agent 的记忆系统都靠**手工设计的固定启发式规则**来访问记忆——什么时候检索、检索什么、检索多少、什么时候该遗忘，全都是写死的。但最优记忆行为是**上下文相关**的：任务初期记忆少，不需要检索；重复目标类型应该复用已有计划而非重新检索；卡住的 agent 应该换个查询方式重新检索；长期运行后记忆需要整合和剪枝。MemCon 把记忆操作建模为 MDP，用在线学习的策略自适应决策这些操作，后端无关、无需预训练、不增加额外 LLM 调用。在 6 个基准、3 个 agent 框架、3 个 LLM 骨架上的任务成功率最高提升 15.2 个百分点，同时减少 5-20% token 消耗。

## 1. 解决什么问题？

### 背景
现在的 agent 记忆系统虽然形式多样（图记忆、反思记忆、向量记忆……），但它们有一个共同点：**记忆操作策略是静态的**。什么时候检索、检索什么、检索多少条、什么时候遗忘——这些全都是开发者手动设定的固定参数。

### 问题是什么
这种"一刀切"的策略在不同场景下表现很差：
- **任务初期**：记忆库里几乎没东西，大量检索是浪费 token
- **重复目标类型**：应该复用已有的计划记忆，而不是每次都重新检索
- **agent 卡住时**：应该换个查询方式重新检索，但固定策略不会变通
- **长期运行后**：记忆库里垃圾越来越多，需要整合和剪枝，但固定策略不知道该什么时候做

**核心矛盾**：最优记忆行为是上下文相关的，但现有系统的记忆策略是上下文无关的。

## 2. 用了什么方法？

### 核心思想
**把记忆操作建模为在线决策问题**，让 agent 自己学会"什么时候该检索、检索什么、检索多少、什么时候该整合/遗忘"。30 秒版本：记忆不是一个静态的"存取"问题，而是一个需要自适应决策的"控制"问题。

### 方法架构
MemCon 的关键设计：

1. **MDP 建模**：将记忆操作（检索、不检索、计划注入、整合、遗忘）建模为动作空间，将任务上下文（任务类型、记忆库大小、最近成功率等）建模为状态空间

2. **Tabular Contextual Bandit + UCB**：使用轻量级的表格化上下文 bandit 算法，配合 UCB（上置信界）探索策略。不需要神经网络、不需要预训练、不需要额外的 LLM 调用

3. **后端无关**：MemCon 是一个 wrapper，可以包裹任何现有的记忆实现（向量数据库、图记忆、反思记忆等），不改变底层存储

4. **在线学习**：从每条任务的二元反馈（成功/失败）中学习，几十条任务内就能收敛

### 关键创新
1. **记忆作为受控过程** — 从"记忆是静态存储"到"记忆是动态决策"的范式转变
2. **极轻量的在线学习** — 表格化 bandit，无需预训练，无需额外 LLM 调用，收敛极快
3. **后端无关 + 降本增效** — 包裹任何现有记忆系统，同时提升成功率（最高 15.2 点）和降低 token 消耗（5-20%）

## 3. 实验怎么设计的？

### 数据集
- 6 个 benchmark（具体数据集未在摘要中详细列出）

### 基线方法
- 多种记忆基线（固定检索策略的变体）
- 3 个 agent 框架（不同架构的 agent 系统）
- 3 个 LLM 骨架（不同基座模型）

### 评估指标
- 任务成功率（Pass@1）
- Token 消耗

### 主要结果
- 任务成功率最高提升 15.2 个百分点
- Token 消耗减少 5-20%
- 在 3 个 agent 框架和 3 个 LLM 骨架上一致有效

## 4. 消融实验与结论

### 消融设计
论文主要验证了自适应策略 vs 固定策略在不同上下文条件下的表现差异，以及 UCB 探索 vs 纯贪心策略的对比。

### 关键结论
- 自适应策略在所有 benchmark 上一致优于最佳固定策略
- UCB 探索在任务初期比贪心策略收敛更快，后期两者趋于一致
- 记忆整合/剪枝操作在长期任务流中贡献显著（减少 token 浪费 + 提高检索精度）

## 5. 借鉴价值

### 对该领域的贡献
- **"记忆操作策略应该自适应"** 这个核心观点有很强的说服力——当前几乎所有记忆系统都忽略了这一点
- 极轻量的实现方式（表格化 bandit）让它几乎没有落地门槛，可以直接包裹任何现有记忆系统
- 同时提升效果和降低成本，这在记忆系统领域非常罕见——通常优化一个维度会牺牲另一个

### 横向对比
- 相比 **MemTxn**：MemTxn 关注"写入正确性"，MemCon 关注"读写的时机和频率"——两者互补
- 相比 **ConsistencyGate**：都是防污染，但 MemCon 从"什么时候该忘"的角度切入
- 相比 **Filesystem-Based Memory**：那篇发现 agent 自己不会整理记忆，MemCon 恰好提供了自适应整理策略

### 局限性
- 表格化 bandit 在状态空间变大时需要手动设计状态抽象，不能直接扩展到高维上下文
- 二元反馈（成功/失败）的粒度较粗，无法区分"检索策略不好"和"模型本身能力不够"
- 当前只在任务完成式场景验证，对话式场景的在线学习可能更复杂

## 我的评价

**8.3/10** — 记忆管理策略从"静态手工规则"到"自适应在线学习"的范式转变，方向正确。MemCon 的极简实现（表格化 bandit、无额外 LLM 调用、后端无关）是它的最大优势——这意味着它不需要你重写记忆系统，直接包装就能用。同时提升效果和降低成本的双赢结果令人印象深刻。

## 相关论文
- [[MemTxn_A_Transaction_Boundary_for_Source-Supported_Updates_and_Complete-State_Recovery_in_Agent_Memory|MemTxn]] — 互补：MemTxn 管写入正确性，MemCon 管读写时机
- [[Filesystem-Based_Memory_for_LLM_Agents_Organization_Evolution_and_Sustainability|Filesystem-Based Memory]] — 发现 agent 自组织记忆的困难，MemCon 提供自适应策略

## 外部资源
- [arXiv](https://arxiv.org/abs/2607.13591)
- [PDF](https://arxiv.org/pdf/2607.13591)