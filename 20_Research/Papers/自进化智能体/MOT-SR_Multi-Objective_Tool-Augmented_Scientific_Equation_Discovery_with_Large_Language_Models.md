---
date: "2026-08-03"
paper_id: "2607.29561"
title: "MOT-SR: Multi-Objective Tool-Augmented Scientific Equation Discovery with Large Language Models"
authors: "Boxiao Wang, Runxiang Wang, Kai Li, Chongming Li, Zhiwei Chen, Yifan Zhang, Jian Cheng"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - 符号回归
  - 多目标优化
  - 工具增强
  - 科学发现
quality_score: "7.8/10"
related_papers: []
created: "2026-08-03"
updated: "2026-08-03"
status: analyzed
---

# MOT-SR: Multi-Objective Tool-Augmented Scientific Equation Discovery with Large Language Models

## 基础信息
- **论文ID**：2607.29561
- **作者**：Boxiao Wang, Runxiang Wang, Kai Li, Chongming Li, Zhiwei Chen, Yifan Zhang, Jian Cheng
- **机构**：清华大学 / 北京航空航天大学
- **发布时间**：2026-07-31
- **会议/期刊**：ICML 2026 (投稿)
- **链接**：[arXiv](https://arxiv.org/abs/2607.29561) | [PDF](https://arxiv.org/pdf/2607.29561)

## 摘要

### 英文摘要
Symbolic Regression (SR) aims to discover analytical equations from observational data and plays a central role in scientific modeling. While recent Large Language Model (LLM) based approaches show promise, they face two limitations. First, they lack data analysis mechanisms for uncovering variable dependencies, which reduces the efficiency of equation discovery. Second, most methods rely on single-objective evaluation focused solely on fitting error. This neglect of structural complexity and generalization often causes models to converge prematurely to local optima. We propose Multi-Objective Tool-augmented Symbolic Regression (MOT-SR), a unified framework that integrates external analytical tools to extract structural priors and guide equation generation, while jointly optimizing for accuracy, complexity, and generalization via a multi-objective evaluation module that maintains a dynamic Pareto front. Across 40 standard tasks, MOT-SR outperforms existing SR methods in accuracy, generalization, and efficiency. We further validate MOT-SR on extreme mass-ratio inspiral (EMRI) orbital modeling, an important problem in space-based gravitational-wave astronomy.

### 中文翻译
符号回归（SR）旨在从观测数据中发现解析方程，在科学建模中扮演核心角色。虽然基于 LLM 的方法展现了潜力，但存在两个局限：一是缺乏发现变量依赖关系的数据分析机制，二是大多数方法依赖单一目标评估（仅关注拟合误差），忽略结构复杂度和泛化能力。我们提出 MOT-SR，一个统一框架，集成外部分析工具提取结构先验知识引导方程生成，同时通过多目标评估模块联合优化精度、复杂度和泛化能力，维护动态 Pareto 前沿。

## 1. 解决什么问题？

### 背景
符号回归是从数据中自动发现数学方程。传统方法如 GP（遗传编程）搜索空间大、效率低，LLM 方法可以更快生成候选方程，但缺乏对数据结构的深度理解和多目标权衡。

### 问题是什么
两个关键问题：(1) LLM 缺乏数据预分析能力，无法先发现变量间的依赖关系来指导搜索；(2) 单目标优化（只拟合误差）容易陷入局部最优，忽略方程简洁性和泛化能力。

## 2. 用了什么方法？

### 核心思想
MOT-SR 是一个**闭环 LLM 系统**，集成外部分析工具提取结构先验，用多目标评估维护 Pareto 前沿，并通过两个协作的 LLM 模块（元策略生成器 + 方程生成器）持续迭代优化。

![[main_figure_page1.png|800]]

> **图1：MOT-SR 整体框架**。外部分析工具提取结构先验 → 元策略生成器选择工具和合成策略 → 方程生成器生成候选方程 → 多目标评估维护 Pareto 前沿 → 反馈循环

### 关键创新
1. **外部分析工具集成** — 使用工具（如相关性分析、维度分析、对称性检测）提取数据中的结构先验，指导方程生成方向
2. **多目标 Pareto 优化** — 同时优化精度、复杂度和泛化能力，维护动态 Pareto 前沿，避免单目标陷阱
3. **闭环自进化** — 元策略生成器根据 Pareto 前沿结果不断调整策略，形成自进化循环

## 3. 实验怎么设计的？

### 数据集
- 40 个标准符号回归任务（标准基准集）
- EMRI 轨道建模（引力波天文学）

### 基线方法
- GP（遗传编程）、传统 SR 方法、LLM-based SR 基线

### 主要结果
- 在精度、泛化能力和效率上均优于现有 SR 方法
- 在 EMRI 轨道建模中，发现的校正方程在长周期轨迹积分误差上最低

## 4. 借鉴价值

### 对该领域的贡献
1. 展示了"工具增强 + 多目标优化 + 闭环自进化"在科学发现中的应用
2. 对自进化智能体中的多目标反馈、自我改进和工具增强搜索有参考价值

### 局限性
1. 任务限定在符号回归，通用性待验证
2. 外部分析工具的种类和效果依赖于人工设计

## 我的评价

**7.8/10** — 工具增强 + 多目标优化 + 闭环自进化的设计思路对自进化智能体有参考价值。Pareto 前沿维护和元策略生成器机制可迁移到其他优化场景。

## 相关论文
- [[RecHarness_A_Bandit-Routed_Agentic_Harness_for_Self-Evolving_Recommender_Systems|RecHarness]] — 同样使用工具增强和闭环优化，但面向推荐系统
- [[SeekBrain_An_Autonomous_Multi-Agent_System_for_Accelerating_Neuroscience_Discovery|SeekBrain]] — 科学发现领域的另一个智能体应用

## 外部资源
- [arXiv: 2607.29561](https://arxiv.org/abs/2607.29561)