---
date: "2026-08-03"
paper_id: "2607.29241"
title: "RecHarness: A Bandit-Routed Agentic Harness for Self-Evolving Recommender Systems"
authors: "Haoran Ling, Yuecheng Li, Zeyu Song, Jing Yao, Shuwen Kang, Chi Lu, Wenjin Wu, Peng Jiang"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - Bandit路由
  - 推荐系统优化
  - LLM Agent
  - 实验技能
quality_score: "8.5/10"
related_papers: []
created: "2026-08-03"
updated: "2026-08-03"
status: analyzed
---

# RecHarness: A Bandit-Routed Agentic Harness for Self-Evolving Recommender Systems

## 基础信息
- **论文ID**：2607.29241
- **作者**：Haoran Ling (Georgia Tech), Yuecheng Li, Zeyu Song, Jing Yao, Shuwen Kang, Chi Lu, Wenjin Wu, Peng Jiang (Kuaishou Technology)
- **机构**：Georgia Institute of Technology / Kuaishou Technology
- **发布时间**：2026-07-31
- **会议/期刊**：AAAI 2027 (投稿)
- **链接**：[arXiv](https://arxiv.org/abs/2607.29241) | [PDF](https://arxiv.org/pdf/2607.29241)
- **代码**：https://github.com/6lyc/RecHarness

## 摘要

### 英文摘要
Optimizing modern recommender models still depends heavily on engineers manually iterating over architectural, objective, and training-strategy changes. While LLM-based agents can automate this trial-and-error process, allowing the LLM to both select modification directions and generate concrete hypotheses often leads to unstable search under limited experiment budgets. Inspired by the above challenge, we propose RecHarness, a Bandit-Routed Agentic Harness for automated recommender model optimization. RecHarness separates the optimization process into two steps: a bandit router selects the next modification direction according to historical validation feedback, while the LLM generates a concrete optimization hypothesis and executable code edit within the selected direction. To sustain long-horizon exploration, RecHarness uses a jump-basin mechanism to activate a structural-jump arm when local edits stagnate. Across multiple recommendation tasks, datasets, and model backbones, RecHarness achieves more stable performance improvements and uses limited trial budgets more effectively than LLM-reasoning search. During a 7-day online A/B test on a large-scale short-video advertising platform, the selected candidate improves ADVV by 2.084%, Revenue by 0.534%, and Exposure by 0.559%.

### 中文翻译
优化现代推荐模型仍然严重依赖工程师手动迭代架构、目标和训练策略的修改。虽然基于 LLM 的 agent 可以自动化这个试错过程，但让 LLM 同时选择修改方向和生成具体假设往往导致在有限实验预算下的不稳定搜索。受此挑战启发，我们提出 RecHarness，一个用于自动化推荐模型优化的 Bandit 路由 Agentic Harness。RecHarness 将优化过程分为两步：bandit 路由器根据历史验证反馈选择下一个修改方向，LLM 在选定方向内生成具体的优化假设和可执行的代码修改。为了维持长期探索，RecHarness 使用一个跳跃盆地（jump-basin）机制，在局部编辑停滞时激活结构跳转臂。在多个推荐任务、数据集和模型骨干上的实验表明，RecHarness 比纯 LLM 推理搜索取得了更稳定的性能提升，更有效地利用了有限的试验预算。在一个大规模短视频广告平台上的 7 天在线 A/B 测试中，选出的候选方案使 ADVV 提升 2.084%，收入提升 0.534%，曝光提升 0.559%。

## 1. 解决什么问题？

### 背景
推荐系统模型的优化是一个持续迭代的过程——工程师们不断调整架构、损失函数、训练策略、正则化等，每次修改都需要训练、验证、分析结果，再决定下一步。这个过程可以自动化：让 LLM agent 写代码、跑实验、看结果、再改代码。但一个关键问题是：**LLM 的自由探索太发散**了。

### 问题是什么
核心问题：在有限实验预算下，如何高效地搜索推荐模型优化方案？

直接让 LLM 自由决定探索方向的问题：
1. **发散性强**：LLM 可能每次提出完全不同的修改方向，没有收敛性
2. **每次实验成本高**：推荐模型训练要跑数据，一次实验可能几小时
3. **反馈信号噪声大**：验证指标的波动可能掩盖真实改进

所以需要一种机制，既能利用 LLM 的代码生成能力，又能用经典算法（bandit）来**控制"往哪个方向探索"**，把 LLM 的创造力约束在更可能有效的方向上。

## 2. 用了什么方法？

### 核心思想
RecHarness 将优化过程拆分为**两层**：上层的**bandit 路由器**根据历史验证反馈，决定"这次应该改哪个方向"（比如改学习率调度 vs 改网络结构 vs 改损失函数）；下层的 **LLM** 在选定方向内生成具体的代码修改。这样，LLM 的创造力被约束在有效方向上，而 bandit 负责系统地探索-利用平衡。

### 方法架构

![[g1.png|800]]

> **图1：RecHarness 整体架构**。三层控制：(1) 人类定义优化上下文和候选编辑臂；(2) Bandit 路由器用验证反馈分配试验预算；(3) 实验技能 + LLM 推理生成假设和可执行代码修改。

**核心组件**：
1. **编辑臂（Edit Arms）**：预定义的可编辑维度，如学习率调度、dropout、嵌入维度、层数/注意力头数、序列池化策略、损失函数等。分为局部臂（local）和跳跃臂（jump）两类。
2. **Bandit 路由器**：对每个臂维护一个贝叶斯后验分布，用 Thompson 采样选择臂。验证反馈（验证分数相对于当前最优的改进量）用于更新后验。这比让 LLM 自由选择更稳定。
3. **实验技能（Experiment Skill）**：从历史实验记忆中提取的"实验经验"——记录哪些修改在类似场景下有效、哪些无效，形成可复用的方法论。
4. **跳跃盆地机制（Jump-Basin Mechanism）**：当局部编辑（如调参）停滞不改进时，激活结构跳转臂（如改架构、改损失函数），探索更大的优化空间。跳转后提供一个"重新调优窗口"，让模型在新结构上做局部适配。

### 关键创新
1. **Bandit 路由 + LLM 生成的分层架构** — 核心创新。用 bandit 控制"探索方向"（决策层面），用 LLM 做"具体实现"（生成层面）。这比纯 LLM 搜索更稳定，也比纯 HPO/NAS 更灵活（能处理代码级修改）。

2. **实验技能（Experiment Skill）** — 从历史实验轨迹中蒸馏出可复用的方法论，类似"在什么情况下应该怎么做"的经验知识，使 LLM 生成的修改更贴合当前场景。

3. **跳跃盆地机制** — 当局部调参陷入瓶颈时，自动触发结构级修改，并给予"重新调优窗口"评估新结构的潜力。这解决了局部优化 vs 全局搜索的经典权衡。

### 数学公式（Markdown LaTeX）

**优化目标**：
$$s^\star = \arg\max_{s \in \mathcal{S}} h(T, s) \quad \text{s.t.} \quad C(s) \le B$$

**编辑臂集合**：
$$\mathcal{A} = \mathcal{A}_{\text{local}} \cup \mathcal{A}_{\text{jump}}$$

**验证改进量**：
$$\Delta_t(a) = M(f_{t,a}) - s_t^\star$$

**臂的后验更新**：Thompson 采样，每个臂维护 Beta/Bernoulli 后验

## 3. 实验怎么设计的？

### 数据集与任务
- **顺序推荐**：多个推荐数据集，验证 HR@10
- **在线 A/B 测试**：大规模短视频广告平台，7 天

### 基线方法
- **直接 LLM 推理搜索**：让 LLM 自由选择方向 + 生成代码
- **AIDE**：树搜索策略
- **HPO/NAS**：传统超参数优化/架构搜索

### 主要结果
- **离线实验**：RecHarness 在所有推荐任务上一致优于纯 LLM 搜索，且更稳定（方差更小）
- **在线 A/B 测试**：ADVV +2.084%，Revenue +0.534%，Exposure +0.559%
- 试验预算利用效率更高：在有限试验次数内，RecHarness 找到更好方案的概率显著高于自由搜索

## 4. 消融实验与结论
- Bandit 路由 vs 随机选择：Bandit 路由显著更好
- 实验技能 vs 无技能：有实验技能时方案质量更高
- 跳跃盆地机制：在局部停滞时激活结构跳转确实能带来突破

## 5. 借鉴价值

### 对该领域的贡献
1. **提出"bandit 路由 + LLM 生成"的分层自进化架构**：用经典算法控制探索方向，用 LLM 做具体实现——这是对"自进化智能体"的重要设计模式贡献
2. **实验技能机制**：从历史中蒸馏方法论，使 LLM 不是每次都从零开始思考
3. **在线 A/B 测试验证**：在真实工业场景中验证了方法有效性

### 横向对比
- vs **纯 LLM 搜索**：RecHarness 更稳定、更高效，因为 bandit 路由约束了探索方向
- vs **HPO/NAS**：RecHarness 能处理代码级修改（如改损失函数、改架构），而 HPO/NAS 只能调预定义参数
- vs **EvoRec / NOVA**：这些方法也做推荐模型自进化，但 RecHarness 的 bandit 路由提供了更系统的探索-利用平衡

### 局限性
1. 编辑臂需要人工预定义，增加了部署成本
2. 实验技能的质量依赖于历史实验的积累
3. 主要验证了推荐系统场景，跨领域泛化性待验证

## 我的评价

**8.5/10** — 对"自进化智能体"有重要设计模式贡献。Bandit 路由 + LLM 生成的分层架构优雅地解决了"LLM 自由探索太发散"的问题，实验技能和跳跃盆地机制也很有工程价值。在线 A/B 测试验证增加了可信度。

## 相关论文
- [[MARS_Autonomous_Repair_for_Multi-Agent_Systems_via_Monte-Carlo_Tree_Search|MARS]] — 同样用搜索控制 agent 行为，但用 MCTS 而非 Bandit
- [[TransMem_Transforming_Hidden_States_into_Memory_for_Large_Language_Models|TransMem]] — 智能体记忆的另一种形式
- [[EvoRec]] — 推荐模型共进化，通过实验记忆蒸馏可复用策略

## 外部资源
- [arXiv: 2607.29241](https://arxiv.org/abs/2607.29241)
- [GitHub](https://github.com/6lyc/RecHarness)