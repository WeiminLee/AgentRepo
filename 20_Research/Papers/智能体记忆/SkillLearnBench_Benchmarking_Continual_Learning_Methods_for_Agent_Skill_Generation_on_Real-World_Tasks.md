---
date: "2026-08-12"
paper_id: "2604.20087"
title: "SkillLearnBench: Benchmarking Continual Learning Methods for Agent Skill Generation on Real-World Tasks"
authors: "Shanshan Zhong, Yi Lu, Jingjie Ning, Yibing Wan, Lihan Feng, Yuyi Ao, Leonardo F. R. Ribeiro, Markus Dreyer, Sean Ammirati, Chenyan Xiong"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - 基准
  - skill-benchmark
  - continual-learning
quality_score: "8.6/10"
related_papers: ["MIND-Skill", "Progressive Agent Skill Generation", "Comprehensive Survey on Agent Skills", "ContinualSkillBench"]
created: "2026-08-12"
updated: "2026-08-12"
status: analyzed
---

# SkillLearnBench: Benchmarking Continual Learning Methods for Agent Skill Generation on Real-World Tasks

## 基础信息
- **论文ID**：arXiv:2604.20087
- **作者**：Shanshan Zhong, Yi Lu, Jingjie Ning, Yibing Wan, Lihan Feng, Yuyi Ao, Leonardo F. R. Ribeiro, Markus Dreyer, Sean Ammirati, Chenyan Xiong
- **机构**：--
- **发布时间**：2026-04-21
- **分类**：cs.CL, cs.LG
- **链接**：[arXiv](https://arxiv.org/abs/2604.20087) | [PDF](https://arxiv.org/pdf/2604.20087)
- **GitHub**：https://github.com/cxcscmu/SkillLearnBench

## 摘要

### 英文摘要
Skills have become the de facto way to enable LLM agents to perform complex real-world tasks with customized instructions, workflows, and tools, but how to learn them automatically and effectively remains unclear. We introduce SkillLearnBench, the first benchmark for evaluating continual skill learning methods, comprising 20 verified, skill-dependent tasks across 15 sub-domains derived from a real-world skill taxonomy, evaluated at three levels: skill quality, execution trajectory, and task outcome. Using this benchmark, we evaluate recent continual learning techniques, those leveraging one-shot, self/teacher feedback, and skill creator to generate skills from agent experiences. We find that all continual learning methods improve over the no-skill baseline, yet consistent gains remain elusive: no method leads across all tasks and LLMs, and scaling to stronger LLMs does not reliably help. Continual learning improves tasks with clear, reusable workflows but struggles on open-ended tasks, and using stronger LLM backbones does not consistently produce better skills. Our analysis also revealed that multiple iterations in continual learning facilitate genuine improvement via external feedback, whereas self-feedback alone induces recursive drift.

### 中文翻译
技能已成为 LLM 智能体执行复杂真实世界任务的事实标准方式，但如何自动且有效地学习技能仍不清楚。本文提出 SkillLearnBench——**首个评估持续技能学习方法的基准**，包含 20 个经过验证的、依赖技能的任务，涵盖 15 个子领域，源自真实世界的技能分类体系。评测在三个层面进行：技能质量、执行轨迹和任务结果。使用该基准评估了多种持续学习方法（一次性、自我/教师反馈、技能创建者）。结果发现：所有持续学习方法都优于无技能基线，但一致的增益仍难以实现——没有方法在所有任务和 LLM 上领先，扩展到更强的 LLM 也不可靠地带来帮助。持续学习能改善有清晰可重用工作流的任务，但在开放任务上表现不佳。分析还发现，多次迭代结合外部反馈能促进真正的改进，而仅靠自我反馈会导致递归漂移。

## 1. 解决什么问题？

### 背景
Agent skill（智能体技能）已经成为 LLM 智能体执行复杂任务的标准方式。但问题是：**技能怎么自动学习？** 目前的做法五花八门：有的靠人工写，有的靠 LLM 一次性生成，有的靠轨迹提取，有的靠持续学习。但没人知道哪种方法最好，因为缺乏统一的评测标准。

### 问题是什么
1. **没有统一基准**：不同方法用不同数据集、不同任务、不同指标评估，没法公平对比
2. **持续学习 vs 一次性学习**：到底持续学习（多次迭代改进技能）比一次性生成效果好在哪？没人系统回答过
3. **LLM 规模的影响**：用更强的 LLM（比如 GPT-5 vs GPT-4）是否一定能生成更好的技能？不一定
4. **自我反馈 vs 外部反馈**：自我改进是靠自我反思有效，还是必须有外部反馈？

## 2. 用了什么方法？

### 核心思想
构建一个**真实世界驱动的技能持续学习基准**：从真实的产品技能分类体系出发，选取 20 个典型任务，让不同方法在这些任务上反复生成/改进技能，然后在三个层面（技能质量、执行轨迹、任务结果）全面评测，找出"什么方法在什么场景下有效"。

### 基准设计

![[2604.20087_method_comparison_radar_page1.png|700]]

> 图1：各方法在多个维度上的雷达图对比，直观展示不同方法的能力分布。

#### 任务池
- **20 个任务**，覆盖 **15 个子领域**
- 源自真实世界的技能分类体系（real-world skill taxonomy）
- 任务类型：邮件处理、文档生成、数据分析、代码编写、API 调用等

#### 三层评测体系

| 层次 | 评测内容 | 衡量什么 |
|------|---------|---------|
| **Level 1: Skill Quality** | 技能本身的质量（完整性、可读性、正确性） | 技能的"制造质量" |
| **Level 2: Execution Trajectory** | 执行技能时智能体的行为轨迹 | 技能的"使用质量" |
| **Level 3: Task Outcome** | 最终任务完成结果 | 技能的"实际效果" |

#### 评估的方法

![[2604.20087_baselines.png|700]]

> 图2：评测的基线方法概览。

| 方法类别 | 描述 | 代表方法 |
|---------|------|---------|
| **No-Skill** | 无技能，零样本 | 基线 |
| **One-Shot** | 一次性生成技能 | 单次 LLM 生成 |
| **Self-Feedback** | 自我反馈迭代改进 | 自我反思循环 |
| **Teacher-Feedback** | 外部教师反馈 | 更强的 LLM 或人类反馈 |
| **Skill Creator** | 专用技能创建器 | 多步 pipeline 生成 |

### 关键创新
1. **首个持续技能学习基准** — 填补了该领域缺少统一评测的空白
2. **三层评测体系** — 不只测"任务是否完成"，还测技能本身的质和执行的轨迹，更全面
3. **真实世界分类体系** — 任务源自真实产品的技能分类，不是人工造的玩具任务
4. **关键发现** — 揭示出"自我反馈导致递归漂移"这一重要现象

## 3. 实验怎么设计的？

### 数据集
- 20 个任务，15 个子领域
- 源自真实世界的技能分类体系
- 每个任务都经过验证（verified），确保依赖技能才能完成

### 基线方法
- No-Skill（零样本）
- One-Shot（一次性生成，不同 LLM 规模）
- Self-Feedback（自我反馈，多轮迭代）
- Teacher-Feedback（教师 LLM 反馈）
- Skill Creator（专用创建器）

### 评估指标
- **Skill Quality**：技能完整性、正确性
- **Execution Trajectory**：轨迹质量、错误率
- **Task Outcome**：任务成功率

### 主要结果

![[2604.20087_method_comparison_table_page1.png|700]]

> 图3：各方法在 20 个任务上的详细对比结果。

| 发现 | 详情 |
|------|------|
| **所有方法都优于无技能基线** | 有技能确实比没技能好 |
| **没有统一赢家** | 没有一种方法在所有任务和所有 LLM 上都最好 |
| **更强 LLM 不一定更好** | GPT-5 生成技能不一定比 GPT-4 好，有时候反而差 |
| **有清晰工作流的任务更容易** | 流程清晰的任务，技能学习效果好；开放任务差 |
| **外部反馈有效，自我反馈漂移** | 多次迭代 + 外部反馈才能真正改进；纯自我反馈会递归漂移 |

![[2604.20087_skill_evolution_page1.png|700]]

> 图4：技能进化过程的可视化，展示多轮迭代中技能质量的变化。

![[2604.20087_generalization_page1.png|700]]

> 图5：技能泛化能力分析——训练好的技能在新任务上的表现。

![[2604.20087_scaling_sr_page1.png|700]]

> 图6：LLM 规模与技能质量的缩放规律分析。

## 4. 消融实验与结论

### 消融设计
- **反馈来源**：自我反馈 vs 外部教师反馈
- **迭代次数**：1 轮 vs 3 轮 vs 5 轮
- **LLM 规模**：不同规模 LLM 作为技能生成器

### 关键结论
1. **自我反馈导致递归漂移**：如果只靠自我反思不断改进，每次改一点，最终会越改越偏（像"传话游戏"）
2. **外部反馈才是真正的改进**：只有外部的"正确答案"或更强的教师反馈才有真正的改进效果
3. **持续学习不是万能药**：对开放、模糊的任务，持续学习效果有限
4. **LLM 能力不是决定性因素**：更强的 LLM 不一定生成更好的技能，瓶颈可能在评测和迭代机制上

## 5. 借鉴价值

### 对该领域的贡献
1. **填补了基准空白** — 这是第一个专门评估持续技能学习方法的基准
2. **关键发现** — "自我反馈导致递归漂移"是重要警示，对后续做 skill 自进化的研究者有直接指导意义
3. **三层评测体系** — 可以成为后续技能评测的标准模板

### 横向对比
- **VS MIND-Skill**：MIND-Skill 提出质量保证的 skill 生成方法（多智能体归纳+演绎），SkillLearnBench 是评测这些方法的基准，两者是"方法 vs 评测"的关系
- **VS Progressive Agent Skill Generation**：那个提出用 RL 做 skill 生成，SkillLearnBench 可以评测 RL 方法是否真的有效
- **VS ContinualSkillBench**：两者的区别在于——SkillLearnBench 聚焦"持续学习"（同一个任务上反复迭代改进），ContinualSkillBench 聚焦"持续进化"（跨任务的技能累积和泛化）

### 局限性
1. **20 个任务规模**：相对于真实世界的多样性，20 个任务仍然偏少
2. **单轮评测**：每种方法只在特定设定下评测一次，未考虑跨任务迁移
3. **LLM 版本依赖**：结果可能随 LLM 版本更新而变化

## 6. 与已有笔记的对比分析

### 同领域已有笔记
| 对比维度 | 本文（SkillLearnBench） | MIND-Skill | Progressive Agent Skill Generation | ContinualSkillBench |
|----------|----------------------|------------|-----------------------------------|-------------------|
| **核心问题** | 如何评测持续技能学习？ | 如何保证技能质量？ | 如何用 RL 生成技能？ | 智能体能否真正进化能力？ |
| **方法范式** | 基准评测 | 多智能体归纳+演绎 | RL 驱动的渐进生成 | 持续进化评估框架 |
| **贡献类型** | 对比验证者 | 方法提出者 | 方法提出者 | 对比验证者 |
| **评测范围** | 20 任务，15 子领域 | 3 个场景 | 5 个基准 | 5 域，100 子任务 |
| **关键结论** | 自我反馈会漂移 | 质量保证框架有效 | RL 优于启发式 | 进化有效但有限 |

### 位置定位
- **本文在领域中的位置**：**对比验证者**——不是提出新方法，而是为已有方法提供公平的评测平台
- **与已有论文的演进关系**：MIND-Skill → Progressive Agent Skill Generation → SkillLearnBench（方法提出 → 方法提出 → 方法评测）
- **后续研究方向**：结合 SkillLearnBench 的评测框架和 ContinualSkillBench 的跨任务进化范式，可以设计更全面的统一评测

## 我的评价

**8.6/10** — 填补了 agent skill 持续学习领域的重要基准空白，尤其在"自我反馈导致递归漂移"的发现上具有警示价值。但 20 个任务的规模偏小，部分结论（如"LLM 规模不相关"）可能需要更大规模验证。

## 相关论文
- [[A_Comprehensive_Survey_on_Agent_Skills_Taxonomy,_Techniques,_and_Applications|A Comprehensive Survey on Agent Skills]] — 综述引用
- [[MIND-Skill_Quality-Guaranteed_Skill_Generation_via_Multi-Agent_Induction_and_Deduction|MIND-Skill]] — 评测对象
- [[ContinualSkillBench_Can_LLM_Agents_Truly_Evolve_Their_Capabilities|ContinualSkillBench]] — 同类基准，互补关系
- [[Progressive Agent Skill Generation via Reinforcement Learning|Progressive Agent Skill Generation]] — 评测对象

## 外部资源
- [arXiv](https://arxiv.org/abs/2604.20087)
- [GitHub](https://github.com/cxcscmu/SkillLearnBench)