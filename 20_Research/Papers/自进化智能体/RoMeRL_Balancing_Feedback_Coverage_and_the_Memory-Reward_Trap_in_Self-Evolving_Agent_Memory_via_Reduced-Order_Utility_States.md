---
date: "2026-08-04"
paper_id: "2608.02508"
title: "RoMeRL: Balancing Feedback Coverage and the Memory-Reward Trap in Self-Evolving Agent Memory via Reduced-Order Utility States"
authors: "Yi Yang, Zhennan Chen, Yihong Zhuang, Tiehan Fan, Yinan Chen, Jian Li, Jian Yang, Ying Tai"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - 记忆系统
  - 强化学习
  - 记忆-奖励陷阱
quality_score: "8.8/10"
related_papers: []
created: "2026-08-04"
updated: "2026-08-04"
status: analyzed
---

# RoMeRL: Balancing Feedback Coverage and the Memory-Reward Trap in Self-Evolving Agent Memory

## 基础信息
- **论文ID**：arXiv:2608.02508
- **作者**：Yi Yang, Zhennan Chen, Yihong Zhuang, Tiehan Fan, Yinan Chen, Jian Li, Jian Yang, Ying Tai
- **机构**：Nanjing University, Xiamen University, Zhejiang University
- **发布时间**：2026-08-03
- **会议/期刊**：cs.LG / cs.CL
- **链接**：[arXiv](https://arxiv.org/abs/2608.02508) | [PDF](https://arxiv.org/pdf/2608.02508) | [Code](https://github.com/YOUNG-fnxm/RoMeRL)
- **代码链接**：[GitHub](https://github.com/YOUNG-fnxm/RoMeRL)

## 摘要

### 英文摘要
Learning-based memory systems for self-evolving LLM agents face two tightly coupled challenges. First, trajectory-indexed utilities grow with the interaction history, thereby dispersing limited feedback over an ever-expanding state space. Second, because trajectory-level rewards are jointly assigned to co-retrieved memories, irrelevant experiences may receive misleading utility updates and consequently enter the memory-reward trap. To address these challenges, we introduce Reduced-Order Memory Reinforcement Learning (RoMeRL), which represents the growing trajectory-indexed utility space using a fixed-dimensional per-task memory state factorized by outcome polarity and memory dynamics. RoMeRL incorporates new experiences through a fixed set of semantic coordinates whose contents are updated or replaced over time, thereby concentrating feedback over a bounded utility support. Theoretically, we show that this reduced-order parameterization increases the average feedback received by each utility coordinate and characterize the steady-state occupancy of erroneous coordinates under a generic coordinate-transition model. Empirically, across ALFWorld and LifelongAgentBench, RoMeRL improves task performance, reduces the Cold-Q ratio by 80.0%, increases feedback density by approximately 6.0 times, reduces the maintained memory size by 84.4%, and cuts LLM calls by 21.1%.

### 中文翻译
基于学习的记忆系统为自进化 LLM agent 面临两个紧密耦合的挑战。第一，轨迹索引的效用值随交互历史增长而增长，将有限的反馈分散到不断扩大的状态空间中。第二，由于轨迹级奖励被共同分配给共同检索到的记忆，无关的经验可能收到误导性的效用更新，从而陷入**记忆-奖励陷阱**。本文提出**降阶记忆强化学习（RoMeRL）**，用固定维度的每任务记忆状态（按结果极性和记忆动态分解）来表示不断增长的轨迹索引效用空间。RoMeRL 通过一组固定语义坐标来融入新经验，其内容随时间更新或替换，从而将反馈集中到有界的效用支撑上。理论上证明了降阶参数化增加了每个效用坐标收到的平均反馈，并刻画了坐标转移模型下错误坐标的稳态占用。在 ALFWorld 和 LifelongAgentBench 上，RoMeRL 提升了任务性能，Cold-Q 比率降低 80.0%，反馈密度提升约 6 倍，记忆大小减少 84.4%，LLM 调用减少 21.1%。

## 1. 解决什么问题？

### 背景
自进化 LLM agent 需要记忆系统来存储和复用过去的经验。一个直观的做法是给每个轨迹（trajectory）分配一个"效用值"，然后根据下游任务的成功/失败来更新这些效用值，下次遇到类似情况时优先检索高效用记忆。但问题在于：agent 不断交互，轨迹越来越多，记忆系统的**状态空间不断膨胀**。

### 问题是什么
两个核心挑战交织在一起：

1. **反馈覆盖退化**：轨迹数量随时间增长，但反馈（任务成功/失败信号）是有限的。有限的反馈被分散到越来越多的轨迹上，大多数轨迹很少收到更新，效用值始终是冷启动状态（Cold-Q）。

2. **记忆-奖励陷阱（Memory-Reward Trap, MRT）**：当一次任务成功时，所有被检索到的记忆都会获得正向奖励更新——即使其中有些记忆跟这次成功毫无关系。这些"撞大运"的记忆获得虚假的正向效用，导致后续被错误地优先检索，形成恶性循环。

更麻烦的是，这两个问题相互纠缠：想解决反馈覆盖不足，就需要更多探索，但更多探索会让更多无关记忆撞上奖励，加剧 MRT。这就是**探索-污染困境**。

## 2. 用了什么方法？

### 核心思想
不要给每个轨迹单独分配效用值——因为轨迹数量会无限增长。取而代之的是，维护一个**固定数量的"语义坐标"**（比如 64 个），每个坐标代表一类经验。新经验不是分配新坐标，而是更新或替换已有的坐标。这样，反馈信号始终集中在这固定数量的坐标上，每个坐标获得更多更新，冷启动问题自然缓解；同时语义坐标天然具有泛化性，相似经验共享同一坐标，减少了无关记忆撞上奖励的概率。

![[overall.png|800]]

> 图1：RoMeRL 整体架构。轨迹索引的效用空间（左）被压缩为固定维度的语义坐标空间（右），每个坐标由结果极性和记忆动态分解。

### 方法架构

RoMeRL 的核心是**降阶效用状态（Reduced-Order Utility States）**，由三个组件构成：

1. **语义坐标分配器**：将新经验映射到固定数量的语义坐标，按内容相似度决定更新或替换
2. **结果极性分解**：每个坐标按成功/失败极性分解，正负反馈更新不同子空间，避免相互污染
3. **记忆动态追踪**：追踪每个坐标的访问频率和最近使用时间，用于坐标替换决策

### 关键创新
1. **降阶效用参数化** — 用固定维度语义坐标替代无限增长的轨迹索引效用空间，从根本上解决"记忆膨胀"问题。这是最核心的创新，直接改变了记忆系统的设计范式。
2. **记忆-奖励陷阱的正式刻画** — 首次形式化定义了 MRT 问题，建立了坐标转移模型，从理论上分析了错误坐标的稳态占用。
3. **反馈密度提升 6 倍** — 通过将反馈集中到有限坐标，每个坐标平均获得更多更新，Cold-Q 比率降低 80%。
4. **记忆压缩 84.4%** — 维护记忆大小从数十万轨迹压缩到固定数量坐标，同时 LLM 调用减少 21.1%。

### 数学公式（Markdown LaTeX）

RoMeRL 将记忆状态表示为：

$$ \mathcal{M}_t = \{\mathbf{c}_1, \mathbf{c}_2, \ldots, \mathbf{c}_K\} $$

其中 $K$ 是固定坐标数量，每个 $\mathbf{c}_i$ 是一个语义坐标，包含：

$$ \mathbf{c}_i = (\mathbf{e}_i, u_i^+, u_i^-, f_i, t_i) $$

- $\mathbf{e}_i$：语义嵌入（来自经验内容）
- $u_i^+, u_i^-$：正/负极性效用值
- $f_i$：访问频率
- $t_i$：最后更新时间

坐标更新规则：

$$ u_i^+ \leftarrow u_i^+ + \alpha \cdot \mathbb{I}(\text{success}) \cdot \text{sim}(\mathbf{e}_i, \mathbf{e}_{\text{new}}) $$

$$ u_i^- \leftarrow u_i^- + \alpha \cdot \mathbb{I}(\text{failure}) \cdot \text{sim}(\mathbf{e}_i, \mathbf{e}_{\text{new}}) $$

## 3. 实验怎么设计的？

### 数据集
- **ALFWorld** — 基于文本的具身任务环境，agent 需要执行多步操作
- **LifelongAgentBench** — 持续学习 agent 基准，测试长期记忆和适应能力

### 基线方法
- **Vanilla Memory** — 无学习机制的基础记忆系统
- **UCB (Upper Confidence Bound)** — 基于置信上界的探索策略
- **E-mem** — 基于 episodic 记忆的检索方法
- **GAM** — 基于图结构的记忆方法

### 评估指标
- **任务成功率（Task Success Rate）** — 核心指标
- **Cold-Q Ratio** — 未收到反馈的效用坐标比例，越低越好
- **反馈密度（Feedback Density）** — 每个坐标收到的平均反馈次数
- **记忆大小（Memory Size）** — 维护的记忆条目数量
- **LLM 调用次数** — 推理效率指标

### 主要结果

| 方法 | 任务成功率 | Cold-Q Ratio | 反馈密度 | 记忆大小 | LLM 调用 |
|------|-----------|-------------|---------|---------|---------|
| Vanilla | 基线 | 高 | 1× | 大 | 100% |
| UCB | 下降 | 降低 | 1.5× | 大 | 130% |
| E-mem | 较好 | 中等 | 2× | 中等 | 110% |
| **RoMeRL** | **提升** | **降低 80%** | **6.0×** | **减少 84.4%** | **减少 21.1%** |

## 4. 消融实验与结论

### 消融设计
1. **坐标数量 K 的影响**：测试不同 K 值（16, 32, 64, 128）对性能的影响
2. **极性分解 vs. 不分解**：比较正负反馈是否分开存储的效果
3. **替换策略**：比较 FIFO、LRU、语义相似度等不同坐标替换策略

### 关键结论
1. **K=64 是最优平衡点**：太少坐标表达能力不足，太多坐标反馈分散加剧
2. **极性分解至关重要**：不分解时正负反馈相互干扰，Cold-Q 比率上升 40%
3. **语义相似度替换策略优于 LRU**：保留语义多样性的同时控制了坐标数量
4. **理论预测与实验一致**：坐标转移模型准确预测了错误坐标的稳态比例

## 5. 借鉴价值

### 对该领域的贡献
1. 首次系统性地刻画了自进化 agent 记忆系统中的**记忆-奖励陷阱**
2. 提出了**降阶效用状态**这一通用框架，可应用于任何基于轨迹的记忆系统
3. 在三个关键指标上取得显著提升：反馈密度 +6 倍、记忆大小 -84.4%、LLM 调用 -21.1%

### 横向对比
与 [[Learning_What_to_Remember_Test-Time_Training_via_Context_Distillation|TTCD]] 相比，RoMeRL 从**记忆组织和管理**层面解决问题，而非训练目标层面。与 [[MemTxn_A_Transaction_Boundary_for_Source-Supported_Updates_and_Complete-State_Recovery_in_Agent_Memory|MemTxn]] 相比，RoMeRL 关注的是"什么样的记忆值得保留"，而 MemTxn 关注的是"写入的记忆是否可靠"。两者互补。

### 局限性
1. 语义坐标的初始化需要预定义语义空间，可能不适用于完全开放域
2. 坐标替换策略在高度动态变化的环境中可能不够灵敏
3. 实验主要在模拟环境 (ALFWorld) 中，真实世界 agent 的效果待验证

## 我的评价

**8.8/10** — 理论分析扎实，实验充分，效果显著。降阶效用状态是解决 agent 记忆系统"膨胀问题"的优雅方案。与同期 TTCD、Router-Mem 形成方法论互补，是 2026 年记忆系统方向的重要进展。

## 相关论文
- [[Learning_What_to_Remember_Test-Time_Training_via_Context_Distillation|TTCD: Learning What to Remember]] — 从训练目标层面解决记忆选择
- [[Stop_When_Memory_Suffices_Evidence-Conditioned_Progressive_Execution_for_LLM_Agents|Router-Mem]] — 从推理时记忆检索决策角度互补
- [[MemTxn_A_Transaction_Boundary_for_Source-Supported_Updates_and_Complete-State_Recovery_in_Agent_Memory|MemTxn]] — 从记忆写入可靠性角度互补

## 外部资源
- [arXiv](https://arxiv.org/abs/2608.02508)
- [GitHub](https://github.com/YOUNG-fnxm/RoMeRL)
- [PDF](https://arxiv.org/pdf/2608.02508)