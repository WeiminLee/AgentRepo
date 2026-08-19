---
date: "2026-08-19"
paper_id: "arXiv:2605.10923"
title: "Dynamic Skill Lifecycle Management for Agentic Reinforcement Learning"
authors: "Junhao Shen, Teng Zhang, Xiaoyan Zhao, Hong Cheng"
domain: "智能体记忆"
tags:
  - 论文笔记
  - skill-lifecycle
  - agentic-RL
  - skill-management
  - GRPO
quality_score: "8.0/10"
pdf_path: "2605.10923.pdf"
created: "2026-08-19"
updated: "2026-08-19"
status: analyzed
---

# SLIM: Dynamic Skill Lifecycle Management for Agentic RL

## 基础信息
- **论文ID**：arXiv:2605.10923
- **作者**：Junhao Shen, Teng Zhang, Xiaoyan Zhao, Hong Cheng
- **机构**：The Chinese University of Hong Kong, Lanzhou University
- **发布时间**：2026-05-17
- **会议/期刊**：cs.LG; cs.CL
- **链接**：[arXiv](https://arxiv.org/abs/2605.10923) | [PDF](https://arxiv.org/pdf/2605.10923)

## 摘要

### 英文摘要
LLM agents increasingly rely on external skills to solve complex tasks, where skills act as modular units that extend their capabilities beyond what parametric memory alone supports. Existing methods assume external skills either accumulate as persistent guidance or internalized into the policy, eventually leading to zero-skill inference. We argue this assumption is overly restrictive, since with limited parametric capacity and uneven marginal contribution across skills, the optimal active skill set is non-monotonic, task- and stage-dependent. We propose SLIM, a framework of dynamic Skill LIfecycle Management for agentic RL, which treats the active external skill set as a dynamic optimization variable jointly updated with policy learning.

### 中文翻译
LLM agent 越来越依赖外部 skill 来解决复杂任务，skill 作为模块化单元扩展了参数记忆无法单独支持的能力。现有方法假设外部 skill 要么作为持久指导累积，要么被内化到策略中最终实现零 skill 推理。我们认为这种假设过于严格——由于参数容量有限且各 skill 的边际贡献不均，最优活跃 skill 集是非单调的、依赖于任务和训练阶段的。我们提出 SLIM，一个动态 skill 生命周期管理框架，将活跃外部 skill 集视为与策略学习联合优化的动态变量。

## 1. 解决什么问题？

### 背景
现有 skill-based agentic RL 方法遵循两种单调范式：(1) SkillRL 持续扩展 skill 库；(2) Skill0 逐步消除 skill 直到零 skill 推理。两者都假设活跃 skill 集要么一直增长，要么最终消失。

### 问题是什么
**活跃 skill 集的最优大小应该是非单调的**——有些 skill 应该保留（持续提供外部价值），有些应该退休（贡献趋于零），有些应该新增（发现能力缺口）。核心问题是：**如何在 RL 训练过程中动态决定哪些 skill 保留、哪些淘汰、哪些新增？**

## 2. 用了什么方法？

### 核心思想
**用 leave-one-skill-out 验证估计每个 skill 的边际外部贡献，然后根据贡献值执行三元操作：保留高价值 skill、退休低贡献 skill、当持续失败时扩展 skill 库**。

### 方法架构

![[2605.10923_overview_page1.png|800]]

> 图1：SLIM 的三元生命周期操作。Retain：保留有用 skill 来条件化 rollout；Retire：移除低价值 skill 以减少外部支持成本；Expand：为持续失败的 rollout 添加新 skill 以补偿能力缺口。

![[2605.10923_dynamics_page1.png|600]]

> 图2：ALFWorld 上的 RL 动态。SkillRL 累积外部 skill，Skill0 逐步消除它们。SLIM 执行 retain-retire-expand 生命周期管理，收敛到非空的 skill 集并获得更高验证成功率。

### 关键创新

1. **动态 skill 生命周期概念** — 首次将 skill 管理建模为 retain-retire-expand 三元操作，突破了"全保留或全消除"的二元框架。

2. **Leave-one-skill-out 边际贡献估计** — 通过逐一移除 skill 来估计每个 skill 对策略性能的边际贡献，提供可量化的保留/淘汰决策依据。

3. **非单调 skill 收敛** — 实验证明最优终点不是零 skill 也不是全量 skill，而是介于两者之间的一个"学习到的外部能力边界"。

## 3. 实验怎么设计的？

### 数据集
- **ALFWorld**：具身智能体文本交互基准
- **SearchQA**：问答推理基准

### 基线方法
- GRPO（标准 RL，无 skill）
- SkillRL（持续扩展 skill 库）
- Skill0（逐步消除 skill 到零）

### 评估指标
- 验证成功率（Validation Success Rate）
- 活跃 skill 数量变化曲线
- 最终收敛 skill 集大小

### 主要结果
- SLIM 在 ALFWorld 和 SearchQA 上平均优于最强基线 7.1 个百分点
- 训练动态显示 SLIM 收敛到非空但紧凑的 skill 集（与 SkillRL 的全量累积和 Skill0 的强制消除形成对比）
- 收敛后：部分 skill 被策略吸收（参数化），部分 skill 继续作为外部支持保留

![[2605.10923_reward_curve_page1.png|600]]

> 图3：reward 曲线对比。SLIM 的 reward 增长更稳定且最终更高。

## 4. 消融实验与结论

### 消融设计
- 移除生命周期操作（固定 skill 集）
- 不同 retire/expand 触发阈值
- Leave-one-skill-out 估计 vs 随机淘汰

### 关键结论
- 三元操作缺一不可：仅保留导致 skill 膨胀，仅淘汰导致能力丢失，仅扩展导致 skill 爆炸
- Leave-one-skill-out 贡献估计显著优于随机淘汰
- 最优 retire 阈值存在 trade-off：太激进丢失有用 skill，太保守保留冗余

## 5. 借鉴价值

### 对该领域的贡献
1. 提出了 skill 生命周期管理的正式框架
2. 证明了"最优 skill 集非单调"的核心洞察
3. 提供了可操作的 retain-retire-expand 决策机制

### 横向对比
- 与 [[SkillOps]] 互补：SLIM 从 **RL 训练视角**管理 skill 生命周期（策略优化过程中动态调整），SkillOps 从**软件工程视角**维护 skill 库（静态分析 + 规则修复）
- 与 [[Experience Compression Spectrum]] 相关：SLIM 的"部分 skill 被参数化吸收"与压缩谱系中"skill → 参数化知识"的转换方向一致

### 局限性
- 仅在两个相对简单的基准上评估，未在更复杂的 agent 任务上验证
- Leave-one-skill-out 估计在 skill 数量大时计算成本高
- 当前假设 skill 之间独立，未考虑 skill 组合效应

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[SkillOps]] — skill library 维护框架
- [[Experience Compression Spectrum]] — 记忆-技能-规则压缩谱系
- [[SoK Agentic Skills]] — skill 概念体系

