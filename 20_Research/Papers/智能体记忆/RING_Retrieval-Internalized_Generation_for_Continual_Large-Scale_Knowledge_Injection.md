---
date: "2026-08-06"
paper_id: "2608.01630v1"
title: "RING: Retrieval-Internalized Generation for Continual Large-Scale Knowledge Injection"
authors: "Shicheng Xu, Liang Pang, Liyi Chen, Zihao Wei, Jingcheng Deng, Yan Gao, Yi Wu, Yao Hu, Huawei Shen, Xueqi Cheng"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - 知识注入
  - 检索内化
  - 混合专家
  - 强化学习
quality_score: "8.3/10"
related_papers: []
created: "2026-08-06"
updated: "2026-08-06"
status: analyzed
---

# RING: Retrieval-Internalized Generation for Continual Large-Scale Knowledge Injection

## 基础信息
- **论文ID**：2608.01630v1
- **作者**：Shicheng Xu, Liang Pang, Liyi Chen, Zihao Wei, Jingcheng Deng, Yan Gao, Yi Wu, Yao Hu, Huawei Shen, Xueqi Cheng
- **机构**：--
- **发布时间**：2026-08-03
- **会议/期刊**：cs.CL, cs.AI（arXiv 预印本）
- **链接**：[arXiv](https://arxiv.org/abs/2608.01630v1) | [PDF](https://arxiv.org/pdf/2608.01630v1)

## 摘要

### 英文摘要
Retrieval-augmented generation (RAG) improves factuality but adds latency and engineering overhead at serving time. We propose RING (Retrieval-Internalized Generation), a holistic paradigm spanning both architecture and training that injects large-scale external knowledge into a Mixture-of-Memory Experts and learns parametric search over this internal memory via reinforcement learning, removing the external retriever entirely. Training proceeds in three stages: continued pre-training injects new corpora into a Knowledge Expert via our novel Dual Causal Attention; supervised fine-tuning teaches a "search-then-answer" pattern; and reinforcement learning with hierarchical rewards optimizes the routing-and-search policy over the parametric memory. Unlike prior parametric injection methods that pair internal memory with a fixed or rule-based retriever, RING learns its retrieval policy directly from task signals. We further frame RING theoretically as a search-free approximation to the classical RAG objective. To evaluate large-scale injection of genuinely new knowledge without test-time leakage, we further construct News-2025, a benchmark built from news strictly post-dating the base LLM's pretraining cutoff. RING matches or surpasses both search-based RAG and parametric injection baselines in accuracy and efficiency.

### 中文翻译
检索增强生成（RAG）提高了事实性，但增加了服务时的延迟和工程开销。本文提出 RING，一个涵盖架构和训练的整体范式，将大规模外部知识注入到混合记忆专家（Mixture-of-Memory Experts）中，并通过强化学习学习对内部记忆的参数化搜索，完全移除外部检索器。训练分为三个阶段：连续预训练通过双因果注意力将新语料注入知识专家；监督微调教导"搜索-然后-回答"的模式；强化学习用层次化奖励优化对参数化记忆的路由和搜索策略。与之前将内部记忆与固定或规则检索器配对的方法不同，RING 直接从任务信号中学习检索策略。论文进一步从理论上将 RING 框架为经典 RAG 目标的无搜索近似。

## 1. 解决什么问题？

### 背景
想让 LLM 掌握新知识，目前有两条路：RAG（检索增强生成）和参数化注入（继续训练/微调）。RAG 灵活但每次推理都要查外部数据库，延迟高、工程复杂；参数化注入把知识"写进"模型权重，速度快但知识更新难、且容易遗忘。

### 问题是什么
有没有第三条路——既不需要每次推理都查外部数据库，又能像 RAG 一样灵活地检索和使用知识？RING 的回答是：把检索器"内化"到模型参数中，让模型自己学会在自己的参数化记忆里搜索。

## 2. 用了什么方法？

### 核心思想
RING 把外部知识注入到 MoE 架构的"知识专家"中，然后让模型通过 RL 学会在参数化记忆中进行搜索——完全不需要外部检索器，推理时一步到位。

### 方法架构

![[2608.01630_overview_page1.png|800]]

> 图1：RING 整体架构——MoE 架构中的知识专家存储外部知识，路由和搜索策略由 RL 优化。

![[2608.01630_DCA_page1.png|600]]

> 图2：双因果注意力（Dual Causal Attention）——将新语料注入知识专家的核心机制。

![[2608.01630_MoE_page1.png|600]]

> 图3：混合记忆专家（Mixture-of-Memory Experts）架构。

![[2608.01630_effet_of_RL_page1.png|600]]

> 图4：RL 训练对路由和搜索策略的影响。

### 关键创新
1. **混合记忆专家（MoME）** — 将 MoE 中的"专家"重新定义为"知识专家"，每个专家存储特定领域的知识，路由决定查询哪个专家。
2. **双因果注意力（Dual Causal Attention）** — 一种新的注意力机制，在继续预训练时同时保留原有知识和注入新知识，缓解灾难性遗忘。
3. **RL 学习的检索策略** — 不再是固定规则或启发式检索，而是通过 RL 从任务信号中学习何时、以及如何搜索参数化记忆。
4. **News-2025 基准** — 构建了一个严格在 LLM 预训练截止日期之后发布的新闻基准，确保评估的是真正的"新知识"注入，避免测试时泄露。

### 数学公式（Markdown LaTeX）
- 经典 RAG 目标：$P(y|x) = \sum_{z \in \mathcal{Z}} P(y|x, z) P(z|x)$，其中 $z$ 是检索到的文档。
- RING 的无搜索近似：$P_{\text{RING}}(y|x) \approx \sum_{k=1}^K g_k(x) \cdot P_{\text{KE}_k}(y|x)$，其中 $g_k$ 是路由权重，$\text{KE}_k$ 是第 $k$ 个知识专家。
- RL 奖励：$R = R_{acc} + \lambda_1 R_{faith} - \lambda_2 C_{search}$，其中 $R_{acc}$ 是准确率，$R_{faith}$ 是忠实度，$C_{search}$ 是搜索成本。

## 3. 实验怎么设计的？

### 数据集
- **News-2025**：专为本文构建的基准，新闻严格在 LLM 预训练截止日期之后发布
- 标准知识注入/问答基准

### 基线方法
- 搜索式 RAG（标准检索增强生成）
- 参数化注入方法（继续训练、微调）

### 评估指标
- **准确率**：问答正确率
- **效率**：推理延迟
- **忠实度**：生成内容是否忠实于注入的知识

### 主要结果

| 方法 | 准确率 | 推理延迟 |
|------|------|------|
| 搜索式 RAG | 基线 | 高（需外部检索） |
| 参数化注入 | 基线 | 低 |
| **RING** | **匹配或超越两者** | **低（无外部检索）** |

RING 在准确率上匹配或超越了两类基线方法，同时推理延迟与参数化注入方法相当（无需外部检索）。

## 4. 消融实验与结论

### 消融设计
- 移除双因果注意力 → 标准注意力
- 固定路由策略 → 不学习路由
- 移除 RL 阶段 → 只用 SFT
- 不同知识专家数量

### 关键结论
1. 双因果注意力是缓解灾难性遗忘的关键——没有它，新知识注入会导致旧知识大幅下降
2. RL 学习的检索策略显著优于固定规则——模型能根据任务自适应调整搜索策略
3. 知识专家数量与性能正相关，但收益递减
4. 理论与实验一致：RING 确实可以看作是 RAG 的无搜索近似

## 5. 借鉴价值

### 对该领域的贡献
提出了一种"内化检索"的新范式，将外部知识注入与参数化搜索结合，去掉了外部检索器的同时保持了 RAG 的灵活性。对智能体记忆系统的架构设计有重要参考价值。

### 横向对比
与传统的 RAG 和参数化注入相比，RING 的独特之处在于用 MoE + RL 实现了"不需要外部检索器的检索"——它把检索变成了模型内部的一个参数化过程。与 MemSIF 的双轨记忆相比，RING 更侧重知识的注入和搜索，而 MemSIF 更侧重交互到事实的转换。

### 局限性
- 训练流程复杂（三阶段训练），实施门槛高
- 知识注入的规模受限于 MoE 专家数量，极端大规模知识注入可能有瓶颈
- News-2025 基准的覆盖范围有限，更多场景的评估待验证
- 未讨论知识更新的频率和时效性维护

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[MemSIF_From_Structured_Interactions_to_Dual-Track_Fact_Memory_for_LLM_Agents|MemSIF]] (8.5/10)：双轨事实记忆，解决"记什么"和"怎么记"
- [[Metis_Memory_Foundation_Model|Metis]]：记忆基础模型
- [[TransMem_Transforming_Hidden_States_into_Memory_for_Large_Language_Models|TransMem]]：隐状态转记忆
- [[Infini_Memory_Maintainable_Topic_Documents_for_Long-Term_LLM_Agent_Memory|Infini Memory]]：主题文档维护

