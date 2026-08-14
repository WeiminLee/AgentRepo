---
date: "2026-08-10"
paper_id: "2605.09315"
title: "Do Self-Evolving Agents Forget? Capability Degradation and Preservation in Lifelong LLM Agent Adaptation"
authors: "Ye Yu, Xiaopeng Yuan, Haibo Jin, Heming Liu, Yaoning Yu, Haohan Wang"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - 能力退化
  - 持续学习
  - 遗忘
quality_score: "8.5/10"
related_papers:
  - "SkillMentor_LLM_Agent_Self-Evolution_via_Learning_Blind-Spot_Diagnosis"
  - "When_Self-Evolution_Backfires_Pre-Commit_Gating_against_Skill_Contamination"
  - "Library_Drift_Diagnosing_and_Fixing_a_Silent_Failure_Mode_in_Self-Evolving_LLM_Skill_Libraries"
created: "2026-08-10"
updated: "2026-08-10"
status: analyzed
---

# Do Self-Evolving Agents Forget? Capability Degradation and Preservation in Lifelong LLM Agent Adaptation

## 基础信息
- **论文ID**：2605.09315
- **作者**：Ye Yu, Xiaopeng Yuan, Haibo Jin, Heming Liu, Yaoning Yu, Haohan Wang
- **机构**：UIUC
- **发布时间**：2026-05-10
- **会议/期刊**：cs.AI（Artificial Intelligence）
- **链接**：[arXiv](https://arxiv.org/abs/2605.09315) | [PDF](https://arxiv.org/pdf/2605.09315)

## 摘要

### 英文摘要
Recent advances in LLM agents enable systems that autonomously refine workflows, accumulate reusable skills, self-train their underlying models, and maintain persistent memory. However, we show that such self-evolution is often non-monotonic: adapting to new task distributions can progressively degrade previously acquired capabilities across all major evolution channels. We identify this phenomenon as capability erosion under self-evolution and show that it consistently emerges across workflow, skill, model, and memory evolution. To mitigate this issue, we propose Capability-Preserving Evolution (CPE), a general stabilization principle that constrains destructive capability drift during continual adaptation. Across all four evolution dimensions, CPE consistently improves retained capability stability while preserving adaptation performance.

### 中文翻译
LLM agent 的最新进展使得系统能够自主精炼工作流、积累可复用 skill、自训练底层模型和维护持久化记忆。然而，我们发现这种自进化通常是非单调的：适应新任务分布会逐渐退化在所有主要进化通道上先前获得的能力。我们将这一现象称为"自进化下的能力侵蚀"，并证明它在工作流、skill、模型和记忆进化中一致出现。我们提出能力保持进化（CPE），一种在持续适应中约束破坏性能力漂移的通用稳定化原则。

## 1. 解决什么问题？

### 背景
Self-evolving agent 会不断学习新能力——适应新任务、提取新 skill、训练模型、更新记忆。但学习新能力的同时，会不会忘记旧能力？这就是"能力侵蚀"问题。

### 问题是什么
**核心问题**：自进化 agent 在持续适应新任务时，是否会发生能力退化？如果是，如何防止？

## 2. 用了什么方法？

### 核心思想
通过实证发现自进化 agent 在所有四个进化通道（工作流、skill、模型、记忆）上都存在非单调的能力退化。提出 CPE（Capability-Preserving Evolution）原则，在持续适应中约束破坏性能力漂移。

### 关键创新
1. **首次系统化研究** — 覆盖四个进化通道的全面能力退化分析
2. **非单调进化发现** — 证明自进化不是单调提升的，能力退化是普遍现象
3. **CPE 原则** — 通用的能力保持稳定化方案，在所有通道上一致有效

## 3. 实验怎么设计的？

### 主要结果
- 在工作流进化中，CPE 将保留的简单任务性能从 41.8% 提升到 52.8%（GPT-5.1 优化下）
- 同时实现了更强的复杂任务适应
- 在所有四个进化通道上一致有效

## 4. 借鉴价值

### 横向对比
与 [[SkillMentor_LLM_Agent_Self-Evolution_via_Learning_Blind-Spot_Diagnosis]] 对比：
- SkillMentor 关注 skill 盲点诊断
- 本文关注全通道能力退化
- 前者是"局部诊断"，后者是"全局退化"

与 [[When_Self-Evolution_Backfires_Pre-Commit_Gating_against_Skill_Contamination]] 对比：
- Pre-Commit Gating 防止 skill 污染
- 本文防止能力退化
- 两者都是自进化的安全机制

### 位置定位
- **本文在领域中的位置**：自进化 agent 能力退化的系统性研究
- **后续研究方向**：将 CPE 与具体 skill 治理机制（如 Ratchet）结合

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[SkillMentor_LLM_Agent_Self-Evolution_via_Learning_Blind-Spot_Diagnosis]] — skill 盲点诊断
- [[When_Self-Evolution_Backfires_Pre-Commit_Gating_against_Skill_Contamination]] — 自进化污染防护
- [[Library_Drift_Diagnosing_and_Fixing_a_Silent_Failure_Mode_in_Self-Evolving_LLM_Skill_Libraries]] — 库退化

### 对比分析

| 对比维度 | 本文 | SkillMentor | 差异分析 |
|----------|------|-------------|----------|
| 核心问题 | 全通道能力退化 | skill 盲点诊断 | 全局 vs 局部 |
| 进化的通道 | 4 个通道 | 仅 skill | 更全面 |
| 解决方案 | CPE 通用原则 | 盲点诊断 + 修复 | 通用 vs 特定 |

### 位置定位
- **本文在领域中的位置**：自进化 agent 能力退化的系统性研究
- **与已有论文的演进关系**：从"skill 级别的退化"（Library Drift）→ "全通道能力退化"（本文）
- **后续研究方向**：将 CPE 约束与具体 skill 治理机制（如 Ratchet）结合

## 我的评价

**8.5/10** — 系统性地揭示了自进化 agent 的能力退化问题，覆盖四个通道的全面分析令人信服。CPE 原则为后续的 skill 治理设计提供了重要约束条件。

## 相关论文
- [[SkillMentor_LLM_Agent_Self-Evolution_via_Learning_Blind-Spot_Diagnosis]] — 对比：盲点诊断 vs 全通道退化
- [[When_Self-Evolution_Backfires_Pre-Commit_Gating_against_Skill_Contamination]] — 对比：污染防护 vs 退化防护
- [[Library_Drift_Diagnosing_and_Fixing_a_Silent_Failure_Mode_in_Self-Evolving_LLM_Skill_Libraries]] — 相关：库退化

## 外部资源
- [arXiv](https://arxiv.org/abs/2605.09315) | [PDF](https://arxiv.org/pdf/2605.09315)