### 对比分析

| 对比维度 | 本文 (SLIM) | SkillOps | 差异分析 |
|----------|------------|----------|----------|
| 管理视角 | RL 训练中的动态调整 | 静态库的规则修复 | 互补：训练时 vs 库维护时 |
| 决策机制 | 边际贡献估计（数据驱动） | 规则引擎（知识驱动） | 本文更自适应，SkillOps 更可解释 |
| 操作粒度 | skill 级别（保留/淘汰/扩展） | 库级别（合并/修复/退休） | 本文面向 RL agent，SkillOps 面向通用 agent |

### 位置定位
- **本文在领域中的位置**：**范式创新者** — 突破了 skill 管理的单调假设
- **与已有论文的演进关系**：SkillRL（全保留）→ Skill0（全消除）→ SLIM（动态管理）→ 未来：结合 SkillOps 的维护机制
- **后续研究方向**：将 SLIM 的生命周期管理从 RL 训练扩展到在线部署场景，实现持续终身的 skill 管理

## 我的评价

**8.0/10** — 核心洞察（最优 skill 集非单调）简洁有力，三元操作框架清晰实用。Leave-one-skill-out 估计虽然简单但有效。实验充分展示了与传统方法的本质差异。局限在于场景相对简单，且 skill 独立性假设在真实场景中可能不成立。

## 相关论文
- [[SkillOps]] — 互补：skill 库维护框架
- [[Experience Compression Spectrum]] — 相关：skill 的参数化吸收
- [[SoK Agentic Skills]] — 上游：skill 概念定义
- [[SkillFlow]] — 上游：skill 检索

## 外部资源
- [arXiv](https://arxiv.org/abs/2605.10923)
- [PDF](https://arxiv.org/pdf/2605.10923)
- [代码](https://github.com/ejhshen/SLIM)