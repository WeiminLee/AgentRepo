---
date: "2026-08-03"
paper_id: "2607.29347"
title: "SeekBrain: An Autonomous Multi-Agent System for Accelerating Neuroscience Discovery"
authors: "Jiamin Wu, Peishan Xiang, Jingyang Chen, Yuqing Zhu, Yuxi Li, Ling Luo, Qihao Zheng, Jialiang Zu, Yongchao Wu, Mindong Liu, Haitao Wu, Chaofan Hu, Yijie Sun, Yuqi Hang, Yu Zhu, Shuo Li, Yue Fan, Shiyang Feng, Wanghan Xu, Tianlei Zhang, Jie Zhang, Wenlong Zhang, Bo Zhang, Kai Wang, Lei Bai, Mianxin Liu, Wanli Ouyang, Jiulin Du, Chunfeng Song"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - 多智能体系统
  - 科学发现
  - 神经科学
  - 知识库
quality_score: "7.5/10"
related_papers: []
created: "2026-08-03"
updated: "2026-08-03"
status: analyzed
---

# SeekBrain: An Autonomous Multi-Agent System for Accelerating Neuroscience Discovery

## 基础信息
- **论文ID**：2607.29347
- **作者**：Jiamin Wu, Peishan Xiang, Jingyang Chen 等（上海人工智能实验室、复旦大学、中科院）
- **机构**：Shanghai Artificial Intelligence Laboratory / 复旦大学 / 中科院脑智卓越中心
- **发布时间**：2026-07-31
- **会议/期刊**：Nature Methods (投稿)
- **链接**：[arXiv](https://arxiv.org/abs/2607.29347) | [PDF](https://arxiv.org/pdf/2607.29347)

## 摘要

### 英文摘要
Modern neuroscience relies on integrating multi-scale, multimodal datasets to uncover the neural principles underlying intelligence. However, analytical challenges posed by highly heterogeneous data and fragmented workflows increasingly constrain discoveries. Here we introduce SeekBrain, an autonomous multi-agent framework designed to accelerate neuroscience discovery through domain-grounded hierarchical planning and cross-modal data analysis. SeekBrain dynamically constructs a repertoire of analysis recipes extracted from code-paper pairs. By coupling this codified expertise with agentic planning and execution engines, the framework scalably generates hypotheses and analytical pipelines on demand. Systematic evaluation on the expert-annotated BrainArena benchmark demonstrates that SeekBrain substantially outperforms state-of-the-art agent baselines across various analysis tasks. Crucially, when deployed in real-world research, SeekBrain integrated behavioral, neural, and anatomical data to reveal structured, distributed neural representations of larval zebrafish behavior and a shared axis of regional decoding strength across the brain in a mouse decision-making task.

### 中文翻译
现代神经科学依赖于整合多尺度、多模态数据集来揭示智能背后的神经原理。然而，高度异质性的数据和碎片化的工作流带来的分析挑战日益制约着发现。我们提出 SeekBrain，一个自主多智能体框架，通过领域驱动分层规划和跨模态数据分析加速神经科学发现。SeekBrain 从代码-论文对中动态构建分析方案（analysis recipes）知识库。通过将这种编码化的专业知识与智能体规划和执行引擎耦合，该框架可按需可扩展地生成假设和分析管道。在专家标注的 BrainArena 基准上的系统评估表明，SeekBrain 在各种分析任务上显著优于最先进的智能体基线。在实际研究部署中，SeekBrain 整合了行为、神经和解剖学数据，揭示了斑马鱼幼虫行为的结构化分布式神经表征，以及小鼠决策任务中跨脑区的区域解码强度共享轴。

## 1. 解决什么问题？

### 背景
神经科学研究产生大量异构数据：行为视频、钙成像、电生理记录、解剖学数据等。分析这些数据需要多种专门工具和领域知识。当前，研究人员依赖分散的工具和手动流程，效率低且难以复现。

### 问题是什么
如何构建一个能够自动理解和分析神经科学数据、生成假设并执行分析管道的智能系统？难点在于：(1) 数据模态高度异构（行为、神经、解剖等）；(2) 分析工具和流程碎片化；(3) 需要领域专业知识来设计分析方案。

## 2. 用了什么方法？

### 核心思想
SeekBrain 的核心是从**论文-代码对中自动提取可复用的"分析方案"（analysis recipes）**，构建领域知识库，然后通过多智能体规划和执行引擎将这些方案组合成针对新数据分析任务的工作流。

![[2607.29347_AI-Neuroscientist-Framework_page1.png|800]]

> **图1：SeekBrain 整体框架**。从代码-论文对中提取分析方案（analysis recipes）构建知识库，通过分层规划和执行引擎生成假设和分析管道。

**方法架构**：
1. **Analysis Recipe 提取**：从论文-代码对中自动提取分析方案（如"钙成像数据处理流程"），每个 recipe 包含输入/输出规范、工具依赖、处理步骤
2. **知识库构建**：将提取的 recipes 组织为可检索的知识库
3. **分层规划**：高层次规划器将任务分解为子任务，低层次执行器调用具体的 recipes
4. **多智能体执行**：多个专业 agent 协作执行分析管道

### 关键创新
1. **Analysis Recipe 知识库** — 从论文-代码对中自动提取可复用的分析方案，形成编码化的领域专业知识。这类似于 RecHarness 的"实验技能"概念
2. **分层规划 + 多智能体执行** — 将复杂分析任务分解为可执行的子任务
3. **BrainArena 基准** — 专家标注的神经科学分析任务评估基准

## 3. 实验怎么设计的？

### 数据集
- **BrainArena**：专家标注的神经科学分析任务基准（含多种数据模态和分析任务）
- **真实世界部署**：斑马鱼幼虫行为分析 + 小鼠决策任务中的跨脑区解码强度分析

### 主要结果
- SeekBrain 在 BrainArena 上显著优于 SOTA 智能体基线
- 在斑马鱼实验中揭示了结构化分布式神经表征
- 在小鼠任务中发现了跨脑区的区域解码强度共享轴

## 4. 借鉴价值

### 对该领域的贡献
1. 将"分析方案知识库"概念引入科学智能体——从论文-代码对中提取可复用的方法论，与 RecHarness 的"实验技能"有异曲同工之处
2. 展示了多智能体系统在真实科学发现中的应用潜力

### 局限性
1. 应用领域高度专一（神经科学），通用性有限
2. 知识库的构建和维护成本高
3. 分析方案质量依赖于论文-代码对的质量

## 我的评价

**7.5/10** — "分析方案知识库"与多智能体系统结合用于科学发现是一个有前景的方向。对智能体训练中"经验知识积累"的机制设计有参考价值，但领域专一性较强。

## 相关论文
- [[RecHarness_A_Bandit-Routed_Agentic_Harness_for_Self-Evolving_Recommender_Systems|RecHarness]] — 同样使用知识库（实验技能）指导智能体行为
- [[MARS_Autonomous_Repair_for_Multi-Agent_Systems_via_Monte-Carlo_Tree_Search|MARS]] — 多智能体系统的另一种应用

## 外部资源
- [arXiv: 2607.29347](https://arxiv.org/abs/2607.29347)