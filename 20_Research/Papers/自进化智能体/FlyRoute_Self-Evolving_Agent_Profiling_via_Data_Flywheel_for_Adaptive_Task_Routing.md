---
date: "2026-08-04"
paper_id: "2605.22057"
title: "FlyRoute: Self-Evolving Agent Profiling via Data Flywheel for Adaptive Task Routing"
authors: "Rongjun Li, Ziyu Zhou, Yihang Wu"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - Agent-Routing
  - Data-Flywheel
  - Continual-Profiling
quality_score: "7.5/10"
related_papers: []
created: "2026-08-04"
updated: "2026-08-04"
status: analyzed
---

# FlyRoute: Self-Evolving Agent Profiling via Data Flywheel for Adaptive Task Routing

## 基础信息
- **论文ID**：2605.22057
- **作者**：Rongjun Li, Ziyu Zhou, Yihang Wu
- **机构**：IT Innovation and Research Center, Huawei Technologies
- **发布时间**：2026-05-21 (v1), 2026-07-23 (v2)
- **会议/期刊**：arXiv cs.CL
- **链接**：[arXiv](https://arxiv.org/abs/2605.22057) | [PDF](https://arxiv.org/pdf/2605.22057)

## 摘要

### 英文摘要
Enterprise routers assign queries to expert agents, yet deployed agent profiles often become stale as prompts, tools and underlying models evolve, while developers rarely maintain descriptions or exemplars after registration. We present FlyRoute, a continual agent-profiling framework that grows capability evidence from deployment traffic: the router dispatches candidate agents, a quality-gate retains only satisfactory query-agent interactions as profiling evidence, accumulated evidence is periodically distilled into updated capability descriptions, and those descriptions are combined with BM25-retrieved successes in an LLM router. To make this flywheel data-efficient, FlyRoute introduces a targeted exploration policy that combines profile-coverage uncertainty, BM25 relevance, and lexical novelty, prioritizing under-profiled agents only for plausible queries while reducing redundant evidence collection. Importantly, profile construction relies solely on routed interactions and quality-gated responses. In experiments on a proprietary enterprise developer-support benchmark of real routed queries, FlyRoute improves a same-backbone zero-shot LLM router from 72.57% to 78.04% with only five seed queries per agent, showing that profile retrieval already strengthens cold-start routing. After replaying 7,211 training queries through the flywheel, accuracy rises to 89.83% (+17.26pp over zero-shot; +11.79pp over cold start), with consistent gains across four expert domains under standard single-gold routing accuracy. These results suggest that continually updated profiles can substantially improve routing quality without retraining the underlying router.

### 中文翻译
企业级路由器将查询分配给专家智能体，但部署后的智能体画像往往随着提示词、工具和底层模型的变化而变得陈旧，而开发者在注册后很少维护描述或示例。我们提出了 FlyRoute，一个持续智能体画像框架，它从部署流量中增长能力证据：路由器分派候选智能体，质量门控仅保留满意的查询-智能体交互作为画像证据，积累的证据被定期提炼为更新的能力描述，这些描述与 BM25 检索到的成功案例一起注入 LLM 路由器。为使这一数据飞轮高效，FlyRoute 引入了针对性的探索策略，结合画像覆盖不确定性、BM25 相关性和词汇新颖性，优先为不明确的智能体分配合理的查询，同时减少冗余证据收集。重要的是，画像构建仅依赖于路由交互和质量门控响应。在我们的专有企业开发者支持基准测试中，FlyRoute 将同骨干零样本 LLM 路由器从 72.57% 提升至 78.04%（仅需每个智能体 5 个种子查询），表明画像检索已能增强冷启动路由。通过飞轮处理 7,211 条训练查询后，准确率提升至 89.83%（比零样本提升 +17.26pp，比冷启动提升 +11.79pp），在四个专家领域上均有一致性提升。这些结果表明，持续更新的画像可以在不重新训练路由器的情况下显著提升路由质量。

## 1. 解决什么问题？

### 背景
多智能体系统（MAS）中有一个核心组件叫"路由器"（Router），它的任务就是决定：一个用户发来的问题，应该交给哪个专家智能体去处理。比如在华为的企业技术支持场景中，有四个领域专家：云服务、AI 加速器、服务器硬件、移动操作系统。路由器需要根据用户的问题内容，判断哪个专家最擅长回答这个问题。

传统做法是：每个智能体注册时，开发者会给它写一段文字描述，比如"这个智能体能处理云服务相关问题"，并附上几个示例问题。路由器就靠这些静态信息来做决策。

### 问题是什么
这个方案有两个根本问题：

1. **注册时的描述不可靠**：开发者常常没时间写精确的描述，而且智能体的行为由系统提示词、工具集和底层模型共同决定——这些东西都在持续迭代中。写出来的描述很快就过时了。

2. **部署后能力会变化**：开发者可能更新了提示词让它能处理新场景、接入了新工具、或者换了一个更强的模型。但路由器还在用注册时的旧信息做决策，结果就是"张冠李戴"——把问题分给了能力已经变化的智能体，或者没分给新增了能力的智能体。

核心矛盾：**智能体在持续进化，但它的画像（Profile）却是静态的、从注册后就再也不更新了。**

## 2. 用了什么方法？

### 核心思想
FlyRoute 的核心是**用成功的路由交互来反向更新智能体画像**——每次成功处理一个问题，就把这个问题作为证据存下来，定期把一堆证据浓缩成画像描述，路由器看到更准确的画像后就能做出更好的路由决策，好的路由决策又产生更多高质量的证据，形成"数据飞轮"的自增强循环。

### 方法架构

![[Figure1.pdf|800]]

> 图1：FlyRoute 闭环数据飞轮：自适应画像、不确定性驱动的探索、画像感知路由

**整体流程（闭环飞轮）：**

```
用户查询
    │
    ▼
[路由器] ── 利用画像 + BM25 检索做决策
    │
    ├── 利用（Exploitation）：LLM 根据当前画像选择候选智能体
    └── 探索（Exploration）：对画像不明确的智能体，额外派发可能相关的问题
    │
    ▼
[智能体] 产生响应
    │
    ▼
[质量门控]  LLM-as-Judge 打分，决定是否保留
    │
    ▼
[成功案例库] 累积成功 (q, r, score) 三元组
    │
    ▼
[能力蒸馏] 每收集 M 个新成功案例，LLM 提炼出新的画像描述
    │
    └──→ 更新后的画像 → 注入路由器 → 循环
```

**核心组件详解：**

**1. 画像结构（Profile Structure）**：每个智能体维护三个元素：
- **种子描述** $d_i^{\text{seed}}$：开发者注册时提供的初始描述，可能不准确
- **学习描述** $d_i^{\text{learn}}$：从成功案例中自动蒸馏出的能力描述，初始为空
- **成功案例库** $\mathcal{E}_i = \{(q_j, r_j, s_j)\}$：质量门控分数 $s_j \geq \theta$ 的查询-响应对

**2. 画像更新**：质量门控打分 $s_i \in [0,1]$，若 $s_i \geq \theta$，则三元组加入成功案例库：
$$\mathcal{E}_i \leftarrow \mathcal{E}_i \cup \{(q, r_i, s_i)\}$$

**3. 能力蒸馏**：每积累 $M$ 个新成功案例，用 LLM 基于种子描述 + 最近成功案例生成更新后的学习描述 $d_i^{\text{learn}}$

**4. 路由决策**：利用时，LLM 路由器看到每个智能体的活跃描述（有学习描述就用学习描述，否则用种子描述）+ BM25 检索到的 top-k 成功案例作为上下文

### 关键创新
1. **持续画像 (Continual Profiling)** — 首次将智能体画像从"一次性注册"转变为"持续从部署流量中学习"的范式，画像随着路由交互不断自我进化
2. **不确定性驱动的探索策略 (Uncertainty-Driven Exploration)** — 提出结合画像覆盖不确定性、BM25 相关性和词汇新颖性的探索策略，避免盲目广播或纯利用，高效收集画像证据
3. **数据飞轮闭环 (Data Flywheel)** — 将路由、质量门控、画像积累、能力蒸馏整合为闭环系统，路由决策质量随着飞轮转动自动提升，无需重新训练底层路由器

### 数学公式（Markdown LaTeX）

**画像不确定性**（Profile Uncertainty）：
$$U(a_i) = \frac{1}{1 + |\mathcal{E}_i|^{\alpha}}$$

其中 $|\mathcal{E}_i|$ 是成功案例数，$\alpha$ 控制衰减速度。案例越少，不确定性越高，探索压力越大。

**基础探索值**（Base Exploration Value）：
$$V_{\text{explore}}(q, a_i) = U(a_i) \cdot R(q, a_i)$$

其中 $R(q, a_i)$ 是 BM25 检索归一化相关性分数，确保探索只针对"可能相关"的智能体。

**最终探索分数**（Final Exploration Score）：
$$V_{\text{explore}}^{+}(q, a_i) = U(a_i) \cdot R(q, a_i) \cdot \bigl(1 + \beta \cdot N(q, a_i)\bigr)$$

其中新颖性 $N(q, a_i) = 1 - R(q, a_i)$，$\beta$ 控制对低冗余候选的偏好强度。

## 3. 实验怎么设计的？

### 数据集

使用华为内部企业开发者支持数据集，涵盖四个业务领域：

| 领域 | 训练集 | 测试集 |
|------|--------|--------|
| 云服务 (Cloud Services) | 3,631 | 610 |
| AI 加速器 (AI Accelerator) | 946 | 292 |
| 服务器硬件 (Server Hardware) | 1,044 | 294 |
| 移动操作系统 (Mobile OS) | 1,590 | 102 |
| **总计** | **7,211** | **1,298** |

每个查询只有一个标注的"金牌"专家智能体。智能体初始化时只有 5 个种子示例和简短的开发者描述。

### 基线方法
- **LLM Router**：使用 Qwen3-8B 直接根据静态种子描述做路由决策，无检索、无画像更新
- **FlyRoute (cold)**：使用完整系统的 BM25+LLM 路由器，但成功案例库中只有 5 个种子示例（冷启动状态）
- **FlyRoute (flywheel)**：训练数据全部流过飞轮后的完整系统

### 评估指标
- **路由准确率 (Routing Accuracy)**：测试集上路由器正确预测金牌智能体的比例，同时报告各领域子集上的准确率

### 主要结果

| 方法 | 总体 | 云服务 | AI 加速器 | 服务器硬件 | 移动 OS |
|------|------|--------|-----------|-----------|---------|
| LLM Router | 72.57 | 93.61 | 62.33 | 37.41 | 77.45 |
| FlyRoute (cold) | 78.04 | 82.30 | 78.42 | 69.05 | 77.45 |
| FlyRoute (flywheel) | **89.83** | **94.26** | **88.70** | **81.29** | **91.18** |

**数据飞轮效果**（随训练数据量增加，准确率变化）：

| 训练查询数 | 总体 | 云服务 | AI 加速器 | 服务器硬件 | 移动 OS |
|-----------|------|--------|-----------|-----------|---------|
| 0 (冷启动) | 78.04 | 82.30 | 78.42 | 69.05 | 77.45 |
| 500 | 84.05 | 93.61 | 83.56 | 64.63 | 84.31 |
| 1,000 | 85.13 | 92.79 | 85.62 | 68.71 | 85.29 |
| 2,000 | 85.75 | 91.80 | 86.64 | 72.11 | 86.27 |
| 4,000 | 88.44 | 93.77 | 86.99 | 78.57 | 89.22 |
| 7,211 | **89.83** | **94.26** | **88.70** | **81.29** | **91.18** |
| $\Delta$ | +11.79 | +11.96 | +10.28 | +12.24 | +13.73 |

**关键发现**：
- 仅靠种子示例 + BM25 检索（冷启动）就能从 72.57% 提升到 78.04%，说明检索本身已有价值
- 飞轮完整运转后达到 89.83%，比零样本提升 +17.26pp，比冷启动再提升 +11.79pp
- 所有四个领域都有一致性提升，最弱的领域（服务器硬件）从 37.41% 提升到 81.29%

## 4. 消融实验与结论

### 消融设计

在完整训练流上，分别移除以下组件，观察性能变化：

| 配置 | 总体 | 云服务 | AI 加速器 | 服务器硬件 | 移动 OS |
|------|------|--------|-----------|-----------|---------|
| FlyRoute (完整) | **89.83** | **94.26** | **88.70** | **81.29** | **91.18** |
| 移除 Novelty | 89.06 | 94.43 | 88.36 | 79.59 | 86.27 |
| 移除 Distillation | 89.29 | 94.43 | 86.99 | 81.63 | 87.25 |
| 移除 Exploration | 88.52 | 93.44 | 88.70 | 77.89 | 89.22 |
| 移除 Judge (质量门控) | 88.44 | 91.15 | 91.44 | 79.93 | 88.24 |

**探索策略对比**（500 条训练查询后）：

| 策略 | 最终准确率 (%) | $\Delta$ (100--500 的增益) |
|------|---------------|--------------------------|
| 无探索 (纯利用) | 81.05 | +3.01 |
| $\epsilon$-Greedy ($\epsilon=0.3$) | 81.90 | +3.86 |
| 随机广播 | 81.97 | +3.93 |
| **FlyRoute** | **84.05** | **+6.01** |

### 关键结论
1. **质量门控最重要**：移除 LLM-as-Judge 质量门控导致最大降幅（-1.39pp），说明可靠证据收集是飞轮的基础
2. **探索策略次重要**：移除探索策略导致 -1.31pp 降幅，清晰的探索策略比 $\epsilon$-greedy 和随机广播更有效（+6.01 vs +3.86/+3.93 的增益）
3. **新颖性重加权和蒸馏提供互补收益**：单独移除各自有 0.5-0.8pp 降幅，但后期 BM25 检索能力强时蒸馏的边际收益变小
4. **探索策略在早期最有效**：500 条查询时差距明显，但到 7,211 条后各策略收敛（纯利用和 $\epsilon$-greedy 都到 88.52%），说明后期利用和大检索库主导了性能

## 5. 借鉴价值

### 对该领域的贡献
- **范式创新**：首次将智能体画像从"静态注册"转变为"持续从部署流量中自进化"，解决了企业部署中画像过期这一实际痛点
- **数据飞轮机制**：提出路由决策 -> 质量门控 -> 证据积累 -> 能力蒸馏 -> 更新画像 -> 更好路由的闭环框架，路由器无需重新训练就能持续提升
- **高效的探索策略**：基于画像不确定性 + BM25 相关性 + 词汇新颖性的组合探索，比随机广播和 $\epsilon$-greedy 更高效，尤其适合冷启动阶段

### 横向对比
- 与 FrugalGPT、HybridLLM、RouteLLM 等模型路由工作相比，FlyRoute 关注的不是"在多个模型中选一个合适的"，而是"为多个领域专家智能体维护动态画像"
- 与 MoDEM、TCAR 等任务路由工作相比，这些方法依赖注册时固定的画像/分类器，FlyRoute 则通过部署交互持续更新画像
- 与 AgentRouter（知识图谱路由）相比，FlyRoute 不需要在每次新增智能体时重建图谱，启动成本更低
- 独特性在于：**首次将 active learning 的思想应用于智能体画像构建**，把探索策略从"优化固定分类器"转变为"为不确定的画像收集证据"

### 局限性
1. **数据集不公开**：使用华为内部专有数据，限制了外部可复现性和跨领域/语言的泛化性验证
2. **缺乏能力迁移实验**：论文假设智能体能力会变化，但实验中没有做"人为改变智能体提示词/工具/模型"的干预实验，只验证了持续画像在静态智能体上的累积效果
3. **依赖 LLM-as-Judge 质量**：默认使用 LLM-as-Judge 作为质量门控，路由性能可能对 Judge 的校准、提示词设计和模型选择敏感
4. **智能体规模有限**：只有 4 个专家领域，更大规模智能体生态下的效果未验证

## 我的评价

**7.5/10** — 想法很实用，数据飞轮机制设计清晰，不确定性驱动的探索策略有创新性，但实验完全基于华为内部数据且缺乏"能力迁移"的干预验证，降低了外部可信度和通用性证明力度。

## 相关论文
- [[MoDEM|MoDEM: A Modular Domain Expert Model]] — 使用监督分类器做领域路由，但画像固定
- [[TCAR|TCAR: Task-Aware Agent Routing]] — 生成自然语言理由后选择智能体，画像静态
- [[AgentRouter|AgentRouter: Graph-Based Multi-Agent Routing]] — 知识图谱路由，新增智能体需重建图谱
- [[RouteLLM|RouteLLM: Preference-Driven LLM Routing]] — 偏好驱动的模型路由，关注模型选择而非画像维护
- [[FrugalGPT|FrugalGPT: Cost-Quality Trade-offs in LLM Cascades]] — 模型级联和成本优化，与画像进化正交

## 外部资源
- [arXiv 页面](https://arxiv.org/abs/2605.22057)
- [PDF 下载](https://arxiv.org/pdf/2605.22057)
- 代码：未公开