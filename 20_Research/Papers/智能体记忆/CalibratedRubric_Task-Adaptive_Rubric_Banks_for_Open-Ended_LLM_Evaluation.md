---
date: "2026-08-03"
paper_id: "2607.29252"
title: "CalibratedRubric: Task-Adaptive Rubric Banks for Open-Ended LLM Evaluation"
authors: "Mengting Chen, Yanshu Sun, Wanting Liang, Beidi Luan, Rui Sun, Dezhi Chen, Jing Li, Zuo Bai"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - LLM评估
  - IRT
  - 评分标准
  - 贝叶斯校准
quality_score: "7.5/10"
related_papers: []
created: "2026-08-03"
updated: "2026-08-03"
status: analyzed
---

# CalibratedRubric: Task-Adaptive Rubric Banks for Open-Ended LLM Evaluation

## 基础信息
- **论文ID**：2607.29252
- **作者**：Mengting Chen, Yanshu Sun, Wanting Liang, Beidi Luan, Rui Sun, Dezhi Chen, Jing Li, Zuo Bai
- **机构**：FinStep / StepFun
- **发布时间**：2026-07-31
- **会议/期刊**：AAAI 2027 (投稿)
- **链接**：[arXiv](https://arxiv.org/abs/2607.29252) | [PDF](https://arxiv.org/pdf/2607.29252)

## 摘要

### 英文摘要
Reliable evaluation of open-ended LLM outputs requires fine-grained rubrics, yet expert curation is costly and difficult to scale. Existing automated pipelines rely on strict judge unanimity and binary variance filters, which cannot distinguish measurable rubrics from informative ones. We introduce CalibratedRubric, a task-adaptive framework that combines type-specific scoring, Bayesian rubric-measurability filtering, and item response theory (IRT)-based bank assembly. CalibratedRubric estimates each rubric's measurability with a Beta-Bernoulli agreement posterior and uses a submodular information-coverage objective to construct compact rubric banks over the observed capability range. Across financial, healthcare, general, and legal benchmarks, measurability filtering improves human-gold agreement on JudgmentBench from κ=0.604 to 0.743. IRT-based greedy selection requires only 49 rather than 131 rubrics to reach the target correlation on FinResearchBench.

### 中文翻译
可靠地评估开放式 LLM 输出需要细粒度评分标准（rubric），但专家编写成本高且难以扩展。现有自动化管道依赖严格的评委一致性和二元方差过滤，无法区分可测量的评分标准和信息丰富的评分标准。我们提出 CalibratedRubric，一个任务自适应框架，结合类型特定评分、贝叶斯评分标准可测量性过滤和基于项目反应理论（IRT）的标准库组装。

## 1. 解决什么问题？

### 背景
LLM 输出的开放式评估（如金融研究报告、法律文书）需要多维度的评分标准。人工编写和维护这些标准成本极高，自动化方法依赖评委一致性，但严格一致性会错误地丢弃信息丰富的标准。

### 问题是什么
如何在有限预算下，从大量候选评分标准中选出最有效、最能区分不同系统能力的评分标准库？难点在于：评委意见不一致不一定意味着标准不可靠，现有方法无法区分"噪声"和"信号"。

## 2. 用了什么方法？

### 核心思想
CalibratedRubric 用**贝叶斯后验**替代硬性一致性投票，用**项目反应理论（IRT）**的信息函数选择最有效的评分标准，用**次模贪心算法**在预算约束下构建紧凑的标准库。

![[2607.29252_framework_page1.png|800]]

> **图1：CalibratedRubric 框架**。任务类型决定评分规则 → 贝叶斯校准提供可测量性约束 → IRT 提供项目信息 → 预算约束下的标准库组装

### 关键创新
1. **贝叶斯评分标准校准** — 用 Beta-Bernoulli 后验估计每个标准可测量性概率，替代硬性一致性投票
2. **IRT 信息最大化选择** — 用项目信息函数（IIF）选择最能区分系统能力的标准，并用次模贪心确保覆盖多样性
3. **任务自适应评分** — 根据任务类型（证据推理、决策支持、高风险约束、创造性发散）选择不同的评分规则

## 3. 实验怎么设计的？

### 数据集
- FinResearchBench（金融）、HealthBench（医疗）、HelloBench（通用）、JudgmentBench（法律）

### 主要结果
- 贝叶斯过滤将 JudgmentBench 上的人-金标准一致性从 κ=0.604 提升到 0.743
- IRT 贪心选择只需 49 个标准即可达到 131 个标准的排序保真度
- 任务标签扰动 30% 时，系统区分度从 94.86 降到 83.95

## 4. 借鉴价值

### 对该领域的贡献
1. 用 IRT 和贝叶斯方法替代传统硬性过滤，显著提升了评估效率
2. 对自进化智能体的自动评价器设计有参考价值

### 局限性
1. 需要足够多的评委才能发挥贝叶斯校准的优势
2. 依赖 LLM 评委，存在系统性偏差

## 我的评价

**7.5/10** — 贝叶斯校准 + IRT 选择的设计优雅地解决了评分标准选择问题。对自进化智能体中自动评价器设计有参考价值，但方法本身偏评估方法论，非智能体记忆/自进化核心。

## 相关论文
- [[RecHarness_A_Bandit-Routed_Agentic_Harness_for_Self-Evolving_Recommender_Systems|RecHarness]] — 同样使用贝叶斯后验（bandit 路由）指导选择

## 外部资源
- [arXiv: 2607.29252](https://arxiv.org/abs/2607.29252)