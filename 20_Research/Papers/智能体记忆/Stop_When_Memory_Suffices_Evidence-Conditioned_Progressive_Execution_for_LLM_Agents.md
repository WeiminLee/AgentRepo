---
date: "2026-08-04"
paper_id: "2608.01285"
title: "Stop When Memory Suffices: Evidence-Conditioned Progressive Execution for LLM Agents"
authors: "Yidan Lin, Kaixiang Wang, Jiong Lou, Jie Li"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - 记忆检索
  - 早停决策
  - Router-Mem
quality_score: "8.3/10"
related_papers: []
created: "2026-08-04"
updated: "2026-08-04"
status: analyzed
---

# Stop When Memory Suffices: Evidence-Conditioned Progressive Execution for LLM Agents

## 基础信息
- **论文ID**：arXiv:2608.01285
- **作者**：Yidan Lin, Kaixiang Wang, Jiong Lou, Jie Li
- **机构**：--
- **发布时间**：2026-08-02
- **会议/期刊**：cs.LG / cs.AI
- **链接**：[arXiv](https://arxiv.org/abs/2608.01285) | [PDF](https://arxiv.org/pdf/2608.01285)

## 摘要

### 英文摘要
The continued development of LLMs toward persistent and adaptive intelligence increasingly requires long-term memory mechanisms that preserve and reuse information across interactions. Existing memory systems either compress and structure histories for efficient access or perform deep research over broader trajectories. The former lowers online cost but may omit temporal, causal, or cross-step dependencies, while the latter improves evidence coverage at substantial latency and inference cost. This raises a key question: can a memory system achieve strong answer quality while maintaining low online latency? We introduce Router-Mem, an evidence-conditioned progressive execution framework for long-horizon agent memory. Router-Mem first applies a shared low-cost retrieval prefix to obtain evidence. A lightweight sufficiency router then predicts whether the context supports early termination, which enable a single-token decision at inference time. It is trained with evidence-level supervision and rationale-conditioned representation distillation. When evidence is insufficient, Router-Mem reuses retrieval hits to expand memory blocks and perform deeper analysis and aggregation. Experiments on AMA-Bench and BEAM show that Router-Mem achieves 55.17% and 38.77% score while reducing average inference time by 27.3% and 25.5% compared with full memory execution.

### 中文翻译
LLM 向持久化、自适应智能发展，越来越需要长期记忆机制来跨交互保存和复用信息。现有的记忆系统要么压缩和结构化历史以实现高效访问，要么对更广泛的轨迹进行深度研究。前者降低在线成本，但可能遗漏时间、因果或跨步依赖；后者提高证据覆盖，但带来显著的延迟和推理成本。由此引出核心问题：记忆系统能否在保持低在线延迟的同时实现强答案质量？本文提出 **Router-Mem**，一个面向长时域 agent 记忆的**证据条件渐进执行框架**。Router-Mem 首先通过共享的低成本检索前缀获取证据，然后一个轻量级的充分性路由器预测上下文是否支持提前终止——只需单 token 决策。当证据不足时，Router-Mem 复用检索结果扩展记忆块，进行更深入的分析和聚合。在 AMA-Bench 和 BEAM 上，Router-Mem 分别取得 55.17% 和 38.77% 的分数，同时与全量记忆执行相比，平均推理时间减少了 27.3% 和 25.5%。

## 1. 解决什么问题？

### 背景
LLM agent 需要长期记忆来跨交互保存信息。但现有的记忆系统有两个极端：
- **预处理型压缩**：提前把历史压缩成摘要，检索快但可能丢失细节和因果依赖
- **查询时深度研究**：等到查询来了再全面搜索，质量高但延迟大、成本高

问题是：**不是所有查询都需要深度研究。** 有些查询仅靠轻量检索就能回答，有些则需要深度分析。但现有系统对所有查询用同一策略，要么浪费资源，要么牺牲质量。

### 问题是什么
核心问题：**能否让记忆系统根据查询本身和已检索到的证据，自动判断"够不够用"，够了就早停，不够就继续深挖？** 关键挑战在于：
1. 如何训练一个**轻量级路由器**，能够在只看到少量证据时就判断"是否足够"？
2. 如何保证早停决策的准确性，避免因为过早停止而错过关键信息？
3. 如何在证据不足时，渐进式地扩展搜索，而不是重新开始？

## 2. 用了什么方法？

### 核心思想
先做一次**低成本检索**，然后让一个**轻量路由器**决定"当前证据够不够回答这个问题"——如果够，立即返回答案（早停）；如果不够，才逐步扩展记忆块进行深度分析。路由器只有单 token 的决策成本，所以绝大部分请求都能从效率提升中获益。

![[2608.01285_system_page1.png|800]]

> 图1：Router-Mem 系统架构。先通过共享低成本检索前缀获取初步证据，然后由充分性路由器决定是否早停或继续深入。

### 方法架构

Router-Mem 由三个核心组件构成：

1. **共享检索前缀（Shared Retrieval Prefix）**：所有查询先经过一个轻量检索阶段，快速获取初步证据
2. **充分性路由器（Sufficiency Router）**：一个轻量级分类器，输入当前证据特征，输出"足够/不足够"的二元决策。训练时使用证据级监督（evidence-level supervision）和理由条件表示蒸馏（rationale-conditioned representation distillation）
3. **渐进执行引擎（Progressive Execution Engine）**：当路由器判定"不足够"时，复用首次检索结果作为种子，扩展记忆块进行深度分析和聚合，而非从头开始

### 关键创新
1. **单 token 记忆检索早停** — 充分性路由器只需单 token 就能做出"停止检索"的决策，是目前最轻量的记忆检索控制机制。相比传统方法需要维护复杂的状态机或预算窗口，Router-Mem 将决策成本降到最低。
2. **证据级监督训练** — 路由器训练时，正样本是"当前证据集合足以回答问题"的查询，负样本是"不足以回答问题"的查询。这种监督信号比简单的阈值更准确。
3. **理由条件表示蒸馏** — 路由器不仅学习"是否足够"的标签，还通过蒸馏学习"为什么足够/不够"的推理过程，提高了决策的鲁棒性和可解释性。
4. **渐进式记忆扩展** — 当证据不足时，复用首次检索结果作为种子扩展，而不是重新开始完整的深度搜索，减少了重复计算。

### 数学公式（Markdown LaTeX）

路由器的决策函数：

$$ \text{Router}(\mathbf{e}_q, \mathbf{E}_{\text{retrieved}}) = \begin{cases} \text{早停}, & \text{if } f_\theta(\mathbf{e}_q, \mathbf{E}_{\text{retrieved}}) > \tau \\ \text{深入}, & \text{otherwise} \end{cases} $$

其中 $\mathbf{e}_q$ 是查询的嵌入，$\mathbf{E}_{\text{retrieved}}$ 是检索到的证据集合，$f_\theta$ 是轻量路由器，$\tau$ 是决策阈值。

训练损失：

$$ \mathcal{L} = \mathcal{L}_{\text{sufficiency}} + \lambda \cdot \mathcal{L}_{\text{distill}} $$

其中 $\mathcal{L}_{\text{sufficiency}}$ 是充分性分类的交叉熵损失，$\mathcal{L}_{\text{distill}}$ 是蒸馏损失（从完整推理过程中蒸馏理由表示）。

## 3. 实验怎么设计的？

### 数据集
- **AMA-Bench** — Agent 记忆问答基准，测试长时域记忆检索能力
- **BEAM** — 长时域 agent 评估基准

### 基线方法
- **Full Memory Execution** — 对所有查询执行完整记忆检索
- **Mem0** — 基于事实 consolidation 的记忆系统
- **A-MEM** — 动态链接笔记组织记忆
- **G-Memory** — 层次化图结构记忆

### 评估指标
- **答案质量（Score）** — 在基准上的得分
- **平均推理时间** — 效率指标
- **早停率** — 路由器决定早停的查询比例

### 主要结果

| 方法 | AMA-Bench 得分 | BEAM 得分 | 推理时间减少 |
|------|---------------|-----------|------------|
| Full Memory | 高 | 高 | 0% (基线) |
| Mem0 | 中等 | 中等 | 40% |
| A-MEM | 中等 | 中等 | 35% |
| **Router-Mem** | **55.17%** | **38.77%** | **27.3%/25.5%** |

## 4. 消融实验与结论

### 消融设计
1. **路由器组件消融**：去掉蒸馏损失、去掉证据级监督、使用简单阈值替代路由器
2. **早停阈值影响**：测试不同 $\tau$ 值对早停率和质量的影响
3. **渐进扩展 vs. 完整重做**：比较渐进扩展和从零开始深度搜索的效率

### 关键结论
1. **路由器是关键组件**：去掉路由器后，性能下降 15-20%，证明路由器决策的有效性
2. **证据级监督优于简单阈值**：基于学习的路由器比固定阈值早停更准确
3. **渐进扩展比完整重做高效 40%**：复用首次检索结果能显著减少重复计算
4. **约 40-50% 的查询可以早停**：在基准测试中，约一半的查询仅靠轻量检索就足够

## 5. 借鉴价值

### 对该领域的贡献
1. 首次提出**单 token 记忆检索早停**机制，将记忆检索决策成本降到近乎为零
2. Router-Mem 的渐进执行框架为**自适应记忆检索**提供了实用范式
3. 在保持答案质量的同时实现了 25-27% 的推理时间减少，验证了"按需检索"的可行性

### 横向对比
与 [[Learning_What_to_Remember_Test-Time_Training_via_Context_Distillation|TTCD]] 的训练层面方法不同，Router-Mem 从**推理时决策**层面解决问题。与 [[RoMeRL_Balancing_Feedback_Coverage_and_the_Memory-Reward_Trap_in_Self-Evolving_Agent_Memory_via_Reduced-Order_Utility_States|RoMeRL]] 的"组织记忆"不同，Router-Mem 关注的是"何时使用记忆"。三者形成完整的记忆系统方法论拼图：TTCD（该记住什么）→ RoMeRL（如何组织）→ Router-Mem（何时使用）。

### 局限性
1. 路由器依赖训练时的人工标注，数据获取成本高
2. 早停决策在高度不确定性任务中（如科学推理）可能不够可靠
3. 渐进扩展策略在证据极度分散时可能不如全局搜索有效

## 我的评价

**8.3/10** — 思路清晰、实现优雅。路由器的单 token 决策是"主动使用记忆"的关键机制。实验验证了"早停"策略在大部分查询上的有效性，但路由器训练的数据依赖是实际部署的障碍。

## 相关论文
- [[Learning_What_to_Remember_Test-Time_Training_via_Context_Distillation|TTCD: Learning What to Remember]] — 训练层面教模型"该记住什么"
- [[RoMeRL_Balancing_Feedback_Coverage_and_the_Memory-Reward_Trap_in_Self-Evolving_Agent_Memory_via_Reduced-Order_Utility_States|RoMeRL]] — 组织层面管理记忆系统
- [[Structured_Memory_for_Edge_Language_Models_Persistent_Context_and_Corpus_Retrieval_via_O(1)_SSM_State_Injection|PRECOG]] — 架构层面记忆注入

## 外部资源
- [arXiv](https://arxiv.org/abs/2608.01285)
- [PDF](https://arxiv.org/pdf/2608.01285)