### 对比分析

| 对比维度 | RING（本文） | Metis | MemSIF |
|----------|-------------|-------|--------|
| 核心问题 | 将外部检索内化为参数化搜索 | 通用的记忆表征学习 | 交互到事实的转换 |
| 知识来源 | 继续预训练注入新语料 | 从对话/交互中学习 | 结构化交互提取 |
| 搜索机制 | RL 学习的路由策略 | 隐式表征匹配 | 按需事实生成 + 验证 |
| 外部依赖 | 无（完全内化） | 无（参数化） | 无（纯框架） |
| 训练复杂度 | 高（三阶段） | 中 | 低（无需训练） |
| 可扩展性 | 受限于 MoE 专家数 | 受限于模型容量 | 受限于话题分割质量 |

### 位置定位
- **本文在领域中的位置**：知识注入方向的**范式创新**——将 RAG 的外部检索"内化"为参数化过程。与 Metis（记忆表征）和 MemSIF（事实管理）形成互补，覆盖了"知识注入 → 存储 → 检索"链路的末端。
- **与已有论文的演进关系**：RAG（外部检索）→ 参数化注入（知识写进权重）→ RING（内化检索），三步走逻辑清晰。
- **后续研究方向**：简化三阶段训练流程，或与 MemSIF 结合——用 MemSIF 管理事实，用 RING 提供搜索。

## 我的评价

**8.3/10** — "内化检索"的思路很有创新性，MoE + RL 的组合设计合理。三阶段训练流程虽然复杂，但效果显著。对智能体记忆系统的架构设计有重要参考价值，特别是知识注入和参数化搜索的结合。

## 相关论文
- [[MemSIF_From_Structured_Interactions_to_Dual-Track_Fact_Memory_for_LLM_Agents|MemSIF]] — 双轨事实记忆，与 RING 的知识注入/搜索互补
- [[A-SR_Self-Evolving_Agentic_LLMs_for_Symbolic_Regression_via_Hierarchical_Coordination|A-SR]] — RL 驱动的策略优化思路相通

## 外部资源
- [arXiv](https://arxiv.org/abs/2608.01630v1)
- [PDF](https://arxiv.org/pdf/2608.01630v1)